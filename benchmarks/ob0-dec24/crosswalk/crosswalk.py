"""Compare December 24 input inventories and archived stock results without running a model.

Usage: python crosswalk.py KIT OUT [--inputs KIT/data/inputs]
The original 12-input inventory is checked only when --inputs is supplied.
Everything else needs the two repositories, Python 3.10+ and NumPy.
"""

import csv
import json
import math
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

import numpy as np

BASE = Path(__file__).resolve().parent.parent
SCORE = "dockq_colabfold_cuda_dec8"
COLS = ["antibody_antigen", "protein_protein", "protein_peptide", "protein_rna", "protein_dna"]
SEEDS = range(44, 56)
SAMPLES = range(5)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def inputs_verified(root):
    """Pin the two supplied files and the list and assembly layout used by each comparison."""
    for p, h in {
        BASE
        / "openbind0_dockq_by_target.csv": "a38507d16da27f29c6168b410e3935439d1b36c55eb1030b4b95bcdd5335ff18",
        BASE
        / "openbind0_sequences.zip": "94bed3a8d358d6fe032681c0dfbf974ecb58d929e97a0e9ed49b183a3afc7f9e",
        root
        / "archive/manifest.csv": "3fd947a0b300641d5b348355da1b1e53919f2a6b783a6a97f9b6be49d4b66741",
        root
        / "archive/requested.csv": "17ed326d689496cf822b061c3dada63801a825e7dca0c07b993ba9f93532fe6e",
        root / "SHA256SUMS": "2191d64c6781e7c108b02efb83e34994fd61f570d26d1ba8317eda8da5ea49b8",
        root / "subset.txt": "14e5d2543eff3473edee2099f36c14dcb0cb20defccaa5fc674270976885289d",
        root / "manifest.csv": "f51708fc947b3a380939ace381c594295c9277944bd2872b8a0aa5b558575912",
    }.items():
        require(sha256(p.read_bytes()).hexdigest() == h, f"Different data in {p}")


def rows(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def table(out, filename, lines):
    with (out / filename).open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, list(lines[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(lines)


def code(name):
    return name.split("-")[0].upper()


def key(pdb, task, a, b):
    require(a and b and a != b, pdb)
    return (pdb, task, *sorted((a, b)))


def ids(value):
    return value if isinstance(value, list) else [value]


def expand(q):
    """One entity per copy. Keep the chain ID for lookup, disregard it for inventory comparisons."""
    items = {}
    for seq in q["sequences"]:
        ((kind, fields),) = seq.items()
        value = (
            kind,
            fields.get("sequence", ""),
            json.dumps(fields.get("modifications") or [], sort_keys=True),
            tuple(fields.get("ccdCodes") or []),
            fields.get("smiles") or "",
        )
        for c in ids(fields["id"]):
            require(c not in items, (q["name"], c))
            items[c] = value
    return items


def polymers(items):
    return [v for v in items.values() if v[0] != "ligand"]


def reconstruct(supplied, row):
    """Fill the pinned archive layout with supplied protein sequences in input order.
    Verify the complete pre-alignment JSON digest. No additional catalog download is needed.
    """
    copies = polymers(supplied)
    cursor = 0
    entries = []
    for kind, names, item in json.loads(row["layout"]):
        if kind == "ligand":
            body = {"id": names, "ccdCodes": item}
        else:
            require(kind == "protein", kind)
            count = len(ids(names))
            unit = copies[cursor]
            require(
                unit[0] == kind and copies[cursor : cursor + count] == [unit] * count, row["code"]
            )
            body = {
                "id": names,
                "sequence": unit[1],
                "modifications": [],
                "unpairedMsa": None,
                "pairedMsa": None,
                "templates": None,
            }
            cursor += count
        entries.append({kind: body})
    require(cursor == len(copies), row["code"])
    template = {
        "dialect": "alphafold3",
        "version": 2,
        "name": row["pdb_id"],
        "sequences": entries,
        "modelSeeds": ["42", "66", "101", "2024", "8888"],
        "userCCD": None,
    }
    require(
        sha256(json.dumps(template, indent=1).encode()).hexdigest() == row["template_sha256"],
        row["pdb_id"],
    )
    return expand(template)


def stock(root, keys):
    """Read every archived sample and require an exact set of seed/sample cells."""
    cells = defaultdict(dict)
    for seed in SEEDS:
        folder = root / "reference" / f"stock-28175e1d-openbind0-s{seed}"
        run = json.loads((folder / "run.json").read_text())
        require(
            run["commit"] == "28175e1d780f023daffaee7b6ae2b880ef017560"
            and run["model"] == "openbind0"
            and run["settings"] == "--recycles=10 --samples=5 --steps=200"
            and run["seeds"] == str(seed)
            and not run["extra"],
            folder,
        )
        for p in sorted((folder / "eval/run/raw").glob("interface_*.csv")):
            task = p.stem.removeprefix("interface_").rsplit("_", 1)[0]
            if task not in COLS:
                continue
            for row in rows(p):
                k = key(
                    code(row["pdb_id"]),
                    task,
                    row["interface_chain_id_1"],
                    row["interface_chain_id_2"],
                )
                if k not in keys:
                    continue
                require(
                    row["pdb_id"] == k[0].lower() + "-assembly1" and float(row["seed"]) == seed, k
                )
                sample = float(row["sample"])
                require(sample in SAMPLES and (seed, sample) not in cells[k], k)
                score = float(row["dockq_score"])
                require(math.isfinite(score) and 0 <= score <= 1, k)
                cells[k][seed, int(sample)] = score
    require(
        cells.keys() == keys and all(len(v) == len(SEEDS) * len(SAMPLES) for v in cells.values()),
        "incomplete stock table",
    )
    return cells


def sensitivity(cells, records):
    """Use WARP's target-level resampling. The other side is supplied only as aggregates."""
    prev = {
        key(r["pdb"], r["type"], r["label1"], r["label2"]): float(r["warp_stock"])
        for r in rows(BASE / "shared.csv")
    }
    require(cells.keys() == prev.keys(), "WARP reference key mismatch")
    supplied = {k: float(records[k][SCORE]) for k in cells}
    output = []
    for start, stop in [(50, 55), (44, 49), (44, 55)]:
        stock_means = {
            k: mean(q for (s, _), q in v.items() if start <= s <= stop) for k, v in cells.items()
        }
        if start == 50:
            require(
                all(abs(stock_means[k] - prev[k]) < 5.01e-7 for k in cells),
                "stock mismatch on original six seeds",
            )
        groups = defaultdict(list)
        for k in sorted(cells):
            groups[k[0]].append(stock_means[k] - supplied[k])
        blocks = np.array([(sum(v), len(v)) for v in groups.values()])
        n = len(groups)
        draws = blocks[np.random.default_rng(0).integers(n, size=(20000, n))].sum(axis=1)
        lo, hi = np.percentile(draws[:, 0] / draws[:, 1], [2.5, 97.5])
        output.append(
            {
                "seeds": f"{start}-{stop}",
                "targets": n,
                "interfaces": len(cells),
                "scores": (stop - start + 1) * len(SAMPLES) * len(cells),
                "supplied_dec8": f"{mean(supplied.values()):.7f}",
                "kit_dec8": f"{mean(stock_means.values()):.7f}",
                "delta": f"{mean(stock_means.values()) - mean(supplied.values()):.7f}",
                "ci_low": f"{lo:.7f}",
                "ci_high": f"{hi:.7f}",
                "mean_abs_delta": f"{mean(abs(q) for v in groups.values() for q in v):.7f}",
            }
        )
    return output


def measure(label, names, records, inputs, targets):
    data = {k: r for k, r in records.items() if k[0] in names}
    require({k[0] for k in data} == names, label)
    cats = Counter(k[1] for k in data)
    require(set(cats) <= set(COLS), label)
    result = dict(
        group=label,
        targets=len(names),
        interfaces=len(data),
        **{k: cats[k] for k in COLS},
        input_pair_differs=sum(
            set(k[2:]) != {r["input_chain_1"], r["input_chain_2"]} for k, r in data.items()
        ),
    )
    result.update(
        dict.fromkeys(
            [
                "ordered_polymers_match",
                "same_inventory",
                "extra_in_kit",
                "extra_on_both_sides",
                "ambiguous_by_sequence",
            ],
            "",
        )
    )
    if not names or not names <= targets.keys():
        return result
    eq = more = mixed = 0
    for i in names:
        a, b = inputs[i], targets[i]
        require(polymers(a) == polymers(b), i)
        x, y = Counter(a.values()), Counter(b.values())
        if x == y:
            eq += 1
        elif y > x:
            more += 1
        else:
            require(bool(x - y) and bool(y - x), i)
            mixed += 1
    ambiguity = 0
    for k, r in data.items():
        multiplicity = Counter(v[:2] for v in polymers(targets[k[0]]))
        matches = [multiplicity[inputs[k[0]][r["input_chain_" + s]][:2]] for s in ("1", "2")]
        require(min(matches) > 0, k)
        ambiguity += max(matches) > 1
    result.update(
        ordered_polymers_match=len(names),
        same_inventory=eq,
        extra_in_kit=more,
        extra_on_both_sides=mixed,
        ambiguous_by_sequence=ambiguity,
    )
    return result


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("kit", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument(
        "--inputs",
        type=Path,
        help="Optional directory of original prepared inputs at the kit hashes.",
    )
    args = p.parse_args()
    kit = args.kit
    inputs_verified(kit)
    records = {}
    for r in rows(BASE / "openbind0_dockq_by_target.csv"):
        k = key(r["pdb_id"], r["type"], r["label_chain_1"], r["label_chain_2"])
        require(k not in records, k)
        records[k] = r
    with ZipFile(BASE / "openbind0_sequences.zip") as z:
        inputs = {Path(item).stem: expand(json.loads(z.read(item))) for item in z.namelist()}
    require(
        len(records) == 254 and len(inputs) == 154 and inputs.keys() == {k[0] for k in records},
        "supplied panel",
    )
    full = {code(r["pdb_id"]) for r in rows(kit / "manifest.csv")} & inputs.keys()
    require(
        full == {k[0] for k, v in records.items() if v["in_foldbench"] == "True"}
        and len(full) == 59,
        "catalogue",
    )
    orig = {code(t) for t in (kit / "subset.txt").read_text().split()} & inputs.keys()
    allarch = {
        r["code"].upper(): r
        for r in rows(kit / "archive/manifest.csv")
        if r["code"].upper() in inputs
    }
    added = {i for i, r in allarch.items() if r["included"] == "1"}
    require(
        len(orig) == 12 and len(allarch) == 39 and len(added) == 37 and not orig & added,
        "panel changes",
    )
    require(
        all(v["reference"] == "assembly 1" for k, v in records.items() if k[0] in orig | added),
        "reference",
    )
    requested = {
        key(code(r["pdb_id"]), r["task"], r["chain1"], r["chain2"])
        for r in rows(kit / "archive/requested.csv")
        if r["pdb_id"].endswith("-assembly1") and r["task"] in COLS and code(r["pdb_id"]) in added
    }
    require(
        requested == {k for k in records if k[0] in added} and len(requested) == 51,
        "archive label pairs",
    )
    targets = {i: reconstruct(inputs[i], allarch[i]) for i in added}
    if args.inputs:
        sums = {
            name: h
            for h, name in (line.split() for line in (kit / "SHA256SUMS").read_text().splitlines())
        }
        for i in sorted(orig):
            name = i.lower() + "-assembly1.json"
            raw = (args.inputs / name).read_bytes()
            require(sha256(raw).hexdigest() == sums[name], name)
            targets[i] = expand(json.loads(raw))
    groups = [("Dec24", set(inputs)), ("catalogue", full), ("original", orig), ("included", added)]
    for group in ("dev6", "dev15", "broad", "stress"):
        groups.append((group, {i for i in added if allarch[i]["group"] == group}))
    output = [measure(name, keys, records, inputs, targets) for name, keys in groups]
    shared = {k for k in records if k[0] in orig}
    require(len(shared) == 15, "original paired keys")
    result = sensitivity(stock(kit, shared), records)
    args.out.mkdir(exist_ok=True, parents=True)
    table(args.out, "inventory.csv", output)
    table(args.out, "stock-windows.csv", result)
    print(
        "Checked 37 archive template hashes, 51 interface labels and 900 original stock sample cells."
    )
    print(
        "Checked 12 original input hashes."
        if args.inputs
        else "No --inputs. Original inventory fields left blank."
    )


if __name__ == "__main__":
    main()

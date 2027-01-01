"""Verify the December 24 inputs and summarize the all-sample DockQ comparisons."""

from collections import defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

import numpy as np


ROOT = Path(__file__).resolve().parent
SCORES = ROOT / "openbind0_dockq_by_target.csv"
INPUTS = ROOT / "openbind0_sequences.zip"
WARP = ROOT.parent / "ob0-sparse-replay" / "sxm" / "scores.csv"
METHODS = ("stock", "colabfold_cuda_dec8", "pytorch_16bit", "pytorch_8bit", "jax_16bit", "jax_8bit")
BUILDS = ("stock", "c413_dense", "c413_sparse", "cx4_dense", "cx4_sparse")


def interface(pdb, a, b):
    """Use the unordered reference label pair, preserving assembly copy suffixes."""
    assert a and b and a != b
    return (pdb.upper(), *sorted((a, b)))


def reference():
    assert sha256(SCORES.read_bytes()).hexdigest() == "a38507d16da27f29c6168b410e3935439d1b36c55eb1030b4b95bcdd5335ff18"
    assert sha256(INPUTS.read_bytes()).hexdigest() == "94bed3a8d358d6fe032681c0dfbf974ecb58d929e97a0e9ed49b183a3afc7f9e"
    chains = {}
    with ZipFile(INPUTS) as archive:
        assert len(archive.infolist()) == 154 and archive.testzip() is None
        for entry in archive.infolist():
            pdb = Path(entry.filename).stem.upper()
            assert pdb not in chains
            ids = set()
            for item in json.loads(archive.read(entry))["sequences"]:
                chain, = item.values()
                for field in ("unpairedMsa", "pairedMsa", "unpairedMsaPath", "pairedMsaPath", "templates"):
                    assert not chain.get(field)
                names = chain["id"]
                ids.update([names] if isinstance(names, str) else names)
            chains[pdb] = ids

    ref = {}
    with SCORES.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = interface(row["pdb_id"], row["label_chain_1"], row["label_chain_2"])
            assert key not in ref
            assert {row["input_chain_1"], row["input_chain_2"]} <= chains[key[0]]
            assert all(0 <= float(row[p + m]) <= 1 for p in ("dockq_", "top_ranked_success_") for m in METHODS)
            ref[key] = row
    assert len(ref) == 254 and {k[0] for k in ref} == set(chains)
    return ref


def warp():
    cells = {build: defaultdict(dict) for build in BUILDS}
    with WARP.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            build = row["build"]
            if build not in cells:
                continue
            pdb, suffix = row["target"].split("-", 1)
            assert suffix == "assembly1"
            key = interface(pdb, row["chain1"], row["chain2"])
            seed = int(row["seed"])
            scores = [float(row[f"q{i}"]) for i in range(5)]
            assert seed not in cells[build][key] and all(0 <= x <= 1 for x in scores)
            cells[build][key][seed] = mean(scores)
    keys = set(cells["stock"])
    assert len(keys) == 132 and len({k[0] for k in keys}) == 85
    for pairs in cells.values():
        assert keys <= set(pairs)
        assert all(set(v) == set(range(50, 56)) for v in pairs.values())
    return {name: {k: mean(pairs[k].values()) for k in keys} for name, pairs in cells.items()}


def interval(deltas):
    """Resample targets with all their interfaces intact and weight each interface equally."""
    groups = defaultdict(list)
    for key in sorted(deltas):
        groups[key[0]].append(deltas[key])
    blocks = np.array([(sum(x), len(x)) for x in groups.values()])
    n = len(blocks)
    rng = np.random.default_rng(0)
    draws = np.concatenate([blocks[rng.integers(n, size=(1000, n))].sum(axis=1) for _ in range(20)])
    return np.percentile(draws[:, 0] / draws[:, 1], [2.5, 97.5])


def reports(ref, ours):
    given = {m: {k: float(v["dockq_" + m]) for k, v in ref.items()} for m in METHODS}
    shared = set(ref) & set(ours["stock"])
    assert len(shared) == 15 and len({k[0] for k in shared}) == 12
    assert all(ref[k]["reference"] == "assembly 1" for k in shared)
    for name, table, keys in (("Dec24", given, set(ref)), ("WARP", ours, set(ours["stock"])),
                              ("Dec24_shared", given, shared), ("WARP_shared", ours, shared)):
        for method, scores in table.items():
            delta = {k: scores[k] - table["stock"][k] for k in keys}
            lo, hi = interval(delta)
            success = ""
            if table is given:
                success = format(mean(float(ref[k]["top_ranked_success_" + method]) for k in keys), ".6f")
            yield (name, method, len({k[0] for k in keys}), len(keys), format(mean(scores[k] for k in keys), ".6f"),
                   format(mean(delta.values()), ".6f"), format(lo, ".6f"), format(hi, ".6f"), success)


def write(name, header, rows):
    with (ROOT / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def task_tables(ref, ours):
    # Use only the task labels from the historical table, never the old scores.
    labels = {}
    with (ROOT.parent / "ob0-dockq-c338-c340.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = interface(row["target"].split("-")[0], row["chain_1"], row["chain_2"])
            if key in ours["stock"]:
                assert labels.setdefault(key, row["task"]) == row["task"]
    assert labels.keys() == ours["stock"].keys()
    assert all(labels[k] == ref[k]["type"] for k in labels.keys() & ref.keys())
    tasks = sorted({r["type"] for r in ref.values()})
    assert set(tasks) == set(labels.values())
    rows, mix = [], []
    for task in tasks:
        group = [k for k in ref if ref[k]["type"] == task]
        cells = [k for k in labels if labels[k] == task]
        rows.append((task, len({k[0] for k in group}), len(group),
                     *(format(mean(float(ref[k]["dockq_" + m]) for k in group), ".6f") for m in METHODS)))
        mix.append((task, len(group), len(cells), len(set(group) & set(cells)),
                    *(format(mean(ours[b][k] - ours["stock"][k] for k in cells), ".6f") for b in BUILDS[1:])))
    write("by-type.csv", ["category", "targets", "interfaces", *METHODS], rows)
    write("task-mix.csv", ["category", "supplied", "warp", "shared", *["delta_" + b for b in BUILDS[1:]]], mix)


def main():
    ref = reference()
    ours = warp()
    task_tables(ref, ours)
    write("summary.csv", ["panel", "method", "targets", "interfaces", "mean_dockq", "change_vs_panel_stock",
                          "low_95", "high_95", "success_across_five_seeds"], reports(ref, ours))
    common = sorted(set(ref) & set(ours["stock"]))
    write("shared.csv", ["pdb", "label1", "label2", "type", "native", "dec8_supplied", *["warp_" + b for b in BUILDS]],
          [(*k, ref[k]["type"], ref[k]["dockq_stock"], ref[k]["dockq_colabfold_cuda_dec8"],
            *(format(ours[b][k], ".6f") for b in BUILDS)) for k in common])
    delta = {k: ours["stock"][k] - float(ref[k]["dockq_colabfold_cuda_dec8"]) for k in common}
    lo, hi = interval(delta)
    print(f"Dec 8 CUDA on 15 shared interfaces, WARP minus supplied {mean(delta.values()):+.6f} [{lo:+.6f}, {hi:+.6f}]")
    print(f"Mean absolute difference {mean(map(abs, delta.values())):.6f}")


if __name__ == "__main__":
    main()

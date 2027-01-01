"""Catalog the OpenBind-0 folding entries from a local Git copy of FoldRT.

Usage: python3 experiments.py /path/to/FoldRT /tmp/ob0-experiments.csv
Only the pinned public JSON receipts are read. No model or GPU is needed.
"""

import argparse
import csv
import json
from pathlib import Path
import re
import subprocess


REV = "66fd905db3213f7e37c2bd99efc573e208293c54"
SOURCE = "https://github.com/nanogenomic/FoldRT/blob/" + REV + "/"
BASELINE = "__vs__stock_28175e1d"


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True, encoding="utf-8")


def setting(arm, flag):
    prefix = "--" + flag + "="
    values = [int(f[len(prefix):]) for f in arm.get("flags", []) if f.startswith(prefix)]
    if flag in arm:
        values.append(int(arm[flag]))
    assert len(set(values)) <= 1
    return values[0] if values else None


def method(name, arm):
    env = arm.get("env", {})
    tags = []
    # These old reports use the arm name rather than an environment dictionary.
    if name.startswith(("c329_", "c347_", "c349_")) and "_base_" not in name:
        tags.append("multigrid")
    if "AF3_FOLDRT_DIFFPAIR" in env:
        tags.append("DiffPair")
    if "AF3_FOLDRT_GEOFLOW" in env:
        tags.append("GeoFlow" + str(env["AF3_FOLDRT_GEOFLOW"]))
    if "AF3_FOLDRT_KAF" in env:
        tags.append("KAF")
    if "AF3_FOLDRT_TEACACHE" in env or "_tea" in name:
        tags.append("two-stage TeaCache" if "AF3_FOLDRT_TEACACHE2" in env else "TeaCache")
    for flag, required in (("recycles", 10), ("steps", 200), ("samples", 5)):
        value = setting(arm, flag)
        if value is not None and value != required:
            assert value < required
            tags.append("fewer " + flag)
    if tags == ["multigrid"]:
        return "ToMA candidate", "multigrid"
    if tags:
        return "changed work", " + ".join(tags)
    if name.startswith(("c329_", "c347_", "c349_")):
        return "historical control", "base"
    if name.startswith("foldrt_c370_") and "dense" not in name:
        return "candidate", "attention settings"
    if name == "c373_spatt_16b_strict_late0":
        return "candidate", "late sparse setting off"
    return "candidate", "control"


def comparison(doc, name):
    key = name + BASELINE
    if "official_compare_py" not in doc:
        if key not in doc["paired_comparisons"]:
            assert name == "c349_base_8b"  # the v5 table omits the direct stock comparison
            return ("no direct comparison",) + (None,) * 9
        row = doc["paired_comparisons"][key]
        return (
            "earlier paired", row["n_targets"], row["n_pairs"], row["both_upstream_checks_pass"],
            row["dockq_delta"], row["dockq_ci95_lo"], row["dockq_ci95_hi"],
            row["acceptable_share_delta_pp"], row["acceptable_share_ci95_lo_pp"],
            row["acceptable_share_ci95_hi_pp"],
        )

    row = doc["official_compare_py"][key]
    log = row["compare_py_output"]
    seeds, targets, pairs = re.findall(r"(\d+) seeds, (\d+) targets, (\d+) interface pairs", log)[-1]
    assert seeds == "6"
    metrics = []
    for label in ("mean DockQ", "share acceptable"):
        match = re.findall(label + r"\s+([+-]?\d+\.\d+)\s+95% \[([+-]?\d+\.\d+), ([+-]?\d+\.\d+)\]", log)
        assert len(match) == 1, name
        metrics.extend(map(float, match[0]))
    if "delta_dq" in row:
        assert metrics == [row[k] for k in ("delta_dq", "ci_lo", "ci_hi", "share_delta_pp",
                                             "share_ci_lo", "share_ci_hi")]
    assert row["both_pass"] == (row["rc"] == 0)
    return "compare.py", int(targets), int(pairs), row["both_pass"], *metrics


def group(work, method_name):
    """Count each record once, with schedule reductions taking precedence."""
    if work == "ToMA candidate":
        return "multigrid"
    if work != "changed work":
        return work
    if "fewer " in method_name:
        return "shorter schedule"
    if "DiffPair" in method_name:
        return "block replay"
    if "GeoFlow" in method_name:
        return "GeoFlow"
    if "TeaCache" in method_name:
        return "TeaCache"
    raise ValueError(f"Unclassified schedule change: {method_name}")


def catalog(repo):
    files = git(repo, "ls-tree", "-r", "--name-only", REV, "--", "receipts").splitlines()
    reports = [f for f in files if re.fullmatch(r"receipts/foldbench_\w+_ob0_\w+_receipt\.json", f)]
    assert len(reports) == 20
    for path in sorted(reports):
        doc = json.loads(git(repo, "show", REV + ":" + path))
        for name, arm in sorted(doc["arms"].items()):
            if name == "stock_28175e1d":
                continue
            assert re.fullmatch(r"[a-zA-Z0-9_]+", name)
            assert ("8b" in name) != ("16b" in name)
            source, targets, pairs, passed, delta, lo, hi, share, left, right = comparison(doc, name)
            work, method_name = method(name, arm)
            yield dict(
                report=Path(path).stem.removesuffix("_receipt"), arm=name,
                bits=16 if "16b" in name else 8,
                work_screen=work, group=group(work, method_name), method=method_name,
                reported_both_checks="" if passed is None else "pass" if passed else "miss",
                score_source=source, comparison_targets=targets, matched_interface_seeds=pairs,
                candidate_scored_rows=arm["n_scored_pairs"],
                ranked_dockq_delta=delta, low_95=lo, high_95=hi,
                acceptable_delta_pp=share, low_95_pp=left, high_95_pp=right,
                reported_7length_x=arm.get("geomean_7len_vs_stock_x", ""),
                recycles_explicit=setting(arm, "recycles"),
                steps_explicit=setting(arm, "steps"), samples_explicit=setting(arm, "samples"),
                reused_record="yes" if "reused_from" in arm else "",
                flags=json.dumps(arm["flags"]) if "flags" in arm else "",
                settings=json.dumps(arm["env"], sort_keys=True) if "env" in arm else "",
                source=SOURCE + path,
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = list(catalog(args.repo))
    assert len(rows) == len({(r["report"], r["arm"]) for r in rows}) == 163
    with args.output.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()

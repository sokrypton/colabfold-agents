"""Tabulate public FoldRT timing and scoring receipts at a pinned Git revision.
Usage: python3 audit.py /path/to/FoldRT /path/to/output
Python 3.10+ and Git. Reads Git objects. No checkout, network, models, GPU or build."""

import csv
import hashlib
import itertools
import json
import math
import re
import statistics
import subprocess
import sys
from pathlib import Path

RT = "dbebacf93e5430edd6c3131232c2e5b5ae298795"
URL = "https://github.com/nanogenomic/FoldRT/blob/" + RT + "/"
if len(sys.argv) != 3:
    raise SystemExit("Usage: python3 audit.py /path/to/FoldRT /path/to/output")
SOURCE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
sources = {}


def git(*args):
    return subprocess.check_output(["git", "-C", str(SOURCE), *args])


def read(path):
    content = git("show", RT + ":" + path)
    sources[path] = {
        "path": path,
        "bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
        "url": URL + path,
    }
    return content.decode()


def receipt(name):
    return json.loads(read("receipts/" + name + "_receipt.json"))


def writecsv(name, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def writejson(name, content):
    (OUT / name).write_text(
        json.dumps(content, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def require(ok, context):
    if not ok:
        raise ValueError(context)


def ratio(num, den):
    return round(num / den, 9)


def gm(values):
    return statistics.geometric_mean(values)


def compact(x):
    return json.dumps(x, separators=(",", ":"), sort_keys=True)


# This audit uses published numbers, not independent device measurements.
README = read("README.md").splitlines()
read("LICENSING_NOTES.md")
read("paper/paper.tex")
read("scripts/repro_bench7_strict.sh")
STOCK = "stock_28175e1d"
NAMES = [
    "modal_h100_faster_v6_all6_merged",
    "modal_h100_ef2_419_damped_mog",
    "modal_h100_af2_v3_alpha_pass",
]
J, K, P = map(receipt, NAMES)
# Explicit IDs map the headline table to each record. Never choose a maximum over arms.
ARM = {
    "mol1": ("mg417_t3_e16_l24_8b", "mg41025_t3_e16_l24_16b"),
    "esmfold2": ("mg_4_19_a005_lm_8b", "mg_4_20_a005_lm_16b"),
    "af2": ("tmg_4_16_a003_8b", "tmg_4_17_a005_16b"),
    "chai1": ("mg49_t3_e16_l24_8b", "mg49_t3_e16_l24_16b"),
    "boltz2": ("mg48_t3_e16_l24_8b", "mg48_t3_e16_l24_16b"),
    "esmfold2_fast": ("mg_4_19_a010_lm_8b", "mg_4_20_a005_lm_16b"),
    "rosettafold3": ("mg48_t3_e6_l8_8b", "mg48_t3_e6_l8_16b"),
    "protenix2": ("mg46_t3_e16_l24_8b", "mg46_t3_e16_l24_16b"),
    "openbind0": ("c404_dp_b12_40_geo1_s10s2_8b", "c373_spatt_16b_late0_s4_s2_m110"),
    "opendde": ("mg4421_t3_e16_l24_8b", "mg4522_t3_e16_l24_16b"),
}
roll = []
times = []


def timing(model, n, run, stock, ref, group):
    lengths = run["by_L"]
    require(lengths.keys() == stock["by_L"].keys(), "length coverage " + n)
    require(
        sorted(map(int, lengths))
        == list(range(200, 1001 if model.startswith("esmfold2") else 1401, 200)),
        (model, n),
    )
    speeds = []
    for length, meas in lengths.items():
        st = stock["by_L"][length]
        require(meas["warm_ms"] > 0 and st["warm_ms"] > 0, n)
        for a in (meas, st):
            if "call2_ms" in a:
                require(
                    abs((a["call2_ms"] + a["call3_ms"]) / 2 - a["warm_ms"]) < 0.0011,
                    "bad warm " + n,
                )
        base, mode = st["warm_ms"], meas["warm_ms"]
        speeds.append(base / mode)
        times.append(
            {
                "series": group,
                "model": model,
                "arm": n,
                "tokens": int(length),
                "stock_ms": base,
                "candidate_ms": mode,
                "speed_vs_stock": ratio(base, mode),
                "stock_call2": st.get("call2_ms"),
                "stock_call3": st.get("call3_ms"),
                "call2": meas.get("call2_ms"),
                "call3": meas.get("call3_ms"),
                "reported_passes": meas.get("passes"),
                "source": ref,
            }
        )
    speed = gm(speeds)
    pub = run["geomean_" + str(len(lengths)) + "len_vs_stock_x"]
    require(abs(speed - pub) < 0.00013, (model, n, speed, pub))
    return speed


# The published pass flags are quality decisions only. Workload verdicts below
# apply the ColabFold rules to these named configurations, not arbitrary runs.
# The author confirmed both AF2 switch states and the C-alpha scoring protocol
# at https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8290246463.
AUTHOR = "https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8290246463"


def append(model, arm, prec, timer, rating, source, classification):
    if model == "af2":
        verdict, reason = "fail", "skipped required structure-module updates"
    elif model in ("esmfold2", "esmfold2_fast"):
        verdict, reason = "separate", "coarser trunk token grid"
    else:
        require(model in J["models"], model)
        verdict, reason = "fail", "skipped fresh denoiser evaluations"
    row = rating[arm]
    ci = row["ci"]
    require(row["n"] == ci["n"] == 16 and row["n_bad"] == 0, model + " panel")
    require(
        row["pass"] == ci["passes_minus_0p02"] == (ci["ci95_lo"] >= -0.020), model + " non-OB0 gate"
    )
    s = timing(model, arm, timer[arm], timer[STOCK], source, "headline")
    basenames = [v for v in timer if v.startswith("faster_") and v.endswith("_8b")]
    if prec == 8 and len(basenames) == 1:
        control = timer[basenames[0]]["by_L"]
        rel = gm(control[l]["warm_ms"] / v["warm_ms"] for l, v in timer[arm]["by_L"].items())
    else:
        rel = None
    roll.append(
        {
            "model": model,
            "precision_bits": prec,
            "arm": arm,
            "mechanism": classification,
            "workload_verdict": verdict,
            "workload_reason": reason,
            "speed_vs_stock": round(s, 6),
            "speed_vs_8b_faster_in_record": round(rel, 5) if rel else None,
            "n_lengths": len(timer[arm]["by_L"]),
            "individual_warm_calls_in_table": False,
            "metric": "C-alpha crystal lDDT as reported",
            "n_targets": row["n"],
            "quality_delta": ci["mean_delta"],
            "quality_lo": ci["ci95_lo"],
            "quality_hi": ci["ci95_hi"],
            "reported_pass": row["pass"],
            "per_target_in_named_record": len(row.get("per_target", {})),
            "source": source,
        }
    )


for model, arms in ARM.items():
    if model == "openbind0":
        continue
    if model in J["models"]:
        c = J["models"][model]
        tr, sc, src, why = c["timing_7len"], c["crystal_16"], NAMES[0], "multigrid + step reuse"
    elif model in K["models"]:
        c = K["models"][model]
        tr, sc, src, why = (
            c["timing_5len"],
            c["crystal_16"],
            NAMES[1],
            "multigrid, coarser token grid",
        )
    else:
        require(model == "af2", model)
        tr, sc, src, why = (
            P["af2_7len"],
            P["af2_crystal_16"],
            NAMES[2],
            "multigrid + structure-module bypass (author confirmed)",
        )
    for prec, n in zip((8, 16), arms):
        append(model, n, prec, tr, sc, src, why)
# OpenBind-0 comparison arms. Select the stock window actually used for each speed.
pa = "patches/foldrt_warp_"
v9 = read(pa + "c404_v9_geoflow_kaf_diffpair.patch")
v8 = read(pa + "c375_2stage_teacache_v8.patch")
read("patches/foldrt_faster_b91d_mg_teacache_v6.patch")
for code in [v9, v8]:
    require(
        "len % bSteps" in code and "bodyStep % teaStride" in code and "addCut(fine8ACut)" in code,
        "graph span implementation changed",
    )
armsets = {
    "c404_v9_wave2": [
        ("c404_dense_ctrl_8b", "WARP-derived dense control"),
        ("c404_dp_b12_40_pure_8b", "block replay"),
        ("c404_geo1_s10s2_rho075_l24_8b", "step reuse"),
        (ARM["openbind0"][0], "block replay + step reuse"),
    ],
    "c404_v9_wave3": [
        ("c404_dp_b12_40_r9_geo1_s10s2_8b", "block replay + step reuse + fewer recycles"),
        ("c404_dp_b12_40_geo1_s10s2_16b", "block replay + step reuse"),
    ],
    "c375_v8_2stage": [
        ("c375_spatt_16b_strict", "sparse control"),
        ("c373_spatt_16b_strict_late0", "sparse, late disabled"),
        (ARM["openbind0"][1], "sparse + step reuse"),
    ],
    "f06a_v7_dense": [("wh_dense_strict_8b", "WARP-derived dense control")],
}
work = []
segments = []


def count(env, r, n):
    # Count the block loop from modeForPass. This is conditional on the path executing.
    dp = env.get("AF3_FOLDRT_DIFFPAIR") == "1"
    modes = []
    for p in range(r + 1):
        mode = 0
        if dp:
            first = int(env["AF3_FOLDRT_DIFFPAIR_START"])
            mask = int(env["AF3_FOLDRT_DIFFPAIR_MASK"], 0)
            if first <= p < r:
                if mask & (1 << p):
                    mode = 2
                elif p == first or mask & (1 << (p + 1)):
                    mode = 1
        modes.append(mode)
    width = int(env["AF3_FOLDRT_DIFFPAIR_B1"]) - int(env["AF3_FOLDRT_DIFFPAIR_B0"]) if dp else 0
    blocks = (r + 1) * 48 - modes.count(2) * width
    out = {
        "mask": env.get("AF3_FOLDRT_DIFFPAIR_MASK"),
        "pass_modes": " ".join(map(str, modes)),
        "block_total": (r + 1) * 48,
        "scheduled_fresh_blocks_if_eligible": blocks,
    }
    if not any(k.startswith(("AF3_FOLDRT_GEO", "AF3_FOLDRT_TEACACHE")) for k in env):
        return dict(out, eager_fresh=200, graph_min_fresh=200, example_graph_fresh=200)
    geo = "AF3_FOLDRT_GEOFLOW" in env
    prefix = "AF3_FOLDRT_" + ("GEOFLOW" if geo else "TEACACHE")
    a, m, b = (
        int(env[prefix + "_EARLY"]) + 1,
        int(env[prefix + "_MID"]),
        201 - int(env[prefix + "_LATE"]),
    )
    s1 = int(env[prefix + ("_S1" if geo else "")])
    s2 = int(env[prefix + ("_S2" if geo else "2")])
    require(2 <= a < m < b <= 201, (n, a, m, b))

    def schedule(cuts, kind):
        q = sorted({1, a, m, b, 201, *cuts})
        fresh = 0
        for st, end in itertools.pairwise(q):
            size = end - st
            stride = s1 if a <= st < m else s2 if m <= st < b else 1
            full, rem = divmod(size, stride)
            live = math.ceil(size / stride) if kind == "eager" else full + rem
            segments.append(
                {
                    "arm": n,
                    "schedule": kind,
                    "first_step": st,
                    "last_inclusive": end - 1,
                    "span_steps": size,
                    "stride": stride,
                    "remainder": rem,
                    "fresh": live,
                    "carried": size - live,
                }
            )
            fresh += live
        return fresh

    return dict(
        out,
        eager_fresh=schedule([], "eager"),
        graph_min_fresh=schedule([], "graph minimum without extra cuts"),
        example_graph_fresh=schedule([93, 161], "graph example, cuts at 93 and 161"),
    )


for prefix, queries in armsets.items():
    sn = "foldbench_official_88tgt_6seed_ob0_" + prefix
    tn = "modal_h100_ob0_" + prefix + "_7len"
    scores = receipt(sn)
    timed = receipt(tn)
    t = timed["timing_7len"]["timing_7len"]
    require(scores["binary_sha16"] == timed["build"]["sha16"], "build " + prefix)
    for arm, mechanism in queries:
        q = scores["arms"][arm]
        c = scores["official_compare_py"][arm + "__vs__" + STOCK]
        require(q["env"] == t[arm]["env"] and q["flags"] == t[arm]["flags"], "flags " + arm)
        require(q["by_L"] == t[arm]["by_L"], "time rows " + arm)
        second = arm.startswith("c373_")
        st = timed["timing_7len_wave2_stock"] if second else t[STOCK]
        headline = arm in ARM["openbind0"]
        spd = timing("openbind0", arm, t[arm], st, tn, "headline" if headline else "comparison")
        recycles = t[arm].get("recycles", 10)
        require(q.get("recycles", 10) == recycles, "recycle mismatch")
        text = c["compare_py_output"]
        m = re.search(r"(\d+) seeds, (\d+) targets, (\d+) interface pairs", text)
        require(m is not None, arm)
        seeds, stocktargets, matched = map(int, m.groups())
        require(
            c["both_pass"] == ((c["ci_lo"] > -0.02) and (c["share_ci_lo"] > -2)), arm + " check"
        )
        counts = count(q["env"], recycles, arm)
        violations = []
        if counts["eager_fresh"] < 200:
            violations.append("skipped fresh denoiser evaluations")
        if counts["scheduled_fresh_blocks_if_eligible"] < counts["block_total"]:
            violations.append("replayed live block updates")
        if recycles != 10:
            violations.append("changed recycle count")
        row = {
            "model": "openbind0",
            "arm": arm,
            "precision_bits": 16 if "--no-fp8" in q["flags"] else 8,
            "mechanism": mechanism,
            "workload_verdict": "fail" if violations else "full counts",
            "workload_reason": ", ".join(violations) or "no scheduled work removed",
            "speed_vs_stock": round(spd, 6),
            "n_lengths": 7,
            "individual_warm_calls_in_table": True,
            "metric": "ranked DockQ, plus share at 0.23",
            "n_targets": q["n_ok"],
            "quality_delta": c["delta_dq"],
            "quality_lo": c["ci_lo"],
            "quality_hi": c["ci_hi"],
            "share_delta_pp": c["share_delta_pp"],
            "share_lo_pp": c["share_ci_lo"],
            "share_hi_pp": c["share_ci_hi"],
            "reported_pass": c["both_pass"],
            "source": sn,
        }
        if headline:
            roll.append(row)
        work.append(
            dict(
                **row,
                stock_window=2 if second else 1,
                recycles=recycles,
                **counts,
                seeds=seeds,
                targets_in_compare_log=stocktargets,
                matched=matched,
                scored=q["n_scored_pairs"],
                flags=" ".join(q["flags"]),
                env=compact(q["env"]),
                binary=scores["binary_sha16"],
                timing=tn,
            )
        )
for r in roll:
    line = 53 + list(ARM).index(r["model"])
    r["readme_line"] = line
    listed = re.findall(r"([0-9]+[.][0-9]+)×", README[line - 1].split("|")[4])
    require(
        any(abs(float(v) - r["speed_vs_stock"]) < 0.00506 for v in listed),
        (line, r["speed_vs_stock"], listed),
    )
    r["readme_speed"] = min(listed, key=lambda v: abs(float(v) - r["speed_vs_stock"]))
require(len(roll) == 20, "need ten models at each precision")
require(
    len(times) == 188 and sum(v["series"] == "headline" for v in times) == 132, "timing coverage"
)
roll.sort(key=lambda r: (r["readme_line"], r["precision_bits"]))
require(sum(r["workload_verdict"] == "fail" for r in roll) == 16, "headline exclusions")
require(sum(r["workload_verdict"] == "separate" for r in roll) == 4, "coarse-grid entries")
require(sum(r["workload_verdict"] == "fail" for r in work) == 6, "OpenBind-0 exclusions")
require(
    sum(r["workload_verdict"] == "full counts" and r["reported_pass"] for r in work) == 2,
    "OpenBind-0 controls",
)
writecsv("all-models.csv", roll)
writecsv("work-by-length.csv", times)
writecsv("ob0-rules.csv", work)
writecsv("phase-counts.csv", segments)
writecsv("work-sources.csv", sorted(sources.values(), key=lambda d: d["path"]))
values = {}
for prec in (8, 16):
    rows = [r for r in roll if r["precision_bits"] == prec]
    s = gm(r["speed_vs_stock"] for r in rows)
    require(round(s, 2) == {8: 5.54, 16: 4.21}[prec], s)
    values[str(prec)] = {
        "geomean": round(s, 6),
        "models": len(rows),
        "reported_passes": sum(r["reported_pass"] for r in rows),
    }
print(values)
writejson(
    "work-summary.json",
    {
        "source": RT,
        "reported_headlines": values,
        "protocol_and_af2_switch_source": AUTHOR,
        "reported_pass_scope": "Reported quality only. See workload_verdict and workload_reason.",
        "n_length_rows": len(times),
        "note": "Warm arithmetic only. Counts inferred from configuration and control flow, no trace or independent run.",
    },
)
for row in work:
    print(
        row["arm"],
        row["scheduled_fresh_blocks_if_eligible"],
        row["eager_fresh"],
        row["graph_min_fresh"],
        row["example_graph_fresh"],
    )

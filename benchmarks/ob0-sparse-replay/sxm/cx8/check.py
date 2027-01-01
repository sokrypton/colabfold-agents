"""Verify the saved CX8 screening data with Python 3.10+ and no GPU."""
import csv
from math import isclose
from pathlib import Path
from statistics import geometric_mean

ROOT = Path(__file__).resolve().parent


def rows(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    bench = rows("bench7.csv")
    pairs = rows("complex-times.csv")
    traces = rows("masks.csv")
    assert len(bench) == 14 and len(pairs) == 15 and len(traces) == 6
    logs = {r["log_sha256"] for r in bench + pairs + traces}
    assert len(logs) == 35 and all(len(h) == 64 for h in logs)
    for r in bench + pairs:
        assert r["warm_winners_match"] == "1"
        assert int(r["msa_rows"]) == 1024
        assert float(r["call1_ms"]) > 0
        warm = (float(r["call2_ms"]) + float(r["call3_ms"])) / 2
        assert isclose(warm, float(r["warm_ms"]), abs_tol=1e-6)
    refs = {(r["tokens"], r["job_sha256"], float(r["stock_ms"])) for r in rows("../cx4-bench7.csv")}
    for mode in ("dense", "spatt"):
        group = [r for r in bench if r["mode"] == mode]
        assert sorted(int(r["tokens"]) for r in group) == list(range(200, 1401, 200))
        for r in group:
            assert (r["tokens"], r["job_sha256"], float(r["stock_ms"])) in refs
            assert isclose(float(r["speedup"]), float(r["stock_ms"]) / float(r["warm_ms"]))
        results = [geometric_mean(float(r["stock_ms"]) / float(r[key]) for r in group)
                   for key in ("warm_ms", "call2_ms", "call3_ms")]
        print("Single chain", mode, "warm, second and third", *(f"{v:.6f}x" for v in results))

    jobs = {r["target"].split("-")[0]: r for r in rows("../cx4-routes.csv")}
    masks = {r["target"]: r for r in traces}
    assert len(masks) == len(traces)
    assert set(masks) == {r["target"] for r in pairs} | {"single_1000"}
    for r in traces:
        tiles = int(r["key_tiles"])
        assert tiles == (int(r["tokens"]) + 63) // 64 and int(r["trunk_trace_calls"]) > 0
        assert 0 < float(r["avg_kept"]) < tiles
        pct = 100 * (1 - float(r["avg_kept"]) / tiles)
        assert isclose(pct, float(r["omitted_tiles_pct"]), abs_tol=0.051)
        assert 0 < float(r["masks_with_skip_pct"]) <= 100
    names = ("dense", "spatt_cx8", "spatt_cx0")
    totals = dict.fromkeys(names, 0.0)
    ratios = []
    for target in sorted(masks.keys() - {"single_1000"}, key=lambda t: int(masks[t]["tokens"])):
        group = {r["mode"]: r for r in pairs if r["target"] == target}
        assert group.keys() == totals.keys()
        assert len({r["job_sha256"] for r in group.values()}) == 1
        assert {r["tokens"] for r in group.values()} == {masks[target]["tokens"]}
        assert jobs[target]["loaded_tokens"] == masks[target]["tokens"]
        assert int(jobs[target]["polymer_chains"]) > 1
        d, new, old = [float(group[k]["warm_ms"]) for k in names]
        for key in ("call2_ms", "call3_ms"):
            assert float(group["spatt_cx8"][key]) < float(group["dense"][key])
        ratios.append(new / d)
        for key in names:
            totals[key] += float(group[key]["warm_ms"])
        print(target, f"{d:.2f}", f"{new:.2f}", f"{old:.2f}", f"{new/d-1:+.2%}",
              "sampled tile omission", masks[target]["omitted_tiles_pct"] + "%")
    d, new, old = totals.values()
    print("Total ms, dense / repair / earlier policy", *(f"{n:.2f}" for n in (d, new, old)))
    print("Change versus dense", f"{new/d-1:+.2%}", "versus earlier policy", f"{new/old-1:+.2%}")
    print("Geometric mean change versus dense", f"{geometric_mean(ratios)-1:+.2%}")


if __name__ == "__main__":
    main()

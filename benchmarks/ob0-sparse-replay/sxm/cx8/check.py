"""Verify the saved CX8 screening data and the C428 chart update with Python 3.10+ and no GPU."""
import csv
from math import isclose
from pathlib import Path
from statistics import geometric_mean

ROOT = Path(__file__).resolve().parent


def rows(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def official(refs):
    calls = [r for r in rows("../../../ob0-warp-calls.csv") if r["commit"] == "C428"]
    checks = rows("official-output-checks.csv")
    files = rows("official-output-hashes.csv")
    assert len(calls) == len(checks) == 14 and len(files) == 14 * 19
    checks = {(r["recipe"], r["tokens"]): r for r in checks}
    assert len(checks) == 14 and len({r["log_sha256"] for r in calls}) == 14

    suffixes = {".pdb", "_ranking_scores.csv", "_confidences.json", "_summary_confidences.json"}
    suffixes.update(f"_sample{i}{k}" for i in range(5) for k in
                    (".pdb", "_confidences.json", "_summary_confidences.json"))
    layout = dict(sha="390e2ee85963280feb849e72536b47f7b76ae194", precision_bits="8",
                  level="2", device="H100 SXM", reference="28175e1d", recycles="10", steps="200",
                  samples="5", redos="0", warm_pdb_match="yes",
                  binary_sha256="55f5709053fbbf172ea06605e86122b272f3c1ca6028a41b2dc964fdc1297c41")
    for mode in ("dense", "spatt"):
        group = [r for r in calls if r["recipe"] == mode]
        assert sorted(int(r["tokens"]) for r in group) == list(range(200, 1401, 200))
        for r in group:
            key = (mode, r["tokens"])
            assert all(r[k] == v for k, v in layout.items())
            assert (r["tokens"], r["job_sha256"], float(r["stock_ms"])) in refs
            assert all(float(r[f"call_{i}_ms"]) > 0 for i in (1, 2, 3))
            warm = (float(r["call_2_ms"]) + float(r["call_3_ms"])) / 2
            assert isclose(warm, float(r["warm_ms"]))
            assert isclose(float(r["speedup"]), float(r["stock_ms"]) / warm)
            c = checks[key]
            assert c["log_sha256"] == r["log_sha256"] and c["selected"] == r["top_sample"]
            selected = c["selected"]
            out = {x["suffix"]: x for x in files if (x["recipe"], x["tokens"]) == key}
            assert set(out) == suffixes and int(c["files_compared"]) == len(out)
            for h in out.values():
                a, b = h["call_2_sha256"], h["call_3_sha256"]
                assert a == b and len(a) == 64 and set(a) <= set("0123456789abcdef")
            for i in (2, 3):
                field = f"call_{i}_sha256"
                assert out[".pdb"][field] == out[f"_sample{selected}.pdb"][field] == c[f"call_{i}_pdb_sha256"]
        results = [geometric_mean(float(r["stock_ms"]) / float(r[k]) for r in group)
                   for k in ("warm_ms", "call_2_ms", "call_3_ms")]
        print("C428", mode, "warm, second and third", *(f"{v:.6f}x" for v in results))
    print("Matching warm output pairs", len(files))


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

    official(refs)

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

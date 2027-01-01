"""Recompute the separate OpenBind-0 H100 SXM comparisons with NumPy."""
import csv
import math
from collections import defaultdict
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parent
SEEDS = set(range(50, 56))
CUTOFF = 0.23
BUILDS = ("c407", "c413", "cx4")


def rows(name):
    with (ROOT / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_scores(filename):
    data = defaultdict(dict)
    ranks = {}
    for row in rows(filename):
        arm, target, seed = row["build"], row["target"], int(row["seed"])
        key = target, row["chain1"], row["chain2"], seed
        scores = tuple(float(row[f"q{i}"]) for i in range(5))
        ranking = tuple(float(row[f"rank{i}"]) for i in range(5))
        assert all(0 <= score <= 1 for score in scores)
        assert all(math.isfinite(r) for r in ranking)
        winner = max(range(5), key=ranking.__getitem__)
        assert winner == int(row["winner"])
        assert ranks.setdefault((arm, target, seed), ranking) == ranking
        assert seed in SEEDS and key not in data[arm]
        data[arm][key] = (scores[winner], scores)

    return dict(data)


def observations():
    data = load_scores("scores.csv")
    coverage = rows("coverage.csv")
    assert len(coverage) == len({r["target"] for r in coverage}) == 88
    assert set(data) == {"stock"} | {f"{build}_{mode}" for build in BUILDS for mode in ("dense", "sparse")}
    for arm, cells in data.items():
        column = arm.split("_")[0]
        assert {k[0] for k in cells} == {r["target"] for r in coverage if r[column] == "scored"}
        assert len(cells) == {"stock": 792, "c407": 792, "c413": 810, "cx4": 810}[column]
        assert len(cells) == len({k[:3] for k in cells}) * len(SEEDS)
    for build in BUILDS:
        assert data[build + "_dense"].keys() == data[build + "_sparse"].keys()
    return data


def compare(ref, test, keys, all_samples):
    # One bootstrap unit per target, keeping both settings and all seeds together.
    blocks = defaultdict(lambda: np.zeros(5))
    for k in sorted(keys):
        left = ref[k][1] if all_samples else [ref[k][0]]
        if k in test:
            right = test[k][1] if all_samples else [test[k][0]]
        else:
            right = [None] * len(left)
        group = blocks[k[0]]
        for a, b in zip(left, right, strict=True):
            group[2:] += [1, a >= CUTOFF, b is not None and b >= CUTOFF]
            if b is not None:
                group[:2] += [1, b - a]

    a = np.array(list(blocks.values()))
    n, diff, judged, before, after = a.sum(axis=0)
    rng = np.random.default_rng(0)
    draws = np.vstack([a[rng.integers(len(a), size=(1000, len(a)))].sum(axis=1) for _ in range(20)])
    paired = draws[draws[:, 0] > 0]
    means = paired[:, 1] / paired[:, 0]
    shares = (draws[:, 4] - draws[:, 3]) * 100 / draws[:, 2]
    low, high = np.percentile(means, [2.5, 97.5])
    slo, shi = np.percentile(shares, [2.5, 97.5])
    return dict(targets=len(a), paired=int(n), judged=int(judged), mean=diff / n,
                mean_low=low, mean_high=high, hits_before=int(before), hits_after=int(after),
                change_pp=100 * (after - before) / judged, low_pp=slo, high_pp=shi)


def comparisons(data):
    for build in BUILDS:
        stock, dense, sparse = data["stock"], data[build + "_dense"], data[build + "_sparse"]
        common = stock.keys() & dense.keys() & sparse.keys()
        assert len(common) == {"c407": 774, "c413": 792, "cx4": 792}[build]
        for each in (False, True):
            mode = "all_five" if each else "ranked"
            for subset in ("reference", "common"):
                changes = []
                for name, a, b in [("dense-stock", stock, dense), ("sparse-stock", stock, sparse),
                                   ("sparse-dense", dense, sparse)]:
                    result = compare(a, b, common if subset == "common" else a.keys(), each)
                    changes.append(result["mean"])
                    yield dict(build=build, mode=mode, scope=subset, comparison=name, **result)
                if subset == "common":
                    assert math.isclose(changes[0] + changes[2], changes[1], abs_tol=1e-12)


def cross_seed_check(stock, trial):
    # Scores stay fixed. The checks below ask whether the same interface
    # appears among other samples, keeping its target and chains together.
    assert stock.keys() <= trial.keys()

    def hits(cells):
        return {k for k in stock if cells[k][0] >= CUTOFF}

    before, after = hits(stock), hits(trial)
    lost, gained = before - after, after - before
    absent = {k for k in lost if max(trial[k][1]) < CUTOFF}
    assert (len(lost), len(gained), len(absent)) == (22, 20, 9)
    assert len({k[:3] for k in absent}) == 6
    assert sum(any((*k[:3], s) in after for s in SEEDS) for k in absent) == 8
    assert all(any(max(trial[(*k[:3], s)][1]) >= CUTOFF for s in SEEDS) for k in absent)
    left, right = ({k[:3] for k in group} for group in (before, after))
    assert (len(left), len(right), len(left & right)) == (96, 96, 94)
    print("Ranked hits lost and gained", len(lost), len(gained))


def late_comparisons(data):
    late = load_scores("late16.csv")
    assert set(late) == {"late16"}
    default, trial = data["c413_sparse"], late["late16"]
    assert trial.keys() == default.keys()
    cross_seed_check(data["stock"], trial)
    runs = rows("late16-routes.csv")
    by_target = {r["target"]: r for r in runs}
    assert len(by_target) == len(runs) == 88
    assert set(by_target) == {r["target"] for r in rows("coverage.csv")}
    active = {t for t, r in by_target.items() if int(r["trunk_calls"]) > 0}
    assert len(active) == 29
    for comparison, ref in (("stock", data["stock"]), ("c413_sparse", default)):
        subsets = {
            "all": set(ref),
            "traced": {k for k in ref if k[0] in active},
            "no_trunk_trace": {k for k in ref if k[0] not in active},
            "without_8wt6": {k for k in ref if k[0] != "8wt6-assembly1"},
        }
        for subset, keys in subsets.items():
            for each in (False, True):
                mode = "all_five" if each else "ranked"
                yield dict(reference=comparison, scope=subset, mode=mode,
                           **compare(ref, trial, keys, each))


def followup():
    values = defaultdict(dict)
    ranks = defaultdict(dict)
    for r in rows("8wt6.csv"):
        arm = r["arm"].split("-")[2]
        key = arm, int(r["seed"]), r["interface"]
        assert arm in ("dense", "spatt") and 101 <= key[1] <= 116
        assert r["target"] == "8wt6-assembly1"
        sample = int(r["sample"])
        assert sample not in values[key]
        values[key][sample] = float(r["dockq"])
        ranked = float(r["rank"]), int(r["selected"])
        assert ranks[key[:2]].setdefault(sample, ranked) == ranked
    assert len(values) == 160 and len(ranks) == 32
    for arm in ("dense", "spatt"):
        selected = []
        for key, scores in values.items():
            if key[0] != arm:
                continue
            rank = ranks[key[:2]]
            assert set(scores) == set(range(5))
            best = max(range(5), key=lambda i: rank[i][0])
            assert [i for i in rank if rank[i][1]] == [best]
            selected.append(scores[best])
        assert len(selected) == 80
        print("8wt6 seeds 101–116", arm, f"{np.mean(selected):.5f}")


def verify(actual, filename):
    for row, expected in zip(actual, rows(filename), strict=True):
        assert row.keys() == expected.keys()
        for k, v in row.items():
            if isinstance(v, str):
                assert v == expected[k]
            else:
                assert math.isclose(v, float(expected[k]), abs_tol=1e-8)
        if row["scope"] in ("reference", "all") and row["mode"] == "ranked":
            label = (row["build"], row["comparison"]) if "build" in row else ("late16", row["reference"])
            print(*label, f"{row['mean']:+.5f}", f"[{row['mean_low']:+.5f}, {row['mean_high']:+.5f}]",
                  f"{row['hits_before']} -> {row['hits_after']} of {row['judged']}")


def cx4_routes(data):
    """Use loaded token counts. Report the first disqualifying condition once."""
    records = rows("cx4-routes.csv")
    coverage = {r["target"]: r for r in rows("coverage.csv")}
    routes = {}
    for r in records:
        t = r["target"]
        n, jobs = int(r["loaded_tokens"]), int(r["jobs"])
        assert n == int(coverage[t]["actual_tokens"]) and t not in routes
        assert int(r["polymer_chains"]) > 1 and jobs == len(SEEDS)
        assert r["msa_warning"] in ("0", "1")
        trunk = int(r["trunk_trace_calls"]) > 0
        confidence = int(r["confidence_trace_calls"]) > 0
        assert trunk == (577 <= n <= 2048 and not int(r["msa_warning"]))
        assert not confidence or trunk
        if trunk:
            route = "both" if confidence else "trunk"
        elif n < 577:
            route = "under_577"
        elif n > 2048:
            route = "over_2048"
        else:
            route = "msa_support"
        assert r["route"] == route
        routes[t] = route
        if not trunk:
            assert int(r["jobs_equal_to_dense"]) == jobs
        if int(r["trunk_retries_per_arm"]):
            assert t == "7uyn-assembly1" and coverage[t]["cx4"] == "no interface score"

    assert routes.keys() == coverage.keys()
    assert sum(int(r["trunk_retries_per_arm"]) for r in records) == 6
    assert sum(int(r["jobs_equal_to_dense"]) for r in records) == 324
    expected = {"under_577": 48, "over_2048": 1, "msa_support": 4, "trunk": 15, "both": 20}
    assert {k: list(routes.values()).count(k) for k in expected} == expected
    stock, dense, sparse = data["stock"], data["cx4_dense"], data["cx4_sparse"]
    common = stock.keys() & dense.keys() & sparse.keys()
    groups = {"active": {"trunk", "both"}, "inactive": {"under_577", "over_2048", "msa_support"},
              "trunk": {"trunk"}, "both": {"both"}}
    for group, kinds in groups.items():
        keys = {k for k in common if routes[k[0]] in kinds}
        if group == "inactive":
            assert all(dense[k] == sparse[k] for k in keys)
        for each in (False, True):
            for name, a, b in (("dense-stock", stock, dense), ("sparse-stock", stock, sparse),
                               ("sparse-dense", dense, sparse)):
                yield dict(build="cx4", mode="all_five" if each else "ranked", scope=group,
                           comparison=name, **compare(a, b, keys, each))


def cx4_times():
    trials = rows("cx4-bench7.csv")
    assert len(trials) == 14
    reference = {(r["tokens"], r["job_sha256"], float(r["stock_ms"]))
                 for r in rows("../../ob0-warp-calls.csv")
                 if r["recipe"] == "dense" and r["precision_bits"] == "8" and r["reference"] == "28175e1d"}
    for mode, expected in (("dense", 3.4014872), ("spatt", 3.8808004)):
        group = [r for r in trials if r["mode"] == mode]
        assert sorted(int(r["tokens"]) for r in group) == list(range(200, 1401, 200))
        ratios = []
        for r in group:
            assert (r["tokens"], r["job_sha256"], float(r["stock_ms"])) in reference
            mean = (float(r["call_2_ms"]) + float(r["call_3_ms"])) / 2
            assert math.isclose(mean, float(r["warm_ms"]))
            ratios.append(float(r["stock_ms"]) / mean)
            assert math.isclose(ratios[-1], float(r["speedup"]), abs_tol=1e-9)
            assert len(r["log_sha256"]) == 64
            if mode == "spatt":
                assert len(r["trace_sha256"]) == 64
                assert (int(r["separate_trunk_trace_calls"]) > 0) == (int(r["tokens"]) >= 600)
            else:
                assert not r["separate_trunk_trace_calls"] and not r["trace_sha256"]
        gm = math.prod(ratios) ** (1 / len(ratios))
        assert math.isclose(gm, expected, abs_tol=1e-7)
        print(f"CX4 single-chain {mode} {gm:.4f}x")


def main():
    data = observations()
    verify(comparisons(data), "summary.csv")
    verify(cx4_routes(data), "cx4-by-route.csv")
    cx4_times()
    verify(late_comparisons(data), "late16-summary.csv")
    followup()
    print("All comparisons verified.")


if __name__ == "__main__":
    main()

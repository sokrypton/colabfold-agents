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


def main():
    data = observations()
    verify(comparisons(data), "summary.csv")
    verify(late_comparisons(data), "late16-summary.csv")
    followup()
    print("All comparisons verified.")


if __name__ == "__main__":
    main()

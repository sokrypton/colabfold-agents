"""Recheck the C434 8-bit dense panel, ranked first and all five samples separately."""
import csv
import hashlib
import io
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DIGEST = "ced5b3ea272d1bed9195c501096ab99146cdea19087f5dbd205a32ebad6de2c6"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(file):
    with (ROOT / file).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def read_scores(rows, build):
    scores, ranks = {}, {}
    for r in rows:
        if build and r["build"] != build:
            continue
        target, seed = r["target"], int(r["seed"])
        key = target, r["chain1"], r["chain2"], seed
        rank = tuple(float(r[f"rank{i}"]) for i in range(5))
        picked = max(range(5), key=lambda i: rank[i])
        require(key not in scores and seed in range(50, 56), f"Unexpected key {key}")
        require(all(np.isfinite(rank)) and picked == int(r["winner"]), f"Ranking at {key}")
        require(ranks.setdefault((target, seed), rank) == rank, f"Inconsistent ranks at {key}")
        values = np.array([float(r[f"q{i}"]) for i in range(5)])
        require(np.all((0 <= values) & (values <= 1)), f"Invalid DockQ at {key}")
        scores[key] = np.r_[values[picked], values]
    return scores, ranks


def summary(panel, counts, mode, base, dense):
    n = panel.sum(axis=1) * base.shape[1]
    diff = np.column_stack(((dense - base).sum(axis=1),
                            100 * ((dense >= .23).sum(axis=1) - (base >= .23).sum(axis=1))))
    changes = panel @ diff
    points = changes.sum(axis=0) / n.sum()
    draws = (counts @ changes) / (counts @ n)[:, None]
    limits = np.percentile(draws, [2.5, 97.5], axis=0)
    return dict(commit="C434", precision_bits=8, setting="dense", selection=mode,
                targets=len(n), interfaces=132, seeds=6, matched=base.size, judged=base.size,
                hits_before=int((base >= .23).sum()), hits_after=int((dense >= .23).sum()),
                stock_mean=base.mean(), dense_mean=dense.mean(),
                mean=points[0], mean_low=limits[0, 0], mean_high=limits[1, 0],
                change_pp=points[1], low_pp=limits[0, 1], high_pp=limits[1, 1],
                mean_clears=bool(limits[0, 0] > -.02), share_clears=bool(limits[0, 1] > -2))


def joint_rows(keys, stock, trial, dense):
    """Evaluate all interfaces of a target on one physical pose at a time."""
    groups = {}
    for key in keys:
        groups.setdefault((key[0], key[-1]), []).append(key)
    rows = []
    for (target, seed), interfaces in sorted(groups.items()):
        if len(interfaces) < 2:
            continue
        row = dict(target=target, seed=seed, interfaces=len(interfaces))
        for name, (scores, ranks) in zip(("stock", "c417", "c434"), (stock, trial, dense)):
            rank = ranks[target, seed]
            order = sorted(range(5), key=lambda j: -rank[j])
            passes = np.all([scores[key][1:] >= .23 for key in interfaces], axis=0)
            require(passes[order[0]] == all(scores[key][0] >= .23 for key in interfaces),
                    f"Joint pick mismatch at {target}, seed {seed}")
            hit = next((j for j in order if passes[j]), None)
            row[name + "_pick"] = order[0]
            row[name + "_passes"] = int(passes.sum())
            row[name + "_position"] = "" if hit is None else order.index(hit) + 1
            row[name + "_margin"] = "" if hit is None else rank[order[0]] - rank[hit]
        rows.append(row)
    require(len(rows) == 180 and len({r["target"] for r in rows}) == 30,
            "Multi-interface coverage changed")
    for name in ("stock", "c417", "c434"):
        print("Joint passes", name, "native / available / all",
              sum(r[name + "_position"] == 1 for r in rows),
              sum(r[name + "_passes"] > 0 for r in rows),
              sum(r[name + "_passes"] for r in rows))
    return rows


def run():
    raw = (HERE / "scores.csv").read_text(encoding="utf-8")
    require(hashlib.sha256(raw.encode()).hexdigest() == DIGEST, "Changed dense inputs")
    dense, dense_ranks = read_scores(csv.DictReader(io.StringIO(raw)), None)
    prev = read("ob0-sparse-replay/sxm/scores.csv")
    stock, stock_ranks = read_scores(prev, "stock")
    trial, trial_ranks = read_scores(prev, "cx4_dense")
    require(len(dense) == 810 and dense.keys() == trial.keys(), "Unexpected dense panel")
    require(stock.keys() <= dense.keys() and len(stock) == 792, "Key mismatch")
    require({k[0] for k in dense.keys() - stock.keys()} == {"8x5v-assembly1"}, "Coverage changed")
    keys = sorted(stock)
    names = sorted({k[0] for k in keys})
    require(len(names) == 85 and len({k[:3] for k in keys}) == 132, "Scored panel mismatch")
    group = {r["target"]: r["group"] for r in read("ob0-stock-difficulty.csv")}
    idx = {t: i for i, t in enumerate(names)}
    panel = np.eye(len(idx), dtype=int)[[idx[k[0]] for k in keys]].T
    a, b, c = (np.stack([s[k] for k in keys]) for s in (stock, dense, trial))
    draws = np.random.default_rng(0).integers(len(idx), size=(20_000, len(idx)))
    counts = np.stack([np.bincount(row, minlength=len(idx)) for row in draws])
    result = [summary(panel, counts, label, a[:, p], b[:, p])
              for label, p in (("ranked", slice(0, 1)), ("all5", slice(1, 6)))]
    ref, test = a[:, 0], b[:, 0]
    lost, gained = (ref >= .23) & (test < .23), (ref < .23) & (test >= .23)
    some = (b[:, 1:] >= .23).any(axis=1)
    ranked_keys = {k[:3] for k, ok in zip(keys, test >= .23) if ok}
    any_keys = {k[:3] for k, ok in zip(keys, some) if ok}
    reranked = np.array([k[:3] in ranked_keys for k in keys])
    recovered = np.array([k[:3] in any_keys for k in keys])
    print("No ranked recovery:", [k for k, miss in zip(keys, lost & ~reranked) if miss])
    print("Losses, gains, alternate sample, another ranked seed, any sample:",
          *(int(mask.sum()) for mask in (lost, gained, lost & some, lost & reranked, lost & recovered)))
    print("Targets with different ranked hit counts vs the C417 trial:",
          [t for t, change in zip(names, panel @ ((test >= .23).astype(int) - (c[:, 0] >= .23))) if change])
    totals = np.array([(test - ref).sum(), int(gained.sum()) - int(lost.sum())])
    split_check(idx, {k: v[0] for k, v in stock.items()}, counts, totals)
    by_target = []
    for t in names:
        j = panel[idx[t]].astype(bool)
        by_target.append(dict(target=t, group=group[t], pairs=int(j.sum()),
                              stock_sum=ref[j].sum(), dense_sum=test[j].sum(),
                              stock_hits=int((ref[j] >= .23).sum()), dense_hits=int((test[j] >= .23).sum()),
                              lost=int(lost[j].sum()), gained=int(gained[j].sum()),
                              recovered_same_seed=int((lost & some)[j].sum()),
                              recovered_other_ranked=int((lost & reranked)[j].sum()),
                              recovered_any=int((lost & recovered)[j].sum())))
    for level in sorted({group[t] for t in names}):
        j = np.array([group[k[0]] == level for k in keys])
        print(f"{level:12} {len({k[0] for k, flag in zip(keys, j) if flag}):2d} targets, "
              f"{j.sum():3d} pairs, mean change {(test[j] - ref[j]).mean():+.6f}, "
              f"hit difference {(test[j] >= .23).sum() - (ref[j] >= .23).sum():+.0f}")
    joint = joint_rows(keys, (stock, stock_ranks), (trial, trial_ranks), (dense, dense_ranks))
    return {"summary.csv": result, "targets.csv": by_target, "joint.csv": joint}


def split_check(panel, stock, counts, totals):
    # Compare disjoint groups, each with five H100 seeds and one H200 seed.
    seeds = range(44, 56)
    rows = read("ob0-stock-12-seeds.csv")
    keys = [(r["target"], r["chain_1"], r["chain_2"]) for r in rows]
    require(len(set(keys)) == len(rows) == 132, "Duplicate or missing interface")
    values = np.array([[float(r[f"s{j}"]) for j in seeds] for r in rows])
    for key, row in zip(keys, values):
        for seed, value in zip(seeds, row):
            if seed >= 50:
                require(abs(value - stock[(*key, seed)]) < 1e-8, f"Stock mismatch {key}")
    index = {t: i for i, t in enumerate(panel)}
    by_interface = counts[:, [index[k[0]] for k in keys]]
    w = by_interface / by_interface.sum(axis=1, keepdims=True)
    groups = [g for g in combinations(seeds, 6) if len({44, 49}.intersection(g)) == 1]
    signs = np.array([[1 if i in g else -1 for g in groups] for i in seeds])
    # Compare integer hit differences. A four-hit change can tie exactly.
    delta_sum = values.sum(axis=0) @ signs
    delta_hits = (values >= .23).sum(axis=0) @ signs
    both = (delta_sum <= totals[0]) & (delta_hits <= totals[1])
    c = signs / 6
    lows = []
    for x in (values, 100.0 * (values >= .23)):
        per_seed = w @ x
        lows.append(np.concatenate([
            np.percentile(per_seed @ block, 2.5, axis=0) for block in np.array_split(c, 12, axis=1)
        ]))
    print("Stock splits:", len(groups))
    print("Both point estimates as low as C434:", int(both.sum()))
    print("Of these, tied on hit count:", int((both & (delta_hits == totals[1])).sum()))
    print("Both limits missed:", np.all(np.array(lows).T <= [-.02, -2], axis=1).sum())


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--write"]):
        sys.exit("Usage: python3 check.py [--write]")
    for filename, data in run().items():
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=data[0], lineterminator="\n")
        writer.writeheader()
        for row in data:
            writer.writerow({k: f"{v:.10f}" if isinstance(v, (float, np.floating)) else v
                             for k, v in row.items()})
        path = HERE / filename
        if sys.argv[1:]:
            path.write_bytes(out.getvalue().encode())
        else:
            require(path.read_text(encoding="utf-8") == out.getvalue(), f"Stale {filename}")
        if filename == "summary.csv":
            print(out.getvalue(), end="")

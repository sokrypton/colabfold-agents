"""Estimate the cost of partial tiles and uneven work in C434 triangle products."""
import argparse
from collections import defaultdict
from math import ceil, prod
from pathlib import Path
import re
from statistics import median

from analyze import HERE, key, load_stages, read, require, write

# C434 pairtrack.cuh trianglePlaneM and trianglePlaneSize for these eight jobs.
# Each entry gives the logical side of the square product and its leading dimension.
SIZES = {
    (8, 800): (800, 896), (8, 1000): (1024, 1024),
    (8, 1200): (1216, 1216), (8, 1400): (1408, 1408),
    (16, 800): (800, 832), (16, 1000): (1008, 1024),
    (16, 1200): (1200, 1216), (16, 1400): (1408, 1408),
}
PREFIX = {8: "nvjet_sm90_bsb_", 16: "nvjet_sm90_tst_"}
TEMPLATE = {("tin64K", "toutgTin64K"), ("toutgTin64K", "toutGin64K")}


def trace_groups(folder, b, n):
    """Split the two batch sizes sharing a short name. Charge overlaps once."""
    trunk, _, _ = load_stages(folder / f"{b}a2_L{n}.sqlite")
    groups = defaultdict(list)
    for i, (start, end, name, _, grid) in enumerate(trunk):
        if not name.startswith(PREFIX[b]):
            continue
        require(grid == 132 and end > start and 0 < i < len(trunk) - 1, "product launch")
        neighbors = trunk[i-1][2], trunk[i+1][2]
        if neighbors in TEMPLATE:
            require(b == 16, "unexpected 8-bit template")
            planes = 64
        else:
            require(neighbors[1].startswith(("toutGin", "toutgTin")) and
                    "64K" not in neighbors[1], neighbors)
            planes = 128
        groups[planes, name, grid].append(i)

    # Same rule as analyze.timing_windows, with the two plane counts separated.
    events = sorted((row[k], 1 - 2 * k, i) for i, row in enumerate(trunk) for k in (0, 1))
    live, prev = set(), events[0][0]
    charged = [0.0] * len(trunk)
    for now, sign, i in events:
        if live and now > prev:
            dt = (now - prev) / len(live)
            for j in live:
                charged[j] += dt
        if sign == 1:
            live.add(i)
        else:
            live.remove(i)
        prev = now
    require(not live, "unmatched launch interval")
    for (planes, name, grid), indices in sorted(groups.items(), reverse=True):
        ns = [trunk[i][1] - trunk[i][0] for i in indices]
        yield dict(bits=b, tokens=n, planes=planes, short_name=name, blocks=grid,
                   calls=len(ns), median_us=median(ns) / 1000, sum_ms=sum(ns) / 1e6,
                   allocated_ms=round(sum(charged[i] for i in indices) / 1e6, 6))


def index(table):
    rows = list(table)
    data = {key(r): r for r in rows}
    require(len(data) == len(rows), "duplicate job")
    return data


def summarize(groups):
    warm = index(read(HERE / "warm.csv"))
    spans = index(r for r in read(HERE / "windows.csv")
                  if r["phase"] == "trunk" and r["family"] == "contraction")
    launches = index(r for r in read(HERE / "hotspots.csv") if r["phase"] == "trunk"
                     and r["short_name"].startswith(tuple(PREFIX.values()))
                     and key(r) in SIZES)
    selected = index(r for r in read(HERE / "shapes.csv") if r["piece"] == "product")
    require(len(groups) == 12 and {key(r) for r in groups} == set(SIZES), "job set")
    for job, (side, ld) in SIZES.items():
        b, n = job
        rows = [r for r in groups if key(r) == job]
        calls = {int(r["planes"]): int(r["calls"]) for r in rows}
        expect = {128: 936} if b == 8 else {128: 1144, 64: 44}
        require(calls == expect and len(rows) == len(calls), f"batch counts {job}")
        ref = launches[job]
        require(sum(calls.values()) == int(ref["labels_seen"]) == int(selected[job]["calls"]),
                "inconsistent call counts")
        for field in ("allocated_ms", "sum_ms"):
            require(abs(sum(float(r[field]) for r in rows) - float(ref[field])) < .000002,
                    f"{job} {field}")
        for row in rows:
            require(row["short_name"] == ref["short_name"] and int(row["blocks"]) == 132,
                    "inconsistent grid or name")
            require(0 < float(row["allocated_ms"]) <= float(row["sum_ms"]) + .000001
                    and float(row["median_us"]) > 0, "invalid time")
        # Model only the 128-plane calls. Leave the template stack and other products alone.
        row = next(r for r in rows if int(r["planes"]) == 128)
        match = re.fullmatch(PREFIX[b] + r"(\d+)x(\d+)_(\d+)x\d+_(\d+)x(\d+)_[hv]_ssched_b[xz]_TN[NT]",
                             row["short_name"])
        require(match, row["short_name"])
        m, p, k, cm, cp = map(int, match.groups())
        tm, tp, tk = (ceil(side / t) for t in (m, p, k))
        require(tm % cm == tp % cp == 0, "partial cluster")
        tiles = 128 * tm * tp
        grid = int(row["blocks"])
        rounds = ceil(tiles / grid)
        share = (float(row["allocated_ms"]) / float(spans[job]["trace_ms"])
                 * float(warm[job]["trunk_ms"]) / float(warm[job]["warm_ms"]))
        require(0 < share < 1, "invalid job fraction")
        mn = (tm * m) * (tp * p)
        yield dict(bits=b, tokens=n, side=side, leading_dim=ld, tile_m=m, tile_n=p, tile_k=k,
                   tiles_m=tm, tiles_n=tp, tiles_k=tk, tiles=tiles, blocks=grid, rounds=rounds,
                   job_pct=round(100 * share, 6),
                   last_wave_pct=round(100 * (1 - tiles / (grid * rounds)), 6),
                   mn_padding_pct=round(100 * (1 - side**2 / mn), 6),
                   mnk_padding_pct=round(100 * (1 - side**3 / (mn * tk * k)), 6))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--traces", type=Path, help="folder with C434 Nsight Systems SQLite exports")
    ap.add_argument("--out", type=Path, required=True, help="new or empty directory")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    require(not any(args.out.iterdir()), "use an empty output directory")
    inputs = HERE
    if args.traces:
        inputs = args.out
        groups = [r for job in SIZES for r in trace_groups(args.traces, *job)]
        write(inputs / "product-groups.csv", groups)
    rows = list(summarize(read(inputs / "product-groups.csv")))
    write(args.out / "product-tiles.csv", rows)
    for bits in (8, 16):
        for what in ("last_wave_pct", "mn_padding_pct", "mnk_padding_pct"):
            time_ratio = prod(1 - r["job_pct"] * r[what] / 10000 for r in rows if r["bits"] == bits)
            # The other three lengths are unchanged. Keep all seven in the denominator.
            print(f"{bits}-bit {what} model {100 * (time_ratio**(-1/7) - 1):+.4f}%")


if __name__ == "__main__":
    main()

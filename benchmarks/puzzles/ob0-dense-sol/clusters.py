"""Compare modeled cluster schedules to the C434 triangle products. No GPU needed."""
import argparse
from math import ceil, isfinite

from analyze import HERE, PEAK, key, read, require
from product import index, summarize


def budgets(groups, pairs, quads):
    """Assume one resident block per SM and a worker per resident cluster."""
    main = index(r for r in groups if int(r["planes"]) == 128)
    for tile in summarize(groups):
        bits, tokens = job = key(tile)
        us = float(main[job]["median_us"])
        require(isfinite(us) and us > 0, "invalid time")
        for ranks, workers in ((2, pairs), (4, quads)):
            require(0 < ranks * workers <= tile["blocks"], "unavailable SM count")
            rounds = ceil(tile["tiles"] / (ranks * workers))
            per_round = us / rounds
            # One CTA does a full M x N output tile. Bracket any skipped K tail.
            rate = PEAK[bits] * 1e6 / tile["blocks"]  # operations per SM per us
            factor = 2 * tile["tile_m"] * tile["tile_n"] / (rate * per_round)
            low = factor * tile["side"]
            high = factor * tile["tile_k"] * tile["tiles_k"]
            yield bits, tokens, ranks, workers, rounds, per_round, 100 * low, 100 * high


def worker_loads(units, heavy, planes, workers, light_cost, heavy_cost, order):
    """Sum requests for two job costs on a fixed-stride grid, plane by plane."""
    require(0 < heavy < units <= workers and planes > 0, "invalid group sizes")
    require(0 < light_cost < heavy_cost, "invalid costs")
    require(order in ("plain", "rotate", "balance"), "unknown order")
    # Count all light work first so the final partial round is priced in.
    loads = [light_cost * len(range(i, planes * units, workers)) for i in range(workers)]
    for plane in range(planes):
        start = plane * units
        base = units - heavy
        if order == "balance":
            slots = sorted(range(units), key=lambda j: loads[(start + j) % workers])[:heavy]
        else:
            shift = plane * heavy if order == "rotate" else 0
            slots = [(j + shift) % units for j in range(base, units)]
        for j in slots:
            loads[(start + j) % workers] += heavy_cost - light_cost
    require(sum(loads) == planes * ((units - heavy) * light_cost + heavy * heavy_cost),
            "inconsistent request counts")
    return loads


def full_tile_example(tiles, workers):
    """Two-CTA construction on the fully occupied 1,400-token grid."""
    shape = next(t for t in tiles if key(t) == (16, 1400))
    rows, cols = shape["tiles_m"], shape["tiles_n"]
    m, n = shape["tile_m"], shape["tile_n"]
    require(rows * m == cols * n == shape["side"] and rows % 2 == 0 and cols % 2 == 1,
            "example needs full tiles with even rows and odd columns")
    # Share the row panel within horizontal pairs, then the column in the last strip.
    jobs = [[(i, j), (i, j + 1)] for i in range(rows) for j in range(0, cols - 1, 2)]
    jobs += [[(i, cols - 1), (i + 1, cols - 1)] for i in range(0, rows, 2)]
    covered = sorted(t for pair in jobs for t in pair)
    require(covered == [(i, j) for i in range(rows) for j in range(cols)], "coverage")
    costs = [len({i for i, j in pair}) * m + len({j for i, j in pair}) * n for pair in jobs]
    planes = shape["tiles"] // (rows * cols)
    light, heavy = min(costs), max(costs)
    require(costs == sorted(costs) and len(set(costs)) == 2, "two request classes needed")
    # Lower bound with fixed job counts. Each worker can absorb only whole upgrades.
    count = [len(range(i, len(jobs) * planes, workers)) for i in range(workers)]
    limit = max(max(count) * light, ceil(planes * sum(costs) / workers))
    while sum((limit - c * light) // (heavy - light) for c in count) < planes * costs.count(heavy):
        limit += 1
    peaks = [max(worker_loads(len(jobs), costs.count(heavy), planes, workers, light, heavy, order))
             for order in ("plain", "rotate", "balance")]
    require(min(peaks) >= limit, "bound exceeds construction")
    return [*peaks, limit]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", type=int, default=66, help="active two-block clusters")
    parser.add_argument("--quads", type=int, default=30, help="active four-block clusters")
    args = parser.parse_args()
    groups = read(HERE / "product-groups.csv")
    print("bits tokens ranks workers rounds us/round  required rate, %")
    for b, n, size, count, rounds, us, low, high in budgets(groups, args.pairs, args.quads):
        print(f"{b:4} {n:6} {size:5} {count:7} {rounds:6} {us:8.3f} {low:7.2f} to {high:.2f}")
    if 44 <= args.pairs <= 66:
        print("1,400, two blocks, peak elements per K across 128 planes")
        print("plain, rotated, balanced, lower bound")
        print(*full_tile_example(list(summarize(groups)), args.pairs))


if __name__ == "__main__":
    main()

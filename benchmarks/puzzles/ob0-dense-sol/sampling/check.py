"""Measure dependencies for two ways of sampling a dense attention input.

Only the fit uses 4,096 sites. All attention outputs still have to be computed.
Run from any directory with Python 3.9 or newer. No GPU or model files required.
"""
import argparse
import csv
import math
import statistics
from collections import Counter
from pathlib import Path

COUNT = 4096


def panels(n, layout):
    """Return each query range and the number of adjacent physical rows."""
    if layout == "2x64":
        return [(j, min(j + 64, n), 2) for j in range(0, n, 64)]
    tiles = (n + 63) // 64
    if tiles % 4 == 2:
        groups = [(256, 4)] * (tiles // 4) + [(128, 8)]
    else:
        triples = (-tiles) % 4
        groups = [(256, 4)] * ((tiles - 3 * triples) // 4) + [(192, 4)] * triples
    ranges = []
    first = 0
    for width, rows in groups:
        ranges.append((first, min(first + width, n), rows))
        first += width
    assert ranges[-1][1] == n and all(x < y for x, y, _ in ranges)
    return ranges


def original(n):
    return [(t * n // COUNT, ((2531 * t) % COUNT) * n // COUNT) for t in range(COUNT)]


def regroup(n, ranges):
    """Change sample pairings, keeping both coordinate histograms exactly."""
    positions = [i * n // COUNT for i in range(COUNT)]
    group = max(height for _, _, height in ranges)
    # Multiplication by an odd 32-bit approximation to 1 / the golden ratio
    # gives a well-spread order of whole groups. No activation needs to move.
    rows = sorted(positions, key=lambda i: ((i // group) * 2654435769) % (1 << 32))
    bins = [(x, y) for x, y, _ in ranges]
    if bins[-1][1] - bins[-1][0] < 32:
        # For a very short last range, mix its samples with its neighbour.
        # The coverage counter below still charges both physical ranges.
        bins[-2:] = [(bins[-2][0], n)]
    cols = []
    for start, end in bins:
        lo = (start * COUNT + n - 1) // n
        hi = (end * COUNT + n - 1) // n
        length = hi - lo
        stride = round(length * 0.6180339887498949)
        while math.gcd(stride, length) != 1:
            stride += 1
        cols.extend(positions[lo + (i * stride) % length] for i in range(length))
    assert sorted(rows) == sorted(cols) == positions
    pairs = list(zip(rows, cols))
    assert len(set(pairs)) == COUNT
    return pairs


def geometry(n, layout):
    ranges = panels(n, layout)
    bins = [(k, h) for k, (x, y, h) in enumerate(ranges) for _ in range(x, y)]
    assert len(bins) == n
    # Charge one item for each panel/row-group with at least one live row.
    total = sum((n + h - 1) // h for _, _, h in ranges)

    def touched(points):
        return len({(bins[j][0], i // bins[j][1]) for i, j in points})

    a, b = original(n), regroup(n, ranges)
    assert len(set(a)) == COUNT
    assert Counter(i for i, _ in a) == Counter(i for i, _ in b)
    assert Counter(j for _, j in a) == Counter(j for _, j in b)
    return total, touched(a), touched((j, i) for i, j in a), touched(b), touched((j, i) for i, j in b)


def keep_pairs(n, swap=False, window=None):
    """PLUMB and KITE's original-site plan, for whole quads with an optional 128 tail."""
    tiles = (n + 63) // 64
    assert n % 8 == 0 and tiles % 4 in (0, 2)
    full = tiles - tiles % 4
    mask = [0] * n
    tail = [False] * n
    points = original(n)
    if swap:
        points = [(j, i) for i, j in points]
    for i, j in points:
        if j // 64 < full:
            mask[i] |= 1 << (j // 64)
        else:
            tail[i] = True
    window = window or n
    rows = []
    for start in range(0, n, window):
        for has_tail in (False, True):
            groups = []
            active = {}
            indices = (i for i in range(start, min(start + window, n)) if tail[i] == has_tail)
            for i in sorted(indices, key=lambda i: (mask[i], i)):
                best = None
                for k, m in active.items():
                    hits = bin(m | mask[i]).count("1")
                    if hits <= 4:
                        score = (hits, -len(groups[k]), k)
                        if best is None or score < best:
                            best = score
                if best is None:
                    groups.append([])
                    active[len(groups) - 1] = 0
                    k = len(groups) - 1
                else:
                    k = best[2]
                groups[k].append(i)
                active[k] |= mask[i]
                if len(groups[k]) == 4:
                    del active[k]
            for group in sorted(groups, key=len, reverse=True):
                rows.extend(group)
    assert sorted(rows) == list(range(n))
    counts = []
    for k in range(0, n, 4):
        i, j, s, t = rows[k:k + 4]
        union = mask[i] | mask[j] | mask[s] | mask[t]
        counts.append((bin(union).count("1") + 3) // 4)
    early_tail = sum(any(tail[i] for i in rows[k:k + 8]) for k in range(0, n, 8))
    need = sum(counts) + early_tail
    bound = (sum(map(bool, mask)) + 3) // 4 + (sum(tail) + 7) // 8
    assert need >= bound
    return need, bound


def identical_quartets(swap):
    """KITE's tighter bound and a matching partition at 1,000 tokens."""
    masks = [0] * 1000
    for i, j in original(1000):
        if swap:
            i, j = j, i
        masks[i] |= 1 << (j // 64)

    def bits(x):
        return bin(x).count("1")

    assert {bits(m) for m in masks} == {4, 5}
    frequencies = Counter(masks)
    singles = sum(k // 4 for m, k in frequencies.items() if bits(m) == 4)
    rest = []
    for m, k in sorted(frequencies.items()):
        rest.extend([m] * (k % 4 if bits(m) == 4 else k))
    assert len(rest) + 4 * singles == 1000
    while rest:
        union = rest.pop(0)
        for _ in range(3):
            best = min(range(len(rest)), key=lambda i: (bits(union | rest[i]), -bits(rest[i]), i))
            union |= rest.pop(best)
        assert 5 <= bits(union) <= 8
    return 2 * 250 - singles


def footprints(n):
    """Return coverage on a coarser grid and a lower bound for changed pairs."""
    ranges = panels(n, "Hopper")
    a = original(n)
    b = regroup(n, ranges)
    def count(cells):
        return len({(i // 64, j // 64) for i, j in cells})

    floor = (n + 3) // 4
    if ranges[-1][2] == 8 and n % 8 == 0:
        tail_sites = sum(j >= ranges[-1][0] for _, j in a)
        row_groups = Counter(i // 8 for i, _ in a)
        floor -= tail_sites // min(row_groups.values())
    return count(a), count(b), floor


def accuracy_summary():
    path = Path(__file__).with_name("residuals.csv")
    with path.open(newline="") as f:
        data = list(csv.DictReader(f))
    keys = {(x["call"], x["split"], x["head"]) for x in data}
    assert len(data) == len(keys) == 18 * 3 * 4
    calls = sorted({x["call"] for x in data})
    assert all({(c, str(i), str(h)) for i in range(3) for h in range(4)} <= keys for c in calls)

    def rel(observations, col):
        return math.sqrt(sum(float(x[col]) for x in observations) /
                         sum(float(x["reference_sq"]) for x in observations))

    print("Relative output error, using saved 1,000-token activations")
    for name in ("all_fit_rows", "lattice", "regrouped"):
        print(name, *[f"{rel(data, name + suffix):.4%}" for suffix in ("", "_global", "_row")])
    for first, second in (("lattice", "regrouped"), ("regrouped", "regrouped_global")):
        changes = []
        for call in calls:
            subset = [x for x in data if x["call"] == call]
            changes.append(100 * (rel(subset, second) - rel(subset, first)))
        print(f"{first} to {second}, lower error on {sum(x < 0 for x in changes)}/{len(calls)} calls,"
              f" range {min(changes):+.3f} to {max(changes):+.3f} percentage points")
    replay = [float(x["reference_vs_capture"]) for x in data]
    print(f"Reference vs capture, median {statistics.median(replay):.4%}, max {max(replay):.4%}")
    print("Error change in percentage points, pooled, then range omitting one call")
    for first, second in (("lattice", "regrouped"), ("lattice_global", "regrouped_global"),
                          ("lattice", "lattice_global"), ("regrouped", "regrouped_global")):
        def diff(rows):
            return 100 * (rel(rows, second) - rel(rows, first))

        pooled = diff(data)
        omit = {c: diff([x for x in data if x["call"] != c]) for c in calls}
        flips = sorted(int(c) for c, x in omit.items() if pooled * x < 0)
        print(f"{first} to {second}, {pooled:+.4f}, "
              f"{min(omit.values()):+.4f} to {max(omit.values()):+.4f}, sign reversals {flips}")


def check_routes():
    """Check saved H100 counts and the orientation of the calibration sites."""
    with Path(__file__).with_name("routes.csv").open(newline="") as f:
        records = list(csv.DictReader(f))
    sizes = range(200, 1401, 200)
    assert len(records) == 14
    assert {(int(r["bits"]), int(r["tokens"])) for r in records} == {
        (bits, n) for bits in (8, 16) for n in sizes
    }
    names = ("toutGinBoth90K_16_3WG", "toutGin90K", "ginColOnly90K8", "goutgGin90K")
    print("bits, tokens, same-input and sequential blocks, intersection with transposed sample")
    for r in records:
        bits, n = int(r["bits"]), int(r["tokens"])
        both, first, column, sequential = (int(r[k]) for k in names)
        for name in names:
            count = int(r[name])
            duration = float(r[name + "_ms"])
            assert count >= 0 and duration >= 0 and (count > 0) == (duration > 0)
        assert both + first == 52 * 11 and column + sequential == first
        assert (both if bits == 8 else column) == 0
        order = r["sequential_blocks_1_based"]
        if sequential in (0, 572):
            assert order == ("none" if sequential == 0 else "all")
        else:
            assert bits == 16 and n > 1024 and sequential == 11
            assert list(map(int, order.split())) == list(range(52, 573, 52))
        sites = set(original(n))
        overlap = len(sites & {(j, i) for i, j in sites})
        print(bits, n, both + column, sequential, overlap)
        if n in (1000, 1400):
            assert overlap == {1000: 24, 1400: 8}[n]


def ridge_control():
    """KITE's constant-key example, retaining the uncentered input ridge."""
    def corrected(b):
        ridge = max(1e-6, 1e-4 * (127 + b * b) / 128)
        for a in (1, 2):
            for c in (1, 2):
                centered = a * (b * b + ridge) * c - (a * b) * (c * b)
                assert math.isclose(centered, a * c * ridge, abs_tol=1e-12)
        return ridge

    delta = corrected(8) - corrected(0)
    assert math.isclose(delta, 0.00005)
    print(f"Constant-key shift, input ridge change {delta:+.5f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lengths", type=int, nargs="*", default=[896, 1000, 1400, 1490, 2048])
    parser.add_argument("--sweep", action="store_true", help="also check all 896 through 2048")
    args = parser.parse_args()
    if not all(896 <= n <= 4096 for n in args.lengths):
        parser.error("expected 896 through 4096 tokens")
    print("layout tokens live original swapped_original regrouped swapped_regrouped")
    for layout in ["Hopper", "2x64"]:
        for n in args.lengths:
            print(layout, n, *geometry(n, layout))
    print("Hopper tokens, unchanged sites in both orientations (global, local), 64x64 coverage before/after, bound")
    for n in args.lengths:
        if n % 8 == 0 and (n + 63) // 64 % 4 in (0, 2):
            fixed = [keep_pairs(n, swap, window)[0] for window in (None, 128) for swap in (False, True)]
            print(n, *fixed, *footprints(n))
    print("1,000, original-site minima", identical_quartets(False), identical_quartets(True))
    if args.sweep:
        shares = []
        for n in range(896, 2049):
            total, _, _, early, _ = geometry(n, "Hopper")
            shares.append(early / total)
        print(f"{len(shares)} Hopper layouts, {min(shares):.2%} through {max(shares):.2%} early")
    check_routes()
    ridge_control()
    accuracy_summary()


if __name__ == "__main__":
    main()

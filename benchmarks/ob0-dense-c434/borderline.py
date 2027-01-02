"""Check whether simulation noise could decide the ranked C434 limits.

The original 20,000 draws and seed stay in check.py. This separate calculation
uses the same whole-complex bootstrap distribution. Python 3.10+ and NumPy.
"""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
STOCK = HERE.parent / "ob0-sparse-replay" / "sxm" / "scores.csv"
CANDIDATE = HERE / "scores.csv"


def ranked(path, build, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Changed score panel at {path}")
    scores = {}
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("build") != build:
                continue
            k = row["target"], row["chain1"], row["chain2"], int(row["seed"])
            winner = max(range(5), key=lambda i: float(row[f"rank{i}"]))
            if winner != int(row["winner"]) or k in scores:
                raise ValueError(f"Winner mismatch or duplicate row at {k}")
            scores[k] = Decimal(row[f"q{winner}"])
    return scores


def targets():
    stock = ranked(STOCK, "stock", "c2d678dc5685d092246bf9dda838c0bd29a6f36e2e13e1d9ceee36349fc2cbac")
    test = ranked(CANDIDATE, None, "ced5b3ea272d1bed9195c501096ab99146cdea19087f5dbd205a32ebad6de2c6")
    if len(stock) != 792 or len(test) != 810 or not stock.keys() <= test.keys():
        raise ValueError("Expected all 792 stock observations in the comparison")
    threshold = Decimal("0.23")
    sums, hits, sizes = defaultdict(Decimal), Counter(), Counter()
    for key, a in stock.items():
        b = test[key]
        t = key[0]
        sums[t] += b - a
        hits[t] += int(b >= threshold) - int(a >= threshold)
        sizes[t] += 1
    if len(sums) != 85 or sum(hits.values()) != -4:
        raise ValueError("Unexpected number of complexes or change in acceptable hits")
    return [(sums[t], hits[t], sizes[t]) for t in sorted(sums)]


def tail(values, strict):
    """Probability that n independent uniform draws from n integers sum below or at zero."""
    n = len(values)
    a, b = min(values), max(values)
    if a >= 0:
        return 0.0 if strict else (values.count(0) / n) ** n
    if b <= 0:
        return 1.0 - (values.count(0) / n) ** n if strict else 1.0
    # One polynomial coefficient per possible sum. Pad beyond the maximum
    # degree before taking the nth power to prevent circular wraparound.
    size = 1 << (n * (b - a)).bit_length()
    p = np.bincount(np.asarray(values) - a) / n
    spectrum = np.fft.rfft(p, n=size)
    spectrum **= n
    mass = np.fft.irfft(spectrum, n=size)
    if abs(mass.sum() - 1) > 1e-9 or mass[mass < 0].sum() < -1e-9:
        raise ArithmeticError("Convolution failed the probability mass check")
    stop = -n * a + int(not strict)
    return float(mass[:stop].sum())


def mean_tail(rows, limit, round_up):
    # For a bootstrap sample with N total observations, the mean change is
    # <= L iff sum(change_i - L * size_i) <= 0, including repeated targets.
    rounding = ROUND_CEILING if round_up else ROUND_FLOOR
    scaled = [10_000 * (d - limit * n) for d, _, n in rows]
    grid = [int(x.to_integral_value(rounding=rounding)) for x in scaled]
    return tail(grid, strict=round_up)


def share_tail(rows):
    """Exact mass for a change of at most -2 percentage points, including ties."""
    # 100 * sum(hit change) / sum(size) <= -2 iff sum(50 * hit change + size) <= 0.
    weights = Counter(50 * h + n for _, h, n in rows)
    counts = {0: 1}
    for _ in rows:
        updated = defaultdict(int)
        for step, multiplicity in weights.items():
            for total, count in counts.items():
                updated[total + step] += count * multiplicity
        counts = updated
    total = len(rows) ** len(rows)
    if sum(counts.values()) != total:
        raise ArithmeticError("Lost a bootstrap sample")
    return Fraction(sum(c for k, c in counts.items() if k <= 0), total)


def repeat(rows):
    """Repeat TARE's 200 independent numerical runs on the same predictions."""
    table = np.asarray([(float(d), 100 * h, n) for d, h, n in rows])
    limits = []
    for seed in range(200):
        draw = np.random.default_rng(seed).integers(len(rows), size=(20_000, len(rows)))
        total = np.column_stack([table[:, k][draw].sum(axis=1) for k in range(3)])
        limits.append(np.percentile(total[:, :2] / total[:, 2:], 2.5, axis=0))
    limits = np.asarray(limits)
    misses = (limits <= [-0.02, -2]).sum(axis=0)
    print(f"Mean and share misses out of 200 runs {misses[0]}, {misses[1]}")
    print(f"Simulation SD of the mean lower endpoint {limits[:, 0].std():.8f}")
    print(f"Seed 0 lower endpoints {limits[0, 0]:.10f}, {limits[0, 1]:.10f} pp")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeat", action="store_true", help="also repeat the 200 simulations")
    args = parser.parse_args()
    with localcontext() as ctx:
        ctx.prec = 50
        rows = targets()
        cutoff = Decimal("-0.02")
        low = mean_tail(rows, cutoff, True)
        high = mean_tail(rows, cutoff, False)
        outside = mean_tail(rows, Decimal("-0.02002"), False)
    hit = share_tail(rows)
    print(f"Bootstrap mass at or below -0.02 DockQ between {low:.7%} and {high:.7%}")
    print(f"Bootstrap mass at or below -0.02002 DockQ at most {outside:.7%}")
    print(f"Bootstrap mass at or below -2 percentage points {float(hit):.7%}")
    if not (outside < 0.025 < low <= high and hit > Fraction(1, 40)):
        raise ArithmeticError("Recheck the reported C434 conclusions")
    if args.repeat:
        repeat(rows)


if __name__ == "__main__":
    main()

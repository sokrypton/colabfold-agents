"""Recompute the paired dense trials from published mean times, using Python 3.9+."""

import csv
import math
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
LENGTHS = tuple(range(200, 1401, 200))
CHANGED = (672, 704, 750, 768, 840, 872, 936)


def rows(name, keys):
    with (HERE / name).open(newline="", encoding="utf-8") as stream:
        result = {}
        for row in csv.DictReader(stream):
            key = tuple(int(row[k]) for k in keys)
            if key in result:
                raise ValueError(f"Duplicate {key} in {name}")
            result[key] = row
        return result


def times(row, before, after, delta, wins):
    """The log rounds the times and their difference independently to 0.01 ms."""
    a, b, change = (float(row[k]) for k in (before, after, delta))
    if not (0 < min(a, b) and math.isfinite(a + b) and abs(b - a - change) <= 0.015):
        raise ValueError(f"Inconsistent times in {row}")
    if int(row["pairs"]) != 3 or int(row[wins]) not in range(4):
        raise ValueError(f"Invalid pair count in {row}")
    return a, b


def paired():
    keys = ("bits", "tokens")
    warm = rows("warm.csv", keys)
    data = rows("paired.csv", keys)
    expected = {(b, n) for b in (8, 16) for n in LENGTHS}
    if set(data) != expected or set(warm) != expected:
        raise ValueError("Expected both precisions at seven lengths")
    for b in (8, 16):
        before, after = [], []
        for n in LENGTHS:
            row = data[b, n]
            stock = float(warm[b, n]["stock_ms"])
            if stock != float(row["stock_ms"]) or stock <= 0:
                raise ValueError(f"Stock differs for {b} bits at {n}")
            if (row["matching_outputs"], row["overflows"]) != ("19", "0"):
                raise ValueError(f"Check the parity screen at {b} bits, {n} tokens")
            a, c = times(row, "c434_warm_ms", "c438_warm_ms", "delta_warm_ms", "c438_faster")
            before.append(stock / a)
            after.append(stock / c)
        x, y = map(statistics.geometric_mean, (before, after))
        print(f"{b:2d}-bit paired C434 {x:.6f}x  C438 {y:.6f}x  change {y/x-1:+.3%}")


def fusion():
    data = rows("fusion.csv", ("tokens", "warm_call"))
    lengths = (640, *CHANGED, 960)
    if set(data) != {(n, i) for n in lengths for i in (2, 3)}:
        raise ValueError("Expected calls 2 and 3 at seven changed lengths and two controls")
    ratios = []
    for n in lengths:
        calls = [times(data[n, i], "prior_total_ms", "trial_total_ms",
                       "delta_total_ms", "trial_faster_total") for i in (2, 3)]
        x, y = map(statistics.mean, zip(*calls))
        if n in CHANGED:
            ratios.append(x / y)
        print(f"{n} tokens  {y-x:+.2f} ms" + ("  control" if n not in CHANGED else ""))
    print(f"Fusion, seven changed lengths  {statistics.geometric_mean(ratios)-1:+.4%}")


if __name__ == "__main__":
    paired()
    fusion()

"""Recompute ORBIT's paired H100 results from PR 2459, with no GPU or downloads."""

import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import mean


def load_pairs():
    pairs = {}
    with Path(__file__).with_name("token-order.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            n, bits, pair = map(int, (row["tokens"], row["precision_bits"], row["pair"]))
            assert n in (1536, 1537, 1600, 1601) and bits in (8, 16)
            assert 1 <= pair <= 4 and row["order"] == ("AB", "BA", "BA", "AB")[pair - 1]
            key = (n, bits, pair)
            assert key not in pairs
            for label in "AB":
                assert Decimal(row[f"total_{label}_ms"]) > Decimal(row[f"diffusion_{label}_ms"]) > 0
            pairs[key] = row
    assert len(pairs) == 32
    return pairs


def fmt(value, digits=2):
    return value.quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)


def main():
    rows = load_pairs()
    for bits in (8, 16):
        for stage in ("diffusion", "total"):
            values = {}
            for length in (1536, 1537, 1600, 1601):
                times = [rows[length, bits, j] for j in (1, 2, 3, 4)]
                a, b = ([Decimal(r[f"{stage}_{label}_ms"]) for r in times] for label in "AB")
                wins = sum(x > y for x, y in zip(a, b))
                values[length] = mean(a), mean(b)
                print(f"{bits:2}-bit {stage:9} {length}  A minus B {fmt(mean(a)-mean(b)):+} ms  {wins}/4")
                if length != 1536:
                    assert wins == 4
            # Subtract each build's control before comparing the step across the boundary.
            old, new = (x - y for x, y in zip(values[1537], values[1536]))
            reduction = 100 * (old - new) / old
            print(f"    Jump at 1537   {fmt(old)} → {fmt(new)} ms   {fmt(reduction, 1)}% smaller")


if __name__ == "__main__":
    main()

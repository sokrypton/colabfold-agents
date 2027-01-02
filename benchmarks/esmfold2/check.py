"""Recompute the full ESMFold2 scores for B79 and B85. Optionally verify the 5CAJ input hashes."""

import argparse
import csv
import hashlib
import math
import re
from pathlib import Path
from statistics import geometric_mean

HERE = Path(__file__).resolve().parent
LENGTHS = tuple(range(200, 1001, 200))


def read_csv(name):
    with (HERE / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def score():
    times = read_csv("plumb-b79.csv")
    required = {(run, n) for run in ("r1", "r2") for n in LENGTHS}
    seen = set()
    ratios = {8: [], 16: []}
    for row in times:
        key = row["run"], int(row["length"])
        if key in seen or key not in required:
            raise ValueError(f"Unexpected or duplicate run {key}")
        seen.add(key)
        values = {k: float(row[k]) for k in
                  ("stock1", "sampler1", "confidence1", "estimated_stock5", "plain8", "plain16")}
        if any(not math.isfinite(x) or x <= 0 for x in values.values()):
            raise ValueError(f"Invalid timing in {key}")
        stock = values["stock1"] + 4 * (values["sampler1"] + values["confidence1"])
        if not math.isclose(stock, values["estimated_stock5"], rel_tol=1e-12):
            raise ValueError(f"Estimated stock time disagrees in {key}")
        for bits, entries in ratios.items():
            entries.append(stock / values[f"plain{bits}"])
    if seen != required:
        raise ValueError(f"Missing runs {required - seen}")
    for bits, entries in ratios.items():
        print(f"B79  {bits:2}-bit  {geometric_mean(entries):.9f}×  ({len(entries)} pairs)")


def check_b85():
    rows = read_csv("warp-b85.csv")
    for bits in (8, 16):
        group = [row for row in rows if int(row["precision_bits"]) == bits]
        if [int(row["length"]) for row in group] != list(range(200, 1401, 200)):
            raise ValueError(f"Incomplete {bits}-bit sweep")
        ratios = []
        for row in group:
            stock = float(row["stock1_ms"]) + 4 * (
                float(row["stock_sampler1_ms"]) + float(row["stock_confidence1_ms"])
            )
            candidate = float(row["candidate5_ms"])
            repeat_mean = (float(row["warm2_ms"]) + float(row["warm3_ms"])) / 2
            if not all(math.isfinite(v) and v > 0 for v in (stock, candidate, repeat_mean)):
                raise ValueError("Invalid warm time")
            if not math.isclose(candidate, repeat_mean, abs_tol=0.011):
                raise ValueError("Candidate time differs from the two warm intervals")
            if not math.isclose(stock, float(row["estimated_stock5_ms"]), abs_tol=0.011):
                raise ValueError("Incorrect five-sample estimate")
            ratio = stock / candidate
            if not math.isclose(ratio, float(row["speedup"]), abs_tol=1e-8):
                raise ValueError("Incorrect per-length ratio")
            ratios.append(ratio)
        for count in (5, 7):
            print(f"B85  {bits:2}-bit  {geometric_mean(ratios[:count]):.9f}×  ({count} lengths)")
    if len(rows) != 14:
        raise ValueError("Unexpected B85 rows")


def verify_inputs(path):
    records = []
    for line in path.read_bytes().splitlines():
        if line.startswith(b">"):
            records.append((line, bytearray()))
        elif line:
            if not records:
                raise ValueError("Missing first A3M header")
            records[-1][1].extend(re.sub(rb"[a-z]", b"", line))
    if not records or any(len(row) != 261 for _, row in records):
        raise ValueError("Expected a 261-column 5CAJ-A alignment")
    manifest = read_csv("inputs.csv")
    if [int(r["length"]) for r in manifest] != list(range(200, 1401, 200)):
        raise ValueError("Bad input manifest")
    for row in manifest:
        n = int(row["length"])
        count = 0
        digest = hashlib.sha256()
        size = 0
        for header, sequence in records:
            aligned = (sequence * ((n + 260) // 261))[:n]
            if not aligned.strip(b"-"):
                continue
            data = header + b"\n" + aligned + b"\n"
            digest.update(data)
            size += len(data)
            count += 1
        if (count, size, digest.hexdigest()) != (int(row["rows"]), int(row["bytes"]), row["sha256"]):
            raise ValueError(f"Input mismatch at length {n}")
        print(f"{n:4}  {count} rows  SHA-256 verified  {row['source']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--a3m", type=Path, help="Local path to fixtures/5caj-a.a3m")
    args = parser.parse_args()
    score()
    check_b85()
    if args.a3m is not None:
        verify_inputs(args.a3m)

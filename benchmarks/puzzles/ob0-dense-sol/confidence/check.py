"""Recompute the confidence comparisons from the public tables with Python 3.10+."""
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
BENCHMARKS = HERE.parents[2]
LENGTHS = BENCHMARKS.parent / "lengths"
SAMPLES = [f"pLDDT_{i}" for i in range(5)]


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def join(rows, sources):
    """Join each set of five samples to one job and to the exact execution log."""
    index, jobs, result = {}, {}, {}
    for src in sources:
        for r in read(src):
            key = r["log_sha256"]
            value = (r.get("commit", r.get("release")), r["precision_bits"],
                     r["tokens"], r["job_sha256"], r.get("mean_plddt"))
            assert index.setdefault(key, value) == value
    for r in rows:
        tag, bits, n, job, published = index[r["log_sha256"]]
        assert (tag, bits, n) == (r["revision"], r["bits"], r["tokens"])
        assert job and jobs.setdefault(n, job) == job
        samples = tuple(Decimal(r[k]) for k in SAMPLES)
        score = mean(samples)
        assert all(0 <= x <= 100 for x in samples) and score == Decimal(r["mean_pLDDT"])
        assert published is None or score == Decimal(published)
        ptm = Decimal(r["mean_pTM"])
        ptms = tuple(Decimal(r[f"pTM_{i}"]) for i in range(5))
        assert all(0 <= value <= 1 for value in ptms) and ptm == mean(ptms)
        key = tag, bits, int(n)
        assert key not in result
        result[key] = (score, ptm, samples, ptms)
    return result


def replay():
    """Compare the four saved feature swaps with the same head and positions."""
    rows = read(HERE / "replay.csv")
    domain = ("8", "16")
    grid = {(r["pair_bits"], r["single_bits"]): r for r in rows}
    assert len(rows) == 4 and set(grid) == {(a, b) for a in domain for b in domain}
    for r in rows:
        assert (r["revision"], r["tokens"], r["seed"], r["samples"]) == ("C443", "1400", "1", "5")
        assert (r["position_bits"], r["head_bits"], r["pick_index"]) == ("16", "16", "1")
        assert r["binary_sha256_prefix"] == "60540bea710c892e"

    for metric in ("mean_plddt", "mean_ptm"):
        m = {k: Decimal(r[metric]) for k, r in grid.items()}
        pair = [m["8", s] - m["16", s] for s in domain]
        single = [m[p, "8"] - m[p, "16"] for p in domain]
        shift = m["8", "8"] - m["16", "16"]
        assert mean(pair) + mean(single) == shift
        if metric == "mean_ptm":
            assert single == [0, 0]
        else:
            assert mean(pair) == Decimal("-2.006748")
            assert mean(single) == Decimal("-0.421986")
        print(f"Fixed head and positions, {metric}   difference {shift:+.6f}, "
              f"pair {mean(pair):+.6f} ({mean(pair)/shift:.1%}), single {mean(single):+.6f}")


def main():
    replay()
    bench = join(read(HERE / "standard.csv"),
                 [BENCHMARKS / file for file in ("ob0-dense-calls.csv", "ob0-warp-calls.csv")])
    panels = {(tag, bits) for tag, bits, n in bench}
    assert len(panels) == 76 and len(bench) == 532
    assert all((tag, b, n) in bench for tag, b in panels for n in range(200, 1401, 200))
    print("C443  8-bit minus 16-bit    mean pLDDT   mean pTM    sample 0 pLDDT")
    for n in range(200, 1401, 200):
        x, y = (bench["C443", b, n] for b in ("8", "16"))
        assert (x, y) == (bench["C450", "8", n], bench["C450", "16", n])
        print(f"{n:5}                       {x[0]-y[0]:+9.3f}   {x[1]-y[1]:+8.5f}    {x[2][0]-y[2][0]:+8.2f}")
    for b in ("8", "16"):
        tags = {tag for tag, bits in panels if bits == b and int(tag[1:]) >= 388}
        for n in (1200, 1400):
            assert len({bench[tag, b, n] for tag in tags}) == 1
        print(f"At 1200 and 1400 the printed pLDDT and pTM samples agree across {len(tags)} {b}-bit runs.")

    other = join(read(HERE / "other-lengths.csv"),
                 [LENGTHS / "c378/calls.csv", LENGTHS / "c430/second-draw.csv"])
    assert len(other) == 21
    print("Other jobs       stock / C430 8-bit / C430 16-bit   (mean pLDDT, mean pTM)")
    for n in sorted({n for _, _, n in other}):
        modes = [("stock", "default"), ("C430", "8"), ("C430", "16")]
        print(f"{n:5}", *(f"{other[t,b,n][0]:7.3f} {other[t,b,n][1]:.5f}" for t, b in modes))

    rows = read(HERE / "mixtures.csv")
    seeds = defaultdict(set)
    chains = set()
    for r in rows:
        seeds[r["mixture"]].add(int(r["seed"]))
        chains.update(r["mixture"].split("+"))
    assert len(rows) == 60 and len(seeds) == 15 and len(chains) == 13
    assert all(s == {1, 2, 3, 4} for s in seeds.values())
    for metric in ("pLDDT", "lDDT"):
        diffs = [Decimal(r[metric + "8"]) - Decimal(r[metric + "16"]) for r in rows]
        # Exclude every occurrence of the same chain, including in different mixtures.
        omitted = [mean(d for d, r in zip(diffs, rows) if chain not in r["mixture"].split("+"))
                   for chain in sorted(chains)]
        print(f"C-alpha {metric}   mean {mean(diffs):+.5f}, {sum(d<0 for d in diffs)}/60 lower,"
              f" leaving out one chain {min(omitted):+.5f} to {max(omitted):+.5f}")


if __name__ == "__main__":
    main()

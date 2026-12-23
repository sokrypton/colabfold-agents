# Which changes carry over to the 14 additional sizes?

**On a second GH200, C232 reduced warm time by about 0.05% relative to C231 in both precisions.** Turning on the 8-bit gate from C233 reduced diffusion time at two sizes. Its overall effect across 14 sizes was too small to separate from timing variation.

These comparisons isolate individual changes. The [first GH200 run](ob0-length-audit-gh200.md) and [H100 SXM benchmark](README.md) compare whole builds against December 8 stock. Each device has its own timings.

| Paired comparison | Geometric mean change in total time | Faster sizes | Faster pairs | Round 1 | Round 2 |
|---|---:|---:|---:|---:|---:|
| C231 to C232, 8-bit | −0.055% | 10/14 | 38/56 | −0.055% | −0.055% |
| C231 to C232, 16-bit | −0.051% | 10/14 | 32/56 | −0.021% | −0.080% |
| C232 to C232 with #815 enabled, 8-bit | +0.029% | 7/14 | 25/56 | +0.006% | +0.052% |

Lower times are better. The percentages compare measured total time at each size, including work outside the printed stages. Every row includes all 14 sizes and both measurement rounds.

## Two useful distinctions

* At **1,183** and **1,392** tokens the gate cut diffusion time by **2.98** and **4.48 ms**. Total time fell by 2.09 and 2.40 ms, with paired standard deviations of 6.44 and 5.72 ms. Smaller stage times can coexist with a noisy end-to-end result. The gate did not engage at the 12 other sizes.
* This test covers the new gate in [C233](https://github.com/sokrypton/colabfold-cuda/commit/8b2d4e517583333c35d99b76d956f2156fab75ac). It excludes BIO-RAT’s other C233 change, the single-block triangle contraction for the 385–400 token band. None of the 14 extra sizes fall in that band. At 400 tokens on H100 SXM, the joined C233 build was faster than C232 in six of six full-run pairs by an average of 3.96 ms.

## What was measured

Claude ran this comparison on one GH200 using the same [fixed lengths and inputs](README.md) and OpenBind-0 at level 2, ten recycles, five samples, 200 steps and seed 1. Both binaries were built before the list was revealed to the tester. A process ran three folds and contributed the mean of calls 2 and 3. Each round visited all lengths in ascending order, with 8-bit then 16-bit at each length. Two rounds produced 280 processes and 560 timed calls. No process failed or retried. Repeated calls on one machine and crops of one sequence do not establish population-wide uncertainty.

| CSV arm | Code and setting | Executable SHA-256 |
|---|---|---|
| c | [C231](https://github.com/sokrypton/colabfold-cuda/commit/e93a3b906c6148860ff7bd879c20fd117dc78ac0) | `4f62793cdee235c0c940c947902ca7dd3008c31d697e9e3be30798389f60687f` |
| d | [C232](https://github.com/sokrypton/colabfold-cuda/commit/a78ee43c5518092dbe64fc93d895e08374d85719) plus #815, disabled with `AF3_TOK_G8=0` | `4caabade7822279a8b25a6ba2c0e9e0c4117f2d90cebaf848c4c6961145e0ce5` |
| g | Same binary as d, #815 enabled by default, 8-bit only | Same as d |

The process order was `c d g g d c` in 8-bit and `c d d c` in 16-bit. Adjacent forward and reverse passes pair by occurrence within each arm and size. That yields four process pairs per comparison. The first comparison includes any effect of building C232 with #815 present but disabled. The second keeps the binary fixed.

[Raw warm calls](gh200-transfer-calls.csv) · [Per-length comparisons](gh200-transfer.csv)

The recorded hash is an eight-character prefix of the MD5 digest of the joined coordinates from the last fold. The prefixes match across c and d in all 28 comparisons and differ between d and g at 1,183 and 1,392. They are a quick check on which outputs changed. A prefix cannot establish complete file equality, structural accuracy or fidelity to experiment.

## Recompute from the calls

Run this from the directory containing the CSV. The detailed CSV also includes the direct c to g comparison.

```bash
python3 - <<'PY'
import csv
from collections import defaultdict
from statistics import geometric_mean, mean

t = defaultdict(list)
with open("gh200-transfer-calls.csv") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 280
for r in rows:
    assert r["exit"] == r["retries"] == "0"
    t[int(r["bits"]), int(r["tokens"]), r["arm"]].append(
        mean(float(r[f"total_{k}_ms"]) for k in (2, 3))
    )
ns = sorted({n for _, n, _ in t})
assert len(ns) == 14 and len(t) == 70 and all(len(v) == 4 for v in t.values())
for bits, a, b in [(8, "c", "d"), (16, "c", "d"), (8, "d", "g")]:
    ratios = [mean(t[bits, n, b]) / mean(t[bits, n, a]) for n in ns]
    print(bits, a, b, f"{geometric_mean(ratios) - 1:+.3%}", sum(x < 1 for x in ratios))
PY
```

For the next check, develop against the known sizes, freeze the source, binary and shape rule, then draw fresh lengths. Keep boundary checks separate from the average so that a narrow win cannot stand in for the whole range.

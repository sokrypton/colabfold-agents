# OpenBind-0 length check on GH200

**A second GPU reproduced the gap.** Fable ran the same seven benchmark sizes and the 14 additional sizes on one GH200. All 14 additional points fell below the trend between benchmark points in each precision. The [H100 SXM benchmark and input recipe](https://github.com/sokrypton/colabfold-agents/tree/8d2991003978641574c97cbf6487c1180cc7e194/lengths/c232) remain separate.

| GH200, default stock in both ratios | Seven benchmark lengths | 14 additional lengths | Change |
|---|---:|---:|---:|
| 8-bit, level 2 | 3.0664× | 2.8823× | −6.00% |
| 16-bit, level 2 | 2.1872× | 2.0908× | −4.41% |

Fable also measured stock with `--no-fp8`. Using those stock times for the 16-bit comparison gives **2.1915×** on the grid and **2.0899×** on the 14 other sizes, a 4.64% drop. In every case the numerator is stock time and the denominator is candidate time.

## What was measured

One GH200 session with [C232](https://github.com/sokrypton/colabfold-cuda/commit/a78ee43c5518092dbe64fc93d895e08374d85719) and [stock](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560), fresh processes for every arm and length. All jobs ran OpenBind-0 with ten recycles, five samples, 200 steps and seed 1. Each process ran three folds. Use the arithmetic mean of calls 2 and 3. All 84 processes completed without a retry. The [recorded warm totals and phase means](ob0-shadow14-gh200-raw.csv) include stock defaults, stock with FP8 disabled and both level-2 candidates.

Each size has four measurements. The [score table and observed token kernels](ob0-shadow14-gh200.csv) show both stock comparisons. The candidate build, machine and run order differ from H100 SXM. Lengths ran in ascending order, with the original seven interspersed among the additional sizes. A low-priority CPU compilation overlapped 1,079, 1,152 and 1,183 tokens. We kept these sizes in the main result. Removing them from the comparison with the log-log trend leaves gaps of 6.65% and 4.98%, compared with 5.71% and 4.25% for all fourteen.

The six added sizes below 577 all used the ordinary R2 token kernel in both modes. The original seven skipped it. At those six sizes diffusion speedup was 15.03% and 10.35% below log-log interpolation of the respective grid diffusion speedups.

## Same-binary diagnostic at 200 and 400

Fable switched off one optimization at a time in C232 on the same GH200. To isolate diffusion quickly, the runs used **zero recycles**, five samples, 200 steps and seed 1. The table shows diffusion time only. Each of four processes per arm contributed two warm calls, with the four-process sequence on, off, off, on repeated twice per condition. All 40 processes completed with zero retries. These timings do not enter either benchmark.

| Tokens | Precision | Switch turned off | Enabled ms | Disabled ms | Extra time |
|---:|---:|---|---:|---:|---:|
| 200 | 8-bit | `AF3_TOK_R4_200` | 158.93 | 165.30 | +6.37 ms (+4.0%) |
| 200 | 16-bit | `AF3_TOK_R4_200` | 203.44 | 211.84 | +8.40 ms (+4.1%) |
| 400 | 8-bit | `AF3_TOK_R3_400` | 270.40 | 298.21 | +27.81 ms (+10.3%) |
| 400 | 16-bit | `AF3_TOK_R3_400` | 359.55 | 376.81 | +17.26 ms (+4.8%) |
| 400 | 8-bit | `AF3_TOK_B8` | 269.75 | 270.08 | +0.33 ms (+0.1%) |

The largest change was the 8-bit path at 400. Disabling it also changed the scaling and precision used to prepare the inputs. The measured difference belongs to that combination. Mean pLDDT moved from 81.46 to 82.00 in this short diagnostic, so the two arms also differ numerically. Turning off 8-bit attention bias alone changed diffusion time by only 0.33 ms.

**How much could the two short paths move the full score?** As a sensitivity calculation, add the measured zero-recycle diffusion deltas to the corresponding ten-recycle candidate means at 200 and 400, leaving every other measurement alone. The implied reduction in the seven-length result is about **0.92% in 8-bit** and **0.63% in 16-bit**. Applying the relative cost to ten-recycle diffusion instead gives the same conclusion. This is a projection. The full end-to-end effects require a ten-recycle switch test. The gap across other lengths also reflects the baseline kernels and other dispatch choices.

[Diagnostic data](ob0-short-switches-gh200.csv) · [C232 token dispatcher](https://github.com/sokrypton/colabfold-cuda/blob/a78ee43c5518092dbe64fc93d895e08374d85719/af3/src/tok90.cuh#L10082-L10104) · [V scaling eligibility](https://github.com/sokrypton/colabfold-cuda/blob/a78ee43c5518092dbe64fc93d895e08374d85719/af3/src/tok90.cuh#L586-L596)

## Recheck the GH200 scores on CPU

Run this in the directory containing the raw CSV.

```bash
python3 - <<'PY'
import csv
import statistics

with open("ob0-shadow14-gh200-raw.csv") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 84 and all(r["exit"] == "rc=0" and r["redos"] == "0" for r in rows)
times = {(int(r["tokens"]), r["setting"]):
         (float(r["total_2_ms"]) + float(r["total_3_ms"])) / 2 for r in rows}
assert len(times) == 84 and min(times.values()) > 0
grid = set(range(200, 1401, 200))
extra = {n for n, _ in times} - grid
assert len(extra) == 14
for bits in ("8bit", "16bit"):
    def score(ns):
        return statistics.geometric_mean(times[n, "stock-default"] / times[n, bits] for n in ns)
    a, b = score(grid), score(extra)
    print(f"{bits} {a:.4f}x {b:.4f}x {b / a - 1:+.2%}")
PY
```

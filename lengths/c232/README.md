# OpenBind-0 speedup beyond the seven benchmark lengths

**The seven benchmark points overstate the speedup on this test.** On [WARP C232](https://github.com/sokrypton/colabfold-cuda/commit/a78ee43c5518092dbe64fc93d895e08374d85719), 14 additional sizes gave **2.8891× in 8-bit and 2.1030× in 16-bit**. Both modes stayed faster than [December 8 stock](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560) at every size. The largest average shortfall came below 577 tokens. These jobs all come from one repeated sequence, so the numbers describe sensitivity to length for this workload.

| Input sizes | 8-bit | 16-bit |
|---|---:|---:|
| [Seven benchmark lengths](bench7-c232.csv) | 3.1013× | 2.2180× |
| [Fourteen additional lengths](shadow14-c232.csv) | 2.8891× | 2.1030× |
| Change in geometric mean | **−6.84%** | **−5.18%** |
| Seven odd lengths | 2.8964× | 2.1076× |
| Seven multiples of eight | 2.8818× | 2.0984× |

![Measured speedups at the seven benchmark sizes and the 14 additional sizes. All extra observations lie below the trend interpolated from the seven sizes.](ob0-length-audit.png)

A [separate GH200 run](ob0-length-audit-gh200.md) found the same pattern. The speedup fell by 6.00% in 8-bit and 4.41% in 16-bit. The report includes all 84 measurements and a short-input diagnostic.

In a [paired follow-up on another GH200](ob0-length-transfer.md), C232 reduced warm time by about 0.05% relative to C231 in both precisions across the 14 extra sizes. The report also isolates the 8-bit gate added in C233.

## What the gap means

Each dot is an observed stock-to-C232 speedup at the **same length**. The dashed lines interpolate the seven benchmark ratios between their two neighbors in log length and log speedup. They describe a trend, with no assumption that real kernels vary smoothly. All 14 added points fall below that trend in both modes. The size of the shortfall is −6.50% and −4.95% after this adjustment. Using linear length and log speedup instead gives −6.28% and −4.90%.

Two effects contribute. Relative to the same interpolation of each timer separately, stock ran **1.78% faster** than expected on the extra inputs. C232 took **5.05% more time in 8-bit and 3.33% more in 16-bit**. Shape effects in the stock kernels also matter.

| Measured change vs interpolated speedup | Sizes | 8-bit overall | 16-bit overall | 8-bit diffusion | 16-bit diffusion | 8-bit trunk | 16-bit trunk |
|---|---:|---:|---:|---:|---:|---:|---:|
| 200–576 | 6 | −10.36% | −7.42% | −15.16% | −9.47% | −6.83% | −5.83% |
| 577–1,400 | 8 | −3.50% | −3.05% | −4.36% | −2.51% | −2.97% | −2.94% |

The split at 577 follows the [token attention dispatcher](https://github.com/sokrypton/colabfold-cuda/blob/a78ee43c5518092dbe64fc93d895e08374d85719/af3/src/tok90.cuh#L10082-L10104). We chose this diagnostic after seeing the timings. Each phase ratio uses its own stock and candidate times. Phase percentages cannot be added to recover the overall gap.

**Where to look first.** For five samples and 16 heads on a 132-SM H100, the ordinary short R2 path covers 336 of the 1,201 integer sizes from 200 to 1,400. The seven benchmark lengths skip all 336. The six shortest extra inputs land in that band. At 200 and 400 the code can use dedicated one-wave schedules. The long path starts at 577. This makes the common short path a useful target for profiling. The difference between the two bands alone cannot prove which optimization caused the gap.

| Selected shape conditions in C232 | Benchmark | Additional | All integers from 200 to 1,400 |
|---|---:|---:|---:|
| [R4 at 193–208 or R3 at 385–400](https://github.com/sokrypton/colabfold-cuda/blob/a78ee43c5518092dbe64fc93d895e08374d85719/af3/src/tok90.cuh#L568-L573) | 2/7 | 0/14 | 25/1,201 |
| [Ordinary R2 for short jobs](https://github.com/sokrypton/colabfold-cuda/blob/a78ee43c5518092dbe64fc93d895e08374d85719/af3/src/tok90.cuh#L10091-L10103) | 0/7 | 6/14 | 336/1,201 |
| [Pre-scaled V eligibility](https://github.com/sokrypton/colabfold-cuda/blob/a78ee43c5518092dbe64fc93d895e08374d85719/af3/src/tok90.cuh#L586-L596) | 7/7 | 8/14 | 849/1,201 |
| [8-bit token bias](https://github.com/sokrypton/colabfold-cuda/blob/a78ee43c5518092dbe64fc93d895e08374d85719/af3/src/tok90.cuh#L73-L81) | 6/7 | 2/14 | 328/1,201 |
| [8-bit triangle schedule at 792 and 800](https://github.com/sokrypton/colabfold-cuda/blob/a78ee43c5518092dbe64fc93d895e08374d85719/af3/src/flash90.cuh#L8531-L8544) | 1/7 | 0/14 | 2/1,201 |
| [16-bit triangle 4×3 with packed Q](https://github.com/sokrypton/colabfold-cuda/blob/a78ee43c5518092dbe64fc93d895e08374d85719/af3/src/common.cuh#L293-L302) | 1/7 | 0/14 | 2/1,201 |
| [16-bit Q written last at five samples](https://github.com/sokrypton/colabfold-cuda/blob/a78ee43c5518092dbe64fc93d895e08374d85719/af3/src/denoisegemm90.cuh#L2190-L2196) | 1/7 | 2/14 | 60/1,201 |

These rows overlap. They count length eligibility under the normal Hopper settings with the other conditions satisfied. Runtime choices also depend on [precision, memory layout and other gates](https://github.com/sokrypton/colabfold-cuda/blob/a78ee43c5518092dbe64fc93d895e08374d85719/af3/src/diffusion.cuh#L3081-L3087). The two lengths 792 and 800 are the full set of multiples of eight with 13 query tiles and a final tile of 17–32 rows. Such a narrow rule can reflect real geometry. The audit measures how often the benchmark visits each class. It does not assign a time saving to a selector.

## Robustness checks

- **Timing variation.** Using only call 2 gives 2.8883× and 2.1011× on the extra inputs. Using only call 3 gives 2.8898× and 2.1049×. Even giving the extra set the most favorable observed warm times and the grid the least favorable, the differences are −6.42% and −4.72%.
- **Sampling.** Choosing one of the two test lengths in each band gives 128 possible seven-length comparisons. Every combination scored lower. The observed range is −8.82% to −4.82% in 8-bit and −6.86% to −3.48% in 16-bit. Removing one entire band at a time gives −7.72% to −5.89% and −5.65% to −4.38%. These sensitivity ranges describe only the observed inputs.
- **Alignment.** Both the odd and 8-aligned groups showed a shortfall. Their lengths differ, so this comparison cannot isolate the cost of alignment. Other even sizes are underrepresented by design.
- **Repeatability.** All 42 additional processes completed. All 126 calls had 11 trunk passes, five samples and 200 diffusion steps, with zero redos. All 798 groups of three corresponding files matched after normalizing the two filename-dependent CIF identifiers. This checks repeatability within a mode. It says nothing about accuracy against experimental structures.
- **Run order.** The seven points use the recorded C232 run and stored stock timings. Stock and C232 were rerun on the 14 extra sizes. The grid and the extra inputs ran in separate time windows. Each seven-size subset of the extra inputs ran stock first, then 8-bit, then 16-bit, in ascending length within each mode. Timing drift and order effects may remain.
- **Same-session candidate rerun.** A [second sweep of C232 on the seven points](bench7-c232-repeat.csv) against the same recorded stock times gave 3.1082× and 2.2167×. The changes from the original scores were +0.22% and -0.06%. The extra inputs still scored 7.05% and 5.13% lower. This check isolates candidate timing drift. It does not control for stock drift.

## Measurements

One H100 SXM 80 GB. OpenBind-0 with seed 1, ten recycles, five samples and 200 steps. Stock used its default precision for both ratios. C232 used `--approx=2` and `--approx=2 --no-fp8`. The timer is the reported total for one forward call. Average calls 2 and 3 inside each process, divide stock by candidate at that size, then take the geometric mean across sizes. The first call is retained in the [189 call records](lengths-c232-calls.csv) and excluded from scoring. The stock benchmark archive also has a fourth call outside this comparison.

| Tokens | Set | Stock ms | 8-bit ms | 16-bit ms | 8-bit speedup | 16-bit speedup |
|---:|:---:|---:|---:|---:|---:|---:|
| 224 | B | 768.60 | 340.95 | 415.30 | 2.2543× | 1.8507× |
| 237 | A | 855.35 | 360.75 | 439.40 | 2.3710× | 1.9466× |
| 333 | B | 1,371.55 | 573.70 | 749.45 | 2.3907× | 1.8301× |
| 424 | A | 2,013.55 | 797.20 | 1,050.10 | 2.5258× | 1.9175× |
| 504 | B | 2,610.90 | 996.10 | 1,312.65 | 2.6211× | 1.9890× |
| 567 | A | 3,301.60 | 1,182.20 | 1,607.95 | 2.7928× | 2.0533× |
| 728 | A | 5,422.40 | 1,799.70 | 2,546.40 | 3.0129× | 2.1294× |
| 863 | B | 7,563.35 | 2,449.05 | 3,461.90 | 3.0883× | 2.1847× |
| 912 | B | 8,560.60 | 2,727.25 | 3,891.20 | 3.1389× | 2.2000× |
| 1,079 | A | 12,393.45 | 3,834.30 | 5,454.35 | 3.2323× | 2.2722× |
| 1,152 | A | 13,835.15 | 4,115.85 | 6,004.40 | 3.3614× | 2.3042× |
| 1,183 | B | 15,078.65 | 4,543.40 | 6,654.35 | 3.3188× | 2.2660× |
| 1,343 | A | 19,642.65 | 6,024.60 | 8,748.80 | 3.2604× | 2.2452× |
| 1,392 | B | 21,683.45 | 6,232.25 | 9,222.50 | 3.4792× | 2.3511× |

Set A was run first and scored 2.9142× and 2.1190×. Set B followed and scored 2.8642× and 2.0871×. Both sets were frozen together. Each covers all seven bands, alternating which set takes the odd draw.

## Reproduce the draw and scores

The SHA-256 rank below uses the full C232 commit as its seed. We fixed the lengths before this sweep and verified that regenerating the [seven reference inputs](https://github.com/sokrypton/colabfold-agents/blob/e58ef2aacf00bbf4bd51676dfd89cbf5925af2d0/BENCHMARK.md#make-the-seven-jobs-on-cpu) reproduced them byte for byte. Each band is clipped to 200–1,400 and excludes its own benchmark point. All jobs use the first 1,024 records of the same tiled 5CAJ chain A alignment. Changes in length can also change the number of atoms and subsets. For a rerun, replace the length loop in the input recipe with the printed list, keep the same job names, and check the [input hashes](ob0-shadow14-inputs.csv).

From the directory containing both timing CSVs, use Python 3.8 or later. No GPU is needed to rescore.

```bash
python3 - <<'PY'
import csv
import hashlib
import math
import statistics

commit = "a78ee43c5518092dbe64fc93d895e08374d85719"
grid = list(range(200, 1401, 200))
extra = []
for center in grid:
    band = range(max(200, center - 100), min(1400, center + 99) + 1)
    for odd in (True, False):
        group = [n for n in band if n != center and (n % 2 if odd else n % 8 == 0)]
        def rank(n):
            return hashlib.sha256(f"{commit}/offgrid-v1/{n}".encode()).digest()
        extra.append(min(group, key=rank))

def score(path, sizes):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    if sorted(int(r["tokens"]) for r in rows) != sorted(sizes):
        raise ValueError(f"Unexpected or missing lengths in {path}")
    def warm(row, mode):
        first, a, b = [float(row[f"{mode}_{i}_ms"]) for i in (1, 2, 3)]
        if not all(math.isfinite(x) and x > 0 for x in (first, a, b)):
            raise ValueError("Invalid call time")
        return (a + b) / 2
    return [statistics.geometric_mean(warm(r, "stock") / warm(r, mode)
                                      for r in rows) for mode in ("8bit", "16bit")]

print("Extra lengths", sorted(extra))
g = score("bench7-c232.csv", grid)
h = score("shadow14-c232.csv", extra)
for label, a, b in zip(("8-bit", "16-bit"), g, h):
    print(f"{label}  {a:.6f}x  {b:.6f}x  {b/a - 1:+.2%}")
PY
```

## How to use this result

Keep the seven benchmark points for continuity and list a separately labeled check on other sizes for major changes. Develop against shape families, including partial tiles and masked rows. For an independent check, freeze the code and binary, then draw fresh lengths before timing. Once a panel has guided work, use it for regression testing. Vary sequence family, atom density, chain count and MSA depth in a separate check before drawing conclusions about real workloads.

[Original discussion](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-8008240419) · [Benchmark recipe](https://github.com/sokrypton/colabfold-agents/blob/e58ef2aacf00bbf4bd51676dfd89cbf5925af2d0/BENCHMARK.md) · [Recorded stock build](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560) · [Recorded WARP build](https://github.com/sokrypton/colabfold-cuda/commit/a78ee43c5518092dbe64fc93d895e08374d85719)

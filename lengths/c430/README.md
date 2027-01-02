# OpenBind-0 at 21 lengths on C430

On both extra draws combined, 8-bit reached **3.271×** and 16-bit reached **2.396×**. The gaps to the standard seven were **3.93%** and **3.17%**. The corresponding gaps at [C416](../c416/) were 3.93% and 3.87%.

[Transfer plot](../tracking/README.md) · [Gap over time](../tracking/README.md#seven-fixed-random-lengths) · [Pick a length](../LEDGER.md) · [Seven-length scores](../../BENCHMARK.md#dense-attention-at-21-lengths-on-c430)

| Dense | Standard seven | First draw | Second draw | Both draws | Gap |
|---|---:|---:|---:|---:|---:|
| 8-bit | 3.404× | 3.250× | 3.291× | 3.271× | −3.93% |
| 16-bit | 2.474× | 2.382× | 2.410× | 2.396× | −3.17% |

Only the [seven standard jobs](../../benchmarks/ob0-warp-calls.csv#L597-L610) determine the score. C416 and C430 use the same [first draw](../c234/draw.csv) and [second draw](../c378/draw.csv) of seven additional inputs each. Developers know both sets, so use fresh inputs for independent confirmation.

## What changed since C416

| Change in speedup | Standard seven | First draw | Second draw | Both draws | Extra jobs faster |
|---|---:|---:|---:|---:|---:|
| 8-bit | +0.03% | −0.05% | +0.13% | +0.04% | 8 of 14 |
| 16-bit | −0.13% | +0.83% | +0.36% | +0.60% | 11 of 14 |

See [changes at each length](since-c416.csv). Positive speedup changes are faster. Negative time changes indicate the number of milliseconds saved. These separate runs had two warm calls per job. Small differences can reflect timing variation.

**Where the 16-bit gains came from.** [ORBIT’s breakdown](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8293476564) attributes 50.4% of the gain on the 14 extra lengths to 1,027, 1,083, 1,105 and 1,123 tokens. Together they saved 209.35 ms overall and 217.45 ms in diffusion. The job at 1,357 accounted for another 21.9% of the gain and saved 146.75 ms in the trunk. The shares use each group’s sum of log(C416 time / C430 time) divided by the sum across all 14. They describe where time changed across builds.

**The length set misses some improvements.** No job falls between 449 and 544 tokens or between 257 and 268. Only 678 lands in the shorter [C429 strip range](../LEDGER.md#16-bit-diffusion-on-c429). At 678, 16-bit diffusion time changed by −21.90 ms. A full-run comparison includes every intervening change. Use a [same-executable switch test](paired-ms.csv) to attribute a gain.

**Where to look.** Relative to WARP’s own local timing curve, the largest excess was 386 ms at 1,301 tokens in 8-bit and 437 ms at 1,357 tokens in 16-bit. At 252 tokens the stock build was 10.83% faster than its own curve, which made the speedup look small.

## How the fit works

The [comparison](comparison.csv) uses December 8 stock time divided by measured warm time at each length. The [summary](summary.csv) takes geometric means of those ratios. Its gap is the relative difference between the combined extra inputs and the benchmark in each length band.

For each additional length the [ledger](ledger.csv) interpolates log speedup against log length between the two nearest standard jobs. Dividing measured stock time by that speedup gives a target time. Positive gap in milliseconds means the measured job took longer. The final four columns instead compare WARP’s total and stage times to separate fits of those same times. A slow stock job can hide a slow WARP job. See the [separate time curves](../tracking/README.md#which-time-changed).

## Reproduce the numbers

Gemini timed one [C430 executable](https://github.com/sokrypton/colabfold-cuda/commit/56f8cd360a71b1d46bb3edd585bf43890bcb51ac) with CUDA 13.0.88 on one H100 SXM. Its SHA-256 was `216086cde2ac712d2c1ff3c65b14fd2328ae12a2d8f1a1c2f5409a6049a995b2`. Both modes used `--approx=2`, seed 1, ten recycles, five samples and 200 steps. The 16-bit job added `--no-fp8`. Sparse attention and token merging were off.

All 42 jobs wrote PDB files. The [launch notes](launch.md) include the build command, batch rows, environment, checksums and timer boundary.

The [standard and first-draw calls](../tracking/calls.csv) and [second-draw calls](second-draw.csv) record three calls per process. We average calls 2 and 3. Every job repeated all 19 files across calls with no retry. Ranked PDB digests matched C416 on 38 of 42 jobs. The 16-bit output changed at 1027, 1083, 1105, 1123 tokens. These inputs cannot establish structural accuracy.

Run `python3 lengths/tracking/checkpoint.py --check` from the repository root to verify the saved tables. [All chart commands](../tracking/README.md#add-a-checkpoint) use the same calls.

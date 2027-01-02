# OpenBind-0 at 21 lengths on C455

[WARP C455](https://github.com/sokrypton/colabfold-cuda/commit/dd2cd3a310f6600d9ca947d9150c10c6521368d8) reached **3.404× in 8-bit** and **2.480× in 16-bit** on the [seven scored inputs](../../benchmarks/ob0-warp-calls.csv#L681-L694). The same binary ran two additional sets of seven inputs. Across all 14 extra lengths, the gap was **3.53% in 8-bit** and **3.19% in 16-bit**, compared with 3.93% and 3.17% on C430.

[21 lengths](../tracking/README.md) · [Gap by commit](../tracking/README.md#seven-fixed-random-lengths) · [Length ledger](../LEDGER.md) · [All timings](comparison.csv)

| Precision | Scored seven | First draw | Second draw | Both draws | Gap |
|---|---:|---:|---:|---:|---:|
| 8-bit | 3.404× | 3.268× | 3.300× | 3.284× | −3.53% |
| 16-bit | 2.480× | 2.385× | 2.416× | 2.400× | −3.19% |

Speedups on the four extra jobs below 500 tokens trailed the 200- and 400-token benchmarks by **8.0% in 8-bit** and **6.2% in 16-bit**. From 500 through 1,400 tokens, the gaps were 1.7% and 2.0%. Each comparison uses the standard and extra inputs in that range. No extra length counts toward either speed goal.

## What changed since C430

| Precision | Speedup change on scored inputs | Speedup change on 14 extra inputs | Extra inputs with lower latency | Identical top PDBs |
|---|---:|---:|---:|---:|
| 8-bit | −0.02% | +0.39% | 10/14 | 18/21 |
| 16-bit | +0.23% | +0.20% | 12/14 | 21/21 |

The table below shows the largest drop and the largest rise in job time among the extra inputs in each precision. Negative times indicate a saving. [All 42 comparisons](since-c430.csv) include the confidence pass.

| Precision | Tokens | Job change, ms | Trunk change, ms | Diffusion change, ms |
|---|---:|---:|---:|---:|
| 8-bit | 1,105 | −30.70 | −25.25 | −4.40 |
| 8-bit | 1,083 | +8.00 | +4.75 | +2.45 |
| 16-bit | 767 | −13.85 | −6.25 | −7.65 |
| 16-bit | 252 | +0.30 | +0.60 | −0.40 |

Compared with [C430](../c430/README.md), the 8-bit top-ranked PDB file changed at 400, 678 and 767 tokens. All 21 top-ranked files were unchanged in 16-bit. These single-chain jobs measure runtime and repeatability. Assess complex accuracy on [experimental structures](../../README.md#openbind-0-accuracy-by-commit).

## How the fit works

The [comparison](comparison.csv) uses December 8 stock time divided by measured warm time at each length. The [summary](summary.csv) takes geometric means of those ratios. Its gap is the relative difference between the combined extra inputs and the benchmark in each length band.

For each additional length the [ledger](ledger.csv) interpolates log speedup against log length between the two nearest standard jobs. Dividing measured stock time by that speedup gives a target time. Positive gap in milliseconds means the measured job took longer. The final four columns compare WARP’s total and stage times to separate fits of those same times. A slow stock job can hide a slow WARP job. See the [separate time curves](../tracking/README.md#which-time-changed).

## How to reproduce the comparison

Gemini used one H100 SXM with CUDA 13.0.88, OpenBind-0, 1,024 MSA rows, 10 recycles, five samples, 200 diffusion steps, seed 1 and `--approx=2`. The 16-bit runs also use `--no-fp8`. Both optional flags were off. All inputs use the archived time from [December 8 stock](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560) at their own length.

The seven standard jobs ran first. The extra jobs ran later with the same executable. Its SHA-256 was `f126090d5187e5c733fdf624e4ab8a744d3899a1e200efae4bb0d078b708fcf7`. The [launch record](launch.csv) preserves the measurement windows and per-job log hashes. The first attempt at the second 16-bit draw stopped after six lengths when the temporary input for length 1,301 disappeared. We used the complete seven-job rerun for that draw. Each process ran three calls. The first warmed up the job. We averaged the next two times at each length, then took the geometric mean of the stock-to-WARP ratios.

| Extra 14 only | Call 2 alone | Call 3 alone |
|---|---:|---:|
| 8-bit | 3.2836× | 3.2837× |
| 16-bit | 2.3968× | 2.4041× |

All 19 output hashes agreed between warm calls for each of the 42 jobs. No overflow or retry was recorded. The [standard and first-draw rows](../tracking/calls.csv) and [second-draw rows](second-draw.csv) include all three times. Follow the [tracking checks](../tracking/README.md#how-we-measure) to rebuild the comparison.

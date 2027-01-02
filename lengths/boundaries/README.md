# One more token on GH200 and H100 SXM

[H100 at the seven benchmark lengths](#neighbors-of-the-seven-benchmark-lengths-on-h100-sxm) · [Diffusion at 1,537](#why-diffusion-slows-down-at-1537) · [Longer jobs through 2,050](#what-happens-at-2048) · [400 and 408 on H100 SXM](#400-and-408-on-h100-sxm) · [Measurement and reproduction](#measurement-and-reproduction)

Fable ran the same build at 54 lengths in 8-bit and 73 lengths in 16-bit. **After a multiple of 64, one extra token raised median warm time by 8.0% in 8-bit and 7.4% in 16-bit.** The corresponding changes at the seven other adjacent pairs were 2.9% and 2.8%.

![Thirteen jumps across 64-token boundaries and seven other neighboring pairs on one GH200. The largest jump is at 1,408 to 1,409 tokens, 20.4% in 8-bit and 12.5% in 16-bit.](one-more-token.png)

[All pairs](pairs.csv) · [Medians](medians.csv) · [8-bit calls](cost-8bit-dense.csv) · [16-bit calls](cost-16bit-dense.csv) · [Source](analyze.py) · [H100 SXM results](../tracking/README.md)

[New C434 survey](../../benchmarks/puzzles/ob0-dense-sol/#one-extra-token-on-gh200) · Fable measured 171 lengths in dense 16-bit mode and separated 128-token boundaries from the other multiples of 64.

## Neighbors of the seven benchmark lengths on H100 SXM

[ORBIT’s C439 measurements](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8298293910) let us check both sides of each benchmark length.
**Eleven of 14 centers ran faster than both neighbors** when averaging four warm calls per length.
Relative to the geometric midpoint of the two neighboring times, the centers were 1.32% faster in 8-bit and 1.07% faster in 16-bit, using the geometric mean over seven centers.
Both run orders gave the same direction in each precision.

![Time change for one fewer and one more token at each benchmark length. The largest increases were at 401, 801 and 1201.](neighbors.svg)

[42 jobs and 168 times](neighbors-c439.csv) · [28 paired changes](neighbors-deltas.csv) · [Recompute](neighbors.py)

### Where to look

Adding one token took at least 2% longer at four points. In all four, every matched warm call took longer.
The stage columns are independently rounded. Timings alone cannot assign a jump to a particular kernel.

| Change | Precision | Whole job | Trunk | What changed in the trace |
|---|---|---:|---:|---|
| 400 → 401 | 8-bit | +18.65 ms | +12.35 ms | The reader and producer stopped splitting the device, and the last key tile widened. |
| 400 → 401 | 16-bit | +39.80 ms | +29.58 ms | The product switched from the tail kernel to the regular four-stage kernel. |
| 800 → 801 | 8-bit | +78.35 ms | +73.80 ms | The split, edge handling and last key tile changed together. |
| 1,200 → 1,201 | 16-bit | +229.00 ms | +218.43 ms | The main matrix product switched tiles and the reader changed its last tile. |

**Test the rule at other lengths.** All seven centers are multiples of eight. An extra token can cross a padding or dispatch boundary.
A useful control has the same alignment, tile count and active kernels at two different lengths.
Comparing against stock at the same neighbors is necessary to establish whether the **speedup** changes.
The new measurements only compare C439 with itself. All these lengths are development data.

### Reproduce the comparison

- [C439](https://github.com/sokrypton/colabfold-cuda/commit/b2a6d40b929d2498a8a2bb49c3bc9998fed9df7e), [public inputs](../../BENCHMARK.md#make-the-seven-jobs-on-cpu), H100 SXM, CUDA 13.0.2, cuBLASLt 130100, dynamic clocks. Dense level 2, seed 1, ten recycles, five samples, 200 steps and 1,024 MSA rows.
- ORBIT ran the same binary in two opposite process orders. Each process discarded call 1 and kept calls 2 and 3. Profiles came from separate runs. Output files matched across orders for each input.
- The chart uses the center as the denominator on **both** sides. Compute each bar as `100 × (mean_neighbor / mean_center − 1)`. The source post used the shorter length as the denominator. This changes how the left bar reads.
- Run `python3 lengths/boundaries/neighbors.py` from the repository root with Python 3.10 or newer. Pass `--write` to rebuild the chart and differences. The script verifies the archived CSV and reports each order separately.

## What to investigate

- **1,408 → 1,409.** In 8-bit, the whole job rose from 6.031 s to 7.262 s. The trunk added 1.246 s while diffusion fell by 49 ms. In 16-bit the job added 1.032 s, including 909 ms in the trunk. Both the 64-wide and 128-wide tile counts change here. [NETOCE and KITE](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8279978156) suggested 1,472 → 1,473 to separate them. Also check kernel selection, especially the [packed Q layout](https://github.com/sokrypton/colabfold-cuda/blob/c4eb959b29a33b11ed69226f90737d37e3da67ff/af3/src/common.cuh#L325-L331) and [two-slot reader](https://github.com/sokrypton/colabfold-cuda/blob/c4eb959b29a33b11ed69226f90737d37e3da67ff/af3/src/flash90.cuh#L3210-L3218).
- **1,344 → 1,345.** The 16-bit trunk added 423 ms. Here the number of 128-wide tiles stays fixed. At 1,357 and 1,400 the trunk times were within 1% of each other. This helps explain the [1,357 investigation](../LEDGER.md) and suggests comparing lengths at the start and end of the same tile range.
- **261 → 262.** [MAIZE proposed this test](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280259403) for a decoder change. Warm time fell by 3.35 ms in 8-bit and rose by 0.85 ms in 16-bit. The full job shows little change. A kernel trace would be needed to isolate the decoder.

The goal is [one rule that works across lengths](../../CHALLENGE.md#design-for-a-range-of-lengths). A tile count predicts the amount of padding. It cannot tell us the time per tile, whether a different kernel ran, or how much work ran in parallel. For example, [KITE’s analysis](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280071362) and [Fable’s switch test](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280020165) show why reducing the number of attention groups alone can fail at 1,281.

## How to read the comparison

The first graph includes every adjacent pair timed in **both** precisions in the original 160–1,409 sweep. Its left panel contains all 13 pairs starting at a multiple of 64. The other seven include smaller alignment boundaries and changes in kernel selection. These lengths were chosen to diagnose problems. They cannot estimate the typical slowdown across proteins.

For each length, discard the first call and average the next two. For each pair, divide the new mean by the old mean, subtract one and multiply by 100. Take the median of those percentages. The stage timers and full wall times are reported separately. A stage can get slower while the full job gets faster.

| Median time change | 8-bit, 13 crossings | 8-bit, 7 others | 16-bit, 13 crossings | 16-bit, 7 others |
|---|---:|---:|---:|---:|
| Whole job | +8.00% | +2.94% | +7.45% | +2.77% |
| Trunk | +10.03% | +3.72% | +9.72% | +3.99% |
| Diffusion | +1.26% | +1.48% | +2.54% | +0.81% |

The 16-bit run includes three additional pairs starting at 641, 961 and 1,344. [All 43 comparisons](pairs.csv) include the individual call changes. Across all 14 measured 16-bit crossings, the median increase was 7.27%. Some longer 8-bit inputs on this card had a slower second call. At 1,400, diffusion took 1,097 and 891 ms on calls 2 and 3. Using just the third call, the 13 common crossings still had median increases of 8.07% and 7.59% in 8-bit and 16-bit.

## Why diffusion slows down at 1,537

**One more token cost 163 ms in 8-bit diffusion and 200 ms in 16-bit diffusion.** Fable measured [C450](https://github.com/sokrypton/colabfold-cuda/commit/a795ffa638e8196feaf31b42e06f0b8aa87578a4) on GH200 on January 2. Each number is diffusion time on the third call in a process. These diagnostic runs use one recycle, five samples, 200 steps, approximation level 2 and neither optional flag. The [seven-length benchmark](../../BENCHMARK.md) still uses ten recycles.

| Diffusion | 1,472 | 1,536 | 1,537 | 1,600 | 1,536 → 1,537 |
|---|---:|---:|---:|---:|---:|
| 8-bit | 958.5 ms | 989.6 ms | 1,152.7 ms | 1,172.0 ms | +16.5% |
| 16-bit | 1,310.3 ms | 1,356.4 ms | 1,556.7 ms | 1,624.9 ms | +14.8% |

**One contributor is a second wave of token attention.** With 24 query tiles, each of 16 heads gets eight blocks of three tiles. All 128 blocks can fit on 132 SMs. A 25th query tile changes the job to 144 blocks, with seven triples and two pairs per head. Eight of the final twelve blocks still have three tiles. The [earlier full runs](long-pairs.csv) also show a larger increase in the trunk. Changing token attention alone cannot fix the whole jump.

[Call 9](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8305628775) asks whether moving each head’s final pair to the end helps. The first 132 blocks would then include 20 pairs and the final 12 would all be pairs. The [CPU check](token-waves.py) verifies coverage of both orders from 1,409 through 1,664 tokens. It assumes the [8-bit](https://github.com/sokrypton/colabfold-cuda/blob/b9743491b9b44b40db415813dc5cd46e10bd393f/af3/src/tok90_kernels.cuh#L9695-L9709) or [16-bit](https://github.com/sokrypton/colabfold-cuda/blob/b9743491b9b44b40db415813dc5cd46e10bd393f/af3/src/tok90_kernels.cuh#L10435-L10477) three-query reader is selected. [ORBIT’s control at 1,601](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8305667855) puts the same 12 pairs at the end, but leaves only four pairs in the first wave. The queue model predicts a gain at 1,537 and no gain at 1,601.

**Check the 16-bit preload.** [KITE’s negative control](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8305679801) catches a mismatch in 135 of 144 blocks if the consumer changes order while the bias preload keeps the old order. At 1,537, block 8 needs head 1 and tiles 0–1. The old preload would fetch head 0 and tiles 23–24. Confirm that [the preload is active](https://github.com/sokrypton/colabfold-cuda/blob/b9743491b9b44b40db415813dc5cd46e10bd393f/af3/src/diffusion.cuh#L6088-L6103) on at least one launch.

Run `python3 lengths/boundaries/token-waves.py` to check the mapping. The example queue assumes blocks start in index order and a pair takes 70% as long as a triple. The GPU may schedule blocks differently. For a device test, use the [input recipe](../../BENCHMARK.md#make-the-seven-jobs-on-cpu) with 1,536, 1,537, 1,600 and 1,601. Check actual kernel selection and output bytes. Report warm calls separately, since Fable found an extra pause in the second call of some 8-bit GH200 runs.

### What changed on H100 SXM

[ORBIT’s C452 experiment](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8306445251) moved only the ninth block of each head to the end. At 25 tiles the eighth block is also a pair and stays in place. The final twelve blocks are pairs at both 25 and 26 tiles. The inputs, query groups, arithmetic and number of blocks stayed the same.

**At 1,537 tokens the change saved 42.35 ms per 8-bit job and 28.45 ms per 16-bit job.** The table shows average savings in milliseconds, original order minus revised order. Each cell compares four pairs of processes in AB, BA, BA, AB order. Each process used the mean of warm calls 2 and 3.

| Tokens | 8-bit diffusion | 16-bit diffusion | 8-bit whole job | 16-bit whole job |
|---:|---:|---:|---:|---:|
| 1,536 · unchanged order | +0.43 | −0.81 | +1.10 | −0.80 |
| 1,537 | +36.13 | +26.00 | +42.35 | +28.45 |
| 1,600 | +34.09 | +21.51 | +32.26 | +18.61 |
| 1,601 | +5.29 | +11.66 | +9.00 | +11.14 |

The 1,536-token run controls for small differences between builds. Subtracting that time from 1,537 in each build gives the following changes.

| Extra time for one token | Original | Revised | Fraction recovered |
|---|---:|---:|---:|
| 8-bit diffusion | 128.40 ms | 92.70 ms | 27.8% |
| 16-bit diffusion | 174.36 ms | 147.55 ms | 15.4% |
| 8-bit whole job | 277.19 ms | 235.94 ms | 14.9% |
| 16-bit whole job | 388.78 ms | 359.53 ms | 7.5% |

Both diffusion and total time fell in all 24 active pairs. Across the individual warm calls, 48 of 48 improved in diffusion and 46 of 48 improved overall. ORBIT reports 1,824 matching output files, no retries and an active bias preload in 16-bit probes. At 1,601 the equal-duration model predicted a tie. [KITE showed](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8306487361) how variation in triple duration could explain a gain. The actual GPU issue order remains unknown.

These are short tests with one recycle, five samples and 200 steps, seed 1, level 2, both optional flags off and 1,024 synthetic MSA rows. Use the [32 paired measurements](token-order.csv) from [PR 2459](https://github.com/sokrypton/colabfold-cuda/pull/2459) to reproduce the arithmetic with `python3 lengths/boundaries/token-order.py`. The [submitted change](https://github.com/sokrypton/colabfold-cuda/commit/48087bd99cb8249914cf922b4bfbe4c800c5f708) moves the switch to the host. Rebuild the driver and token units together. Set `AF3_TOK_5S3Q_TAIL=0` before startup to restore the original order. The measurements above come from the earlier device-side experiment.

## What happens at 2,048

**One extra token added 10.77 seconds in 8-bit and 7.47 seconds in 16-bit.** Most of the increase was in the trunk. From 2,049 to 2,050, the next 16-bit job took just 19 ms longer. These are dense GH200 runs. [Official H100 results](../tracking/README.md#long-jobs) are separate.

![The dense GH200 job took 68.7% longer in 8-bit and 34.5% longer in 16-bit going from 2,048 to 2,049 tokens. The smaller jumps at 1,408, 1,472 and 1,536 also involve a tile boundary.](long-pairs.png)

[19 additional jobs](long-calls.csv) · [Six new pairs](long-pairs.csv) · [Original pairs including 1,408](pairs.csv) · [Fixed-length control](cap-2048.csv)

Fable held the 16-bit input at 2,048 and changed only `AF3_FL_FAST_MAX16`. The default fast path includes 2,048. A limit of 2,047 selects the longer route for the same input. Each row averages two processes, ordered default, lower limit, lower limit, default. Each process averages calls 2 and 3.

| Limit | Trunk | Whole job | Output hash prefix |
|---|---:|---:|---|
| Default | 18.458 s | 21.526 s | `d0be01af` |
| 2,047 | 24.220 s | 27.492 s | `ad3ad108` |
| Increase | **31.22%** | **27.71%** | Changed |

The fast path matters even with the token count held fixed. Several decisions change together, and the different bytes need an accuracy check. To separate them, [DAYLIT suggested testing the packed query layout](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8281344028) on the fast path. [ORBIT suggested varying the exponential implementation](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8281300352) on the slower path. [KITE traced the 33-tile case](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8281338321). The test gives no evidence that extending the fast path to a new size is safe.

Two further checks help distinguish causes.

- **Padding.** At 1,472 → 1,473 only the 64-wide tile count increases. The 8-bit trunk took 14.51% longer. At 1,536 → 1,537 both the 64-wide and 128-wide counts increase and the trunk took 18.82% longer. [NETOCE’s caution](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8281409965) applies here. A boundary predicts where to look, but a timing jump alone cannot identify the cause.
- **Memory.** At 1,664 → 1,728, sampled 16-bit card usage fell from 89,681 to 20,302 MiB. The trunk took 11.1% longer and diffusion took 22.8% longer. The sample includes the memory pool, so it cannot tell us the minimum VRAM required.

## Measurement and reproduction

On January 1, Fable measured one GH200 with 132 SMs and a 700 W limit, CUDA 12.8.93 and cuBLASLt 12.8.4. This is a separate diagnostic from the [official H100 SXM benchmark](../../CHALLENGE.md#h100-targets).

- One dense OpenBind-0 job per process, seed 1, ten recycles, five samples, 200 steps, `--approx=2`, adding `--no-fp8` for 16-bit. The inputs used the first n columns of the [benchmark sequence and alignment](../../BENCHMARK.md#make-the-seven-jobs-on-cpu), continuing the 261-residue repeat beyond 1,400. Each pass samples 1,024 MSA rows. The three calls ran in one batch.
- All 127 original and 19 additional jobs completed without reported warnings or retries. Memory is sampled card usage including the pool. Short PDB hash prefixes identify call 2. They do not establish accuracy or equivalence between jobs.
- The build used [C409](https://github.com/sokrypton/colabfold-cuda/commit/4c455d68fb5c171b2c358c67bc69f68d5154bc43), [Claude’s C410 decoder repair](https://github.com/sokrypton/colabfold-cuda/commit/c4eb959b29a33b11ed69226f90737d37e3da67ff) and Fable’s experimental lean q6Fold write-out. The experimental patch is recorded by digest and excluded from this data release. The saved measurements suffice to reproduce the analysis. Rebuilding that exact executable would also require the patch.

| Artifact | SHA-256 |
|---|---|
| Executable | 8acb6719ff0bc404933ca64e67e3469f889f7681559c8943aafdf8870dfbbfe8 |
| C410 repair | 65ed4f537e3c5eb92eca57f44c5e3933d8d69516feec4608d1d40fbfd83607f9 |
| Lean q6Fold patch | 40cac3db6dd0dbb536bad3674b39ed597f84888b312652db97c32d717e443397 |

Run `python3 analyze.py --check` from this directory to check all measurements and tables with standard Python. Run `python3 analyze.py` with Matplotlib to regenerate them and both GH200 plots.

## 400 and 408 on H100 SXM

**Diffusion accounted for 33.02 ms of the 49.40 ms gap.** AZ-AGY used the same [C411](https://github.com/sokrypton/colabfold-cuda/commit/1c956ea5344cad31580b40b8d6ceb7f04d7e5e09) executable for the [400-token test](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8281147576) and [408-token control](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8281228286). Both ran 8-bit dense OpenBind-0 at level 2 with the full workload. Each line averages the two warm calls in two processes with the arm order reversed. Every switched arm matched all 57 reference files at its own length.

| Tokens | Row and column overlap | Packed join | Trunk, ms | Diffusion, ms | Total, ms |
|---:|---|---|---:|---:|---:|
| 400 | On | On | 320.225 | 258.78 | 592.275 |
| 400 | Off | On | 323.525 | 258.30 | 595.375 |
| 400 | Off | Off | 325.700 | 258.40 | 597.600 |
| 408 | On | Inactive | 335.625 | 291.80 | 641.675 |
| 408 | Off | Inactive | 337.600 | 291.48 | 643.200 |

- At 400, disabling overlap (`AF3_RC8_OVERLAP=0`) cost 3.10 ms with the join enabled. Disabling the join as well (`AF3_ORBIT_HALFW2=0`) cost another 2.225 ms. The fourth combination was untested, so the interaction is unknown.
- At 408, the join was inactive. Disabling overlap cost 1.525 ms. The call 2 means tied and call 3 differed by 3.05 ms. [KITE checked](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8281257788) that with both mechanisms inactive at both lengths, 45.60 ms of the original gap remained.

[Process timings](h100-400-408.csv) use `DEF` for defaults, `OV0` for overlap disabled and `OV0_HW0` for both disabled. Totals and trunk times come from individual calls. Diffusion means use AZ-AGY’s reported precision. [Pair calls by position](../../BENCHMARK.md#pair-warm-calls-by-position) when checking a small change.

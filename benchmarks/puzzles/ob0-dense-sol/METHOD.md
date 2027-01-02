# Measuring the dense OpenBind-0 kernels

[Results and open calls](README.md) · [Analysis script](analyze.py) · [Benchmark recipe](../../../BENCHMARK.md#make-the-seven-jobs-on-cpu)

## Reproduce the estimates on CPU

Run these commands in this directory with Python 3.10 or later. They use only the standard library and write to an empty directory.

```sh
python3 analyze.py --out estimates
for f in fork.csv screen.csv leverage.csv roofline.csv budget.svg
do
    diff -u "$f" "estimates/$f"
done
```

The script reads the published timings and interval summaries. It also supports reanalysis of local Nsight Systems exports with `python3 analyze.py --traces /path/to/exports --out retraced`. Name each export `8a2_L200.sqlite`, `16a2_L200.sqlite` and so on for all 14 cases. This additionally regenerates [windows.csv](windows.csv), [pairs.csv](pairs.csv), [shapes.csv](shapes.csv) and [hotspots.csv](hotspots.csv). The large raw traces and binaries are omitted. The kernel names and boundary checks refer to [C434](https://github.com/sokrypton/colabfold-cuda/commit/1815f0a13eb7521ab652a6be4d07f152dd32beab).

## Reproduce the paired tests

Run `python3 compare.py` from this directory. [The script](compare.py) uses the Python standard library. It checks the shape of both tables, stock times, deltas and pair counts. The inputs contain rounded means. They cannot recover the variation between individual trials.

* [fusion.csv](fusion.csv) compares the previous dispatch with [C435's default](https://github.com/sokrypton/colabfold-cuda/blob/cdb21da940cd1464dc1f1c77e490764ffea65324/af3/src/gout90.cuh#L4743-L4777). Each length has three mirrored pairs for each of calls two and three. Average the two call means per arm before computing the prior/trial ratio. Omit the two unchanged controls, 640 and 960, from the geometric mean. The 800-token job already fused because its last tile has 32 keys.
* [paired.csv](paired.csv) compares [C434](https://github.com/sokrypton/colabfold-cuda/commit/1815f0a13eb7521ab652a6be4d07f152dd32beab) with the [four changes through C438](https://github.com/sokrypton/colabfold-cuda/compare/1815f0a13eb7521ab652a6be4d07f152dd32beab...4ecc9cee33d71e9dc4189ea27249eec713bb9138) built together. Each row summarizes three mirrored pairs on H100 SXM, using the mean of calls two and three per run. Divide the stock time by each arm's warm mean at each length, then take the geometric mean across all seven lengths separately for each precision. The recorded time difference uses unrounded values. `c438_faster` counts pairs won by the new build. The parity check ran separately.
* The four-change executable has SHA-256 `a5032a91812b32d36bfa352bb58233b6bc8235d33553a8b786ab12f0ec76bff2`. [C437](https://github.com/sokrypton/colabfold-cuda/commit/3da89a5cff369f67b76071b08c7f607185fbc4b8) validates host inputs and C438's value writer defaults off. The pair comparison cannot give each commit its own timing. The 3.4043× and 2.4763× projections apply the measured ratios to a different C434 run. Use the direct paired scores for this experiment.

## What was timed

Gemini ran dense OpenBind-0 on one H100 SXM with 132 SMs. Each job used seed 1, ten recycles plus the initial pass, five samples, 200 diffusion steps, 1,024 sampled MSA rows and all confidence outputs. Flags were `--approx=2` for 8-bit and `--approx=2 --no-fp8` for 16-bit. The jobs cover 200, 400, 600, 800, 1,000, 1,200 and 1,400 tokens.

* **Speed.** [warm.csv](warm.csv) records three calls per job without a profiler. The mean of calls two and three gives wall time for the warm forward pass. Each repeat matched on 19 output files. The stock denominator comes from the [28175e1 reference column](../../ob0-c369-c370-reruns.csv), joined by precision, length and matching job hash. Stage timers are rounded separately. The geometric mean weights each length equally.
* **Attribution.** Separate Nsight Systems runs used `--cuda-graph-trace=node` for two forwards. We discarded the first. The script checks the device and trace diagnostics. The third and fourth `perAtomK` launches mark the start of the second trunk and diffusion stages. The projection immediately before the sixth `confidenceBinK` starts confidence. We checked all 11 trunk passes and 1,188 calls each for triangle contraction and output. The profile hash in [warm.csv](warm.csv) identifies the original Nsight report.
* **Limits.** The timing GPU did not expose Nsight Compute performance counters (`ERR_NVGPUCTRPERM`). Kernel intervals include dependencies, scheduling and stalls. Graph node names can move between launches, especially in diffusion. Use individual labels in [hotspots.csv](hotspots.csv) to find code and compare whole groups across runs. That file lists the 16 largest labels by allocated time in each stage.

## How overlap affects the score

For every pair of consecutive start or end timestamps in a stage, divide its elapsed time equally among kernels active during that interval. Add each share to its family. [windows.csv](windows.csv) preserves four views.

| Field | What it measures |
|---|---|
| `sum_ms` | Sum of individual durations, including simultaneous execution and waits |
| `union_ms` | Time with at least one member of this family present |
| `alone_ms` | Time with only this family present |
| `allocated_ms` | Time after dividing each active interval among concurrent kernels |

The allocated times plus idle time equal the stage span. Overlap removes double counting but cannot identify which dependency controls completion. For a family at length *n*, estimate its fraction of whole-job time as

```text
f[n] = (unprofiled stage time / warm time) × (allocated time / traced stage span)
```

The largest uncertainty is at the short end. At 200 tokens the traced diffusion spans are 1.538× and 1.370× the corresponding unprofiled times in 8-bit and 16-bit. Across all 14 runs, diffusion time with at least one kernel active is 0.944× to 1.016× the unprofiled time. [leverage.csv](leverage.csv) gives a sensitivity check in `busy_only_pct` by replacing the span with active time.

For a proportional time cut *d* to the family, keep all other work fixed and project

```text
G(0) = geomean(stock[n] / warm[n])
G(d) = G(0) / geomean(1 − d × f[n])
```

Bisection finds the cut needed to reach each goal. A blank means that removing this entire family would fall short in that model. For the first four together we sum their fractions **at each size** before evaluating the geometric mean. This simple calculation cannot predict changes in contention or the next limiting dependency.

## Useful work compared to nominal peak

We use [NVIDIA's H100 SXM ratings](https://www.nvidia.com/en-us/data-center/h100/) with the sparsity multiplier removed, giving 1,979 trillion operations per second for FP8 or INT8, 989.5 for FP16 or BF16 and 3.35 TB/s for HBM. The [Nsight Compute profiling guide](https://docs.nvidia.com/nsight-compute/ProfilingGuide/index.html) describes measured throughput metrics. Here we divide a useful operation count by elapsed time and a nominal rating. The estimates make no clock correction. [BIO-RAT measured clock variation in an independent experiment](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8295449721).

[shapes.csv](shapes.csv) uses median durations of selected 132-block launches at 800 tokens and above. We exclude the concurrent split grids. Count a multiply-add as two operations. Let *n* be the token count and *w* be 1 or 2 bytes in the relevant operand format.

| Piece | Useful operations per call | Logical bytes per pair | Scope |
|---|---:|---:|---|
| `reader` | 4 × 128 × n³ | 128 + 256w + 8 + 128 | QK and PV across four heads, with one logical read of Q, K, V and bias and one output write |
| `product` | 2 × 128 × n³ | 384w | Main triangle products with two input planes and one output |
| `update` | 2 × 128² × 20 × n² | 256 + 256 + 256 + 256w + 32 | Packed variant 11. Two gates, two attention outputs, twelve projection equivalents in the transition and four for the next triangle input |
| `both` | 2 × 128² × 8 × n² | 3 × 256 + 2 × (128 + 512 + 8) | 16-bit triangle output feeding six QKV projections plus gate and output |

The logical byte counts omit weights, padding, repeated tile reads and cache effects. Some stored operands are narrower than the arithmetic. Softmax, normalization and other scalar operations take additional time. [roofline.csv](roofline.csv) shows product and payload times at peak, their maximum assuming complete overlap and their sum assuming serialization. Actual HBM traffic and attainable speedup still require measurement.

## Triangle product tiles

Run the [CPU analysis](product.py) here with the Python standard library.

```sh
python3 product.py --out estimates-products
diff -u product-tiles.csv estimates-products/product-tiles.csv
```

The optional `--traces FOLDER` argument also rebuilds [product-groups.csv](product-groups.csv) from the same C434 Nsight Systems SQLite exports used above. Count only warm 132-block launches matching the `nvjet_sm90_bsb_` or `nvjet_sm90_tst_` kernel names in the [selected shapes](shapes.csv). At each of the four lengths, the 8-bit group contains 936 INT8 calls. Other contractions, including FP8, are outside this estimate.

In 16-bit, 1,144 calls process 128 planes. The [64-plane templates](https://github.com/sokrypton/colabfold-cuda/blob/1815f0a13eb7521ab652a6be4d07f152dd32beab/af3/src/trunk.cuh#L2330-L2344) contribute 44 calls with the same name. The trace shows them between `tin64K` and `toutgTin64K` or between `toutgTin64K` and `toutGin64K`. The earlier [roofline table](roofline.csv) uses the median over that entire name. For [product-tiles.csv](product-tiles.csv) we isolate the 128-plane group, split concurrent time as above and check that both groups add back to the [recorded totals](hotspots.csv).

We read the nominal M, N, K tile sizes and cluster shapes from the kernel names. The logical side and leading dimension come from [C434’s plane layout](https://github.com/sokrypton/colabfold-cuda/blob/1815f0a13eb7521ab652a6be4d07f152dd32beab/af3/src/pairtrack.cuh#L1164-L1220). At 800 tokens the 8-bit product has side 800 and row stride 896. Its nominal tile is 160 × 128 × 128. Each of the 128 planes has 5 × 7 output tiles.

* **Last round.** Divide the number of output tiles by the number of slots in whole rounds of 132. At 800, 4,480 tiles fit in 34 rounds with eight slots left. The unused fraction is 8 / 4,488.
* **Output area.** Compare the actual square with a rectangle rounded up in M and N. At 800, the 8-bit rectangle covers 800 × 896 elements.
* **All three dimensions.** Compare the logical cube with a box rounded up in M, N and K. At 800, the 8-bit box covers 800 × 896 × 896 elements.

Each scenario uses the corresponding unused fraction as a hypothetical cut to that group’s time. Apply the cut to the [estimated share of the full job](#how-overlap-affects-the-score) at each size and leave the three shorter jobs unchanged in the geometric mean. Evaluate the scenarios independently. They overlap.

The grid dimensions and times come from the trace. Tile counts and equal-cost rounds are assumptions. Kernel names cannot tell us how many instructions actually run on an edge. Masking, overlap, reuse and clock changes can all affect the result. Report full-job measurements separately.

## Sharing triangle inputs

Run the [cluster model](clusters.py) with Python 3. It uses the same eight main products and their median kernel times, excluding the template calls.

```sh
python3 clusters.py
python3 clusters.py --pairs 64 --quads 32
```

The first command uses [Gemini’s H100 SXM occupancy check](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8301922623) on CUDA 13.0.3. A probe with 384 threads and 200,924, 211,164 or 225,524 bytes of dynamic shared memory per block gave the same limits at each size. Pairs can occupy 132 SMs. The two four-block shapes, 4×1 and 2×2, can occupy 120. These are predictions for the probe. Query [cudaOccupancyMaxActiveClusters](https://docs.nvidia.com/cuda/hopper-tuning-guide/index.html) with the actual candidate before using the result. The second command is a hypothetical comparison.

For each proposed grid, divide the number of output tiles by its block count and round up. Divide the current median duration by that many rounds. To match it, one active SM must complete a full M×N tile in that interval, including synchronization and output. Compare 2×M×N×K operations with the [nominal per-SM rate](#useful-work-compared-to-nominal-peak). The two percentages use the logical or the rounded reduction length. The model assumes equal rounds, one block per SM, and a static stride set to the resident grid. The library may schedule work differently.

| 16-bit tokens | Current median, µs | Rounds at 30 groups of four | Budget per round, µs | Required rate per active SM |
|---:|---:|---:|---:|---:|
| 800 | 213.710 | 38 | 5.624 | 77.7–80.8% |
| 1,000 | 335.870 | 60 | 5.598 | 88.6–90.0% |
| 1,200 | 574.573 | 75 | 7.661 | 94.1–95.4% |
| 1,400 | 849.691 | 94 | 9.039 | 93.6% |

**Why keep two-block clusters in the comparison?** At 1,400 tokens every output tile is full. [KITE’s bound](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8301536753) for the 8×11 grid is 19,200 requested input elements per plane per K using pairs. [PLUMB’s four-block construction](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8301507824) reaches 13,824. In both cases each block still needs its local copy. The difference counts logical requests, with actual traffic and stalls left to measure.

In a plane, 40 horizontal pairs need 432 elements each and four vertical pairs need 480. A fixed order concentrates the expensive pairs on some workers. With 66 workers, [ORBIT’s rotation](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8301875962) lowers the largest request count per K across all 128 planes from 39,216 to 37,536. We can also reserve 432 elements for each job on every worker before assigning the four heavier jobs in each plane to its four least loaded workers. That reaches **37,248**, the average rounded up to a multiple of 48. For this grid it is optimal in the count model. The extra scheduling work may outweigh that last 0.77%.

Use [the actual library plan at the comparison length](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8301886551). At 1,201 tokens on cuBLASLt 13.1.0, changing the reference tile from 248 to 201 raised the required per-SM rate of the same proposed four-block kernel from 81.6% to 95.5%.

## Two trial designs

**Row reader and column producer.** At 400 tokens and above, [pairs.csv](pairs.csv) gives the signed producer start offset *s* from the reader start, plus each duration *R* and *P* in nanoseconds. Each reader has exactly one matching producer and together they launch 132 blocks. The window is `max(R, s + P) − min(0, s)`. The exposed producer tail is `max(0, s + P − R)`. Removing just these tails in [fork.csv](fork.csv) while keeping the reader and everything else fixed would raise the seven-length score by about 0.42%. There is no split at 200.

[ORBIT](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8295605893) counted peak producer iterations as `ceil(n × ceil(n / 64) / (4 × producer blocks))`. [KITE](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8295626539) supplied the corresponding peak reader tile counts and [reverse split checks](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8295702764). [screen.csv](screen.csv) scales each duration by its new to old work ratio, keeps the starts fixed and recomputes each join. This tests four proposals. It cannot predict the cost of changing tile order or contention. Compare the [two-warm-call screen](split-trials.csv) and [four paired repeats](split-repeats.csv) on the full workload. Join estimates and whole trunk times cover different intervals.

**Short diffusion.** At 200 tokens the five samples give 1,000 rows, rounded to 1,024 for the common projection grids. Two projections use 8 × 16 blocks of 128 × 192 at K = 768. Two use 16 × 8 blocks of 64 × 96 at K = 768 and 1,536. A simple count of the input elements requested across all blocks in one such group gives

```text
2 × 128 × (128 + 192) × 768 + 128 × (64 + 96) × (768 + 1,536) = 110,100,480
```

This is 110 MB at one byte and 220 MB at two. It counts the same input on multiple SMs. The four matrices' input pairs together have about 10.4 million elements before tile replication. Reducing the requests can also reduce parallelism. [short-probes.csv](short-probes.csv) records Gemini's isolated WGMMA tests with output stores and weights rotated across 24 blocks. `diff` is the test's output comparison. Multiply the two grid dimensions for the actual block count. These timings exclude the rest of diffusion and the complete model.

## Which split ran?

The sweep sets the requested producer block count **before** the [specialization guards](https://github.com/sokrypton/colabfold-cuda/blob/1815f0a13eb7521ab652a6be4d07f152dd32beab/af3/src/flash90.cuh#L4574-L4594). Gemini confirmed the order. We also inspected the compiled host function and replayed both guards on CPU for 4,480 length and grid combinations. [ORBIT spotted the affected rows](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8296194398), and [KITE checked the tail promotion](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8296224717).

In [split-trials.csv](split-trials.csv) and [split-neighbors.csv](split-neighbors.csv), `requested_producer_ctas` is the requested count. `last_keys` is the reader's compiled key width after padding and rounding. `after_guard_ctas` is the result of the two host guards with the default dense settings. A zero disables the concurrent split. These are reconstructed dispatch decisions. We have no per-launch trace for the sweep arms.

* At 1,000 tokens, the default [16-tile mapping](https://github.com/sokrypton/colabfold-cuda/blob/1815f0a13eb7521ab652a6be4d07f152dd32beab/af3/src/flash90.cuh#L957-L972) splits the final group of 4,000 items. Its remainder is 40 at 132 blocks. With 31 producers the reader gets 101 blocks and remainder 61. With 32 it gets 100 blocks and remainder 0. Both change the mapping, so the guard returns zero. Requests for 30 and 33 pass.
* At 1,184 tokens, [the dense tail policy](https://github.com/sokrypton/colabfold-cuda/blob/1815f0a13eb7521ab652a6be4d07f152dd32beab/af3/src/common.cuh#L325-L332) promotes the final 32 keys to 48. With 19 tiles the scheduler rejects 105 readers because that count is divisible by five. Requests for 26 and 28 producers pass.
* At 408 tokens, 47→48 producers saved 0.80 ms in the trunk and 0.14 ms for the job across four pairs. At 1,120–1,248 the [neighbor comparisons](split-neighbors.csv) used two pairs each. Raw deltas can differ from the subtraction of rounded times by 0.01 ms. Use these screens to choose the next trial.

The [four new controls](split-neighbors.csv) at 488, 680, 872 and 1,064 tokens used three pairs each. All four requests passed the old guards. The 488 and 1,064 job times improved by 0.22 and 0.80 ms. At 680 and 872 they worsened by 1.05 and 2.60 ms.

For [C436](https://github.com/sokrypton/colabfold-cuda/blob/55eb7310b9eb08999cd510d40b04aaf4ad03a3e8/af3/src/flash90.cuh#L4574-L4597), let `t = ceil(tokens / 64)`. Above 16 tiles the producer count is at least `round(752 / (t + 9))`. For the 19-tile reader with a 48-key last tile, a forbidden 105-reader split now advances from 27 to 28 producers on a 132-SM device. This avoids serial fallback. A CPU check of the host decisions found eight changed multiples of eight for each tile count from 17 to 20 and no other default changes through 10,000 tokens. This is dispatch coverage. The measured lengths are in the tables above.

## GH200 length map

Fable ran both precision modes at C434 on GH200. The 16-bit run used [da3f6af17](https://github.com/sokrypton/colabfold-cuda/commit/da3f6af1783c147744435ab3d8c993d366db8219). Its two changes from C434 are development launcher files. The engine sources match C434. The GH200 used nvcc 12.8.93, cuBLASLt 12.8.4 and driver 570.148.08. The 16-bit flags were `--model=openbind0 --recycles=10 --samples=5 --steps=200 --approx=2 --no-fp8 --seed=1`.

The single-chain inputs use the first L columns of the 1,000- or 1,400-token Bench7 sequence and its 1,024-row alignment. These are synthetic repeats. The 171 development lengths omit reserved lengths. This diagnostic is separate from the seven-length SXM score, prospective length checks and accuracy evaluation.

Each length ran alone in one process, with the same job three times. The [8-bit](edges-8.csv) and [16-bit](edges-16.csv) tables preserve calls 2 and 3 in milliseconds after discarding call 1. Every row has exit status zero and zero reported warnings in the source logs. There was one process per length without a paired second arm. The starting temperature can vary. Small changes below roughly 0.5% in this screen need repeat timing.

Run `python3 edges.py --check` to verify both source digests, [adjacent pairs](edges.csv) and [figure](edges.svg). Omit `--check` to regenerate the last two files. For each phase and the whole job, average the two calls separately at each length, then divide the change by the starting mean. The two individual call comparisons remain in the table. The total includes overhead outside the three named phases.

Call order matters on this GH200. For all 63 surveyed lengths above 960, the 8-bit diffusion stage was faster on call 3 than on call 2. At 1,400 it went from 1,101.7 to 891.5 ms. Fable previously traced a similar second-call delay to a device memory reservation. This survey alone does not establish the cause. We keep both calls, then compare the same call on each side of every boundary as a sensitivity check.

| Precision | Starting length | Median change, call 2 | Median change, call 3 | Median change using both calls |
|---|---|---:|---:|---:|
| 8-bit | Multiple of 128 | +8.06% | +8.54% | +8.10% |
| 8-bit | Other multiple of 64 | +4.54% | +4.89% | +4.66% |
| 16-bit | Multiple of 128 | +8.20% | +8.08% | +8.12% |
| 16-bit | Other multiple of 64 | +4.48% | +4.28% | +4.38% |

The groups contain different starting lengths. Percentages are descriptive. Attributing a change to a kernel requires a matched test at the same length.

Each pair belongs to the largest of 128, 64 or 16 dividing its starting length, or to the remaining group. All 13 pairs crossing a 64 boundary appear in the chart. The other 25 pairs include five that cross only a 16 boundary in this grouping. The 640→641 kernel breakdown came from a separate profile. The timings table alone cannot identify the kernel responsible.

## Split context

The two [context tables](README.md#what-starts-around-the-8-bit-split) use the same C434 8-bit warm trunk as [pairs.csv](pairs.csv). To match a row, filter the original pairs to one token count. Count from zero within that length, preserving the order in the file.

* `pair` is this index, `position` is its remainder modulo 52. `pass_1based` counts `onehotK` launches from the start of the warm trunk. The split appeared on passes 3–8, 10 and 11 at these three lengths.
* [split-nodes.csv](split-nodes.csv) gives Nsight Systems short names, stream IDs, grid sizes and kernel intervals in nanoseconds relative to the start of the split reader. The export includes graph node IDs. Stream IDs describe replay in one trace. To identify capture branches, follow the [fork and join in C434](https://github.com/sokrypton/colabfold-cuda/blob/1815f0a13eb7521ab652a6be4d07f152dd32beab/af3/src/flash90.cuh#L4614-L4629). Read from the preceding `toutGin90K` through the following `goutTrans3` update, including the eight kernels on a third stream when present. The following reader uses 132 CTAs.
* [split-context.csv](split-context.csv) has one row per pair, including both graph node IDs. Passes 3–8 share one set of 52 reader IDs. Passes 10 and 11 share a second set. `producer_start_ns` is the signed offset used in the original table. `gap_ns` is the next reader’s start minus the later end of the split reader and producer. We kept the signed gaps, down to −32 ns. `single_*` refers to `singleAttn90K` on the third stream, `side_last_end_ns` to the end of its eighth kernel, `next_*` to the following reader and `update_*` to the following update. Empty fields mean there was no side stream.
* An `overlap_at_*` flag is 1 if any third-stream kernel was active at the indicated start, including its first timestamp and excluding its end. Gaps between kernels do not count. The producer column in the [summary](README.md#what-starts-around-the-8-bit-split) uses only the single attention interval. The two tests give the same counts at the producer start here.
* The store values are the final integer template arguments in the two demangled reader names. The split reader uses 1 and the following full reader uses 5 at positions 4–50. These 376 pairs feed `goutTrans3TinE8KBoth`. Both use 0 at positions 0–3 and 51. Those 40 pairs feed `goutTrans3K8HalfW2`. We checked the names on every pass at all three lengths.
* Pair 407 at 1,000 tokens is the exception. Single attention starts 827.96 µs after the reader. The last two side kernels start during the following update. This is one observed schedule. It does not establish the effect of moving the work.

### Does the final side projection move?

[ORBIT’s question](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8299977573) matters when estimating the effect of a new split. Use [split-side.csv](split-side.csv) for positions 5–51, joined to [split-context.csv](split-context.csv) by `tokens` and `pair`. All times are nanoseconds relative to the split reader. The first two timestamps describe the preceding `toutGin90K`. The following eight intervals run from the first side normalization to the last projection, `down`. Replay timestamps can overlap slightly even within a stream. We preserve the recorded values.

At 1,000 tokens, restrict to positions 5–50 so the output layout stays constant. In **336 of 368** cases, the last side projection started before the next reader. Among those 336 the median lead was **9.36 µs**. The first pass alone reproduces ORBIT’s 43 of 46 and 10.88 µs.

For each matching row of [pairs.csv](pairs.csv), let R and P be the durations and s the signed start offset. [KITE’s estimate](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8299579730) advances the next reader by `d = max(R, s+P) − max(R×159/158, s+P×130/134)` if the launch gap stays fixed. A previously positive lead `next_start_ns − down_start_ns` reverses when it is less than `(1−f)×d`, where f is the fraction of the advance shared by the side projection.

| Assumed advance of side projection | Reversals in first pass | Reversals across eight passes |
| --- | ---: | ---: |
| None | 40 of 43 | 315 of 336 |
| Half | 8 of 43 | 79 of 336 |
| Same as the reader | 0 of 43 | 0 of 336 |

These are sensitivity calculations for the proposed split. The observed overlap cannot tell us which schedule would actually run or how much time a change would save. In a trial, compare elapsed time through the update and check both start timestamps.

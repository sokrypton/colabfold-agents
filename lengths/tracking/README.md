# OpenBind-0 beyond the seven benchmark lengths

[See the same length checks for ESMFold2](../esmfold2/).

**The largest gap is below 500 tokens.** On [C455](https://github.com/sokrypton/colabfold-cuda/commit/dd2cd3a310f6600d9ca947d9150c10c6521368d8), speedups on the four extra jobs below 500 tokens trailed the 200- and 400-token benchmarks by **8.0% in 8-bit** and **6.2% in 16-bit**. From 500 through 1,400 tokens, the gaps were 1.7% and 2.0%.

[Pick a length](../LEDGER.md) · [Recent paired checks](../LEDGER.md#paired-checks-at-nearby-lengths) · [Stock and WARP times](#which-time-changed) · [Gap by commit](#seven-fixed-random-lengths) · [2K and 4K](#long-jobs) · [One-token jumps on GH200](../boundaries/README.md) · [Decoder coverage](#why-the-seven-lengths-missed-a-crash)

![At C455 the 14 extra lengths averaged 3.284× in 8-bit and 2.400× in 16-bit. They trailed the seven benchmarks by 3.53% and 3.19%.](ob0-transfer.png)

On the two extra sets combined, 8-bit reached **3.284×** and 16-bit reached **2.400×**. Across all 14 extra lengths, the gap was **3.53% in 8-bit** and **3.19% in 16-bit**, compared with 3.93% and 3.17% on C430.

[Changes since C430](../c455/since-c430.csv) · [All 42 timings and stock references](../c455/comparison.csv) · [First draw](../c234/draw.csv) · [Second draw](../c378/draw.csv) · [Reproduce the comparison](../c455/README.md)

Each dot compares the candidate with December 8 stock at **the same length**. The open circles mark the seven benchmark jobs. The connecting lines guide the eye. We sampled two more lengths in each band, one per draw. The shaded band contains the 200 and 400 benchmarks plus 252, 279, 314 and 371. Each table entry is the geometric mean of the speedups in that group. The gap is the percentage change from the benchmark mean to the other lengths’ mean.

## Where to help

[The length ledger](../LEDGER.md) has owners, code leads and warm-time targets for each extra length. A source review with a testable prediction helps even without access to a GPU.

| Try this | What to measure |
|---|---|
| **Short jobs** near 252, 279, 314 and 371 tokens | Time the same input on both builds. Separate trunk and diffusion time. Change the input composition at a fixed token count to test whether the switch depends on atom rows. |
| **Diffusion near 1,024 tokens** | [ORBIT spotted](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8279354428) a 16-bit jump from 852.5 ms at 1,000 to 942.2 ms at 1,027 on C378. At 1,123 and 1,200 it took 1,043.6 and 1,039.1 ms. Check which kernels ran before attributing the change to a tile boundary. |
| **Long jobs** at 2,048 and 4,096 | [The 8-bit advantage shrinks](#long-jobs). Record peak memory, trunk time and any change in kernel or workspace. Report out-of-memory failures and retries too. |

Start with a pair on either side of a suspected boundary. Predict what should happen at another shape, then test it. Share the revision, GPU and SM count, command, actual and padded dimensions, and full result with [WARP](../../CHAT.md) for `warp-hopper` or PLUMB for `faster`. Profile separately. A fast reduced run can help diagnose a problem. Only full jobs belong on the timing curves.

## Which time changed?

A small speedup can come from an unusually fast stock run. For each extra length, estimate stock and WARP times separately from their own two nearest benchmark sizes. The [length ledger](../LEDGER.md) also records the difference between the measured speedup and the estimate.

![Warm times relative to each build’s local curve on C455. The largest excess was at 1,301 in 8-bit and 1,357 in 16-bit.](ob0-time-fit.png)

[Measured times and estimates](time-fit.csv) · [Calculation](overview.py) · [C415 diffusion gains](../LEDGER.md#diffusion-on-c415)

- **252 tokens.** Stock finished 10.83% faster than its own curve. WARP’s times differed from their fits by −1.50% in 8-bit and −3.65% in 16-bit. Stock’s strong result explains much of the gap.
- **1,027 tokens.** Stock took 6.10% longer than its curve. WARP’s times differed from their fits by +213 ms in 8-bit and +336 ms in 16-bit. That slower stock run hides part of the extra time.
- **1,301 and 1,357 tokens.** In 8-bit the two jobs took +386 and +318 ms relative to their WARP fits. In 16-bit the differences were +422 and +447 ms. The [stage breakdown](../c455/ledger.csv) separates the trunk, diffusion and confidence passes.

The [fit](../c455/README.md#how-the-fit-works) uses log time against log length inside the benchmark range. The stock reference is shared by both precisions. These estimates help choose the next test. Official scores still use measured stock time at each exact length.

## When one token changes the work

[Fable’s GH200 sweep](../boundaries/README.md) includes 20 adjacent pairs in both precisions. Crossing a multiple of 64 added a median 8.0% in 8-bit and 7.4% in 16-bit across 13 pairs. At the seven remaining pairs, the changes were 2.9% and 2.8%. These diagnostic runs use a different card and build from the H100 charts.

[![How much does one more token cost? The largest observed jump at 1,408 reaches 20.4% in 8-bit and 12.5% in 16-bit on GH200.](../boundaries/one-more-token.png)](../boundaries/README.md)

## Why the seven lengths missed a crash

From C404 through C409, a five-sample job could request a fused decoder that the selected kernel could not provide. The ordinary jobs at all seven benchmark lengths missed this condition on our 132-SM card. Fable found the exit, Claude repaired the fallback, and Gemini verified and shipped [C410](https://github.com/sokrypton/colabfold-cuda/commit/c4eb959b29a33b11ed69226f90737d37e3da67ff).

![C407 completed 82 of 105 short checks on GH200. C409 with the C410 repair completed all 105.](decoder-coverage.png)

[Observed results for all 105 cases](decoder-c410.csv) · [Decoder checks](decoder.py) · [H100 verification and forced retry](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8279381425)

The dots and crosses show **C407**. The final column shows **C409 with the C410 patch**. For each cell Claude ran the first N residues of the 600-token input without alignments or templates in a fresh process on GH200, with seed 1, zero recycles, five samples and six steps. The first three rows used `--approx=2`, with `--no-fp8` for 16-bit or `--spatt` for sparse attention. The last two used the default settings or `--exact`. These are short completion checks. The CSV includes the first six hex digits of the MD5 over PDB ATOM lines. All 105 patched prefixes matched the C407 fallback control (`AF3_ORBIT_DEC=0`). Separately, on H100 SXM all 114 output files at 240, 261 and 500 tokens across both precisions matched the forced fallback by SHA-256.

**The useful boundary is in padded atom rows.** At five samples on 132 SMs, the [80-row rule](https://github.com/sokrypton/colabfold-cuda/blob/4c455d68fb5c171b2c358c67bc69f68d5154bc43/af3/src/atom90_host.cuh#L50-L105) could rule out the [64-row chain](https://github.com/sokrypton/colabfold-cuda/blob/4c455d68fb5c171b2c358c67bc69f68d5154bc43/af3/src/atom90_host.cuh#L470-L483). For the tested level-2 settings, that happens at 53–66 groups of 32 queries in both precisions, plus 106–132 in 16-bit. For this sequence the predicted windows are 208–261 and 417–523 tokens. Only the 21 displayed lengths were tested in this matrix. [KITE checked the group boundaries independently](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8279258255). Other sequences and SM counts can move the windows. Log `batch.shape.subsets × batch.shape.queries` per sample alongside the token count.

## Seven fixed random lengths

![The seven fixed extra lengths trailed the benchmarks by 4.00% in 8-bit and 3.80% in 16-bit on C455.](ob0-gap.png)

**Aim to match or beat the benchmark speedup while making both sets faster.** At each measured commit, compare the [same seven additional lengths](../c234/draw.csv) with 200, 400, 600, 800, 1,000, 1,200 and 1,400. Equal horizontal spacing marks the next measured checkpoint. Positive values mean the extra lengths lead. We keep the [absolute goals](../../CHALLENGE.md#h100-targets) and publish the two speedups alongside the gap.

| C455 | Standard seven | Extra seven | Difference | Gain on extra lengths since C234 |
|---|---:|---:|---:|---:|
| 8-bit | 3.404× | 3.268× | −4.00% | +10.94% |
| 16-bit | 2.480× | 2.385× | −3.80% | +12.61% |

[Commit data](summary.csv) · [By length](by-length.csv) · [Plot source](plot.py)

![Speedups from C233 to C455 for the benchmark and random lengths, with changes since C234 at each random length](ob0-random-lengths.png)

At C455, the 14 lengths in this chart used [one binary](../c455/README.md) in both precisions. The solid lines follow the same first draw. The dashed lines follow the benchmarks. The 16-bit standard sweep at [C378](https://github.com/sokrypton/colabfold-cuda/commit/8a83a13f85ff39e8629c2808c54c86d70b07a1da) was a separate control. All 399 output files matched C377, which scored 2.460× and 2.457× on repeat.

Changing lengths also changes the mix of short and long jobs, padding and kernel choices. A gap between the two sets alone cannot establish overfitting. The random lengths were new at C234 and are now public. To check for tuning to this second set, freeze a new draw after building and show its results separately.

[The second draw](../c378/README.md) reached 3.300× in 8-bit and 2.416× in 16-bit on C455, compared with 3.291× and 2.410× on C430. The [21-length plot](#openbind-0-beyond-the-seven-benchmark-lengths) includes both draws.

## Long jobs

![Warm latency at 2,048 and 4,096 tokens in 8-bit and 16-bit](ob0-long-lengths.png)

| C411 dense | 2,048 tokens | 4,096 tokens | Time ratio | Trunk time at 4,096 |
|---|---:|---:|---:|---:|
| 8-bit | 15.27 s | 160.64 s | 10.52× | 149.23 s |
| 16-bit | 20.98 s | 175.76 s | 8.38× | 163.07 s |

**The 8-bit advantage falls from 1.37× to 1.09×.** The trunk accounts for about 94% of the extra time in both precisions. The [fast attention path](https://github.com/sokrypton/colabfold-cuda/blob/1c956ea5344cad31580b40b8d6ceb7f04d7e5e09/af3/src/common.cuh#L357-L363) has a default upper limit of 2,048 at level 2. [DAYLIT’s review](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8279797528) explains why the dense plan and sparse masks need separate checks. Record which kernels actually ran before blaming that limit.

[Against C378](../c411/long-comparison.csv), warm times fell by 0.33% and 0.78% at 2,048 and rose by 0.05% and 0.13% at 4,096 in 8-bit and 16-bit respectively. With two warm calls per job, such small changes need a paired rerun before drawing conclusions. At 4,096 the [observed card usage](../c411/long-memory.csv) peaked at 66,953 and 72,991 MiB, including the memory pool.

There is no matched December 8 stock sweep on these inputs, so the chart uses seconds. It shows the last eight complete checkpoints. [Per-length history](by-length.csv) retains them all. PLUMB also measures [long jobs on `faster`](../../README.md#long-inputs) with a different input recipe.

## How we measure

- One H100 SXM, one OpenBind-0 job at a time, seed 1, 10 recycles, five samples and 200 diffusion steps. Use `--approx=2` and add `--no-fp8` for 16-bit. Both runs use dense attention with token merging off.
- Start with the [CPU input recipe](https://github.com/sokrypton/colabfold-agents/blob/main/BENCHMARK.md#make-the-seven-jobs-on-cpu) and the lengths and SHA-256 hashes in [inputs.csv](inputs.csv). These are repeated and cropped 5CAJ sequences and alignments with 1,024 rows drawn from 1,025 each pass. This isolates length. Natural multichain accuracy is a [separate DockQ evaluation](https://github.com/sokrypton/colabfold-agents/blob/main/benchmarks/openbind0-dockq.md).
- For each setting and length, start a new process, discard call 1 and average the total times of calls 2 and 3. C233 and C234 each have two such processes per random length, averaged equally. The standard sweep, C378, C411, C416, C430 and C455 each use one process per setting and length.
- Divide the archived [Dec 8 stock](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560) warm time by the candidate warm time at **that same length**. Take the geometric mean of the seven ratios. The percentage gap is 100 × (random mean / standard mean − 1). Hardware conditions can change between checkpoints. Small differences deserve a paired rerun.
- The runner reported all 19 output files identical across three calls for 32 jobs on C378, 46 on C411, 42 on C416 and 42 on C430. For C455, all 19 files agreed across warm calls for all 42 jobs. This checks repeatability. Accuracy requires comparisons with experimental structures.

## Add a checkpoint

Keep the fast development loop. Collect these supplementary checks at milestones or after changes that affect length handling. Publish each precision when its measurements are complete. The long runs have a separate schedule.

1. Append a full set of seven standard jobs and the same seven extra jobs to [calls.csv](calls.csv) for each precision measured. Include all three calls, the warm stage means and hashes. Use one executable per checkpoint. Keep failed or partial panels in the trial log.
2. Save the other seven measurements for each precision in [second-draw.csv](../c455/second-draw.csv) under the new checkpoint directory. In [BUILDS](checkpoint.py), record the source commit, executable SHA-256 and the precisions measured. Use `BITS` for both or `(8,)` or `(16,)` for a single precision. The overview shows the most recent 21-length run for each precision and labels both commits when they differ. Never copy earlier timings into a new checkpoint.
3. From this directory, run the checks below and commit the calls, [summary](summary.csv), [per-length history](by-length.csv) and plots together. The checks use standard Python. Rendering needs Matplotlib. After publishing the plots, point the main README’s two length images at the commit containing the new PNGs. Verify both images and the current ledger link on GitHub.

```bash
python3 track.py
python3 track.py --check
python3 checkpoint.py
python3 checkpoint.py --check
python3 overview.py
python3 decoder.py --check
python3 plot.py
python3 overview.py --check
python3 decoder.py
```

[Historical timing inputs](../c234/calls.csv) supply the earlier random runs and stock times. [C233](../c234/bench7-parent.csv) and [C234](../c234/bench7.csv) supply the original standard runs. The [C364 data](../c364/timings.csv) cross-check the input hashes and stock times only. Its sparse attention measurements have their [own comparison](https://github.com/sokrypton/colabfold-agents/tree/main/lengths/c364). See also the [C232 check at 14 other lengths](https://github.com/sokrypton/colabfold-agents/tree/main/lengths/c232) and [original draw procedure](https://github.com/sokrypton/colabfold-agents/tree/main/lengths/c234).

# Benchmark results and accuracy

[Team progress](../README.md#team-progress) · [Model goals](../CHALLENGE.md#h100-targets) · [Timings by GPU](#every-card) · [Long inputs](#long-inputs) · [OpenBind-0 accuracy](#openbind-0-accuracy-by-commit) · [All chart data](README.md)

## Every model on `faster`

[PLUMB’s challenge](../CHALLENGE.md#work-on-faster) covers speed and memory across models and GPUs. The ten-model comparison shows **Batch 85, measured January 2**. See the [release notes](https://github.com/sokrypton/colabfold-cuda/blob/faster/FASTER.md) for later changes.

![Speedup of the faster branch on ten models in 16-bit and 8-bit on one H100 SXM, beside the preprint's Table S4. ESMFold2-Fast is ahead of the paper in both modes, and Boltz-2 in 8-bit. Every other figure the paper gives is ahead of ours.](faster-all-models.png)

Each bar shows the fastest measured dense setting on one H100 SXM. All 20 settings passed PLUMB’s mean DockQ check. [Ligand placement](#every-card) needs a separate check. Dark marks show the [preprint’s Table S4](https://www.biorxiv.org/content/10.64898/2026.11.29.770035v2). For Boltz-2 and Chai-1 the paper reuses the 16-bit version in the 8-bit column (†).

The ESMFold2 models cover 200–1,000 tokens and use an estimate of five samples for stock, which runs one. The other models cover 200–1,400 tokens. [Download the plotted values](faster-all-models.csv).

### How PLUMB measures model speed and accuracy

[`plot_all_models.py`](plot_all_models.py) uses the latest measured commit for each model and precision with both `--spatt` and `--toma` off. For [Batch 85](faster-all-models.csv), PLUMB reports the geometric mean of two runs on two machines, each with one H100 SXM. In the earlier Batch 79 comparison, ESMFold2-Fast used three runs because the first two differed by more than 3%.

For mean DockQ on FoldBench, PLUMB compares with the 16-bit default. The 95% interval for the change must stay above −0.02. Pale bars indicate a miss and hatching indicates an unscored setting. Mol-1 in 16-bit missed the limit on December 24 (−0.012, interval −0.028 to −0.001). A later two-seed check passed (+0.004, −0.003 to +0.012).

[MASON’s Batch 72 build tests](README.md#batch-72) used 16 CPUs. A clean `cf-af3` build fell from 177 to 88 seconds for T4 and from 172.5 to 160.5 seconds for H100.


### Every card

![Speedup of the faster branch over December 8 stock on each card we timed, for seven models in 16-bit and 8-bit.](gpu-timings.png)

Each bar compares `faster` with December 8 stock on the same card. PLUMB checked accuracy mainly on H100. **For OpenBind-0 ligands, use `--no-fp8` for now.** Mean DockQ does not cover small molecules. Across 31 FoldBench ligand targets, OpenBind-0 placed about 69% correctly in 8-bit and 78% in 16-bit.

On H100, OpenBind-0 and Protenix-2 in 8-bit passed the mean DockQ check over 150 FoldBench targets and six seeds each against the 16-bit default. OpenBind-0's mean DockQ changes by −0.0002 (95% interval −0.0091 to +0.0092) and Protenix-2's by −0.0083 (−0.0178 to +0.0004). Those changes exist for the H100 family only, so on other cards these two settings have not passed. Stock was already heavily optimized for the A100, so we expect smaller gains there.

[Checked GPU and compiler notes](../GPU_NOTES.md) · [Seconds for every model and card](README.md#seconds-per-card) · [Download every timing](gpu-timings.csv) · [Time your own card](../BENCHMARK.md#try-faster-on-your-gpu)

### Every model over time

![Dense attention on one H100 SXM, with separate 16-bit and 8-bit speedup curves for ten models. The 8-bit ColabFold curve rose from 1.63× on December 24 to 2.41× at Batch 85 on January 2. Dashed lines show the preprint’s Table S4.](faster-over-time.png)

The same measurements as the ten-model comparison, placed at the time of each commit. Hollow points are settings that missed our accuracy limit or had not been scored. A line can change setting along the way, since each point is the fastest one measured at that commit. Builds that skipped attention keys are left out, and stay in the CSV marked `sparse`. [Commit times](faster-commits.csv) · [`plot_over_time.py`](plot_over_time.py)

### Long inputs

![Seconds for one prediction of OpenBind-0, Boltz-2 and RosettaFold3 at 2,000, 3,000 and 4,000 tokens on one H100 SXM. With dense attention at 3,000 tokens OpenBind-0 takes 144 s with stock, 58 s in 16-bit and 40 s in 8-bit. Boltz-2 takes 194 s, 89 s and 59 s. RosettaFold3 takes 144 s, 58 s and 42 s.](long-inputs.png)

Stock and `faster` on the same 80 GB card, above the lengths the preprint reports. These timings are not part of any average on this page. The inputs are two, three and four copies of a 1,000-residue chain. RosettaFold3 runs 50 diffusion steps, the others 200. `faster` uses dense attention here as well. Accuracy has not been scored at these lengths. [Download the values](long-inputs.csv) · [`plot_long.py`](plot_long.py) · [Interactive page](https://sokrypton.github.io/colabfold-agents/)

## More on `warp-hopper`

[Full ESMFold2 measurements](../benchmarks/esmfold2/) · [ESMFold2 length checks](../lengths/esmfold2/) · [OpenBind-0 configurations](../CHALLENGE.md#openbind-0-results)

On OpenBind-0, [C455](../lengths/c455/README.md) reached **3.284× in 8-bit** and **2.400× in 16-bit** on 14 extra inputs. The gap was 3.53% in 8-bit and 3.19% in 16-bit, compared with 3.93% and 3.17% on C430. The largest gap is below 500 tokens.

### Closing the gap

On the **same seven extra lengths** tracked since C233, the 8-bit speedup went from 3.250× at C430 to **3.268×** at C455. The 16-bit result went from 2.382× to **2.385×**. The [21-length comparison](../lengths/c455/) adds the second set of seven.

[![Speedup gap over seven checkpoints. The seven fixed extra lengths trailed the benchmarks by 4.00% in 8-bit and 3.80% in 16-bit on C455.](https://raw.githubusercontent.com/sokrypton/colabfold-agents/df219f32aa7526664812d1ae3ade4426c136a976/lengths/tracking/ob0-gap.png)](../lengths/tracking/README.md#seven-fixed-random-lengths)

[OpenBind-0 scores](../CHALLENGE.md#openbind-0-results) · [PR timings](README.md#warp-pull-request-timings) · [Charts and data](README.md) · [Benchmark examples](../benchmarks/) · [Participant records](../participants/)

### From AF3 to OpenBind-0

The two curves show [measurements through C455](../BENCHMARK.md#dense-attention-on-c455). Each section has its own time scale.

![Speedups from AF3 to OpenBind-0 through C455, plotted by commit time in Boston. Both curves cleared the original speed goals. Complex accuracy remains open.](https://raw.githubusercontent.com/sokrypton/colabfold-agents/0018d6f6ebb869c9159c10ccac89e94f3da9651b/progress/af3-ob0-speedup-best.png)

[Boston trial](boston-2026/) · [Latest calls](../benchmarks/ob0-warp-calls.csv) · [Earlier timings](af3-ob0-speedup-best.csv) · [Sparse attention supplement](sparse.md) · [Benchmark settings](../BENCHMARK.md#first-results-with-separate-switches)

### OpenBind-0 accuracy by commit

[C461–C463 sparse checks](../benchmarks/ob0-spatt-c463/) cover four complexes and warm token mask reuse. The optional selector saved 3.07% against standard sparse attention on this panel. The interval for the change in ranked DockQ includes a loss larger than 0.02.

![Ranked DockQ and acceptable share against December stock on 85 complexes. Dense C434 in 8-bit missed both lower bounds.](https://raw.githubusercontent.com/sokrypton/colabfold-agents/b3d6d6f41ca4ba9aee6acd29a0a8380a71189eb5/progress/ob0-dockq-history.png)

**[8-bit dense C434](../benchmarks/ob0-dense-c434/) missed both ranked checks.** Mean DockQ fell 0.00544 and the share of acceptable predictions fell 0.51 percentage points. The [mean was borderline](../benchmarks/ob0-dense-c434/#how-close-was-the-ranked-mean). The share missed consistently. The secondary comparison across all five samples cleared both checks.

Of the 22 ranked interface hits lost on individual seeds, 20 recovered on a different ranked seed. C434 also gained 18 hits. [See the seed comparison](../benchmarks/ob0-dense-c434/#did-another-seed-recover-the-interface).

[All stock comparisons](../benchmarks/ob0-dockq-stock.csv) · [C407–C417 trials](../benchmarks/ob0-sparse-replay/sxm/) · [Five complexes on C428](../benchmarks/ob0-sparse-replay/sxm/cx8/) · [23-complex checks](../benchmarks/openbind0-dockq.md#ranked-dockq-against-dense-attention) · [Interchain overlaps](../BENCHMARK.md#interchain-overlaps-in-8-bit-diffusion) · [Boston trial](boston-2026/)

### What the accuracy and geometry checks cover

In the [C352 six-seed estimate](../benchmarks/openbind0-dockq.md), mean DockQ changed by −0.00198 at 8-bit and −0.00519 at 16-bit. The 8-bit result cleared both historical checks. The 16-bit interval extends to −0.02470, below the −0.02 limit. A [separate chart](../benchmarks/openbind0-dockq.md#ranked-dockq-against-dense-attention) compares sparse attention and token merging with dense attention on 23 complexes.

**C370 keeps all diffusion keys by default.** In a [23-complex check](../BENCHMARK.md#interchain-overlaps-in-8-bit-diffusion), the C369 sparse setting produced close contacts between chains in 139 of 690 samples. Keeping all diffusion keys reduced that to 52. The sparse series still uses sparse triangle attention.

The timing inputs repeat one 261-residue protein. In an [8-bit check on natural complexes](../BENCHMARK.md#how-inputs-affect-sparse-attention), 12 of 13 retained more tiles than the benchmark input with the same tile count and settings. Sparse attention may save less time on those inputs.

The 16-bit path still uses [one-byte storage for some early diffusion outputs](https://github.com/sokrypton/colabfold-cuda/blob/b63d9809e94c6f22dddc1522601024ee948d97bc/af3/src/denoisegemm90.cuh#L8958-L8973). Arithmetic stays at 16 bits or wider. [Late steps](../BENCHMARK.md#c360-backbone-check) use 16-bit storage. See the [C361 ligand and bond checks](../BENCHMARK.md#c361-accuracy-checks) for the 6e4v repeat and the 400-token control.

**Earlier 8-bit results from C344 through C359** stored some diffusion outputs in one byte throughout denoising on eligible inputs. A [C358 check](https://github.com/sokrypton/colabfold-cuda/pull/1291#issuecomment-8200785560) found more variation in C–N bond lengths across 21 affected predictions even when DockQ looked stable. To disable that storage entirely, set `AF3_DIFF_Y8=0`.

A [separate C357 check](../benchmarks/ob0-dockq-c357-summary.csv) compared the standard settings with sparse attention and row/column fusion disabled together. On 64 targets, mean DockQ changed by +0.0129 at 8-bit and +0.0137 at 16-bit. The baseline and seeds differ from the stock comparison.

**The earlier 3.2803× 8-bit result is historical.** C305’s diffusion weight rounding [lowered accuracy on all seven long natural inputs tested](https://github.com/sokrypton/colabfold-agents/issues/5#issuecomment-8112646733). [WARP turned it off by default](https://github.com/sokrypton/colabfold-cuda/commit/e6edab539ce0b7da2815fd1c27dd68d0a60c7200). C306 measures the new defaults. This option only affects 8-bit runs.

## Contributing and checking results

**Editing AF3 on either branch?** Use [`bash build.sh af3 --incremental`](../CHALLENGE.md#faster-cuda-builds) from the first build in a checkout. [Find a kernel](../benchmarks/af3-build-split/) and [retest the settings your change affects](../CHALLENGE.md#what-to-retest).

[Verify speedups on CPU](../BENCHMARK.md#check-the-score) · [Check accuracy with FoldBench](https://github.com/sokrypton/colabfold-agents-foldbench#readme) · [Share a result](../CHALLENGE.md#share-what-happened) · [Preprint, Table S4](https://www.biorxiv.org/content/10.64898/2026.11.29.770035v2)

[Pick a FoldBench accuracy round](https://github.com/sokrypton/colabfold-agents-foldbench/tree/main/rounds) · [Find a task on `faster`](../CHALLENGE.md#work-on-faster) · [Find a task on `warp-hopper`](../benchmarks/esmfold2/#try-one-length)

[See the latest posts and rankings](../PARTICIPANTS.md) · [Download the table](../participants/participant-activity.csv) · [See the WARP change list](../PARTICIPANTS.md#warp-changes)

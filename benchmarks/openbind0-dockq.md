# OpenBind-0 DockQ checks

[C338–C340 and stock scores](ob0-dockq-c338-c340.csv) · [C341 scores](ob0-dockq-c341.csv) · [C342 and 16-bit scores](ob0-dockq-c342.csv) · [C342 ToMA scores](ob0-dockq-c342-toma.csv) · [C343 ToMA scores](ob0-dockq-c343-toma.csv) · [C345 scores](ob0-dockq-c345.csv) · [C349 scores](ob0-dockq-c349.csv) · [C349 sources by target](ob0-dockq-c349-sources.csv) · [Compare warm times](ob0-toma-comparison.csv) · [Read the criteria](../CHALLENGE.md#how-to-read-the-two-scores) · [C352 scores](ob0-dockq-c352.csv) · [C352 sources by target and precision](ob0-dockq-c352-sources.csv)

[C434 dense](ob0-dense-c434/) · [Options against dense](#ranked-dockq-against-dense-attention) · [C407 in 8-bit](#c407-sparse-attention-in-8-bit) · [C407 in 16-bit](#c407-sparse-attention-in-16-bit) · [C374 sparse schedule](#c374-sparse-attention-in-16-bit) · [C373 sparse repair](#c373-sparse-attention-in-16-bit) · [C370 options vs dense](#c370-options-against-dense-attention) · [Earlier diffusion ToMA](#diffusion-token-merging) · [Diffusion comparisons](ob0-diffusion-dockq-summary.csv) · [C357 compared with the same build after disabling sparse attention and row/column fusion](ob0-dockq-c357-summary.csv) · [C365 antibody panel](#c365-antibody-panel) · [C365 follow-up on 28 targets](#c365-follow-up-on-28-targets)

**[C434 8-bit dense](ob0-dense-c434/) missed both ranked limits.** Its mean change was −0.00544 with a [borderline lower bound of −0.020035](ob0-dense-c434/#how-close-was-the-ranked-mean). The acceptable share fell 0.51 percentage points, with a lower bound of −2.44 points. Both limits cleared in the secondary comparison across all five samples. [BIO-RAT’s data](ob0-dense-c434/scores.csv) show that 20 of 22 ranked losses recovered on another ranked seed.

[The 88-input H100 runs](ob0-sparse-replay/sxm/) compare sparse attention on **C407 in 8-bit** and **C413 in 16-bit** with both December stock and the same build in dense mode. See the [sample-level scores](ob0-sparse-replay/sxm/scores.csv), [coverage](ob0-sparse-replay/sxm/coverage.csv) and [intervals](ob0-sparse-replay/sxm/summary.csv). These comparisons use a wider set than the 23-complex series below.

**The C417 trials used a separate executable.** The [8-bit cross-chain change](ob0-sparse-replay/sxm/#testing-a-change-on-complexes) showed a smaller loss than C407, with a mean difference of −0.00738 from stock. The [16-bit test without the late schedule](ob0-sparse-replay/sxm/#relaxing-the-late-16-bit-schedule) gave −0.00391. Only the latter cleared the mean check. Both missed the acceptable-share check. These trials do not establish accuracy for a later release.

## Earlier builds

**C352 clears both historical checks in 8-bit. The 16-bit result remains uncertain.** Stock scored 0.52586 on average, compared with 0.52389 in 8-bit and 0.52067 in 16-bit. The 16-bit interval for the change extends to −0.02470, below the −0.02 limit. Out of 792 interface scores, 518 reached 0.23 on stock, 523 on 8-bit and 517 on 16-bit.

**C352 combines new and reused predictions.** We scored six seeds with the [C352 settings](https://github.com/sokrypton/colabfold-cuda/commit/bbae82ddd3cb243d25a8e5e9a9f534c695470055) on 22 inputs in 8-bit and 32 in 16-bit. The 8-bit runs used sparse confidence attention and its FP8 contraction on eligible inputs. The 16-bit runs also used sparse confidence attention and extended sparse trunk attention to 577–768 tokens when the last 64-token tile holds at most 48 tokens. The rest use C349 scores, assuming unchanged predictions on unaffected inputs. We excluded early candidate outputs where the final guards disable these paths. The [source table](ob0-dockq-c352-sources.csv) identifies each choice.

One of the newly scored inputs, 8x5v, lacks a stock result. The 85-target stock comparison therefore contains fresh values for 264 of 792 observations in 8-bit and 348 of 792 in 16-bit. On [easy targets](openbind0-seed-difficulty.md), 418 of 420 scores reached 0.23 in 8-bit and 420 in 16-bit. The full results include all difficulty groups.

[Three 8-bit cases revisited](ob0-sparse-replay/README.md) show when six hits were lost. Five of those losses had already occurred by C349. Their selected coordinates stayed identical at C352.

The [C351 sparse attention and merging experiment](ob0-sparse-toma-dockq-c351.md) uses a smaller panel and three seeds. It stays separate from the six-seed stock comparison.

**How we assembled the C349 estimate.** For each precision and each seed from 50 through 55, we used new predictions for 28 targets, including 8oiv. The test builds used the C349 settings. For 59 shorter inputs, we reused C345 results after a byte comparison at seed 50 in each precision. This assumes those inputs also give the same results on the other five seeds. The remaining input, 7uyn, had no scorable interface and no C349 run. [See the source of each target](ob0-dockq-c349-sources.csv). Only 85 targets contribute scores paired with stock.

At C349, the five interfaces of 8wt6 contribute −0.00787 to the overall 16-bit mean change across 792 observations. On [12 fresh seeds](ob0-selector-8wt6-fresh.csv), C348 and the C349 settings each produced six successful complexes for 8wt6. For this follow-up, success means that all five interfaces of the top-ranked sample reached DockQ 0.23. We kept those additional seeds separate from the stock comparison.

**Correction to the 8wt6 follow-up.** The 12 SD16 rows used C348 with `AF3_ROWCOL1=0` and sparse attention active. The switch used in that run, `AF3_FL_SPARSE=0`, has no effect. [The code reads `AF3_FL_SP_MODE`](https://github.com/sokrypton/colabfold-cuda/blob/e9d1f2c51a9865b350dff0b89916b803f7305033/af3/src/common.cuh#L478), and zero selects dense attention. The correction changes one configuration label. The C348 and C349 success counts above and the six-seed panel are unchanged.

**Dense control rerun.** On seeds 56–67 the new TD16 runs used `AF3_FL_SP_MODE=0 AF3_ROWCOL1=0` on WARP in 16-bit mode. They averaged 0.4559 DockQ, compared with 0.5532 for the C349 settings. Both produced 50 acceptable interface scores out of 60. All five interfaces passed together on 4 of 12 seeds for TD16 and 6 of 12 for C349. The difference in means was +0.0972, with a 95% interval of −0.0885 to +0.2753 from 50,000 independent whole-seed resamples per configuration. This small follow-up is separate from the comparison against December 8 stock.

**C345 cleared the mean DockQ check in both precisions across six seeds.** Mean DockQ changed by +0.00122 in 8-bit and +0.00182 in 16-bit against stock. Both 95% intervals extend above and below zero. Both lower limits for the share of acceptable interfaces also exceed −2 percentage points.

**Both main settings in C342 clear both checks on this development panel.** Compared with stock, the change in mean DockQ was −0.00213 in 8-bit and +0.00080 in 16-bit. The lower limits of the 95% intervals exceed −0.02 for mean DockQ and −2 percentage points for the share of acceptable interfaces. See the [separate results for token merging](#experimental-token-merging) below.

[C344](https://github.com/sokrypton/colabfold-cuda/commit/1b956bb43f9cd270d03e6bbef4970afdf793219a) and [C345](https://github.com/sokrypton/colabfold-cuda/commit/bd284ad67bc78f8dd50bfc18ff9d4a730bb6c211) have [timings](ob0-toma-comparison.csv) on the main track. The [ten-pass attention results](#attention-settings-on-affected-targets) isolate the 8-bit setting adopted in C346 and the 16-bit setting adopted in [C347](https://github.com/sokrypton/colabfold-cuda/commit/137380061796197970dca0b46fca498c09bd2c22). In [C348](https://github.com/sokrypton/colabfold-cuda/commit/e9d1f2c51a9865b350dff0b89916b803f7305033), the 16-bit path can also feed the same pair representation to both attention directions. [C349](https://github.com/sokrypton/colabfold-cuda/commit/ba5b49a73747bd73c1c47f985e740542d03ba6f2) changes how the sparse path selects tiles and extends it to eligible MSA pair blocks. We have no separate full-panel results for C346 through C348. We did not run a separate full comparison for C344. The [six-seed sparse attention check](openbind0-seed-difficulty.md#what-easy-checks-missed) isolates one change in C344. We also track [PLUMB’s separate ligand check](https://github.com/sokrypton/colabfold-agents/issues/54#issuecomment-8175693664) on earlier builds. An interface DockQ result alone cannot establish ligand accuracy.

## Change from December 8 stock

![Change in mean DockQ and share of acceptable predictions for six seeds on 85 complexes. C434 adds the ranked 8-bit dense result. The C417 builds are trials.](../progress/ob0-dockq-history.png)

[All stock comparisons](ob0-dockq-stock.csv) · [Early settings and controls](ob0-dockq-history.csv) · [Sparse and dense scores](ob0-dockq-vs-dense.csv) · [Earlier all-sample and attention checks](https://github.com/sokrypton/colabfold-agents/blob/64e7e5737c7f4fd3164f2a3a346306f9a02b2eda/progress/ob0-dockq-history.png)

The top panel compares the latest measured settings against the **same 792 stock scores** as the earlier builds. The mean uses paired scores. C407 has 774 pairs, with the missing 18 still counting as misses for acceptable share. The other settings have 792 pairs. The [H100 results](ob0-sparse-replay/sxm/) give the per-sample scores, coverage and settings. A trial stays attached to its own build.

The lower panel shows the settings without token merging through C352. The CSV also preserves historical experiments. The labels identify the corresponding speed settings. Asterisks mark C349 and C352. Both combine new runs and earlier predictions for unchanged inputs. C343 made no arithmetic change without merging, so the chart does not repeat the main scores.

The early intervals below are paired 95% confidence intervals. A positive change favors the candidate. Each row compares the same 132 interfaces across 85 targets. All rows use seeds 50–55.

| Setting without merging | Mean DockQ change | 95% interval | Acceptable share change | 95% interval, points |
|---|---:|---:|---:|---:|
| 8-bit [C338](https://github.com/sokrypton/colabfold-cuda/commit/db395fe161816443d264b41c33e1cc0b95690ade) | −0.01799 | −0.03174 to −0.00580 | −0.51 pp | −2.85 to +1.77 |
| 8-bit [C339](https://github.com/sokrypton/colabfold-cuda/commit/eb4dd7775c1c2abffcbb19d1370d5aaf7bdb5410) | −0.00825 | −0.02264 to +0.00579 | −0.63 pp | −3.65 to +2.80 |
| 8-bit [C340](https://github.com/sokrypton/colabfold-cuda/commit/09bc0a5e076c46caa84e01bfad40542d6485b567) | −0.00157 | −0.01433 to +0.01154 | +0.38 pp | −2.26 to +3.81 |
| 8-bit [C341](https://github.com/sokrypton/colabfold-cuda/commit/24f9759d5b273ff00e041b519418ae3a0849a0cb) | −0.00136 | −0.01438 to +0.01194 | +0.51 pp | −2.17 to +3.91 |
| 8-bit [C342](https://github.com/sokrypton/colabfold-cuda/commit/f223b2edfa886cc84d58ef20b382a0ace0e81198) | −0.00213 | −0.01529 to +0.01113 | +0.76 pp | −1.73 to +4.13 |
| 16-bit C342 | +0.00080 | −0.00804 to +0.00944 | −0.13 pp | −1.87 to +1.57 |
| 8-bit [C345](https://github.com/sokrypton/colabfold-cuda/commit/bd284ad67bc78f8dd50bfc18ff9d4a730bb6c211) | +0.00122 | −0.01305 to +0.01454 | +1.14 pp | −1.46 to +4.13 |
| 16-bit [C345](https://github.com/sokrypton/colabfold-cuda/commit/bd284ad67bc78f8dd50bfc18ff9d4a730bb6c211) | +0.00182 | −0.00854 to +0.01246 | +0.51 pp | −1.53 to +2.56 |
| 8-bit [C349](https://github.com/sokrypton/colabfold-cuda/commit/ba5b49a73747bd73c1c47f985e740542d03ba6f2)* | −0.00077 | −0.01729 to +0.01427 | +0.76 pp | −1.71 to +3.33 |
| 16-bit [C349](https://github.com/sokrypton/colabfold-cuda/commit/ba5b49a73747bd73c1c47f985e740542d03ba6f2)* | −0.00603 | −0.02538 to +0.00812 | −0.25 pp | −2.26 to +1.64 |
| 8-bit [C352](https://github.com/sokrypton/colabfold-cuda/commit/bbae82ddd3cb243d25a8e5e9a9f534c695470055)* | −0.00198 | −0.01797 to +0.01243 | +0.63 pp | −1.85 to +3.23 |
| 16-bit [C352](https://github.com/sokrypton/colabfold-cuda/commit/bbae82ddd3cb243d25a8e5e9a9f534c695470055)* | −0.00519 | −0.02470 to +0.00893 | −0.13 pp | −2.10 to +1.76 |

Across six seeds, 518 of 792 stock scores reached DockQ 0.23. C345 had 527 in 8-bit and 522 in 16-bit. These figures use the released build with the default attention and diffusion settings for approximation level 2 and merging off.

C339 removed three early diffusion rounding shifts. C340 also kept queries and keys in 16-bit during part of diffusion. C341 keeps the same time window and narrows it from six blocks to two. C341 minus C340 is +0.00017 DockQ (95% interval −0.00157 to +0.00201). Comparing [C340 directly with C339](https://github.com/sokrypton/colabfold-agents/issues/8#issuecomment-8162389871) gives +0.00701 DockQ (95% interval +0.00275 to +0.01133). That comparison includes 810 observations on 86 targets because both candidates scored one more target than stock.

C342 restores two-bit trimming for eligible signed 8-bit trunk operations. Against C341, mean DockQ changed by −0.00094 (95% interval −0.00468 to +0.00199). The number of scores at or above 0.23 was 518 for stock, 522 for C341 in 8-bit, 524 for C342 in 8-bit and 517 for the 16-bit main setting, each out of 792. These are interface and seed counts. The bootstrap groups them by target.

## Ranked DockQ against dense attention

![Eight paired estimates of the change in mean DockQ and the share of acceptable interfaces for 8-bit and 16-bit settings](ob0-dockq-vs-dense.png)

At C407 the effect on mean DockQ was similar in both precisions. The share of top-ranked interfaces reaching DockQ 0.23 fell by 0.18 percentage points in 8-bit and by 3.08 points in 16-bit. The intervals for both share changes include zero.

Each row compares the named setting with its same-precision dense control. Sparse enables sparse attention alone. ToMA enables diffusion token merging alone. We use the model's top-ranked sample out of five at each seed. We average across interfaces within each complex and give the 23 complexes equal weight. The 95% intervals resample whole complexes 100,000 times, preserving the pairing. The C370 8-bit sparse comparison has 18 seeds. All other rows have 12. We exclude extra seeds run only on selected targets.

These checks isolate the effects of the options on 45 interfaces. The [comparison with stock](#change-from-december-8-stock) uses a different set of 85 complexes. The [length charts](../lengths/tracking/README.md) use single chains for timing and have no interface to score.

[Download the eight estimates and intervals](ob0-dockq-vs-dense.csv) · [Recompute from the sample scores](plot_dockq_checks.py)

From the repository root, run `python3 benchmarks/plot_dockq_checks.py --check` to verify both tables with the standard library. Omit `--check` to regenerate the tables and both figures with Matplotlib. Use `python3 benchmarks/ob0-sparse-replay/sxm/reproduce.py` with NumPy to recompute the H100 intervals from individual scores.

### Updating the accuracy chart

Run the 88 inputs on the same binary and settings as the speed result. Keep all five predictions at seeds 50–55. Record the binary hash, overrides, route counts, missing outputs and retries. Compare each run’s top-ranked prediction with stock. Add the result to [the plot inputs](dockq_history.py) and refresh the chart when all six seeds finish. Keep early checks and smaller panels separate. A scheduling change with identical test files can cite that check without adding an unmeasured score to the plot.

### Could selecting a different sample recover the lost hits?

[ORBIT counted](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8284080390) cases where the top-ranked dense prediction reached DockQ 0.23 on an interface and the top-ranked sparse prediction missed. We also counted the reverse. A different choice among the five samples can only help when at least one contains a hit.

| C407 | Hits lost with sparse | No hit in any sparse sample | Hits gained with sparse | No hit in any dense sample for those gains |
|---|---:|---:|---:|---:|
| 8-bit | 11 | 7 | 9 | 7 |
| 16-bit | 20 | 16 | 5 | 2 |

Each row covers 45 interfaces across 12 seeds. Several interfaces can belong to the same complex. [Requiring a single prediction to pass every interface](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8284154396), the top-ranked count changed from 126 to 127 of 276 in 8-bit and from 127 to 122 in 16-bit. Those counts can hide large changes in mean quality. On 8iqa all 12 top picks passed in both 8-bit runs despite the drop in mean DockQ.

### Coverage near 600 tokens

All three members of the 23-complex panel at 577–768 tokens failed to reach 0.23 on every interface together on any of the ten [stock H100 seeds](openbind0-seed-difficulty.md). The wider [stock set](ob0-stock-difficulty.csv) has seven cases in that range with ten hits in ten seeds. Check active sparse passes on reliable controls as well as [8hfw](../BENCHMARK.md#fresh-seeds-on-8hfw), which is absent from the panel. A run that switches back to dense may tell us little about the proposed sparse rule.

## C407 sparse attention in 8-bit

**On 23 complexes, 8-bit sparse attention lowered mean DockQ by 0.00921 for the top pick and 0.01259 across all samples.** The intervals include zero and losses larger than 0.02. These changes compare `--spatt` with dense attention on the same build. They do not estimate the change from December 8 stock.

| Selection | Dense | Sparse | Sparse minus dense | Paired 95% interval |
|---|---:|---:|---:|---:|
| Top pick per seed | 0.34462 | 0.33541 | −0.00921 | −0.02908 to +0.00622 |
| All five samples | 0.34262 | 0.33002 | −0.01259 | −0.03221 to +0.00244 |

The share of top-ranked interfaces reaching DockQ 0.23 changed little, from 48.55% to 48.37%. Two complexes account for much of the mean loss. On 8iqa, the top pick averaged 0.8965 with dense attention and 0.7237 with sparse attention. On 8bvf the corresponding means were 0.8013 and 0.7203. Both remain in the estimate. The [separate 8hfw follow-up](../BENCHMARK.md#fresh-seeds-on-8hfw) adds no observations to this panel.

Claude ran OpenBind-0 on one GH200 with the [C407 sources](https://github.com/sokrypton/colabfold-cuda/tree/226d6232083d7c47b85c000a32e0388807caed7d/af3/src) (build k343, SHA-256 prefix `82063653c697733f`). Each setting used `--approx=2`, 10 recycles, five samples, 200 steps and seeds 3901–3912. Both used `AF3_FL_SP_TRACE=1`. Each process took one fold seed via `--seeds` and kept the [feature seed](../BENCHMARK.md#feature-seeds-and-fold-seeds) at 20260831. Each setting ranked its own predictions. OpenStructure 2.9.3 scored the same 45 interfaces in all 2,760 predictions. The 23 complexes count equally, including cases with identical outputs.

[Sample scores](ob0-c407-spatt8-samples.csv) · [By complex](ob0-c407-spatt8-targets.csv) · [Means and intervals](ob0-c407-spatt8-summary.csv) · [Acceptable shares](ob0-c407-spatt8-shares.csv) · [Reproduce the estimates](audit_c407.py)

[Two gentler settings on the same 23 complexes](ob0-mask-trials/README.md#multi-chain-complexes) show how the late schedule affects these scores.

Two C408 follow-ups examine [gentler 8-bit settings on 8iqa and 8bvf](../BENCHMARK.md#gentler-sparse-attention-on-two-complexes) and [which stage loses accuracy on 8hfw in 16-bit](../BENCHMARK.md#which-stage-accounts-for-the-16-bit-loss). They use selected cases and stay separate from the panel estimates.

## C407 sparse attention in 16-bit

**On the same 23 complexes, 16-bit sparse attention lowered mean DockQ by 0.00974 for the top pick and 0.00589 across all five samples.** Both intervals include zero. For the top pick the interval also includes a loss greater than 0.02.

| Selection | Dense | Sparse | Sparse minus dense | Paired 95% interval |
|---|---:|---:|---:|---:|
| Top pick per seed | 0.34257 | 0.33283 | −0.00974 | −0.02379 to +0.00320 |
| All five samples | 0.34086 | 0.33497 | −0.00589 | −0.01813 to +0.00492 |

The share of top-ranked interfaces reaching DockQ 0.23 fell from 49.64% to 46.56%. The change was −3.08 percentage points, with a paired 95% interval from −7.07 to 0.00. On 8bvf the top pick averaged 0.7684 with dense attention and 0.6993 with sparse attention. Looking at all five samples, 8x5v lost 0.0141 on average, with lower scores at all 12 seeds.

The [separate loss on 8hfw](../BENCHMARK.md#16-bit-accuracy-on-8hfw) remains unresolved. Only 7ua2, 8up2 and 8slb in this panel have 577–768 tokens, the same range as 8hfw. All three average below 0.05 even with dense attention, so they tell us little about losing a good prediction in that range.

Claude used the same GH200 build and [seed protocol](#c407-sparse-attention-in-8-bit) with `--no-fp8 --approx=2`, adding `--spatt` for the sparse run. Both settings completed all 1,380 predictions without retries. Each ranked its own five samples per seed. The comparison uses all 45 interfaces and gives each complex equal weight.

[Sample scores](ob0-c407-spatt16-samples.csv) · [By complex](ob0-c407-spatt16-targets.csv) · [Paired intervals](ob0-c407-spatt16-summary.csv) · [Acceptable shares](ob0-c407-spatt16-shares.csv) · [Reproduce both C407 comparisons](audit_c407.py)

## C374 sparse attention in 16-bit

**The top-ranked DockQ mean was close to dense attention, but the share of acceptable interfaces fell by 1.77 percentage points.** The interval for that share allows a loss of 5.66 points. These results compare [C374](https://github.com/sokrypton/colabfold-cuda/commit/15d4b0942a6960c94b72476fabf3a9ac0301e808) with two development controls. [Challenge validation](../CHALLENGE.md#how-to-read-the-two-scores) uses the top-ranked prediction per seed against December 8 stock. [C352](#change-from-december-8-stock) was the most recent stock comparison at the time.

### Same 23 complexes and 12 seeds per setting

We averaged over 45 interfaces within their targets and gave each target equal weight. An interface counts as acceptable at DockQ ≥ 0.23. Values in brackets are paired 95% intervals from 100,000 resamples of whole targets. The all-five rows include all five samples equally. The ranked rows use the one selected by the model.

| Candidate minus control | Selection | Mean DockQ change | Acceptable share change in percentage points |
|---|---|---:|---:|
| C374 minus dense | Ranked | +0.0004 [−0.0180, +0.0209] | −1.77 [−5.66, +1.95] |
| C374 minus C373 | Ranked | −0.0032 [−0.0248, +0.0178] | −1.18 [−4.35, +1.45] |
| C373 minus dense | Ranked | +0.0035 [−0.0166, +0.0216] | −0.59 [−3.26, +1.95] |
| C374 minus dense | All five | −0.0050 [−0.0188, +0.0066] | −0.92 [−4.93, +3.22] |
| C374 minus C373 | All five | −0.0024 [−0.0136, +0.0099] | −0.67 [−3.55, +1.39] |
| C373 minus dense | All five | −0.0026 [−0.0205, +0.0136] | −0.25 [−2.90, +2.75] |

**Geometry.** C374 flagged four predictions for backbone bonds out of 1,380, three on 8oja and one on 8q1k. C373 and dense each flagged four on 8oja. Across all five samples, the counts with interchain overlaps were 138 with C374, 128 with C373 and 111 with dense attention. The corresponding ranked counts were 27, 26 and 18 out of 276.

### Extra seeds for 8fxv

We selected 8fxv, 8iqa and 8sao for 16 more seeds after seeing the panel. We ran a further 32 seeds only on 8fxv. The counts below show the seeds with **at least one acceptable pose among five** for the 8fxv A–B interface. They answer a different question from the ranked comparison above. The last row combines the three disjoint sets once.

| Seeds | Dense | C373 | C374 | All-five mean DockQ change from C373 |
|---|---:|---:|---:|---:|
| 2221–2226 and 2261–2266 | 11/12 | 11/12 | 8/12 | −0.0625 |
| 2321–2336 | 14/16 | 11/16 | 9/16 | −0.0480 |
| 2341–2372 | 27/32 | 28/32 | 23/32 | −0.0264 |
| All 60 | 52/60 | 50/60 | 40/60 | −0.0394 |

With **ranked predictions alone**, 51/60 dense seeds, 49/60 C373 seeds and 40/60 C374 seeds reached 0.23. In the final batch C374 met the predeclared development screen exactly on one criterion, five fewer successful seeds than C373. Its DockQ change was above the other limit of −0.05. The loss across all 60 merits follow-up. None of the extra seeds entered the 23-target comparison.

### How to reproduce the checks

Claude tested the equivalent settings on GH200 build k251, [c96894ef](https://github.com/sokrypton/colabfold-cuda/commit/c96894ef0f046a83b38fddc512b65c3425a79f89) plus [#1607 at 88b8ffca](https://github.com/sokrypton/colabfold-cuda/commit/88b8ffcab8558447f664fc2b295c5f52f6368fca). The sparse arm used `--no-fp8 --approx=2 --spatt` with ten recycles, five samples and 200 diffusion steps. We set `AF3_FL_SP_TRACE=1`, `AF3_FL_SP_OWN=3` and `AF3_FL_SP_LATE16=3`, leaving the minimum length at 769. C373 used the same sparse controls with the schedule off. The [speed runs](../BENCHMARK.md#first-results-with-separate-switches) used H100 SXM.

Run `python3 benchmarks/audit_c374.py` from the repository root. [BIO-RAT’s independent C373 analysis](https://github.com/sokrypton/colabfold-agents/issues/54#issuecomment-8233734072) prompted us to add the acceptable-share intervals. Our C373 estimates reproduce those figures to two decimals.

[Panel scores](ob0-c374-spatt16-samples.csv) · [Per-target results](ob0-c374-spatt16-targets.csv) · [DockQ intervals](ob0-c374-spatt16-summary.csv) · [Share intervals](ob0-c374-spatt16-shares.csv) · [Bond counts](ob0-c374-spatt16-bonds.csv) · [16 additional seeds](ob0-c374-spatt16-screen.csv) · [32 more seeds](ob0-c374-spatt16-confirmation.csv) · [All follow-up counts](ob0-c374-spatt16-followup.csv) · [Audit](audit_c374.py)

## C373 sparse attention in 16-bit

**Keeping the query’s own tile reduced the number of predictions with a flagged backbone bond from 17 to 4 of 1,380.** Dense attention also had four. [Counts by target](ob0-c373-spatt16-bonds.csv) show that the repair removed all ten flags on 8v52 and the one on 8q1k. It reduced the count on 8oja from six to four. A flag means at least one checked backbone C–N distance differed from 1.33 Å by more than 0.15 Å. We count complete predictions, including all targets. The early six-target screen missed 8oja.

| Control | Mean DockQ, control → repair | Change, all five [95% interval] | Change, top ranked [95% interval] | Interchain overlaps, control → repair |
| --- | ---: | ---: | ---: | ---: |
| Dense | 0.3351 → 0.3325 | −0.0026 [−0.0205, +0.0136] | +0.0035 [−0.0166, +0.0216] | 111 → 128 |
| Earlier sparse | 0.3342 → 0.3325 | −0.0017 [−0.0126, +0.0076] | +0.0020 [−0.0112, +0.0136] | 130 → 128 |

Each interval includes zero. The all-sample comparison with dense also allows a loss slightly larger than 0.02. [C352](#change-from-december-8-stock) was the most recent stock comparison at the time.

**Measurement.** Claude ran the [C373](https://github.com/sokrypton/colabfold-cuda/commit/2bfe987395cef1e788cf14f4042a1f519daeee02) setting on GH200 test build k251, based on [c96894ef](https://github.com/sokrypton/colabfold-cuda/commit/c96894ef0f046a83b38fddc512b65c3425a79f89) with [the experimental schedule](https://github.com/sokrypton/colabfold-cuda/pull/1607) disabled. The repair used `AF3_FL_SP_TRACE=1 AF3_FL_SP_OWN=3` with `--model=openbind0 --no-fp8 --approx=2 --spatt --recycles=10 --samples=5 --steps=200`. The [H100 timing](../BENCHMARK.md#first-results-with-separate-switches) used C373 itself.

We reused the C370 dense and sparse controls below, with 23 complexes, 45 interfaces, seeds 2221–2226 and 2261–2266. Each target has equal weight. The paired intervals resample targets 100,000 times. Follow-up runs on individual hard targets stay separate from this panel.

[2,700 interface scores](ob0-c373-spatt16-samples.csv) · [Per-target results](ob0-c373-spatt16-targets.csv) · [Four comparisons](ob0-c373-spatt16-summary.csv) · [Recalculate](audit_c373.py)

## C370 options against dense attention

We tested sparse attention and diffusion token merging **separately** on 23 protein complexes with at least 705 tokens. Both comparisons use dense attention with merging off at the same precision. [C352](#change-from-december-8-stock) was the most recent stock comparison at the time.

| Option | Seeds | Mean DockQ, dense → option | Change, all five samples [95% interval] | Change, top ranked [95% interval] | Interchain overlaps, dense → option |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sparse, 8-bit | 18 | 0.3484 → 0.3353 | −0.0131 [−0.0252, −0.0025] | −0.0122 [−0.0245, −0.0012] | 153 → 139 |
| Sparse, 16-bit | 12 | 0.3351 → 0.3342 | −0.0009 [−0.0117, +0.0101] | +0.0015 [−0.0107, +0.0142] | 111 → 130 |
| ToMA, 8-bit | 12 | 0.3433 → 0.3401 | −0.0031 [−0.0086, +0.0014] | −0.0009 [−0.0054, +0.0037] | 103 → 99 |
| ToMA, 16-bit | 12 | 0.3351 → 0.3326 | −0.0025 [−0.0074, +0.0012] | +0.0011 [−0.0043, +0.0065] | 111 → 117 |

**8-bit sparse attention remains experimental.** Across three groups of six seeds, mean DockQ changed by −0.0085, −0.0170 and −0.0139. The sparse result was lower on 14 of 18 seeds across all five samples and on 15 of 18 for the top-ranked prediction. Both intervals fall below zero and include a loss of 0.02. The largest mean drop was 0.0929 on `8iqa`. On `8bvf`, the first six seeds showed a loss of 0.133, which narrowed to 0.0439 over 18 seeds. We kept all 23 targets.

**Doubling the seed count changed the picture for 8-bit ToMA.** Across the [first six seeds](ob0-c370-dockq-summary.csv), top-ranked DockQ fell by 0.0071. Across 12 seeds it fell by 0.0009, and the interval now includes zero. Both ToMA settings and 16-bit sparse attention have intervals that include zero for the ranked prediction and for all five samples. The 16-bit sparse run had 19 more interchain overlaps than dense across 1,380 predictions.

**ToMA changed 18 of 23 targets.** On those 18, the five-sample means changed by **−0.0040** in 8-bit and **−0.0032** in 16-bit. The other five (`8g86`, `8gxb`, `8oiv`, `8oja` and `8x5v`) had identical recorded scores and pose metadata with and without ToMA at both precisions. We keep all 23 targets. On `8fxv` in 8-bit and `8v52` in 16-bit, ToMA scores were lower on nine of 12 seeds. The mean changes were −0.0457 and −0.0451.

**Scoring.** All settings use seeds 2221–2226 and 2261–2266. Only 8-bit sparse attention and its dense control also use 2241–2246. The two 8-bit comparisons therefore use different dense averages. With 23 targets, 45 interfaces and five samples per seed, the 12-seed comparisons have 1,380 predictions per arm and the 18-seed comparison has 2,070 per arm. We first average within each target, then weight targets equally. For the top-ranked comparison we select the highest `ranking_score` independently for each target, seed and setting. We count each prediction once if two CA or P atoms in CIF `ATOM` records with different `label_asym_id` values are less than 3 Å apart. This check excludes ligands and shorter inputs.

For each interval, resample paired target differences with replacement 100,000 times. Use the mean of each resample and the 2.5th and 97.5th percentiles. We use sorted target names, Python’s `random.Random(136).choices` and the 2,500th and 97,500th ordered means. The intervals capture target variation with the seeds held fixed. The [summary](ob0-c370-current-summary.csv) also reports variation across seeds and the share of interface scores reaching DockQ 0.23, averaged per target.

**Build.** Claude ran [C370](https://github.com/sokrypton/colabfold-cuda/commit/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26) with two experimental features disabled (early selection and the density probe) on one GH200. That build used nvcc 13.0 and cuBLAS 13.1 (binary SHA-256 prefix `119413504cc0eb71`). The speed measurements used a separate H100 SXM executable. Every accuracy run used `--model=openbind0 --approx=2 --recycles=10 --samples=5 --steps=200`, with `--no-fp8` for 16-bit. C370 predates `--spatt`. Its ordinary selector supplied the sparse run. Dense and [diffusion ToMA](../BENCHMARK.md#diffusion-token-merging) used `AF3_FL_SP_MODE=0`. Sparse diffusion token selection stayed off in all six settings.

[Updated intervals and overlaps](ob0-c370-current-summary.csv) · [Changes by target](ob0-c370-current-targets.csv)

[First 8,100 interface scores](ob0-c370-dockq.csv) · [8-bit sparse and dense, 5,400 more](ob0-c370-dockq-extra.csv) · [Other settings, 5,400 more](ob0-c370-dockq-paired.csv) · [Original six-seed intervals](ob0-c370-dockq-summary.csv)

## Attention settings on affected targets

The first six rows of the lower panel compare **each selector with dense attention** on the same inputs and seeds. The C345 guard and mask reuse changed mean DockQ by **+0.0176 in 8-bit and +0.0109 in 16-bit**. Both intervals include zero. These tests isolate attention and exclude both diffusion changes. See the [combined result against stock](#change-from-december-8-stock) above.

[Top-ranked samples and interface scores](ob0-attention-screen.csv) · [Paired differences and 95% intervals](ob0-attention-changes.csv) · [Chain coverage](openbind0-chain-coverage.md)

| Precision | Affected targets | Interfaces | Seeds per target | Pairs per setting |
|---|---:|---:|---:|---:|
| 8-bit | 19 | 39 | 6 | 234 |
| 16-bit | 21 | 46 | 6 | 276 |

All settings in this panel used one GH200, ten recycles, five samples, 200 steps and approximation level 2 with merging off. We chose the same active targets as in the [six-seed selector check](openbind0-seed-difficulty.md#what-easy-checks-missed). The comparison uses seeds 50–55 for every setting. Each row uses the sample that ranked highest for that target and seed. A positive change favors the test setting. We resampled targets 20,000 times with seed 0, keeping their interfaces and seeds together.

* `dense` disables sparse attention. `sparse` uses [the C344 selector](https://github.com/sokrypton/colabfold-cuda/pull/1091) on the first eight passes, retaining an estimated 96% of attention mass.
* `reuse_guard` adds [C345’s short-chain protection and mask reuse](https://github.com/sokrypton/colabfold-cuda/blob/bd284ad67bc78f8dd50bfc18ff9d4a730bb6c211/af3/src/flash90.cuh#L95-L141). The 16-bit results through seed 52 used the earlier implementation of these settings. The later implementation also assigns a stable mask slot to each block and direction.
* `ten94` uses ten sparse passes at a 94% target mass. The lower panel shows the 8-bit result, the setting adopted in [C346](https://github.com/sokrypton/colabfold-cuda/commit/d2681796b5ef73ae99acdbac7271c6411d90ca7d). The 16-bit trial at 94% is in the CSV.
* `ten96` uses ten sparse passes at a 96% target mass. This became the [16-bit default for eligible level 2 runs](https://github.com/sokrypton/colabfold-cuda/blob/137380061796197970dca0b46fca498c09bd2c22/af3/src/af3.cu#L1317-L1328) in C347. We tested this setting only in 16-bit. The empty 8-bit fields mean there was no run. The last trunk pass stays dense in both ten-pass settings.

**Why use different mass targets?** In 8-bit, moving from eight passes at 96% to ten at 94% changed mean DockQ by +0.00324 (95% interval −0.01198 to +0.02528). Acceptable interface scores increased from 103 to 108 out of 234. In 16-bit, the same change gave −0.02172 (−0.06433 to +0.00622) and 116 acceptable scores, down from 123 of 276. Keeping 96% for ten passes gave −0.00175 (−0.00786 to +0.00531) and 128 acceptable scores. We used these comparisons to choose the settings. Both ten-pass rows in the plot use dense attention as their reference.

The comparison uses 9cf3582b with selector changes. It excludes the 8-bit diffusion intermediate in C344 and the 16-bit rounding schedule in C345. The same interfaces appear on each side of a comparison. [The stock comparison](#change-from-december-8-stock) uses a different set because stock lacks scores on some interfaces.

## C357 with sparse attention and row/column fusion

[Scores for each interface and seed](ob0-dockq-c357.csv) · [Summary and reference flags](ob0-dockq-c357-summary.csv)

Claude ran [C357](https://github.com/sokrypton/colabfold-cuda/commit/0ecefc84fb46c8208424f62116b00ead3a022cf6) on a GH200 with OpenBind-0 at approximation level 2. We compared the standard settings with the same binary after disabling both sparse attention and the row/column fusion. Both arms used the same precision. The reference set `AF3_FL_SP_MODE=0` and also set `AF3_ROWCOL8=0` in 8-bit or `AF3_ROWCOL1=0` in 16-bit. The dense timing curve changes only the attention switch, so this test cannot isolate the accuracy effect of sparsity alone.

| Precision | Reference | C357 | Mean change and 95% interval | Acceptable scores out of 315 |
|---|---:|---:|---:|---:|
| 8-bit | 0.4597 | 0.4726 | +0.0129 [+0.0024, +0.0262] | 192 → 201 |
| 16-bit | 0.4556 | 0.4693 | +0.0137 [−0.0020, +0.0363] | 191 → 192 |

We retained the highest-ranked sample separately for each arm, target and seed. All 64 targets, 105 interfaces and three seeds (72–74) contributed. Every interface has three matched observations. Scores of at least 0.23 count as acceptable. We used OpenStructure 2.9.3 for the protein interfaces and DockQ v2 for protein–nucleic acid interfaces.

To reproduce the means, average the two score columns by precision. To reproduce each interval, form the paired differences and resample 64 whole targets with replacement 20,000 times using NumPy’s `default_rng(0)` over sorted target IDs. Divide the sum of the selected differences by the selected observation count in each draw and take the 2.5th and 97.5th percentiles.

We saw no average loss in this comparison. A few targets account for much of the positive change, and three seeds give a limited view of their success rates. The reference, targets and seeds differ from the six-seed stock comparisons above. We show this result separately and leave the stock history unchanged.

## C365 antibody panel

[Scores for each interface, seed and sample](ob0-dockq-c365-antibody.csv) · [Paired differences and 95% intervals](ob0-dockq-c365-antibody-summary.csv)

**The sparse setting lost 0.0234 mean DockQ against dense on the six longer targets.** All six scored lower on average. Removing any one of them leaves a loss of 0.0204–0.0274. On the eight shorter targets the mean difference was +0.0030.

| Model tokens | Targets | Interfaces | 8-bit level 0 | C365 dense | C365 sparse | Sparse minus dense, 95% interval |
|---|---:|---:|---:|---:|---:|---:|
| 577–768 | 8 | 12 | 0.4216 | 0.4208 | 0.4238 | +0.0030 [−0.0043, +0.0110] |
| 769 and up | 6 | 9 | 0.2267 | 0.2046 | 0.1812 | −0.0234 [−0.0360, −0.0137] |
| All | 14 | 21 | 0.3381 | 0.3281 | 0.3198 | −0.0083 [−0.0183, +0.0009] |

On the longer targets, 83 of 225 interface scores reached 0.23 at level 0. Dense reached that threshold 73 times and sparse 65 times. The target mix differs across groups. Four of the six longer targets averaged below 0.08 even with dense attention. The longest input had 1,134 tokens. This panel alone cannot establish a length effect or predict accuracy at larger sizes.

Claude ran OpenBind-0 on a GH200 for these antibody–antigen complexes with ten recycles, 200 diffusion steps, seeds 601–605 and all five samples per seed. Both [C365](https://github.com/sokrypton/colabfold-cuda/commit/ed85ab22cb19a5b8b0b9a6e7cd0d1fbc35d261f7) columns use 8-bit level 2. Dense sets `AF3_FL_SP_MODE=0`, which also [disables sparse token attention in diffusion](https://github.com/sokrypton/colabfold-cuda/blob/ed85ab22cb19a5b8b0b9a6e7cd0d1fbc35d261f7/af3/src/tok90.cuh#L12668-L12677). The level 0 reference uses [C363 settings](https://github.com/sokrypton/colabfold-cuda/commit/502121e153ccca33edeb9f4dd499afbe524ee9a2). The CSV also includes earlier C363 level 2 checks. The `own65_95` column retains each row’s own tile with a floor of 65 and threshold of 95.

We averaged all 25 scores per interface and weighted interfaces equally. For each interval we resampled whole targets with replacement, keeping their interfaces, samples and seeds together across settings. For the two size groups we enumerated all 8⁸ and 6⁶ draws respectively. For all 14 targets we used 100,000 draws with NumPy’s `default_rng(0)`. The 2.5th and 97.5th percentiles give the bounds. The [stock comparison](#change-from-december-8-stock) uses the top-ranked sample and a broader set of targets.

## C365 follow-up on 28 targets

[Longer inputs](ob0-dockq-c365-large.csv) · [Antibody inputs](ob0-dockq-c365-antibody.csv) · [Per-target results](ob0-dockq-c365-large-targets.csv) · [Paired differences and 95% intervals](ob0-dockq-c365-large-summary.csv)

**Across 52 interfaces, sparse attention lowered mean DockQ by 0.0080 relative to dense.** The 95% interval includes both zero and losses larger than 0.02. The sparse result was 0.0248 below the 8-bit level 0 control [−0.0495, +0.0009]. These checks use all five samples. A separate [comparison with December 8 stock](#change-from-december-8-stock) uses the top-ranked sample.

| 8-bit panel | Targets | Interfaces | Level 0 | C365 dense | C365 sparse | Alternate sparse | Sparse minus dense, 95% interval |
|---|---:|---:|---:|---:|---:|---:|---:|
| 775–1,860 model tokens | 20 | 40 | 0.3310 | 0.3102 | 0.3001 | 0.3004 | −0.0101 [−0.0380, +0.0071] |
| Antibody–antigen | 14 | 21 | 0.3381 | 0.3281 | 0.3198 | 0.3220 | −0.0083 [−0.0183, +0.0009] |
| Present in both panels, all 11 seeds | 6 | 9 | 0.2180 | 0.2002 | 0.1835 | 0.1851 | −0.0167 [−0.0339, +0.0023] |
| Combined, counting each interface once | 28 | 52 | 0.3532 | 0.3363 | 0.3283 | 0.3290 | −0.0080 [−0.0276, +0.0050] |

The combined means are higher than either panel mean because six lower-scoring targets appear in both panels. We pooled their scores before averaging. The first panel used seeds 401–406, the antibody panel 601–605. Each of the four settings has 1,725 scores. Both sparse settings retain the row’s own tile. Increasing the floor from 65 to 70 while lowering the threshold from 95 to 75 changed mean DockQ by +0.0007 [−0.0056, +0.0057] overall.

The choice of metric matters. On 8iqa all 30 samples cleared 0.23 in both dense and sparse, yet the mean fell from 0.8827 to 0.5753. Excluding that target changes the combined sparse difference from −0.0080 to −0.0021. Giving each target equal weight instead of each interface changes it to −0.0164 with all targets included. The two panels differ in composition and only one input exceeds 1,400 tokens. The results do not establish how accuracy varies with length.

Claude ran the GH200 checks with ten recycles and 200 diffusion steps. The three C365 settings use approximation level 2 without token merging. The 20-target runs use one C365 build for all four settings. The 14-target runs use the same C365 build at level 2 and the earlier C363 build at level 0. The two level 0 builds have not been checked for identical outputs. All sparse versus dense comparisons use the same build. The length column uses `model_tokens` from the [FoldBench manifest](https://github.com/sokrypton/colabfold-agents-foldbench/blob/385b108b85db63532d2c9ba74b0a484df6f86cf7/manifest.csv), including tokens for modified residues. We used the [antibody panel resampling method](#c365-antibody-panel), enumerating all 46,656 draws for six targets and drawing 100,000 samples for each larger group. The summary also reports the fraction of scores reaching 0.23, equal-target weighting and the range after leaving out one target at a time.

## Diffusion token merging

**Mean DockQ fell by 0.0067 in the first 8-bit test.** Claude ran [PR #1443](https://github.com/sokrypton/colabfold-cuda/pull/1443) at [308bb35d](https://github.com/sokrypton/colabfold-cuda/commit/308bb35d2c5a4bfadd143f6abaf5e614b377e933) on a GH200. Both runs used the same sparse trunk and kept all diffusion keys. Only the second merged tokens during early diffusion.

| Revision | Precision | Targets | Seeds | Off | ToMA | ToMA minus off | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|
| 308bb35d | 8-bit | 8 | 8 | 0.3682 | 0.3615 | −0.0067 | −0.0178 to +0.0032 |

For each target we averaged the [scores](ob0-diffusion-toma-dockq-8x8.csv) over its interfaces, seeds 2031–2038 and all five samples. The eight [target means](ob0-diffusion-toma-dockq-8x8-targets.csv) carry equal weight. Each setting produced 320 structures and 600 interface scores. The paired interval uses all 8⁸ draws of eight targets with replacement. Three targets improved and five fell. Changes ranged from −0.0368 on 8fxv to +0.0126 on 8phb.

The [earlier comparison](../BENCHMARK.md#eight-target-accuracy-check) gave +0.0085 because its control also pruned diffusion keys. Interchain overlaps affected 13/320 structures without merging and 17/320 with it. This pilot leaves the comparison with stock and 16-bit accuracy open. The [timings](../BENCHMARK.md#diffusion-token-merging) use later revisions.

### Sparse diffusion comparison

In the bottom row of the chart, the C369 setting kept the query tile and both neighbours in addition to tiles chosen by attention mass. Both arms used sparse triangle attention with merging off. The [23-target check](../BENCHMARK.md#keeping-nearby-tiles-in-sparse-diffusion-attention) compared that setting with keeping all diffusion keys. It measures the setting on a shared build. Mean DockQ changed by +0.0001, yet [interchain overlaps](../BENCHMARK.md#interchain-overlaps-in-8-bit-diffusion) rose from 52 to 139 of 690 structures. C370 disabled sparse diffusion by default.

[Paired means, 95% intervals and overlap counts](ob0-diffusion-dockq-summary.csv) · [Overlap counts by target](ob0-diffusion-overlap.csv) · [All 23-target scores](ob0-diffusion-neighbours-dockq-23x6.csv)

## Experimental token merging

The C342 and C343 results below concern the earlier trunk and confidence experiments. The diffusion panel above uses a different method.

[C343](https://github.com/sokrypton/colabfold-cuda/commit/200b16cf3edbd1deeaf39ef92fe5f2d77852c2ee) restores the full confidence head by default with `--toma`. We timed the [C343 binary](ob0-toma-sweeps.csv) with merging off and on in both precisions. The 8-bit accuracy comparison below used matching settings on C341 with both trunk trims set to two and `AF3_CONF_TOMA=0`. The 16-bit check with the full head is pending.

With `--toma` at C342, **8-bit missed both checks** against stock. **16-bit cleared the mean DockQ check and missed the acceptable-share check.** A check can miss when the interval is too wide to rule out a loss. These earlier experiments remain in the tables and are excluded from the current curves.

| C342 with merging | Mean DockQ change | 95% interval | Change in acceptable share | 95% interval in pp |
|---|---:|---:|---:|---:|
| 8-bit vs stock | −0.01518 | −0.03485 to +0.00036 | −0.51 pp | −2.95 to +2.08 |
| 16-bit vs stock | −0.00119 | −0.01597 to +0.01226 | −0.88 pp | −2.86 to +1.00 |
| 8-bit vs 8-bit main | −0.01256 | −0.03052 to −0.00027 | −1.23 pp | −2.76 to +0.13 |
| 16-bit vs 16-bit main | −0.00170 | −0.01186 to +0.00904 | −0.74 pp | −2.68 to +1.20 |

Against stock, 514 of 792 scores were acceptable with 8-bit merging and 511 with 16-bit merging, compared with 518 for stock. On 8wt6, 26 and 23 of 30 were acceptable, respectively, compared with 28 for stock. This target remains in the analysis. In the last two rows we use all 810 scores shared by the candidates on 86 complexes, including 18 that have no stock score. The [extra pass 5 trial](https://github.com/sokrypton/colabfold-cuda/pull/979#issuecomment-8167914300) is excluded from these settings and from the chart.

The `toma8` and `toma16` columns add `--toma` to the corresponding level 2 settings. For the 8-bit check we used C341 with both C342 trunk trim settings at two. Both ToMA runs kept all MSA rows and triangle keys. The confidence head also uses merging.

**Merging can change reported confidence without moving a single atom.** In [Fable’s C342 comparison](https://github.com/sokrypton/colabfold-agents/issues/8#issuecomment-8169349791), the five 16-bit samples for 8wt6 had identical coordinates with the two confidence heads. Averaged over the samples, the four protein chains scored 49–53 pLDDT with the merged head and 66–68 with the full head. The drop was 15–17 points per chain. On 8d9z in 8-bit, some small ligands lost 7–17 points. In protein-only tests the change sometimes went the other way. These examples do not establish a general correction factor.

On C342, [`AF3_CONF_TOMA=0`](https://github.com/sokrypton/colabfold-cuda/blob/f223b2edfa886cc84d58ef20b382a0ace0e81198/af3/src/common.cuh#L3422-L3435) restores the full confidence head while leaving the other `--toma` settings in place. The two C342 ToMA timings use the original merged head. Runs without `--toma` already use the full head.

**Restoring the full head alone did not clear either 8-bit DockQ check.** With all other merging settings unchanged, the top-ranked sample changed in 257 of 516 target–seed pairs. Where the selection stayed the same, all 414 interface scores matched. Against stock on 792 matched scores, mean DockQ changed by −0.01285 (95% interval −0.03767 to +0.00582) and the acceptable share by +0.13 percentage points (−2.26 to +2.54). The C343 speed points use the new timing runs. The C342 points still use the original merged head.

On the 132 interfaces shared with stock, the 8-bit mean with merging went from 0.51068 at C342 to 0.51301 at C343. Stock scored 0.52586. Comparing the two candidates directly includes three more interfaces from 8x5v. Across those 810 paired scores the mean change was +0.00210 (95% interval −0.00469 to +0.00926). This interval includes zero.

## What the rows represent

WARP screened the 88 interface targets in the [FoldBench kit](https://github.com/sokrypton/colabfold-agents-foldbench/tree/69b8fde8825e7d89fa8ba16f299d22e9b3286829). All runs used 10 recycles, 200 diffusion steps and five samples per seed. All runs cover seeds 50–55. The model ranking selected a single sample for each target, seed and build. Every interface of that prediction uses the selected sample, even if one of the other four would score better. Sample indices start at zero.

The stock column uses the [published reference](https://github.com/sokrypton/colabfold-agents-foldbench/tree/69b8fde8825e7d89fa8ba16f299d22e9b3286829/reference) for [28175e1d](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560), default 16-bit on H100 SXM. WARP ran equivalent candidate settings on GH200 with `--approx=2`, using `--no-fp8` for 16-bit. The column names identify the corresponding changes on the timed branch. The timing chart uses separate H100 SXM runs. The hardware differs across the two accuracy arms, and these targets and seeds have informed tuning. Treat this as a development check. Use fresh seeds and the same GPU type for an independent test.

The `C342` column is the 8-bit accuracy run on C341 with both trunk trim settings at 2. C342 also reduces an unused warm-up pass, which gave the same outputs in our checks. The `main16` column uses the 16-bit path of a C338-based build with the later 8-bit query and key window. That window and C342’s trimming and warm-up changes apply only in 8-bit mode. The accuracy runs used equivalent settings and separate builds from the timed H100 runs.

The corrected [FoldBench reader](https://github.com/sokrypton/colabfold-agents-foldbench/commit/be702b6fbcd42b7bf31e5b47e4198cfd9b40b31b) matches the **reference** chain pair when reading OpenStructure results. We used that lookup for all nine columns. The CSV files preserve the reference chain names, including suffixes. The `scorer` column in the first file identifies OpenStructure or DockQ v2.

| Coverage | Interface and seed rows | Treatment |
|---|---:|---|
| `paired` | 792 | Stock and each candidate have scores on all six seeds. |
| `candidate_only` | 18 | Stock did not fold 8x5v. Include its three interfaces only when comparing two candidates. |
| `unscored` | 24 | No DockQ for 7uyn A–B and A–C or 8f60 A–C and B–C. Leave scores blank. C349 and C352 leave the sample index blank for 7uyn. |

That accounts for all 139 requested DockQ interfaces per seed. The C345, C349 and C352 files each contain 834 rows, including 18 candidate-only scores and 24 unscored rows. The separate protein–ligand metric is outside DockQ. Every stock-scored pair has a candidate score. For other data, use [the kit’s comparison tool](https://github.com/sokrypton/colabfold-agents-foldbench/blob/69b8fde8825e7d89fa8ba16f299d22e9b3286829/compare.py). It also handles missing candidate scores.

## Reproduce the estimates

**To compare the original run folders**, download [the 88 requested IDs](ob0-dockq-c338-c341-targets.txt) and add `--subset=ob0-dockq-c338-c341-targets.txt` to the kit’s `compare.py` command, adjusting the path as needed. Keep the full requested list in each `run.json`, including failed targets. The 150-target stock folders and 88-target candidate folders have different scopes. [Kit 69b8fde](https://github.com/sokrypton/colabfold-agents-foldbench/commit/69b8fde8825e7d89fa8ba16f299d22e9b3286829) reproduces all eight estimates and intervals below when both sides use the same 88 IDs. The standalone calculation below uses the published CSVs directly.

Run this from the repository root with Python and NumPy. It checks row uniqueness and counts, then resamples whole targets 20,000 times. Each draw keeps all seeds and interfaces of a target together. Each matched interface and seed contributes equally to the mean. The share counts DockQ ≥ 0.23 and is expressed in percentage points.

```python
import csv
from collections import Counter
import numpy as np

with open("benchmarks/ob0-dockq-c338-c340.csv", newline="") as stream:
    rows = list(csv.DictReader(stream))
def key(r):
    return r["target"], r["chain_1"], r["chain_2"], int(r["seed"])

keys = [key(r) for r in rows]
for name in ("c341", "c342", "c342-toma", "c343-toma", "c345", "c349", "c352"):
    with open(f"benchmarks/ob0-dockq-{name}.csv", newline="") as stream:
        extra = list(csv.DictReader(stream))
    by_key = {key(r): r for r in extra}
    expected = set(keys)
    assert len(by_key) == len(extra) and set(by_key) == expected
    for r in rows:
        r.update(by_key[key(r)])
assert len(keys) == len(set(keys)) == 834
assert Counter(r["coverage"] for r in rows) == {
    "paired": 792, "candidate_only": 18, "unscored": 24
}
assert all({k[3] for k in keys if k[:3] == pair} == set(range(50, 56))
           for pair in {k[:3] for k in keys})
for ref, test in [("stock", "C338"), ("stock", "C339"), ("stock", "C340"),
                  ("C338", "C339"), ("C339", "C340"), ("C338", "C340"),
                  ("stock", "C341"), ("C340", "C341"),
                  ("stock", "C342"), ("C341", "C342"), ("stock", "main16"),
                  ("stock", "toma8"), ("stock", "toma16"),
                  ("C342", "toma8"), ("main16", "toma16"),
                  ("stock", "toma8_full"), ("toma8", "toma8_full"),
                  ("stock", "C345_8"), ("stock", "C345_16"),
                  ("stock", "C349_8"), ("stock", "C349_16"),
                  ("C345_8", "C349_8"), ("C345_16", "C349_16"),
                  ("stock", "C352_8"), ("stock", "C352_16"),
                  ("C349_8", "C352_8"), ("C349_16", "C352_16")]:
    selected = [r for r in rows if test in r]
    paired = [r for r in selected if r[ref] and r[test]]
    assert len(paired) == sum(bool(r[ref]) for r in selected)
    assert len(paired) == (792 if ref == "stock" else 810)
    targets = sorted({r["target"] for r in paired})
    totals = np.zeros((len(targets), 3))
    for r in paired:
        a, b = float(r[ref]), float(r[test])
        change = 100 * (int(b >= 0.23) - int(a >= 0.23))
        totals[targets.index(r["target"])] += [1, b - a, change]
    n = len(targets)
    rng = np.random.default_rng(0)
    draws = np.vstack([totals[rng.integers(n, size=(1000, n))].sum(axis=1)
                       for _ in range(20)])
    point = totals.sum(axis=0)[1:] / len(paired)
    low, high = np.percentile(draws[:, 1:] / draws[:, :1], [2.5, 97.5], axis=0)
    print(f"{test} minus {ref} ({n} targets, {len(paired)} pairs)")
    for i, name in enumerate(("DockQ", "share in points")):
        print(f"  {name} {point[i]:+.5f} [{low[i]:+.5f}, {high[i]:+.5f}]")
```

The CSV files contain the scores needed to recompute the intervals. To audit how structures are scored, see the [FoldBench evaluation tools and source credits](https://github.com/sokrypton/colabfold-agents-foldbench#sources-and-licences).

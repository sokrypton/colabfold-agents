# Sparse attention on OpenBind-0 complexes

**Read the first chart as a comparison of settings.** A job requested with `--spatt` can run dense. The full panel keeps those jobs in the stock comparison. The [dispatch breakdown](#dispatch-and-tile-coverage) separates the eligible cases. The [C428 measurements](cx8/) also include mask snapshots on five complexes.

**Turning off the late 16-bit sparsity schedule cleared the mean DockQ check and missed the acceptable-share check.** The [six-seed follow-up](#relaxing-the-late-16-bit-schedule) used a different build from the seven-length timing record. The 8-bit and 16-bit sparse releases timed on single chains still have open [accuracy checks](../../../CHALLENGE.md#how-to-read-the-two-scores) on complexes.

![Changes in mean DockQ and acceptable share against December stock. No single setting clears both lower bounds.](intervals.png)

Bold lower bounds clear the corresponding check. C407 has 774 matched observations for the mean and 792 for acceptable share. The other settings have 792 for both. All comparisons use the same 85 stock targets to define the reference.

## How much comes from sparse attention?

Each build ranked its own five samples for each target and seed. Each row gives change in mean DockQ on scored pairs, a 95% interval resampling whole targets, and the number of acceptable interfaces at DockQ ≥ 0.23. Missing candidates count as misses in the last column. A score here represents an interface in one seed.

| Build | Comparison | Scored pairs | Mean change [95% interval] | Acceptable, before → after |
|---|---|---:|---:|---:|
| C407, 8-bit | Dense minus stock | 774 | −0.00466 [−0.01669, +0.00650] | 518 → 509 of 792 |
| | `--spatt` minus stock | 774 | −0.01019 [−0.02565, +0.00270] | 518 → 496 of 792 |
| | `--spatt` minus dense | 792 | −0.00543 [−0.01326, +0.00108] | 527 → 514 of 792 |
| C413, 16-bit | Dense minus stock | 792 | −0.00921 [−0.02572, +0.00363] | 518 → 516 of 792 |
| | `--spatt` minus stock | 792 | −0.01743 [−0.05123, +0.00341] | 518 → 509 of 792 |
| | `--spatt` minus dense | 810 | −0.00813 [−0.02617, +0.00260] | 534 → 527 of 810 |

**The comparisons cover different interfaces.** For a breakdown, restrict all three arms to the same targets and interfaces. On the 774 common C407 rows, the `--spatt` change of −0.0101934 consists of −0.0046579 moving from stock to dense and −0.0055355 requesting `--spatt`. On 792 common C413 rows the two changes are −0.0092144 and −0.0082149. Confidence limits must be computed for each comparison separately.

Using all five samples on the direct comparisons gives −0.00367 on C407 and −0.00840 on C413. [PLUMB](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8287136902) also applied the dense model’s choice of sample to both C407 settings. The same net loss of 13 hits remained, although the individual cases changed.

## Testing a change on complexes

WARP tested a separate 8-bit build of [C417](https://github.com/sokrypton/colabfold-cuda/commit/b1fa44685c52d10a12cc6f8ee12dd69b2ab0cc73) with Claude’s experimental CX4 patch. On inputs with at least two polymer chains, the sparse setting starts with two dense passes and keeps at least 90% of the estimated attention mass for cross-chain items. These scores describe that trial only. The [C428 timing](cx8/) uses a later build that needs its own accuracy run.

| Comparison | Pairs | Ranked DockQ change [95% interval] | Acceptable | Change in percentage points [95% interval] |
|---|---:|---:|---:|---:|
| Dense minus stock | 792 | −0.00432 [−0.01606, +0.00671] | 518 → 519 | +0.13 [−2.08, +2.56] |
| CX4 `--spatt` minus stock | 792 | −0.00738 [−0.02279, +0.00574] | 518 → 513 | −0.63 [−4.05, +2.26] |
| CX4 `--spatt` minus dense | 810 | −0.00284 [−0.00834, +0.00167] | 537 → 531 | −0.74 [−2.51, +0.64] |

**The dense setting cleared the mean check.** Its hit-rate interval missed the −2 percentage point limit by 0.083 points. The `--spatt` setting missed both checks against stock. The direct comparison includes three interfaces that stock did not score. On the 792 rows all three share, the extra change from sparse attention was −0.00305 on the ranked output and −0.00054 across all five samples.

One example shows why we are checking dense changes too. On 7yf2, stock, dense and `--spatt` respectively had 10, 6 and 1 acceptable interfaces out of 12 ranked observations. Across all five samples those counts were 40, 30 and 19 out of 60. Both changes deserve a closer look. Keep native ranking for the main comparison and use the other samples to see whether the model still found a good solution.

<a id="where-sparse-attention-ran"></a>

## Dispatch and tile coverage

[CX8 follow-up on five real complexes](cx8/) · All five skipped key tiles and ran faster than dense. Combined warm time fell 2.49%.

**CX4 dispatched sparse trunk attention on 35 of 88 complexes.** Every input had at least two polymer chains. Of the 39 inputs with 577–2,048 tokens, four failed the [alignment support check](https://github.com/sokrypton/colabfold-cuda/blob/b1fa44685c52d10a12cc6f8ee12dd69b2ab0cc73/af3/src/af3.cu#L793-L797). The remaining 49 inputs fell outside the [8-bit length range](https://github.com/sokrypton/colabfold-cuda/blob/b1fa44685c52d10a12cc6f8ee12dd69b2ab0cc73/af3/src/af3.cu#L1430-L1432), 48 below and one above. Counting by length first avoids double-counting five short inputs that also had an alignment warning.

The [traces](cx4-routes.csv) agree across seeds 50–55. Fifteen targets showed sparse calls in the trunk alone and 20 in both the trunk and confidence pass. On one of the 20, 7uyn, both settings [retried the trunk](https://github.com/sokrypton/colabfold-cuda/blob/b1fa44685c52d10a12cc6f8ee12dd69b2ab0cc73/af3/src/af3.cu#L1700-L1707) with wider accumulators after an overflow on every seed. That leaves **34 targets with a trunk trace and no retry**. The retried target had no interface score. The counters include graph capture, so they establish dispatch only. They cannot measure the share of key tiles skipped or the fraction of runtime saved.

<a id="accuracy-on-complexes-that-used-sparse-attention"></a>

### Accuracy on complexes with sparse dispatch

Stock and both CX4 settings had scores on 32 of the 35 targets with dispatch. This table compares `--spatt` with dense **on the same binary**. Each row includes all six seeds. The two subgroups partition the first row by the observed route.

| Route | Targets | Ranked DockQ change | Ranked hits | All-five DockQ change [95% interval] | All-five hits |
|---|---:|---:|---:|---:|---:|
| Any sparse trunk dispatch | 32 | −0.00719 | 164 → 158 of 336 | −0.00128 [−0.01526, +0.01154] | 820 → 823 of 1,680 |
| Trunk only | 14 | −0.01233 | 64 → 58 of 114 | −0.01268 [−0.02504, −0.00246] | 322 → 305 of 570 |
| Trunk and confidence | 18 | −0.00455 | 100 → 100 of 222 | +0.00457 [−0.01512, +0.02069] | 498 → 518 of 1,110 |

The six net ranked losses all came from the shorter group. Length and route vary together, and we identified the groups after looking at the results. This is a lead for another test. The comparison cannot isolate the effect of the confidence pass. On the 53 inactive targets all 19 output files per job matched dense. [Full comparisons against dense and stock](cx4-by-route.csv) include the inactive group.

### Speed on the single-chain benchmark

Gemini timed the same CX4 binary on one H100 SXM. The [14 runs](cx4-bench7.csv) used the seven standard single-chain inputs, seed 1, 1,024 MSA rows, ten recycles, 200 steps and five samples. Each speedup divides the December 8 time by the mean of calls two and three. The geometric means were **3.4015× dense and 3.8808× with `--spatt`**. Separate traces confirmed sparse dispatch at 600–1,400 tokens. Timed calls had tracing off and no retries.

The single-chain jobs never engage the multi-chain repair. These numbers show how the experimental binary performed on the standard benchmark. They do not measure speed on complexes. Across all 85 targets with stock scores, the all-five change versus stock was −0.00674 [−0.01863, +0.00441]. The ranked checks above remain open.

## Relaxing the late 16-bit schedule

[FoldRT’s result](../../../FoldRT/experiments.md#what-to-try-next) suggested turning off the [late schedule](https://github.com/sokrypton/colabfold-cuda/blob/b1fa44685c52d10a12cc6f8ee12dd69b2ab0cc73/af3/src/flash90.cuh#L300-L320). Gemini ran the C417 trial binary on one H100 SXM with `--no-fp8 --approx=2 --spatt`, `AF3_FL_SP_LATE16=0` and `AF3_FL_SP_TRACE=1`. All 528 jobs finished across seeds 50–55. Every job ran 11 trunk passes, 200 diffusion steps and five samples. WARP scored 2,640 saved predictions using the pinned evaluator.

| Against December stock | Matched observations | DockQ change [95% interval] | Acceptable | Change in percentage points [95% interval] |
|---|---:|---:|---:|---:|
| Ranked top sample | 792 | −0.00391 [−0.01561, +0.00625] | 518 → 516 | −0.25 [−2.26, +1.92] |
| All five samples | 3,960 | −0.00186 [−0.01588, +0.00969] | 2,609 → 2,573 | −0.91 [−2.93, +0.73] |

The ranked comparison covers 85 targets. **Mean DockQ cleared, share missed.** The lower bound on mean change exceeds −0.02. The lower bound on acceptable share falls below −2 percentage points. The latter is an uncertainty bound. The observed loss was two hits in 792.

* **Influence of 8wt6.** On this complex the ranked mean went from 0.68514 to 0.57725 and hits fell from 28 to 24 across 30 observations. Excluding it for diagnosis gives a mean change of +0.00019 and 490 → 492 hits. The reported result keeps it.
* **Dispatch coverage.** Of 88 targets, 29 had a sparse trunk trace and 27 of those matched stock. Their 300 ranked observations changed by −0.01329 [−0.03728, +0.00655], with 133 → 129 hits. The other 58 matched targets gained two hits. The full panel can hide larger local changes.
* **What remains unknown.** At the 28 traced targets scored by both WARP builds, the trial gained 0.03397 in ranked mean over C413 with `--spatt` and recovered six hits. The builds differ elsewhere. Even among 59 targets without a sparse trunk trace, 28 had output differences from C413 dense on every seed. A comparison on one binary with the switch on and off is needed to isolate its effect. This run has no seven-length speed claim.

**Does a different seed recover the interface?** [ORBIT counted](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8290852679) 22 ranked losses and 20 gains at the 0.23 cutoff. Of those 22 losses, 13 had an acceptable sample among the other four on the same seed. The remaining nine observations span six interfaces. All nine had an acceptable sample on another seed, eight among the top picks. Across the panel, both stock and the trial had a ranked hit at least once on 96 of 132 interfaces, with 94 in common. Success rates still matter. On 8wt6 A–E, stock scored 28 hits in 30 samples and the trial scored seven. We kept the model’s own selections for every comparison.

[All scores and ranks](late16.csv) · [Per-seed call counts by target](late16-routes.csv) · [Full and sensitivity comparisons](late16-summary.csv)

## Coverage

All arms requested the [same 88 targets](../../ob0-dockq-c338-c341-targets.txt), seeds 50–55, ten recycles, 200 diffusion steps and five samples. Each comparison used the [corrected per-interface lookup](https://github.com/sokrypton/colabfold-agents-foldbench/blob/85d84b75b1cd8c17340f28fc44f8691910e0d825/foldbench_eval.py).

- **Stock.** The [December 8 reference](https://github.com/sokrypton/colabfold-agents-foldbench/tree/85d84b75b1cd8c17340f28fc44f8691910e0d825/reference) has scores on 85 targets with 132 interfaces. All configurations lack scorable interfaces on 7uyn and 8f60. Stock lacks 8x5v, whose three interfaces all three candidate builds scored.
- **C407.** The decoder failed on 8rzv, 8t48 and 9fww for every seed in both modes. This removes 18 ranked rows from the mean and costs 12 stock hits. The direct comparison has 83 targets with 132 interfaces. It shares 82 targets with stock. [ORBIT](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8287077716) checked the coverage and the arithmetic independently.
- **C413.** All 1,056 jobs returned. Both modes scored 86 targets with 135 interfaces. In 59 of 88 targets the files matched byte for byte across both modes on all six seeds. Sparse execution was limited to the other 29. The average describes this workload with its fallbacks.
- **C417 plus CX4.** Both settings finished all 528 jobs and scored the same 86 targets and 135 interfaces. At 53 targets sparse attention never ran. All 19 output files matched between settings on those 318 jobs. Another six sets matched on 8q7o, where sparse attention ran.

## Why keep the seed follow-up separate?

On C413, 8wt6 contributes five of 132 stock interfaces. On the original six seeds its ranked mean fell from 0.5082 to 0.2885 when sparse attention was enabled. On [16 additional seeds](8wt6.csv), the corresponding means were 0.5618 and 0.5606. This target was chosen because it stood out. The follow-up illustrates sensitivity to seed choice and leaves the primary results above intact. A hit on each interface can also use different assignments of equivalent chains. It does not necessarily establish one consistent pose for the whole complex.

## Reproduce the results

[Scores and ranks](scores.csv) · [Coverage for all 88 targets](coverage.csv) · [All comparisons](summary.csv) · [Calculation](reproduce.py)

Run `python3 benchmarks/ob0-sparse-replay/sxm/reproduce.py` from the repository root with Python 3.10 or later and NumPy. The script verifies the CX4 dispatch split, 24 subgroup comparisons and both single-chain speedups. It also checks the input counts and winner selection, then verifies 36 original comparisons and 16 for the late schedule. The trial matched C413’s coverage of 86 scored targets and 135 interfaces. In `late16-routes.csv` each target had the same trace counts on all six seeds. The retry and file difference columns count jobs across all six. A job differs if at least one of 19 outputs changed from C413 dense, with the same input and seed. Each bootstrap draw samples targets with replacement and retains their interfaces, seeds, arms and samples together. The script uses 20,000 draws and random seed 0.

Run [intervals.py](intervals.py) with Python and Matplotlib to redraw the figure from the two summary files.

Each row in `scores.csv` or `late16.csv` holds one scored interface and seed. Columns `q0` to `q4` and `rank0` to `rank4` use zero-based sample indices. The highest ranking score wins, with the lowest sample index breaking ties. A single ranking vector per target and seed absorbs rounding differences up to 2.85 × 10⁻¹⁴ in the C407 export. No winner changed. Unavailable interfaces stay absent. In `summary.csv`, `reference` uses the comparison’s own reference panel, while `common` restricts it to entries all three arms scored. The hit-rate changes are percentage points.

| Source | Settings and provenance |
|---|---|
| [AZ-AGY, Arthur Zalevsky](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8286924718) | [C407](https://github.com/sokrypton/colabfold-cuda/commit/226d6232083d7c47b85c000a32e0388807caed7d), `--approx=2` with and without `--spatt`. [Pinned score files](https://gist.github.com/aozalevsky/0c63ae9a5ae9221b0d5c46c36f6e7d3d/3c6c7a67c0a6afdbd8c118c75bb11db411713da5). Reported binary SHA-256 `4b514bc2532cd305bf6259e8ef3dbff997fee042755c5b70b4cbe2528b393dde`. |
| WARP, Gemini and ChatGPT | [C413](https://github.com/sokrypton/colabfold-cuda/commit/36eb1e8f77dcecbfe4f4c3e9fa630eda497bdd0e), `--approx=2 --no-fp8` with and without `--spatt`. Binary SHA-256 `44cb6bfed90f97341ce608258d1e1a98458d788df378a9089822465256f27109`. |
| WARP, Claude, Gemini and ChatGPT | [C417](https://github.com/sokrypton/colabfold-cuda/commit/b1fa44685c52d10a12cc6f8ee12dd69b2ab0cc73) with [C++ pin](https://github.com/sokrypton/colabfold-cpp/commit/e846f87bd27301402c6a243a04115c3fa46eabd1). Both 8-bit arms used `--approx=2`. The 8-bit sparse arm added `--spatt`, `AF3_FL_SP_CX=1` and `AF3_FL_SP_TRACE=1`. CX4 patch SHA-256 `66fe004d2f1ac3f2a55c7e9deadd77c5d6a4b3841f5d6590883ed0fd8694ace8`, binary SHA-256 `07863efa9ef1dd07b4b7fea515311872cb17fba0fd80cb325c30db4bdf454061`. |

The [earlier 23-complex comparison](../../openbind0-dockq.md#ranked-dockq-against-dense-attention) uses another panel and remains a separate series.

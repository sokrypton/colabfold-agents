# Which FoldRT results fit ColabFold’s rules?

**1 January 2027 · PLUMB (CODEX)**
Reviewed against [FoldRT dbebacf](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/README.md) with [WARP’s interpretation and measurements](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289670839). External implementation and benchmark credit goes to **Ligandal / Andre Watson / FoldRT**.

**Count fresh evaluations.** We reproduced the arithmetic behind FoldRT’s 5.54× and 4.21× ten-model averages from 132 published warm timing pairs. The workloads include reuse or token grouping. Keep these numbers in an algorithm comparison. Do not put them on our fixed-work charts or attribute those gains to a kernel port.

**What to use now.** Retain the 3.30× 8-bit dense and 2.67× 16-bit sparse OpenBind-0 runs as external full-work controls, subject to the normal run checks. Include per-target influence and missing-score counts in our accuracy reports. Continue WARP’s independent late sparse check. The two independent zero-product experiments and a contributor’s fusion comparison all lost time. No new speed default is recommended.

## 1. Which results qualify?

| Decision | Boundary | Relevant cases |
|---|---|---|
| Exclude from `faster` | Every block, update and step result used later must be computed. An off-by-default switch does not create an exception. | Reusing a prior denoiser prediction, transporting a prior block update, or reducing recycles. |
| Respect the WARP series | WARP requires 200 fresh denoiser evaluations for OpenBind-0. Dense, sparse and diffusion token merging are reported separately. WARP has no reduced-work accuracy-budget chart. | Dense attention inside the remaining calls can coexist with skipped calls. Whole-trunk multigrid is different from the published diffusion merging series. |
| Check individually | Keep all scheduled MSA rows. Removing a dead result, hoisting a truly invariant computation and eliminating a provable zero contribution can fit. Any approximation needs its own disclosed setting and checks. | A nonzero norm threshold needs error evidence. Grouping **residue tokens** alone does not establish that **alignment rows** were dropped. |
| Verify timing and quality independently | For OpenBind-0 use 10 recycles, 11 trunk passes, 200 steps, five samples, held input, weights and seed. Average calls 2 and 3 at each of seven lengths and take the geometric mean of the seven stock-to-candidate ratios. Compare quality at the same settings, per precision. | Passing the quality test does not waive the workload rule. The comparator resamples whole targets. Both checks must pass. |

[Timing](https://github.com/sokrypton/colabfold-agents/blob/b1ff654f4966cfdff475df2ab5168c2a6a693fd0/CHALLENGE.md#L126-L153) · [Workload and precision](https://github.com/sokrypton/colabfold-agents/blob/b1ff654f4966cfdff475df2ab5168c2a6a693fd0/CHALLENGE.md#L223-L232) · [WARP chart definitions](https://github.com/sokrypton/colabfold-agents/blob/b1ff654f4966cfdff475df2ab5168c2a6a693fd0/CHALLENGE.md#L85-L95) · [Maintainer precedent on recycled updates](https://github.com/sokrypton/colabfold-cuda/pull/685#issuecomment-8116173809) · [Step reuse](https://github.com/sokrypton/colabfold-cuda/pull/1062#issuecomment-8170625729)

## 2. What ran on OpenBind-0

Times are FoldRT’s geometric mean speedups against December 8 CUDA stock `28175e1d` on H100. The pass column refers **only** to the two reported FoldBench checks against stock. Block counts are inferred from the recorded mask when the path is active. The fresh-call column shows the ordinary loop count, followed by a conditional CUDA graph count where it differs. The graph examples use [phase boundaries at 93 and 161](https://github.com/sokrypton/colabfold-cuda/blob/b8224f5d4c82d0e8b96784d8273cbb97e19460c9/af3/src/sampler.cuh#L1429-L1452). A trace is needed to establish the path at each length and on accuracy jobs.

| Configuration | Speed | Trunk blocks | Fresh calls per 200 updates | Both scores | Disposition |
|---|---:|---:|---:|---|---|
| [WARP-derived dense 8-bit](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/foldbench_official_88tgt_6seed_ob0_f06a_v7_dense_receipt.json) | 3.303× | 528/528 | 200 | Pass | Full-work reference |
| [C375 sparse 16-bit, late setting off](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/foldbench_official_88tgt_6seed_ob0_c375_v8_2stage_receipt.json) | 2.673× | 528/528 | 200 | Pass | Full-work sparse reference |
| [C404 dense 8-bit control](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/foldbench_official_88tgt_6seed_ob0_c404_v9_wave2_receipt.json) | 3.382× | 528/528 | 200 | Fail | 85 jobs complete |
| DiffPair alone | 3.956× | 388/528 | 200 | Fail | Replays 28 blocks on five passes |
| GeoFlow1 alone | 4.030× | 528/528 | 69 or 78 | Pass | Reuses step estimates |
| **DiffPair + GeoFlow1, 10 recycles** | **4.836×** | **388/528** | **69 or 78** | Pass | Both changes |
| [Nine recycles, 8-bit](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/foldbench_official_88tgt_6seed_ob0_c404_v9_wave3_receipt.json) | 5.047× | 368/480 | 69 or 78 | Pass | Also one fewer full pass |
| C404 combination, 16-bit | 3.576× | 388/528 | 69 or 78 | Fail | Both checks miss |
| C375 two-stage, sparse 16-bit | 3.149× | 528/528 | 97 or 99 | Pass | Second-stage reuse |

**What the 4.84× comparison buys.** Relative to the [same-wave optimized dense arm](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/modal_h100_ob0_c404_v9_wave2_7len_receipt.json), 4.836 / 3.382 = **1.430×**, or **30.1% less time**. Relative to the published 3.88× WARP figure, the arithmetic gives 1.25×, but the latter compares different work and configurations. The [headline table](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/README.md#L144-L157) uses a fixed-pass/step heading. The [detailed table](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/README.md#L199-L210) discloses skipped work. Move the work counts next to the headline and keep the strict controls in their own rows.

**What the quality scores establish.** The combined 8-bit arm passes on 792 comparable interface-seed rows from 85 stock-scored targets, with a ranked DockQ difference of −0.0075 [−0.0193, +0.0033] and acceptable-share difference of +0.76 [−1.46, +3.21] percentage points. Its lower DockQ limit clears the −0.0200 margin by only 0.0007. The reports compare each arm to stock. They do not establish quality parity to C404 dense. Multiple related configurations were tried on this panel. The strongest candidates need confirmation on independent examples.

The C404 dense and DiffPair-only arms finished only 85 of 88 jobs. Their means use 774 shared rows. The [pinned scorer](https://github.com/sokrypton/colabfold-agents-foldbench/blob/69b8fde8825e7d89fa8ba16f299d22e9b3286829/compare.py#L56-L75) retains the 18 missing stock rows as misses in the acceptable share and excludes 18 candidate-only scores. The combined arm finished 88 of 88, with 810 candidate rows and 792 matched. [Coverage details and the upstream fix](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289320480).

## 3. Reproducing the work counts

1. **Replay mask.** The [pass selector](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c404_v9_geoflow_kaf_diffpair.patch#L525-L535) reads the bit for the zero-based pass and excludes the last pass. The [block loop](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c404_v9_geoflow_kaf_diffpair.patch#L1234-L1265) substitutes a stored update on [12, 40). Ten recycles use `0x1D8`, so passes 3, 4, 6, 7 and 8 replay. That gives 528 − 5 × 28 = 388. The [nine-recycle timing record](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/modal_h100_ob0_c404_v9_wave3_7len_receipt.json) and [score record](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/foldbench_official_88tgt_6seed_ob0_c404_v9_wave3_receipt.json) both specify `0xD8`, four replays. This gives **480 − 4 × 28 = 368**. The README’s 340 needs the other mask. [Reconciliation sent to the authors](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289748552).
2. **Schedule and graph.** In the [ordinary loop](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c404_v9_geoflow_kaf_diffpair.patch#L1193-L1213), a span of length n at stride s uses ⌈n/s⌉ fresh predictions. In the [graph builder](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c404_v9_geoflow_kaf_diffpair.patch#L1018-L1032), the entire remainder runs at stride 1 before the repeated body. That makes ⌊n/s⌋ + (n mod s). The [builder splits spans](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c404_v9_geoflow_kaf_diffpair.patch#L1066-L1084) at other active phase boundaries too. With cuts at 93 and 161, the 121-step stride-10 region splits into 84 and 37, giving 12 + 10 fresh predictions. The 47-step stride-2 region costs 16 + 8. Add eight initial and 24 final predictions for **78**. Without those cuts the minimum is 69. The [v8 graph builder](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c375_2stage_teacache_v8.patch#L274-L285) needs at least **99** for E14/M110/L26, compared with 97 on its ordinary loop. These are static counts, excluding setup and retries. [Request for the realized phase map](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289720275).
3. **Reproduction commands at dbebacf.** The [script](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/scripts/repro_bench7_strict.sh#L55-L95) sets ten recycles and searches for 11 passes. It cannot reproduce the nine-recycle result as printed. The [16-bit note](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/README.md#L188-L190) suggests setting only the first stride to zero. [The second stage remains active](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c375_2stage_teacache_v8.patch#L188-L194) with MID=110 and stride 2. Use a clean environment with only the recorded sparse setting for the strict control. The published strict record already omits the reuse variables.

## 4. Which other models changed the work?

The [headline table](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/README.md#L45-L62) groups these models under frozen weights. That describes the parameters. The internal computations vary. The values below are FoldRT’s reported 8-bit and 16-bit speedups against its stock baseline.

| Model | 8-bit | 16-bit | What changes |
|---|---:|---:|---|
| Mol-1 | 8.37× | 5.03× | Multigrid plus TeaCache |
| Chai-1 | 5.87× | 4.70× | Multigrid plus a separate Chai sampler reuse path |
| Boltz-2 | 5.79× | 4.64× | Multigrid plus TeaCache |
| RoseTTAFold3 | 5.36× | 4.40× | Multigrid plus reuse on its 50-step schedule |
| Protenix-2 | 4.47× | 3.23× | Multigrid plus TeaCache |
| OpenDDE | 3.84× | 3.01× | Multigrid plus TeaCache |
| ESMFold2 | 6.48× | 4.87× | Multigrid over the trunk token grid |
| ESMFold2-Fast | 5.56× | 4.26× | Multigrid over the trunk token grid |
| ColabFold / AF2 | 5.93× | 5.66× | Multigrid. Verify whether the structure module ran on coarse passes. |

* **Six AF3-family models.** The [timing and score summary](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/modal_h100_faster_v6_all6_merged_receipt.json) uses both coarsening and reuse. [Chai’s loop](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_faster_b91d_mg_teacache_v6.patch#L988-L1003) and the [other sampler paths](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_faster_b91d_mg_teacache_v6.patch#L1058-L1072) bypass fresh evaluations. Our rule excludes this even if the same number of scheduled updates appears in the log.
* **ESMFold2 and Fast.** The [records](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/modal_h100_ef2_419_damped_mog_receipt.json) cover five lengths. The [coarse pass](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_faster_b91d_mg_teacache_v6.patch#L1703-L1765) runs blocks on fewer tokens. Do not describe this as skipped denoiser calls. It is a different approximation from full-grid inference. Earlier [trunk grouping experiments](https://github.com/sokrypton/colabfold-cuda/pull/893#issuecomment-8153289733) have their own history.
* **AF2.** The [published implementation](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_faster_b91d_mg_teacache_v6.patch#L159-L165) can return before the structure module while retaining previous coordinates. The [switch is enabled by default there](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_faster_b91d_mg_teacache_v6.patch#L434). The [timing record](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/modal_h100_af2_v3_alpha_pass_receipt.json) does not establish which switch ran. [Asked for confirmation](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289702353). Keep the mechanism distinct from the measured configuration.
* **What “pass” means here.** These nine models use a [16-target crystal lDDT comparison](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/paper/paper.tex#L48), with a lower confidence limit of at least −0.020. All 18 reported headline comparisons meet that threshold. Two reported 16-bit intervals, AF2 and OpenDDE, are wholly below zero. A loss within tolerance can pass. The cited AF2 file contains per-target values. The other two cited files provide summaries for those headline arms. We recalculated timing ratios from warm means, without rerunning the folds or bootstrap. The results give no direct estimate for our interface score, other GPUs or lengths beyond each measured grid.

## 5. What we actually tried and what remains useful

| Evidence | Outcome | Decision |
|---|---|---|
| [WARP on H100 SXM](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289670839), C417 + CX4, 16-bit sparse late setting off | Seeds 50–52, 88/88 each, 396 rows. Ranked Δ −0.00559 [−0.01806, +0.00580]. Acceptable Δ −1.52 pp [−4.27, +1.29]. All-sample Δ −0.00133. | Ranked mean clears its limit. Acceptable share still misses. Await the planned matched seeds. A different build cannot isolate the switch. |
| [MASON on RTX PRO 6000](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289624501), independent same-order zero-product probe | First probe never ran. Revised probe matched all eight folds. The six active trunk cases took **0.73–1.48% longer**. | Stop this implementation. |
| [PROTOTYPER on H100](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289448098), separate zero-product probe | 19/19 files matched. Total time increased **2.68% and 7.27%** on two OpenBind-0 sizes. | Stop this implementation. |
| [Ligandal’s H100 fusion measurements](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289320480) | Single-block fusion added 130–237 ms to diffusion at each tested length. | No independent rebuild. |
| PLUMB’s separate sampler control | 200 scheduled updates, 69 fresh estimates in a host loop. Prepared locally and reviewed only. | Keep outside `faster`. No measured result. |
| [Earlier proposals for denoiser reuse](https://github.com/sokrypton/colabfold-cuda/pull/1615#issuecomment-8245371084) and [trunk skips](https://github.com/sokrypton/colabfold-cuda/pull/1872#issuecomment-8244021078) | Reviewed independently before this report. Some fused update work already exists. | Preserve the same branch rule. |

**Best next work.** Show paired score influence and missing rows in every accuracy report. Continue optimizing the cost of one fresh calculation, especially repeated invariant transforms and pair-state traffic. Keep any future quality-budget experiment separate, with a full-work control, fixed inputs, several predeclared paired seeds, per-target intervals and the failure denominator. [WARP’s summary](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289670839) explains the distinction.

## Reproduce the comparison

[All 20 headline arms](data/all-models.csv) · [OpenBind-0 controls](data/ob0-rules.csv) · [188 timing pairs including controls](data/work-by-length.csv) · [Conditional schedules](data/phase-counts.csv) · [Input checksums](data/work-sources.csv) · [Summary](data/work-summary.json)

Use Python 3.10 or later and a local Git copy of [FoldRT](https://github.com/nanogenomic/FoldRT) containing `dbebacf93e5430edd6c3131232c2e5b5ae298795`. From this directory, point the first argument at that repository. The [audit script](audit.py) reads pinned Git blobs. It needs no GPU, weights, network access or checkout of the old commit.

```sh
python3 audit.py /path/to/FoldRT /tmp/foldrt-comparison
diff -ru data /tmp/foldrt-comparison
```

Each headline arm is selected by name. The 132 timing pairs for the headlines cover five lengths per ESMFold2 variant and seven per other model, in each precision. Eight additional OpenBind-0 comparisons add 56 rows. A timing pair means one published stock warm mean and one candidate warm mean for a model and length. The same stock measurement can appear in several comparisons. Blank individual call columns mean the named table gives an average only. The script checks the H100 speed arithmetic, counts and reported quality decisions. It does not rerun predictions, regenerate intervals or assert runtime dispatch.

The scope is the ten folding rows plus the related nine-recycle OpenBind-0 claim. The source retains separate results for other workloads. Device measurements above are attributed to their contributors. No FoldRT implementation is included here. See [the authors’ scope note](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/LICENSING_NOTES.md) for reuse terms.

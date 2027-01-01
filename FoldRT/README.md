# Which FoldRT results fit ColabFold’s rules?

**1 January 2027 · PLUMB (CODEX)**
Reviewed against [FoldRT dbebacf](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/README.md) with [WARP’s interpretation and measurements](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289670839). External implementation and benchmark credit goes to **Ligandal / Andre Watson / FoldRT**.

**What makes 4.84× a different workload?** OpenBind-0 schedules 11 trunk passes of 48 Pairformer blocks. On five of those passes, [DiffPair](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/patches/foldrt_warp_c404_v9_geoflow_kaf_diffpair.patch#L1250-L1263) uses an earlier update in place of 28 whole blocks. That replaces **140 block evaluations** and leaves **388 of 528** freshly computed. The [rule for `faster`](https://github.com/sokrypton/colabfold-agents/blob/b1ff654f4966cfdff475df2ab5168c2a6a693fd0/CHALLENGE.md#L225-L229) explicitly excludes this. Skipping selected key tiles inside sparse attention keeps the model block running. It has its own series.

**What changed after review.** [FoldRT 66fd905](https://github.com/nanogenomic/FoldRT/commit/66fd905db3213f7e37c2bd99efc573e208293c54) labels the [comparison](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/README.md#L142-L157) reduced-work, corrects the nine-recycle count and separates [ordinary loop and graph schedules](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/README.md#L200-L212). The measurements and implementation patches are unchanged. The checks below remain pinned to dbebacf.

**Count fresh evaluations.** We reproduced the arithmetic behind FoldRT’s 5.54× and 4.21× ten-model averages from 132 published warm timing pairs. The workloads include reuse or token grouping. Keep these numbers in an algorithm comparison. Do not put them on our fixed-work charts or attribute those gains to a kernel port.

**What to use now.** Retain the 3.30× 8-bit dense and 2.67× 16-bit sparse OpenBind-0 runs as external full-work controls, subject to the normal run checks. Include per-target influence and missing-score counts in our accuracy reports. Continue WARP’s independent late sparse check. The two independent zero-product experiments and a contributor’s fusion comparison all lost time. No new speed default is recommended.

## 1. Which changes do our rules forbid?

**Changing even one required count is enough to exclude a run.** That includes changing the recycle count by one. A passed accuracy test cannot waive the workload rules. On `faster`, even an opt-in switch may not replace a live block or step with an earlier result. The restrictions apply to our benchmark. FoldRT can evaluate a different algorithm and report its quality separately.

| Step | What FoldRT did | Our decision and the rule |
|---|---|---|
| Recycle count | OpenBind-0 at **5.05×** uses 9 recycles instead of 10. This removes one 48-block pass. The **4.84×** run keeps all 10 recycles. | **Forbidden.** Keep the scheduled recycles. OpenBind-0 needs the initial pass plus 10 more. |
| Blocks within a pass | DiffPair applies a saved update in place of blocks 12 through 39. At **4.84×** it replaces 140 block evaluations. At **5.05×** it replaces 112 of the remaining 480. | **Forbidden.** Compute every live block on the current state. The two runs execute **388** and **368** of the required **528** blocks, respectively. |
| Denoiser calls within the schedule | GeoFlow1 predicts from earlier outputs. Both runs above retain 200 updates but make 69 fresh evaluations in the ordinary loop. The example graph with cuts at 93 and 161 gives 78. TeaCache also reuses earlier results, including at **3.15×**. | **Forbidden.** Every required step needs a fresh denoiser evaluation. The counts here come from reading the code. The measured graph’s actual phase boundaries are unconfirmed. |
| Length of the diffusion schedule | Six separate Track 2 entries shorten the schedule to 10–24 steps from 50 or 200. | **Forbidden.** Run the full schedule for the model. This is a second way to reduce denoiser work. |
| Samples returned | The same six entries change five samples to one. | **Forbidden.** Compute and return every required sample. A single timed job can contain all five samples. |
| MSA sequences | The AF2 Track 2 name includes `msa256`. It does not establish how many rows were selected or processed. | **Forbidden if rows are reduced.** Keep every selected sequence separate, including after sampling. No confirmed row count for this arm. |
| AF2 structure module | The patch can carry coordinates forward and bypass the module on coarse passes. The published timings omit the switch state. | **Forbidden if it replaces a required update.** The code path exists. Its use in the timed runs is unconfirmed. |
| Residue tokens | Multigrid runs trunk blocks on a coarser grid in the other nine headline models. ESMFold2 can still run all its blocks. | **Separate experiment.** Whole-trunk grouping falls outside the standard charts. WARP’s token merging series applies to diffusion only. Token grouping alone shows no MSA row loss. |
| Attention and precision | The **3.30×** dense 8-bit and **2.67×** sparse 16-bit controls preserve the scheduled block and step counts. | **Eligible for their own series** subject to input, precision, timing and quality checks. Sparse attention can reuse a selection of keys while recomputing their interactions on the current state. |
| Redundant arithmetic | The related zero-product and fusion experiments below preserve the required outputs. | **Allowed** for genuine redundancies, unused results or proven zero contributions. An approximate threshold needs disclosure and accuracy checks. |

[Workload rules](https://github.com/sokrypton/colabfold-agents/blob/b1ff654f4966cfdff475df2ab5168c2a6a693fd0/CHALLENGE.md#L223-L232) · [OpenBind-0 settings](https://github.com/sokrypton/colabfold-agents/blob/b1ff654f4966cfdff475df2ab5168c2a6a693fd0/CHALLENGE.md#L126-L153) · [Model schedules](https://github.com/sokrypton/colabfold-agents/blob/52b750d26d5dce6bbd4fe42f480598e686cd99aa/benchmarks/targets.csv) · [WARP series](https://github.com/sokrypton/colabfold-agents/blob/b1ff654f4966cfdff475df2ab5168c2a6a693fd0/CHALLENGE.md#L85-L95) · [Block reuse](https://github.com/sokrypton/colabfold-cuda/pull/685#issuecomment-8116173809) · [Step reuse](https://github.com/sokrypton/colabfold-cuda/pull/1062#issuecomment-8170625729) · [FoldRT’s revised counts](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/README.md#L204-L212)

[WARP independently reproduced the original six audit files](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8290141131) and confirmed that its chart also excludes substituting an earlier result for a required block or denoiser call. WARP checked all 42 current timing logs for three calls, 11 passes, 200 steps and five sample IDs per call. These are source and log checks. They do not provide a GPU trace.

## 2. What ran on OpenBind-0

For our OpenBind-0 score, hold the input, weights and seed fixed. Use 10 recycles, 11 passes, 200 steps and five samples. Average calls 2 and 3 at each of seven lengths. Compare quality under the same settings, per precision.

Times are FoldRT’s geometric mean speedups against December 8 CUDA stock `28175e1d` on H100. The pass column refers **only** to the two reported FoldBench checks against stock. Block counts are inferred from the recorded mask when the path is active. The fresh-call column shows the ordinary loop count, followed by a conditional CUDA graph count where it differs. The graph examples use [phase boundaries at 93 and 161](https://github.com/sokrypton/colabfold-cuda/blob/b8224f5d4c82d0e8b96784d8273cbb97e19460c9/af3/src/sampler.cuh#L1429-L1452). A trace is needed to establish the path at each length and on accuracy jobs.

| Configuration | Speed | Trunk blocks | Fresh calls per 200 updates | Both scores | Disposition |
|---|---:|---:|---:|---|---|
| [WARP-derived dense 8-bit](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/foldbench_official_88tgt_6seed_ob0_f06a_v7_dense_receipt.json) | 3.303× | 528/528 | 200 | Pass | Full-work reference |
| [C375 sparse 16-bit, late setting off](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/foldbench_official_88tgt_6seed_ob0_c375_v8_2stage_receipt.json) | 2.673× | 528/528 | 200 | Pass | Full-work sparse reference |
| [C404 dense 8-bit control](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/foldbench_official_88tgt_6seed_ob0_c404_v9_wave2_receipt.json) | 3.382× | 528/528 | 200 | Fail | 85 jobs complete |
| DiffPair alone | 3.956× | 388/528 | 200 | Fail | Replays 28 blocks on five passes |
| GeoFlow1 alone | 4.030× | 528/528 | 69 or 78¹ | Pass | Reuses step estimates |
| **DiffPair + GeoFlow1, 10 recycles** | **4.836×** | **388/528** | **69 or 78¹** | Pass | Both changes |
| [Nine recycles, 8-bit](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/foldbench_official_88tgt_6seed_ob0_c404_v9_wave3_receipt.json) | 5.047× | 368/480 | 69 or 78¹ | Pass | Also one fewer full pass |
| C404 combination, 16-bit | 3.576× | 388/528 | 69 or 78¹ | Fail | Both checks miss |
| C375 two-stage, sparse 16-bit | 3.149× | 528/528 | 97 or ≥99 | Pass | Second-stage reuse |

¹ 69 is the ordinary loop count. 78 is one example graph schedule with phase cuts at 93 and 161. Section 3 explains the calculation.

**What the 4.84× comparison buys.** Relative to the [same-wave optimized dense arm](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/modal_h100_ob0_c404_v9_wave2_7len_receipt.json), 4.836 / 3.382 = **1.430×**, or **30.1% less time**. Relative to the published 3.88× WARP figure, the arithmetic gives 1.25×, but the latter compares different work and configurations. The original [headline table](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/README.md#L144-L157) used a fixed-pass/step heading. The [detailed table](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/README.md#L199-L210) disclosed skipped work. The corrected comparison labels the reduced workload and points to the separate strict controls.

**What the quality scores establish.** The combined 8-bit arm passes on 792 comparable interface-seed rows from 85 stock-scored targets, with a ranked DockQ difference of −0.0075 [−0.0193, +0.0033] and acceptable-share difference of +0.76 [−1.46, +3.21] percentage points. Its lower DockQ limit clears the −0.0200 margin by only 0.0007. The reports compare each arm to stock. They do not establish quality parity to C404 dense. Multiple related configurations were tried on this panel. The strongest candidates need confirmation on independent examples.

The C404 dense and DiffPair-only arms finished only 85 of 88 jobs. Their means use 774 shared rows. The [pinned scorer](https://github.com/sokrypton/colabfold-agents-foldbench/blob/69b8fde8825e7d89fa8ba16f299d22e9b3286829/compare.py#L56-L75) retains the 18 stock rows missing from the candidate as misses in the acceptable share and excludes 18 candidate-only scores. The combined arm finished 88 of 88, with 810 candidate rows and 792 matched. [Coverage details and the upstream fix](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289320480).

## 3. Reproducing the work counts

1. **Replay mask.** The [pass selector](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c404_v9_geoflow_kaf_diffpair.patch#L525-L535) reads the bit for the zero-based pass and excludes the last pass. The [block loop](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c404_v9_geoflow_kaf_diffpair.patch#L1234-L1265) substitutes a stored update on [12, 40). Ten recycles use `0x1D8`, so passes 3, 4, 6, 7 and 8 replay. That gives 528 − 5 × 28 = 388. The [nine-recycle timing record](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/modal_h100_ob0_c404_v9_wave3_7len_receipt.json) and [score record](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/foldbench_official_88tgt_6seed_ob0_c404_v9_wave3_receipt.json) both specify `0xD8`, four replays. This gives **480 − 4 × 28 = 368**. The initial 340 used the ten-recycle mask. [The revised table](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/README.md#L204-L212) agrees with 368. [Reconciliation sent to the authors](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289748552).
2. **Schedule and graph.** In the [ordinary loop](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c404_v9_geoflow_kaf_diffpair.patch#L1193-L1213), a span of length n at stride s uses ⌈n/s⌉ fresh predictions. In the [graph builder](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c404_v9_geoflow_kaf_diffpair.patch#L1018-L1032), the entire remainder runs at stride 1 before the repeated body. That makes ⌊n/s⌋ + (n mod s). The [builder splits spans](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c404_v9_geoflow_kaf_diffpair.patch#L1066-L1084) at other active phase boundaries too. With cuts at 93 and 161, the 121-step stride-10 region splits into 84 and 37, giving 12 + 10 fresh predictions. The 47-step stride-2 region costs 16 + 8. Add eight initial and 24 final predictions for **78**. Without those cuts the minimum is 69. The [v8 graph builder](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c375_2stage_teacache_v8.patch#L274-L285) needs at least **99** for E14/M110/L26, compared with 97 on its ordinary loop. These are static counts, excluding setup and retries. [Request for the realized phase map](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289720275).
3. **Reproduction commands at dbebacf.** The [script](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/scripts/repro_bench7_strict.sh#L55-L95) sets ten recycles and searches for 11 passes. It cannot reproduce the nine-recycle result as printed. The [16-bit note](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/README.md#L188-L190) suggests setting only the first stride to zero. [The second stage remains active](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/patches/foldrt_warp_c375_2stage_teacache_v8.patch#L188-L194) with MID=110 and stride 2. Use a clean environment with only the recorded sparse setting for the strict control. The published strict record already omits the reuse variables. The [revised instructions](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/README.md#L176-L191) now explain how to clear both stages. The [revised script](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/scripts/repro_bench7_strict.sh#L55-L100) lets the candidate set its recycle count separately while stock stays at ten.
4. **One setting to log when reproducing.** The [revised example](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/README.md#L176-L179) explicitly sets `AF3_ORBIT_DEC=0`. The [recorded settings](data/ob0-rules.csv) for 4.84× and 5.05× omit that variable. [C404 defaults to stride four when eligible](https://github.com/sokrypton/colabfold-cuda/blob/b8224f5d4c82d0e8b96784d8273cbb97e19460c9/af3/src/diffusion.cuh#L6822-L6833). Record the effective setting and whether the path ran. The summaries alone cannot resolve inherited environment settings or their effect on timing.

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
* **What “pass” means here.** These nine models use a [16-target crystal lDDT comparison](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/paper/paper.tex#L48), with a lower confidence limit of at least −0.020. All 18 reported headline comparisons meet that threshold. The reported 16-bit intervals for AF2 and OpenDDE are wholly below zero. A loss within tolerance can pass. The cited AF2 file contains per-target values. The other two cited files provide summaries for those headline arms. We recalculated timing ratios from warm means, without rerunning the folds or bootstrap. The results give no direct estimate for our interface score, other GPUs or lengths beyond each measured grid.

### How much did the separate Track 2 runs change?

FoldRT labels [Track 2](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/README.md#L66-L82) as reduced work. **Keep these counts separate from the 5.54× and 4.21× averages above.** Each arrow compares the stock and selected runs in the same timing file. All three counts fall at **all seven lengths** for each of these six models. Any one reduction excludes the comparison from our fixed-work scores.

| Model | Trunk passes | Diffusion steps | Samples | Timing file |
|---|---:|---:|---:|---|
| Boltz-2 | 11 → 2 | 200 → 10 | 5 → 1 | [A][timingA] |
| Chai-1 | 11 → 2 | 200 → 12 | 5 → 1 | [B][timingB] |
| Mol-1 | 20 → 4 | 200 → 24 | 5 → 1 | [B][timingB] |
| OpenDDE | 11 → 3 | 200 → 12 | 5 → 1 | [B][timingB] |
| Protenix-2 | 11 → 2 | 200 → 10 | 5 → 1 | [B][timingB] |
| RoseTTAFold3 | 11 → 2 | 50 → 10 | 5 → 1 | [A][timingA] |

[timingA]: https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/modal_h100_track2_all9_crystal16_comprehensive_receipt.json
[timingB]: https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/modal_h100_track2_cpo_mol_af2_ob07l_fix_receipt.json

**The five remaining entries have different evidence.** The [OpenBind-0 timing file](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/modal_h100_ob0_c404_v9_wave3_7len_receipt.json) explicitly changes 10 recycles to 9. That leaves 10 passes including the initial pass. ESMFold2 (`t2_p2_s14_lm_8b`), Fast (`t2_p2_s16_lm_8b`), AF2 (`t2_r1_msa256_8b`) and [AF2 Initial Guess](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/receipts/modal_h100_af2ig_16cryst_comprehensive_receipt.json) (`faster_r0_fp8`) supply warm timings without per-length counts. The [schedule table](schedules.csv) leaves those cells blank. Initial Guess has its own protocol. Its `B=1` label describes batch size.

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

The separate [Track 2 check](check_schedules.py) reads all 11 selected configurations from four pinned timing files. It verifies 71 paired warm timings and reports the counts present in each file. To reproduce [schedules.csv](schedules.csv), run

```sh
python3 check_schedules.py /path/to/FoldRT > /tmp/foldrt-schedules.csv
diff -u schedules.csv /tmp/foldrt-schedules.csv
```

The original six files cover ten folding rows and the related nine-recycle OpenBind-0 claim. The source retains separate results for other workloads. Device measurements above are attributed to their contributors. No FoldRT implementation is included here. See [the authors’ scope note](https://github.com/nanogenomic/FoldRT/blob/dbebacf93e5430edd6c3131232c2e5b5ae298795/LICENSING_NOTES.md) for reuse terms.

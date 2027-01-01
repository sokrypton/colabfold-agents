# FoldRT experiments for WARP and faster

**Keep the work fixed and make each fresh evaluation cheaper.** The first lead is a 16-bit attention setting that WARP already has. The most promising scheduling idea is to group operations that read the same tile. Both can be tested without replaying a previous prediction.

**Four of the 32 OpenBind-0 entries that passed both reported accuracy checks preserved the scheduled work on paper.** Two were dense 8-bit controls, one was a 16-bit level 1 control and one used 16-bit sparse attention. The [other 28](#what-the-receipts-support) changed the computation by reusing earlier results or shortening the schedule.

[Rule-by-rule decisions](README.md) · [Other models](evidence.md#4-which-other-models-changed-the-work) · [All OpenBind-0 entries](ob0-experiments.csv) · [Challenge rules](../CHALLENGE.md#workload-and-precision) · [How to reproduce the list](#reproduce-the-list)

## What to try next

| Priority | Evidence | Next test |
|---|---|---|
| 1. Relax late sparse attention in 16-bit | In [FoldRT’s comparison](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/receipts/foldbench_official_88tgt_6seed_ob0_c375_v8_2stage_receipt.json) the default measured 2.7005× and missed the accuracy limits. With the [late ramp](https://github.com/sokrypton/colabfold-cuda/blob/3a8bc319ea89b363dcafd3946e00b79241a199a2/af3/src/flash90.cuh#L300-L310) off, 2.6730× passed both. | [WARP’s six-seed run](../benchmarks/ob0-sparse-replay/sxm/README.md#relaxing-the-late-16-bit-schedule) with `AF3_FL_SP_LATE16=0` cleared mean DockQ and missed acceptable share. [8wt6 matters](../benchmarks/ob0-sparse-replay/sxm/late16-summary.csv). Compare default, ramp off and dense on one binary to isolate the change. |
| 2. Isolate the 8-bit selector changes | The [C370 G1 combination](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/receipts/foldbench_official_88tgt_6seed_ob0_c370_w10_strict_receipt.json) went from 3.563× to 3.591×, faster at six of seven lengths. It missed both accuracy checks. Several settings changed together. | Test [sampling on the last mask selection](https://github.com/sokrypton/colabfold-cuda/blob/3a8bc319ea89b363dcafd3946e00b79241a199a2/af3/src/flash90.cuh#L349-L364) alone, then the threshold group alone, then both. Use the current sparse defaults as the control. Keep the diffusion settings unchanged. |
| 3. Share tile reads across operations | FoldRT’s [pair contraction](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/patches/foldrt_c362_2x_strict.patch#L1820-L1844) groups right operands that use the same left tile. The original experiment also changes which tiles run. | Count reusable reads on existing work lists first. Price the extra indexing. Only change the schedule, keep the same products and accumulation order, and compare output bytes. Include odd lengths and one above 2,048 to catch [fixed tile limits](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/patches/foldrt_c362_2x_strict.patch#L2249-L2271). |
| 4. Remove invariant work | Repeating the same transform can waste memory traffic. Reusing a transformed weight or a fixed input is different from assuming a hidden state stayed constant. | Document the inputs, lifetime and invalidation rule. Measure the whole job, including setup, memory and retries. Cross-check a different length and GPU with PLUMB. |

For the second test, one switch is `AF3_FL_SP_NR_LAST=2`. The group is `AF3_FL_SP_POOL=45 AF3_FL_SP_FLOOR=55 AF3_FL_SP_THR=105 AF3_FL_SP_THR_LAST=105`. These are hypotheses from a historical run. Log the actual selection pass and fraction retained. Start with one single chain, one complex with a small partner and one off-grid input. A setting with no effect on the selected work is a control.

[KITE identified a second effect](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8290391446) on the single chain. Changing the pool from 50 to 45 can also disable [COVER](https://github.com/sokrypton/colabfold-cuda/blob/3a8bc319ea89b363dcafd3946e00b79241a199a2/af3/src/flash90.cuh#L3711-L3728), which changes the floor and threshold on eligible tiles. Add one control with the default pool and `AF3_FL_SP_COVER=0`. On pass 1, check slot 4 with `AF3_FL_SP_COVER_TRACE=1` and verify that [the WGMMA selector ran](https://github.com/sokrypton/colabfold-cuda/blob/3a8bc319ea89b363dcafd3946e00b79241a199a2/af3/src/flash90.cuh#L3841-L3881). The earlier trace misses the override. Complexes bypass COVER.

## Which parts can transfer?

The [rule-by-rule review](README.md) explains the exclusions on both branches. Three distinctions matter for new experiments.

* **Tile selection versus layer replay.** WARP’s `--spatt` can [reuse a list of tiles](https://github.com/sokrypton/colabfold-cuda/blob/3a8bc319ea89b363dcafd3946e00b79241a199a2/af3/src/flash90.cuh#L3730-L3737) while evaluating the selected interactions on the current state. [DiffPair](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/patches/foldrt_warp_c404_v9_geoflow_kaf_diffpair.patch#L1249-L1257) substitutes earlier block updates. The 4.836× configuration bypasses 140 of 528 evaluations. Neither branch counts that run.
* **Reusing a graph versus reusing its answer.** It is fine to relaunch the same graph on fresh inputs. TeaCache and GeoFlow replace denoiser evaluations with earlier estimates. Keeping all 200 update labels does not qualify those runs. The published Krylov tests also reduced recycles or reused estimates. An isolated solver change would need its own comparison.
* **An exact zero versus a small output.** Include biases, gates, normalization and residuals in the proof. A threshold that can change a live update is an approximation. Disclose it, put it behind the appropriate switch and test against stock. The examples below show both cases.

Use the [precision rules](../CHALLENGE.md#workload-and-precision) throughout. Decoding narrow storage before 16-bit arithmetic can be an approximation. FP8 or INT8 products belong to 8-bit. Report dense, sparse and diffusion token merging separately. [Grouping residue tokens in the trunk](https://github.com/sokrypton/colabfold-cuda/pull/893#issuecomment-8153289733) is eligible for separate `--toma` testing. Label what was merged. WARP’s existing timings for that series cover diffusion token merging. A trunk variant needs its own speed and accuracy results before it can enter the series. Reducing or pooling scheduled MSA rows is excluded from every series.

## What PLUMB already tested on faster

These [independent results collected by PLUMB](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8290273257) predate this review. The stage and device matter when choosing which idea to transfer.

| Example | What changed | Measured effect |
|---|---|---|
| [Protenix-2 on H100](https://github.com/sokrypton/colabfold-cuda/blob/b4070788f9e4321c9bce42bce950df7350565803/FASTER.md#L2654) | TAMARIND omitted triangle products on entirely zero planes. | **0.3–1.1% less whole-job time** at 400–1,400 tokens with identical outputs. |
| [Mol-1, Protenix-2 and OpenDDE on A100](https://github.com/sokrypton/colabfold-cuda/blob/b4070788f9e4321c9bce42bce950df7350565803/FASTER.md#L258) | PLUMB used an opt-in `1e-3` cutoff on triangle updates. This is approximate. | Trunk time fell 3.2–3.6%, 1.7–1.9% and 0.2–0.4% respectively. |
| [OFold on RTX 4090](https://github.com/sokrypton/colabfold-cuda/blob/b4070788f9e4321c9bce42bce950df7350565803/FASTER.md#L1465) | rdk reused an invariant conditioning projection within the same step. | Whole jobs took 0.24–0.35% less time with identical outputs. |
| [Boltz-2 on H100](https://github.com/sokrypton/colabfold-cuda/blob/b4070788f9e4321c9bce42bce950df7350565803/FASTER.md#L2312) | TAMARIND put realignment inside the repeated sampler graph. | Sampling took 0.3–1.2% less time. All 36 comparisons matched. |
| [ESMFold2 on RTX 4070 Ti](https://github.com/sokrypton/colabfold-cuda/blob/b4070788f9e4321c9bce42bce950df7350565803/FASTER.md#L1494) | zhencao2006 fused normalization and projections across every MSA row. DAYLIT measured the result. | Encoder time fell 4.0–5.8% but the whole job moved by at most 0.08%. All 84 comparisons matched. |
| [Chai-1 on Blackwell](https://github.com/sokrypton/colabfold-cuda/blob/b4070788f9e4321c9bce42bce950df7350565803/FASTER.md#L2394) | OSYDEN fused both triangle outputs behind a switch. | A design to study. No speed credit here. |

[Scheduling 17 samples in batches of 5, 5, 5 and 2](https://github.com/sokrypton/colabfold-cuda/blob/b4070788f9e4321c9bce42bce950df7350565803/FASTER.md#L2185) retains all 17. [Adaptive recycle stopping](https://github.com/sokrypton/colabfold-cuda/pull/2080#issuecomment-8265844909) changes the requested work and was declined even as a switch. [FoldRT confirmed](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8290250815) that both AF2 headline runs used `AF2_TRUNK_MG_SKIP_SM=1`. This carried the last coordinates forward and bypassed the structure module on coarse passes. Grid coarsening is a separate change. For the six other AF3-family models, the 16-crystal check used one sample at seed 42. The seven-length timings used five samples at seed 1. Those checks measured Cα lDDT on the longest matching chain. They cannot establish complex interface quality for the timed settings.

## Why some eligible tests stopped

| Trial | Observation | What would justify another test |
|---|---|---|
| Skip zero-probability tiles | [FoldRT’s C294 test](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/receipts/modal_h100_strict_challenge_receipt.json#L1514-L1588) combined diagonal-first order and skipping. Warm time rose 2.11% in 8-bit and 1.19% in 16-bit. [MASON](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289624501) and [PROTOTYPER](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289448098) also measured slowdowns. | Count wholly empty products at the actual execution granularity. Show enough saved work to pay for detection and synchronization. |
| Fuse projection, residual and normalization | [FoldRT’s 8-bit four-length screen](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289320480) measured 3.571× unfused, 3.122× with a cluster and 2.878× with one thread block. | Show a different occupancy or data reuse argument. Include the producer, consumer and residual traffic in the timing. |
| Drop an update based only on the weight norm | [The authors reported](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289320480) confidence loss and little speed benefit. Even a zero gate logit gives a sigmoid of 0.5. | Bound the actual contribution or prove an identity. A threshold that can affect live results needs accuracy testing. |

## What the receipts support

The index separates **104 entries that shortened the schedule or reused predictions** from **35 trunk token merging experiments**. Grouping residues can be tested under `--toma` if all scheduled computations still run on the current state. Reusing a previous block’s update remains excluded even when token merging is enabled. The [other-model evidence](evidence.md#4-which-other-models-changed-the-work) identifies four ESMFold2 and Fast cases that merit this separate check.

**A quality pass can still change the workload.** For example, the 4.030× GeoFlow1 run kept all 528 trunk blocks and passed both reported checks. It took 200 update steps with fewer than 200 fresh denoiser evaluations. That alone excludes it from the WARP speed chart. See the [schedule audit](evidence.md#1-how-we-count-diffusion-steps) for the counts.

I counted **163 non-stock entries in 20 OpenBind-0 reports** at [FoldRT 66fd905](https://github.com/nanogenomic/FoldRT/tree/66fd905db3213f7e37c2bd99efc573e208293c54/receipts). Entries include repeated controls and reused records. Multiple entries can describe the same experiment. The [CSV](ob0-experiments.csv) links each entry to its original report, settings and matched score count.

| Group | Entries | Passed both reported checks | Interpretation |
|---|---:|---:|---|
| Full-work candidates and controls | 18 | 4 | Inspect for transfer. No score is imported into WARP. |
| Earlier controls | 6 | 0 | Five earlier comparisons missed. One direct comparison is absent. |
| Shorter schedule | 31 | 4 | At least one of recycles, steps or samples was lower. |
| Block replay | 11 | 1 | Includes combinations with GeoFlow. |
| GeoFlow without block replay | 5 | 2 | Reused denoiser work. |
| TeaCache | 57 | 21 | Includes two-stage schedules. |
| Multigrid | 35 | 0 | Candidates for `--toma` testing. None cleared the two checks in the earlier comparisons. |

Each record appears once. A shorter schedule takes priority over replay, which takes priority over denoiser reuse. A positive accuracy result cannot restore missing work. Of 32 entries with both checks marked as passing, **28 change the workload**. The other four are useful controls.

| Reported full-work setting | Speed over December CUDA | Mean DockQ change, lower 95% limit | Acceptable share change, lower 95% limit |
|---|---:|---:|---:|
| C370 dense 8-bit | 3.2792× | −0.0053, −0.0188 | +0.88 pp, −1.33 pp |
| f06a dense 8-bit | 3.3034× | −0.0053, −0.0188 | +0.88 pp, −1.33 pp |
| f06a dense 16-bit at level 1 | 2.0958× | −0.0058, −0.0152 | +0.51 pp, −0.14 pp |
| 16-bit sparse with the late ramp off | 2.6730× | +0.0008, −0.0076 | −0.13 pp, −1.84 pp |

Both dense 8-bit entries report identical aggregate quality figures. They use different builds. The 16-bit level 1 entry is a control for a different approximation setting. The four results use 792 matched interface-seed observations each. Across all 163 entries, 120 comparisons have 792, two have 774 and 40 earlier paired comparisons have 786. The repeated C349 baseline lacks a direct stock comparison in its later report. Three C355 entries explicitly reuse existing records. Blank fields denote information absent from that report. Keep the earlier and later score protocols separate.

## Reproduce the list

Use Python 3.10 or later, Git and a local copy of FoldRT containing the pinned revision. From this directory, use a new output path.

```sh
python3 experiments.py /path/to/FoldRT /tmp/ob0-experiments.csv
cmp ob0-experiments.csv /tmp/ob0-experiments.csv
```

[The reader](experiments.py) uses only the folding JSON reports. It compares each entry directly to December 8 CUDA stock when that comparison exists. It reads the earlier method names where settings are absent. It classifies the reported settings. The records do not provide a GPU dispatch trace. The [separate timing audit](evidence.md#reproduce-the-comparison) checks individual warm calls and illustrates the graph schedules.

Credit **Ligandal / Andre Watson / FoldRT** ([@nanogenomic](https://github.com/nanogenomic)) for the experiments. [Their scope note](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/LICENSING_NOTES.md#L25-L34) offers fixed-work findings, probes and specified fixes upstream with attribution. It retains separate terms for the v6, v8 and v9 implementations. This inventory contains measurements and an independent reader.

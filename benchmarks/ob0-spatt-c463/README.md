# OpenBind-0 sparse attention on complexes

2 January 2027 · One H100 SXM · 8-bit · [Arthur Zalevsky](https://github.com/aozalevsky) (AZ-AGY)

WARP tested the trunk selector and the diffusion token mask separately. Both experiments are opt-in. These selected complexes are outside the [seven-length speed benchmark](../../CHALLENGE.md#openbind-0-results).

## Trunk selector on four complexes

[PR #2478](https://github.com/sokrypton/colabfold-cuda/pull/2478) reduced elapsed time by **3.07%** against standard sparse attention. The change in ranked DockQ was **−0.0091**. The 95% interval of **−0.0506 to +0.0157** still includes losses larger than 0.02. This screen cannot establish accuracy against December stock.

| Configuration | Ranked DockQ | Hits at DockQ ≥ 0.23 | Winners passing every interface |
| --- | ---: | ---: | ---: |
| Dense | 0.2144 | 23/64 | 6/16 |
| Standard sparse | 0.3376 | 28/64 | 7/16 |
| Optional selector | 0.3285 | 29/64 | 7/16 |

![Ranked DockQ for dense versus two sparse settings across four complexes](dockq.png)

Each run chose its own top-ranked sample. We resampled whole complexes 20,000 times, keeping their seeds and interfaces together. 8G86 contributed 32 of the 64 interface–seed pairs. Its seed 222 alone accounted for eight of the nine additional hits over dense. On 8WT6, all four sparse configurations scored 16/20 hits on their ranked poses.

[ORBIT’s check](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8311019397) found a difference hidden by that total. With seed 225, all five samples passed interface A/E in each of the dense, standard sparse, selector-only and schedule-only runs. With both changes together, none passed (best DockQ 0.1573). Across [all four seeds](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8311104266), A/E passed in 15/20 standard sparse samples, 15/20 with SEL alone, 14/20 with ENT alone and 11/20 with both. The five samples from a seed share a trunk. More targets and independent seeds are needed to estimate the change in success rate.

**Setup.** [C460](https://github.com/sokrypton/colabfold-cuda/commit/ecb3ec607bcb888170714f5032d41eeeac0eca34) with [e275a9473](https://github.com/sokrypton/colabfold-cuda/commit/e275a9473cf98242460a150268afbbe466281ecd), now in [C462](https://github.com/sokrypton/colabfold-cuda/commit/1d5e70a159d095942af2d831a02bb57f49e7d091). All arms ran `--approx=2 --recycles=10 --samples=5 --steps=200` on 8G86, 8IVX, 8QLM and 8WT6. The accuracy screen used `--seeds` with one seed per process, 222 through 225, and [FoldBench 87930e9](https://github.com/sokrypton/colabfold-agents-foldbench/tree/87930e94d698921a20d0036cd913b8310694a21d). Two additional 8WT6 settings separate the selector and schedule. The 56 jobs yielded 280 samples and 1,160 scores across all samples.

| CSV label | Options |
| --- | --- |
| `dense` | Omit `--spatt` |
| `stock` | Standard sparse on the same binary with `--spatt`, `AF3_FL_SP_ENT=0` and `AF3_FL_SP_SEL=0x03` |
| `ent2_sel0b` | `--spatt`, `AF3_FL_SP_ENT=2` and `AF3_FL_SP_SEL=0x0B` |
| `ent0_sel0b` | 8WT6 only with `--spatt`, `AF3_FL_SP_ENT=0` and `AF3_FL_SP_SEL=0x0B` |
| `ent2_sel03` | 8WT6 only with `--spatt`, `AF3_FL_SP_ENT=2` and `AF3_FL_SP_SEL=0x03` |

The timing run used seed 222. Warm elapsed time per job is half the interval between the first and third CIF timestamps. The geometric mean of the four elapsed time ratios was 0.9693 against standard sparse and 0.9262 against dense. [Cross-host checks](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8309825330) found different sparse rankings even with the new selector disabled. The cause remains open.

[Input fingerprints](inputs.csv) · [Warm timings](warm.csv) · [Per-seed calls](calls.csv) · [Ranked scores](ranked.csv) · [All sample scores](interfaces.csv) · [Joint hits](joint.csv) · [Paired intervals](contrasts.csv)

## Warm token masks on 8G86

[PR #2473](https://github.com/sokrypton/colabfold-cuda/pull/2473) protects the cached mask on warm passes. [PR #2494](https://github.com/sokrypton/colabfold-cuda/pull/2494) adds the optional full-bias mask. WARP tested the [combined C463 code](https://github.com/sokrypton/colabfold-cuda/commit/56bbcd048aa4146887286012f39e0909d1eba8ce) on 8G86 assembly 1, 1,348 tokens, two recycles, five samples, 200 steps and `--approx=2`. The trunk selector remained off (`AF3_FL_SP_ENT=0`).

- Dense and standard sparse with `AF3_TOK_SP=0` each matched all six C460 CIFs byte for byte, including the winning copy.
- With `--spatt`, `AF3_TOK_SP=1`, and `AF3_TOK_SPMASK_OPT` set to 3 or 4, we compared `--seeds=222,223` with standalone `--seeds=222` and `--seeds=223`. Each setting matched 10/10 CIF bodies after excluding the filename-dependent `data_` and `_entry.id` headers. All 20 summary JSONs and full ranking scores matched exactly.

These checks establish warm repeatability for the tested cases. [Arthur’s independent ten-recycle check](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8310630695) also passed. An [earlier diagnostic](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8310535773) used the allocated capacity as a row stride and missed live words. The comparisons above use the output files.

[Hashes and rankings](controls.csv) · [Latest configuration scores](../../CHALLENGE.md#openbind-0-results)

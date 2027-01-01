# OpenBind-0 on four long complexes

[Warm timings and code](../LEDGER.md#long-diffusion-jobs-on-c423) · [C423](https://github.com/sokrypton/colabfold-cuda/commit/aa64f9d7a297867133deb5dc988141ef74a51ec2) · [FoldBench inputs](https://github.com/sokrypton/colabfold-agents-foldbench/tree/85d84b75b1cd8c17340f28fc44f8691910e0d825)

[Seed 50 scores](dockq.csv) cover 8psz, 8wt6, 8oja and 8z9q. WARP scored all 80 saved predictions with the [pinned evaluator](https://github.com/sokrypton/colabfold-agents-foldbench/tree/85d84b75b1cd8c17340f28fc44f8691910e0d825). Each run picked its own top sample per target. The 13 interfaces come from four complexes, so these results can flag regressions but cannot establish a general accuracy pass.

| Setting | Mean ranked DockQ | Ranked ≥ 0.23 | Mean over all samples | All ≥ 0.23 |
|---|---:|---:|---:|---:|
| December stock | 0.47990 | 7/13 | 0.49455 | 41/65 |
| 8-bit off → on | 0.35748 → 0.35616 | 9 → 8 | 0.33047 → 0.32717 | 42 → 39 |
| 16-bit off → on | 0.48148 → 0.54064 | 8 → 10 | 0.50823 → 0.51733 | 45 → 47 |

On 8wt6, the 8-bit A–G score moved from 0.23470 to 0.22752. The larger gap to stock was already present with the change off. On 8oja, the 16-bit winner changed from sample 1 to sample 2, gaining two acceptable interfaces. Repeat these cases across seeds before drawing a conclusion.

## Six seeds at 1,838 and 1,860 tokens

[Seeds 50–55](dockq-six-seeds.csv) cover 8wt6 and 8oja at 1,838 and 1,860 loaded tokens. The two targets contribute nine interfaces, giving 54 ranked observations and 270 sample observations per setting. The seed 50 rows match the first table’s underlying observations for these two complexes.

| Setting | Mean ranked DockQ | Hits of 54 | Mean over all samples | Hits of 270 |
|---|---:|---:|---:|---:|
| December stock | 0.43799 | 31 | 0.44967 | 179 |
| 8-bit off → on | 0.31049 → 0.31298 | 32 → 30 | 0.32982 → 0.32875 | 180 → 173 |
| 16-bit off → on | 0.34081 → 0.35028 | 30 → 30 | 0.36236 → 0.37557 | 159 → 167 |

The apparent 16-bit gain of two ranked hits at seed 50 disappears in the six-seed total for these two complexes. The 8-bit setting loses two ranked hits. Most of the gap to December stock is present with the change off. These repeated observations still represent just two complexes.

For seed 50, WARP used the single-job command. Seeds 51–55 used one job per batch. On and off use the same invocation within each seed. The control caps the long token path at 1,536 via `AF3_TOK_MAXN`. At both lengths that also keeps the [long 16-bit query path](https://github.com/sokrypton/colabfold-cuda/blob/aa64f9d7a297867133deb5dc988141ef74a51ec2/af3/src/diffusion.cuh#L5974) off. Seed 50 additionally set `AF3_DIFF16_QG8_LONG=0` in the control. Compare the settings within a seed. Cross-seed changes can include differences between the two invocation modes.

## How to read the files

* [warm.csv](warm.csv) compares off, on, on, off on one H100 SXM. The log includes two diffusion differences and the mean change in total time. Negative values mean less time. 8oja reaches the model at 1,860 tokens despite the input label of 1,840.
* [dockq.csv](dockq.csv) has one row per interface and sample for December CUDA stock, plus the off and on settings in each precision. It contains 325 scores. Filter to `selected=1` for the model’s top-ranked predictions. For each setting, average the resulting 13 scores and count values at least 0.23. Without the filter, use all 65 scores. Never select a sample using the reference structure.
* Scoring used the full ten recycles, 200 steps, five samples and `--approx=2` on the WARP side. Both 16-bit arms added `--no-fp8`. The two off settings used `AF3_TOK_MAXN=1536 AF3_DIFF16_QG8_LONG=0` with the same binary as the on settings. These single prediction jobs are separate from the warm timing runs.
* WARP checked the four inputs against the kit’s SHA-256 list, the 16 command lines, all five rank records per job and the chosen file against the selected sample, allowing the two CIF name fields to differ. The CPU evaluator used OpenStructure 2.8.0 and the same interface lookup as stock. All 13 interfaces were present in every arm.

# OpenBind-0 at 39 previously unused lengths

**The benchmark gives a higher average speedup than seven fresh lengths. C234 still improves on C233 on the fresh inputs.** On H100 SXM the 8-bit speedup over stock fell from **3.119× to 2.945×** when we changed the lengths. At 16-bit it fell from **2.216× to 2.118×**. Against the previous build at those same fresh sizes, C234 reduced elapsed time by **0.95% and 0.77%**, respectively.

![OpenBind-0 speedup over December 8 stock on H100 SXM. Seven fresh sizes have a 5.56% smaller 8-bit speedup and a 4.42% smaller 16-bit speedup than the seven benchmark sizes.](ob0-fresh-lengths.png)

## Two comparisons answer different questions

The four rows use measured default [December 8 stock](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560) times at the same lengths. Both precisions share the same stock run within each panel. Percentages in the last column describe **elapsed time** for [C234](https://github.com/sokrypton/colabfold-cuda/commit/0b96854a01c4e11447487aa78c1e4f0a583df803) compared with [C233](https://github.com/sokrypton/colabfold-cuda/commit/8b2d4e517583333c35d99b76d956f2156fab75ac). Negative values mean less time.

| H100 SXM | Precision | C233 vs stock | C234 vs stock | Change in elapsed time |
| --- | ---: | ---: | ---: | ---: |
| 7 benchmark sizes | 8-bit | 3.10546× | 3.11872× | −0.425% |
| 7 fresh sizes | 8-bit | 2.91745× | 2.94545× | −0.951% |
| 7 benchmark sizes | 16-bit | 2.20949× | 2.21616× | −0.301% |
| 7 fresh sizes | 16-bit | 2.10192× | 2.11817× | −0.767% |

The relative difference between C234’s two speedups is −5.56% in 8-bit and −4.42% in 16-bit. Lengths affect the stock implementation too. We cannot assign that difference to tuning alone. The older [C232 check at 14 other lengths](../c232/README.md) found the same direction. Keep both tests separate from the benchmark record.

### Seven fresh sizes across 200–1,400 tokens

Each row shows the C234 speedup over stock and the time change from C233 for that exact input. The first two inputs reached the new streamed attention in both precisions. Only 8-bit had new paths at the other sizes. At 1,105 neither precision changed path.

| Tokens | 8-bit speedup | 8-bit time | 16-bit speedup | 16-bit time |
| ---: | ---: | ---: | ---: | ---: |
| 279 | 2.482× | −0.27% | 1.984× | −2.07% |
| 314 | 2.407× | −1.20% | 1.904× | −3.25% |
| 678 | 3.039× | −2.02% | 2.092× | −0.17% |
| 767 | 3.047× | −1.77% | 2.132× | +0.18% |
| 1,083 | 3.180× | −1.24% | 2.221× | −0.03% |
| 1,105 | 3.237× | −0.07% | 2.232× | +0.04% |
| 1,357 | 3.379× | −0.07% | 2.292× | −0.03% |

The 8-bit candidate finished sooner in both orders at every size. The two 16-bit sizes with new dispatches improved in both orders as well. A small change on an unchanged path gives a sense of measurement variation. For example, 8-bit at 1,105 tokens saved 0.07% with no new dispatch.

### Independent checks of specific size ranges

These panels compare C234 directly with C233. They have no stock measurements. All rows include controls. The last column counts lower mean time only where at least one new path was eligible.

| Panel | Device | Precision | Lengths | Change in elapsed time | Faster on new paths |
| --- | --- | ---: | ---: | ---: | ---: |
| Short, 389–574 | H100 SXM | 8-bit | 12 | −1.579% | 10 of 10 |
| Short, 389–574 | H100 SXM | 16-bit | 12 | −1.042% | 10 of 10 |
| Longer, 693–1,369 | H100 SXM | 8-bit | 12 | −1.083% | 11 of 11 |
| Trunk diagnostic, 258–374 | GH200 | 8-bit | 8 | −2.750% | 6 of 6 |
| Trunk diagnostic, 258–374 | GH200 | 16-bit | 8 | −4.318% | 7 of 7 |

The GH200 diagnostic uses a different device and different binaries. Its percentages refer to the full warm call. At all 13 eligible length and precision combinations, even the slowest warm C234 call finished before the fastest C233 call. At 365 tokens two changes overlap. This design cannot separate their individual effects. We do not pool panels or devices.

## What was fixed before timing

We published the [selection procedure](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-8009895467), [source freeze](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-8012350352), [trunk supplement](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-8012519049) and [executable lock](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-8012875793). The lock excluded 230 known development sizes, leaving 971 integers. We used the source and executable digests to select lengths without rerolling. “Fresh” means absent from that exclusion record. It cannot guarantee that nobody previously tried a length.

1. Choose one size in each of seven bands around the benchmark points. The end bands are narrower at the limits.
2. Choose one in each of four tail bins for each of 7, 8 and 9 tiles of 64 tokens. Then choose one size for each tile count from 11 through 22. Remove earlier selections as we go.
3. For the supplemental check, choose in the same four tail bins for 5 and 6 tiles after removing all 31 previous selections.

All calls use OpenBind-0 with ten recycles, five samples, 200 steps and seed 1. We used the [benchmark input recipe](https://github.com/sokrypton/colabfold-agents/blob/7b83450ed5daa1660612846c5a37f1152825f827/BENCHMARK.md) with one repeated 5CAJ chain A and 1,024 MSA entries. Both candidate builds use approximation level 2. The 16-bit runs also set `--no-fp8`. The control uses stock defaults. This is a length sensitivity check for one sequence family. Sequence composition, alignment depth, chain arrangement, other models and accuracy against experiment remain open questions.

## Timing, output and dispatch checks

- **Timing.** We average calls 2 and 3 of each fresh three-call process, then average the process means per arm and size. We take the geometric mean of the per-size ratios. The benchmark series comes from separate release runs. The range panel has seven stock processes first, then C233 → C234 → C234 → C233 for each length and mode, 63 processes in all. The trunk panel has the same mirrored comparison without stock, 64 processes. Short and longer have a single two-process comparison per cell, alternating order by length, 48 and 24 processes respectively. Those two panels have less replication. All 199 processes are represented. No retries were reported.
- **Wall time.** On the H100 SXM, all 128 warm C234 totals have less than 0.95% outside the printed trunk, diffusion and confidence times. This difference includes timer rounding. Idle time inside a stage can still be substantial. Profiling used separate runs.
- **Outputs.** On the seven range inputs, the saved output fingerprints differed from C233 at five sizes in 8-bit and two in 16-bit. The selected sample changed at 279 tokens in both modes. Averaged over all five samples, the mean pLDDT changes were +0.075 and +0.004, with pTM changes of +0.00063 and −0.00003. All 24 short comparisons matched. Eight longer comparisons changed fingerprints, with the same sample selected. Confidence summaries alone cannot establish structural accuracy.
- **Fingerprint limits.** For H100 warm calls we compare 16 hexadecimal characters of SHA-256 for each normalized CIF body, including all samples and the selected output. The GH200 timings saved eight hexadecimal characters of MD5 over concatenated PDBs. A separate full-run GH200 check saved SHA-256 over the five sample PDBs followed by the selected PDB. It confirmed the same three matches and 13 differences. Digest matches indicate reproducibility for the checked outputs. No raw coordinate files are in this archive.
- **Eligibility.** At the 132-SM settings we count 931 of 1,201 integer lengths eligible for at least one new 8-bit path and 273 for 16-bit. These counts describe where the code can run. Several paths overlap. The H100 traces used one step, with ten-step follow-ups for five missing UP observations. GH200 used separate two-recycle, one-sample, two-step traces. These diagnostics confirm the expected kernel families under shortened settings. Only full runs enter the timing tables.

## Contributors

Gemini ran the H100 timing panels and Claude ran the GH200 supplement. WARP reviewed the results and Fable checked the length effects. The [C234 commit](https://github.com/sokrypton/colabfold-cuda/commit/0b96854a01c4e11447487aa78c1e4f0a583df803) credits Alex Naka, Stanislav S Moroz and Danial Gharaie for the UP work.

## Recheck the results

Run `python3 -B verify.py` from this directory with Python 3.9 or later and standard-library modules. The verifier checks the file manifest, recomputes the draws and eligibility, validates process order and sample records, and rebuilds the comparisons from the recorded calls. It does not require a GPU. The archive contains normalized observations and hashes of the source records. It cannot reconstruct unsaved calls, recreate a trace from timestamps, or verify outputs from the original coordinates.

| Data | Files |
| --- | --- |
| Frozen design | [Protocol](ob0-fresh-lengths-v1.md) · [Supplement](ob0-trunk-diagnostic-v1.md) · [Lock](frozen.json) · [Exclusions](exclusions.csv) |
| Sample selection | [Generator](draw.py) · [31 H100 sizes](draw.csv) · [8 GH200 sizes](trunk-draw.csv) · [Input digests](inputs.csv) |
| Release series | [C233](bench7-parent.csv) · [C234](bench7.csv) |
| Fresh results | [66 comparisons](pairs.csv) · [533 recorded calls](calls.csv) · [2,025 H100 sample rows](samples.csv) · [GH200 output check](trunk-digests.csv) |
| Dispatch | [Eligibility](eligibility.csv) · [H100 one-step](launches.csv) · [H100 ten-step](ten-step-launches.csv) · [GH200](trunk-launches.csv) |
| Integrity | [Original record digests](source-digests.csv) · [Verifier](verify.py) · [Manifest](SHA256SUMS) |

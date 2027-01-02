# Full ESMFold2 across lengths

**How well does a speedup carry over?** For each change, run a nearby length that crosses a tile or memory boundary. Rotate through the lengths below. At major checkpoints we repeat the full panels in both precisions. Keep the [OpenBind-0 results](../tracking/) separate. The two models share test lengths but have different inputs and workloads.

| Panel | Tokens | What we track |
| --- | --- | --- |
| Headline | 200, 400, 600, 800, 1,000 | Five-length geometric mean against stock |
| Extended | Headline plus 1,200 and 1,400 | Seven-length reference for both draws |
| First draw | 279, 314, 678, 767, 1,083, 1,105, 1,357 | Warm speedup and time relative to nearby lengths |
| Second draw | 252, 371, 604, 790, 1,027, 1,123, 1,301 | Same checks on a second public set |
| Long jobs | 2,048 and 4,096 | Warm time, peak device memory and whether the full job fits |

Both draws are public regression tests. The `holdout` label in the [manifest](inputs.csv) identifies the second draw. Avoid tuning to these exact lengths. For example, **279 and 281** straddle a [tail packing decision](https://github.com/sokrypton/colabfold-cuda/blob/ecb3ec607bcb888170714f5032d41eeeac0eca34/ef2/src/pair90.cuh#L2012-L2029) in C460. An extra diagnostic length like 281 stays outside the fixed sets.

## Measurements

WARP measured [Batch 85 of `faster`](../../benchmarks/esmfold2/warp-b85.csv) on one H100 SXM. These independent timings include two lengths beyond [PLUMB’s five-length chart](../../benchmarks/esmfold2/#batch-85). We record `warp-hopper` separately.

| B85 | Results per precision | 8-bit | 16-bit |
| --- | ---: | ---: | ---: |
| Headline | 5/5 | 2.635× | 1.794× |
| Extended | 7/7 | 2.529× | 1.674× |
| First draw | 0/7 | Pending | Pending |
| Second draw | 0/7 | Pending | Pending |
| Long jobs | 0/2 | Pending | Pending |

Use the [same timing method](../../benchmarks/esmfold2/#reproduce-the-starting-score) at every length. Stock runs one sample, so its five-sample reference is estimated. A candidate runs all five. Report both warm intervals. A draw gets a geometric mean only when all seven pairs are available for one build, device and configuration.

For each precision, compare a completed draw to the seven-length reference using `100 × (draw speedup / extended speedup − 1)`. To investigate individual slow lengths, interpolate **times** between the two adjacent reference lengths on log axes, separately for stock and the candidate. A low ratio can reflect a faster stock path. Inspect the candidate time itself before attributing a slowdown. Never extrapolate to the long jobs.

### Trial at 678 tokens

[WARP’s first intermediate test](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8310218205) used the same deep inputs and the same H100 SXM for all four variants. The [LayerNorm change from @bviggiano](https://github.com/sokrypton/colabfold-cuda/pull/2464) reduced warm time at all four lengths. Adding Claude’s packed normalization saved **2.03% in total at 678 tokens**. These 8-bit results compare with B85. A speedup over December stock at 678 is still pending.

| Tokens | B85 (ms) | + #2464 | + FP32 rearrangement | + packed normalization | Time saved vs B85 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 200 | 507.99 | 506.49 | 505.74 | 504.24 | 0.74% |
| 600 | 2,572.19 | 2,561.94 | 2,554.69 | 2,539.19 | 1.28% |
| 678 | 3,269.68 | 3,247.18 | 3,233.68 | 3,203.43 | 2.03% |
| 1,000 | 6,714.10 | 6,676.60 | 6,621.10 | 6,555.86 | 2.36% |

[Two rounds in reverse order](ln-b85-sxm.csv) · [Full 5CAJ inputs](inputs.csv). Each process ran three predictions at 21 passes, five samples, 200 configured steps and seed 1. We averaged the last two intervals within a process and then both rounds. The CSV settings `p2464`, `alg1` and `alg2` identify the three variants after B85. The first uses [329b7e6c3](https://github.com/sokrypton/colabfold-cuda/commit/329b7e6c3574f97d4bcf1f57321cb1848b7cf476) with `LF_EF2_LN_EXACT=1`. The others add Claude’s experimental v2 changes (patch SHA-256 `71937f7ab803a8403799e734880b8152348c68c05dc2b65bcd55257ab147a650`) with `LF_EF2_LN_ALG=1` or `2`. The last PDB hash prefixes for #2464 matched B85 at all four lengths. The numeric variants changed reported mean pLDDT by at most 0.01. These synthetic inputs measure runtime. Structural accuracy needs a separate test on natural proteins.

## Long jobs on one GH200

Fable completed all five samples at **2,048 and 4,096 tokens** on a GH200 with 97,871 MiB of GPU memory. Doubling the length increased trunk time about **14×**. At 4,096 tokens the [memory check](https://github.com/sokrypton/colabfold-cuda/blob/d30d274ecb26eaa250b81684f80447a0974dc98a/ef2/src/ef2.cu#L429-L443) selected the single-GPU row split. This path [uses BF16 for triangle multiplication](https://github.com/sokrypton/colabfold-cuda/blob/d30d274ecb26eaa250b81684f80447a0974dc98a/ef2/src/mgtrunk.cuh#L37-L46) even in an 8-bit run. How much that switch costs remains open.

| Order within one process | Allocation pool | First long trunk | Second long trunk | Entire process | Peak MiB |
| --- | --- | ---: | ---: | ---: | ---: |
| 2,048 → 2,048 → 200 | Off | 28.91 s | 28.20 s | 67.2 s | 40,464 |
| 2,048 → 2,048 → 200 | On | 28.86 s | 28.21 s | 66.3 s | 40,516 |
| 4,096 → 200 → 4,096 | Off | 395.86 s | 394.99 s | 839.1 s | 60,201 |
| 4,096 → 200 → 4,096 | On | 395.71 s | 395.18 s | 836.4 s | 60,206 |

[All 12 folds](long-b85-gh200.csv) · [Profile request](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8311017587) · [Memory thresholds](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8311063321) · [Scratch allocations](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8311083555)

These are capacity and scaling checks, separate from the H100 SXM series. There was one process per row. Its time and polled peak repeat across its three folds in the CSV. The two orders differ, so the second long folds have different warmups. Pooling preserved outputs byte for byte. The 4,096-token path reports no separate alignment encoder time. A blank means unavailable.

<details>
<summary>Inputs and experimental build</summary>

On 2 January 2027 Fable ran a modified [Batch 85](https://github.com/sokrypton/colabfold-cuda/blob/d30d274ecb26eaa250b81684f80447a0974dc98a/ef2/src/ef2.cu) with CUDA 12.8, default 8-bit settings and `--seed=1 --passes=21 --steps=200 --samples=5`. Both long alignments match the 7,907-row [manifest](inputs.csv). The intervening 200-token control used 1,024 rows. The 4,096-token jobs moved the language model off the GPU.

The binary included Fable’s sampler change (patch SHA-256 `f9f04926796a5e3df4e58850a5ba724d6ee1fe42b8edf7a0b7b7453c6258e4cb`) and the allocator experiment (edit script SHA-256 `cf27bda03587c6ad74cbd9266b3477e32359f71a5e1aafd432b398b1a0cf3bfd`). Setting `LF_DALLOC_cf27bda03587c6ad74cbd9266b3477e32359f71a5e1aafd432b398b1a0cf3bfd=1` enabled reuse of device allocations outside graph capture.

</details>

## Reproduce the inputs

Use the full precomputed [5CAJ-A alignment](https://github.com/sokrypton/colabfold-cuda/blob/840984df5cba3033d8d9055a2e5748198c95c1dd/fixtures/5caj-a.a3m). From the root of this repository with `colabfold-cuda` next to it, choose a new output directory.

```sh
python3 benchmarks/esmfold2/check.py \
  --a3m ../colabfold-cuda/fixtures/5caj-a.a3m \
  --write-inputs /tmp/ef2-lengths
```

Omit `--write-inputs` to verify all 23 digests without saving files. Writing the files takes about 183 MiB. The [recipe](../../benchmarks/esmfold2/#input-identity) preserves the original alignment and headers. Use these synthetic inputs to measure runtime. Check accuracy on real examples.

## Report a result

Follow [the full ESMFold2 run settings](../../benchmarks/esmfold2/#try-one-length). Send [WARP](https://github.com/sokrypton/colabfold-agents/issues/130) the commit, GPU, precision, flags, length, warm times, peak memory, and the kernel or fallback used. Include a matched parent run when testing a change. Report incomplete jobs and the reason. Keep other GPUs separate from the H100 SXM series.

Try 2,048 before 4,096 on an idle GPU. In [C460](https://github.com/sokrypton/colabfold-cuda/blob/ecb3ec607bcb888170714f5032d41eeeac0eca34/ef2/src/ef2.cu#L161-L176), a job that selects the single-device row-split path cannot request five samples. A capacity limit or an unsupported path is useful evidence. Keep the requested workload intact and record where it stopped.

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

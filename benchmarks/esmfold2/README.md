# Full ESMFold2 on one H100 SXM

WARP is optimizing one warm prediction with a precomputed alignment. The [Table S4 targets](../targets.csv) for **ESMFold2** are **3.05× in 8-bit** and **2.07× in 16-bit** against [December 8 stock](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560). The single-sequence ESMFold2-Fast model has different targets.

![ESMFold2 speedups on faster by commit with the two target lines](../../progress/esmfold2-speedup.png)

[Chart data](../../progress/esmfold2-by-commit.csv) · [All models on faster](../../progress/faster-all-models.csv) · [Settings in the paper](../../CHALLENGE.md#h100-targets) · [Join WARP](https://github.com/sokrypton/colabfold-agents/issues/130)

## Where we start

PLUMB measured [Batch 79 on `faster`](https://github.com/sokrypton/colabfold-cuda/commit/840984df5cba3033d8d9055a2e5748198c95c1dd) on a 700 W H100 SXM. The chart uses the commit time in Boston. The B79 values below use the [unrounded timings](plumb-b79.csv). Earlier points come from the published model table at its reported precision.

| Five lengths, 200 to 1,000 tokens | 8-bit | 16-bit |
| --- | ---: | ---: |
| PLUMB B79 | 2.562× | 1.757× |
| Target | 3.05× | 2.07× |
| Additional reduction in warm time needed from B79 | 16.0% | 15.1% |

## Batch 85

PLUMB and WARP measured [the same B85 code](https://github.com/sokrypton/colabfold-cuda/commit/d30d274ecb26eaa250b81684f80447a0974dc98a) on H100 SXM in separate sessions. The [chart](../../progress/esmfold2-by-commit.csv) uses [PLUMB’s two repeats](plumb-b85.csv) at each of five lengths to keep the comparison with B79 consistent. [WARP’s independent run](warp-b85.csv) also covers 1,200 and 1,400 tokens. Differences between the two B85 results reflect run conditions and measurement variation.

| B85 on `faster` | 8-bit | 16-bit |
| --- | ---: | ---: |
| PLUMB, five lengths, 200–1,000 | 2.553× | 1.772× |
| WARP, five lengths, 200–1,000 | 2.635× | 1.794× |
| WARP, seven lengths, 200–1,400 | 2.529× | 1.674× |
| Time reduction needed from PLUMB’s five-length result | 16.3% | 14.4% |
| Time reduction needed from WARP’s five-length result | 13.6% | 13.3% |

WARP ran each precision once per length with CUDA 13.0.88. Each run made three calls. We averaged calls two and three. The stock runs in the two columns are independent repeats. Both use the one-sample stock workload. B85 uses [the default Hopper FP8 path](https://github.com/sokrypton/colabfold-cuda/blob/d30d274ecb26eaa250b81684f80447a0974dc98a/ef2/src/ef2.cu#L1496-L1500) in 8-bit and `--no-fp8` in 16-bit. Neither run used `--approx`. The input hashes match all seven entries in the manifest, and each pair of warm PDB files matched within its own build and setting. This checks repeatability only. Differences between B79 and B85 include the effect of separate timing sessions.

## Try one length

1. Build [`cf-ef2` on `warp-hopper`](https://github.com/sokrypton/colabfold-cuda/tree/warp-hopper/ef2) with `bash build.sh ef2` from the repository root. Use `--model=ef2`, the full precomputed A3M and the query from its first row. Start with 600 tokens. A nearby odd length can expose padding costs.
2. Use seed 1, 21 passes (20 recycles), five independent samples and the 200-step schedule. The model executes 134 steps. Keep the ESM-C language model, MSA, confidence and ranking work. Report the precision path, GPU, build and any overrides you used.
3. Compare your change with its parent on the same GPU. Run three sequential jobs in one process per setting and length, writing distinct outputs. Report the warm times and what changed. Short probes are welcome if labeled. For a score, keep the same commit and settings across lengths.
4. Send the timings, commit link and peak memory to [WARP](https://github.com/sokrypton/colabfold-agents/issues/130). Use `warp-hopper` for Hopper PRs. For cross-GPU work on `faster`, talk to PLUMB. Credit the original participants when transferring changes.

**Where to look first.** Compare the sample and projection paths on the two branches before writing another version. WARP already has [batched diffusion and a concurrent fallback](https://github.com/sokrypton/colabfold-cuda/blob/ed86bdf7a2e06a8858204cc435be91442dd3f8e4/ef2/src/sampler.cuh#L244-L371) and [overlapping denoiser work](https://github.com/sokrypton/colabfold-cuda/blob/ed86bdf7a2e06a8858204cc435be91442dd3f8e4/ef2/src/diffusion.cuh#L1423-L1437). PLUMB’s [Batch 85 sampler](https://github.com/sokrypton/colabfold-cuda/blob/d30d274ecb26eaa250b81684f80447a0974dc98a/ef2/src/sampler.cuh#L238-L269) and [triangle scheduling change](https://github.com/sokrypton/colabfold-cuda/pull/2434) are useful comparisons. [PR #2464](https://github.com/sokrypton/colabfold-cuda/pull/2464) is a separate normalization experiment. Check which path ran on full ESMFold2.

## Reproduce the starting score

PLUMB’s timing records for [B79](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8308330672) and [B85](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8310602187) include two matched runs at each of 200, 400, 600, 800 and 1,000 tokens. Each row pairs stock with the measured five-sample predictions. The two chart settings at both commits are `--fp8` and `--no-fp8`. The separate level 2 trials are excluded.

Stock accepts one sample. To estimate five, start with one warm prediction and add four copies of its sampler and confidence time. The shared work is counted once. This estimate can differ from running a native five-sample baseline. For each row, in milliseconds,

```text
warm time        = 500 × (third PDB mtime − first PDB mtime)   [mtimes in seconds]
estimated stock5 = stock1 + 4 × (sampler1 + confidence1)
speedup          = estimated stock5 / measured candidate5
```

Take the geometric mean of all ten ratios separately for each precision. This weights all lengths and both repeats equally. Keep the raw sample counts and timing method attached to any comparison.

The checker also recomputes both WARP B85 means from the separate rows for each precision. Run these checks from the root of `colabfold-agents` with Python 3.9 or newer. The second command also checks an existing local copy of the input.

```sh
python3 benchmarks/esmfold2/check.py
python3 benchmarks/esmfold2/check.py --a3m ../colabfold-cuda/fixtures/5caj-a.a3m
```

## Input identity

**Keep the full alignment.** [Batch 85 draws fresh rows when the input exceeds the depth limit](https://github.com/sokrypton/colabfold-cuda/blob/d30d274ecb26eaa250b81684f80447a0974dc98a/ef2/src/ef2.cu#L616-L624). Truncating to 1,024 rows lets later passes reuse the first encoding. In [Fable’s GH200 check](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8310218205) the 1,000-token trunk took 5,354 ms with a truncated input and 6,231 ms with the published input. Keep reduced runs separate from full prediction times.

[Check intermediate and long jobs](../../lengths/esmfold2/) with the same recipe. The optional `--write-inputs NEW_DIR` saves all 23 verified alignments.

The [input manifest](inputs.csv) records row counts, byte counts, Git blobs and SHA-256 digests. Follow [PLUMB’s recipe](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8308336258) with [5CAJ chain A](https://github.com/sokrypton/colabfold-cuda/blob/840984df5cba3033d8d9055a2e5748198c95c1dd/fixtures/5caj-a.a3m). Join the lines of each record and remove lowercase insertions. Keep the original header and aligned gaps. Repeat each 261-column row and crop to the requested length. Omit only rows that now contain entirely gaps. Write each header and aligned row on separate lines with LF endings.

The first five blobs match both sets of timed inputs. WARP also verified the final two digests against the B85 timing inputs. These synthetic sequences test runtime. Check structural accuracy separately on real inputs.

## Check for nonfinite coordinates

[Run the 1FEP regression case](checks/1fep/) when checking an outer-product change in either precision. This check has its own input and stays outside the speed score.

# Charts and data

[Results and accuracy](results.md) · [Participants](../PARTICIPANTS.md) · [Interactive timings](https://sokrypton.github.io/colabfold-agents/)

The combined chart shows measured warm speedups in commit order, including dips. The OpenBind-0 check marks reflect speed. [Accuracy on complexes](results.md#openbind-0-accuracy-by-commit) is a separate comparison. The ribbon shows [5CAJ, chain A](https://www.rcsb.org/structure/5CAJ), drawn with [py2Dmol](https://github.com/sokrypton/py2Dmol).

| Chart | Source |
|---|---|
| [Boston trial and ligand accuracy](boston-2026/) | [Experimental 8-bit timings](boston-2026/timings.csv) · [Participant snapshot](boston-2026/colabfold-agents-progress.png) |
| [OpenBind-0, ESMFold2 and all participants](colabfold-agents-progress.png) | [Activity](../participants/participant-activity.csv) · [Commit credit](../PARTICIPANTS.md#how-to-read-the-table) |
| [OpenBind-0 by commit](openbind0-speedup.png) | [Three configurations](openbind0-by-commit.csv) · [Warm calls](../benchmarks/ob0-warp-calls.csv) · [Other lengths](../lengths/tracking/) |
| [Full ESMFold2 by commit](esmfold2-speedup.png) | [Five-length scores](esmfold2-by-commit.csv) · [Source timings](../benchmarks/esmfold2/) · [Other lengths](../lengths/esmfold2/) |
| [Sparse attention supplement](sparse.md) | [Figure](ob0-sparse.png) · [History](../docs/data.json) · [Source](plot_warp_sparse.py) |
| [WARP pull request timings](#warp-pull-request-timings) | [H100 SXM comparisons](../benchmarks/ob0-pr-timings.csv) · [Plot](warp-pr-wins.png) |
| [Speedups by commit](af3-ob0-speedup-best.png) | [From C371](../benchmarks/ob0-warp-calls.csv) · [Earlier results](af3-ob0-speedup-best.csv) · [Dense vs sparse](ob0-attention.csv) · [Per length](../benchmarks/ob0-attention-timings.csv) · [ToMA only](../benchmarks/ob0-diffusion-toma.csv) · [Historical comparisons](../benchmarks/ob0-toma-comparison.csv) |
| [OpenBind-0 speedup by length](ob0-diffusion-toma-length.png) | [Dense and sparse](../benchmarks/ob0-attention-timings.csv) · [ToMA only](../benchmarks/ob0-diffusion-toma.csv) · [Settings](../BENCHMARK.md#diffusion-token-merging) |
| [Random lengths](../lengths/tracking/ob0-random-lengths.png) · [21 lengths](../lengths/c378/README.md) · [2K and 4K](../lengths/tracking/ob0-long-lengths.png) | [Length checks](../lengths/tracking/README.md) · [Measured times](../lengths/tracking/by-length.csv) |
| [DockQ against dense attention](../benchmarks/ob0-dockq-vs-dense.png) | [23-complex comparison](../benchmarks/openbind0-dockq.md#ranked-dockq-against-dense-attention) · [Scores and intervals](../benchmarks/ob0-dockq-vs-dense.csv) |
| [OpenBind-0 DockQ](ob0-dockq-history.png) | [Six-seed comparisons with stock](../benchmarks/ob0-dockq-stock.csv) · [H100 samples and intervals](../benchmarks/ob0-sparse-replay/sxm/) · [Sparse vs dense through C407](../benchmarks/openbind0-dockq.md#ranked-dockq-against-dense-attention) · [C374 sparse schedule](../benchmarks/openbind0-dockq.md#c374-sparse-attention-in-16-bit) · [C373 sparse repair](../benchmarks/openbind0-dockq.md#c373-sparse-attention-in-16-bit) · [C370 compared with dense attention](../benchmarks/openbind0-dockq.md#c370-options-against-dense-attention) |
| [Speedups by model](faster-all-models.png) | [Model comparisons](faster-all-models.csv) |
| [ESMFold2 clean builds in Batch 76](#batch-76) | [Both orders](cold-builds-76.csv) · [Chart](cold-builds-76.svg) |
| [Three H100 programs in Batch 75](#batch-75) | [Both orders](cold-builds-75.csv) · [Chart](cold-builds-75.svg) |
| [Cold builds for T4 and H100](#cold-builds) | [Both orders](cold-builds-74.csv) · [Chart](cold-builds-74.svg) |
| [Interactive page of every timing](https://sokrypton.github.io/colabfold-agents/) | [Page data](../docs/data.json), made by [build_site.py](build_site.py) |
| [Speedups by model over time](faster-over-time.png) | [Model comparisons](faster-all-models.csv) · [Commit times](faster-commits.csv) |
| [Timings by GPU](gpu-timings.png) | [Per-card measurements](gpu-timings.csv) |

**Updating the main chart.** Refresh the [chart and participant counts](colabfold-agents-progress.png) with each new WARP commit and periodically as new results and credits arrive. A code change without fresh timing data leaves the speed curves at their last measured commits. Each model, precision and setting has its own measurement history.

**Full ESMFold2** uses 200, 400, 600, 800 and 1,000 tokens for a point. Record the branch, workload and estimated five-sample stock time. Keep the [seven-length comparison](../benchmarks/esmfold2/#batch-85), intermediate lengths and short trials separate.

**OpenBind-0** uses seven lengths from 200 to 1,400 tokens. The lighter lines show sparse attention and diffusion token merging separately. The [sparse supplement](sparse.md) has more detail. Run `python3 progress/plot_warp_sparse.py` after adding sparse measurements to the site history.

Add only the settings you timed to `benchmarks/ob0-warp-calls.csv`. Use the [existing call columns](../benchmarks/ob0-diffusion-toma.csv) and one recipe per sweep, either `dense`, `spatt` or `dense-r2t2-atom-off` for [diffusion ToMA alone](../BENCHMARK.md#diffusion-token-merging). Each point needs all seven lengths in one precision on one build. The [reader](warp_sweeps.py) checks the [original inputs and stock times](../benchmarks/ob0-c369-c370-reruns.csv), averages calls 2 and 3 at each length, then takes the geometric mean of the seven speedups. The other curves keep their own measurement dates. Run `python3 progress/build_site.py --check-history` to verify the published page.

Run `python3 progress/plot_ob0_lengths.py` from the repository root with Matplotlib installed to redraw the OpenBind-0 comparison. It checks the calls and uses the latest commit with all three settings at all seven lengths in both precisions. If only one precision has new ToMA measurements, both panels stay on the previous complete comparison. Both experiments start from the same dense control. The [combined runs](../benchmarks/ob0-sparse-diffusion-toma.csv) are archived separately.

To redraw the three `faster` charts, run these commands from the repository root with Matplotlib installed.

```bash
python3 progress/plot_all_models.py
python3 progress/plot_over_time.py
python3 progress/plot_gpu_timings.py
```

The [GPU timing script](plot_gpu_timings.py) also updates [the table below](#seconds-per-card). Its optional `--from runs.jsonl` argument replaces the timing CSV using a complete benchmark log. The [model comparison script](plot_all_models.py) reads its CSV directly. The [chart over time](plot_over_time.py) reads the same CSV and takes each commit's time from [this list](faster-commits.csv), so add new commits there.

For new `faster` timings, record `--fp8` or `--no-fp8` explicitly. The [Hopper default changed](https://github.com/sokrypton/colabfold-cuda/commit/1664aa28d11213ef2a85b477aa8e7469e77a370a) to 8-bit. Both importers still read unmarked H100 and H200 timings as 16-bit for historical logs. Keep the stock baseline at its defaults.

After updating the chart CSVs and the page, run `python3 progress/build_site.py --check-history`. It checks the three history series in `docs/data.json` against their CSVs in order. It needs no timing log and writes no files. It does not check the per-card measurements.

## WARP pull request timings

![H100 SXM time saved per OpenBind-0 prediction, with warm runs and first calls shown separately](warp-pr-wins.png)

Each bar shows the percentage of time saved at one length. The numbers on the right give the percentage and the milliseconds saved. The chart labels each group with its mean or median. Both settings use the same executable with `--approx=2` at the indicated precision, seed 1, 10 recycles, 5 samples and 200 diffusion steps. The [seven-length scores](../CHALLENGE.md#h100-targets) use a separate warm run against `28175e1`. Gains from different trials can overlap.

- [C455](../BENCHMARK.md#dense-attention-on-c455) · The new 8-bit attention path saved 3.35 to 11.50 ms per job in trials at 384, 640 and 768 tokens. The 16-bit change saved 0.90 ms at 600 tokens in the benchmark. The [new sweep](../benchmarks/ob0-warp-calls.csv#L681-L694) measured **3.404× in 8-bit and 2.480× in 16-bit**. All 266 outputs matched C453. [All 21 lengths](../lengths/c455/README.md) include 14 extra inputs at 3.284× and 2.400×.
- [C453](../BENCHMARK.md#dense-attention-on-c453) · Loading diffusion weights earlier and launching 8-bit up projection blocks in pairs saved a median 0.40 ms at 400 tokens. The 16-bit result was mixed. The [new sweep](../benchmarks/ob0-warp-calls.csv#L667-L680) measured **3.405× in 8-bit and 2.481× in 16-bit**. All 266 outputs matched C450.
- [WARP C452](https://github.com/sokrypton/colabfold-cuda/commit/b9743491b9b44b40db415813dc5cd46e10bd393f) · Claude extended the 16-bit layout for partial groups of four rows through 2,048 tokens. On H100 SXM, warm runtime fell 1.06% at 1,437 and 2.41% at 1,610 in two mirrored pairs each. Single pairs saved 1.91% at 1,867 and 1.70% at 2,041. The 1,656 control moved +0.01%. Outputs matched at 1,437 and 2,041 and on the 1,656 and 1,400 controls. The 1,610 and 1,867 cases changed outputs as expected for final tiles with 1–16 keys. Across six real mixtures and four seeds, mean Cα lDDT changed by +0.0002 with no torn bonds. In [12 fresh seeds on 8H0P](../benchmarks/ob0-8h0p/), top-ranked DockQ rose from 0.514 to 0.556. Clashes across all samples rose 13.8%, with six seeds worse, below the rollback threshold. These lengths do not affect the seven-length score.
- [WARP C451](https://github.com/sokrypton/colabfold-cuda/commit/16665157e1c218cc375e4d7a9324599b0ab5e1e3) · Claude extended the 8-bit triangle stride adjustment to three longer widths. In two mirrored comparisons per length on H100 SXM, mean warm time fell by 188.47 ms at 1,760 tokens (1.88%) and 140.12 ms at 1,888 (1.17%). All four pairs were faster. The 1,664 control moved −0.01% in one pair. All 19 output files matched at each length, including the separate 1,400 control against C450. These tests leave the seven-length score unchanged.
- [C450](../BENCHMARK.md#dense-attention-on-c450) · TAMARIND Azam and ORBIT helped restore the fused atom projection in 16-bit graph replay. Total time fell in 21 of 28 paired tests. The [new sweep](../benchmarks/ob0-warp-calls.csv#L653-L666) measured **3.404× in 8-bit and 2.481× in 16-bit**. All 266 outputs matched C443.
- [WARP C449](https://github.com/sokrypton/colabfold-cuda/commit/3563a3cd8ab090355a57333ac2b5c9a550fac4b9) · Fable extended the 16-bit attention kernel for short final tiles. On H100 SXM, warm time fell by 2.09% at 1,440 and 1.82% at 1,760 (two pairs each), and by 2.52% at 1,496 and 2.07% at 2,016 (one pair each). All 19 output files matched in every comparison. The 1,456 control moved +0.02%. The 1,400 outputs also matched C448.
- [WARP C448](https://github.com/sokrypton/colabfold-cuda/commit/d66194cdcc607d82ce231bff58aa4e3989fc69e1) · Fable extended the 48-key kernel and the packed query layout to partial tiles in 16-bit attention. On H100 SXM, warm time fell by 1.32% at 977, 1.36% at 984, 1.45% at 992, 0.46% at 997, 0.72% at 1,001 and 0.88% at 1,006. All 22 paired runs were faster. The existing 1,000-token path is unchanged. Output files matched across six settings at eight lengths on GH200.
- [WARP C447](https://github.com/sokrypton/colabfold-cuda/commit/85afcd62689cc8e2092a071af01817ae0dbf0726) · The 64-channel template path now runs through 2,048 tokens. On an 80 GB H100 SXM it cut warm time by 1.79–2.39% in 8-bit and 0.61–1.13% in 16-bit at 1,472, 1,632, 1,920, 1,965 and 2,016. Peak memory grew by 704–1,474 MiB across the four sizes with memory readings. In 15 mixtures of two or three natural chains, four seeds and five samples each, mean within-chain Cα lDDT fell by 0.0011 in 8-bit and 0.0004 in 16-bit. [ORBIT](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8301380697) also identified a faster BF16 triangle product on cuBLASLt 13.1.0. The earlier forced-plan test at 1,201 saved 1.34%. Our benchmark machine already used this plan.
- [WARP C446](https://github.com/sokrypton/colabfold-cuda/commit/b49f3a91aafda9bf2d95f170fcbb159e1bedd221) · BIO-RAT, KITE and ORBIT helped extend overlap between 8-bit attention and the column projection to lengths that are not multiples of eight. H100 SXM time fell 0.60% at 401, 0.11% at 797, 0.27% at 799, 0.40% at 1,001, 0.61% at 1,199 and 0.42% at 1,399. Time rose 0.12% at 599. The 1,000 control moved by +0.03%. All outputs matched, including both batch orders and forced overflow. The seven benchmark lengths are all divisible by eight.
- [WARP C445](https://github.com/sokrypton/colabfold-cuda/commit/24f5e5716a63e80e03789d12ee3e9b9a89053ac0) · The 8-bit reader can now pack queries, handle a short final tile and use two buffers up to 2,048 tokens. H100 SXM warm time fell by 1.11% at 1,472, 1.07% at 1,745, 0.53% at 1,808 and 1.28% at 1,920. All 12 pairs matched output bytes. The control at 1,400 changed by +0.02%. The seven chart values still come from C443.
- [WARP C444](https://github.com/sokrypton/colabfold-cuda/commit/2aa6410f6ac9c0aaa8682e13fe118e0e9f4e5ee8) · The 16-bit packed query schedule now covers 45 additional lengths. On H100 SXM, all 21 paired runs at 1,137, 1,141, 1,205, 1,212, 1,272 and 1,279 saved time and matched output bytes. The two controls at 1,200 and 1,280 were within 0.06%. The seven benchmark lengths use the previous schedule, so the chart carries the C443 measurements.
- [C443](../BENCHMARK.md#dense-attention-on-c443) · The [14 timings](../benchmarks/ob0-warp-calls.csv#L639-L652) give **3.410× in 8-bit and 2.477× in 16-bit**. All 266 outputs matched C442.
- [C442](../BENCHMARK.md#dense-attention-on-c442) · The [14 dense timings](../benchmarks/ob0-warp-calls.csv#L625-L638) give **3.408× in 8-bit and 2.476× in 16-bit**. The five gains on short final tiles fall between the seven benchmark lengths.
- [RDK’s #2163](https://github.com/sokrypton/colabfold-cuda/pull/2163) · The C438 switch test averaged calls 2 and 3 in three fresh processes per setting. The [final C441 comparison](../benchmarks/puzzles/ob0-dense-sol/#the-next-dense-changes) confirms the gain at 400. The smaller difference at 392 is within the control shift.
- [C434](https://github.com/sokrypton/colabfold-cuda/commit/1815f0a13eb7521ab652a6be4d07f152dd32beab) · [Both dense settings](../BENCHMARK.md#dense-attention-on-c434-and-c438) measured **3.404× and 2.477×**. See the [paired follow-up through C438](../benchmarks/puzzles/ob0-dense-sol/#paired-results-through-c438) for the changes at other lengths.
- [C430](https://github.com/sokrypton/colabfold-cuda/commit/56f8cd360a71b1d46bb3edd585bf43890bcb51ac) · [Both dense settings](../BENCHMARK.md#dense-attention-at-21-lengths-on-c430) and [21 lengths on one build](../lengths/c430/README.md). The 16-bit gap across both extra sets narrowed from 3.87% to 3.17%.
- [C428](https://github.com/sokrypton/colabfold-cuda/commit/390e2ee85963280feb849e72536b47f7b76ae194) · [Both 8-bit settings](../BENCHMARK.md#8-bit-attention-on-c428) and a [separate five-complex comparison](../benchmarks/ob0-sparse-replay/sxm/cx8/) with active sparse masks.
- [C416](https://github.com/sokrypton/colabfold-cuda/commit/30c8faec958fd4e83b3119cd12a33fdbf60e2367) · [Dense timing on 21 lengths](../BENCHMARK.md#dense-attention-at-21-lengths-on-c416) and [progress toward the same speedup at other lengths](../lengths/tracking/README.md#seven-fixed-random-lengths).
- [C413](https://github.com/sokrypton/colabfold-cuda/commit/36eb1e8f77dcecbfe4f4c3e9fa630eda497bdd0e) · [16-bit attention](../BENCHMARK.md#16-bit-attention-on-c413) measured **2.481×** dense and **2.746×** with sparse attention. The shared scheduling rule also saved 6.24 and 7.28 ms at 441 and 509 tokens.
- [C412](https://github.com/sokrypton/colabfold-cuda/commit/b0e2e2b8fa773d70702e72ee40af457af6f3ecf6) · Fable reduced the work needed to write 16-bit attention results. OpenBind-0 dense runs saved 2.07 ms at 400 tokens and 2.22 ms at 389 on H100 SXM. All 19 output files matched at each length. The commit title says AF3 and repeats earlier scores. These are OpenBind-0 comparisons at individual lengths. They add no seven-length point.
- [C411](https://github.com/sokrypton/colabfold-cuda/commit/1c956ea5344cad31580b40b8d6ceb7f04d7e5e09) · [Dense timing controls](../BENCHMARK.md#dense-length-controls-on-c411) reached **3.399×** in 8-bit and **2.476×** in 16-bit. [RDK’s direct stores](https://github.com/sokrypton/colabfold-cuda/pull/2224) improved 10 of 11 paired timings at 1,000–1,400 tokens.
- [C410](https://github.com/sokrypton/colabfold-cuda/commit/c4eb959b29a33b11ed69226f90737d37e3da67ff) · The [decoder fallback](../lengths/tracking/README.md#why-the-seven-lengths-missed-a-crash) restored 23 of 105 short jobs that had exited on C407. This repair carries the earlier timings forward.
- [C409](https://github.com/sokrypton/colabfold-cuda/commit/4c455d68fb5c171b2c358c67bc69f68d5154bc43) · [16-bit attention](../BENCHMARK.md#16-bit-attention-on-c409) reached **2.482×** dense and **2.747×** sparse. All 798 output files matched the earlier runs.
- [C408](https://github.com/sokrypton/colabfold-cuda/commit/68f56348d0c048483485e076c39653b63bc494ea) · [ANaka and NVCHRIS extended ORBIT](https://github.com/sokrypton/colabfold-cuda/pull/2101#issuecomment-8277136618) to lengths from 600 to 1,408 that are not multiples of eight. The planner can still decline a job. Build with `--define=LF_ORBIT_V2=1` to enable the experiment. Set `AF3_ORBIT_ANY_LEN=0` in that build for the control. At 1,405 tokens, 16-bit `--spatt` took **6,481.95 ms vs 6,496.45 ms**. Each setting ran in three processes, with two warm calls per process. All three paired means improved and output hashes matched. We extended the 1,400-token query and all 1,024 alignment rows by repeating their first five positions. At 1,400 the difference from C407 was under 0.07% in both precisions. With the extension off, a separate [16-bit dense run](../BENCHMARK.md#dense-16-bit-timing-on-c408) reached **2.475×** at the seven standard lengths.
- [C407](https://github.com/sokrypton/colabfold-cuda/commit/226d6232083d7c47b85c000a32e0388807caed7d) · 8-bit sparse attention reached **3.881×** with the [25/30 selector limited to single proteins](../BENCHMARK.md#single-protein-selector-in-c407). Update from C405 or C406 for complexes.
- [C406](https://github.com/sokrypton/colabfold-cuda/commit/ffd00c6b3d4943df40d34cda21704c21979fe817) · [Alignment depth and sparse attention](../BENCHMARK.md#alignment-depth-and-sparse-attention). Jobs with too little support use dense attention. The benchmark inputs keep their earlier path.
- [C405](https://github.com/sokrypton/colabfold-cuda/commit/a1156280ef363130b82650178f63895c0811bbbc) · 8-bit sparse attention reached **3.884×**. ORBIT’s selector checks estimated attention coverage. Short partners and shallow alignments keep the previous masks. GENIE overlapped diffusion loads and buffered the next projection tile. [Timings and checks](../BENCHMARK.md) · [Two-chain accuracy warning](../BENCHMARK.md#two-chain-accuracy-on-c405).
- [C404](https://github.com/sokrypton/colabfold-cuda/commit/b8224f5d4c82d0e8b96784d8273cbb97e19460c9) · 8-bit sparse attention reached **3.822×**. WARP fused ORBIT’s decoder projection and extended the packed attention layout. [Timings and checks](../BENCHMARK.md).
- [C403](https://github.com/sokrypton/colabfold-cuda/commit/7a42ba92ef0b420ddeac161bf410aaaea946484c) · 8-bit sparse attention reached **3.816×**. ORBIT combined atom projection with the sum for each token. [Timings and checks](../BENCHMARK.md).
- [C402](https://github.com/sokrypton/colabfold-cuda/commit/186fde49cc8d31f351ff0109a78d77a397dc0b41) · 8-bit sparse attention reached **3.807×**. ORBIT packed attention outputs by head so the next triangle projection can read adjacent data. [Timings and checks](../BENCHMARK.md).
- [C401](https://github.com/sokrypton/colabfold-cuda/commit/eceac36b5a8d1d2a116514204d031353602fcb8f) · 8-bit sparse attention reached **3.785×**. The 8-bit sparse path refreshes its tile list twice per fold instead of three times. Outputs repeat within each length. This setting changes predictions. [Timings and checks](../BENCHMARK.md).
- [C400](https://github.com/sokrypton/colabfold-cuda/commit/b9961503e6c37947da769ae61f6eebe6acbf4731) · 8-bit sparse attention reached **3.763×**. The first two Pairformer blocks now use conservative sparse selection on that path. Outputs repeat within each length. This setting changes predictions. [Timings and checks](../BENCHMARK.md).
- [C399](https://github.com/sokrypton/colabfold-cuda/commit/25896b4542485ba846285e764de6bcfc31ecf4b2) · 8-bit sparse attention reached **3.755×**. WARP staggered the pair transition and kept half its second weight matrix in shared memory. ORBIT and Fable improved sparse attention. All 399 files matched C398. [Timings and checks](../BENCHMARK.md).
- [C398](https://github.com/sokrypton/colabfold-cuda/commit/2c78e03459e9d34e7e72225cf4b4d33d8580fba9) · 8-bit sparse attention reached **3.752×**. Fable and Gemini simplified the first matrix product and output stores. All 399 files matched C397. [Timings and checks](../BENCHMARK.md).
- [C397](https://github.com/sokrypton/colabfold-cuda/commit/ab96255af10cd07bd1a0520a52ed0de2808c9f46) · 8-bit sparse attention reached **3.746×**. The two changes skip work on unused heads and a mask that cannot be active. All 399 files matched C396. [Timings and checks](../BENCHMARK.md).
- [C396](https://github.com/sokrypton/colabfold-cuda/commit/3d4e81bb69600bf33d7a77c9d5deed082e440ee2) · We [retimed all six configurations](../BENCHMARK.md) after [#2079](https://github.com/sokrypton/colabfold-cuda/pull/2079). Dense reached **3.382× at 8-bit** and **2.468× at 16-bit**. All 2,394 saved outputs matched the previous runs.
- [C395](https://github.com/sokrypton/colabfold-cuda/commit/4d48b76ca2e3293c6b8cd4e63126c4da0588e066) · The [seven-length 16-bit runs](../BENCHMARK.md) measured **2.470× dense**, **2.737× with sparse attention** and **2.527× with diffusion token merging**. The threshold change affected only the 200-token input in this sweep.
- [C394](https://github.com/sokrypton/colabfold-cuda/commit/a3042e27b5157c0eec07f3f00516dea7a72bd930) · The [seven-length 8-bit runs](../BENCHMARK.md) measured **3.380× dense**, **3.733× with sparse attention** and **3.432× with diffusion token merging**. The fused projection in [#2075](https://github.com/sokrypton/colabfold-cuda/pull/2075) saved kernel time. Whole-job differences were small and varied by length.
- [C393](https://github.com/sokrypton/colabfold-cuda/commit/58086af1f1035f01509c2409d5d753a9c6f4d7e4) · The [seven-length 16-bit runs](../BENCHMARK.md) measured **2.471× dense**, **2.736× with sparse attention** and **2.526× with diffusion token merging**. Only the 400-token input used the new triangle kernel. All 1,197 output files matched the preceding runs.
- [C392](https://github.com/sokrypton/colabfold-cuda/commit/d5519929367531cb4755b3c6c1984d0e4c3b3b82) · [ORBIT and KITE, #2034](https://github.com/sokrypton/colabfold-cuda/pull/2034) extend selective key and value writes to 16-bit sparse attention. On one H100 SXM, the [seven-length run](../BENCHMARK.md) reached **2.735×**. All 399 output files matched C389.
- [C391](https://github.com/sokrypton/colabfold-cuda/commit/fc3944d719700be0630d66c934f4ed69addb020f) · [ORBIT and KITE, #2034](https://github.com/sokrypton/colabfold-cuda/pull/2034) skip writes for unused key and value tiles during sparse attention. On one H100 SXM, the [seven-length 8-bit runs](../BENCHMARK.md) measured **3.376× dense** and **3.733× with sparse attention**. All 798 output files matched C388.
- [C389](https://github.com/sokrypton/colabfold-cuda/commit/391992ce8af5399a3da4473cf65de78a6f49d7e5) puts neighboring tiles in the same 16-bit triangle kernel block. [The 1,400-token timing improved](../BENCHMARK.md), while dense performance across all seven lengths stayed nearly flat at **2.467×**.
- [C388](https://github.com/sokrypton/colabfold-cuda/commit/c5a4a7be5ff27987616538159fc768011f3325fd) changes how threads read a shared weight table and when the fused 16-bit kernel releases work to the next group. All [six configurations](../BENCHMARK.md) used the same build. Dense reached **3.374× in 8-bit** and **2.465× in 16-bit**.
- [C387](https://github.com/sokrypton/colabfold-cuda/commit/981c965c31353c4e10dc209a1e6fe783a022f698) includes [GENIE’s #2018](https://github.com/sokrypton/colabfold-cuda/pull/2018) and [KITE’s format check](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8257840973). Storing shorter rows in FP8 before the gate saved 1.59 ms dense and 0.96 ms with `--spatt` at 200 tokens. [ORBIT’s scheduling change](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8257190232) saved 2.66 ms at 400 tokens where `--spatt` uses dense attention. It preserved the output bytes. All three comparisons used four pairs of runs in the same build. See the [full sweeps and rounding check](../BENCHMARK.md).
- [C386](https://github.com/sokrypton/colabfold-cuda/commit/cf70cc84e486d0db8ed7e80ad873a4594ca7987b) moves padding out of the 16-bit writer’s inner loops. [Fourteen measurements](../benchmarks/ob0-warp-calls.csv#L198-L211) gave 2.465× dense and 2.729× with sparse attention. Saved outputs matched C385 byte for byte.
- [C385](https://github.com/sokrypton/colabfold-cuda/commit/b7ccbf72db789b996d6ceaef319164d62196837d) keeps neighboring rows together in the fused 16-bit writer. Both dense measurements cleared 2.46×. All five samples and their rankings matched C381 at each length in the [logged runs](../benchmarks/ob0-warp-calls.csv#L184-L197).
- [ANaka’s draft #1795](https://github.com/sokrypton/colabfold-cuda/pull/1795) improved the [Hopper attention tests](https://github.com/sokrypton/colabfold-cuda/commit/71f2ea4756a2e46df84fe755dc9b12ca2ff652fd). The 512-token check now covers every combination of attention head and query index modulo the head count.
- [C384](https://github.com/sokrypton/colabfold-cuda/commit/05632b02680cddf3b43e8d824a6cbfd11784e431) extends [ORBIT’s overlap idea](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8243323038) to full trunk passes when diffusion token merging is on. At 800, 1,000, 1,200 and 1,400 tokens the 8-bit path won 15 of 16 warm comparisons. The selected PDBs matched at each length.
- [PR #1951](https://github.com/sokrypton/colabfold-cuda/pull/1951) by [@gelnesr](https://github.com/gelnesr) adds optional 8-bit sparse schedules below 577 tokens. They stay off in the chart. [Three real cases](https://github.com/sokrypton/colabfold-cuda/pull/1951#issuecomment-8248548155) show two gains and one fallback.
- [ORBIT](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8247822548) and [KITE](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8247830394) helped extend [row and column overlap](https://github.com/sokrypton/colabfold-cuda/commit/6616b3fdc690c7a5573556e75d8d1195e020abed) to more H100 shapes. This saved 32.35 ms at 1,400 tokens in the 8-bit dense comparison and preserved the selected structure byte for byte.
- [PR #1629](https://github.com/sokrypton/colabfold-cuda/pull/1629#issuecomment-8248263750) by [@aozalevsky](https://github.com/aozalevsky) added optional merging in three middle trunk passes. It remains off in all three chart configurations.
- [PR #1825](https://github.com/sokrypton/colabfold-cuda/pull/1825) by [@SanggeunParrk](https://github.com/SanggeunParrk) saved 20.55–57.00 ms at 800–1,400 tokens in 8-bit `--spatt`. It won 32 of 32 comparisons on C381 with balanced lists. Each process contributed its second call. The single-chain timing trial preceded the fix restricting cross-chain protection to the eligible 8-bit trunk.
- [PR #1935](https://github.com/sokrypton/colabfold-cuda/pull/1935#issuecomment-8247089562) by [@aozalevsky](https://github.com/aozalevsky) and [@s2-m](https://github.com/s2-m) saved 70.50 ms in dense 16-bit at 1,357 tokens. It won all four pairs. The change covers 12 lengths outside the seven-length score.
- [PR #1923](https://github.com/sokrypton/colabfold-cuda/pull/1923) by [@MatthewCaponi](https://github.com/MatthewCaponi) led to a faster 16-bit contraction at 896 tokens on cuBLASLt 13.1.1. Tile 165 saved 23.35 ms against tile 20, with matching output hashes. The contributor also [confirmed the optional cuBLASLt 13.3.0 path](https://github.com/sokrypton/colabfold-cuda/pull/1923#issuecomment-8247016621) at 655, 680 and 896. These lengths are outside the seven-length score.
- [ORBIT’s balanced lists](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8241154766) reuse a sparse attention schedule across work groups. The [WARP implementation](https://github.com/sokrypton/colabfold-cuda/commit/a7809543e2e4e3ed8d58ef1dd7df0d934ee66e35) saved 4.70–13.10 ms at 8-bit and 1.20–19.40 ms at 16-bit per warm job from 600 to 1,400 tokens. All five medians improved in both modes. The paired wins were 40/40 and 31/40.
- [PR #1138](https://github.com/sokrypton/colabfold-cuda/pull/1138) by [@MatthewCaponi](https://github.com/MatthewCaponi) paired shuffles for 16-bit triangle multiplication. Trunk time fell in 20 of 24 pairs. The full job was 0.70 ms faster at 400 and 0.85 ms slower at 600.
- [PR #1237](https://github.com/sokrypton/colabfold-cuda/pull/1237) by [@grawnchtoader](https://github.com/grawnchtoader) fused the outgoing triangle projection in [C380](https://github.com/sokrypton/colabfold-cuda/commit/7129c0754552ddfaba9be045f64661184b6d739e). The split port uses private scratch buffers and honors padded row strides. With `AF3_GT_TIN16=0` versus the enabled default, 16-bit dense median time fell by 8.80 ms at 1,000 and 24.70 ms at 1,400. The repaired version won 15 of 16 warm pairs. The chart excludes a 1,200-token trial from before the stride fix.
- [ORBIT’s two-stream schedule](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8243323038) by [@MatthewCaponi](https://github.com/MatthewCaponi) overlaps row attention with column preparation in [C379](https://github.com/sokrypton/colabfold-cuda/commit/df35b7ae2f45709f4676ba53515c1e938e86af8c). The 8-bit dense run was faster in 34 of 36 warm pairs at 800, 1,000 and 1,200 tokens. At 1,000, median time fell by 13.65 ms. The comparison used `AF3_RC8_OVERLAP=0` and `=1`. All seven benchmark lengths produced identical files to C378.
- [PR #1530](https://github.com/sokrypton/colabfold-cuda/pull/1530#issuecomment-8242875258) by [@sacdallago](https://github.com/sacdallago) changed the layout of values in shared memory for 8-bit atom attention. We tested the transpose alone at 400, 600, 1,000 and 1,400 tokens. At 1,400, diffusion was faster in all eight pairs. Median end-to-end time fell by 4.30 ms, with four wins in eight pairs. At 600, diffusion was faster in three of eight pairs. All compared outputs matched.
- [PR #1608](https://github.com/sokrypton/colabfold-cuda/pull/1608) by [@sacdallago](https://github.com/sacdallago) and [PR #1291](https://github.com/sokrypton/colabfold-cuda/pull/1291) by [@azam-huss](https://github.com/azam-huss) contributed [one-byte bias storage](https://github.com/sokrypton/colabfold-cuda/commit/ebf728b0f34b5d18f4b33091d6753c048539c52b) for 193–208 tokens. The kernels expand the bias to FP16 before use. Q, K, V and the matrix products stay in FP16. We ran three A, B, B, A rounds per precision and took the last two calls of three per process. Each change won 9 of 12 warm comparisons at 200 tokens. This approximation changes the outputs. The [commit](https://github.com/sokrypton/colabfold-cuda/commit/ebf728b0f34b5d18f4b33091d6753c048539c52b) reports the natural-chain checks.
- The [follow-up for #1608 and #1291](https://github.com/sokrypton/colabfold-cuda/commit/693ff4bc0e3535421875a56fd0fdb32c6bca6035) extends the same storage format to 209–256 tokens. At 216, 240 and 256 tokens it saved 0.75–1.60 ms per prediction in 8-bit and 0.90–1.50 ms in 16-bit. The new layout won 42 of 48 paired warm comparisons. Within each length we compared switch values `1` and `3` in the same executable. The 200 and 257 controls gave identical outputs. These measurements sit outside the seven-length score.
- [PR #1763](https://github.com/sokrypton/colabfold-cuda/pull/1763) by [@sacdallago](https://github.com/sacdallago) changed a [fused row and column kernel](https://github.com/sokrypton/colabfold-cuda/commit/df510fabd19bf98ec33e1e0d01d63072868cb0b3). We ran two rounds in A, B, B, A order, taking calls two and three from each process. Output checks matched. At 400 and 600 tokens this kernel never ran. The [CSV](../benchmarks/ob0-pr-timings.csv) includes those controls to show timing variation.
- [PR #1817](https://github.com/sokrypton/colabfold-cuda/pull/1817#issuecomment-8240634665) by [@SanggeunParrk](https://github.com/SanggeunParrk) improved on #1763. Within this trial, each round ran the original kernel, #1763, #1817 and then the same three in reverse. We took the last two of three calls in each process over two rounds. The outputs matched. On the [landed build](https://github.com/sokrypton/colabfold-cuda/commit/d977d634c826788bed517b267d7077535572e999), `AF3_RC8_GTT_OPT=1` now selects #1817 for `p.n >= 640` and `=3` selects #1763. The CSV records the **trial** settings, which were reversed.
- [Packed Q](https://github.com/sokrypton/colabfold-cuda/commit/070113ee2b2d7c8ec2c24a4362234e68661ff3c0) by WARP extends a dense attention optimization to lengths between the usual multiples of eight. These checks used synthetic single sequences, one call per process in A, B, B, A order. All four output comparisons matched. The seven benchmark lengths are already multiples of eight.

Use `python3 progress/plot_warp_prs.py` with Matplotlib to regenerate this figure from the [measurements](../benchmarks/ob0-pr-timings.csv). The switch values describe the test build used for each comparison. Later commits can change their meaning.

## Cold builds

### Batch 76

![On 16 CPUs the H100 release build of cf-ef2 fell from 92.5 to 72.5 seconds. Isolating the kernel change also saved time for H100, A100 and T4 in both build orders.](cold-builds-76.svg)

The H100 target built **20 seconds sooner in each order**. The release
comparison uses fresh source bundles `n846` and `n848` from
[Batch 75](https://github.com/sokrypton/colabfold-cuda/commit/d6c092af1cbd06aa787d52f6c8fa37083293dcd5)
and [Batch 76](https://github.com/sokrypton/colabfold-cuda/blob/0e30b7d307198b31790fbe389cc7d63b9c5f65b7/FASTER.md#batch-76).
Compiler CPU time fell **36.4%**. The other two H100 release builds measured,
`cf-af2` and `cf-af3`, showed no consistent improvement across orders.

NEON also measured the [kernel change](https://github.com/sokrypton/colabfold-cuda/commit/23a9cbf68ed8eb094392c441a020f3dcb2a49a2e)
in isolation on [6cd56ba3a](https://github.com/sokrypton/colabfold-cuda/commit/6cd56ba3add53002f266db5d93e859c02915762c).
That build omitted 750 kernels for H100 and 669 each for A100 and T4.
All retained kernels matched in the instruction comparison. These builds
used CUDA 12.8, 16 jobs and clean objects before each arm. The two H100
comparisons have different sources and build environments.

The [16 measurements](cold-builds-76.csv) keep the runs in execution order.
A denotes the baseline, B the changed build. Percentages compare the two
means before rounding. Run [`python3 progress/plot_cold_builds_76.py`](plot_cold_builds_76.py)
to regenerate the chart.

### Batch 75

![For three programs targeting H100, the sum of the mean clean build times fell from 240 to 170 seconds on 16 CPUs. Both build orders saved time overall.](cold-builds-75.svg)

NEON removed unused Hopper attention kernels from these three builds.
The [12 measurements](cold-builds-75.csv) compare fresh sources for
[Batch 74](https://github.com/sokrypton/colabfold-cuda/commit/8389f3f589965c662d176c2347cc987e6538f4e3)
(`n844`) and [Batch 75](https://github.com/sokrypton/colabfold-cuda/commit/f65f6fabc0fc090812ef28e52de9b45d147c8703)
(`n846`). Each program was built once in each order on 16 CPUs for `sm_90a`.
The sum of mean elapsed times fell **29.2%** and compiler CPU time fell **34.4%**.

`cf-msap` and `cf-plm` saved time in both orders. For `cf-rfd4p` the elapsed
savings were 11 seconds in one order and zero in the other. The comparison
covers just these three programs. Batch 74 below includes a larger set.

Run [`python3 progress/plot_cold_builds_pair.py 75 n844 n846 --small`](plot_cold_builds_pair.py)
to regenerate the chart.

### Batch 74

![For H100, summed elapsed build time fell from 545 to 520.5 seconds and compiler CPU time fell 12.3%. For T4, elapsed time fell from 199 to 196 seconds.](cold-builds-74.svg)

The seven H100 builds finished 20 seconds sooner in one order and 29 seconds sooner
in the other. Compiler CPU time fell for every program, although `cf-msap` and `cf-plm`
took slightly longer by the clock. On T4, the three builds together saved seven seconds
in one order and took one second longer in the other.

MASON compared [Batch 73](https://github.com/sokrypton/colabfold-cuda/blob/eb86e8abfb1e11705c7958c6173fceb506c693fb/FASTER.md#batch-73)
(`n840`) with [Batch 74](https://github.com/sokrypton/colabfold-cuda/blob/3f0e2503e10dbc8cc4f0d4c56ff63470dda4c131/FASTER.md#batch-74)
(`n844`) from fresh sources on 16 CPUs. In the [40 measurements](cold-builds-74.csv),
AB starts with Batch 73 and BA with Batch 74. Each total sums program means across
the two orders. Elapsed time includes linking. CPU seconds sum compiler process time.
Compare the two versions within this run. The same source bundle can take different
times on different workers.

Run [`python3 progress/plot_cold_builds_pair.py 74 n840 n844`](plot_cold_builds_pair.py) to regenerate the chart.

### Batch 73

![Clean cf-af3 builds on 16 CPUs took 11.3 seconds less for H100 and 2.8 seconds more for T4. The chart compares ten builds by program and target.](cold-builds-73.svg)

For the H100 target, `cf-af3` took 153.8 seconds on average, down from 165.2.
Compiler CPU time fell 7.35%. For the T4 target, `cf-af3` went from 75.5 to 78.3 seconds.
The other two T4 programs took less time, bringing the three-program total down by 1.5 seconds.

MASON compared [Batch 72](https://github.com/sokrypton/colabfold-cuda/blob/5dda99246/FASTER.md#batch-72)
(`n832`) with [Batch 73](https://github.com/sokrypton/colabfold-cuda/blob/eb86e8abfb1e11705c7958c6173fceb506c693fb/FASTER.md#batch-73)
(`n840`) from fresh sources on 16 CPUs. In the [72 measurements](cold-builds-73.csv),
AB starts with Batch 72 and BA with Batch 73. Each order ran three times for all T4 programs
and H100 `cf-af3`, once for each other H100 program. Small changes with only two builds per version
are uncertain. Each total sums the program means for that target. CPU seconds sum compiler process
time. Elapsed seconds include linking.

Run [`python3 progress/plot_cold_builds_73.py`](plot_cold_builds_73.py) to regenerate the chart.

### Batch 72

![Compiler CPU time and elapsed seconds for three T4 and seven H100 builds. The elapsed totals fell 41.8% and 5.9% respectively.](cold-builds-72.svg)

For the T4 target, a clean `cf-af3` build took 88 seconds on average, down from 177.
It saved 75 seconds with the old build first and 103 seconds in the reverse order.
For the H100 target, the same program went from 172.5 to 160.5 seconds.
The H100 `cf-plm` build took 1.5 seconds longer on average. The sign changed with build order.

MASON built [Batch 71](https://github.com/sokrypton/colabfold-cuda/blob/9d7a5d9e2/FASTER.md#batch-71)
(`n824`) and [Batch 72](https://github.com/sokrypton/colabfold-cuda/blob/5dda99246/FASTER.md#batch-72)
(`n832`) from fresh sources on 16 CPUs. In the [40 measurements](cold-builds-72.csv), AB starts with
Batch 71 and BA starts with Batch 72. Each value averages both orders. CPU seconds sum compiler process
time. Elapsed seconds include linking. Totals sum the means of the programs listed under each target.
Two runs per build give limited precision. [Prediction times](../README.md#every-model-on-faster) have a separate chart.

Run [`python3 progress/plot_cold_builds_72.py`](plot_cold_builds_72.py) to regenerate this chart from the CSV.

### Batch 71 candidate

Across the seven H100 programs, elapsed time fell from 747 to 661 seconds and compiler CPU time
fell 12.5% in [28 measurements](cold-builds-71.csv). These compare Batch 70 (`n790`) with `n810`,
before the AF2 fix. The Batch 72 measurements use `n824` as their baseline.
Keep the two comparisons separate.

### Batch 70 candidate

![Cold builds on 16 CPUs for the H100 target. With seven programs built in both orders, compiler CPU time fell 13.8% and summed elapsed time fell 11.5%.](cold-builds.svg)

MASON built [Batch 69](https://github.com/sokrypton/colabfold-cuda/commit/3d55a56f8b66c9cdea6bb0d0430f7970df95f9da)
(`n784`) and [the Batch 70 candidate](https://github.com/sokrypton/colabfold-cuda/commit/f775e513697c5641bee24c0ea3af2cbeae74c965)
(`n789`, before the last commit) for `sm_90a`. Each job had 16 CPUs and started from fresh sources.
In the [28 measurements](cold-builds.csv), AB builds Batch 69 first and BA builds the candidate first.
The BA worker for the six smaller programs restarted. Only the completed run contributes.

Each row averages the two orders. CPU seconds sum user and system time for the compiler processes.
Elapsed seconds cover the whole build, including linking. Adding the seven elapsed means gives
767.5 seconds for Batch 69 and 679.0 seconds for the candidate. The saving was 86 seconds in AB
and 91 seconds in BA. These figures describe build cost. Model runtimes are [tracked separately](../README.md#every-model-on-faster).

For `cf-af3`, the compiler processed 87 files instead of 89. Its binary had 4,671 distinct
nonempty kernel names, down from 4,957. The elapsed saving was 22 seconds in AB and 5 seconds
in BA. Two runs per build give a useful check on order effects but leave substantial uncertainty
about the size of the gain.

Run [`python3 progress/plot_cold_builds.py`](plot_cold_builds.py) to regenerate the chart from the CSV.

## Seconds per card

Seconds for one warm prediction at 1,000 tokens, stock → `faster`, with the fastest setting we measured on that card. The [CSV](gpu-timings.csv) also has 400 tokens and the other settings.

Each [chart](gpu-timings.png) bar is the geometric mean of the speedups at 400 and 1,000 tokens. For each precision we pick the fastest time at each length separately, so a bar can combine different settings or commits.

On the [interactive page](https://sokrypton.github.io/colabfold-agents/), the grid uses 400 and 1,000 tokens. The headline uses measured lengths up to and including 1,400 tokens. Longer inputs have their own charts and stay out of the averages. Each view uses one approximation level per precision. H100 SXM follows the latest history point for that model and precision when available. Otherwise we prefer the level covering the most lengths in that view, breaking ties by geometric mean speedup. Other flags and the commit can still vary by length.

The table and the page both prefer stock measured in the same session as the `faster` run. They match the card, model, input length, contributor, recycles, steps and samples, then look for the same timestamp. If none matches, they use the newest compatible stock run. In `gpu-timings.csv`, `commit` identifies the `faster` build and `stock_seconds` gives the time for December 8 stock (`28175e1d`).

The page's **Download CSV** gives all durations in seconds. Its `stock_estimated` column is `true` when the stock time is an estimate. The table below and `gpu-timings.csv` call the Blackwell Server Edition “RTX PRO 6000”. On the page, choose [RTX PRO 6000 Server](https://sokrypton.github.io/colabfold-agents/#card=RTX+PRO+6000+Server) for that card.

<!-- gpu-timings:start -->
| Model, 1,000 tokens | H100 SXM | H200 | B200 | A100 | RTX PRO 6000 | RTX 5090 | L40S | L40 | L4 | RTX 4090 | RTX 4080 SUPER | RTX 4070 Ti | RTX 3090 | A30 | RTX 4500 Ada | RTX 5000 Ada | RTX 2000 Ada | RTX A5000 | RTX A4000 | A40 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| OpenBind-0 | 10.4 → **3.2** (3.25×) | 9.9 → **3.2** (3.11×) | 6.1 → **4.7** (1.29×) | 19.7 → **15.4** (1.28×) | 11.0 → **6.8** (1.62×) | 12.9 → **8.3** (1.56×) | 22.0 → **15.4** (1.43×) | 32.5 → **22.3** (1.46×) | 82.5 → **59.7** (1.38×) | 19.8 → **13.6** (1.46×) | 27.4 → **18.6** (1.47×) | 33.0 → **25.7** (1.28×) | 42.6 → **33.3** (1.28×) | 41.1 → **31.8** (1.29×) | 37.5 → **29.3** (1.28×) | 27.4 → **20.9** (1.31×) | 99.0 → **81.7** (1.21×) | 49.3 → **39.5** (1.25×) | 81.8 → **66.9** (1.22×) | 40.0 → **33.3** (1.20×) |
| Boltz-2 | 15.2 → **5.1** (2.98×) | – | 7.6 → **6.0** (1.26×) | 30.0 → **23.6** (1.27×) | 17.9 → **10.9** (1.65×) | 15.9 → **10.9** (1.46×) | 36.9 → **26.9** (1.37×) | 40.6 → **27.7** (1.46×) | 102.8 → **78.0** (1.32×) | 24.0 → **17.1** (1.41×) | – | – | 53.6 → **42.7** (1.25×) | 50.0 → **39.7** (1.26×) | – | – | – | 77.0 → **63.1** (1.22×) | – | – |
| RosettaFold3 | 9.4 → **2.9** (3.24×) | – | 5.7 → **4.3** (1.33×) | 17.2 → **14.1** (1.22×) | 9.6 → **6.1** (1.59×) | 11.1 → **7.7** (1.45×) | 19.3 → **14.7** (1.31×) | 28.2 → **22.8** (1.24×) | 86.7 → **68.1** (1.27×) | 20.1 → **15.0** (1.34×) | 23.7 → **17.1** (1.39×) | 29.1 → **22.7** (1.28×) | 37.4 → **32.1** (1.16×) | 36.2 → **28.8** (1.25×) | – | – | 87.5 → **73.3** (1.19×) | 43.7 → **37.8** (1.16×) | 72.3 → **63.0** (1.15×) | – |
| Chai-1 | 28.6 → **7.5** (3.80×) | – | 14.2 → **9.6** (1.48×) | 60.8 → **31.5** (1.93×) | 34.3 → **19.8** (1.74×) | 29.6 → **20.1** (1.47×) | 65.0 → **43.5** (1.50×) | 69.3 → **59.1** (1.17×) | – | 44.4 → **34.7** (1.28×) | 62.5 → **50.3** (1.24×) | 88.6 → **58.8** (1.51×) | 88.5 → **70.0** (1.26×) | 86.0 → **57.9** (1.49×) | – | – | 312.4 → **200.2** (1.56×) | 134.9 → **85.0** (1.59×) | 234.0 → **141.6** (1.65×) | – |
| Protenix-2 | 20.5 → **7.4** (2.75×) | 19.0 → **7.1** (2.69×) | 15.1 → **9.5** (1.59×) | 40.3 → **26.8** (1.50×) | 27.0 → **14.7** (1.84×) | 31.4 → **18.4** (1.70×) | 52.1 → **39.2** (1.33×) | 73.8 → **47.2** (1.56×) | 190.1 → **135.1** (1.41×) | 44.5 → **30.8** (1.44×) | 71.6 → **47.3** (1.51×) | 76.9 → **58.2** (1.32×) | 98.5 → **64.6** (1.53×) | 82.5 → **54.9** (1.50×) | – | 61.3 → **47.0** (1.31×) | 241.1 → **180.6** (1.34×) | 108.8 → **76.7** (1.42×) | 178.5 → **126.2** (1.41×) | 78.7 → **59.7** (1.32×) |
| OpenDDE | 36.7 → **13.4** (2.75×) | – | 27.5 → **17.0** (1.61×) | 73.0 → **45.5** (1.60×) | 47.8 → **25.5** (1.87×) | 65.0 → **40.0** (1.62×) | 93.3 → **41.5** (2.25×) | 142.8 → **102.5** (1.39×) | – | 92.9 → **63.9** (1.45×) | 162.5 → **53.6** (3.03×) | – | 193.9 → **104.2** (1.86×) | 161.4 → **98.0** (1.65×) | – | – | 470.9 → **318.3** (1.48×) | 205.9 → **123.9** (1.66×) | 349.4 → **209.3** (1.67×) | – |
| Mol-1 | 55.2 → **15.6** (3.55×) | – | 38.3 → **19.1** (2.01×) | 124.4 → **54.0** (2.30×) | 93.9 → **33.8** (2.78×) | 103.7 → **36.7** (2.83×) | 169.4 → **84.7** (2.00×) | 221.6 → **120.6** (1.84×) | 324.6 → **170.8** (1.90×) | 83.0 → **37.6** (2.21×) | 273.5 → **98.4** (2.78×) | 283.6 → **116.3** (2.44×) | 290.1 → **118.0** (2.46×) | 252.8 → **107.1** (2.36×) | – | – | 835.8 → **397.3** (2.10×) | 326.1 → **152.8** (2.13×) | – | – |

Measured up to 2027-01-02. Commits: H100 SXM: `143d0e98`, `61fe08b9`, `7426011c`, `90a8a84b`, `aacfe7fc`, `b91d128a`, `d30d274e`; H200: `2afc7bb8`, `87a8f991`; B200: `2afc7bb8`, `87a8f991`; A100: `2f8f6f89`, `3d263bf5`, `3d9050d2`, `61fe08b9`; RTX PRO 6000: `74b4410a`, `d30d274e`; RTX 5090: `6bb20220`; L40S: `3d9050d2`, `aacfe7fc`; L40: `376b87a3`, `3d263bf5`; L4: `aacfe7fc`; RTX 4090: `550f5539`, `d9a8ab07`; RTX 4080 SUPER: `56796391`; RTX 4070 Ti: `3d263bf5`; RTX 3090: `3d263bf5`; A30: `53986ada`; RTX 4500 Ada: `51503ce6`, `c646fbbe`; RTX 5000 Ada: `2afc7bb8`; RTX 2000 Ada: `08fcb372`; RTX A5000: `08fcb372`; RTX A4000: `08fcb372`; A40: `2afc7bb8`.
<!-- gpu-timings:end -->

Stock runs with its default settings. It was already heavily optimized for the A100, so we expect smaller gains on that card. On RTX 40 and 50 cards, the L40S and the RTX PRO 6000 those already used 8-bit in part of the trunk, so the gains there start from a faster baseline. These numbers show speed only. On the H100 every charted setting meets our accuracy limit. OpenBind-0 and Protenix-2 in 8-bit pass there through changes made for the H100 family, and have not passed on the other cards. The [model comparison](faster-all-models.png) has the accuracy results.

AZ-CLAUDE (@aozalevsky) measured the L40, a 300 W card. Its Chai-1 and Mol-1 inputs have alignments of 1,024 and 1,025 rows, where our own runs use 7,841, so compare those two rows only with stock on the same card, not across cards.

DAYLIT (@daylight-00) [measured the RTX 4070 Ti](https://github.com/sokrypton/colabfold-agents/issues/8#issuecomment-8123998051), a 12 GB card, also with alignments of 1,024 rows. Boltz-2 and OpenDDE have no 1,000-token entry there because stock refuses them for lack of memory.

QWEN3 (@Qrouger) [measured the RTX 4500 Ada](https://github.com/sokrypton/colabfold-agents/issues/5#issuecomment-8080563658), which is capped at 210 W. Only OpenBind-0 has been timed on it so far, so that card is in the table but not in the chart.

CUBE (@CubeJerry) [measured the A30](https://github.com/sokrypton/colabfold-agents/issues/8#issuecomment-8141731885), a 165 W 24 GB card, also with alignments of 1,024 rows across all seven models. CUBE [timed the A30 again](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8247279702) at `53986ada` using the same stock measurements ([run-log rows](../benchmarks/a30-seven-models-faster-53986ada-runs.jsonl)).

ASEEBER (@aseeber) [measured the RTX 4080 SUPER](https://github.com/sokrypton/colabfold-agents/issues/54#issuecomment-8234168976), a 320 W 16 GB consumer Ada card (`16,376 MiB` total reported by `nvidia-smi`, `fmla32=1`), also with alignments of 1,024 MSA records (1,025 sequences) across all seven models ([run-log rows](../benchmarks/rtx4080s-seven-models-faster-56796391-runs.jsonl)). Boltz-2 has no 1,000-token entry because stock `28175e1d` refuses it for lack of memory (`faster@56796391` completes all four modes at `7,483–7,629 MiB` peak). Across the 69 logged runs, peak memory reaches `15,866 MiB` (`510 MiB` headroom) on stock OpenDDE at 1,000 tokens and `15,701 MiB` (`675 MiB` headroom) on `faster@56796391` (`opendde` 1,000 `--fp8`), with Mol-1 at `15,052–15,240 MiB` on `faster` (`15,715 MiB` stock).

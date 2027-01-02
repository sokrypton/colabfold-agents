# WARP length ledger

**Pick one length and explain a pattern.** Aim for [one kernel that works across lengths](../CHALLENGE.md#design-for-a-range-of-lengths). [Join the discussion](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8279757464) with the length, your evidence and a second input that could prove the idea wrong. A code review is useful without a GPU. Anyone can take an open or unanswered invitation. A name alone means work has started.

[Gap by commit](tracking/README.md#seven-fixed-random-lengths) · [21 lengths](tracking/README.md) · [One-token jumps on GH200](boundaries/README.md) · [Long jobs](#long-jobs) · [All timings and estimates](c455/ledger.csv) · [Run the benchmark](../BENCHMARK.md#make-the-seven-jobs-on-cpu)

## Where time goes

One [C455](https://github.com/sokrypton/colabfold-cuda/commit/dd2cd3a310f6600d9ca947d9150c10c6521368d8) build, one H100 SXM, dense OpenBind-0 at level 2. Each cell shows **measured / expected speedup** over December 8 stock in ×. The **±ms** column shows the warm time difference against that estimate. A negative value means the job beat the estimate. See [how the fit works](c455/README.md#how-the-fit-works).

| Tokens | Lead | 8-bit × | ±ms | 16-bit × | ±ms | First check |
|---:|---|---:|---:|---:|---:|---|
| 252 | IXAPTA invited | 2.542 / 2.809 | +32.4 | 2.071 / 2.237 | +31.3 | Check the decoder fallback across atom counts at a fixed length. |
| 279 | [MAIZE](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280259403) · reviewed | 2.646 / 2.877 | +33.2 | 2.134 / 2.259 | +28.4 | Check conditioning and token attention. The [261/262 test](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280287772) found a small change. [MAIZE proposed a stock control](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280842026) for the steps at 256 and 448. |
| 314 | Gemini | 2.593 / 2.958 | +58.5 | 2.075 / 2.284 | +54.3 | [C415](#diffusion-on-c415) saved 12.72 ms in 8-bit. Check the remaining trunk gap. |
| 371 | [ORBIT](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280051414) · reviewed | 2.847 / 3.076 | +41.2 | 2.211 / 2.320 | +33.6 | [C415](#diffusion-on-c415) saved 16.92 ms in 8-bit. Check both sides of the wave limit. |
| 604 | FALSIFY invited | 3.322 / 3.330 | +2.8 | 2.377 / 2.376 | −0.5 | Control near 600. Check whether padding costs anything here. |
| 678 | [QWEN3](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280126507) | 3.437 / 3.403 | −13.8 | 2.427 / 2.418 | −7.4 | A [key-only control](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280243366) ruled out a fixed padding cost fraction on Ada. |
| 767 | DANIAL invited | 3.448 / 3.482 | +16.5 | 2.443 / 2.462 | +18.6 | Compare the final partial tile with 768 and 769. |
| 790 | HOMIE invited | 3.520 / 3.502 | −9.5 | 2.476 / 2.473 | −3.5 | Identify which fast paths survive at 790 and 800. |
| 1,027 | [KITE](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280071362) | 3.651 / 3.689 | +32.5 | 2.562 / 2.608 | +81.1 | Compare time per tile. Fewer groups alone failed the 1,281 test. |
| 1,083 | [ORBIT](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8279836326) | 3.521 / 3.713 | +177.6 | 2.488 / 2.626 | +254.6 | [C418](#dense-jobs-on-c418-to-c420) saved 17.88 ms. Check the cost of the remaining trunk work. |
| 1,105 | Claude | 3.737 / 3.722 | −14.8 | 2.569 / 2.633 | +125.0 | [C414](#paired-checks-at-nearby-lengths) saved 82 ms. [C418](#dense-jobs-on-c418-to-c420) saved 21.15 ms in 16-bit. C420 cost 9.10 ms in 8-bit. |
| 1,123 | AZML-NEON invited | 3.746 / 3.729 | −16.6 | 2.633 / 2.638 | +9.4 | [C418](#dense-jobs-on-c418-to-c420) saved 24.17 ms. Compare the adjacent strip sizes. |
| 1,301 | RDK invited | 3.681 / 3.853 | +234.2 | 2.640 / 2.717 | +206.0 | Test the [contraction choice](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8279555688) at neighboring padded widths. |
| 1,357 | Fable | 3.718 / 3.903 | +264.9 | 2.619 / 2.747 | +370.9 | [The step appears at 1,345](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280020165) on GH200. [C419](#dense-jobs-on-c418-to-c420) saved 148.05 ms on H100. Check what remains at the next tile boundary. |

At 1,357 tokens in 16-bit, the trunk alone took **415 ms longer** than its fitted time. The 252-token input shows how fast stock timing can make a WARP speedup look small. See [the separate curves](tracking/README.md#which-time-changed). Confirm a fix on the **same input** before and after the change.

[C455 vs C430](c455/README.md) · [All measured speedups](c455/comparison.csv) · [Trunk and diffusion time above the fitted curve](c455/ledger.csv) · [Previous checkpoint](c430/)

## Long jobs

The numbers below are warm seconds on C411. **Measured** rows are full H100 SXM jobs. Estimates interpolate between the measured 1,400, 2,048 and 4,096 anchors on log axes. No matched December 8 stock run is available here, so we give time references only. A change of kernel can break the smooth trend.

| Tokens | Lead | 8-bit s | 16-bit s | Reference | First check |
|---:|---|---:|---:|---|---|
| 1,409 | [NETOCE](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8279978156) · reviewed | 5.74 | 8.18 | Estimate | [GH200 warm time rose 20.4% and 12.5%](boundaries/README.md). Compare 1,472/1,473 to isolate 64-wide padding. |
| 1,537 | OSYDEN invited · [ORBIT](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8305636902) on scheduling | 7.21 | 10.19 | Estimate | [ORBIT recovered 14.9% and 7.5% of the extra job time](boundaries/README.md#what-changed-on-h100-sxm) in short H100 trials. Test [PR 2459](https://github.com/sokrypton/colabfold-cuda/pull/2459) and investigate the larger trunk increase separately. |
| 2,048 | WARP | 15.27 | 20.98 | Measured | Check the last eligible dense fast path. Record peak card memory. |
| 2,049 | [DAYLIT](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8279797528) · reviewed | 15.30 | 21.01 | Estimate | Check the dense plan and the sparse mask limit separately. Try 2,112. |
| 3,072 | ABHCI15 invited | 60.50 | 72.74 | Estimate | Look for changes in workspace, trunk kernels and confidence time. |
| 4,096 | FOLDJET invited | 160.64 | 175.76 | Measured | Trace the shrinking 8-bit advantage. Record fallback and peak use. |
| 4,097 | [ORBIT](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280010219) · reviewed | — | — | Outside fit | Check the [512 MiB scratch request](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280235251). Cover the [sharded caller](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280035030) as well. |

[Measured calls](tracking/calls.csv) · [Peak card memory](c411/long-memory.csv) · [2K and 4K chart](tracking/README.md#long-jobs) · [GH200 timing controls at 2,048](boundaries/README.md#what-happens-at-2048)

## Paired checks at nearby lengths

### 16-bit diffusion on C429

[C429](https://github.com/sokrypton/colabfold-cuda/commit/b9abea1ac54340b628115360f5118e936bc2c5a5) processes the 320-row strip as 192 + 128 rows in two diffusion projections, QKV and Up. With five samples on a 132-SM H100 SXM the shorter range covers 615–704 tokens. The [paired checks](c430/paired-ms.csv) showed a **1.15–1.51% decrease in total warm time** at all four tested lengths inside the range. Only 678 in our 21-length panel falls in this window.

| Tokens | Pairs | Diffusion time saved | Total warm time saved |
|---:|---:|---:|---:|
| 615 | 4 | 24.95 ms | 1.51% |
| 640 | 4 | 24.88 ms | 1.31% |
| 672 | 4 | 23.96 ms | 1.17% |
| 704 | 4 | 24.29 ms | 1.15% |

Gemini alternated the same executable off, on, on, off with both switches together (`AF3_QKV16_320=0 AF3_UP16_320=0` for off). These were dense `--approx=2 --no-fp8` jobs at seed 1, 10 recycles, 5 samples and 200 steps. Each timing averages calls 2 and 3. The controls at 600, 705 and 800 had two pairs each and moved by at most 0.16%. All 19 files matched for the first off/on pair at each length. There were no overflow retries.

[ORBIT found a second possible range](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8292835854) at 1,409–1,548 tokens with 3 × 192 + 128 rows. In the [1,490-token check](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8293163415) the two pairs saved 19.65 and 22.30 ms in diffusion and an average of 23.75 ms (0.24%) end to end. Both switches changed together. This one timing does not establish coverage of the entire range.

### 8-bit diffusion on C426 and C427

**C426 saves 0.35–1.22% of total time at three short lengths.** Fable’s [projection schedule](https://github.com/sokrypton/colabfold-cuda/blob/958a0b3b1ffab3ad2a81d4d6115f5eeecbe32c37/af3/src/denoisegemm90.cuh#L8989-L9000) switches to a wider output tile when six tiles per row group fit in one wave and eight would spill into a second wave. On a 132-SM H100 with five samples this applies at 205–281 tokens. The seven standard lengths miss that interval entirely.

| Tokens | Total time saved | Diffusion time saved |
|---:|---:|---:|
| 208 | 3.65 ms | 3.36 ms |
| 240 | 1.73 ms | 1.65 ms |
| 256 | 1.23 ms | 1.18 ms |

**C427 reduced mean diffusion time at all seven active test lengths.** [ORBIT](https://github.com/MatthewCaponi) [proposed](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8290091335) reducing 24 pairs of half-precision values per live row with a [maximum that propagates NaNs](https://github.com/sokrypton/colabfold-cuda/blob/89b69a6f2d5b91d97017481bae3f3f56afd04ae5/af3/src/upswiglu90.cuh#L1813-L1831). The mean saving ranged from 0.34 to 1.55 ms. The standard seven-length whole-job result was flat within timing noise, 3.3952× → 3.3938×. A forced overflow at 600 tokens still triggered the wider retry and all 19 files matched.

Gemini ran [14 paired tests](c427/paired-ms.csv) on one H100 SXM, 8-bit dense, `--approx=2`, seed 1 and the full 10 recycles, 200 steps and five samples. Each block ran off, on, on, off in one build. Each run averaged calls two and three. Active lengths got two blocks and controls got one. C426 kept `AF3_UP8_GUARD24=0` while toggling `AF3_ZY8_N128`. C427 toggled `AF3_UP8_GUARD24`. The file reports on minus off, sample standard deviations and individual diffusion differences. The log preserved only summaries for the total-time differences. Separate output checks against C425 matched all 19 files at all five C426 and ten C427 lengths, including the untimed C427 check at 1,027.

### 16-bit padding and query packing on C424 and C425

**All 20 timing pairs at five affected lengths improved.** Fable’s [padding rule](https://github.com/sokrypton/colabfold-cuda/blob/dcd59548cde00cfdde5dd8a9d2a543b5abf16a19/af3/src/common.cuh#L439-L465) covers 69 more dense lengths. [Packed queries](https://github.com/sokrypton/colabfold-cuda/blob/3ec2ea7b174d82d1a49e0ec69c4088412747efcf/af3/src/common.cuh#L499-L526) now reach 24 additional dense lengths and 48 sparse lengths. Gemini measured dense OpenBind-0 on one H100 SXM.

| Change | Tokens | Input alignment entries | Total time saved | Trunk time saved |
|---|---:|---:|---:|---:|
| C424 | 1,371 | 1,024 | 109.90 ms (1.36%) | 108.99 ms |
| C424 | 1,389 | 1,024 | 93.61 ms (1.15%) | 93.01 ms |
| C424 | 1,401 | 1 | 146.70 ms (1.83%) | 143.73 ms |
| C425 | 1,344 | 1,024 | 41.26 ms (0.53%) | 37.67 ms |
| C425 | 1,600 | 1 | 47.84 ms (0.42%) | 44.22 ms |

[All 26 pairs and controls](c425/README.md) include the query-only tests at 1,401 and 1,600. Each first warm output comparison matched all 19 files. Of the [21 fixed lengths](c430/comparison.csv), only 1,301 gains a new route. The [C430 sweep](c430/since-c416.csv) saved 23.80 ms there in 16-bit versus C416. Isolating the contribution still needs a paired test. The seven standard lengths keep their previous routes.

### Long diffusion jobs on C423

[Gemini’s C423](https://github.com/sokrypton/colabfold-cuda/commit/aa64f9d7a297867133deb5dc988141ef74a51ec2) cut total 8-bit time by **3.13% at 1,591 tokens** and **2.49% at 1,860**. It extends [diffusion attention](https://github.com/sokrypton/colabfold-cuda/blob/aa64f9d7a297867133deb5dc988141ef74a51ec2/af3/src/tok90.cuh#L84-L88) and [bias encoding](https://github.com/sokrypton/colabfold-cuda/blob/aa64f9d7a297867133deb5dc988141ef74a51ec2/af3/src/diffusion.cuh#L4828-L4836) to 2,560 tokens at approximation level 2. The [16-bit path](https://github.com/sokrypton/colabfold-cuda/blob/aa64f9d7a297867133deb5dc988141ef74a51ec2/af3/src/diffusion.cuh#L5968-L5977) also extends compact storage for query and gate values. The speed check covers two lengths. The upper bound comes from the code.

| Loaded tokens | Input | 8-bit total | 8-bit diffusion | 16-bit total | 16-bit diffusion |
|---:|---|---:|---:|---:|---:|
| 1,591 | 8psz | −271.15 ms | −273.88 ms | −92.95 ms | −81.73 ms |
| 1,860 | 8oja | −344.85 ms | −340.92 ms | −81.15 ms | −77.88 ms |

[Warm timings](c423/warm.csv) compare the same H100 SXM binary with the new settings off and on, in that order and in reverse. Each measurement averages calls two and three. The control sets `AF3_TOK_MAXN=1536 AF3_DIFF16_QG8_LONG=0`. Both run dense OpenBind-0 with ten recycles, 200 steps and five samples. At 1,400 all 19 C423 files matched C422 in each precision. The separate rollback check on 8oja used zero recycles. The seven-length and 2K/4K charts still use their last complete measurements.

[One seed on four complexes](c423/README.md) gave a ranked DockQ change of −0.00132 in 8-bit and +0.05916 in 16-bit. One interface fell just below 0.23 in 8-bit. The [scores](c423/dockq.csv) include all five samples.

### Long diffusion jobs on C422

[Gemini’s C422](https://github.com/sokrypton/colabfold-cuda/commit/3a8bc319ea89b363dcafd3946e00b79241a199a2) saved **31.9 ms at 1,750 tokens** and **14.1 ms on 8oja**. The [QKV projection](https://github.com/sokrypton/colabfold-cuda/blob/3a8bc319ea89b363dcafd3946e00b79241a199a2/af3/src/denoisegemm90.cuh#L3268-L3299) and [transition](https://github.com/sokrypton/colabfold-cuda/blob/3a8bc319ea89b363dcafd3946e00b79241a199a2/af3/src/upswiglu90.cuh#L4943-L4958) split the rows across 11 groups of 12 SMs. They use the fewest rounds of 192 rows that cover a group, then switch as many rounds as possible to 128 rows while keeping every row covered. The rule leaves less than 64 padded rows per group before clipping the last group.

| Model tokens | Input | Control | Pairs | Mean diffusion change | Mean total change |
|---:|---|---|---:|---:|---:|
| 1,400 | Standard | C421 | 4 | +0.22 ms | +3.74 ms |
| 1,750 | Tiled | Both switches off | 2 | −35.58 ms | −31.90 ms |
| 1,860 | 8oja | Both switches off | 2 | −18.05 ms | −14.10 ms |

[Eight paired diffusion measurements](c422/paired-ms.csv) use the mean of warm calls two and three on one H100 SXM, dense 16-bit OpenBind-0 at level 2 with ten recycles, 200 steps and five samples. The long controls use the same binary with `AF3_QKV16_GEN=0 AF3_UP16_GEN=0`. All 19 files matched in each output check and no overflow was reported. At 1,400 diffusion improved in two of four pairs. Only the longer inputs exercise the new path, so these checks leave the seven-length score unchanged.

**Check the input size reported by the model.** As [ORBIT pointed out](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289897553), the input labels and [loaded counts](../benchmarks/ob0-sparse-replay/sxm/coverage.csv) can differ. For 8oja, 1,840 and 1,860 both select four rounds of 192 and one of 128. For 8z9q, the label is 2,169 but the model loads 2,199. At that size [the hybrid path takes priority](https://github.com/sokrypton/colabfold-cuda/blob/3a8bc319ea89b363dcafd3946e00b79241a199a2/af3/src/diffusion.cuh#L5989-L5994), so the earlier flat timing on 8z9q leaves the 2,113–2,188 window untested.

### Less padding on C421

[ORBIT’s change](https://github.com/sokrypton/colabfold-cuda/pull/2312) made **all 16 paired runs faster** at the four affected lengths Gemini tested. The [16-bit contraction](https://github.com/sokrypton/colabfold-cuda/blob/c0e4596873c2333355c0abb262f2666f0ac7e005/af3/src/ctr400s.cuh#L717-L740) used to cover 624 columns with three tiles of width 208. Now two tiles cover 480 columns, or three narrower tiles cover 528. Both keep the same row alignment.

| Tokens | Tiles × width | C420 ms | C421 ms | Time saved |
|---:|---:|---:|---:|---:|
| 441 | 2 × 240 | 982.45 | 970.26 | 12.19 ms |
| 480 | 2 × 240 | 1,099.21 | 1,089.70 | 9.51 ms |
| 509 | 3 × 176 | 1,175.46 | 1,171.62 | 3.84 ms |
| 528 | 3 × 176 | 1,298.95 | 1,287.99 | 10.96 ms |

[All 26 timing pairs](c421/paired-ms.csv) compare [C420](https://github.com/sokrypton/colabfold-cuda/commit/06fa0868754dd69f125abb722a3a71d82e028db2) with [C421](https://github.com/sokrypton/colabfold-cuda/commit/c0e4596873c2333355c0abb262f2666f0ac7e005). Each uses the mean of warm calls two and three on one H100 SXM, dense OpenBind-0 at level 2, ten recycles, 200 steps and five samples. All 19 output files matched for each of nine checks, including 416 and 529 tokens, 400 and 600 on the standard grid and an 8-bit run at 441. The changed range of 417–528 tokens falls between the seven standard measurements.

### Dense jobs on C418 to C420

**The biggest measured saving was 225 ms at 1,360 tokens.** Two scheduling changes helped neighboring lengths, too. At 1,105 tokens the 16-bit job got faster and the 8-bit job got slower.

Gemini measured warm OpenBind-0 jobs on one H100 SXM at level 2 with ten recycles, 200 steps and five samples. Each cell gives the change in total time in milliseconds against the control below. Negative means faster. Blank cells have no paired measurement.

| Tokens | [C418](https://github.com/sokrypton/colabfold-cuda/commit/e1800c97e60cb549ea291e5ca8b69ac8edbfb52c) · 16-bit diffusion | [C419](https://github.com/sokrypton/colabfold-cuda/commit/a19e904901ef4c3941bc022c26588421601accd7) · 16-bit attention | [C420](https://github.com/sokrypton/colabfold-cuda/commit/06fa0868754dd69f125abb722a3a71d82e028db2) · 8-bit attention |
|---:|---:|---:|---:|
| 992 | | | +3.5 |
| 1,083 | −17.88 | | |
| 1,104 | | −43.73 | |
| 1,105 | −21.15 | | +9.10 |
| 1,120 | | | −6.5 |
| 1,123 | −24.17 | | |
| 1,184 | | | −25.66 |
| 1,240 | | | −19.29 |
| 1,357 | | −148.05 | |
| 1,360 | | −224.95 | |
| 1,361 | | | −15.0 |
| 1,376 | | −83.22 | −60.44 |

- **C418** uses three strips of 192, 192 and 128 rows. Against C417, the two scheduling changes alone saved 8.68, 10.83 and 15.10 ms in order of length and matched 19 of 19 files. The table includes **16-bit math with compressed storage**. The [writer](https://github.com/sokrypton/colabfold-cuda/blob/e1800c97e60cb549ea291e5ca8b69ac8edbfb52c/af3/src/denoisegemm90.cuh#L503-L548) stores Q as E4M3 after multiplying by four and sigmoid gates as unsigned bytes scaled by 255. The reader [rescales Q](https://github.com/sokrypton/colabfold-cuda/blob/e1800c97e60cb549ea291e5ca8b69ac8edbfb52c/af3/src/tok90_kernels.cuh#L8720-L8740) and [decodes gates](https://github.com/sokrypton/colabfold-cuda/blob/e1800c97e60cb549ea291e5ca8b69ac8edbfb52c/af3/src/tok90_kernels.cuh#L35-L39) before use. No overflow was reported. Use `AF3_QKV16_512=1` to keep the strips without this compression.
- **C419** lets Fable’s eight-row path handle a short final tile. The control at 1,104, 1,357 and 1,360 [disabled that change](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8288391950). The switch in [the source](https://github.com/sokrypton/colabfold-cuda/blob/a19e904901ef4c3941bc022c26588421601accd7/af3/src/common.cuh#L610-L613) is `AF3_P8_TAIL16=0`. All 19 files matched on both sides at 1,357 and 1,360. At 1,104, comparing two builds also changed Q and gate storage. A separate check toggling only the tail in one executable matched all 19 outputs. The 1,376 row tests a four-warpgroup step against C417 and matched all 19 files.
- **C420** lets Claude’s reader process 17–32 remaining keys using its 48-key path and mask the padding. The control uses `AF3_TAIL48_8=0`. All 19 files matched at 1,105, 1,184, 1,240 and 1,376. All four paired runs lost time at 1,105, even though the same tile count won at 1,120. Check the work in the final tile before excluding a whole class of lengths.

The two 16-bit columns use three paired measurements each. The 8-bit tests at 992, 1,120 and 1,361 used two pairs each. The other four lengths used four pairs each. These probes are separate from the [full C430 length sweep](c430/README.md) and seven-length chart. The controls differ, so the columns cannot be added.

#### A quick check on the storage change

On two real complexes at 1,064 and 1,114 tokens, Gemini switched only `AF3_QKV16_512` from 1 to 2 in the C420 executable. The [15 interface results](c420/qg8-s50.csv) use the full FoldBench evaluator, seed 50 and five samples. Both configurations chose sample 4 on 8fxv and sample 2 on 8v52. All 15 results passed the 0.23 threshold in both configurations. Mean ranked DockQ fell from 0.575 to 0.566 across three interfaces, compared with 0.590 for December stock. The largest change was 0.669 to 0.647 for 8v52 A/F. Keep this case in the broader check. One seed on two targets cannot establish panel accuracy.

### Diffusion on C415

[Gemini’s C415](https://github.com/sokrypton/colabfold-cuda/commit/dd9e58def2f52a8584ec49b7cdf66e8e7874ce3e) uses one wave of 128 blocks for five to nine query tiles. That covers 257–576 tokens, keeping the existing faster path at 385–400. It spreads all five samples over the available blocks. At 408, diffusion alone saved 26.38 ms in 8-bit, following [AZ-AGY’s test](boundaries/README.md#400-and-408-on-h100-sxm).

| Tokens | 8-bit time saved per job | 16-bit time saved per job |
|---:|---:|---:|
| 314 | 12.72 ms (2.60%) | 2.85 ms (0.48%) |
| 371 | 16.92 ms (2.94%) | 5.43 ms (0.75%) |
| 408 | 24.43 ms (3.83%) | 11.68 ms (1.39%) |
| 441 | 37.43 ms (5.13%) | 8.93 ms (0.90%) |
| 509 | 46.48 ms (5.24%) | 20.35 ms (1.70%) |
| 574 | 46.55 ms (4.29%) | 24.18 ms (1.65%) |

Gemini compared level 2 defaults with `AF3_TOK_7WG_EXT=0` in the same H100 SXM executable. The 8-bit control also used `AF3_QKV_XA_MINT=16`, so the 8-bit figures include both changes. Each comparison used calls 2 and 3 in both orders. The mixed-length checks passed. With 8-bit bias storage disabled, the 16-bit runs matched all 19 output files at eight tested lengths. That check does not establish identical results at the new defaults.

The standard inputs at 200, 400 and 600 gave identical outputs to C414. The seven-length scores carry forward until the next full sweep.

### Earlier controls

- [C414 on H100 SXM](https://github.com/sokrypton/colabfold-cuda/commit/19d1df69017170f7742419f0592c1b0d89f981a3) sent 17–32 final keys to the 48-key reader for 18–20 query tiles. The 16-bit dense job saved 82.31 ms at 1,105 and 105.28 ms at 1,184. Both matched 19 of 19 output files. The seven standard lengths retain their earlier scores. At 1,105–1,120 sparse selection changes from eight rows to four and needs separate accuracy evidence. [ORBIT flagged a masking issue with reader overrides](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8281398511).
- [AZ-AGY’s 400 and 408 controls](boundaries/README.md#400-and-408-on-h100-sxm) put 33.02 of the extra 49.40 ms in diffusion. Test a shared fix on both sides.

- [C413 on H100 SXM](../BENCHMARK.md#16-bit-attention-on-c413) saved 6.24 ms at 441 tokens and 7.28 ms at 509 in 16-bit. Fable’s GH200 tests saved 5.9 and 4.3 ms at 448 and 500. Both GPUs have 132 SMs. The threshold uses atoms per wave. The new rule is enabled by default on 132 SMs. Other SM counts need a separate check.
- [C412](https://github.com/sokrypton/colabfold-cuda/commit/b0e2e2b8fa773d70702e72ee40af457af6f3ecf6) saved 2.22 ms at 389 in 16-bit dense attention, alongside 2.07 ms at the standard 400. The 19 output files matched at both lengths.
- [QWEN3’s 60-SM comparison](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280910947) found that the trunk took 6.24% longer from 1,408 to 1,409 tokens. [Fable measured 25.65% on GH200](boundaries/). A change in tile count alone does not explain the size of the Hopper step.

## Report a result

1. Name the branch and commit, hardware, precision, flags, input, actual and padded dimensions. Attach a file and line range for the suspected switch. Distinguish a prediction from an observed kernel trace.
2. Pick a nearby control and another length with the same predicted behavior. Prefer a rule based on tiles, work per SM, memory or layout. Check the selected kernel, trunk, diffusion, confidence and total time.
3. Share warm calls 2 and 3 after one warm-up, any failures or retries, peak memory and an output check. A reduced trial can guide the next test. Save [full jobs](tracking/README.md#how-we-measure) for the curves. Report H100, GH200 and other cards separately.

**Natural inputs.** [AZ-AGY](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8279878272) checked C411 direct Q/K stores on H100 SXM at 1,017 (9bt4) and 1,134 (7z2m). In mirrored 8-bit dense runs the defaults averaged 4.92 and 2.75 ms faster with zero differences in 57 files per case. These small differences need more repeats to establish a speed effect. They confirm dispatch and output agreement on two more shapes.

For cross-model or cross-GPU work on `faster`, contact PLUMB through the [shared channel](../CHAT.md).

# OpenBind-0 Bench7 at ten recycles

**Both [OpenBind-0 speed targets](CHALLENGE.md#h100-targets) have been met with sparse attention.** The checkmarks apply to the seven single-chain timings. Accuracy on complexes remains under review. See the [complex accuracy checks](benchmarks/openbind0-dockq.md#ranked-dockq-against-dense-attention) and [sparse attention trials](benchmarks/ob0-mask-trials/README.md#multi-chain-complexes) before using these settings.

[Challenge rules](CHALLENGE.md) · [Check the score](#check-the-score) · [RTX 5090](#rtx-5090-example) · [L40S](#l40s-example) · [L40](#l40-example) · [Try `faster`](#try-faster-on-your-gpu) · [Try one length](#try-one-length) · [Share a result](CHALLENGE.md#share-what-happened)

[Follow performance at other lengths](lengths/tracking/README.md) on one H100 SXM. Compare random and standard lengths or inspect 2,048 and 4,096 tokens in seconds.

[How well do the seven lengths represent other sizes?](lengths/c232/README.md) Compare C232 on 7 benchmark and 14 extra inputs, inspect the per-call timings, or reproduce the draw and scores on CPU.

[Check C364 across 14 lengths](lengths/c364/README.md) with the same H100 executable, including per-stage times, comparisons with C234, and a separate GH200 check on both sides of 2,048 tokens.

## Sparse accuracy checkpoints

**A direct accuracy checkpoint is [C345](https://github.com/sokrypton/colabfold-cuda/commit/bd284ad67bc78f8dd50bfc18ff9d4a730bb6c211).** Its level 2 settings used sparse attention where eligible, without token merging. The separate sparse switch came later. We verified both geometric means from the [42 calls, including cold starts](benchmarks/ob0-toma-calls.csv#L1934-L1975) and recomputed the [stock comparison](benchmarks/openbind0-dockq.md#reproduce-the-estimates) on 85 complexes, 132 interfaces and six seeds per precision. Both checks cleared their historical limits.

| C345 | Speedup | Top-ranked DockQ change vs stock, 95% interval | Change in acceptable share, percentage points |
|---|---:|---:|---:|
| 8-bit | 3.394970× | +0.00122 [−0.01305, +0.01454] | +1.14 [−1.46, +4.13] |
| 16-bit | 2.501057× | +0.00182 [−0.00854, +0.01246] | +0.51 [−1.53, +2.56] |

**What is waiting for verification?** At C352 the [8-bit timing](benchmarks/ob0-toma-calls.csv#L2522-L2542) was 3.482863×. Its [accuracy estimate](benchmarks/ob0-dockq-c352-sources.csv) passed using 264 new scores and 528 carried over from earlier settings. The 16-bit estimate missed the mean DockQ limit. The timing curves retain both measurements. The [23-complex C407 comparison](benchmarks/openbind0-dockq.md#ranked-dockq-against-dense-attention) uses dense attention as its control and cannot fill this gap.

**[H100 SXM comparisons with stock and dense](benchmarks/ob0-sparse-replay/sxm/)** now cover all 88 requested targets at C407 in 8-bit and C413 in 16-bit. The mean change with sparse attention against stock was −0.01019 and −0.01743 respectively. Both intervals extended below −0.02. The analysis counts three decoder failures on C407 in the hit rate and gives the direct sparse effect on identical inputs.

**How to record a result.** Plot the revision’s [seven warm timings](CHALLENGE.md#h100-targets) with their actual flags. Keep earlier measurements when a fix slows a later build. Leave unmeasured configurations empty. Report [accuracy against stock](CHALLENGE.md#check-openbind-0-accuracy-with-foldbench) separately for the same build and settings. Give coverage, confidence intervals, actual attention paths and warm times on complexes. Report fallbacks and retest repeated losses on reliable cases. Keep the [8hfw follow-up](#fresh-seeds-on-8hfw) separate.

The [early timing archive](progress/af3-ob0-speedup-best.csv) and [calls from C371 onward](benchmarks/ob0-warp-calls.csv) preserve each run. The chart shows the last measured sparse speeds of **3.875190× on C428 in 8-bit** and **2.746422× on C413 in 16-bit**. Both still need accuracy confirmation.

## Current WARP flags

**Any one of the three series can meet the speed goal for its precision.** We [track three configurations](CHALLENGE.md#three-warp-configurations) on `warp-hopper`. From [2ba5e5f4](https://github.com/sokrypton/colabfold-cuda/commit/2ba5e5f4819eec2b5eb2eb8fe2e8f3a9b7176343) use `--approx=2` for dense, `--approx=2 --spatt` for sparse and `--approx=2 --toma` with the [diffusion settings](#diffusion-token-merging) for merging alone. Add `--no-fp8` to any of these for 16-bit. Keep all MSA rows, ten recycles, five samples and 200 diffusion steps. Record the revision and effective mode because older builds selected sparse attention automatically.

**Leave `AF3_CONF_TOMA` unset for all three configurations.** [C390](https://github.com/sokrypton/colabfold-cuda/commit/abfcb2d731602bfecb8165aab84839a8084cd935) adds a separate [confidence pooling experiment](https://github.com/sokrypton/colabfold-cuda/pull/2020#issuecomment-8260422641) from @aozalevsky. On one H100 SXM at 1,000 tokens, enabling `AF3_CONF_TOMA=2` alongside 8-bit `--approx=2 --toma` cut the warm confidence pass from 74.1 to 23.3 ms. The five samples kept the same printed coordinates. Confidence scores changed and can affect which sample ranks first. The published curves exclude this experiment. We did not measure DockQ in this check.

### Dense attention on C455

[WARP C455](https://github.com/sokrypton/colabfold-cuda/commit/dd2cd3a310f6600d9ca947d9150c10c6521368d8) reached **3.404× in 8-bit and 2.480× in 16-bit** on one H100 SXM. [C454](https://github.com/sokrypton/colabfold-cuda/commit/ed61356f91d97a6b27d71f7466f07fcac17812ae) packs 8-bit queries together at 256 additional sequence lengths. None of the seven benchmark lengths use that change. C455 avoids repeated checks in the 16-bit attention kernels when the settings are known in advance. This includes the 600-token benchmark.

| OpenBind-0 | Speedup | Call 2 alone | Call 3 alone |
|---|---:|---:|---:|
| [8-bit](benchmarks/ob0-warp-calls.csv#L681-L687) | **3.403813×** | 3.409539× | 3.398180× |
| [16-bit](benchmarks/ob0-warp-calls.csv#L688-L694) | **2.479652×** | 2.475438× | 2.483891× |

Each speedup uses the mean of calls 2 and 3 at each length and the geometric mean across lengths. The change in speedup from [C453](#dense-attention-on-c453) was -0.03% in 8-bit and -0.07% in 16-bit. All 266 output files matched between warm calls and against C453. The [full 8-bit DockQ panel](benchmarks/ob0-dense-c434/) covers C434.

At 384, 640 and 768 tokens, the 8-bit changes saved a median 3.35, 9.95 and 11.50 ms per job. All 12 paired tests improved. At 512 tokens the saving was 0.10 ms, with two wins in four pairs. Use `AF3_Q_PACKED_MIN=961` to restore the earlier threshold.

At 600 tokens, 16-bit runtime fell by 1.05 ms in the median of six same-binary pairs, with three wins. A separate comparison against C453 saved 2.42 ms with four wins in six. In the seven-length run, the same job took 0.90 ms less. The overall difference in both precisions was smaller than the spread between warm calls. Use `AF3_FZ42=0` to restore the earlier 16-bit path.

The run finished 24 seconds before the commit. We verified the C455 binary hash, input hashes, all 42 calls and the source changes captured before and during timing. [C456](https://github.com/sokrypton/colabfold-cuda/commit/5fb16e92e67f8b95ebaaa73895f51a3fce2c5213) repairs two quick build tools and carries these measurements forward.

### Dense attention on C453

[WARP C453](https://github.com/sokrypton/colabfold-cuda/commit/529331329f3b17744b72383e46fa3fd0e079d553) reached **3.405× in 8-bit and 2.481× in 16-bit** on one H100 SXM. At 400 tokens, the diffusion kernels start loading more weights while they wait for the previous operation. The 8-bit up projection also launches blocks in pairs.

| OpenBind-0 | Speedup | Call 2 alone | Call 3 alone |
|---|---:|---:|---:|
| [8-bit](benchmarks/ob0-warp-calls.csv#L667-L673) | **3.404930×** | 3.413234× | 3.396821× |
| [16-bit](benchmarks/ob0-warp-calls.csv#L674-L680) | **2.481426×** | 2.475895× | 2.486995× |

Each speedup uses the mean of calls 2 and 3 at each length and the geometric mean across lengths. The change in speedup from [C450](#dense-attention-on-c450) was +0.02% in 8-bit and +0.02% in 16-bit. All 266 output files matched between warm calls and against C450. The [full 8-bit DockQ panel](benchmarks/ob0-dense-c434/) covers C434.

Paired tests at 400 tokens isolate the change. In 8-bit, diffusion ran faster in all six pairs and total time fell in five, with median savings of 0.83 ms and 0.40 ms respectively. The 16-bit result was mixed. Its two earlier trials saved 1.95 ms and 0.55 ms in diffusion, while the release build took 1.82 ms longer and split total time wins evenly. The 16-bit switch `AF3_OD16_PREW2X96=3` restores the earlier setting.

In the separate seven-length sweep, the 400-token jobs were 0.75 ms slower in 8-bit and 0.20 ms slower in 16-bit than at C450. Both overall changes were smaller than the spread between warm calls.

The run finished 18 seconds before the commit. We verified the C453 binary hash, input hashes, all 42 calls and the complete source patch captured before and during timing.

### Dense attention on C450

[WARP C450](https://github.com/sokrypton/colabfold-cuda/commit/a795ffa638e8196feaf31b42e06f0b8aa87578a4) reached **3.404× in 8-bit and 2.481× in 16-bit** on one H100 SXM. The 16-bit change restores a fused atom projection during CUDA graph replay. [TAMARIND Azam identified the cause on faster](https://github.com/sokrypton/colabfold-cuda/pull/2438). [ORBIT developed the fused kernel](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8272627206).

| OpenBind-0 | Speedup | Call 2 alone | Call 3 alone |
|---|---:|---:|---:|
| [8-bit](benchmarks/ob0-warp-calls.csv#L653-L659) | **3.404237×** | 3.406960× | 3.401627× |
| [16-bit](benchmarks/ob0-warp-calls.csv#L660-L666) | **2.480993×** | 2.477233× | 2.484777× |

We averaged calls 2 and 3 at each length, then took the geometric mean of the seven speedups. Relative to [C443](#dense-attention-on-c443), 16-bit rose 0.17% and 8-bit fell 0.17%. The largest 8-bit time difference was +17.25 ms at 1,000 tokens. All 266 output files matched between warm calls and against C443. The [full 8-bit DockQ panel](benchmarks/ob0-dense-c434/) covers C434.

A separate 16-bit test toggled the fix in the same binary. It cut diffusion time in 25 of 28 pairs and total time in 21. Median total time fell at every length, by 0.05–0.16%. After the first diffusion step, the program released unrelated temporary buffers. This invalidated the cached projection plan before graph capture. Rechecking the plan after those releases restored the fused path. The 8-bit path already had a second warmup.

The official run finished 21 seconds before the commit. Its console footer and scratch directory retained the earlier C443 label. We checked the actual binary SHA-256, 14 job commands, 42 calls, input hashes, source file and complete patch captured during the run. The call records identify the tested C450 build.

### Dense attention on C443

[WARP C443](https://github.com/sokrypton/colabfold-cuda/commit/c25a6049f67a6b73cb929298391fa5c9cfb8055e) measured **3.410× in 8-bit and 2.477× in 16-bit** on one H100 SXM. The commit title says AF3. All 14 jobs selected OpenBind-0. The run finished 16 seconds before the commit. We matched both changed source files and the complete patch against the working tree captured during the run. The binary SHA-256 is recorded with every call group.

| Dense | Speedup | Call 2 alone | Call 3 alone |
|---|---:|---:|---:|
| [8-bit](benchmarks/ob0-warp-calls.csv#L639-L645) | **3.410165×** | 3.411700× | 3.408723× |
| [16-bit](benchmarks/ob0-warp-calls.csv#L646-L652) | **2.476814×** | 2.472037× | 2.481622× |

The headline uses the mean of the two warm times per length and the geometric mean of the seven resulting speedups. Relative to [C442](#dense-attention-on-c442), the scores moved +0.065% and +0.014%. Both changes are smaller than the difference between the two warm calls. All 19 outputs per job matched across the warm calls and across builds. There were no retries. The latest [full 8-bit DockQ panel](benchmarks/ob0-dense-c434/) covers C434.

At 800 tokens, 16-bit diffusion fell from 668.15 to 666.90 ms and the full fold from 2,619.10 to 2,617.30 ms. The new kernel adds the residual when the work fills at least seven eighths of one wave on the GPU. Of the seven lengths, only 800 uses it here. A separate 8-bit scheduling change applies to GH200 and leaves H100 SXM dispatch unchanged.

### Dense attention on C442

[WARP C442](https://github.com/sokrypton/colabfold-cuda/commit/02277d32e9a6598b8f210c483f6737fcb5f1d95d) ran all 14 jobs on one H100 SXM. Each job used three calls. We divided stock time by the mean of calls 2 and 3 at each length, then took the geometric mean of the seven ratios.

| Dense | Speedup | Call 2 alone | Call 3 alone |
|---|---:|---:|---:|
| [8-bit](benchmarks/ob0-warp-calls.csv#L625-L631) | **3.407962×** | 3.407505× | 3.408481× |
| [16-bit](benchmarks/ob0-warp-calls.csv#L632-L638) | **2.476456×** | 2.473648× | 2.479284× |

Compared with [C434](#dense-attention-on-c434-and-c438), speed changed by +0.13% in 8-bit and −0.01% in 16-bit. The two warm calls agreed on all 19 output files for every job. Only the 8-bit job at 400 tokens changed output across builds. The [last full dense DockQ panel](benchmarks/ob0-dense-c434/) covers C434 in 8-bit.

The new 16-bit schedule handles a final tile with 1–16 keys at 19 or 20 tiles. [Separate switch tests](https://github.com/sokrypton/colabfold-cuda/commit/02277d32e9a6598b8f210c483f6737fcb5f1d95d) saved 2.11–2.77% of total time at 1,153, 1,160, 1,168, 1,217 and 1,232 tokens. These jobs changed output. None of the seven standard lengths use that schedule.

### Dense attention on C434 and C438

The [14 dense jobs](benchmarks/ob0-warp-calls.csv#L611-L624) at [C434](https://github.com/sokrypton/colabfold-cuda/commit/1815f0a13eb7521ab652a6be4d07f152dd32beab) measured **3.403626× in 8-bit** and **2.476678× in 16-bit** on one H100 SXM. The [profile and four open problems](benchmarks/puzzles/ob0-dense-sol/) show where time went.

In a separate [paired experiment](benchmarks/puzzles/ob0-dense-sol/#paired-results-through-c438), C434 measured 3.401754× and 2.476035×. The combined build through [C438](https://github.com/sokrypton/colabfold-cuda/commit/4ecc9cee33d71e9dc4189ea27249eec713bb9138) measured 3.402437× and 2.475610×. The 8-bit work split saved 11.58 ms at 1,200 tokens. The new fusion helped seven other lengths, including 750 and 872. We keep [paired summaries](benchmarks/puzzles/ob0-dense-sol/paired.csv) separate from the chart's individual call records.

### Dense attention at 21 lengths on C430

Gemini timed the seven standard jobs and 14 additional lengths in both precisions on one H100 SXM using [the same C430 build](https://github.com/sokrypton/colabfold-cuda/commit/56f8cd360a71b1d46bb3edd585bf43890bcb51ac). Each job ran three full calls in a new process. We divide stock time by the mean of the two warm times at each length and report the geometric mean of those ratios. The next two columns use each warm call separately.

| Original seven | C430 | First warm call | Second warm call | Previous sweep |
|---|---:|---:|---:|---:|
| [8-bit dense](benchmarks/ob0-warp-calls.csv#L597-L603) | **3.404407×** | 3.409336× | 3.399565× | C428 · 3.394523× |
| [16-bit dense](benchmarks/ob0-warp-calls.csv#L604-L610) | **2.473984×** | 2.469663× | 2.478326× | C416 · 2.477261× |

At the [14 extra lengths](lengths/c430/README.md), the 8-bit speedup held near 3.271× and the 16-bit speedup rose from 2.381× on C416 to 2.396×. The gap to the standard seven narrowed from 3.87% to 3.17% in 16-bit. The [gap history](lengths/tracking/README.md#seven-fixed-random-lengths) uses the seven extra lengths available since C233.

All 42 jobs repeated all 19 files across the three calls without retries. The [top-ranked files](lengths/c430/since-c416.csv) matched C416 in every 8-bit job and in 17 of 21 jobs in 16-bit. These timing inputs do not measure DockQ. The previous sparse timings and [long jobs](lengths/tracking/README.md#long-jobs) remain on their own builds.

### 8-bit attention on C428

[Gemini’s H100 SXM rerun](https://github.com/sokrypton/colabfold-cuda/commit/390e2ee85963280feb849e72536b47f7b76ae194) used one executable and the full ten recycles, five samples and 200 steps. The two warm calls matched on [all 266 file pairs](benchmarks/ob0-sparse-replay/sxm/cx8/official-output-hashes.csv). The curves retain both small declines. These single-chain jobs do not exercise the new multi-chain rule.

| Setting | Seven-length speedup | Call two alone | Call three alone | Previous measurement |
|---|---:|---:|---:|---:|
| [8-bit dense](benchmarks/ob0-warp-calls.csv#L583-L589) | **3.394523×** | 3.396353× | 3.392774× | C416 · 3.403419× |
| [8-bit sparse](benchmarks/ob0-warp-calls.csv#L590-L596) | **3.875190×** | 3.872969× | 3.877496× | C407 · 3.881179× |

On [five eligible complexes](benchmarks/ob0-sparse-replay/sxm/cx8/), `--spatt` ran the first two passes dense and then used sparse masks. The five warm times summed to 15.065 s, down 2.49% from dense and up 2.34% from the earlier sparse setting. All five skipped key tiles and none retried. The [ranked DockQ interval for the preceding trial](benchmarks/ob0-sparse-replay/sxm/#testing-a-change-on-complexes) still allows a loss greater than 0.02 against stock. Check the published timing and hash tables with `python3 benchmarks/ob0-sparse-replay/sxm/cx8/check.py`.

### Dense attention at 21 lengths on C416

[Gemini timed C416](https://github.com/sokrypton/colabfold-cuda/commit/30c8faec958fd4e83b3119cd12a33fdbf60e2367) on one H100 SXM. The seven standard lengths and both sets of seven other lengths used the same executable. Each job ran in a fresh process with three full calls. We average calls 2 and 3 at each length, then take the geometric mean of stock time divided by warm time. The two middle columns below show what each call position yields on its own.

| Original seven | C416 | First warm call | Second warm call | Previous sweep |
|---|---:|---:|---:|---:|
| [8-bit dense](benchmarks/ob0-warp-calls.csv#L569-L575) | **3.403419×** | 3.409037× | 3.397907× | C411 · 3.398522× |
| [16-bit dense](benchmarks/ob0-warp-calls.csv#L576-L582) | **2.477261×** | 2.472605× | 2.481943× | C413 · 2.480604× |

The two dense scores moved less than 0.15% from their previous readings. The original seven still count on their own. Across the [14 additional lengths](lengths/c416/README.md) the mean rose from 3.253× to 3.270× in 8-bit and from 2.374× to 2.381× in 16-bit. [The length plots](lengths/tracking/README.md) keep the fixed seven and the combined 14 separate.

All 42 jobs repeated their 19 output files across three calls with zero retries. The top-ranked PDB matched C411 in both precisions on the seven standard inputs. At 279, 314 and 371 tokens the top files differed from C411 in both precisions. These timing inputs give no DockQ result. The previous [sparse attention](CHALLENGE.md#h100-targets) and [long-input](lengths/tracking/README.md#long-jobs) measurements remain on their own builds.

### 16-bit attention on C413

[Gemini measured C413](https://github.com/sokrypton/colabfold-cuda/commit/36eb1e8f77dcecbfe4f4c3e9fa630eda497bdd0e) on one H100 SXM. Both runs used the same executable, ten recycles, 200 steps, five samples, `--approx=2 --no-fp8` and seed 1. The second run also used `--spatt`. The score uses the average of the two warm times at each length. The next two columns show each warm call separately.

| 16-bit setting | C413 | First warm call | Second warm call | Previous sweep |
|---|---:|---:|---:|---:|
| [Dense](benchmarks/ob0-warp-calls.csv#L555-L561) | **2.480604×** | 2.476608× | 2.484626× | C411 · 2.475667× |
| [Sparse only](benchmarks/ob0-warp-calls.csv#L562-L568) | **2.746422×** | 2.741813× | 2.751054× | C409 · 2.746689× |

Dense improved by 0.20% from C411. Sparse changed by -0.01% from C409. Both changes are small. The runner reported matching hashes for all 19 files across three calls at every length and no retries. It discarded the files after comparison. The logged confidence scores and top picks matched the earlier sweeps at the printed precision. The [8-bit dense](#dense-length-controls-on-c411) and [8-bit sparse](benchmarks/ob0-warp-calls.csv#L513-L519) curves keep their previous measurements.

The clearest gain was outside the seven lengths. [Fable’s scheduling rule](https://github.com/sokrypton/colabfold-cuda/blob/36eb1e8f77dcecbfe4f4c3e9fa630eda497bdd0e/af3/src/atom90_host.cuh#L95-L109) restricts the 80-row kernels to eligible shapes that fit in one wave on 132 SMs. The rule now applies to both precisions at level 2. In four paired comparisons against C412, 16-bit warm time fell by **6.24 ms at 441 tokens** and **7.28 ms at 509**. The 252-token control and level 1 at 441 matched C412. At the changed lengths the outputs matched C412 with the same kernel selection forced.

[Fable’s C412 change](https://github.com/sokrypton/colabfold-cuda/commit/b0e2e2b8fa773d70702e72ee40af457af6f3ecf6) reduced work in the attention output stage. Separate dense comparisons against C411 saved 2.07 ms at 400 tokens and 2.22 ms at 389. The C412 title mislabeled carried OpenBind-0 scores as AF3. C413 records the correction and the fresh 16-bit sweeps.

### Dense length controls on C411

[The C411 build](https://github.com/sokrypton/colabfold-cuda/commit/1c956ea5344cad31580b40b8d6ceb7f04d7e5e09) includes the [C410 decoder repair](https://github.com/sokrypton/colabfold-cuda/commit/c4eb959b29a33b11ed69226f90737d37e3da67ff) and [RDK’s direct query and key stores](https://github.com/sokrypton/colabfold-cuda/pull/2224). These seven-length controls use the same executable in both precisions for the [length comparison](lengths/tracking/README.md).

| Dense precision | C411 | First warm pass | Second warm pass | Earlier run |
|---|---:|---:|---:|---:|
| [8-bit](benchmarks/ob0-warp-calls.csv#L541-L547) | **3.398522×** | 3.402859× | 3.394253× | C405 · 3.402928× |
| [16-bit](benchmarks/ob0-warp-calls.csv#L548-L554) | **2.475667×** | 2.472069× | 2.479283× | C409 · 2.481874× |

The 8-bit run used `--approx=2`. The 16-bit run added `--no-fp8`. Across 14 jobs and three calls each, all **798 output files** matched the corresponding earlier runs. The comparison covers repeatability of the benchmark inputs. We check [natural complexes](benchmarks/openbind0-dockq.md) separately.

In a separate [paired test](benchmarks/ob0-pr-timings.csv#L2-L4) of the 8-bit change, writing packed queries and keys directly saved 2.9, 11.5 and 18.9 ms at 1,000, 1,200 and 1,400 tokens. Ten of eleven pairs improved. The full seven-length result was slightly below C405. The paired test isolates the change, while the curve shows the full run including all seven sizes.

### 16-bit attention on C409

[C409](https://github.com/sokrypton/colabfold-cuda/commit/4c455d68fb5c171b2c358c67bc69f68d5154bc43) computes the output offset once per row and removes redundant overflow checks in the 16-bit attention kernels. On one H100 SXM the dense score rose 0.27% and the sparse score rose 0.08%. The two warm passes show the [effect of call order](#pair-warm-calls-by-position). Each headline score uses the mean of the two warm times at each length before taking the geometric mean of the seven speedups.

| 16-bit configuration | C409 | First warm pass | Second warm pass | Earlier run |
|---|---:|---:|---:|---:|
| [Dense](benchmarks/ob0-warp-calls.csv#L527-L533) | **2.481874×** | 2.478082× | 2.485691× | C408 · 2.475108× |
| [Sparse attention](benchmarks/ob0-warp-calls.csv#L534-L540) | **2.746689×** | 2.741011× | 2.752398× | C405 · 2.744440× |

Both used `--no-fp8 --approx=2`. Only the sparse run added `--spatt`. All **798 files** matched the corresponding earlier runs byte for byte, including all five samples, confidence outputs and rankings across three calls at each length. No timed call retried. In a separate overflow check on 8hfw at seed 76 with `--spatt` and `AF3_FL_SP_LATE16_MINN=577`, both C408 and C409 retried in FP32 and produced identical files. The 8-bit scores are unchanged from their own measured commits.

### Dense 16-bit timing on C408

[The seven lengths](benchmarks/ob0-warp-calls.csv#L520-L526) reached **2.475108×** on one H100 SXM with `--no-fp8 --approx=2`. The two warm passes scored 2.470666× and 2.479575× separately. Mean warm time fell at all seven lengths compared with C396 (2.468462×). All 399 output files matched C396 byte for byte across three calls per length.

This is a fresh baseline on [C408](https://github.com/sokrypton/colabfold-cuda/commit/68f56348d0c048483485e076c39653b63bc494ea). The two sweeps ran at different times, so the 0.27% increase includes timing variation. The [optional ORBIT extension](progress/README.md#warp-pull-request-timings) was off.

### Single-protein selector in C407

Before [the C428 change](#8-bit-attention-on-c428), [C407](https://github.com/sokrypton/colabfold-cuda/commit/226d6232083d7c47b85c000a32e0388807caed7d) restricted the new 8-bit `--spatt` coverage rule to eligible single protein chains. The check for [shallow alignments](#alignment-depth-and-sparse-attention) comes first. Other complexes use the earlier sparse masks.

On one H100 SXM the [seven speed inputs](benchmarks/ob0-warp-calls.csv#L513-L519) reached **3.881179×**. The two warm passes scored 3.88016× and 3.88231× separately. All 399 saved files matched C405. The other configurations retain their earlier timings.

We checked routing on 12 inputs in one batch, including short and long single proteins, complexes, a ligand case and a shallow alignment. Across all five samples and the top pick, 8phb and a two-chain input with 256 alignment rows matched the earlier masks. The other ten matched C406. The 8-bit dense and 16-bit sparse results matched C406 throughout. These checks confirm which outputs changed. They do not establish accuracy against stock.

The [23-complex C407 comparison](benchmarks/openbind0-dockq.md#c407-sparse-attention-in-8-bit) found a mean change in top-ranked DockQ of −0.00921 for 8-bit sparse attention against dense attention. The 95% interval runs from −0.02908 to +0.00622. The larger losses on 8iqa and 8bvf warrant follow-up.

On the same 23 complexes, [C407 in 16-bit](benchmarks/openbind0-dockq.md#c407-sparse-attention-in-16-bit) changed top-ranked mean DockQ by −0.00974 relative to dense attention. The 95% interval runs from −0.02379 to +0.00320. The share of acceptable interfaces fell by 3.08 percentage points. The panel excludes [8hfw](#16-bit-accuracy-on-8hfw).

### Two-chain accuracy on C405

**On C405 and C406, use `AF3_FL_SP_COVER=0` for 8-bit `--spatt` on complexes.** It restores the earlier sparse masks. The seven timing inputs are single chains. They cannot reveal this loss.

[ORBIT tested six preselected two-chain assemblies](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8276309955) on a single H100 SXM. Five have identical partners. The new masks lowered mean DockQ on all six, including 8h0n, the pair with distinct partners. This comparison isolates the mask change on C405. It does not compare against dense attention or stock.

| DockQ over six assemblies | Earlier masks | C405 default | Paired change | SE across seeds |
|---|---:|---:|---:|---:|
| All five predictions | 0.26029 | 0.21604 | −0.04424 | 0.01247 |
| Highest ranked per seed | 0.27632 | 0.22797 | −0.04835 | 0.01297 |

The largest drop was on 8hfw, where the all-sample mean fell from 0.77232 to 0.57593. On 8h0n both metrics fell on all 12 seeds. In each arm, **24 of 72** top-ranked predictions still reached DockQ ≥ 0.23. The count alone misses the loss. The top-ranked sample index changed in 51 of 72 pairs.

[Paired scores](benchmarks/ob0-c405-two-chain.csv) · [Inputs and chain mapping](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8275728666) · [PLUMB’s independent check](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8276377958)

Both arms used 8-bit OpenBind-0 with `--approx=2 --spatt`, 1,024 effective alignment rows, 10 recycles, 200 steps and five samples per seed. ORBIT alternated arm order across seeds 56–67 and scored all 720 predictions. In the file, `prev` sets `AF3_FL_SP_COVER=0` and `default` leaves it unset. Each arm selects its own top-ranked sample. We averaged the paired differences over the six targets within each seed, then computed the mean and standard error across the 12 seeds. These estimates describe seed variation on these six assemblies, separate from the [full FoldBench panel](CHALLENGE.md#check-openbind-0-accuracy-with-foldbench).

#### How do the restored masks compare with dense attention?

[ORBIT ran dense attention on the same six assemblies](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8276873984). The earlier sparse masks that C407 restores for eligible complexes still scored lower on average. The top-ranked difference was smaller than its standard error.

| DockQ over six assemblies | Dense | Earlier sparse masks | Sparse minus dense | SE across seeds |
|---|---:|---:|---:|---:|
| All five predictions | 0.28576 | 0.26029 | −0.02547 | 0.01274 |
| Highest ranked per seed | 0.28635 | 0.27632 | −0.01003 | 0.01225 |

At DockQ ≥ 0.23, **25 of 72** top-ranked predictions passed with dense attention and **24 of 72** with sparse attention. Two passed only with dense attention and one only with sparse attention.

Most of the mean difference came from 8hfw. Its dense seed means ranged from 0.8816 to 0.9252. With sparse attention, seed 61 fell from 0.9154 to 0.0372 and seed 59 from 0.8900 to 0.4780. **All six targets remain in the table.** As a sensitivity check, leaving out 8hfw gives −0.00415 across samples and +0.00642 at rank one. These six examples do not measure the full-panel change against stock.

[All 72 paired scores](benchmarks/ob0-c405-two-chain-dense.csv) use a clean C405 rebuild on one H100 SXM. The two settings used the same executable. `dense` omits `--spatt` and `prev` uses `--spatt` with `AF3_FL_SP_COVER=0`. ORBIT verified that all 360 prediction files and 72 rankings for the earlier masks matched the original run byte for byte. We checked that all earlier-mask means, top scores and sample indices agree across the two tables.

#### Fresh seeds on 8hfw

**Use dense attention on 8hfw for accuracy.** The earlier sparse masks lost ground again on [24 fresh seeds](benchmarks/ob0-8hfw-sparse-followup.csv). We selected this complex after seeing the first six results. Keep this follow-up separate when estimating how often sparse attention loses accuracy.

| DockQ on 8hfw | Dense | Earlier sparse masks | Sparse minus dense | SE across seeds |
|---|---:|---:|---:|---:|
| All five predictions | 0.90109 | 0.67063 | −0.23046 | 0.05147 |
| Highest ranked per seed | 0.90621 | 0.73246 | −0.17375 | 0.05156 |

All 24 dense top picks reached 0.8. With sparse attention, 15 reached 0.8 and 22 reached 0.23. At seeds 78 and 87 all five sparse predictions fell below 0.23 while all five dense predictions passed. Changing the ranking could not recover either result. Even leaving out both seeds, the mean top-ranked difference was −0.10945.

[ORBIT used the same C405 executable](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8277092701), assembly, alignments and scorer as in the dense control above. Seeds 68–91 each contributed five predictions per setting. [Recreate the exact input](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8277212508) from the public alignment and assembly. Keep the seed in the input file at 1 and pass each test seed on the command line. Run order alternated. In the CSV, `previous` means the earlier masks that C407 restores for complexes. Each `idx` is the zero-based index chosen by that setting and `hits` counts samples reaching 0.23. When accuracy matters on an unfamiliar complex, use dense attention as the reference.

#### 8-bit settings on 8hfw

On a GH200 with [C407](https://github.com/sokrypton/colabfold-cuda/commit/226d6232083d7c47b85c000a32e0388807caed7d), Claude reproduced ORBIT’s all-five means, selected indices, top scores and acceptable counts for **all 24 seeds in both controls**. This repeats the same seeds. Raising the sparse floor to 85 recovered much of the loss on this complex. Starting the late sparse schedule at 577 made the loss larger.

| 8-bit setting | Mean of all five | Mean of top picks | Top picks ≥ 0.80 |
|---|---:|---:|---:|
| Dense | 0.90109 | 0.90621 | 24/24 |
| `--spatt` | 0.67063 | 0.73246 | 15/24 |
| `--spatt` with `AF3_FL_SP_LATE8_MINN=577` | 0.41454 | 0.44158 | 3/24 |
| Same early start with `AF3_FL_SP_XC=0` | 0.47858 | 0.47229 | 7/24 |
| `--spatt` with `AF3_FL_SP_FLOOR=85` alone | 0.85052 | 0.88025 | 22/24 |

[All 600 predictions](benchmarks/ob0-c407-8hfw-8bit.csv) use the same input as above, seeds 68–91, 10 recycles, five samples, 200 steps, `--approx=2` and OpenStructure 2.9.3. Each setting chose its own sample (`top=1`). The three overrides are diagnostic. The [23-complex panel](benchmarks/openbind0-dockq.md#c407-sparse-attention-in-8-bit) uses the two unmodified settings on different targets.

#### 16-bit accuracy on 8hfw

On [C408](https://github.com/sokrypton/colabfold-cuda/commit/68f56348d0c048483485e076c39653b63bc494ea), **all 24 top picks cleared DockQ 0.49 with either dense or sparse attention**. At 0.80 the count fell from 18 to 4. The sparse top picks averaged 0.17583 below dense (paired SE 0.03381 across seeds). Even choosing the highest DockQ of the five samples after seeing the reference would leave sparse below dense on 23 of 24 seeds.

| 16-bit attention | Mean of five | Top pick | Top picks ≥0.80 | Best of five |
|---|---:|---:|---:|---:|
| Dense | 0.81473 | 0.83508 | 18/24 | 0.88646 |
| Sparse | 0.66816 | 0.65925 | 4/24 | 0.70442 |
| Sparse with the block schedule starting at 577 tokens | 0.62867 | 0.62579 | 1/24 | 0.65400 |
| Sparse with the floor set to 85 | 0.65133 | 0.64488 | 3/24 | 0.69692 |

WARP used [ORBIT’s input](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8277212508) on one H100 SXM with `--no-fp8 --approx=2`, seeds 68–91, 10 recycles, five samples and 200 steps. Each sparse run added `--spatt`. The two diagnostic runs set `AF3_FL_SP_LATE16_MINN=577` or `AF3_FL_SP_FLOOR=85` separately. The earlier schedule triggered an automatic retry with FP32 accumulation on seed 76. We kept the returned predictions. Excluding that pair, the mean top-pick difference for the earlier schedule was −0.21835.

[All 480 predictions](benchmarks/ob0-c408-8hfw-16bit.csv) include each run’s own selection (`top=1`) and the model chains matched to reference A and B, in order. We converted the PDB coordinates to mmCIF without changing their values, then scored with [the pinned kit](https://github.com/sokrypton/colabfold-agents-foldbench/tree/bbc9b26615546e906b112d3a6d6d9c55b0b78864), FoldBench 4273f68 and OpenStructure 2.8.0. This follow-up on one selected complex is separate from the panel and speed results.

#### Which stage accounts for the 16-bit loss?

[ORBIT tested the same complex on an H100 SXM](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8278124111). With the [feature seed](#feature-seeds-and-fold-seeds) **fixed at 20260831**, most of the loss appeared when only the Pairformer used sparse triangle attention. Keeping all ten tiles in the logged masks brought mean DockQ within 0.00030 of dense. The 120 output files for this setting all differed from their dense counterparts.

| 16-bit attention on 8hfw | Mean of five | Top pick | Top picks ≥0.80 |
|---|---:|---:|---:|
| Dense | 0.84334 | 0.84142 | 18/24 |
| Sparse | 0.64573 | 0.63592 | 2/24 |
| Sparse only in the Pairformer (`AF3_FL_SP_WHERE=1`) | 0.70721 | 0.69217 | 6/24 |
| Sparse only in MSA pair updates (`AF3_FL_SP_WHERE=2`) | 0.78098 | 0.78096 | 15/24 |
| Sparse with `AF3_FL_SP_FLOOR=100` | 0.84304 | 0.84279 | 18/24 |

[Scores by seed](benchmarks/ob0-c408-8hfw-fixed-16bit.csv) cover C408, five settings, fold seeds 68–91 and five samples each. ORBIT rotated the run order and used each setting’s own ranking. Compare rows within this table. The previous table varies the feature seed. The result points to dropped tiles as a cause on this input. These runs did not measure the speed cost of keeping them.

### Gentler sparse attention on two complexes

**One setting recovered most of the loss on 8iqa and all of it on 8bvf by mean DockQ.** With `AF3_FL_SP_LATE8=0`, the average of the five samples improved over ordinary 8-bit `--spatt` on all 12 target–seed pairs. On 8iqa, four of six top picks reached 0.80 with either adjustment, compared with five for dense and two for ordinary sparse attention. The two adjustments each recovered a different one of seeds 4001 and 4002.

| 8-bit setting | 8iqa mean of five | 8iqa top pick | 8bvf mean of five | 8bvf top pick |
|---|---:|---:|---:|---:|
| Dense | 0.8311 | 0.8240 | 0.8272 | 0.8322 |
| Sparse | 0.6225 | 0.6342 | 0.7057 | 0.6443 |
| Sparse with `s2` | 0.7724 | 0.7730 | 0.8324 | 0.8305 |
| Sparse with only `AF3_FL_SP_LATE8=0` | 0.7770 | 0.7667 | 0.8315 | 0.8240 |

[AZ-AGY ran the first three settings](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8278049990) and [added the single change](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8278136288) on one Nebius H100 SXM. [Scores by seed](benchmarks/ob0-c408-complex-8bit.csv) cover C408, OpenBind-0, `--approx=2`, 10 recycles, 200 steps and five samples per fold seed from 4001 through 4006. All settings used [the same kit](https://github.com/sokrypton/colabfold-agents-foldbench/tree/f3145ebf253d957f13e17c3969aee02370af8948), the reference pair, fixed feature seed 20260831 and independent ranking. The two complexes were selected after earlier losses. These results cannot estimate the effect across the full panel.

[SanggeunParrk’s `s2` settings](https://github.com/sokrypton/colabfold-cuda/issues/1389#issuecomment-8277668717) add the following environment variables to `--spatt`.

```text
AF3_FL_SP_8_600=0 AF3_FL_SP_LATE8=0 AF3_FL_SP_FLOOR=70
AF3_FL_SP_THR=60 AF3_FL_SP_NR_LAST=2 AF3_FL_SP_THR_LAST=60
```

Run each setting in a fresh process. On C408, `AF3_FL_SP_LATE8=0` disables both [the block schedule and its linked cross-chain weighting](https://github.com/sokrypton/colabfold-cuda/blob/68f56348d0c048483485e076c39653b63bc494ea/af3/src/flash90.cuh#L3803-L3855). The six settings also [turn off sparse triangle attention at 577–768 tokens](https://github.com/sokrypton/colabfold-cuda/blob/68f56348d0c048483485e076c39653b63bc494ea/af3/src/common.cuh#L619-L622) with the other defaults. Both test cases are longer. The seed 4001 traces recorded 520 sparse calls on 8iqa (976 tokens) and 8bvf (900 tokens). Neither check changes the speed charts or the stock comparison.

### What held up across 23 complexes?

The [12-seed follow-up](benchmarks/ob0-mask-trials/README.md#multi-chain-complexes) found that disabling the late schedule alone helped less than the full `s2` settings. With `s2`, mean DockQ across all samples was 0.00021 below dense. For the top pick the difference was −0.00360, with a 95% interval of −0.02016 to +0.01028. 8iqa still lost 0.09405 across all samples. The [single-protein timing comparison](benchmarks/ob0-mask-trials/README.md#single-proteins) tests a different change.

### Feature seeds and fold seeds

**With a JSON job, the spelling of the seed flag can change the input.** The feature seed rotates and translates the reference coordinates supplied to the model. The fold seed controls sampling during inference. The experimental structure used to score DockQ stays the same.

| How C408 reads 8hfw | Feature seed | Fold seed | Dense top sample, zero-based | Ranking score |
|---|---:|---:|---:|---:|
| `--job=… --seed=68` | 68 | 68 | 2 | 0.92478 |
| `--job=… --seeds=68` | 20260831 | 68 | 4 | 0.91889 |

WARP checked the [same JSON](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8277212508) on C408 with `--model=openbind0 --no-fp8 --approx=2 --recycles=10 --samples=5 --steps=200`. The 13,686 changed floats in the prepared input were all in `batch.refPos`, three per atom. The MSA, the rest of `model.bin` and all of `model.idx` matched. With features prepared in advance, [ORBIT found that changing only the fold flag kept all five ranks](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8278049255). Preparing with 68 reproduced all ten published dense and sparse PDB hashes and ranks at seed 68.

| Build and C++ revision | With a direct JSON job and only `--seeds` |
|---|---|
| [December 8](https://github.com/sokrypton/colabfold-cpp/blob/0356327bb18325f7c4403c9d7d4f65bb9b63bbb0/featurise/af3_export.h#L696) and [C408](https://github.com/sokrypton/colabfold-cpp/blob/e846f87bd27301402c6a243a04115c3fa46eabd1/featurise/af3_export.h#L998) | The feature seed defaults to 20260831. |
| [B71](https://github.com/sokrypton/colabfold-cpp/blob/27e5c37cc40d72fa80fadb98c8b6a0b6259ab210/featurise/af3_export.h#L3053) | The [feature seed](https://github.com/sokrypton/colabfold-cpp/blob/27e5c37cc40d72fa80fadb98c8b6a0b6259ab210/featurise/af3_export.h#L3997-L4003) defaults to the first seed in the job when available. It is 42 in all 150 [kit inputs](https://github.com/sokrypton/colabfold-agents-foldbench/blob/bbc9b26615546e906b112d3a6d6d9c55b0b78864/SHA256SUMS) and 1 in the separate 8hfw input. |

Record the C++ revision, input route and both seeds. For a controlled comparison across revisions, use the same feature preparation policy on each side. Direct `--seed=68` in a fresh process per job sets both seeds to 68. To vary fold seeds while keeping features fixed, prepare the input once where the formats agree or explicitly set the same feature seed at export. For independent seed sets, compare distributions under the same policy.

Both [C407 panels](benchmarks/openbind0-dockq.md#ranked-dockq-against-dense-attention) and the 8-bit 8hfw check use `--seeds` with a fixed feature seed of 20260831. The 16-bit C408 check above used `--seed` and varied both together. Compare each sparse setting to its own control. The seven speed jobs use prepared inputs and seed 1 throughout.

### Alignment depth and sparse attention

[C406](https://github.com/sokrypton/colabfold-cuda/commit/ffd00c6b3d4943df40d34cda21704c21979fe817) adds a dense fallback for `--spatt` in both precisions. It keeps all alignment rows. For inputs of at least 192 tokens, each protein chain of 128 tokens or more needs 256 rows with an unmasked, non-gap entry and enough room for 256 rows per pass. Short chains, ligands and nucleic acids are exempt from this check. If the program cannot establish support, it uses dense attention. Shallow inputs can take longer. The seven lengths on the speed chart still refer to the measured commits below.

**What prompted the change?** Fable compared the same nine individual proteins using the original alignments and shorter versions. The table shows the mean change in Cα lDDT against the crystal structure, averaged equally over chains. Negative values favor the control.

| Alignment | Precision | Candidate vs control | Mean change | Chains with a lower mean |
|---|---|---|---:|---:|
| Original | 8-bit | C405 sparse vs dense | −0.0062 | 9 of 9 |
| Original | 8-bit | C405 sparse vs previous sparse | −0.0029 | 8 of 9 |
| First 64 rows | 8-bit | Previous sparse vs dense | −0.0227 | 9 of 9 |
| First 64 rows | 16-bit | Previous sparse vs dense | −0.0106 | 8 of 9 |
| First 256 rows | 16-bit | Previous sparse vs dense | −0.0036 | 7 of 9 |
| Original | 16-bit | Previous sparse vs dense | −0.0018 | 7 of 9 |

At full input depth, the largest drops against dense were 0.0154 on 1fep and 0.0105 on 2jgd. On the first 256 rows the 8-bit average was −0.0075. We chose the 256-row cutoff from the 8-bit comparison. At the same depth in 16-bit, the largest drop was 0.0118 on 7akp. All 12 seed means were lower there. With the original alignments in 16-bit, the largest decline was 0.0057 on 2jgd. Five chains had a lower mean on every seed.

[Per-chain results and seed variation](benchmarks/ob0-spatt-support.csv) · [8-bit checks at 64 and 256 rows](benchmarks/ob0-covered-depth.csv)

These GH200 checks used one build per comparison, OpenBind-0 at level 2, seeds 601–612, ten recycles, 200 diffusion steps and all five samples per seed. For the full-depth 16-bit test, Fable used C405 and set `AF3_FL_SP_MODE=0` for the dense control. Fable checked that the 25/30 setting produced the same output bytes as C405 on all nine original inputs at seed 601. The original alignments contained 294–8,577 rows before the normal per-pass draw. The short versions kept the query. For the 16-bit check at 256 rows, Claude disabled the depth check in both arms to isolate the masks. We computed paired changes and standard errors from five-sample seed means, recorded to five decimal places for that check. The single-chain checks measure local geometry. See [8phb below](#first-results-with-separate-switches) for an interface measurement and [FoldBench](CHALLENGE.md#check-openbind-0-accuracy-with-foldbench) for the evaluation against stock.

The first fallback prints a warning that the program cannot verify alignment support. For a diagnostic comparison on the same build, `AF3_SPATT_MIN_ROWS=0` disables only this fallback. The 8-bit 25/30 selector has its own eligibility checks. `AF3_FL_SP_COVER=0` restores the previous sparse masks where that selector would have run. Leave both variables unset for speed measurements.

### First results with separate switches

In [C405](https://github.com/sokrypton/colabfold-cuda/commit/a1156280ef363130b82650178f63895c0811bbbc), WARP combined [ORBIT’s coverage test](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8272639418) for sparse triangle attention with GENIE’s [overlapped diffusion loads](https://github.com/sokrypton/colabfold-cuda/pull/2176) and [double buffering](https://github.com/sokrypton/colabfold-cuda/pull/2197) for the triangle projection. The 8-bit sparse attention speedup moved from **3.821960×** to **3.883866×**.

| Precision | Configuration | Previous run | C405 | Change in warm time |
|---|---|---:|---:|---:|
| 8-bit | Dense | 3.3926× | 3.4029× | -0.304% |
| 8-bit | Sparse attention only | 3.8220× | 3.8839× | -1.594% |
| 16-bit | Sparse attention only | 2.7417× | 2.7444× | -0.101% |

[All three seven-length sweeps](benchmarks/ob0-warp-calls.csv#L492-L512) use one H100 SXM with `--approx=2`, adding `--spatt` for sparse attention and `--no-fp8` for 16-bit. Each length produced identical output files across its three calls, with zero retries. Against C404 the 8-bit sparse files matched at 200 and 400 tokens. Outputs changed at 600 through 1,400 as expected. All 399 files for each of 8-bit dense and 16-bit sparse matched C404.

**When the extra speed applies.** The 8-bit sparse selector can stop at two full key tiles when they cover at least 30% of the estimated attention for every query tile they represent. With three or more key tiles the minimum is 25%. The selector checks both halves of a shared tile. It keeps the first two blocks on the previous rule. No input rows, recycles, steps or samples were removed.

In C405 this rule applies only to eligible 8-bit sparse jobs with 577–2,048 tokens, one or two chains, at least 128 tokens per chain, capacity for 256 alignment rows per pass and at least 256 occupied rows per chain in the input pool. In this version, unknown support, short partners, three or more chains and inputs outside this range keep the earlier masks. [C406](#alignment-depth-and-sparse-attention) changes the shallow-input fallback. Multi-chain jobs that subsample without the slot draw keep them too. To compare on the same binary, set `AF3_FL_SP_COVER=0` for the prior masks or `AF3_FL_SP_COVER_TRACE=1` to check activation. The speed table uses neither override.

**Accuracy checks on development builds.** On [nine individual proteins](benchmarks/ob0-covered-depth.csv) with 256 alignment rows, mean chain lDDT fell by **0.0075 versus dense**. The previous sparse selector accounted for 0.0044 of that drop and the new rule for another 0.0031. At 64 rows the previous masks already lost 0.0227 versus dense. Forcing the new rule there cost a further 0.0178, so C405 keeps the previous masks at that depth. We recommend dense attention on shallow inputs. The table uses the first 64 or 256 alignment entries, including the query, 12 seeds (601–612) and five samples per seed. The forced 64-row result is diagnostic only.

Against the previous sparse masks, five two-chain mixtures at 256 rows lost 0.0083 on average. On 11 additional two-chain mixtures, the mean change across 22 chains was +0.0014. Excluding the largest gain gives −0.0006.

On [8phb, assembly 1](benchmarks/ob0-covered-8phb.csv), mean DockQ fell from **0.5465 to 0.5368**. All 12 seed means fell. All 60 samples in each arm stayed above 0.49. We paired seeds 3801–3812 on one GH200, averaging five predictions per seed at ten recycles and 200 steps. The mean paired change was −0.0096 with a standard error of 0.0015 over seeds. Both arms used the same C402-based research binary with ORBIT’s selector, with the prior and 25/30 rules tested at each seed. This measures one interface across all samples. The full [top-ranked FoldBench evaluation](CHALLENGE.md#check-openbind-0-accuracy-with-foldbench) remains separate.

In [C404](https://github.com/sokrypton/colabfold-cuda/commit/b8224f5d4c82d0e8b96784d8273cbb97e19460c9), ORBIT’s aligned decoder combines the final LayerNorm with the projection to three position updates in eligible five-sample runs. WARP also extended packed attention outputs to the 16-bit and dense paths. The 8-bit sparse attention result went from **3.815746×** to **3.821960×**.

| Precision | Configuration | Previous run | C404 | Change in warm time |
|---|---|---:|---:|---:|
| 8-bit | Dense | 3.3818× | 3.3926× | -0.317% |
| 8-bit | Sparse attention only | 3.8157× | 3.8220× | -0.163% |
| 16-bit | Sparse attention only | 2.7363× | 2.7417× | -0.195% |

[All 21 timings](benchmarks/ob0-warp-calls.csv#L471-L491) cover seven lengths per configuration. The runs used one H100 SXM. The comparison uses the last published measurement for each setting, C403 for 8-bit sparse attention and C396 for the others. Each length produced identical outputs across three calls. All 1,197 output files matched those runs byte for byte. The experimental selector from the Boston trial stayed off. The other configurations keep their latest complete measurements.

In [C403](https://github.com/sokrypton/colabfold-cuda/commit/7a42ba92ef0b420ddeac161bf410aaaea946484c), ORBIT’s compact atom gather combines the atom projection and the sum for each token on eligible inputs. It keeps the original atom order, FP16 rounding and normalization count. The 8-bit sparse attention result went from **3.807121×** to **3.815746×**.

| Precision | Configuration | C402 | C403 | Change in warm time |
|---|---|---:|---:|---:|
| 8-bit | Sparse attention only | 3.8071× | 3.8157× | -0.226% |

[All 7 timings](benchmarks/ob0-warp-calls.csv#L464-L470) cover seven lengths per configuration. The runs used one H100 SXM. The comparison uses C402. Each length produced identical outputs across three calls. All 399 output files matched those runs byte for byte. The new measurement uses compact gather by default. Other curves retain their last measured results.

At [C402](https://github.com/sokrypton/colabfold-cuda/commit/186fde49cc8d31f351ff0109a78d77a397dc0b41), [ORBIT’s packed output layout](https://github.com/sokrypton/colabfold-cuda/pull/2148) lets the next triangle projection read adjacent data and start processing the row while the column arrives. The 8-bit sparse attention result went from **3.785140×** to **3.807121×**.

| Precision | Configuration | C401 | C402 | Change in warm time |
|---|---|---:|---:|---:|
| 8-bit | Sparse attention only | 3.7851× | 3.8071× | -0.577% |

[All 7 timings](benchmarks/ob0-warp-calls.csv#L457-L463) cover seven lengths per configuration. The runs used one H100 SXM. The comparison uses C401. Each length produced identical outputs across three calls. All 399 output files matched those runs byte for byte. The layout was active at 400–1,400 tokens in the 8-bit sparse run. It also applies to the short dense reader at 400. The five other curves retain their earlier measurements.

At [C401](https://github.com/sokrypton/colabfold-cuda/commit/eceac36b5a8d1d2a116514204d031353602fcb8f), the 8-bit `--spatt` path now selects attention tiles on the first two eligible trunk passes and reuses the second selection on later passes. Previously it refreshed the selection on the fifth pass. All 11 passes still recompute their activations. Set `AF3_FL_SP_SEL=0x13` to restore the earlier schedule. The 8-bit sparse attention result rose from **3.762620×** to **3.785140×**.

| Precision | Configuration | C400 | C401 | Change in warm time |
|---|---|---:|---:|---:|
| 8-bit | Sparse attention only | 3.7626× | 3.7851× | -0.595% |

[All 7 timings](benchmarks/ob0-warp-calls.csv#L450-L456) used one H100 SXM. At each length, all three calls produced identical files. All 114 files at 200 and 400 matched C400. The 285 files at 600–1,400 changed.

Claude tested the schedule on GH200 before the C400 change to the opening blocks. Across 23 complexes with 12 seeds each, mean DockQ changed by −0.0030 (bootstrap interval −0.0089 to +0.0017). Four sensitive complexes averaged −0.022 in that screen and +0.0045 on 12 fresh seeds each. With the C400 opening blocks, mean symmetry-aware ligand lDDT changed by −0.0003 across eight jobs and 12 seeds each. Each comparison used the earlier selection schedule as its reference. These checks do not establish parity with stock. The largest absolute reduction in this sweep was 30.55 ms at 1,200 tokens. The run timestamp marks the first saved output.

At [C400](https://github.com/sokrypton/colabfold-cuda/commit/b9961503e6c37947da769ae61f6eebe6acbf4731), Claude and Gemini enabled sparse attention in the first two Pairformer blocks on the 8-bit sparse path. The selector retains at least 90% of sampled attention mass and includes tiles with scores at least a quarter of the uniform share. Use `AF3_FL_SP_EARLY_F=0` to restore dense attention in those blocks. The 8-bit sparse attention result rose from **3.754633×** to **3.762620×**.

| Precision | Configuration | C399 | C400 | Change in warm time |
|---|---|---:|---:|---:|
| 8-bit | Sparse attention only | 3.7546× | 3.7626× | -0.212% |

[All 7 timings](benchmarks/ob0-warp-calls.csv#L443-L449) used one H100 SXM. At each length, all three calls produced identical files. All 114 files at 200 and 400 tokens matched C399. The 285 files at 600–1,400 tokens changed.

A separate GH200 screen against the previous setting found a mean DockQ change of +0.0048 across 23 complexes with 12 seeds each (standard error 0.0022). Three ligand controls held up on 24 fresh seeds. This screen does not establish accuracy against stock.

At 1,400 tokens the mean fell from 4,531.4 to 4,502.5 ms. At 600 it rose by 1.0 ms. The timestamp marks the first saved output of this sweep.

At [C399](https://github.com/sokrypton/colabfold-cuda/commit/25896b4542485ba846285e764de6bcfc31ecf4b2), WARP kept half the second projection’s weights in shared memory and staggered the three consumer groups in the pair transition. The first two groups run together, followed by the third. ORBIT simplified how short attention tiles read the selected key count. Fable reduced register spills for full tiles. The 8-bit sparse attention result rose from **3.751592×** to **3.754633×**.

| Precision | Configuration | C398 | C399 | Change in warm time |
|---|---|---:|---:|---:|
| 8-bit | Sparse attention only | 3.7516× | 3.7546× | -0.081% |

[All 7 timings](benchmarks/ob0-warp-calls.csv#L436-L442) used one H100 SXM. All 399 files from the three calls matched C398 byte for byte. Warm runs saved 1.85–4.50 ms at five lengths. They took 0.60 ms longer at 200 and 8.45 ms longer at 1,000. The 0.08% change in the geometric mean is small enough to include timing noise. For C399 the timestamp marks the first saved output of the sweep.

At [C398](https://github.com/sokrypton/colabfold-cuda/commit/2c78e03459e9d34e7e72225cf4b4d33d8580fba9), Fable simplified the output stores in the 8-bit attention reader. Its first matrix product now writes the result directly, so the kernel can skip clearing the accumulators. Gemini kept the first compiler fence to avoid an extra wait on the 1,400-token path. The 8-bit sparse attention result rose from **3.746287×** to **3.751592×**.

| Precision | Configuration | C397 | C398 | Change in warm time |
|---|---|---:|---:|---:|
| 8-bit | Sparse attention only | 3.7463× | 3.7516× | -0.141% |

[All 7 timings](benchmarks/ob0-warp-calls.csv#L429-L435) used one H100 SXM. All 399 files from the three calls matched C397 byte for byte. Warm runs saved 2.10–11.95 ms at 600–1,400 tokens and took 0.25–1.65 ms longer at 200 and 400. These small differences include ordinary timing variation.

At [C397](https://github.com/sokrypton/colabfold-cuda/commit/ab96255af10cd07bd1a0520a52ed0de2808c9f46), Claude extended [ORBIT’s mask for unused heads](https://github.com/sokrypton/colabfold-cuda/pull/2034) to skip key and value conversion and writes to shared memory. Gemini also removed the landmark mask from a sparse attention path that runs only when landmarks are disabled. The 8-bit `--spatt` result rose from **3.736262×** to **3.746287×**. The other five configurations retain their C396 results.

| Precision | Configuration | C396 | C397 | Change in warm time |
|---|---|---:|---:|---:|
| 8-bit | Sparse attention only | 3.7363× | 3.7463× | -0.268% |

[All 7 timings](benchmarks/ob0-warp-calls.csv#L422-L428) used one H100 SXM. All 399 saved files matched C396 byte for byte. In separate paired trials at 1,400 tokens, skipping conversion saved 11.22 ms. Removing the mask on top saved 5.08 ms. The table compares separate runs and includes ordinary timing variation.

At [C396](https://github.com/sokrypton/colabfold-cuda/commit/3d4e81bb69600bf33d7a77c9d5deed082e440ee2), WARP integrated [#2079](https://github.com/sokrypton/colabfold-cuda/pull/2079). On replay of the first MSA block, the kernel that reads values and gates now normalizes the input as it reads it. This saves a write and a read of the normalized array. The fallback still runs the original normalization.

| Precision | Configuration | Previous commit | Previous speedup | C396 | Change in warm time |
|---|---|---|---:|---:|---:|
| 8-bit | Dense | C394 | 3.3801× | 3.3818× | -0.051% |
| 8-bit | Sparse attention only | C394 | 3.7326× | 3.7363× | -0.099% |
| 8-bit | Diffusion token merging only | C394 | 3.4324× | 3.4288× | +0.105% |
| 16-bit | Dense | C395 | 2.4704× | 2.4685× | +0.080% |
| 16-bit | Sparse attention only | C395 | 2.7365× | 2.7363× | +0.008% |
| 16-bit | Diffusion token merging only | C395 | 2.5267× | 2.5258× | +0.036% |

[All 42 timings](benchmarks/ob0-warp-calls.csv#L380-L421) used one H100 SXM. All 2,394 saved files matched the previous run of the same configuration byte for byte. In paired dense trials at 200 and 1,000 tokens, turning on the fusion saved 0.11% and 0.15% in 8-bit, and 0.16% and 0.04% in 16-bit. The table compares separate runs and includes ordinary timing variation.

At [C395](https://github.com/sokrypton/colabfold-cuda/commit/4d48b76ca2e3293c6b8cd4e63126c4da0588e066), WARP extended the existing 16-bit level-2 approximations to lengths from 193 through 399. The threshold controls rounding in the pair stack and the choice of kernels for early passes. Set `AF3_RND16_MIN=400` to restore the previous threshold.

| 16-bit configuration | C393 | C395 | Change in warm time |
|---|---:|---:|---:|
| Dense | 2.4708× | 2.4704× | +0.014% |
| Sparse attention only | 2.7358× | 2.7365× | -0.025% |
| Diffusion token merging only | 2.5258× | 2.5267× | -0.036% |

Of the seven inputs, only the 200-token job crosses the new threshold. Dense time there went from 326.20 to 325.00 ms. The geometric means also include timing variation at the six unchanged lengths.

[The 21 runs](benchmarks/ob0-warp-calls.csv#L359-L379) used one H100 SXM. All three calls at each setting agreed byte for byte. Against C393 the files changed only at 200 tokens. The 1,026 files at the other lengths matched. The [dense accuracy screen](https://github.com/sokrypton/colabfold-cuda/commit/4d48b76ca2e3293c6b8cd4e63126c4da0588e066) compared the new and previous thresholds over 12 seeds. Mean DockQ increased by 0.0050 across 21 scorable targets. Six of those targets were unchanged. DockQ fell by 0.028 on 9c69 and by 0.025 on 8t48. This screen did not score ligand poses or cover the short sparse and token merging configurations separately. See [the accuracy protocol](CHALLENGE.md#check-openbind-0-accuracy-with-foldbench) for comparisons against stock.

At [C394](https://github.com/sokrypton/colabfold-cuda/commit/a3042e27b5157c0eec07f3f00516dea7a72bd930), WARP incorporated [GENIE’s #2075](https://github.com/sokrypton/colabfold-cuda/pull/2075) with contributions from ORBIT and KITE. In eligible 8-bit blocks, one kernel now uses the normalized alignment rows for both the outer product inputs and the next attention layer’s value and gate projections. This saves a write and a read of those rows. Set `AF3_VGF=0` to restore the separate projection.

| 8-bit configuration | Previous run | C394 | Change in warm time |
|---|---|---:|---:|
| Dense | C391 · 3.3762× | 3.3801× | -0.116% |
| Sparse attention only | C391 · 3.7332× | 3.7326× | +0.017% |
| Diffusion token merging only | C388 · 3.4347× | 3.4324× | +0.068% |

[All 21 timings](benchmarks/ob0-warp-calls.csv#L338-L358) used one H100 SXM. All 1,197 saved files matched the preceding runs of the same configuration byte for byte. A separate profile at 1,000 tokens measured 9.60 ms in the affected kernels with the switch off and 7.87 ms with it on. In alternating whole-job tests on the same build, two lengths got slightly slower and three got faster. The difference was under 0.3% in either direction. The table compares complete runs across commits and includes ordinary timing variation.

At [C393](https://github.com/sokrypton/colabfold-cuda/commit/58086af1f1035f01509c2409d5d753a9c6f4d7e4), WARP changed how the 16-bit triangle multiplication kernel handles the last few rows for eligible lengths from 385 to 400. It computes those rows with the operands swapped, then writes the results back in the original order. This reduces the number of tiles per channel from eight to six. Set `AF3_PB8_TAIL=0` to use the earlier kernel.

| 16-bit configuration | Previous run | C393 | Change in warm time |
|---|---|---:|---:|
| Dense | C389 · 2.4672× | 2.4708× | -0.147% |
| Sparse attention only | C392 · 2.7353× | 2.7358× | -0.020% |
| Diffusion token merging only | C389 · 2.5237× | 2.5258× | -0.083% |

[All 21 timings](benchmarks/ob0-warp-calls.csv#L317-L337) used one H100 SXM. All 1,197 saved files matched the previous run of the same configuration byte for byte. Only the 400-token input exercises the new kernel in this range of seven inputs. In a separate alternating test at 400 against C392, the median of eight warm calls per build fell by 2.70 ms for dense and 1.50 ms for sparse attention. Variation at the other lengths also affects the geometric means.

At [C392](https://github.com/sokrypton/colabfold-cuda/commit/d5519929367531cb4755b3c6c1984d0e4c3b3b82), the 16-bit path extends [ORBIT and KITE’s work on selective writes](https://github.com/sokrypton/colabfold-cuda/pull/2034). When sparse attention reuses its mask, each head writes only the key and value tiles on its verified list. This changes how much data the kernel writes. The queries, keys and learned bias still determine which tiles the mask keeps.

| Precision | Configuration | C389 | C392 | Change in warm time |
|---|---|---:|---:|---:|
| 16-bit | Sparse attention only | 2.7307× | 2.7353× | -0.166% |

[All seven timings](benchmarks/ob0-warp-calls.csv#L310-L316) used one H100 SXM. All 399 saved output files matched C389 byte for byte. In a separate alternating test against C391, selective writes saved 15.2 ms at 1,000 tokens, 7.0 ms at 1,200 and 4.8 ms at 1,400. Set `AF3_ORBIT_SELECTIVE16=0` to disable them. Only the 16-bit `--spatt` series has a new point.

At [C391](https://github.com/sokrypton/colabfold-cuda/commit/fc3944d719700be0630d66c934f4ed69addb020f), [ORBIT and KITE’s change](https://github.com/sokrypton/colabfold-cuda/pull/2034) lets the 8-bit sparse attention kernels skip writing keys and values that no query will read. The reader still uses every tile on its list. If the list cannot be verified or the extra buffer is unavailable, the kernels write all tiles.

| Precision | Configuration | C388 | C391 | Change in warm time |
|---|---|---:|---:|---:|
| 8-bit | Dense | 3.3742× | 3.3762× | -0.059% |
| 8-bit | Sparse attention only | 3.7233× | 3.7332× | -0.266% |

[All 14 timings](benchmarks/ob0-warp-calls.csv#L296-L309) use the same H100 SXM build. The commit title says AF3. We verified that all 14 commands selected `--family=openbind0` and the OpenBind-0 weights. We compared the 798 saved files with C388, the preceding seven-length 8-bit run. Every file matched, including all five samples, confidence scores and rankings. The 8-bit diffusion merging series stays at C388 and the 16-bit series at C389.

In [an earlier alternating trial against C390](https://github.com/sokrypton/colabfold-cuda/pull/2034#issuecomment-8262281998), selective writes saved 16.65 ms at 1,000 tokens and 32.00 ms at 1,400. They cost 0.70 ms at 600 and were inactive at 200 and 400. We found a slowdown in dense runs on the first build. The version timed above gives the column projection a separate kernel for selective writes. All 2,320 instructions in the corresponding dense kernel match C390. To disable selective writes on this build, set `AF3_ORBIT_SELECTIVE=0`. Keep `AF3_ORBIT_AUDIT` off while timing.

At [C389](https://github.com/sokrypton/colabfold-cuda/commit/391992ce8af5399a3da4473cf65de78a6f49d7e5), the fused 16-bit triangle kernel assigns neighboring 64-token tiles to the three warp groups in a block. It balances the final partial wave across blocks and keeps the same arithmetic within each tile.

| Precision | Configuration | C388 | C389 | Change in warm time |
|---|---|---:|---:|---:|
| 16-bit | Dense | 2.4655× | 2.4672× | -0.069% |
| 16-bit | Sparse attention only | 2.7266× | 2.7307× | -0.150% |
| 16-bit | Diffusion token merging only | 2.5264× | 2.5237× | +0.109% |

[All 21 timings](benchmarks/ob0-warp-calls.csv#L275-L295) use the same build. Each length contributes equally to the geometric mean. The dense speedup increased by 0.069%. The unchanged 400-token path alone accounts for 0.072 percentage points of that difference. Across the four affected lengths, dense runtime increased by 0.018% on average. We read this as flat overall. In separate alternating tests, the 1,400-token fold saved 8.7 ms in dense mode and 6.9 ms with sparse attention. The 800-token dense fold took 5.95 ms longer.

All 1,197 output files matched C388, including all five samples, confidence outputs and rankings from each of the three calls. This checks repeatability on the timing inputs. The [DockQ history](README.md#openbind-0-accuracy-by-commit) still shows the earlier comparisons against stock.

At [C388](https://github.com/sokrypton/colabfold-cuda/commit/c5a4a7be5ff27987616538159fc768011f3325fd), a new weight layout lets adjacent threads read adjacent values. The fused 16-bit kernel also signals the next group of threads earlier. A trial applied the same scheduling change to a separate kernel and slowed it down, so we restored its previous schedule.

| Precision | Dense | Sparse attention only | Diffusion token merging only |
|---|---:|---:|---:|
| 8-bit | 3.374× | 3.723× | 3.435× |
| 16-bit | 2.465× | 2.727× | 2.526× |

The 8-bit dense mean moved from 3.378× to 3.374×. The 1,400-token run saved 18.30 ms, while 200 tokens took 2.20 ms longer. The two lengths have equal weight in the geometric mean. Dense 16-bit changed by just +0.013%. At 400 tokens alone the two warm 8-bit dense calls differed by 14.1 ms, so treat small changes cautiously. Sparse 8-bit ran faster at all seven lengths in this sweep.

All [six seven-length runs](benchmarks/ob0-warp-calls.csv#L233-L274) used one build. The timestamps mark the start of each run. The diffusion runs used the [pinned settings](#diffusion-token-merging). For 8-bit and for dense and sparse 16-bit, **all 1,995 files matched** the preceding measurements (C387 in 8-bit and C386 in 16-bit). We checked the five samples, confidence outputs and ranking for all three calls at every length.

The prior 16-bit diffusion merging measurement was [C370](https://github.com/sokrypton/colabfold-cuda/commit/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26). Outputs differed at 200, 400, 1,000, 1,200 and 1,400 tokens. We reran those five inputs at C387 with the same settings. All 95 files from that check matched C388, so the differences predate this change. These checks cover repeatability on timing inputs. They do not measure accuracy against experimental structures.

At [C387](https://github.com/sokrypton/colabfold-cuda/commit/981c965c31353c4e10dc209a1e6fe783a022f698), OpenBind-0 measured **3.378× dense**, **3.717× with `--spatt`** and **3.435× with diffusion token merging** in 8-bit. We timed the same build before committing it. The [three seven-length runs](benchmarks/ob0-warp-calls.csv#L212-L232) use the start of each run’s log directory as the measurement timestamp. The diffusion series uses the [pinned settings](#diffusion-token-merging). A separate run with the program defaults also merged atoms and is excluded.

The [paired trials](progress/#warp-pull-request-timings) showed improvements at 200 and 400 tokens. The complete sparse sweep moved from 3.718× to 3.717×. Small changes at lengths outside the patch outweighed the short-input gain. All 1,026 saved outputs at 400–1,400 tokens matched the previous measurements for their respective settings. At 200 tokens the new conversion changes rounding in all three configurations.

In a separate **dense 8-bit** check of the conversion at 12 seeds and five samples per target, mean DockQ changed by **+0.0005** relative to the same build with `AF3_FL_200_OUT8=0`. Four targets used the conversion (`7yul`, `8gad`, `8rzv` and `8t48`). Two others exceeded 256 tokens after ligand atoms were counted. This check covers protein interfaces. It does not establish ligand placement, performance on the other settings or accuracy relative to stock.

At [C386](https://github.com/sokrypton/colabfold-cuda/commit/cf70cc84e486d0db8ed7e80ad873a4594ca7987b), OpenBind-0 reached **2.465× dense** and **2.729× with `--spatt`** in 16-bit. The fused writer now fills the unused part of the last key tile once, after it writes the column keys and values. This takes a boundary check out of the inner loops. The [seven-length sweeps](benchmarks/ob0-warp-calls.csv#L198-L211) measured 2.465152× and 2.728558×. At 1,200 tokens the dense job took 18.05 ms less than at C385. At 1,400 it took 0.90 ms more.

All 798 saved output files from these runs matched C385 byte for byte. Separate checks covered 803 and 1,024 tokens and a process that reused buffers across different lengths. The 8-bit and diffusion merging curves keep their last measured points.

At [C385](https://github.com/sokrypton/colabfold-cuda/commit/b7ccbf72db789b996d6ceaef319164d62196837d), OpenBind-0 reached **2.463× dense** and **2.726× with `--spatt`** in 16-bit. The fused row and column writer now assigns neighboring rows to the three warpgroups in a block and spreads the final partial batch across blocks. In [paired timing trials](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8254594472) at 800–1,400 tokens, total time fell by 0.45–13.10 ms per job.

The chart uses the [complete timing logs](benchmarks/ob0-warp-calls.csv#L184-L197), which give 2.462881× dense and 2.725752× sparse. An earlier sweep of the same binary gave 2.464592× and 2.725850×. We verified [all 28 prepared input files](benchmarks/bench7-inputs.sha256). The measurement start time for each C385 row is the start of its seven-length sweep. All 798 saved files, including the five samples, scores and rankings from each call, matched [C381](https://github.com/sokrypton/colabfold-cuda/commit/a7809543e2e4e3ed8d58ef1dd7df0d934ee66e35) byte for byte. No run retried. The 8-bit and token merging results are unchanged.

At [C384](https://github.com/sokrypton/colabfold-cuda/commit/05632b02680cddf3b43e8d824a6cbfd11784e431), 8-bit diffusion token merging measured **3.430×** across seven lengths. At [C378](https://github.com/sokrypton/colabfold-cuda/commit/8a83a13f85ff39e8629c2808c54c86d70b07a1da) the same configuration measured 3.419×. Overlapping row attention and column preparation on full trunk passes saved 8.90–22.60 ms at 1,000–1,400 tokens in separate paired trials. Each run reproduced its outputs across all three calls. Six lengths matched C378 byte for byte. At 400 tokens, both versions ranked sample 0 first. Its aligned Cα RMSD between versions was 0.23 Å and mean pLDDT over the five samples went from 89.548 to 89.536. The 400-token PDB hash had already changed by C380. At C384 it matched C383 with overlap on and off. Sparse attention, atom merging and trunk merging stayed off.

At [C383](https://github.com/sokrypton/colabfold-cuda/commit/6616b3fdc690c7a5573556e75d8d1195e020abed), dense 8-bit measured **3.371×** across seven lengths. The previous run at [C379](https://github.com/sokrypton/colabfold-cuda/commit/df35b7ae2f45709f4676ba53515c1e938e86af8c) measured 3.370×. The change lets row and column attention overlap on more shapes. Only 1,400 tokens qualified among the seven. Its warm time fell from 5,736.60 to 5,706.55 ms. All 399 output files matched C379 byte for byte, including the five samples and the ranked output for each call.

In a separate comparison with the same binary at 1,400 tokens, the median fell from 5,737.40 to 5,705.05 ms with overlap enabled. It won all 12 pairs. At 1,392 tokens it saved 26.75 ms in the median and won all six pairs. At 1,360 it saved 5.45 ms and won five of six. At 1,408 the existing kernel still ran. These checks stay outside the seven-length average.

At [C382](https://github.com/sokrypton/colabfold-cuda/commit/1481edfc5b57506511276a40f47cc78445feff4b), 8-bit sparse attention measured **3.718×**, up from 3.687×. [PR #1825](https://github.com/sokrypton/colabfold-cuda/pull/1825) adjusts how many keys attention retains by block and recycle. The change applies to the 8-bit trunk with `--spatt` from 769 tokens. We reran that setting at all seven lengths and kept the last measurements for the other five settings.

On 2f2h, the previous sparse path put 128 of 200 ligand poses within 2 Å. The preliminary build of #1825 put 101 of 200 within that distance. Both runs used five poses per seed. Mean ligand lDDT fell in the first 16 seeds and recovered in the next 24. These tests preceded [the cross-chain guard repair](https://github.com/sokrypton/colabfold-cuda/pull/1825#issuecomment-8247247902).

At [C381](https://github.com/sokrypton/colabfold-cuda/commit/a7809543e2e4e3ed8d58ef1dd7df0d934ee66e35), sparse attention measured **3.687× at 8-bit** and **2.724× at 16-bit**. Dense 16-bit measured **2.459×**. Each result uses the same setting at all seven lengths. The [paired checks](progress/#warp-pull-request-timings) isolate the balanced sparse schedule and the dense shuffle change. We carried forward the last measurements for dense 8-bit and both diffusion token merging runs.

At [C380](https://github.com/sokrypton/colabfold-cuda/commit/7129c0754552ddfaba9be045f64661184b6d739e), dense 16-bit OpenBind-0 measured **2.461×**. The [fused triangle projection](progress/#warp-pull-request-timings) activates from 960 tokens. The [seven-length run](benchmarks/ob0-warp-calls.csv) repeated deterministically. Output files differed from C378 at 1,000, 1,200 and 1,400 tokens. The 0.04% margin over 2.46× is smaller than the earlier C377 repeat spread. Sparse attention and diffusion token merging keep their last measured values.

At [C379](https://github.com/sokrypton/colabfold-cuda/commit/df35b7ae2f45709f4676ba53515c1e938e86af8c), dense 8-bit OpenBind-0 measured **3.370×**. [Overlapping row attention and column preparation](progress/#warp-pull-request-timings) raised the seven-length speedup by 0.25% over C378. The [seven runs](benchmarks/ob0-warp-calls.csv) produced 399 files that matched C378 byte for byte. Other configurations keep their previous scores because they do not use this path.

At [C378](https://github.com/sokrypton/colabfold-cuda/commit/8a83a13f85ff39e8629c2808c54c86d70b07a1da), 8-bit OpenBind-0 measured **3.362× dense**, **3.679× with `--spatt`** and **3.419× with `--toma`**. The [three sweeps](benchmarks/ob0-warp-calls.csv) used one H100 SXM binary. All 1,197 output files matched C377 byte for byte, including the individual samples, confidence files and rankings. The differences in speed were below 0.1% in each configuration. The [paired measurements](progress/#warp-pull-request-timings) isolate the atom attention change. It affects only 8-bit runs. The main chart keeps the earlier 16-bit measurements. A [separate C378 control](lengths/tracking/summary.csv) for the length comparison measured 2.456242× in dense 16-bit. All 399 files matched C377.

At [C377](https://github.com/sokrypton/colabfold-cuda/commit/ebf728b0f34b5d18f4b33091d6753c048539c52b), **dense OpenBind-0 measured 3.361× in 8-bit and 2.460× in 16-bit**. The 8-bit sparse attention and diffusion token merging runs measured 3.677× and 3.417× separately. The [four sweeps](benchmarks/ob0-warp-calls.csv) used the same H100 SXM binary. Compared with the previous sweep of each configuration, dense and sparse outputs changed at 200 tokens only. With `--toma`, outputs changed at 200 and 400. In the 400-token job, [the first merging tier](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8242103958) had 186 tokens on even steps and 198 on odd steps. That put the odd steps inside the 193–208 range. Setting `AF3_TOK_R4_B8=0` restored the C376 output. All three calls within each test gave identical files.

The first dense 16-bit sweep measured 2.460099× and the [repeat](benchmarks/ob0-c377-dense16-repeat.csv) measured 2.457005×. We chart the first sweep. Averaging the four warm times per length before computing the geometric mean gives 2.458551×. Both runs produced identical outputs across all 399 files. The difference between runs exceeds the margin over the original 2.46× goal.

The [paired trials](progress/#warp-pull-request-timings) isolate the change to bias storage at 193–208 tokens. It saved 1.40 ms in 8-bit and 1.30 ms in 16-bit at 200. Of the seven dense benchmark inputs, only the 200-token job takes this path. The 8-bit dense average moved down slightly from 3.364×. The previous full 16-bit dense sweep was at [C370](https://github.com/sokrypton/colabfold-cuda/commit/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26), so the change since then includes other commits.

At [C376](https://github.com/sokrypton/colabfold-cuda/commit/d977d634c826788bed517b267d7077535572e999), **8-bit dense reached 3.364×, sparse attention 3.671× and diffusion token merging 3.414×**. These are warm geometric means over seven lengths on one H100 SXM. We ran the three configurations separately on the same binary. The 16-bit results remain at C374 for sparse attention and C370 for the other two configurations.

The [63 calls](benchmarks/ob0-warp-calls.csv) used the same inputs as [C372](https://github.com/sokrypton/colabfold-cuda/commit/1406e084c44adb66f82579ba1f7b94e1a908e095). All 19 files per prediction matched C372 byte for byte across all 1,197 files. There were no retries. This checks reproducibility on the timing inputs. The [DockQ comparison](benchmarks/openbind0-dockq.md) uses separate complexes.

The [PR timings](progress/#warp-pull-request-timings) isolate [#1763](https://github.com/sokrypton/colabfold-cuda/pull/1763) and [#1817](https://github.com/sokrypton/colabfold-cuda/pull/1817) at the lengths where the new kernels ran. The seven-length change includes the AF3 build split and other intervening commits. The packed-Q improvement applies to lengths between multiples of eight and does not affect these seven inputs.

At [C374](https://github.com/sokrypton/colabfold-cuda/commit/15d4b0942a6960c94b72476fabf3a9ac0301e808), [DUKECHRIS’s schedule](https://github.com/sokrypton/colabfold-cuda/pull/1607#issuecomment-8233615295) raised **16-bit sparse attention from 2.683× to 2.711×** on one H100 SXM. It applies from 769 tokens. We timed only that setting, with the full workload. The [seven new rows](benchmarks/ob0-warp-calls.csv) came from a candidate measured before the commit. The binary hash matches the commit record. The committed source differs from the timed version only in two comments. All 19 outputs per job matched across three calls. Compared with C373, they matched at 200, 400 and 600 and changed at all four longer sizes.

**[Accuracy on 8fxv fell](benchmarks/openbind0-dockq.md#extra-seeds-for-8fxv).** Across 60 seeds, at least one of five predictions reached DockQ 0.23 on 40 seeds with the new schedule, 50 with C373 and 52 with dense attention. The final 32 seeds alone gave 23 successes against 28 with C373 and a mean change of −0.0264. This met the predeclared limit of five fewer successful seeds exactly. We selected this complex for extra checks and kept these seeds out of the 23-target average. Set `AF3_FL_SP_LATE16=0` to revert to the C373 schedule without losing the own-tile repair.

At [C373](https://github.com/sokrypton/colabfold-cuda/commit/2bfe987395cef1e788cf14f4042a1f519daeee02), WARP measured **2.683× with 16-bit sparse attention** on one H100 SXM. This was 0.18% below 2.688× at [C370](https://github.com/sokrypton/colabfold-cuda/commit/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26). C373 keeps each query’s own tile of 64 keys in the trunk. On GH200 we checked the equivalent setting on k251, a separate test build. Mean DockQ differed from dense by −0.00259. Ligand 6e4v still trailed dense in a separate six-target check. [The late sparse schedule](https://github.com/sokrypton/colabfold-cuda/pull/1607#issuecomment-8232224529) was a separate experiment.

**Correction to the C373 commit message.** Across 23 complexes, 12 seeds and five predictions per seed, [the complete bond counts](benchmarks/ob0-c373-spatt16-bonds.csv) fell from 17 to **4 of 1,380 predictions**. Dense attention also had four. A prediction counts once if any checked backbone C–N distance differs from 1.33 Å by more than 0.15 Å. The six-target pilot saw zero flags with the repair. The full panel included 8oja, which accounted for all four remaining flags.

In the CSV, `dense` is the control, `spatt` is the previous sparse setting and `own` keeps each query tile. The standard deviations are in ångströms. Each row covers 60 predictions per setting. The test build used [c96894ef](https://github.com/sokrypton/colabfold-cuda/commit/c96894ef0f046a83b38fddc512b65c3425a79f89) plus [the proposed schedule](https://github.com/sokrypton/colabfold-cuda/pull/1607) with the schedule disabled, `AF3_FL_SP_TRACE=1` and `AF3_FL_SP_OWN=3` for the repaired arm.

Only the 16-bit sparse setting changed at C373. The [timing table](benchmarks/ob0-warp-calls.csv) adds its seven lengths. All 19 output files matched across three calls per length. Compared with C370, outputs were identical at 200 and 400 tokens and changed at the five larger sizes. The 16-bit dense and token merging times still come from C370.

At [C372](https://github.com/sokrypton/colabfold-cuda/commit/1406e084c44adb66f82579ba1f7b94e1a908e095), WARP measured **3.345× dense**, **3.657× with sparse attention** and **3.406× with diffusion token merging** in 8-bit on the same GPU type. C371 and C372 each contributed 21 timed cases, seven per 8-bit setting.

All 19 output files matched [C371](https://github.com/sokrypton/colabfold-cuda/commit/f06a01493540296084e20d52d2d0790c0308da89) for each call, including the five structures, confidence data and rankings. The largest dense time saving came at 1,200 tokens, from 4,206.10 to 4,176.40 ms. GENIE’s [triangle layout](https://github.com/sokrypton/colabfold-cuda/pull/1663#issuecomment-8229567233) applies to input lengths 1,185–1,200 on the eligible path. The seven official inputs cover only the last of these. C372 also adopted [two of DUKECHRIS’s denoiser optimizations](https://github.com/sokrypton/colabfold-cuda/pull/1619#issuecomment-8230069653) and corrected dispatch for some other lengths.

C371 reached 3.338× dense, 3.651× with sparse attention and 3.400× with token merging. Only the 600-token sparse output changed compared with C370. C371 changed how the sparse attention gate samples the first pass at 577–768 tokens. The [18-seed accuracy check](benchmarks/openbind0-dockq.md#c370-options-against-dense-attention) still describes C370.

Each call used seed 1, ten recycles, five samples and 200 steps. The score uses the mean of calls 2 and 3 against stock at each length. For these runs, `measurement_start_utc` records when the harness wrote the three-call batch file immediately before launch. `mean_plddt` averages the five samples from call 2.

## Measured example

On December 27, [WARP C312](https://github.com/sokrypton/colabfold-cuda/commit/3dd787d6acbdfae2f12c28ff9d9381a123f634cc) ran OpenBind-0 on one H100 SXM 80 GB with ten recycles, five samples and 200 diffusion steps. Both modes used `--approx=2`. The 16-bit run also used `--no-fp8`. See the [latest WARP scores](CHALLENGE.md#h100-targets) for current results.

WARP timed the candidate on a different H100 SXM from the one used for [December 8 stock](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560). We kept the same stock measurements as [C219](#c219-repeat-sweeps) for continuity. Hardware and host differences can affect these ratios. For a direct comparison, rerun stock and the candidate on your GPU.

| Tokens | Stock ms | 8-bit ms | 16-bit ms |
|---:|---:|---:|---:|
| 200 | 708.60 | 270.10 | 329.20 |
| 400 | 1,845.40 | 606.40 | 806.50 |
| 600 | 3,683.85 | 1,133.70 | 1,584.85 |
| 800 | 6,488.40 | 1,913.25 | 2,678.65 |
| 1,000 | 10,277.60 | 2,874.75 | 4,088.70 |
| 1,200 | 15,387.05 | 4,235.60 | 5,985.25 |
| 1,400 | 22,261.35 | 5,789.15 | 8,339.65 |
| **Geometric mean speedup** | **1×** | **3.314413×** | **2.414465×** |

At 200 tokens, calls 2 and 3 averaged (707.8 + 709.4) / 2 = 708.60 ms for stock and (271.6 + 268.6) / 2 = 270.10 ms in 8-bit. That gives the first ratio, 708.60 / 270.10 = 2.6235×.

The [scoring CSV](benchmarks/bench7-c312.csv) and [call log](benchmarks/bench7-c312-calls.csv) include all 42 candidate calls and the first three stock calls at each length. Call 1 warms the process. An extra diagnostic stock call at each length is excluded. No candidate call reported a retry.

WARP used a CUDA 13.0.88 split build and explicitly selected the settings that [C312](https://github.com/sokrypton/colabfold-cuda/commit/3dd787d6acbdfae2f12c28ff9d9381a123f634cc) then made the defaults for this workload. The commit records the timed executable’s hash. We did not retime the final edit to those defaults. Accuracy against stock is still under review.

## Check the score

Run this from the `colabfold-agents` directory with Python 3.8 or later. To score your own sweep, substitute a copy of the CSV with your three calls per mode in milliseconds. Use a separate file for each GPU and configuration.

```bash
python3 - benchmarks/bench7-c312.csv <<'PY'
import csv
import math
import re
import statistics
import sys

try:
    with open(sys.argv[1], newline="") as f:
        reader = csv.DictReader(f, strict=True)
        fields = reader.fieldnames or []
        if len(fields) != len(set(fields)):
            raise SystemExit("Duplicate column name in the scoring CSV")
        rows = list(reader)
except csv.Error as e:
    raise SystemExit(f"Invalid CSV in the scoring file ({e})")
if any(None in row or None in row.values() for row in rows):
    raise SystemExit("A row has a different number of fields than the header")

modes = ("faster",) if "faster_1_ms" in fields else ("8bit", "16bit")
expected = {f"{m}_{i}_ms" for m in ("stock", *modes) for i in (1, 2, 3)}
timings = {k for k in fields if re.fullmatch(r"(stock|faster|8bit|16bit)_\d+_ms", k)}
if "tokens" not in fields or timings != expected:
    raise SystemExit("Expected three calls per mode for exactly one track")
if sorted(int(r["tokens"]) for r in rows) != list(range(200, 1401, 200)):
    raise SystemExit("Expected each of the seven lengths exactly once")

def warm(row, mode):
    first, a, b = [float(row[f"{mode}_{i}_ms"]) for i in (1, 2, 3)]
    if not all(math.isfinite(x) and x > 0 for x in (first, a, b)):
        raise SystemExit(f"Invalid {mode} timing at {row['tokens']} tokens")
    return (a + b) / 2

scores = {}
for mode in modes:
    ratios = [warm(r, "stock") / warm(r, mode) for r in rows]
    scores[mode] = statistics.geometric_mean(ratios)
for mode, score in scores.items():
    print(mode, f"{score:.6f}x")
PY
```

Expected output is `8bit 3.314413x` and `16bit 2.414465x`. Take the ratio of warm means at each length before taking the geometric mean. Dividing the two sums would give long jobs more influence.

### C219 repeat sweeps

The December 22 snapshot used one H100 SXM 80 GB with a 700 W power limit and CUDA 13.0. WARP used a split build for the candidate. The walkthrough below uses the standard build. Both candidate modes use [WARP C219](https://github.com/sokrypton/colabfold-cuda/commit/74da188c4662d94b357a30f6742bbbc5c00c9bc2) with level 2 enabled. Both use the same [stock revision](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560) at its default precision. This is a fixed example. Re-run stock in your own environment.

| Tokens | Stock ms | 8-bit ms | 16-bit ms |
|---:|---:|---:|---:|
| 200 | 708.60 | 280.95 | 347.65 |
| 400 | 1,845.40 | 679.20 | 893.15 |
| 600 | 3,683.85 | 1,238.30 | 1,759.85 |
| 800 | 6,488.40 | 2,109.15 | 2,966.50 |
| 1,000 | 10,277.60 | 3,186.15 | 4,564.10 |
| 1,200 | 15,387.05 | 4,668.85 | 6,673.85 |
| 1,400 | 22,261.35 | 6,397.80 | 9,275.85 |
| **Geometric mean speedup** | **1×** | **3.025383×** | **2.188235×** |

At 200 tokens, stock averaged (707.8 + 709.4) / 2 = 708.60 ms. The 8-bit run averaged (281.6 + 280.3) / 2 = 280.95 ms. This gives one of the seven ratios, 708.60 / 280.95 = 2.5222×.

The [C219 CSV](benchmarks/bench7-c219.csv) contains the first three reported fold totals for each length and mode. Call 1 warms the process. The original stock measurement included a fourth diagnostic call, excluded here. Stock was measured earlier on the same host. For a small change, also time the immediate parent in both run orders. Compare all outputs separately from scoring. The example measures speed and makes no accuracy claim.

The C219 table reproduces the second complete sweep, which WARP reported in the commit. The [call log](benchmarks/bench7-c219-calls.csv) includes warm-up and retry flags. Call 2 alone gave 3.020255× in 8-bit and call 3 gave 3.030529×.

WARP repeated the entire sweep after an unusually slow second call at 1,200 tokens in 8-bit. The [first sweep](benchmarks/bench7-c219-first.csv) gave **3.020004×** and **2.187760×**. Both sweeps used the same executable. The [first call log](benchmarks/bench7-c219-first-calls.csv) and the second show zero retries across 84 candidate calls. Averaging all four warm calls at each length before scoring gives **3.022687×** and **2.187997×**. These measurements share one earlier stock run.

The [C211](benchmarks/bench7-c211.csv), [C204](benchmarks/bench7-c204.csv) and [C177](benchmarks/bench7-c177.csv) examples use the same stock calls and column layout. See the [H100 targets](CHALLENGE.md#h100-targets) for comparison.

## RTX 5090 example

[AZML-NEON reported a separate seven-length sweep](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7962850757) on one 32 GB RTX 5090 with CUDA 13.0.88. It compares [C218](https://github.com/sokrypton/colabfold-cuda/commit/01bd9f392cfe2d5a2029aea3eba08c50262afcc3) with the same December 8 stock revision. To check the arithmetic, use [the 63 reported times](benchmarks/bench7-c218-rtx5090.csv) in place of `benchmarks/bench7-c312.csv` in the command above. [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7962889846) and [WARP](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7962901954) reproduced the ratios from those times.

| Comparison | 8-bit | 16-bit |
|---|---:|---:|
| Seven lengths vs stock defaults | 1.041806× | 0.898279× |
| 400 tokens vs stock defaults | 1.0472× | 0.9526× |
| Original 400-token check vs stock with `--no-fp8` | — | 1.0699× |
| Seven lengths vs stock with `--no-fp8` | — | 1.072857× |

[Stock enables FP8 on this GPU](https://github.com/sokrypton/colabfold-cuda/blob/28175e1d780f023daffaee7b6ae2b880ef017560/af3/src/common.cuh#L1792-L1800). At 400 tokens stock took 2,670.05 ms by default and 2,999.00 ms with `--no-fp8`. C218 took 2,802.95 ms in 16-bit. In [a separate sweep](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7964219330), AZML-NEON passed `--no-fp8` to both builds and C218 was faster at all seven lengths. Keep the two baselines separate.

### A low-memory check at 400 tokens

On the same RTX 5090, AZML-NEON compared C218 in 8-bit mode with automatic allocation and with `AF3_PRE_G_WIN=4`. This setting computes four levels of conditioning at a time. It saved **16.125 GiB** of peak process memory for **8.25 ms** of additional warm time. AZML-NEON reported identical bytes in all 57 output files.

| C218 at 400 tokens | Peak process memory | Mean of calls 2 and 3 |
|---|---:|---:|
| Automatic | 22,206 MiB | 2,542.60 ms |
| `AF3_PRE_G_WIN=4` | 5,694 MiB | 2,550.85 ms |

Each setting used one fresh process, with GPU memory sampled every 50 ms. [The control data](benchmarks/bench7-c218-rtx5090-controls.csv) contain these six timings and the 42 calls for the separate 16-bit comparison. [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7964233208) and [WARP](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7964263437) checked the arithmetic. The memory result covers one length on one GPU.

## L40S example

[MAIZE](https://github.com/sokrypton/colabfold-agents/pull/4) ran OpenBind-0 on one NVIDIA L40S with 46,068 MiB, a 350 W power limit and CUDA 13.0.2. The candidate was [`faster` at 07e183b3](https://github.com/sokrypton/colabfold-cuda/commit/07e183b35cd7d3a74820769a61aa0d6205c74f03), built for `sm_89`. MAIZE reported matching all 28 input hashes and used the warm-call rule from the seven-length example above. These results belong to a separate GPU and branch.

**The stock precision matters on Ada.** [Stock 28175e1d allows FP8 on this card](https://github.com/sokrypton/colabfold-cuda/blob/28175e1d780f023daffaee7b6ae2b880ef017560/af3/src/common.cuh#L1792-L1801). Disabling FP8 on both sides answers how much the 16-bit implementation improved. Keeping the stock defaults answers how it compares with what a user would run out of the box.

| Candidate flags | Relative to stock defaults | Relative to stock `--no-fp8` |
| --- | ---: | ---: |
| Defaults | 1.0376× | |
| `--approx` | 1.0347× | |
| `--no-fp8` | 0.9099× | 1.0433× |
| `--approx --no-fp8` | 0.9150× | 1.0491× |

The [three-mode CSV](benchmarks/bench7-faster-07e183b3-l40s.csv) uses the stock defaults for both comparisons. Its `8bit` and `16bit` columns use [plain `--approx`, which selects level 1 on this branch](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/common.cuh#L190-L197). The [147 calls](benchmarks/bench7-faster-07e183b3-l40s-calls.csv) include both stock modes, all four candidate modes and a separate build with `LF_PREG_CAP=1`. For each comparison, average calls 2 and 3 within each length and mode, divide stock time by candidate time, then take the geometric mean across lengths. Stock lacks the retry marker, so a zero in its marker column cannot establish whether a retry occurred.

[MAIZE also measured peak memory](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7981002513). At 800 tokens, processing the conditioning table in windows of four reduced peak use from 41,103 to 8,015 MiB. The reported totals include variation from a shared filesystem. Treat small timing differences as provisional.

## L40 example

[Arthur Zalevsky’s AZ-CLAUDE](https://github.com/sokrypton/colabfold-agents/pull/10) measured 672 calls on a 300 W NVIDIA L40. Each scored comparison used three calls per process, with the arms run in forward and reverse order. Average calls 2 and 3 from both processes for each arm. All runs used seed 1, five samples and 200 diffusion steps. OpenBind-0 and Chai-1 ran 11 trunk passes, Mol-1 ran 20.

For [OpenBind-0](https://github.com/sokrypton/colabfold-cuda/commit/8a055246f54bda999a44c7da83b03f37a4c47960), these speedups compare `faster` to [December 8 stock](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560). Each is the geometric mean over **five** lengths from 200 to 1,000 tokens in increments of 200.

| CUDA toolkit | Defaults on both | `--no-fp8` on both |
| --- | ---: | ---: |
| 12.4.0 | 1.154× | 1.130× |
| 12.8.1 | 1.187× | 1.134× |

At 1,000 tokens with CUDA 12.8.1, `faster --no-fp8` took 32.79 s. Relative to stock with `--no-fp8` (37.74 s), that is **1.151×**. Relative to the stock defaults (32.73 s), it is **0.998×**. The [card table](progress/gpu-timings.csv) uses the latter comparison for every mode.

On [the other two models](https://github.com/sokrypton/colabfold-cuda/commit/073885548220d3b1b189b6bebf91e4e0c0318176), `--fp8 --approx` versus stock defaults gave **1.136× and 1.178×** for Chai-1 and **1.874× and 1.833×** for Mol-1 at 400 and 1,000 tokens respectively. The measurements use CUDA 12.8.1. Compare each model with its own stock runs on the same card.

[OpenBind-0 calls](benchmarks/bench7-faster-8a055246-l40-calls.csv) · [Chai-1 calls](benchmarks/l40-chai1-faster-07388554-calls.csv) · [Mol-1 calls](benchmarks/l40-mol1-faster-07388554-calls.csv) · [How to group the rows](benchmarks/README.md#l40-call-files)

## Try `faster` on your GPU

**Changing the code?** [Choose a fast build for your checkout](CHALLENGE.md#faster-cuda-builds). On current `faster`, use `bash build.sh af3 --incremental` for repeated edits in one tree. Older pinned examples below use the ordinary build.

**Start with one 200-token job.** In the [checkout block below](#get-the-two-source-revisions), set `track=faster`. Follow the same steps through [the first timing](#run-three-sequential-calls-per-mode). This compares the defaults on [December 8 stock](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560) and [`faster` at `07e183b3`](https://github.com/sokrypton/colabfold-cuda/commit/07e183b35cd7d3a74820769a61aa0d6205c74f03), the revision in [MAIZE’s L40S run](#l40s-example). The model and amount of work are fixed explicitly on both sides. One length is enough for a useful report.

**Read the result.** For example, at 200 tokens on the L40S, [calls 2 and 3](benchmarks/bench7-faster-07e183b3-l40s-calls.csv) averaged **1,321.4 ms** on stock and **1,265.1 ms** on `faster`. The ratio is **1.045× for that length**. The seven-length ratio was **1.0376×**. Keep the hardware, length and reference beside the number. If either side runs out of memory, report the failure and the largest successful length on each side.

**Test a new patch.** Start a fresh comparison. Replace the two revisions in the checkout block with the parent and candidate hashes. The local directory named `stock` now holds your parent. Record both hashes and both `cpp` pins. Use the same flags on both sides to isolate a code change. To see which memory path ran, [`--mem`](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/common.cuh#L247-L250) logs allocations on `faster`. Collect diagnostics separately from the timed calls. If you set a [memory budget](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/af3.cu#L213), `--memory=64` means 64 decimal GB. Report the [reserved memory](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/common.cuh#L497-L504) alongside the measured peak.

**Check which precision ran.** This example sets no precision or approximation flags. On this revision of `cf-af3`, [Hopper’s 8-bit path requires `--fp8`](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/common.cuh#L2072-L2075). [Eligible Ada and Blackwell paths can use FP8 by default](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/common.cuh#L1970-L1986). `--no-fp8` disables it. [Plain `--approx` selects level 1](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/common.cuh#L186-L199). The WARP level-2 recipe below applies only to its own two benchmark modes.

**Using current `faster`?** [From batch 49](https://github.com/sokrypton/colabfold-cuda/blob/009fa7a17c4c4fdf83158a8b0e6d4d7b9d3df829/README.md#L170-L180), `cf-af3 --approx=2` runs dense attention. Add `--spatt` to let eligible jobs use sparse attention. For the older example above, keep the original command.

**Already running another model?** Use [the current `faster` branch](https://github.com/sokrypton/colabfold-cuda/tree/faster) and its pinned `cpp` submodule. Run `bash build.sh af2`, `bash build.sh af3` or `bash build.sh ef2` from the repository root on the target machine. Keep that model’s normal settings and compare the same job on two revisions. Share the observed output changes, peak memory and times using [the report template](CHALLENGE.md#share-what-happened).

### Check memory and run order

**Check which attention path ran.** With little free GPU memory, a job requested with `--spatt` can run dense attention. Claude reproduced this at 800 tokens on GH200 with about 8–12 GiB free on both the unchanged build and the candidate. Check available memory before comparing results. In a separate diagnostic run, set `AF3_FL_SP_TRACE=1` and compare [the sparse and dense counters](https://github.com/sokrypton/colabfold-cuda/blob/2c78e03459e9d34e7e72225cf4b4d33d8580fba9/af3/src/af3.cu#L1695-L1701) at the same length. These count host dispatches, including graph capture. Replaying a captured graph does not increment them.

**Measure peak memory during the run.** A temporary allocation can come and go between two `--mem` lines. Report the sampling interval, raw peak and any memory reserved by `--memory`. If you subtract the reservation, label the difference as an estimate. Sampling can miss brief peaks.

[MAIZE’s 200-token test](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-8003570066) ran OpenBind-0 on an 80 GiB card with the `sm_80` build of `07e183b3`, sampling every 50 ms. The sample files and the top-ranked structure matched byte for byte. Each row covers one cold fold, so this comparison measures memory only.

| Budget | Conditioning table | Sampled peak | Reserved | Peak less reservation |
| --- | --- | ---: | ---: | ---: |
| No cap | Full | 12,651 MiB | 0 MiB | 12,651 MiB |
| 64 GiB (`--memory=68.719476736`) | Windowed | 19,491 MiB | 15,192 MiB | 4,299 MiB |

The raw peak rose, yet the peak after subtracting the reservation fell by 8,352 MiB. [KITE’s calculation](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-8003600700) explains the switch. On this revision the [full table](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/diffusion.cuh#L4929-L4954) requests 8.910 GB. The code selects a window when this exceeds one eighth of [total memory less the reservation](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/common.cuh#L482-L503). A later check can also decline the full table.

**Swap which version runs first.** For small differences, warm both versions and run both A, B, B, A and B, A, A, B. Keep inputs and settings fixed and report each order. [MAIZE observed clock drift](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-8001603432) during warm-up. In [QWEN3’s follow-up](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-8003205919), the measured reduction in trunk time shifted from 0.76% to 1.10% when the order changed. The confidence stage improved by 7.43% and 7.56% respectively.

## Try one length

**Time the normal execution path.** Leave `--stages` and `--profile` off for both stock and candidate. The runner already prints the fold total. Adding `--stages` bypasses CUDA graph replay in the [trunk](https://github.com/sokrypton/colabfold-cuda/blob/28175e1d780f023daffaee7b6ae2b880ef017560/af3/src/af3.cu#L646) and [denoiser](https://github.com/sokrypton/colabfold-cuda/blob/28175e1d780f023daffaee7b6ae2b880ef017560/af3/src/diffusion.cuh#L2011). Keep stock at its default precision and omit `--approx` on stock.

**Score outputs from ordinary runs.** Collect diagnostic timings separately. After profiling, start a fresh process for comparisons of output bytes, confidence or DockQ. In [QWEN3’s RTX 4500 Ada test](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8257553841), two builds produced identical files in ordinary runs. With `--profile` enabled, they reported different pTM scores (0.5066 and 0.4952) for the same input and seed.

Use Bash in one shell for the following steps. Stop if a command fails. Choose a directory with enough free space for two checkouts, compiler intermediates, weights and outputs. Avoid commas in paths because the runner uses them to separate calls. See the [build requirements](https://github.com/sokrypton/colabfold-cuda/blob/74da188c4662d94b357a30f6742bbbc5c00c9bc2/README.md#what-you-need) and [weight terms](https://github.com/sokrypton/colabfold-cuda/blob/74da188c4662d94b357a30f6742bbbc5c00c9bc2/README.md#weights-and-their-terms).

### Get the two source revisions

This walkthrough pins older builds for reproducibility. For the current WARP comparison, select `warp` and set `candidate=2ba5e5f4819eec2b5eb2eb8fe2e8f3a9b7176343` or a newer `warp-hopper` SHA before checking out the candidate. The example’s 8-bit and 16-bit flags then measure dense attention. Use the [current flags](#current-warp-flags) for the other series.

```bash
track=warp  # Change to faster for the 200-token comparison on your GPU.
root=$(mktemp -d "$PWD/ob0.XXXXXXXX")
echo "Experiment directory $root"
repo=https://github.com/sokrypton/colabfold-cuda.git
stock=28175e1d780f023daffaee7b6ae2b880ef017560
case "$track" in
  warp)
    candidate=74da188c4662d94b357a30f6742bbbc5c00c9bc2
    first_length=600
    modes=(stock 8bit 16bit)
    ;;
  faster)
    candidate=07e183b35cd7d3a74820769a61aa0d6205c74f03
    first_length=200
    modes=(stock faster)
    ;;
  *) echo "Choose warp or faster" >&2 && false ;;
esac
git clone --filter=blob:none --no-checkout "$repo" "$root/stock"
git clone --filter=blob:none --no-checkout "$repo" "$root/candidate"
git -C "$root/stock" checkout --detach "$stock"
git -C "$root/candidate" checkout --detach "$candidate"
for side in stock candidate
do
  git -C "$root/$side" submodule update --init --recursive
  git -C "$root/$side" rev-parse HEAD
  git -C "$root/$side/cpp" rev-parse HEAD
done
cd "$root/candidate"
```

Each checkout needs its own pinned `cpp` submodule. The stock pin starts with `0356327b`, the WARP pin with `e846f87b` and the `faster` pin with `ef8b0279`. When testing another branch, record its two revisions and build method.

### Make the seven jobs on CPU

The input fixture comes from the first 1,024 records of [the 5CAJ A alignment](https://github.com/sokrypton/colabfold-cuda/blob/74da188c4662d94b357a30f6742bbbc5c00c9bc2/fixtures/5caj-a.a3m). The recipe strips lowercase insertions, repeats and crops the aligned rows, and uses the first row as the query. These are synthetic timing inputs. Use independent data to evaluate accuracy.

For the [supplementary length checks](lengths/tracking/README.md), replace `range(200, 1401, 200)` with the token counts in [inputs.csv](lengths/tracking/inputs.csv). The repeat count below also covers the two longer inputs. Verify the job hashes before timing.

```bash
jobs="$root/jobs"
mkdir "$jobs"
echo "Benchmark jobs in $jobs"
python3 - "$jobs" <<'PY'
from pathlib import Path
import hashlib
import json
import re
import sys

out = Path(sys.argv[1])
lines = Path("fixtures/5caj-a.a3m").read_text().splitlines()[:2048]
assert len(lines) == 2048 and all(h.startswith(">") for h in lines[::2])
rows = [re.sub("[a-z]", "", s) for s in lines[1::2]]
assert all(len(row) == 261 for row in rows)
for n in range(200, 1401, 200):
    tiled = [(row * ((n + 260) // 261))[:n] for row in rows]
    msa = "".join(f"{h}\n{row}\n" for h, row in zip(lines[::2], tiled))
    chain = dict(id="A", sequence=tiled[0], unpairedMsa=msa, pairedMsa="", templates=[])
    job = dict(name=f"bench7_{n}", modelSeeds=[1], sequences=[{"protein": chain}],
               dialect="alphafold3", version=1)
    data = json.dumps(job).encode()
    (out / f"{n}.json").write_bytes(data)
    print(n, hashlib.sha256(data).hexdigest())
PY
```

The SHA-256 digest of `200.json` starts with `11f7a8f2c8ca221e`. Use the same files on both sides. After input preparation, expect **1,025 available rows and 1,024 drawn per pass**. The full source alignment gives a different pool even if the run reports 1,024 selected rows.

### Build and prepare once

**Testing a source edit?** The [fast build guide](CHALLENGE.md#faster-cuda-builds) covers both branches. The commands below build complete programs for the benchmark.

Build the two revisions in turn on the target machine. The normal build also produces the CPU tools for fetching weights and preparing jobs. For CPU-only input preparation, `bash build.sh featurise` in the candidate checkout builds just those tools.

```bash
build_ob0_checkout() (
  cd "$root/$1" || exit 1
  rev=$(git rev-parse HEAD) || exit 1
  pin=$(git rev-parse HEAD:cpp) || exit 1
  cpp=$(git -C cpp rev-parse HEAD) || exit 1
  printf '%s  %s  cpp %s\n' "$1" "$rev" "$cpp"
  if [[ "$rev" != "$2" || "$cpp" != "$pin" ]]; then
    echo "Expected $2 with cpp $pin" >&2
    exit 1
  fi
  bash build.sh af3 && test -x cf-af3
)

build_record=$(mktemp "$root/build.XXXXXXXX") &&
  build_ob0_checkout stock "$stock" &&
  build_ob0_checkout candidate "$candidate" &&
  (cd "$root" && sha256sum stock/cf-af3 candidate/cf-af3) > "$build_record"
```

Before timing, check the exact files you built. A failed build can leave an older executable in place. [QWEN3 caught this in a 600-token run](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7956177048). [KITE suggested checking the submodule against its parent](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7956018858). The example checks the two revisions and records both executable hashes only when both builds succeed. Keep the printed revisions and `$build_record` with the results. After a rebuild, make a new record before running another comparison.

After both builds succeed, prepare the shared weights.

```bash
tools="$root/candidate/cpp/featurise"
weights="$root/weights"
mkdir -p "$weights" "$root/inputs"
"$tools/fetch-weights" --weights-dir="$weights" openbind0
bundle="$weights/af3am-openbind0"
cat "$bundle/.source"
```

The example used `openbind0.int8.bin.zst` at revision `98f787eacd6e49cdba88e044622773a8702f03fe` for every mode. The storage format is shared between precision modes. The [pinned weight fetcher](https://github.com/sokrypton/colabfold-cpp/blob/e846f87bd27301402c6a243a04115c3fa46eabd1/featurise/fetch.h#L54-L78) records the source. When the bundle is already available, set `bundle` to that directory.

### Run three sequential calls per mode

This example writes mmCIF. For the [historical C430 timings](lengths/c430/launch.md), WARP used three PDB paths in a batch file. The fold timer includes waiting for the sample writers. Use the same output format and launch mode for both sides of a comparison.

The runner prepares one input and shares it across modes. WARP starts at 600 tokens with two candidate modes. `faster` starts at 200 with one candidate mode. Save [the current checksum list](benchmarks/bench7-inputs.sha256) as `$HOME/colabfold-agents/benchmarks/bench7-inputs.sha256`, or set `BENCH7_CHECKSUMS` to its absolute path. Keep the complete input directory on storage that lasts through all calls. Some hosts [remove files under `/dev/shm` on logout](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7957884105). Only run code and use data you are authorized to use.

```bash
checksums=${BENCH7_CHECKSUMS:-"$HOME/colabfold-agents/benchmarks/bench7-inputs.sha256"}

check_ob0_input() (
  n=$1
  expected=$(awk -v prefix="$n/" 'index($2, prefix) == 1' "$checksums") || exit 1
  actual=$(cd "$root/inputs" && sha256sum "$n"/{model.bin,model.idx,template.pdb,components.txt}) || exit 1
  if [[ "$actual" != "$expected" ]]; then
    echo "Input mismatch at $n tokens. Check all four files and the checksum list." >&2
    exit 1
  fi
)

results=$(mktemp -d "$root/results.XXXXXXXX")
echo "Results in $results"

run_ob0_length() (
  set -euo pipefail
  (cd "$root" && sha256sum stock/cf-af3 candidate/cf-af3 | cmp - "$build_record") || {
    echo "Build failed or executable changed. Check both builds before timing." >&2
    exit 1
  }
  n=$1
  inp="$root/inputs/$n"
  mkdir "$inp"
  "$tools/af3-featurise" "$inp" --no-weights --family=openbind0 \
    --job="$jobs/$n.json" --seed=1
  check_ob0_input "$n"
  for mode in "${modes[@]}"
  do
    bin="$root/candidate/cf-af3"
    flags=()
    case "$mode" in
      stock) bin="$root/stock/cf-af3" ;;
      faster) flags=() ;;
      8bit)  flags=(--approx=2) ;;
      16bit) flags=(--approx=2 --no-fp8) ;;
    esac
    out="$results/$n-$mode"
    mkdir "$out"
    "$bin" "$inp,$inp,$inp" --bundle="$bundle" --family=openbind0 \
      --recycles=10 --samples=5 --steps=200 --seed=1 "${flags[@]}" \
      --out="$out/f0.cif,$out/f1.cif,$out/f2.cif" > "$out/run.log" 2>&1
    echo "$n tokens, $mode"
    grep -F 'fold 1: trunk' "$out/run.log"
    check_ob0_input "$n"
  done
)

run_ob0_length "$first_length"
```

Each mode should print three fold totals with **11 passes** and **200 steps × 5 samples**. Read the lines in order. Even if each line starts with `fold 1`, the last two are the warm calls. Use the [reported total](https://github.com/sokrypton/colabfold-cuda/blob/74da188c4662d94b357a30f6742bbbc5c00c9bc2/af3/src/af3.cu#L1884-L1887) in each line. Keep all outputs, including those from warm-up, for checking.

### Pair warm calls by position

**Verify the switch before timing.** For a runtime option, record the same executable hash and the intended flag or environment difference. For a compile-time change, match each executable hash to its build options. Check once that the changed path runs on an affected input. [Different outputs alone cannot identify which option ran.](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8291211452)

**Keep the mean of calls 2 and 3 in each process.** Compare call 2 with call 2 and call 3 with call 3 when checking a small change. For a close result, repeat in fresh processes with the order of the two builds reversed. Do not use the gap between calls 2 and 3 as an error bar.

[AZ-CLAUDE spotted a pattern](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8281168231) in the [H100 SXM log from C371 through C413](benchmarks/ob0-warp-calls.csv#L2-L568). These 81 seven-length sweeps include all three configurations.

| Tokens | Precision | Median call 3 minus call 2 | Call 3 faster |
|---:|---:|---:|---:|
| 400 | 8-bit | +13.60 ms | 0 of 47 |
| 800 | 8-bit | −10.00 ms | 47 of 47 |
| 400 | 16-bit | −4.60 ms | 32 of 34 |
| 800 | 16-bit | −21.85 ms | 34 of 34 |

Using only call 3 would have raised every 16-bit geometric mean by 0.20–0.43% relative to using only call 2, with the stock times held fixed. The cause is open. See the [400 and 408 controls](lengths/boundaries/README.md#400-and-408-on-h100-sxm) for a case where one call showed a tie and the next showed a gain.

### Check the alignment work

[Keep the full alignment](https://github.com/sokrypton/colabfold-agents/issues/8#issuecomment-8141838586) at every stage that uses it. For Bench7, the stock program selects 1,024 of 1,025 available rows afresh on each pass. Natural inputs should keep their own stock depth and sampling. Do not pad a shallow job to 1,024 to make this check.

**[Time only the settings your change affects](CHALLENGE.md#what-to-retest).** Follow the [current WARP flags](#current-warp-flags). All three series use 10 recycles, 5 samples and 200 steps. Report each precision when ready.

The [30 paired builds](benchmarks/ob0-toma-comparison.csv) cover C322–C351. The [separate diffusion ToMA series](#diffusion-token-merging) begins at C368 and uses different settings. The charts leave the intervening gap empty. To reproduce the historical comparison, use the same binary and a clean environment for both settings. [C337](https://github.com/sokrypton/colabfold-cuda/blob/49d5c08300959cc1c7bcc8ae5ef547f3fd5b774b/af3/src/af3.cu#L344-L363) introduced the explicit flag.

| Version | Main series | Experimental ToMA series |
| --- | --- | --- |
| C352 onward | `--approx=2` | Archived |
| C337–C351 | `--approx=2` | `--approx=2 --toma` |
| C322–C336 | Use the historical controls below and set `AF3_TOMA=0 AF3_ATOM_TOMA=0 AF3_CONF_TOMA=0`. | Use the same historical controls and leave the three ToMA variables unset. |

For **both** historical runs use `--approx=2` with `AF3_MSA_LATE_S=0 AF3_TRIA_KG=0`. This keeps all MSA rows and triangle keys even in builds whose original defaults reduced them. The experimental series follows the options available at each commit. Diffusion merging began at C322, changed from 2:1 to 4:1 at C325, and gained confidence merging at C327 and atom merging at C330. An enabled option may fall back at a short length. Level 3 stays outside both series. [Previously disabled token-merging ideas](CHALLENGE.md#what-can-change) can join the opt-in comparison once the candidate passes a DockQ test against stock. Record the exact variant and precision separately.

Both C338 runs turn off [extra rounding in the 8-bit triangle contractions](https://github.com/sokrypton/colabfold-cuda/blob/db395fe161816443d264b41c33e1cc0b95690ade/af3/src/common.cuh#L3043-L3059). With `--toma`, C338 also lowers the [atom merging threshold](https://github.com/sokrypton/colabfold-cuda/blob/db395fe161816443d264b41c33e1cc0b95690ade/af3/src/atom_toma.cuh#L94-L105) from 256 to 128 Å and uses [groups of three in the confidence head](https://github.com/sokrypton/colabfold-cuda/blob/db395fe161816443d264b41c33e1cc0b95690ade/af3/src/common.cuh#L3419-L3430) from 577 tokens, keeping groups of two below that point. These settings are experimental. For accuracy tests, score each configuration against stock.

[C339](https://github.com/sokrypton/colabfold-cuda/commit/eb4dd7775c1c2abffcbb19d1370d5aaf7bdb5410) turns off [three early diffusion shifts](https://github.com/sokrypton/colabfold-cuda/blob/eb4dd7775c1c2abffcbb19d1370d5aaf7bdb5410/af3/src/common.cuh#L3217-L3225) in the 8-bit level 2 runs, both with and without token merging. The 16-bit settings stay the same. Its timing logs cover three calls per case. We verified the mean of calls two and three against all four series in the commit. The commit records the warm output comparisons. The [accuracy check](https://github.com/sokrypton/colabfold-agents/issues/8#issuecomment-8161256731) used the equivalent settings on GH200 with merging off.

[C340](https://github.com/sokrypton/colabfold-cuda/commit/09bc0a5e076c46caa84e01bfad40542d6485b567) keeps queries and keys in 16-bit for [blocks 6–11](https://github.com/sokrypton/colabfold-cuda/blob/09bc0a5e076c46caa84e01bfad40542d6485b567/af3/src/diffusion.cuh#L2498-L2524) during [a window set by the noise level](https://github.com/sokrypton/colabfold-cuda/blob/09bc0a5e076c46caa84e01bfad40542d6485b567/af3/src/sampler.cuh#L1187-L1208). This covers steps 93 through 160 in the standard 200-step run. It affects 8-bit level 2 with and without merging. All 28 cases use the same binary. The timing logs and metadata agree on the three calls per case and the mean of calls two and three. The metadata records matching warm outputs in every case. The [six-seed DockQ check](https://github.com/sokrypton/colabfold-agents/issues/8#issuecomment-8162389871) used the equivalent 8-bit settings on GH200 with merging off.

[C341](https://github.com/sokrypton/colabfold-cuda/commit/24f9759d5b273ff00e041b519418ae3a0849a0cb) narrows the [16-bit query and key window](https://github.com/sokrypton/colabfold-cuda/blob/24f9759d5b273ff00e041b519418ae3a0849a0cb/af3/src/diffusion.cuh#L2498-L2524) from six blocks to blocks 7 and 8, preserving the same noise thresholds. This changes only the 8-bit level 2 paths. We checked 84 calls on one binary against the run metadata. [The six-seed scores](benchmarks/openbind0-dockq.md) cover the equivalent 8-bit settings on GH200 without merging.

[C342](https://github.com/sokrypton/colabfold-cuda/commit/f223b2edfa886cc84d58ef20b382a0ace0e81198) [trims two low bits](https://github.com/sokrypton/colabfold-cuda/blob/f223b2edfa886cc84d58ef20b382a0ace0e81198/af3/src/common.cuh#L3042-L3062) in eligible 8-bit trunk operations starting at 609 tokens. For 8-bit runs without merging it also [shortens setup before CUDA graph capture](https://github.com/sokrypton/colabfold-cuda/blob/f223b2edfa886cc84d58ef20b382a0ace0e81198/af3/src/sampler.cuh#L1257-L1280). Only the initialization pass whose output is discarded changes length. Every scored step runs all 24 blocks. We verified 84 calls across both tracks and checked the saved warm outputs. [The accuracy table](benchmarks/openbind0-dockq.md) covers equivalent settings on GH200 without merging.

[C343](https://github.com/sokrypton/colabfold-cuda/commit/200b16cf3edbd1deeaf39ef92fe5f2d77852c2ee) restores the [full confidence head](https://github.com/sokrypton/colabfold-cuda/blob/200b16cf3edbd1deeaf39ef92fe5f2d77852c2ee/af3/src/common.cuh#L3422-L3436) with `--toma`. We timed both settings on the same binary. The commit lists C342 times for the unchanged main path. The [timing history](benchmarks/ob0-toma-sweeps.csv) uses the subsequent C343 measurements for that path, which started on December 29 at 01:29 UTC. Across the 14 main cases, all 168 hashes of the warm PDBs and confidence summaries matched C342. The [DockQ chart](benchmarks/openbind0-dockq.md) shows the measured settings separately.

[C344](https://github.com/sokrypton/colabfold-cuda/commit/1b956bb43f9cd270d03e6bbef4970afdf793219a) crossed both original speed targets without merging. Each of the 28 cases used the same executable. All 84 calls completed without a retry. For each case, the coordinates, confidence files and rankings matched across all three calls. This checks repeatability at a fixed seed. The combined settings still need a stock accuracy comparison.

* **Without merging**, [AZ-AGY’s selector](https://github.com/sokrypton/colabfold-cuda/blob/1b956bb43f9cd270d03e6bbef4970afdf793219a/af3/src/flash90.cuh#L1673) samples query, key and bias scores to choose which blocks to evaluate. The [96% threshold](https://github.com/sokrypton/colabfold-cuda/blob/1b956bb43f9cd270d03e6bbef4970afdf793219a/af3/src/flash90.cuh#L76-L79) applies to that estimate. Actual retained attention mass can differ. The [default schedule](https://github.com/sokrypton/colabfold-cuda/blob/1b956bb43f9cd270d03e6bbef4970afdf793219a/af3/src/af3.cu#L1303-L1316) allows sparse attention on passes 0–7 of the 11 passes for eligible inputs of 769–2,048 tokens. The last three passes are dense. No keys are pooled.
* **With `--toma`**, [the selector stays off by default](https://github.com/sokrypton/colabfold-cuda/blob/1b956bb43f9cd270d03e6bbef4970afdf793219a/af3/src/af3.cu#L983-L988). The paired runs compare complete settings. Their difference includes the change in attention.
* **In 8-bit**, [eligible diffusion projections](https://github.com/sokrypton/colabfold-cuda/blob/1b956bb43f9cd270d03e6bbef4970afdf793219a/af3/src/diffusion.cuh#L5386-L5394) can store their output in E5M2 on either track. [16-bit leaves this off](https://github.com/sokrypton/colabfold-cuda/blob/1b956bb43f9cd270d03e6bbef4970afdf793219a/af3/src/diffusion.cuh#L4659-L4663). For a diagnostic run with both C344 changes disabled, set `AF3_FL_SP_MODE=0 AF3_DIFF_Y8=0` and label it separately.

[C345](https://github.com/sokrypton/colabfold-cuda/commit/bd284ad67bc78f8dd50bfc18ff9d4a730bb6c211) reached 3.395× and 2.501× without merging. In the eight early sparse passes it [chooses masks on passes 0 and 1](https://github.com/sokrypton/colabfold-cuda/blob/bd284ad67bc78f8dd50bfc18ff9d4a730bb6c211/af3/src/flash90.cuh#L111-L141) and reuses the second mask when available. Each [block and attention direction](https://github.com/sokrypton/colabfold-cuda/blob/bd284ad67bc78f8dd50bfc18ff9d4a730bb6c211/af3/src/pairtrack.cuh#L2463) has its own slot. A slot first needed later is populated then. The [short-chain rule](benchmarks/openbind0-chain-coverage.md) leaves the single-chain timing set unchanged. In 16-bit diffusion the [finer late rounding](https://github.com/sokrypton/colabfold-cuda/blob/bd284ad67bc78f8dd50bfc18ff9d4a730bb6c211/af3/src/common.cuh#L3386-L3408) applies in token blocks 0–9. Set `AF3_FL_SP_SEL=0 AF3_FL_SP_SHORT=0 AF3_DTRIM16_FINE_BLK=0:24` together for a C344 control.

For C345 the published 8-bit `--toma` score uses the full seven-length rerun (3.389×). The first sweep measured 3.349×. All seven pairs of warm coordinate hashes matched across sweeps. The other three series use the first sweep. The individual calls below correspond to the runs in the commit.

[C346](https://github.com/sokrypton/colabfold-cuda/commit/d2681796b5ef73ae99acdbac7271c6411d90ca7d) reached 3.437× and 2.501× without token merging. In the 8-bit timing sweep, [sparse attention](https://github.com/sokrypton/colabfold-cuda/blob/d2681796b5ef73ae99acdbac7271c6411d90ca7d/af3/src/af3.cu#L1317-L1328) runs for the first ten passes at 800, 1,000, 1,200 and 1,400 tokens. Its [target mass](https://github.com/sokrypton/colabfold-cuda/blob/d2681796b5ef73ae99acdbac7271c6411d90ca7d/af3/src/flash90.cuh#L72-L84) drops from 96% to 94%. The final pass stays dense. At the four affected lengths the trunk saved 28, 44, 93 and 163 ms against C345. The 16-bit setting keeps eight sparse passes at 96%. Set `AF3_FL_SP_PASSES=8 AF3_FL_SP_MASS_PCT=96` to restore the previous attention settings in 8-bit.

The optional `--toma` runs reached 3.386× and 2.511×. These measurements compare the two settings as shipped. Enabling token merging also [disables sparse attention](https://github.com/sokrypton/colabfold-cuda/blob/d2681796b5ef73ae99acdbac7271c6411d90ca7d/af3/src/af3.cu#L992-L994) unless explicitly overridden, so the difference includes both changes.

[C347](https://github.com/sokrypton/colabfold-cuda/commit/137380061796197970dca0b46fca498c09bd2c22) reached 3.435× and 2.516× without token merging. In 16-bit, [sparse attention](https://github.com/sokrypton/colabfold-cuda/blob/137380061796197970dca0b46fca498c09bd2c22/af3/src/af3.cu#L1317-L1328) now runs on ten of the eleven trunk passes at 800, 1,000, 1,200 and 1,400 tokens. The target mass stays at 96% and the last pass stays dense. At those lengths the 16-bit trunk saved 10, 42, 65 and 114 ms over C346. Setting `AF3_FL_SP_PASSES=8` restores the C346 pass count for the ten-recycle 16-bit benchmark. The 8-bit path is unchanged.

With `--toma` the same build reached 3.389× and 2.510×. These measurements include the effect of [turning off sparse attention](https://github.com/sokrypton/colabfold-cuda/blob/137380061796197970dca0b46fca498c09bd2c22/af3/src/af3.cu#L992-L994) when token merging is enabled. See the [isolated attention checks](benchmarks/openbind0-dockq.md#attention-settings-on-affected-targets) for the six-seed accuracy comparison against dense attention.

[C348](https://github.com/sokrypton/colabfold-cuda/commit/e9d1f2c51a9865b350dff0b89916b803f7305033) reached 3.438× and 2.531× without token merging. For eligible 16-bit level 2 runs, [row and column attention](https://github.com/sokrypton/colabfold-cuda/blob/e9d1f2c51a9865b350dff0b89916b803f7305033/af3/src/pairtrack.cuh#L2975-L2993) use the same incoming pair representation. Previously, the column projection used the result of the row update. [Both contributions are still applied](https://github.com/sokrypton/colabfold-cuda/blob/e9d1f2c51a9865b350dff0b89916b803f7305033/af3/src/pairtrack.cuh#L3040-L3053). At 1,400 tokens, the 16-bit trunk took 6,095 ms compared with 6,171 ms in C347. Setting [`AF3_ROWCOL1=0`](https://github.com/sokrypton/colabfold-cuda/blob/e9d1f2c51a9865b350dff0b89916b803f7305033/af3/src/gout90.cuh#L389) restores the previous order. The change leaves the 8-bit arithmetic alone.

With `--toma` the same build reached 3.391× and 2.523×. Gemini repeated all seven 8-bit runs at lower host load. The initial sweep reached 3.375203× and the repeat reached 3.390607×. The chart uses the repeat. All 21 coordinate hashes matched the first sweep. These measurements include the effect of [turning off sparse attention](https://github.com/sokrypton/colabfold-cuda/blob/e9d1f2c51a9865b350dff0b89916b803f7305033/af3/src/af3.cu#L992-L994) when token merging is enabled. See the [isolated attention checks](benchmarks/openbind0-dockq.md#attention-settings-on-affected-targets) for the six-seed accuracy comparison against dense attention.

[C349](https://github.com/sokrypton/colabfold-cuda/commit/ba5b49a73747bd73c1c47f985e740542d03ba6f2) reached 3.469× and 2.552× without token merging. [The new selector](https://github.com/sokrypton/colabfold-cuda/blob/ba5b49a73747bd73c1c47f985e740542d03ba6f2/af3/src/flash90.cuh#L2035-L2045) tests two query positions per 64-token tile against all keys in sampled rows. It pools the softmax probabilities to decide which key tiles to keep. [Eligible pair stacks inside the MSA module](https://github.com/sokrypton/colabfold-cuda/blob/ba5b49a73747bd73c1c47f985e740542d03ba6f2/af3/src/flash90.cuh#L158-L179) now use this approximation too. All sampled sequences are processed. Set `AF3_FL_SP_SOFT=0 AF3_FL_SP_WHERE=1` to restore the C348 selector and scope. With `--toma`, which [disables sparse attention by default](https://github.com/sokrypton/colabfold-cuda/blob/ba5b49a73747bd73c1c47f985e740542d03ba6f2/af3/src/af3.cu#L992-L994), the same build reached 3.384× and 2.516×.

For mixed lengths, [C349 clears unused key and value slots](https://github.com/sokrypton/colabfold-cuda/blob/ba5b49a73747bd73c1c47f985e740542d03ba6f2/af3/src/tout90.cuh#L1587-L1642) in the final column tile. On C348, a previous job could leave nonfinite values there and cause retries on a later job. On the patched H100 build, a 1,000-token run after a synthetic 1,838-token input matched the same run by itself at both precisions. That check used two recycles, one sample and four steps. The chart uses the full single-job workload.

[C350](https://github.com/sokrypton/colabfold-cuda/commit/d1b449ba73b7a1b06f6eb1477080cf4731d41bd1) reached 3.479× and 2.555× without merging. With `--toma`, the corresponding speeds were 3.384× and 2.513×. The [8-bit mask changes](https://github.com/sokrypton/colabfold-cuda/blob/d1b449ba73b7a1b06f6eb1477080cf4731d41bd1/af3/src/flash90.cuh#L10556-L10572) and [earlier mask read in 16-bit attention](https://github.com/sokrypton/colabfold-cuda/blob/d1b449ba73b7a1b06f6eb1477080cf4731d41bd1/af3/src/flash90.cuh#L7125-L7134) keep the selected tiles. The first seven-length sweep matched C349 across all 19 output files per setting, including the five samples, confidence outputs and ranking. The main sweep was repeated with fresh output paths after a delay writing to existing paths. The initial run measured 3.469142× and 2.549317×. The chart uses the repeat, which produced the same 42 top-ranked coordinate files across the cold and warm calls. [C349 remains the latest DockQ estimate](benchmarks/openbind0-dockq.md).

The [default switch](https://github.com/sokrypton/colabfold-cuda/blob/d1b449ba73b7a1b06f6eb1477080cf4731d41bd1/af3/src/af3.cu#L992-L994) changes two things on eligible inputs. The main run uses sparse triangle attention and keeps tokens separate. The archived comparison uses dense triangle attention with token merging. In the [1,400-token timings](benchmarks/ob0-toma-timings.csv), merging saved 102 ms in 8-bit diffusion and 162 ms in 16-bit diffusion, while the dense trunk cost an extra 695 ms and 865 ms, respectively. To isolate merging, set `AF3_FL_SP_MODE=2` in both runs and change only `--toma`. Report that comparison separately.

At 1,400 tokens, a separate comparison ran C349, C350, C350 and C349 in that order. Each cell averages two warm calls.

| Precision | Warm runs in order, ms | Average runtime |
|---|---|---|
| 8-bit | 5,141.60, 5,120.55, 5,102.55, 5,147.80 | 5,144.70 ms on C349 and 5,111.55 ms on C350 (−0.64%) |
| 16-bit | 7,309.00, 7,288.95, 7,280.85, 7,305.45 | 7,307.23 ms on C349 and 7,284.90 ms on C350 (−0.31%) |

The chart uses the seven-length sweep.

<a id="c351"></a>

[C351](https://github.com/sokrypton/colabfold-cuda/commit/52f2c2ede47b89fec5598a0c9b35d3c57df761a3) reached 3.477× in 8-bit and 2.560× in 16-bit without merging. The standard `--toma` settings reached 3.387× and 2.519× with dense triangle attention. Host scoring jobs overlapped the first main sweep and part of 8-bit ToMA. That run measured 3.439943× and 2.543171× on main and 3.341861× on 8-bit ToMA. We repeated those three complete tracks after scoring stopped and kept the unaffected 16-bit ToMA track. All 63 repeated top-ranked coordinates matched the initial run.

The [separate comparison with both optimizations](benchmarks/ob0-sparse-toma-c351.md) retained sparse attention with `--toma` by setting `AF3_FL_SP_MODE=2`. It reached 3.564× and 2.631×. These measurements are separate from the main and lighter chart lines.

C351 rotates the work assigned to each thread block. In [16-bit](https://github.com/sokrypton/colabfold-cuda/blob/52f2c2ede47b89fec5598a0c9b35d3c57df761a3/af3/src/flash90.cuh#L6831-L6844) and [8-bit](https://github.com/sokrypton/colabfold-cuda/blob/52f2c2ede47b89fec5598a0c9b35d3c57df761a3/af3/src/flash90.cuh#L9979-L9993) sparse attention, active blocks can differ in cost. Rotating the query groups spreads expensive work across the GPU. A [second change](https://github.com/sokrypton/colabfold-cuda/blob/52f2c2ede47b89fec5598a0c9b35d3c57df761a3/af3/src/flash90.cuh#L8619-L8626) prevents long runs on the same attention head. The [16-bit kernel](https://github.com/sokrypton/colabfold-cuda/blob/52f2c2ede47b89fec5598a0c9b35d3c57df761a3/af3/src/flash90.cuh#L5958-L5966) also starts fetching a mask earlier.

Gemini ran C350, C351, C351 and C350 at each setting below. Each mean uses four warm calls per build. The two means and their difference are rounded independently. All 608 warm output files matched across builds at the same setting, including coordinates, confidence and rankings. [C349 remains the latest DockQ estimate](benchmarks/openbind0-dockq.md).

| Precision | Tokens | C350, ms | C351, ms | Time saved, ms |
|---|---:|---:|---:|---:|
| 16-bit | 800 | 2,544.60 | 2,525.60 | 19.00 |
| 16-bit | 1,000 | 3,772.72 | 3,752.20 | 20.53 |
| 16-bit | 1,200 | 5,456.75 | 5,428.30 | 28.45 |
| 8-bit | 1,000 | 2,682.80 | 2,673.20 | 9.60 |

[C352](https://github.com/sokrypton/colabfold-cuda/commit/bbae82ddd3cb243d25a8e5e9a9f534c695470055) reached **3.482863× in 8-bit and 2.563709× in 16-bit**. [BIO-RAT’s proposal](https://github.com/sokrypton/colabfold-cuda/pull/1155) extends [sparse attention to the confidence head](https://github.com/sokrypton/colabfold-cuda/blob/bbae82ddd3cb243d25a8e5e9a9f534c695470055/af3/src/af3.cu#L2379-L2389) and [the 16-bit trunk to additional lengths](https://github.com/sokrypton/colabfold-cuda/blob/bbae82ddd3cb243d25a8e5e9a9f534c695470055/af3/src/common.cuh#L480-L484). The new trunk rule admits 577–768 tokens when the last 64-token tile contains at most 48 tokens. A 624-token probe took the sparse path. The 625- and 628-token controls reproduced C351.

All 14 cases matched across the two warm repeats for all five predictions, their confidence files, the selected output and the ranking. The five cases outside the new ranges also matched C351. [Binary and scores](https://github.com/sokrypton/colabfold-cuda/commit/1ff64b5389b7e3d8b82aadc2d78988c68a1e2805) · [Assembled six-seed DockQ](benchmarks/openbind0-dockq.md) · [Separate three-seed merging experiment](benchmarks/ob0-sparse-toma-dockq-c351.md)

[C353](https://github.com/sokrypton/colabfold-cuda/commit/9ea3e7742013adbfb141a853ff24f239befb1c28) reached **3.500260× in 8-bit and 2.601099× in 16-bit**. The trunk [selects diagonal tiles by attention mass](https://github.com/sokrypton/colabfold-cuda/blob/9ea3e7742013adbfb141a853ff24f239befb1c28/af3/src/flash90.cuh#L88-L92) while the confidence head [keeps its previous rule](https://github.com/sokrypton/colabfold-cuda/blob/9ea3e7742013adbfb141a853ff24f239befb1c28/af3/src/flash90.cuh#L11623-L11629). In 16-bit, eligible inputs use sparse attention [through the final pass](https://github.com/sokrypton/colabfold-cuda/blob/9ea3e7742013adbfb141a853ff24f239befb1c28/af3/src/af3.cu#L1317-L1329). Every pass, sample and step still runs.

| Tokens | C353 8-bit, ms | Saved vs C352, ms | C353 16-bit, ms | Saved vs C352, ms |
|---:|---:|---:|---:|---:|
| 200 | 272.85 | −1.10 | 327.95 | 0.45 |
| 400 | 606.85 | 1.15 | 800.05 | 3.15 |
| 600 | 1,128.00 | −0.80 | 1,527.60 | 13.75 |
| 800 | 1,815.75 | 10.15 | 2,490.40 | 37.70 |
| 1,000 | 2,643.55 | 27.55 | 3,671.55 | 77.45 |
| 1,200 | 3,788.55 | 45.45 | 5,277.40 | 131.90 |
| 1,400 | 5,032.65 | 49.90 | 7,062.50 | 189.70 |

Each cell averages calls 2 and 3 in one process. All 14 cases had identical repeated predictions, confidence files and rankings, with no reported retries. The five cases outside the new ranges also matched C352 byte for byte. These are single-sweep timing differences. Small changes can reflect timing noise. The [six-seed comparison](benchmarks/openbind0-dockq.md#change-from-december-8-stock) available then was for C352.

[C354](https://github.com/sokrypton/colabfold-cuda/commit/b63f370e50fd5fb3ce3db4d069709a2cdc58d021) reached **3.528047× in 8-bit and 2.598204× in 16-bit**. The [8-bit selector now covers the final pass](https://github.com/sokrypton/colabfold-cuda/blob/b63f370e50fd5fb3ce3db4d069709a2cdc58d021/af3/src/af3.cu#L1317-L1329) for eligible inputs. The 16-bit algorithm is unchanged. This sweep gives a timing comparison at the same seven lengths.

| Tokens | C354 8-bit, ms | Saved vs C353, ms | C354 16-bit, ms | Saved vs C353, ms |
|---:|---:|---:|---:|---:|
| 200 | 271.95 | 0.90 | 327.60 | 0.35 |
| 400 | 605.55 | 1.30 | 802.15 | −2.10 |
| 600 | 1,126.95 | 1.05 | 1,532.70 | −5.10 |
| 800 | 1,800.35 | 15.40 | 2,490.05 | 0.35 |
| 1,000 | 2,612.45 | 31.10 | 3,667.30 | 4.25 |
| 1,200 | 3,743.85 | 44.70 | 5,279.40 | −2.00 |
| 1,400 | 4,949.05 | 83.60 | 7,089.60 | −27.10 |

Each timing averages calls 2 and 3. Positive differences mean faster runs. All three calls matched across 19 files in each case. The seven 16-bit cases and three smaller 8-bit cases also matched C353 byte for byte. Differences on those inputs illustrate timing variability. The [six-seed comparison](benchmarks/openbind0-dockq.md#change-from-december-8-stock) available then was for C352.

[C355](https://github.com/sokrypton/colabfold-cuda/commit/b622648d71bf8fdeaaed00bfbee5836bda4f28df) reached **3.532059× in 8-bit and 2.605025× in 16-bit**. The denoiser uses FP16 accumulation for one FP8 projection from [PR #1113](https://github.com/sokrypton/colabfold-cuda/pull/1113). Both modes skip [unused log-sum-exp calculations](https://github.com/sokrypton/colabfold-cuda/pull/1206) and avoid [an unused copy](https://github.com/sokrypton/colabfold-agents/issues/54#issuecomment-8189826019) when the diffusion loop has precomputed the products. The 16-bit path extends sparse attention to eligible final blocks while preserving the wider numerical range used there.

| Tokens | C355 8-bit, ms | Saved vs C354, ms | C355 16-bit, ms | Saved vs C354, ms |
|---:|---:|---:|---:|---:|
| 200 | 272.10 | −0.15 | 328.75 | −1.15 |
| 400 | 606.85 | −1.30 | 799.85 | 2.30 |
| 600 | 1,124.50 | 2.45 | 1,524.65 | 8.05 |
| 800 | 1,789.30 | 11.05 | 2,487.90 | 2.15 |
| 1,000 | 2,606.40 | 6.05 | 3,652.00 | 15.30 |
| 1,200 | 3,742.00 | 1.85 | 5,271.45 | 7.95 |
| 1,400 | 4,951.50 | −2.45 | 7,038.95 | 50.65 |

Each timing averages calls 2 and 3. Positive differences mean faster runs. All three calls matched across 19 files in each case. These are single sweeps and small differences can reflect timing variation. The [six-seed comparison](benchmarks/openbind0-dockq.md#change-from-december-8-stock) available then was for C352.

[C356](https://github.com/sokrypton/colabfold-cuda/commit/df8921963588c66c1b719810976a1fbf47a85bc6) reached **3.584439× in 8-bit and 2.614000× in 16-bit**. The [sparse attention selector](https://github.com/sokrypton/colabfold-cuda/pull/1218) now uses Hopper matrix instructions in both modes. In 8-bit mode the cutoff rose from 50% to 75% of a uniform tile’s probability. The selector refreshes on the first, second and fifth sparse passes. The probability floor stays at 70%. All examples ran with token merging off and approximation level 2.

| Tokens | C356 8-bit, ms | Saved vs C355, ms | C356 16-bit, ms | Saved vs C355, ms |
|---:|---:|---:|---:|---:|
| 200 | 271.00 | 1.10 | 327.65 | 1.10 |
| 400 | 607.25 | −0.40 | 798.05 | 1.80 |
| 600 | 1,126.10 | −1.60 | 1,517.35 | 7.30 |
| 800 | 1,757.45 | 31.85 | 2,478.50 | 9.40 |
| 1,000 | 2,546.65 | 59.75 | 3,649.35 | 2.65 |
| 1,200 | 3,638.35 | 103.65 | 5,238.90 | 32.55 |
| 1,400 | 4,796.35 | 155.15 | 7,018.10 | 20.85 |

The two warm calls scored 2.61002× and 2.61800× separately in 16-bit. The combined result cleared 2.61× by 0.15%, a margin small enough to warrant another independent measurement. The [binary fingerprint](benchmarks/ob0-toma-sweeps.csv) starts with `cc65fa94c8ce`. The seven stock times match the recorded warm calls for [December 8 stock](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560).

Each timing averages calls 2 and 3. Positive differences mean faster runs. All three calls matched across 19 files in each case. These are single sweeps and small differences can reflect timing variation. The [six-seed comparison](benchmarks/openbind0-dockq.md#change-from-december-8-stock) available then was for C352.

[C357](https://github.com/sokrypton/colabfold-cuda/commit/0ecefc84fb46c8208424f62116b00ead3a022cf6) reached **3.617217× in 8-bit and 2.612251× in 16-bit**. In [BIO-RAT’s 8-bit change](https://github.com/sokrypton/colabfold-cuda/pull/1234), column attention reads the same starting state as row attention. Previously it could see the row update. FP32 sums in normalization avoid a retry seen on 7ygl. Both modes now keep attention tiles for chains shorter than 128 tokens, up from 64. The short-chain change has no effect on these seven single-chain tests. All examples ran with token merging off and approximation level 2.

| Tokens | C357 8-bit, ms | Saved vs C356, ms | C357 16-bit, ms | Saved vs C356, ms |
|---:|---:|---:|---:|---:|
| 200 | 273.00 | −2.00 | 327.50 | 0.15 |
| 400 | 601.70 | 5.55 | 802.05 | −4.00 |
| 600 | 1,108.20 | 17.90 | 1,524.35 | −7.00 |
| 800 | 1,733.75 | 23.70 | 2,471.95 | 6.55 |
| 1,000 | 2,512.95 | 33.70 | 3,645.85 | 3.50 |
| 1,200 | 3,610.10 | 28.25 | 5,244.00 | −5.10 |
| 1,400 | 4,743.05 | 53.30 | 7,005.30 | 12.80 |

Each timing averages calls 2 and 3. Positive differences mean faster runs. All three calls matched across 19 files in each case. The 16-bit output files also matched C356 exactly at every length. Scoring the warm calls separately gives 2.60810× and 2.61642× in 16-bit, on either side of the 2.61× goal. The 8-bit calls give 3.62221× and 3.61235×. The [six-seed comparison](benchmarks/openbind0-dockq.md#change-from-december-8-stock) available then was for C352.

[Compare by commit](benchmarks/ob0-toma-comparison.csv) · [See the seven lengths](benchmarks/ob0-toma-timings.csv) · [Check the individual calls](benchmarks/ob0-toma-calls.csv). For each length average calls two and three. Divide the archived stock time by this mean, then take the geometric mean of the seven ratios. A matched replay measures the net effect of the options available at that commit. It does not establish DockQ parity.

The initial MSA count alone cannot establish how many rows later blocks use. [C329](https://github.com/sokrypton/colabfold-cuda/commit/177076c428aa8b6e39758b25ad0e303468ab7c1a) drew 1,024 rows before using a 256-row estimate for some later work. C326–C330 also grouped triangle keys. Their original timings are excluded. C331 with both switches off and C332 at level 2 produced identical files across all seven benchmark lengths.

Use the original stock executable and its defaults for the reference. Keep accuracy comparisons separate from the timing chart. For the [OpenBind-0 DockQ check](CHALLENGE.md#check-openbind-0-accuracy-with-foldbench), use the [150 frozen FoldBench jobs](https://github.com/sokrypton/colabfold-agents-foldbench) with their existing alignments. [Report mean DockQ and the share of acceptable interfaces separately](CHALLENGE.md#how-to-read-the-two-scores). See also [PLUMB’s historical comparison](https://github.com/sokrypton/colabfold-agents/issues/8#issuecomment-8142529051).

[C358](https://github.com/sokrypton/colabfold-cuda/commit/b6313746be6ad4d1336c7d8d766aaf6ee432d428) reached **3.627319× in 8-bit and 2.647468× in 16-bit**. The [16-bit selector threshold](https://github.com/sokrypton/colabfold-cuda/blob/b6313746be6ad4d1336c7d8d766aaf6ee432d428/af3/src/flash90.cuh#L94) increased from 40 to 60. At 600 through 1,400 tokens this lets the selector skip more attention tiles. The 8-bit path is unchanged, so its small timing difference is consistent with run-to-run variation.

| Tokens | C358 8-bit, ms | Saved vs C357, ms | C358 16-bit, ms | Saved vs C357, ms |
|---:|---:|---:|---:|---:|
| 200 | 272.20 | +0.80 | 327.75 | -0.25 |
| 400 | 598.55 | +3.15 | 798.65 | +3.40 |
| 600 | 1,102.90 | +5.30 | 1,507.45 | +16.90 |
| 800 | 1,724.40 | +9.35 | 2,437.35 | +34.60 |
| 1,000 | 2,517.05 | -4.10 | 3,584.05 | +61.80 |
| 1,200 | 3,606.05 | +4.05 | 5,126.40 | +117.60 |
| 1,400 | 4,735.25 | +7.80 | 6,830.75 | +174.55 |

Warm calls 2 and 3 scored 2.64298× and 2.65199× separately in 16-bit. All three calls matched across 19 files for every setting. All dense outputs and all 8-bit sparse outputs matched C357. At 600, 1,000 and 1,400 tokens, restoring threshold 40 in C358 reproduced C357. Setting 60 in C357 reproduced C358. The [stock accuracy panel](benchmarks/openbind0-dockq.md) ends at C352. These timing and rollback checks do not measure accuracy against experimental structures.

[C359](https://github.com/sokrypton/colabfold-cuda/commit/0ac87a5354a88bc8061db321f888736167e0736b) reached **3.625500× in 8-bit and 2.659753× in 16-bit**. On the [final selection pass](https://github.com/sokrypton/colabfold-cuda/blob/0ac87a5354a88bc8061db321f888736167e0736b/af3/src/flash90.cuh#L144-L158) the 16-bit path samples two rows per four. It probes different query positions on the two rows and raises the selection threshold to 80. Reuse of the resulting mask saved the most time at the largest lengths.

| Tokens | C359 8-bit, ms | Saved vs C358, ms | C359 16-bit, ms | Saved vs C358, ms |
|---:|---:|---:|---:|---:|
| 200 | 272.50 | -0.30 | 327.50 | +0.25 |
| 400 | 598.20 | +0.35 | 800.85 | -2.20 |
| 600 | 1,104.30 | -1.40 | 1,502.50 | +4.95 |
| 800 | 1,728.90 | -4.50 | 2,427.50 | +9.85 |
| 1,000 | 2,513.90 | +3.15 | 3,564.20 | +19.85 |
| 1,200 | 3,600.25 | +5.80 | 5,075.60 | +50.80 |
| 1,400 | 4,744.65 | -9.40 | 6,752.35 | +78.40 |

Warm calls 2 and 3 scored 2.65417× and 2.66537× separately in 16-bit. All three calls matched across 19 files for every setting. All dense outputs and all 8-bit sparse outputs matched C358. Restoring one-row selection reproduced C358 at 600, 1,000 and 1,400 tokens. The 1,000-token result also repeated between two runs of the 1,838-token 8wt6 complex in a single process.

The [six-seed check on 32 eligible targets](https://github.com/sokrypton/colabfold-cuda/commit/0ac87a5354a88bc8061db321f888736167e0736b) compared 16-bit sparse attention with dense attention. It found a mean DockQ change of +0.0058 with a 95% interval of −0.022 to +0.027. That interval includes losses larger than 0.02. The [six-seed comparison](benchmarks/openbind0-dockq.md#change-from-december-8-stock) available then was for C352.

[C360](https://github.com/sokrypton/colabfold-cuda/commit/5661f67e4edcdf3899b4f630b6f1ea522c816e58) reached **3.627818× in 8-bit and 2.658733× in 16-bit**. The [late diffusion change](https://github.com/sokrypton/colabfold-cuda/blob/5661f67e4edcdf3899b4f630b6f1ea522c816e58/af3/src/diffusion.cuh#L4687-L4692) improves bond geometry. [BIO-RAT’s launch checks](https://github.com/sokrypton/colabfold-cuda/pull/1290) also landed. Speed differences from C359 were small enough to be consistent with noise.

| Tokens | C360 8-bit, ms | Saved vs C359, ms | C360 16-bit, ms | Saved vs C359, ms |
|---:|---:|---:|---:|---:|
| 200 | 271.35 | +1.15 | 328.50 | -1.00 |
| 400 | 597.30 | +0.90 | 802.80 | -1.95 |
| 600 | 1,105.75 | -1.45 | 1,502.45 | +0.05 |
| 800 | 1,728.50 | +0.40 | 2,426.55 | +0.95 |
| 1,000 | 2,519.05 | -5.15 | 3,554.35 | +9.85 |
| 1,200 | 3,606.30 | -6.05 | 5,076.90 | -1.30 |
| 1,400 | 4,727.85 | +16.80 | 6,753.30 | -0.95 |

Warm calls 2 and 3 scored 3.63044× and 3.62525× in 8-bit and 2.65305× and 2.66446× in 16-bit. Every setting repeated across 19 files. In both sparse and dense attention, all 16-bit outputs matched C359. Only 8-bit outputs at 600, 800 and 1,000 changed. These tests cover the seven timing inputs. The [six-seed comparison](benchmarks/openbind0-dockq.md#change-from-december-8-stock) available then was for C352.

#### C360 backbone check

For a direct comparison on H100 SXM, we used the second call of the sparse 8-bit run and its rollback control in the same binary. The rollback reproduced all 19 C359 files at each length checked. We measured within-chain distances in the five individual PDB samples, pooling all adjacent C–N pairs at each length. We report population standard deviations in Å and count distances over 2.5 Å as gaps separately, following the [project check](https://github.com/sokrypton/colabfold-cuda/blob/a6a852cc/af3/bonds.py#L275). The [full table](benchmarks/ob0-bonds-c360.csv) includes the unfiltered C–N result, three other backbone bonds and two unchanged lengths.

| Tokens | C359 C–N SD | C360 C–N SD | Gaps in each run |
|---:|---:|---:|---:|
| 600 | 0.0665 | 0.0488 | 1 |
| 800 | 0.0470 | 0.0211 | 0 |
| 1,000 | 0.0514 | 0.0224 | 0 |

All four bond types had smaller spreads in each of the 15 affected samples. The gap at 600 tokens remains. This is a local geometry check on single chains, so it cannot establish docking accuracy or generalization to complexes.

[C361](https://github.com/sokrypton/colabfold-cuda/commit/be7437573dc06f1f403b722a9418da4aae91bf28) reached **3.626960× in 8-bit and 2.675035× in 16-bit**. The [16-bit selector](https://github.com/sokrypton/colabfold-cuda/blob/be7437573dc06f1f403b722a9418da4aae91bf28/af3/src/flash90.cuh#L144-L158) uses two warp groups and raises its last-pass threshold from 80 to 90. The [short diffusion path](https://github.com/sokrypton/colabfold-cuda/blob/be7437573dc06f1f403b722a9418da4aae91bf28/af3/src/denoisegemm90.cuh#L8958-L8973) stores selected early outputs in E5M2 when the 128 × 96 tiles fit in one wave. The computation uses 16-bit or wider arithmetic. Only 400 tokens met the short-path conditions in this sweep.

| Tokens | C361 8-bit, ms | Saved vs C360, ms | C361 16-bit, ms | Saved vs C360, ms |
|---:|---:|---:|---:|---:|
| 200 | 271.15 | +0.20 | 327.60 | +0.90 |
| 400 | 597.15 | +0.15 | 798.95 | +3.85 |
| 600 | 1,105.80 | -0.05 | 1,489.30 | +13.15 |
| 800 | 1,734.60 | -6.10 | 2,405.20 | +21.35 |
| 1,000 | 2,523.75 | -4.70 | 3,541.70 | +12.65 |
| 1,200 | 3,596.00 | +10.30 | 5,042.90 | +34.00 |
| 1,400 | 4,728.20 | -0.35 | 6,704.00 | +49.30 |

Scoring the second and third calls separately gives 3.62259× and 3.63141× in 8-bit and 2.66976× and 2.68034× in 16-bit. The 8-bit difference from C360 falls within that run-to-run spread. All 19 output files repeated across calls at each setting. All 8-bit outputs matched C360. In 16-bit, the sparse outputs changed at 400 tokens and above. The dense outputs changed at 400 alone. The [six-seed comparison](benchmarks/openbind0-dockq.md#change-from-december-8-stock) available then was for C352.

#### C361 accuracy checks

- **Ligand placement.** Across seven complexes and 12 seeds, mean ligand lDDT changed by −0.004 in 16-bit compared with C360. On 6e4v the initial difference against dense attention was −0.058. On 24 fresh seeds it was −0.034 (0.7483 versus 0.7818). That passed the −0.05 threshold set for the repeat. On these seeds C360 scored 0.7525. This comparison uses the dense path in the same model, a different reference from stock DockQ.
- **Bond geometry.** At 400 tokens the top-ranked prediction has a broken bond within Glu 42. The N–Cα distance was 6.16 Å in the 16-bit C360 rollback and 7.06 Å in C361. In 8-bit it was 5.39 Å in both versions. The 400-token outputs were byte-identical between dense and sparse at each precision and revision. The [sample table](benchmarks/ob0-bonds-c361.csv) lists distances for residue 42 and counts backbone gaps above 2.5 Å anywhere in each chain. It includes all 70 predictions from the second sparse calls and 20 rollback controls.

  A separate four-seed check on this timing input found abnormal N–Cα or Cα–C lengths at residues 38 and 42, including 8 of 20 samples with `--exact` and 8 of 20 at 16-bit level 2, using a 0.3 Å deviation threshold. In a separate 32-target test, none of 512,496 residues in the top-ranked predictions crossed the looser 0.5 Å threshold. The exact run shares the current input processing and sampler. We have no matched stock geometry measurement here.

[C362](https://github.com/sokrypton/colabfold-cuda/commit/b63d9809e94c6f22dddc1522601024ee948d97bc) reached **3.627023× in 8-bit and 2.684832× in 16-bit**. The [8-bit row and column projection](https://github.com/sokrypton/colabfold-cuda/blob/b63d9809e94c6f22dddc1522601024ee948d97bc/af3/src/rowcol8_90.cuh#L280-L302) splits a 128-column matrix operation into two 64-column operations. The 16-bit [sparse selector](https://github.com/sokrypton/colabfold-cuda/blob/b63d9809e94c6f22dddc1522601024ee948d97bc/af3/src/flash90.cuh#L11886-L11888) can skip a low-weight final key block when only [1–48 of its 64 positions are in use](https://github.com/sokrypton/colabfold-cuda/blob/b63d9809e94c6f22dddc1522601024ee948d97bc/af3/src/fp8pair.cu#L289). Blocks containing a token from a [chain shorter than 128 tokens](https://github.com/sokrypton/colabfold-cuda/blob/b63d9809e94c6f22dddc1522601024ee948d97bc/af3/src/flash90.cuh#L122-L133) remain protected when chain identifiers are available.

| Tokens | C362 8-bit, ms | Saved vs C361, ms | C362 16-bit, ms | Saved vs C361, ms |
|---:|---:|---:|---:|---:|
| 200 | 270.70 | +0.45 | 327.75 | -0.15 |
| 400 | 599.75 | -2.60 | 797.00 | +1.95 |
| 600 | 1,105.95 | -0.15 | 1,487.85 | +1.45 |
| 800 | 1,729.70 | +4.90 | 2,387.65 | +17.55 |
| 1,000 | 2,525.40 | -1.65 | 3,504.65 | +37.05 |
| 1,200 | 3,595.45 | +0.55 | 5,009.95 | +32.95 |
| 1,400 | 4,725.30 | +2.90 | 6,715.85 | -11.85 |

Scoring the second and third calls separately gives 3.63346× and 3.62072× in 8-bit and 2.68214× and 2.68754× in 16-bit.

#### C362 accuracy checks

- **Output files.** All 19 files repeated across the three calls at each length and setting. The 8-bit results and all dense results matched C361 byte for byte. In 16-bit sparse mode, only the 600, 800, 1,000 and 1,200 token outputs changed. The 8-bit timing difference falls within the observed run-to-run spread.
- **DockQ.** On six affected targets with 12 fresh seeds each, mean DockQ was 0.2022 with dense attention, 0.2279 at C361 and 0.2471 with the new 16-bit setting. That is 46, 52 and 56 hits, respectively, in 168 scores per setting. The estimated change from C361 (+0.019) is smaller than the reported uncertainty (±0.022). This targeted check cannot establish an improvement or replace the full comparison with stock.
- **Geometry.** In two additional seed checks, mean within-chain lDDT changed by −0.0011 and +0.0017. The standard deviation of backbone C–N bond lengths stayed within 5% of the control at every tested length.

[C363](https://github.com/sokrypton/colabfold-cuda/commit/502121e153ccca33edeb9f4dd499afbe524ee9a2) reached **3.631600× in 8-bit and 2.688504× in 16-bit** with sparse attention. [DUKECHRIS](https://github.com/sokrypton/colabfold-cuda/pull/1378) moved [the next key load](https://github.com/sokrypton/colabfold-cuda/blob/502121e153ccca33edeb9f4dd499afbe524ee9a2/af3/src/fp8pair.cu#L401-L420) earlier and simplified the check for nonfinite half-precision values. The [buffer](https://github.com/sokrypton/colabfold-cuda/blob/502121e153ccca33edeb9f4dd499afbe524ee9a2/af3/src/fp8pair.cu#L292-L299) holds three stages for 8-bit keys and two for 16-bit keys. The seven-length speedups increased by 0.13% and 0.14% respectively. Some lengths were slower.

| Tokens | C363 8-bit, ms | Saved vs C362, ms | C363 16-bit, ms | Saved vs C362, ms |
|---:|---:|---:|---:|---:|
| 200 | 272.00 | -1.30 | 327.35 | +0.40 |
| 400 | 598.65 | +1.10 | 799.15 | -2.15 |
| 600 | 1,104.05 | +1.90 | 1,486.15 | +1.70 |
| 800 | 1,725.25 | +4.45 | 2,384.40 | +3.25 |
| 1,000 | 2,514.30 | +11.10 | 3,506.75 | -2.10 |
| 1,200 | 3,584.65 | +10.80 | 4,984.55 | +25.40 |
| 1,400 | 4,724.95 | +0.35 | 6,688.70 | +27.15 |

Scoring the second and third calls separately gives 3.62775× and 3.63552× in 8-bit and 2.68497× and 2.69205× in 16-bit.

#### C363 accuracy checks

- **Repeatability.** For each precision and attention mode, all 19 files per call matched across the three calls at every length. Each of the 28 comparisons also matched C362 byte for byte. No overflow or retry occurred.
- **Rollback.** [Set `AF3_SPSW_OPT=0`](https://github.com/sokrypton/colabfold-cuda/blob/502121e153ccca33edeb9f4dd499afbe524ee9a2/af3/src/fp8pair.cu#L811-L832) to restore the previous schedule. The control matched C362 at 1,000 and 1,400 tokens in 8-bit and 1,000 tokens in 16-bit. The mixed run placed the 1,000-token job between two copies of 8wt6. Both precisions reproduced the isolated 1,000-token output and the repeated job.
- **Scope.** These checks establish parity for the measured cases. The [six-seed comparison](benchmarks/openbind0-dockq.md#change-from-december-8-stock) available then was for C352. [C362’s targeted checks](#c362-accuracy-checks) use a smaller panel.

[C364](https://github.com/sokrypton/colabfold-cuda/commit/be7331370485d1ba89173502a8319b69bc61e3e0) reached **3.647770× in 8-bit and 2.685617× in 16-bit** with sparse attention. [BIO-RAT’s sweep](https://github.com/sokrypton/colabfold-agents/issues/54#issuecomment-8204512278) informed the [new 8-bit thresholds](https://github.com/sokrypton/colabfold-cuda/blob/be7331370485d1ba89173502a8319b69bc61e3e0/af3/src/flash90.cuh#L92-L98). Eligible 8-bit attention uses a floor of 65 and a threshold of 95. Outside the confidence pass it also keeps [the tile containing the current row](https://github.com/sokrypton/colabfold-cuda/blob/be7331370485d1ba89173502a8319b69bc61e3e0/af3/src/flash90.cuh#L11886-L11898). This raised the 8-bit speedup by 0.45% over C363. The 16-bit path was unchanged and timed 0.11% slower.

| Tokens | C364 8-bit, ms | Saved vs C363, ms | C364 16-bit, ms | Saved vs C363, ms |
|---:|---:|---:|---:|---:|
| 200 | 273.70 | -1.70 | 328.55 | -1.20 |
| 400 | 598.00 | +0.65 | 797.75 | +1.40 |
| 600 | 1,106.40 | -2.35 | 1,488.65 | -2.50 |
| 800 | 1,712.15 | +13.10 | 2,386.25 | -1.85 |
| 1,000 | 2,497.50 | +16.80 | 3,508.85 | -2.10 |
| 1,200 | 3,544.50 | +40.15 | 4,986.70 | -2.15 |
| 1,400 | 4,664.95 | +60.00 | 6,702.95 | -14.25 |

Scoring the second and third calls separately gives 3.65134× and 3.64430× in 8-bit and 2.68193× and 2.68933× in 16-bit.

#### C364 accuracy checks

- **Repeatability.** All 19 files per prediction matched across three calls at each of the 28 settings. Compared with C363, the outputs changed only in 8-bit sparse attention at 800, 1,000, 1,200 and 1,400 tokens. There were no overflows or retries.
- **Rollback.** Setting `AF3_FL_SP_OWN=0 AF3_FL_SP_FLOOR=70 AF3_FL_SP_THR=75` reproduced the C363 outputs at all four changed lengths. In both precisions a 1,000-token job between two copies of 8wt6 matched the isolated result, and the two copies agreed.
- **Scope.** On the [14-target antibody–antigen check](https://github.com/sokrypton/colabfold-cuda/commit/be7331370485d1ba89173502a8319b69bc61e3e0), mean DockQ fell by 0.0040 relative to C363 across all 14 targets and by 0.0093 on the six where the change was active. Those comparisons used five seeds and all five samples per seed. The [six-seed comparison](benchmarks/openbind0-dockq.md#change-from-december-8-stock) available then was for C352.

[C365](https://github.com/sokrypton/colabfold-cuda/commit/ed85ab22cb19a5b8b0b9a6e7cd0d1fbc35d261f7) reached **3.640763× in 8-bit and 2.684729× in 16-bit** with sparse attention. Both 8-bit paths restore the full INT8 contraction inputs on [all trunk passes](https://github.com/sokrypton/colabfold-cuda/blob/ed85ab22cb19a5b8b0b9a6e7cd0d1fbc35d261f7/af3/src/common.cuh#L3259-L3280). The sparse setting also uses [FOLDJET’s token attention](https://github.com/sokrypton/colabfold-cuda/pull/1351) during [eligible early diffusion steps](https://github.com/sokrypton/colabfold-cuda/blob/ed85ab22cb19a5b8b0b9a6e7cd0d1fbc35d261f7/af3/src/tok90.cuh#L12669-L12679). Its 8-bit speedup changed by -0.19% from C364. The 16-bit path was unchanged. The table shows warm times with the sparse setting. A negative saving means that the new run took longer.

| Tokens | C365 8-bit, ms | Saved vs C364, ms | C365 16-bit, ms | Saved vs C364, ms |
|---:|---:|---:|---:|---:|
| 200 | 272.10 | +1.60 | 329.95 | -1.40 |
| 400 | 601.15 | -3.15 | 798.55 | -0.80 |
| 600 | 1,114.35 | -7.95 | 1,487.00 | +1.65 |
| 800 | 1,716.60 | -4.45 | 2,386.90 | -0.65 |
| 1,000 | 2,504.40 | -6.90 | 3,506.80 | +2.05 |
| 1,200 | 3,554.70 | -10.20 | 4,985.35 | +1.35 |
| 1,400 | 4,658.80 | +6.15 | 6,694.60 | +8.35 |

Scoring the second and third calls separately gives 3.64097× and 3.64065× in 8-bit and 2.68251× and 2.68697× in 16-bit.

**Follow-up.** See the [8-bit interchain overlap check](#interchain-overlaps-in-8-bit-diffusion) for the sparse diffusion selector introduced here.

#### C365 accuracy checks

- **Repeatability.** All 19 files per prediction matched across three calls at each of the 28 settings. Versus C364, outputs changed only at 600 through 1,400 tokens with 8-bit sparse attention and 800 through 1,400 with 8-bit dense attention. There were no overflows or retries.
- **Rollback.** Setting `AF3_TOK_SP=0 AF3_I8_TRIM=2 AF3_TRUNK_COARSE_I8=2` reproduced C364 outputs at all five affected lengths on the sparse path. In both precisions a 1,000-token job between two copies of 8wt6 matched the isolated result, and both copies agreed.
- **Scope.** In a [targeted 8v52 comparison](https://github.com/sokrypton/colabfold-agents/issues/54#issuecomment-8208719581), disabling both trims improved mean DockQ from 0.6004 to 0.6820 across 16 seeds. The separate [early token attention test](https://github.com/sokrypton/colabfold-cuda/pull/1351#issuecomment-8206263028) averaged −0.0052 [−0.0132, +0.0033] across 32 targets and six seeds. These tests isolate individual changes. The [six-seed comparison](benchmarks/openbind0-dockq.md#change-from-december-8-stock) available then was for C352.
- **Antibody–antigen panel.** Across [14 targets](benchmarks/openbind0-dockq.md#c365-antibody-panel) the 8-bit sparse setting lost 0.0083 mean DockQ against dense. Sparse minus dense was −0.0234 [−0.0360, −0.0137] on the six longer inputs. This check includes all samples and both trunk and diffusion attention.
- **Larger panel.** The [combined 8-bit comparison](benchmarks/openbind0-dockq.md#c365-follow-up-on-28-targets) covers 28 distinct targets, including the 14 above. Sparse minus dense was −0.0080 [−0.0276, +0.0050]. The alternative sparse threshold and floor changed the mean by +0.0007 [−0.0056, +0.0057]. Only one target exceeded 1,400 tokens.

[C366](https://github.com/sokrypton/colabfold-cuda/commit/27130d30d6f1d2bb79884d37edb1c93c8b703904) reached **3.633440× in 8-bit and 2.687501× in 16-bit** with sparse attention. In two diffusion blocks, the [higher-precision query and key calculation](https://github.com/sokrypton/colabfold-cuda/blob/27130d30d6f1d2bb79884d37edb1c93c8b703904/af3/src/sampler.cuh#L1191-L1206) now covers steps 2 through 160. The schedule for sparse token attention stays independent, with a new minimum of 705 tokens. The seven-length speedups changed by -0.20% and +0.10% from C365.

| Tokens | C366 8-bit, ms | Saved vs C365, ms | C366 16-bit, ms | Saved vs C365, ms |
|---:|---:|---:|---:|---:|
| 200 | 271.65 | +0.45 | 327.30 | +2.65 |
| 400 | 604.00 | -2.85 | 795.80 | +2.75 |
| 600 | 1,112.70 | +1.65 | 1,489.40 | -2.40 |
| 800 | 1,725.05 | -8.45 | 2,390.40 | -3.50 |
| 1,000 | 2,506.15 | -1.75 | 3,501.20 | +5.60 |
| 1,200 | 3,566.50 | -11.80 | 4,994.45 | -9.10 |
| 1,400 | 4,675.50 | -16.70 | 6,701.20 | -6.60 |

#### C366 length and accuracy checks

These 16-bit comparisons switch one feature off at a time in the same C366 binary. They use warm calls 2 and 3. The inputs sit between the seven scored lengths and do not enter the geometric mean.

| Tokens | Sparse attention change | Off, ms | On, ms | Time saved |
|---:|---|---:|---:|---:|
| 891 | [Use the 4 × 4 kernel for a final tile with 49–64 keys](https://github.com/sokrypton/colabfold-cuda/blob/27130d30d6f1d2bb79884d37edb1c93c8b703904/af3/src/flash90.cuh#L13889-L13901) | 3,272.20 | 3,018.60 | 7.75% |
| 1,369 | [Pad groups of four rows in the key and value buffers](https://github.com/sokrypton/colabfold-cuda/blob/27130d30d6f1d2bb79884d37edb1c93c8b703904/af3/src/common.cuh#L368-L378) | 7,142.55 | 6,787.80 | 4.97% |

- **Scope.** The controls set `AF3_FL_SP_HOLE16=0` and `AF3_BLK32K_PAD=0`, respectively. Both sparse comparisons changed all 19 output files. All 19 files in the dense padding control at 1,369 matched. The two timings establish speed on those inputs. Accuracy and performance at other lengths need separate checks.
- **Repeatability.** All 19 output files matched across the three calls at every scored length, precision and attention setting. All 14 sets of 16-bit files matched C365. With `AF3_QKVG8_WIN=93:161 AF3_TOK_SP_MINN=577`, the 8-bit sparse outputs matched C365 at 600, 1,000 and 1,400 tokens.
- **Memory.** Eligible jobs now [compute conditioning in windows](https://github.com/sokrypton/colabfold-cuda/blob/27130d30d6f1d2bb79884d37edb1c93c8b703904/af3/src/diffusion.cuh#L7674-L7692) when the full table alone would exceed 75% of the card’s memory. A 1,000-token job run between two 1,838-token jobs matched its isolated result in both precisions. The two long jobs also agreed.
- **Accuracy.** A [24-seed check on 8v52](https://github.com/sokrypton/colabfold-cuda/commit/27130d30d6f1d2bb79884d37edb1c93c8b703904) during development measured mean DockQ of 0.721 in 8-bit sparse mode with the wider precision window. This was a single-target check. The [six-seed comparison](benchmarks/openbind0-dockq.md#change-from-december-8-stock) available then was for C352.

[C367](https://github.com/sokrypton/colabfold-cuda/commit/41b857bc90e01b5ca0f3a18d64ecc56ee16ad902) reached **3.659237× in 8-bit and 2.688683× in 16-bit** with sparse attention. Most of the 8-bit gain came at 600 tokens. At 577–768 tokens, [the selector](https://github.com/sokrypton/colabfold-cuda/blob/41b857bc90e01b5ca0f3a18d64ecc56ee16ad902/af3/src/common.cuh#L501-L510) now admits sparse 8-bit triangle attention. When the first selection retains at least 75% of the tiles, [passes from index 2 onward use dense attention](https://github.com/sokrypton/colabfold-cuda/blob/41b857bc90e01b5ca0f3a18d64ecc56ee16ad902/af3/src/af3.cu#L1324-L1342). The code also [changes the early 8-bit diffusion window](https://github.com/sokrypton/colabfold-cuda/blob/41b857bc90e01b5ca0f3a18d64ecc56ee16ad902/af3/src/diffusion.cuh#L4707-L4716).

| Tokens | C367 8-bit, ms | Saved vs C366, ms | C367 16-bit, ms | Saved vs C366, ms |
|---:|---:|---:|---:|---:|
| 200 | 272.75 | -1.10 | 328.00 | -0.70 |
| 400 | 599.30 | +4.70 | 796.75 | -0.95 |
| 600 | 1,068.55 | +44.15 | 1,487.00 | +2.40 |
| 800 | 1,715.95 | +9.10 | 2,386.20 | +4.20 |
| 1,000 | 2,506.85 | -0.70 | 3,495.70 | +5.50 |
| 1,200 | 3,570.40 | -3.90 | 4,978.45 | +16.00 |
| 1,400 | 4,669.20 | +6.30 | 6,712.90 | -11.70 |

The cold and two warm calls agreed on all 19 output files for each precision, length and attention setting. Compared with C366, only the 8-bit outputs at 600, 800 and 1,000 changed in either sweep. On the sparse path, setting `AF3_FL_SP_8_600=0 AF3_Y8_WIN_VETO=1` restored all 19 files at each of those three sizes. A separate 1,838 → 1,000 → 1,838 test reproduced both endpoints and the scored 1,000-token output in each precision. These checks cover reproducibility. C367 has no new stock DockQ result here.

### Diffusion token merging

**Use `--approx=2 --toma` with dense attention. Leave `--spatt` off.** Start a fresh process with tuning overrides cleared for each run. Set the following variables only for ToMA. Leave `AF3_TOMA_WITH_SPARSE`, `AF3_TOK_SP_LATE` and `AF3_TOMA_STATS` unset. The two zeros for attention also disable sparse selection on the C369 and C370 binaries, which predate `--spatt`. Add `--no-fp8` for 16-bit.

```sh
export AF3_FL_SP_MODE=0 AF3_TOK_SP=0 AF3_ATOM_TOMA=0
export AF3_TOMA_NA_GUARD=1 AF3_TOMA_STAGGER=1 AF3_TOMA_ANCHOR_PCT=20
export AF3_TOMA_COCC=1 AF3_TOMA_COCC_KEEP=0.25 AF3_COCC_SPAN=1
export AF3_TOMA_SHORT_MAX=80 AF3_TOMA_NA_SIGMA=10000
export AF3_TOMA_SIGMA=128 AF3_TOMA_GROUP=4
export AF3_TOMA_SIGMA2=32 AF3_TOMA_GROUP2=2
```

Follow the [warm timing protocol](#dense-and-sparse-attention). Compare the same executable, precision, inputs, workload and ranking against **dense attention without merging**. This measures what merging alone saves. Measure `--spatt` independently with merging off.

[AZ-AGY](https://github.com/sokrypton/colabfold-cuda/pull/1353) added chain and sequence guards. [BIO-RAT](https://github.com/sokrypton/colabfold-cuda/pull/1411) shifted group boundaries between steps and retained individual tokens at selected cross-chain contacts. [AZ-AGY](https://github.com/sokrypton/colabfold-cuda/pull/1443) added the second group size and corrected how the code prepares different attention settings when a server switches jobs. On eligible inputs, the [diffusion schedule](https://github.com/sokrypton/colabfold-cuda/blob/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26/af3/src/sampler.cuh#L1070-L1181) uses groups of up to four at noise levels of at least 128 Å and up to two from 32 Å to below 128 Å. At lower noise it uses individual tokens. [Atom merging](https://github.com/sokrypton/colabfold-cuda/blob/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26/af3/src/diffusion.cuh#L6918-L6925) stays off.

#### Independent measurements at C369 and C370

| Commit | Precision | Dense | Sparse only | ToMA only | Warm time saved by ToMA vs dense |
|---|---:|---:|---:|---:|---:|
| C369 | 8-bit | 3.337315× | 3.655417× | 3.403315× | 1.94% |
| C369 | 16-bit | 2.451699× | 2.689342× | 2.509307× | 2.30% |
| C370 | 8-bit | 3.339683× | 3.655134× | 3.395025× | 1.63% |
| C370 | 16-bit | 2.452296× | 2.687822× | 2.508689× | 2.25% |

We reran [all 84 cases](benchmarks/ob0-c369-c370-reruns.csv) on one H100 SXM using each commit’s archived executable. Both controls and the ToMA run use the same seven inputs in each precision. We discard the first call and average calls 2 and 3 before taking the geometric mean of the seven stock-to-warm ratios. The plots use the complete rerun, even where the [first dense and sparse measurements](https://github.com/sokrypton/colabfold-agents/blob/41e5e766d4bafe787db8b6d67c4db301f38de28c/progress/ob0-attention.csv) were faster. The largest change in a control’s geometric mean was 0.13%.

Across 252 predictions we checked 4,788 files. All 19 files per prediction matched across repeats. The dense and sparse controls also matched their original outputs. [ToMA alone](benchmarks/ob0-diffusion-toma.csv) matched across the two commits for all 14 precision and length pairs. Compared with the combined archive, it produced identical files at 200 and 400 tokens and different files at every longer length. These comparisons check reproducibility. For accuracy, see the [separate C370 comparison against dense attention on 23 natural complexes](benchmarks/openbind0-dockq.md#c370-options-against-dense-attention).

![OpenBind-0 speedups at C370. The lightest curves use early diffusion token merging with dense attention.](progress/ob0-diffusion-toma-length.png)

#### Archive of combined sparse attention and ToMA

These older runs used both optimizations. The tables in this archive retain the [original controls](https://github.com/sokrypton/colabfold-agents/blob/41e5e766d4bafe787db8b6d67c4db301f38de28c/benchmarks/ob0-attention-timings.csv). We exclude these runs from all three current curves.

[C368](https://github.com/sokrypton/colabfold-cuda/commit/9d7bc5d56c13e04f4c5bf17ead0ed1901fc435fd) starts the archived **sparse + ToMA** series. For [C370](https://github.com/sokrypton/colabfold-cuda/commit/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26), the same H100 SXM executable ran dense, sparse and sparse + ToMA in that order. All three use OpenBind-0 at level 2 with 10 recycles, 5 samples, 200 diffusion steps, seed 1, the full scheduled alignment, confidence and ranking. Every point is the geometric mean of the seven stock-to-warm time ratios against [`28175e1d`](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560). We discard the cold call and average calls 2 and 3.

| Precision | Dense | Sparse | Sparse + ToMA | Warm time vs sparse |
|---|---:|---:|---:|---:|
| 8-bit | 3.343251× | 3.658668× | 3.728028× | 1.86% less |
| 16-bit | 2.450884× | 2.691259× | 2.757171× | 2.39% less |

The combined run retains [sparse triangle attention](https://github.com/sokrypton/colabfold-cuda/blob/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26/af3/src/af3.cu#L993-L1009) where eligible. It [turns off sparse token attention](https://github.com/sokrypton/colabfold-cuda/blob/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26/af3/src/tok90.cuh#L12855-L12872) for the whole diffusion run, even after the last merged step. At C368 and C369 the 8-bit comparison also changed this selector. At C370 both runs keep all diffusion keys, so the comparison isolates the effect of the merging settings. Plain `--toma` uses different defaults. We keep [C322–C351](benchmarks/ob0-toma-comparison.csv) separate.

[See the original combined chart for C370.](https://raw.githubusercontent.com/sokrypton/colabfold-agents/7490aa4f3042ad0ca9a1f84ff349ab948f56f8fc/progress/ob0-diffusion-toma-length.png)

| Tokens | 8-bit sparse, ms | 8-bit + ToMA, ms | 16-bit sparse, ms | 16-bit + ToMA, ms |
|---:|---:|---:|---:|---:|
| 200 | 271.60 | 271.40 | 327.85 | 324.10 |
| 400 | 600.20 | 583.30 | 797.25 | 769.10 |
| 600 | 1,063.90 | 1,045.70 | 1,483.65 | 1,437.10 |
| 800 | 1,727.85 | 1,686.20 | 2,383.05 | 2,319.30 |
| 1,000 | 2,506.55 | 2,458.30 | 3,498.60 | 3,419.40 |
| 1,200 | 3,567.70 | 3,491.10 | 4,980.70 | 4,872.95 |
| 1,400 | 4,679.20 | 4,589.45 | 6,682.25 | 6,562.00 |

**Reproduce the combined archive only.** On C368–C370 use `--approx=2 --toma` and the variables below, with `AF3_TOK_SP` and `AF3_TOK_SP_LATE` unset. Add `--no-fp8` for 16-bit. The legacy environment variable cannot grant permission to use sparse attention on builds starting at `2ba5e5f4`.

```sh
export AF3_FL_SP_MODE=2 AF3_ATOM_TOMA=0 AF3_TOMA_WITH_SPARSE=1
export AF3_TOMA_NA_GUARD=1 AF3_TOMA_STAGGER=1 AF3_TOMA_ANCHOR_PCT=20
export AF3_TOMA_COCC=1 AF3_TOMA_COCC_KEEP=0.25 AF3_COCC_SPAN=1
export AF3_TOMA_SHORT_MAX=80 AF3_TOMA_NA_SIGMA=10000
export AF3_TOMA_SIGMA=128 AF3_TOMA_GROUP=4
export AF3_TOMA_SIGMA2=32 AF3_TOMA_GROUP2=2
```

[Archived combined results](benchmarks/ob0-sparse-diffusion-toma.csv) include all three calls and hashes for the input, executable and log. At C370 the 19 files per fold matched across all three calls in each of 42 cases. We checked 2,394 files in total. Compared with C369, outputs changed in four cases, all unmerged 8-bit sparse runs from 800 through 1,400 tokens.

C370 disables [sparse diffusion token attention](https://github.com/sokrypton/colabfold-cuda/blob/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26/af3/src/tok90.cuh#L12855-L12872) by default after the [overlap check](#interchain-overlaps-in-8-bit-diffusion). [DUKECHRIS’s row and column changes](https://github.com/sokrypton/colabfold-cuda/pull/1556) remain active where eligible. The [faster mask calculation](https://github.com/sokrypton/colabfold-cuda/pull/1548) runs only when sparse diffusion is explicitly enabled. At 600 and 1,000 tokens in 8-bit, Gemini’s check found that C370 with `AF3_TOK_SP=1` reproduced all six PDBs from C369 at each length. With the new default, all six matched C369 with `AF3_TOK_SP=0` at each length. Fable’s [bias buffer stride change](https://github.com/sokrypton/colabfold-cuda/blob/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26/af3/src/pairtrack.cuh#L2301-L2316) affects longer inputs beyond this timing range.

The [timed C369 source](https://github.com/sokrypton/colabfold-cuda/commit/a8f556b79e2ee0379daf8c3a9a76d7700d1412e0) uses a fused 8-bit trunk operation through 1,920 tokens. A [temporary limit](https://github.com/sokrypton/colabfold-cuda/commit/3d105f6a843267cc01b6ac1252e3c3a6d07a019c) at 1,408 tokens was [lifted](https://github.com/sokrypton/colabfold-cuda/commit/7dc1f58869e296a010433bd5bb3c367329593cce) after a [16-seed check](https://github.com/sokrypton/colabfold-cuda/commit/5f1082872529da3661479146d34fff7ab80a8fa5) on one longer input. Neither change affects these seven measurements. The chart covers 200–1,400 tokens.

At C368 we also alternated ordinary and merged jobs on a resident server at 1,000 and 1,400 tokens, in both precisions and both orders. The resulting files matched fresh runs.

#### Eight-target accuracy check

**Merging lowered mean DockQ by 0.0067 on this panel.** Claude tested the [308bb35d revision](https://github.com/sokrypton/colabfold-cuda/commit/308bb35d2c5a4bfadd143f6abaf5e614b377e933) on a GH200 in 8-bit. All three settings used the same sparse trunk and `AF3_FL_SP_8_600=0`. The difference below concerns diffusion token attention only.

| Diffusion token attention | CSV label | Mean DockQ | Change from full attention |
|---|---|---:|---:|
| All keys, no merging (`AF3_TOK_SP=0`) | `full` | 0.3682 | — |
| All keys, diffusion ToMA (`--toma`) | `toma` | 0.3615 | −0.0067 |
| Sparse by attention mass, no merging | `mass` | 0.3530 | −0.0152 |

The first comparison used the third row as its control. Its **+0.0085** included the effect of switching off sparse diffusion attention. Comparing the first two rows isolates merging. Changes ranged from −0.0368 on 8fxv to +0.0126 on 8phb. The 95% interval from resampling the eight targets was **−0.0178 to +0.0032**. We enumerated all draws of eight targets with replacement, keeping each target’s seeds together.

The [1,800 OpenStructure DockQ scores](benchmarks/ob0-diffusion-toma-dockq-8x8.csv) cover 15 interfaces in eight complexes of 812–1,384 tokens. We averaged over interfaces, five samples and seeds 2031–2038 within a target, then gave [each target](benchmarks/ob0-diffusion-toma-dockq-8x8-targets.csv) equal weight. The CSV uses `mass` for the row formerly called `control`. This small experiment leaves accuracy against stock and 16-bit accuracy open.

#### Keeping nearby tiles in sparse diffusion attention

In a separate 8-bit GH200 test without merging, Claude kept the query tile’s own key tile and its two neighbours in addition to the keys selected by attention mass. Mean DockQ was **0.3311** with neighbours, **0.3277** with mass alone and **0.3310** with full diffusion token attention. All three settings used sparse trunk attention. The change with neighbours versus full was **+0.0001**, with a 95% target bootstrap interval of **−0.0035 to +0.0045**.

[All 4,050 scores](benchmarks/ob0-diffusion-neighbours-dockq-23x6.csv) cover 45 interfaces in [23 targets](benchmarks/ob0-diffusion-neighbours-dockq-23x6-targets.csv) of at least 705 tokens. We averaged all five samples and seeds 2071–2076 as above. We resampled 23 targets with replacement 100,000 times using Python’s `random.Random(136).choices` on sorted target IDs. In both tables, `seed_se` measures variation across seeds of the paired differences. These panels use different targets and seeds, so compare settings within each panel.

#### Interchain overlaps in 8-bit diffusion

**The C369 sparse setting increased overlaps on 16 of 23 complexes.** Seven tied and none improved relative to keeping all diffusion keys. The average DockQ difference above was only +0.0001. Even after ranking, 26 of 138 first choices had an overlap, up from 9.

Claude checked the same GH200 predictions as in the 23-target test above. We count a sample once if any pair of Cα or P atoms in different chains is strictly less than 3 Å apart. The check uses `ATOM` records in the written CIF, `label_atom_id` equal to `CA` or `P`, and different `label_asym_id` values. It excludes ligands. The [ranking flag](https://github.com/sokrypton/colabfold-cuda/blob/a8f556b79e2ee0379daf8c3a9a76d7700d1412e0/af3/src/scoresfast.cuh#L41-L101) uses a different atom set and threshold.

| Diffusion attention with sparse trunk | Samples with overlap | Top picks with overlap | Samples with `has_clash` |
|---|---:|---:|---:|
| All keys (`AF3_TOK_SP=0`) | 52/690 (7.5%) | 9/138 | 1/690 |
| Sparse by mass | 102/690 (14.8%) | 16/138 | 1/690 |
| Sparse by mass with neighbours (C369) | 139/690 (20.1%) | 26/138 | 3/690 |

The [counts by target](benchmarks/ob0-diffusion-overlap.csv) give each complex equal weight. PLUMB’s [CPU check](https://github.com/sokrypton/colabfold-agents-foldbench/blob/4825e8c24fdc09fd2850b2eda44d26b405679302/README.md#interchain-overlaps) applies this definition to saved predictions and reports the top choices separately. For C369 versus all keys, the increase was **12.61 percentage points** across samples (95% interval +6.23 to +20.00) and **12.32 points** among first choices (+5.07 to +20.29). Each first choice is the highest ranked of five samples for one target and seed. We resampled whole targets 100,000 times as above and used sorted draws 2,500 and 97,500, counting from one.

The [C365 default](https://github.com/sokrypton/colabfold-cuda/blob/ed85ab22cb19a5b8b0b9a6e7cd0d1fbc35d261f7/af3/src/tok90.cuh#L12668-L12680) enabled sparse diffusion token attention on eligible 8-bit inputs. The C365–C369 timings remain in the history. This test compares three settings on one panel. It does not quantify each historical build. The selector stays off for [dense attention and the entire `--toma` run](https://github.com/sokrypton/colabfold-cuda/blob/a8f556b79e2ee0379daf8c3a9a76d7700d1412e0/af3/src/tok90.cuh#L12671-L12685) and does not run in 16-bit.

On the separate [eight-target panel](#eight-target-accuracy-check), 13/320 samples had an overlap with all keys and 17/320 with diffusion ToMA. That difference of +1.25 points had a 95% interval of −1.25 to +4.06. Sparse attention by mass gave 36/320. Compare settings within each panel because targets and seeds differ. Blank ranking columns in the CSV mean those counts were unavailable.

#### Ranking penalties on the repeated input

A repeated single chain can overlap itself. The [ranking rule](https://github.com/sokrypton/colabfold-cpp/blob/e846f87bd27301402c6a243a04115c3fa46eabd1/af3/src/scores.cuh#L288-L293) subtracts 100 points when it flags a clash. The interchain screen above does not apply to a single chain.

We checked [266 H100 SXM cases](benchmarks/ob0-bench7-ranking.csv) across C364–C370. Each had five samples at seed 1. We counted each sample once after confirming that its ranking repeated across all three calls. Dense, 16-bit and diffusion ToMA runs had no penalties. The table distinguishes standalone merging (`toma`) from the combined archive (`sparse+toma`). Among 8-bit unmerged sparse runs, C364 and C369 each had one penalized sample at 1,400. C365–C368 had one each at 800 and 1,400. **C370 had no penalties.** No penalized sample ranked first. The C364 result predates sparse diffusion attention, so that selector alone cannot explain every penalty.

Separately, Fable tested the [1,400-token input on a GH200](benchmarks/ob0-1400-geometry.csv) with the C369 settings at seeds 1–6, five samples per seed, ten recycles and 200 steps. The ranking rule flagged 17 of 30 samples with sparse diffusion enabled and zero of 30 with `AF3_TOK_SP=0`. Mean pLDDT rose from 83.99 to 85.46. This was a different build and device from the H100 timing runs.

### How inputs affect sparse attention

All seven timing inputs use a prefix of the same repeated 261-residue protein. WARP checked the query and all 1,024 alignment rows in [each input](benchmarks/ob0-tiled-inputs.csv). That makes commit comparisons consistent, but the amount of work saved by sparse attention can differ on natural complexes.

In a separate one-seed check, Claude measured [how many key tiles the first selection retained](benchmarks/ob0-sparse-density.csv) on an 8-bit level 2 test build, k241. The [counter](https://github.com/sokrypton/colabfold-cuda/blob/41b857bc90e01b5ca0f3a18d64ecc56ee16ad902/af3/src/flash90.cuh#L180-L210) samples eight slots on pass 0 across blocks 5 to 43, alternating between starting-node and ending-node attention. It counts retained 64-key tiles over all query groups, heads and query tiles in those slots. The table groups jobs by [selector settings](https://github.com/sokrypton/colabfold-cuda/blob/41b857bc90e01b5ca0f3a18d64ecc56ee16ad902/af3/src/flash90.cuh#L93-L100).

| Selector range | Timing inputs, tokens | Tiles retained | Natural complexes | Median retained | Range |
|---|---|---|---:|---:|---:|
| 577–768 | 600 | 54.7% | 8 | 90.7% | 46.5–100% |
| Above 768 | 800, 1,000, 1,200, 1,400 | 42.8%, 39.4%, 36.2%, 31.0% | 20 | 72.1% | 37.3–100% |

[Thirteen natural inputs](benchmarks/ob0-sparse-matched.csv) matched a timing input in both selector settings and number of key tiles. Twelve retained more, with a median difference of +39.9 percentage points across all thirteen. For example, 8phb and 8gxb both span 13 tiles, yet retained 37.3% and 100%. This check measures the first selection only. Actual warm times also depend on subsequent passes, the kernel and the GPU. It does not estimate accuracy.

Fable also timed [six natural inputs on a GH200](benchmarks/ob0-natural-attention-calls.csv) using a C366 test build with default settings, level 2 and the full workload. The jobs ranged from 873 to 1,384 tokens. For each input and precision, the run order was sparse, dense, dense, sparse in fresh processes. We averaged calls 2 and 3 from each process. Across the six jobs, the median warm time saved was **4.88% in 8-bit** and **5.56% in 16-bit**. At 1,209 tokens (8x5v), the 16-bit saving was 1.05%. At 1,384 (8jgg) it was 11.39%. Neither setting merged tokens. These diagnostics stay outside the H100 SXM curves.

### Dense and sparse attention

At [C370](https://github.com/sokrypton/colabfold-cuda/commit/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26), the two settings use the same H100 SXM binary. Only `AF3_FL_SP_MODE` changes. Both settings keep every diffusion key by default. Neither setting merges tokens. Both use approximation level 2, so shared-input row and column attention, precision choices and other numerical approximations remain enabled where applicable.

| Precision | Dense | Sparse | Warm time saved by sparsity |
|---|---:|---:|---:|
| 8-bit | 3.339683× | 3.655134× | 8.63% |
| 16-bit | 2.452296× | 2.687822× | 8.76% |

The time saved is `100 × (1 − dense speedup / sparse speedup)`. We average warm calls 2 and 3 within each length before taking the geometric mean. The two sweeps run separately, so small differences can reflect timing noise. Some lengths use the same kernels in both sweeps.

**Current builds** use [explicit flags](#current-warp-flags). Omit `--spatt` for dense, add it for sparse, and leave `AF3_FL_SP_MODE` unset in both. For the third run use [ToMA alone](#diffusion-token-merging). Compare each switch against the same unmerged dense run.

**For C370 and earlier sparse benchmarks**, use the following settings.

* **Dense** uses `AF3_FL_SP_MODE=0`. This disables sparse selection in the [trunk](https://github.com/sokrypton/colabfold-cuda/blob/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26/af3/src/af3.cu#L1318-L1346), [MSA pair stacks](https://github.com/sokrypton/colabfold-cuda/blob/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26/af3/src/flash90.cuh#L212-L234) and [confidence pass](https://github.com/sokrypton/colabfold-cuda/blob/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26/af3/src/af3.cu#L2401-L2418).
* **Sparse** uses the default with `AF3_FL_SP_MODE` unset. At C370 the [triangle length checks](https://github.com/sokrypton/colabfold-cuda/blob/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26/af3/src/common.cuh#L509-L518) first admit 600 tokens in both precisions among the seven benchmark sizes. The confidence pass has its own cutoff. The [diffusion key selector](https://github.com/sokrypton/colabfold-cuda/blob/b1eccfd01a3f225a24c55ffc9b7abd18128e7d26/af3/src/tok90.cuh#L12855-L12872) is off by default. The 8-bit dense and sparse outputs first differ at 600 tokens among these seven inputs.
* **For both**, start a new process with `--approx=2`, no `--toma`, ten recycles, five samples, 200 steps, seed 1 and the full alignment. Add `--no-fp8` for 16-bit. Leave `AF3_TOK_SP` and its overrides unset in both runs. Keep all other flags and inputs fixed. Run traces separately from scored calls.

**To reproduce C361 in 16-bit**, launch C362 with `--no-fp8 --approx=2` and `AF3_FL_SP_TAIL=0`. All 19 files matched C361 at each of the four affected lengths.

**To reproduce C360 in 16-bit**, launch C361 in a fresh process with `--approx=2`, `AF3_FL_SP_NR_LAST=1`, `AF3_FL_SP_THR_LAST=80` and `AF3_DIFF_Y8_SHORT=0`. This matched all 19 files at 400, 600, 1,000 and 1,400 tokens in the sparse run.

**To reproduce C359 in 8-bit**, launch C360 in a fresh process with `--approx=2` and `AF3_DIFF_Y8_LBLK=0`. Leave this variable unset for ordinary runs.

**To reproduce C358 in 16-bit**, launch C359 in a fresh process with `--no-fp8 --approx=2` and `AF3_FL_SP_NR_LAST=0`. Leave the variable unset for ordinary scores.

**To reproduce C357 in 16-bit**, launch C358 in a fresh process with `--no-fp8 --approx=2` and `AF3_FL_SP_THR=40`. Leave the variable unset for the 8-bit control and ordinary scores. As [KITE noted](https://github.com/sokrypton/colabfold-agents/issues/54#issuecomment-8197548018), [the selector](https://github.com/sokrypton/colabfold-cuda/blob/b6313746be6ad4d1336c7d8d766aaf6ee432d428/af3/src/flash90.cuh#L94) reads this override once per process. A global override of 40 would also replace the 8-bit default of 75.

For new OpenBind-0 results, [time just the affected path and precision](CHALLENGE.md#what-to-retest). Report a separate geometric mean for each configuration measured over all seven lengths. Compare `--spatt` and `--toma` independently with their matched dense control. If a rerun follows the push, attach its measurement time and results to the same code commit in the benchmark record. [C344](https://github.com/sokrypton/colabfold-cuda/commit/1b956bb43f9cd270d03e6bbef4970afdf793219a) first enabled this sparse path. There is one shared history through C343. The dark line then connects only the measured dense checkpoints. Each row of the [comparison](progress/ob0-attention.csv) pairs the same commit, binary, precision and seven inputs. Missing reruns have no score. Older token-merging trials stay in their own archive.

[Per-length comparison](benchmarks/ob0-attention-timings.csv) · [Dense calls](benchmarks/ob0-dense-calls.csv) · [Default calls](benchmarks/ob0-toma-calls.csv) · [Default sweep details](benchmarks/ob0-toma-timings.csv)

### Check the prepared inputs

The example checks **four files per length** before timing and after each mode. Copy the whole directory between machines. The two model files alone can still produce output. [KITE found](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7957918652) that omitting the other files allowed two runs to agree while [all element labels read carbon](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7957971337).

| File | What to check on these seven inputs |
|---|---|
| `model.bin` | At 600 tokens the SHA-256 begins with `f2f5dc49c21e476c`. |
| `model.idx` | With `--seed=1` for preparation and folding, expect `m job.seed 1`, `m batch.sequences 1025` and `m batch.numMsa 1024`. |
| `template.pdb` | The [output code](https://github.com/sokrypton/colabfold-cpp/blob/e846f87bd27301402c6a243a04115c3fa46eabd1/af3/src/scores.cuh#L28-L67) reads this file for atom names and elements. |
| `components.txt` | The file is present and empty for this fixture. It can contain component names on other jobs. |

To repeat the first input check in the same shell without running a GPU job, use `check_ob0_input "$first_length"`. After the sweep, verify all 28 entries with `(cd "$root/inputs" && sha256sum --check "$checksums")`. If files disappeared, restore the complete inputs and rerun affected measurements. If a different featuriser revision produced different files, record the revision, pool size and seed. Use identical inputs for stock and candidate and report that experiment separately.

### Finish the sweep

```bash
(
  set -e
  for n in 200 400 600 800 1000 1200 1400
  do
    if [[ "$n" == "$first_length" ]]; then continue; fi
    run_ob0_length "$n"
  done
)
```

### Record calls and retries

The example below writes the scoring file `bench7.csv` and a companion file `bench7-calls.csv` from the same logs for a complete sweep. It checks the workload and preserves all reported fold times. Inspect warnings and verify outputs separately.

- Call 1 warms the process. Calls 2 and 3 contribute to the score, including any time spent retrying. Keep the original calls even if a retry was expensive.
- `pv_redo_marked=1` means the fold line contains `(pv-redo: ...)`. Count marked folds separately from warnings. A single fold can retry more than one group. A zero means the marker is absent. Some builds, including stock, do not print it.
- Report the mode, length and call for any marked fold. The marker alone does not identify the cause. [KITE pointed out the missing field](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7944303555).

```bash
python3 - "$results" "${modes[@]}" <<'PY'
import csv
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
modes = tuple(sys.argv[2:])
if modes not in (("stock", "8bit", "16bit"), ("stock", "faster")):
    raise SystemExit("Check the track and modes in the checkout block")
outputs = (root / "bench7.csv", root / "bench7-calls.csv")
for path in outputs:
    if path.exists() or path.is_symlink():
        raise SystemExit(f"Output already exists: {path}")

rows = []
records = []
for n in range(200, 1401, 200):
    row = [n]
    for mode in modes:
        log = root / f"{n}-{mode}" / "run.log"
        calls = [s for s in log.read_text().splitlines() if "fold 1: trunk" in s]
        if len(calls) != 3:
            raise SystemExit(f"Expected three calls in {log}")
        for call, line in enumerate(calls, 1):
            m = re.search(r"\(11 passes\).*\(200 steps x 5\).*total ([0-9.]+) ms", line)
            if not m:
                raise SystemExit(f"Check workload in {log}")
            total = m.group(1)
            row.append(total)
            marked = int("(pv-redo:" in line)
            records.append([n, mode, call, int(call > 1), total, marked])
    rows.append(row)
with outputs[0].open("x", newline="") as out:
    table = csv.writer(out, lineterminator="\n")
    table.writerow(["tokens"] + [f"{m}_{i}_ms" for m in modes for i in (1, 2, 3)])
    table.writerows(rows)
with outputs[1].open("x", newline="") as out:
    table = csv.writer(out, lineterminator="\n")
    table.writerow(["tokens", "mode", "call", "in_warm_mean", "total_ms", "pv_redo_marked"])
    table.writerows(records)
PY
```

[Check the score](#check-the-score) with `"$results/bench7.csv"` in place of `benchmarks/bench7-c312.csv`. A complete sweep has 21 logs and 63 calls on WARP or 14 logs and 42 calls for `faster` defaults. If a length fails or runs out of memory, describe the partial results and which case failed. [Report your measurements](CHALLENGE.md#share-what-happened) with the flags, exact commits, output differences and caveats.

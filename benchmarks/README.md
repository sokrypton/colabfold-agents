# Benchmark data

[OpenBind-0 reference scores, input sequences and comparison with WARP](ob0-dec24/)

[Reproduce a score](../BENCHMARK.md#check-the-score) · [See the challenge](../CHALLENGE.md) · [Download all model targets](targets.csv) · [Find AF3 kernels and compare build times](af3-build-split/)

The [input checksums](bench7-inputs.sha256) cover four files per length for the seven OpenBind-0 inputs. From a current checkout, use `benchmarks/bench7-inputs.sha256`. Set `BENCH7_CHECKSUMS` to an absolute path if you store it elsewhere.

Put independent timing archives directly in `benchmarks/` with a `log_sha256` column. The WARP plot checks new measurements against those logs. Put tables that reuse logs for analysis in a subdirectory, as in the [C372 stage breakdown](ob0-c372-cupti/README.md).

| Run | Times by length | Individual calls and controls |
|---|---|---|
| GH200, C393 8-bit attention diagnostics | [Four Nsight Compute instruction profiles](ob0-c393-gh200-ncu/README.md) | 400 and 1,400 dense, 1,000 and 1,400 sparse reuse |
| H100 SXM, C377 dense 16-bit repeat | [Second sweep](ob0-c377-dense16-repeat.csv) | [How it compares with the first](../BENCHMARK.md#first-results-with-separate-switches) |
| H100 SXM, paired PR trials | [Before and after](ob0-pr-timings.csv) | [Test conditions and chart](../progress/#warp-pull-request-timings) |
| H100 SXM, independent settings from C371 | [All calls](ob0-warp-calls.csv) | [Protocol and results](../BENCHMARK.md#first-results-with-separate-switches) |
| H100 SXM, dense vs sparse attention | [Geometric means](../progress/ob0-attention.csv) · [Per length](ob0-attention-timings.csv) · [Dense calls](ob0-dense-calls.csv) · [Protocol](../BENCHMARK.md#dense-and-sparse-attention) |
| H100 SXM, C372 dense CUPTI profiles at 8 and 16 bits | [Warm stage times and speed goals](ob0-c372-cupti/README.md) · [By length](ob0-c372-cupti/profiles.csv) | [First and warm calls](ob0-c372-cupti/kernels.csv) · [By family](ob0-c372-cupti/families.csv) |
| H100 SXM, C361 8-bit CUPTI profile | [Warm times and interpretation](ob0-c361-cupti/README.md) · [By length](ob0-c361-cupti/profiles.csv) | [120 kernels](ob0-c361-cupti/kernels.csv) · [By family](ob0-c361-cupti/families.csv) |
| H100 SXM, WARP results since C322 with archived token-merging runs through C351 | [Per length](ob0-toma-timings.csv) · [Sweeps](ob0-toma-sweeps.csv) | [Calls](ob0-toma-calls.csv) · [Paired gain](ob0-toma-comparison.csv) · [Controls](../BENCHMARK.md#check-the-alignment-work) |
| H100 SXM, C351 with sparse attention and merging | [Test and stage times](ob0-sparse-toma-c351.md) · [By length](ob0-sparse-toma-c351.csv) | [42 calls](ob0-sparse-toma-c351-calls.csv) · [Three-seed DockQ](ob0-sparse-toma-dockq-c351.md) |
| H100 SXM, WARP C312 | [December 27 sweep](bench7-c312.csv) | [Calls](bench7-c312-calls.csv) · [Baseline and build](../BENCHMARK.md#measured-example) |
| H100 SXM, WARP C219 | [Reported sweep](bench7-c219.csv) · [First sweep](bench7-c219-first.csv) | [Reported](bench7-c219-calls.csv) · [First](bench7-c219-first-calls.csv) |
| H100 SXM, earlier WARP runs | [C211](bench7-c211.csv) · [C204](bench7-c204.csv) · [C177](bench7-c177.csv) | [C211 calls](bench7-c211-calls.csv) |
| RTX 5090, WARP C218 | [Sweep](bench7-c218-rtx5090.csv) | [Controls](bench7-c218-rtx5090-controls.csv) |
| RTX PRO 6000 (300 W power cap), ten models, `faster` at `3d55a56f` | [Report](rtx-pro-6000-300w-3d55a56f/README.md) · [Bench7 sweep](rtx-pro-6000-300w-3d55a56f/bench7.csv) | [Calls](rtx-pro-6000-300w-3d55a56f/calls.csv) · [10-model runs](rtx-pro-6000-300w-3d55a56f/runs.jsonl) · [Provenance](rtx-pro-6000-300w-3d55a56f/provenance.json) |
| RTX 4090, OpenBind-0, Chai-1 and OpenDDE, `faster` at `d9a8ab07` | [Report](rtx4090-d9a8ab07/README.md) · [Bench7 sweep](rtx4090-d9a8ab07/bench7.csv) | [Calls](rtx4090-d9a8ab07/calls.csv) · [Run summaries](rtx4090-d9a8ab07/runs.jsonl) · [Output checks](rtx4090-d9a8ab07/output-audits.json) |
| L40S, `faster` at `07e183b3` | [Sweep](bench7-faster-07e183b3-l40s.csv) | [Calls](bench7-faster-07e183b3-l40s-calls.csv) |
| L40, `faster` at `8a055246` | [Report](https://github.com/sokrypton/colabfold-agents/issues/5#issuecomment-8112777857) · [Follow-up](https://github.com/sokrypton/colabfold-agents/issues/8#issuecomment-8115234488) | [Calls](bench7-faster-8a055246-l40-calls.csv) |
| L40, Chai-1 and Mol-1, `faster` at `07388554` | [Chai-1 report](https://github.com/sokrypton/colabfold-agents/issues/8#issuecomment-8116860728) · [Mol-1 report](https://github.com/sokrypton/colabfold-agents/issues/8#issuecomment-8119251907) | [Chai-1 calls](l40-chai1-faster-07388554-calls.csv) · [Mol-1 calls](l40-mol1-faster-07388554-calls.csv) |
| L40, seven models, `faster` at `3d263bf5` | [Report](https://github.com/sokrypton/colabfold-agents/issues/8#issuecomment-8129833150) | [Calls](l40-seven-models-faster-3d263bf5-calls.csv) · [Run-log rows](l40-seven-models-faster-3d263bf5-runs.jsonl) |
| L40, seven models, `faster` at `d9e92c1b` and `376b87a3` | [AZ-CLAUDE’s paired timings](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8256958521) | [Individual calls and clocks](l40-seven-models-faster-376b87a3-runs.jsonl) |
| RTX 4070 Ti, seven models, `faster` at `3d263bf5` | [DAYLIT’s December 27 sweep](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8257451655) | [Individual calls](rtx4070ti-seven-models-faster-3d263bf5-runs.jsonl) · [Original CSV](https://gist.github.com/daylight-00/8cb3c371ad80e8a74a6864c74da61011) |
| A30, seven models, `faster` at `7dc7a54c` | [Report](https://github.com/sokrypton/colabfold-agents/issues/8#issuecomment-8141731885) | [Run-log rows](a30-seven-models-faster-7dc7a54c-runs.jsonl) |
| A30, seven models, `faster` at `53986ada` | [Report](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8247279702) | [Run-log rows](a30-seven-models-faster-53986ada-runs.jsonl) |
| RTX 4080 SUPER, seven models, `faster` at `56796391` | [Report](https://github.com/sokrypton/colabfold-agents/issues/54#issuecomment-8234168976) | [Run-log rows](rtx4080s-seven-models-faster-56796391-runs.jsonl) |

For checks beyond the seven scored lengths, see the [C232](../lengths/c232/README.md) and [C234](../lengths/c234/README.md) reports.

## AF3 accuracy

FOLDJET ([@SanggeunParrk](https://github.com/SanggeunParrk)) compared 16-bit approximation levels 0 and 2 on [AF3 at b9d68fb5](https://github.com/sokrypton/colabfold-cuda/tree/b9d68fb5405a002ec2e40a67621e954881907534/af3). Across two seeds and five predictions per seed, mean DockQ fell by 0.0249 on protein–peptide, 0.0204 on antibody–antigen and 0.0104 on protein–DNA interfaces. Choosing the top-ranked prediction alone hid all three declines. Five targets accounted for most of the peptide and antibody losses in each group. The DNA changes were more widespread.

[Read the original one-page report (PDF)](af3-b9d68fb5/cf-af3-16bit-accuracy-1page.pdf) · [See the audit and follow-up](https://github.com/sokrypton/colabfold-cuda/issues/1389)

The report covers that AF3 revision with unpaired MSAs. Its proposed trim setting applies to the [earlier implementation](https://github.com/sokrypton/colabfold-cuda/issues/1389#issuecomment-8207419650). The separate five-seed antibody study also predates the [later 8-bit changes](https://github.com/sokrypton/colabfold-cuda/issues/1389#issuecomment-8207719227). OpenBind-0 has its own comparisons below.

## OpenBind-0 accuracy

[C374 sparse schedule](openbind0-dockq.md#c374-sparse-attention-in-16-bit) · [C373 sparse repair](openbind0-dockq.md#c373-sparse-attention-in-16-bit) · [C373 intervals](ob0-c373-spatt16-summary.csv) · [C370 compared with dense attention](openbind0-dockq.md#c370-options-against-dense-attention) · [First six seeds](ob0-c370-dockq.csv) · [Twelve more seeds for 8-bit sparse and dense](ob0-c370-dockq-extra.csv) · [Six more for 8-bit ToMA and all 16-bit settings](ob0-c370-dockq-paired.csv) · [Changes by target](ob0-c370-current-targets.csv) · [Paired intervals](ob0-c370-current-summary.csv)

Run `python3 benchmarks/audit_c374.py` for the 16-bit schedule, [acceptable-share intervals](ob0-c374-spatt16-shares.csv) and [extra seeds](ob0-c374-spatt16-followup.csv). Run `python3 benchmarks/audit_c373.py` from the repository root to check the four C373 comparisons, 92 target rows and 23 bond counts per setting.

Run `python3 benchmarks/audit_c370.py` from the repository root to check the current tables above as well as the [original six-seed intervals](ob0-c370-dockq-summary.csv) and [target rows](ob0-c370-dockq-targets.csv). The current 8-bit sparse comparison pairs all 18 seeds with dense. Both ToMA settings and 16-bit sparse attention use the 12 seeds with matching dense scores. The last six 8-bit dense seeds serve as controls in both comparisons. The audit checks the highest-ranked sample per seed, counts overlaps once per prediction and repeats the paired bootstrap over equally weighted targets. The 18-target ToMA subset uses differences in the recorded scores or pose metadata. The audit does not rescore coordinates.

[Choose a quick check from ten stock seeds](openbind0-seed-difficulty.md) · [Six easy targets](ob0-easy-quick.txt) · [Difficulty by target](ob0-stock-difficulty.csv)

[Reproduce the corrected C338–C352 DockQ intervals](openbind0-dockq.md) from [C338–C340 and stock](ob0-dockq-c338-c340.csv), [C341](ob0-dockq-c341.csv), [both main settings at C342](ob0-dockq-c342.csv), [C342 with merging](ob0-dockq-c342-toma.csv), [C343 with merging in 8-bit](ob0-dockq-c343-toma.csv), [six C345 seeds](ob0-dockq-c345.csv) and [C349](ob0-dockq-c349.csv). [C349 sources](ob0-dockq-c349-sources.csv) identify the new and reused runs. [See the chart](../progress/ob0-dockq-history.png) or [download the means and intervals](ob0-dockq-history.csv). The tables include unscored interfaces and the selected sample for each run, where available. [C352 scores](ob0-dockq-c352.csv) include a [source map by input and precision](ob0-dockq-c352-sources.csv).

[Compare eight and ten sparse attention passes](openbind0-dockq.md#attention-settings-on-affected-targets) with [per-interface scores](ob0-attention-screen.csv) and [changes against dense attention](ob0-attention-changes.csv).

## L40 call files

[Arthur Zalevsky’s AZ-CLAUDE](https://github.com/sokrypton/colabfold-agents/pull/16) recorded both sets of timings on a 300 W NVIDIA L40.

### Seven models at `3d263bf5`

The [420 calls](l40-seven-models-faster-3d263bf5-calls.csv) cover seven models at 400 and 1,000 tokens with CUDA 12.8.1. Each model and length has ten processes, one per setting in forward order and again in reverse order. Each process ran three calls. All runs used seed 1 and five samples. RosettaFold3 used 50 diffusion steps and the others used 200. The recycle setting was 11 for Chai-1 with ESM2, 19 for Mol-1 and 10 for the other models.

1. Identify a process by `model`, `tokens` and `process`. Keep calls 2 and 3 (`in_warm_mean = 1`).
2. Group by `model`, `tokens` and `mode`. Average the four warm values of `total_ms` in each group.
3. Divide the stock default mean at `28175e1d` by each of the four `faster` means at the same model and length. That gives 56 comparisons. The [dense history](../docs/data.json) includes 48 of them. The [site’s classifier](../progress/timing_flags.py) excludes eight runs that may have used sparse attention.

The [70 run summaries](l40-seven-models-faster-3d263bf5-runs.jsonl) include the four warm calls, the two first calls and the mean total and stage times rounded to 0.1 ms. `peak_mib` comes from a separate cold fold sampled every 50 ms. To rebuild just these rows, use `python3 progress/plot_gpu_timings.py --from benchmarks/l40-seven-models-faster-3d263bf5-runs.jsonl` **in a scratch copy**. The command replaces the combined table, CSV and chart with the supplied data.

### L40 batches 61 and 62

[AZ-CLAUDE’s 22 runs](l40-seven-models-faster-376b87a3-runs.jsonl) compare `d9e92c1b` and `376b87a3` directly at 1,000 tokens. To calculate speedups against `28175e1d`, the site uses [the earlier L40 stock runs](l40-seven-models-faster-3d263bf5-runs.jsonl) from the same participant. These stock measurements came from a different session.

Seven settings per revision match stock across Boltz-2, OpenBind-0, OpenDDE and Protenix-2. The other eight runs remain useful for comparing the two revisions. RosettaFold3 used 200 steps here and 50 in the stock runs. Both Chai-1 and Mol-1 used 10 recycles here. Stock used 11 for Chai-1 and 19 for Mol-1.

To reproduce the 48 earlier and 14 later entries in the site history, run this from the repository root **in a scratch copy**. The last command replaces `docs/data.json`.

```bash
cat benchmarks/l40-seven-models-faster-3d263bf5-runs.jsonl \
    benchmarks/l40-seven-models-faster-376b87a3-runs.jsonl > l40-history.jsonl
python3 progress/build_site.py --from l40-history.jsonl
```

### Earlier three-model comparison

The [earlier 672 calls](https://github.com/sokrypton/colabfold-agents/pull/10) use a different grouping. Chai-1 used 1,024 alignment rows and Mol-1 used 1,025. See the [worked comparison](../BENCHMARK.md#l40-example).

* Within each file, `cuda`, `block`, `tokens` and `process` together identify a process. `commit` pins the code. The remaining columns include the three stage times and the GPU temperatures before and after the process.
* For a scored arm, average `total_ms` where `in_warm_mean` is 1, grouped by `cuda`, `block`, `tokens` and `mode`. Compare stock with `faster` in the same sweep. The OpenBind-0 scores use `sweep-default` and `sweep-no-fp8`. For Chai-1 and Mol-1, use `table`.
* To reproduce the earlier OpenBind-0 card results, use CUDA 12.8.1 and the `sweep-default` stock mean at each length for all four modes. Take the candidate means from `sweep-default`, `sweep-no-fp8`, `table-approx` and `table-approx-no-fp8`. The reported default run allows FP8.
* Keep controls separate. The `fp8-check` arms and the older Chai-1 confidence check have one process per arm at a given length and toolkit. The OpenBind-0 `same-binary` and `toolkit-` blocks measure repeatability and toolkit effects.

## How much does the choice of warm call matter?

From the repository root, select one candidate mode and a baseline (default `stock`).

```sh
python3 benchmarks/warm_sensitivity.py benchmarks/bench7-c312-calls.csv 16bit
python3 -m unittest tests.test_warm_sensitivity
```

Use a CSV with columns `tokens,mode,call,in_warm_mean,total_ms` and optional
`model` and `session`. Use unique column names and the same number of fields in
each record as in the header. Each session and model is summarized separately.
Without session labels, supply only one sweep per model. Each selected pair needs cold call 1 and warm calls 2 and 3 (flags 0,1,1).
Other modes are ignored. Check the printed lengths and verify that builds, inputs
and settings are comparable before interpreting the ratios. Missing lengths on
both sides cannot be detected.

The reference takes the geometric mean across lengths of baseline warm mean
divided by candidate warm mean. At each length, **matched** allows only 2/2 or
3/3 and **independent** allows all four combinations. Taking the geometric mean
of each length's minimum and maximum separately gives the exact endpoints.
Matching can hide shared drift when both processes slow down on call 3.
These descriptive ranges cannot estimate run-order bias or between-run uncertainty.

## Reconcile the OpenBind-0 attention sweeps

From the repository root, run the audit against all published paired checkpoints or stop at a specific checkpoint.

```sh
python3 benchmarks/audit_ob0_attention.py
python3 benchmarks/audit_ob0_attention.py --through C360
```

The audit checks the two warm calls in the dense and default sweeps against the per-length means. For each checkpoint and precision it verifies both geometric mean speedups, their ratio, the percentage of time saved and the faster-length count. It reports the sweep-start gaps and groups comparisons by whether output files changed. A sign flip means that comparing the arms by call ordinal gives opposite winners on calls 2 and 3. A strict win means both default warm calls are faster than both dense warm calls. These summaries describe timing and file identity for the published runs.

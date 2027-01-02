# RTX PRO 6000 Blackwell Server Edition (300 W Power Cap): `faster` at `3d55a56f`

Independent measurements by **ABHCI15**, December 31, 2026 / January 1, 2027.
This report benchmarks the repository's existing Batch 69 optimizations (`3d55a56f`)
against December 8 stock (`28175e1d`) across OpenBind-0 Bench7, all seven
AF3-family models, AlphaFold 2 (`model_1_ptm`), ESMFold2, and ESMFold2-Fast,
plus a two-seed FoldBench `subset-smoke.txt` accuracy check on OpenBind-0.

> **Power-cap notice (why existing `progress/gpu-timings.csv` rows are untouched):**
> All GPUs on this host run under a host-enforced **300.0 W SW power cap** (50% of
> the 600 W RTX PRO 6000 Blackwell Server Edition TDP), clocking SMs at
> **~1,245–1,372 MHz** under sustained load. Raw wall-clock times here are
> therefore slower than uncapped 600 W RTX PRO 6000 measurements (`74b4410a`)
> already in `progress/gpu-timings.csv`, so those 600 W entries are left unchanged
> and this 300 W sweep is archived separately with matched same-card stock baselines.

## OpenBind-0 Bench7

All seven lengths (`200–1,400` tokens) were run on pinned GPU 6 (`CUDA_VISIBLE_DEVICES=6`)
in stock → 16-bit → 8-bit order, using a fresh process per length and mode,
three sequential calls per process (call 1 warms; calls 2 and 3 averaged), and no
`--stages` or `--profile` flags during timed runs.

- **8-bit (`--fp8 --approx=2`) vs stock defaults:** geometric mean **`1.535200×`**
  (`warm_sensitivity.py`: matched `[1.533570, 1.536831]`, independent `[1.532339, 1.538066]`)
- **16-bit (`--no-fp8 --approx=2`) vs stock defaults:** geometric mean **`1.130681×`**
  (`warm_sensitivity.py`: matched `[1.128993, 1.132376]`, independent `[1.127711, 1.133664]`)

| Tokens | Stock warm ms | `faster` 16-bit warm ms (`--no-fp8 --approx=2`) | 16-bit speedup | `faster` 8-bit warm ms (`--fp8 --approx=2`) | 8-bit speedup |
|---:|---:|---:|---:|---:|---:|
| 200 | 1,161.25 | 906.60 | 1.2809× | 670.35 | 1.7323× |
| 400 | 2,967.90 | 2,300.75 | 1.2900× | 1,746.20 | 1.6996× |
| 600 | 5,411.50 | 4,911.55 | 1.1018× | 3,711.60 | 1.4580× |
| 800 | 9,619.45 | 8,641.05 | 1.1132× | 6,417.05 | 1.4990× |
| 1,000 | 15,087.85 | 13,963.95 | 1.0805× | 10,136.95 | 1.4884× |
| 1,200 | 22,122.60 | 20,775.35 | 1.0648× | 14,886.85 | 1.4860× |
| 1,400 | 29,984.50 | 29,593.40 | 1.0132× | 21,234.70 | 1.4121× |

[Scoring CSV](bench7.csv) · [Individual calls](calls.csv) ·
[10-model run summaries](runs.jsonl) · [Builds, inputs, and output audits](provenance.json)

Use the [scoring command](../../BENCHMARK.md#check-the-score) on `bench7.csv` and
`python3 benchmarks/warm_sensitivity.py benchmarks/rtx-pro-6000-300w-3d55a56f/calls.csv 8bit`
(or `16bit`) from the repository root to verify the geometric means and warm-call spreads.

### Bench7 output, repeatability, and backbone checks

All 28 OpenBind-0 input files match [`benchmarks/bench7-inputs.sha256`](../bench7-inputs.sha256).
Across all 21 Bench7 runs (`7` lengths × `3` modes, `315` structures), all coordinates
and confidence JSONs are finite, every top-ranked sample matches `_ranking_scores.csv`,
**0 `pv-redo` events** occurred, and all three calls repeat identically within each build
after normalizing the call basename in mmCIF `data_` / `_entry.id` headers.

Backbone `C–N` bond lengths across all 7 lengths (`foldbench/bonds.py`, `1,000–1,400` tokens):
stock SD `0.0088–0.0094 Å`, 16-bit (`--no-fp8 --approx=2`) SD `0.0099–0.0108 Å` (`0.000% > 0.15 Å`),
8-bit (`--fp8 --approx=2`) SD `0.0188–0.0207 Å` (`0.000% > 0.15 Å`).

Call-2 per-chain CA RMSD (Kabsch fit on chain A) and mean CA pLDDT delta (`faster` minus stock)
across the five samples:

| Tokens | 16-bit vs stock CA RMSD (Å) | 16-bit ΔpLDDT | 8-bit vs stock CA RMSD (Å) | 8-bit ΔpLDDT |
|---:|---:|---:|---:|---:|
| 200 | 0.064–0.080 | +0.010 to +0.131 | 0.073–0.095 | −0.285 to −0.024 |
| 400 | 0.381–3.784 | −0.476 to −0.347 | 0.510–7.511 | −0.280 to −0.057 |
| 600 | 0.639–6.406 | +0.304 to +0.461 | 0.458–1.977 | +0.170 to +0.237 |
| 800 | 1.660–18.181 | −0.360 to +0.191 | 1.726–19.243 | −0.876 to +0.351 |
| 1,000 | 1.904–21.980 | +0.808 to +2.201 | 1.404–21.974 | +0.362 to +1.691 |
| 1,200 | 0.107–0.485 | −1.341 to −1.104 | 0.216–1.326 | +0.148 to +0.383 |
| 1,400 | 0.111–0.565 | −0.125 to +0.296 | 0.354–0.685 | +0.196 to +0.908 |

## Ten-Model Bidirectional Sweep (400 & 1,000 Tokens)

Each model and length ran in **forward + reverse order** (two fresh processes per
mode, three sequential calls per process, averaging all four warm calls; **124 summary
rows** in [`runs.jsonl`](runs.jsonl), **0 `pv-redo` events**). All inputs use the Bench7
400- and 1,000-token tiled protein jobs (`1,024` MSA records / `1,025` sequences, seed `1`).
OpenBind-0, Boltz-2, RosettaFold3, Chai-1 (`--esm-weights`), AF2 (`model_1_ptm`),
ESMFold2, and ESMFold2-Fast ran on pinned GPU 6; Protenix-2, OpenDDE, and Mol-1 ran on
pinned GPU 7.

- **AF3-family settings:** 5 samples, seed 1; recycles = 10 (`openbind0`, `boltz2`, `rosettafold3`, `protenix2`, `opendde`), 11 (`chai1`), 19 (`mol1`); diffusion steps = 50 (`rosettafold3`), 200 (all others).
- **AF2 (`model_1_ptm`):** 20 recycles (21 passes), `--tolerance=0`, 1 sample via `--serve`. Note: Dec 8 stock `cf-af2` defaults to FP8 enabled on `sm_120a`, so `--no-fp8` rows compare 16-bit `faster` against 8-bit stock defaults (`<1×`), whereas `--fp8` is the matched 8-bit comparison (`1.170×` / `1.146×`).
- **ESMFold2 (`ef2` with MSA; `ef2-fast` single sequence):** 20 recycles (21 passes), 200 scheduled / 134 executed diffusion steps. Dec 8 stock `cf-ef2` supports 1 sample only (and defaults to FP8); the table lists both raw 1-sample stock time and the stage-projected 5-sample baseline (`trunk + 5 × (diff + conf)`) used to compute 5-sample speedups.

| Model | Tokens | Stock default warm ms | `--no-fp8` ms (×) | `--no-fp8 --approx=2` ms (×) | `--fp8` ms (×) | `--fp8 --approx` ms (×) | `--fp8 --approx=2` ms (×) | Peak MiB (`stock → --fp8`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| OpenBind-0 | 400 | 2,986.1 | 2,354.7 (1.268×) | 2,308.6 (1.293×) | 1,751.7 (1.705×) | 1,751.5 (1.705×) | 1,755.7 (1.701×) | 5,305 → 4,473 |
| OpenBind-0 | 1,000 | 15,116.6 | 14,192.8 (1.065×) | 14,037.1 (1.077×) | **10,106.8 (1.496×)** | 10,195.5 (1.483×) | 10,200.8 (1.482×) | 8,815 → 6,489 |
| Boltz-2 | 400 | 3,448.8 | 2,998.4 (1.150×) | 2,956.5 (1.167×) | 2,186.6 (1.577×) | 2,186.0 (1.578×) | 2,188.9 (1.576×) | 6,811 → 5,561 |
| Boltz-2 | 1,000 | 18,397.0 | 18,127.1 (1.015×) | 17,944.2 (1.025×) | **12,875.7 (1.429×)** | 12,940.0 (1.422×) | 12,936.2 (1.422×) | 10,713 → 8,101 |
| RosettaFold3 | 400 | 2,021.0 | 1,694.2 (1.193×) | 1,666.0 (1.213×) | 1,317.0 (1.535×) | **1,241.5 (1.628×)** | 1,364.0 (1.482×)† | 5,725 → 7,295 |
| RosettaFold3 | 1,000 | 13,217.8 | 12,938.6 (1.022×)† | 12,682.4 (1.042×) | 9,416.0 (1.404×) | 9,052.3 (1.460×) | 9,054.0 (1.460×) | 10,685 → 15,721 |
| Chai-1 | 400 | 5,391.8 | 4,215.1 (1.279×) | 4,214.8 (1.279×) | 3,595.9 (1.499×) | 3,531.5 (1.527×) | 3,532.6 (1.526×) | 9,201 → 17,503 |
| Chai-1 | 1,000 | 34,125.3 | 28,213.8 (1.210×) | 28,244.4 (1.208×) | 24,448.7 (1.396×) | 24,367.8 (1.400×) | 24,344.3 (1.402×) | 15,707 → 10,257 |
| Protenix-2 | 400 | 5,834.8 | 4,240.5 (1.376×) | 4,148.7 (1.406×) | 3,447.3 (1.693×) | 3,378.8 (1.727×) | 3,377.1 (1.728×) | 6,735 → 5,353 |
| Protenix-2 | 1,000 | 36,747.2 | 28,383.5 (1.295×) | 27,620.2 (1.330×) | 24,164.4 (1.521×) | 23,628.7 (1.555×) | 23,650.5 (1.554×) | 13,823 → 10,513 |
| OpenDDE | 400 | 10,823.1 | 8,880.8 (1.219×) | 8,612.4 (1.257×) | 7,693.6 (1.407×) | 7,524.7 (1.438×) | 7,522.7 (1.439×) | 11,611 → 7,611 |
| OpenDDE | 1,000 | 71,077.6 | 58,576.6 (1.213×) | 56,776.7 (1.252×) | 51,402.2 (1.383×) | 50,273.1 (1.414×) | 50,325.2 (1.412×) | 28,791 → 32,339 |
| Mol-1 | 400 | 17,303.9 | 10,032.5 (1.725×) | 8,735.6 (1.981×) | 7,274.5 (2.379×) | 6,589.8 (2.626×) | 6,608.7 (2.618×) | 9,201 → 6,069 |
| Mol-1 | 1,000 | 119,957.0 | 67,872.3 (1.767×) | 60,021.4 (1.999×) | 51,997.3 (2.307×) | 47,672.4 (2.516×) | 47,669.6 (2.516×) | 28,011 → 15,535 |
| AF2 (`model_1_ptm`) | 400 | 7,520.4 | 8,985.8 (0.837×)* | 8,971.5 (0.838×)* | **6,425.7 (1.170×)** | — | 6,472.4 (1.162×) | 4,119 → 4,103 |
| AF2 (`model_1_ptm`) | 1,000 | 37,265.5 | 43,773.9 (0.851×)* | 43,689.1 (0.853×)* | **32,521.8 (1.146×)** | — | 32,788.3 (1.137×) | 8,763 → 8,395 |
| ESMFold2 (`ef2`) | 400 | 3,125.2 (1 sample; est 5 samples: 4,166.9) | 4,274.1 (0.975×)* | — | **3,150.8 (1.322×)** | — | 3,153.5 (1.321×) | 10,961 → 16,039 |
| ESMFold2 (`ef2`) | 1,000 | 19,580.7 (1 sample; est 5 samples: 22,120.0) | 25,938.5 (0.853×)* | — | **18,976.2 (1.166×)** | — | 19,012.9 (1.163×) | 15,893 → 20,491 |
| ESMFold2-Fast | 400 | 1,811.4 (1 sample; est 5 samples: 2,858.5) | 2,664.8 (1.073×)* | — | **1,957.0 (1.461×)** | — | 1,970.8 (1.450×) | 9,379 → 15,281 |
| ESMFold2-Fast | 1,000 | 10,787.5 (1 sample; est 5 samples: 13,320.8) | 14,957.0 (0.891×)* | — | 10,810.8 (1.232×) | — | **10,792.2 (1.234×)** | 13,989 → 20,083 |

*\*On `sm_120a`, Dec 8 stock `cf-af2` and `cf-ef2` default to FP8 enabled; `--no-fp8` rows therefore compare 16-bit `faster` against 8-bit stock defaults.*
*†Only two rows in `runs.jsonl` exhibit >5% warm-call spread due to a single-call host/I/O write stall outside GPU stage times: `rosettafold3 400t --fp8 --approx=2` (`warm_calls_ms = [1309.6, 1261.4, 1645.6, 1239.3]`, GPU stage sum `1,224.8 ms` vs `1,221.1 ms` for `--fp8 --approx`) and `rosettafold3 1000t --no-fp8` (`warm_calls_ms = [13479.1, 12732.2, 12763.7, 12779.4]`). Raw unedited warm means are preserved in the table and `runs.jsonl`.*

### Key Observations Under the 300 W Power Cap

- **`--fp8` outperforms `--fp8 --approx=2` on several 188-SM workloads:** At `1,000` tokens, plain `--fp8` is consistently faster than `--fp8 --approx=2` across all four warm calls on **OpenBind-0** (`10,106.8` vs `10,200.8 ms`, `+0.93%`), **Boltz-2** (`12,875.7` vs `12,936.2 ms`, `+0.47%`), and **AF2** (`32,521.8` vs `32,788.3 ms`, `+0.82%`).
- **Large VRAM reductions on memory-heavy models:** At `1,000` tokens, `--fp8` cuts peak whole-device VRAM by **−12.2 GiB** on Mol-1 (`28,011 → 15,535 MiB`), **−5.3 GiB** on Chai-1 (`15,707 → 10,257 MiB`), **−3.2 GiB** on Protenix-2 (`13,823 → 10,513 MiB`), **−2.6 GiB** on Boltz-2 (`10,713 → 8,101 MiB`), and **−2.3 GiB** on OpenBind-0 (`8,815 → 6,489 MiB`). Peak VRAM was sampled every `50 ms` via `nvidia-smi`.

## OpenBind-0 FoldBench `subset-smoke.txt` Check (Seeds 50 & 51)

Two-seed accuracy screen on `subset-smoke.txt` (`30` targets, `16` interface targets / `60`
interface pairs, `6` ligand targets / `60` ligand samples) for `faster@3d55a56f` paired
against the official Dec 8 stock OpenBind-0 reference (`stock-28175e1d-openbind0-s50,s51`,
`eval/lookup.txt` verified `reference pair (FoldBench 9eb9e9a1)`):

| Mode (`faster@3d55a56f`) | Mean DockQ Δ [95% CI] | Share acceptable Δ [95% CI] | Ligands top success / lDDT-PLI Δ | Ligands `--all-samples` success / lDDT-PLI Δ | `bonds.py` C–N SD (`>0.15 Å`) | Interchain `<3 Å` (`360` structs) |
|---|---:|---:|---:|---:|---:|---:|
| `--fp8 --approx=2` | `+0.0090` `[-0.0004, +0.0274]` | `+5.00 pp` `[+0.00, +15.91]` | `+0.0` `[+0.0, +0.0]` / `-0.0025` `[-0.0055, +0.0004]` | `-8.3 pp` `[-15.0, -1.7]` (`0` gained, `5` lost) / `-0.0279` `[-0.0660, -0.0038]` | `0.0188–0.0193 Å` (`0.013–0.018%`) | `1/360` (`0.278%`) |
| `--no-fp8 --approx=2` | `-0.0013` `[-0.0084, +0.0036]` | `+0.00 pp` `[+0.00, +0.00]` | `+0.0` `[+0.0, +0.0]` / `-0.0026` `[-0.0052, -0.0004]` | `-1.7 pp` `[-5.0, +0.0]` (`0` gained, `1` lost) / `-0.0037` `[-0.0070, -0.0007]` | `0.0104–0.0105 Å` (`0.007–0.009%`) | `1/360` (`0.278%`) |

*Note: `subset-smoke.txt` has only 16 interface targets and 6 ligand targets (a smoke screen, not the full 150-target 6-seed FoldBench test); legacy independent-assignment ligand scoring was used.*

## Environment and Provenance

- **GPU:** NVIDIA RTX PRO 6000 Blackwell Server Edition (`sm_120a`, 188 SMs, 97,887 MiB VRAM, **300.0 W SW power limit**, ~1,245–1,372 MHz sustained load clock). Pinned GPUs 6 and 7 (`CUDA_VISIBLE_DEVICES=6` / `7`).
- **Software:** NVIDIA driver `620.73.04`; CUDA `12.9.86` (`nvcc` release 12.9); host `g++-12` (`12.3.0`). Standard `bash build.sh af3|af2|ef2 --archs=120a` (`LDD_LIBCUDA=0` verified on all binaries; no test defines).
- **Commits:**
  - Stock: `colabfold-cuda` `28175e1d780f023daffaee7b6ae2b880ef017560`, `cpp` `0356327bb18325f7c4403c9d7d4f65bb9b63bbb0`.
  - Candidate (`faster`, Batch 69): `colabfold-cuda` `3d55a56f8b66c9cdea6bb0d0430f7970df95f9da`, `cpp` `ac7fec7ef4dfbaeaf91404f39764f75c8887656e`.
- **Reproducibility:** Exact binary SHA-256 digests, HuggingFace weight bundle revisions, and multi-model input SHA-256 hashes are recorded in [`provenance.json`](provenance.json). All runs can be inspected offline with `python3 progress/build_site.py --from benchmarks/rtx-pro-6000-300w-3d55a56f/runs.jsonl` in a scratch copy.

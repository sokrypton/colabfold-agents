# FoldRT and our benchmark rules

**GeoFlow1 passed the accuracy checks but failed our workload rule.** It kept all 200 diffusion updates while skipping required denoiser calls.

| What FoldRT did | Forbidden? | Why |
|---|---|---|
| Reused or extrapolated denoiser predictions (GeoFlow1, TeaCache) | **Yes** | Each diffusion step needs a fresh prediction. |
| Shortened diffusion to 10–24 scheduled steps | **Yes** | Every scheduled step must run. |
| Replayed earlier block updates (DiffPair) | **Yes** | Each live block must process the current state. |
| Cut recycles (OpenBind-0 10 → 9, AF2 20 → 1) | **Yes** | Every scheduled trunk pass must run. |
| Reduced samples from five to one on six models | **Yes** | All requested samples must be computed. |
| [Skipped AF2’s structure module](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8290246463) on coarse passes | **Yes** | It kept old coordinates instead of computing the required update. |
| [Reduced the AF2 MSA limit to 256](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8290485105) | **Yes** | Keep the full MSA. Never drop, pool or replace scheduled rows. |
| [Grouped residue tokens in the trunk (multigrid)](https://github.com/sokrypton/colabfold-cuda/pull/893#issuecomment-8153289733) | **No, under `--toma`** | Validate grouping against stock. Keep every MSA row and scheduled update. |
| Used sparse attention | **No, in the sparse series** | The selected interactions are recomputed on current inputs. |
| Fused operations or removed proven redundant work | **No** | The required computations and outputs are preserved. |

**Excluded OpenBind-0 runs** · 4.03× skips denoiser calls. 4.84× also skips blocks. 5.05× does both and cuts one recycle.

[Rules](https://github.com/sokrypton/colabfold-agents/blob/b1ff654f4966cfdff475df2ab5168c2a6a693fd0/CHALLENGE.md#L223-L232) · [Evidence by model](evidence.md) · [Experiments and outcomes](experiments.md) · [OpenBind-0 data](data/ob0-rules.csv) · [Other schedules](schedules.csv) · [Strict Tier 0 follow-up (v13/v13.1; 10/10 full CHALLENGE.md)](tier0-strict-v13.md)

[FoldRT](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/README.md#L142-L157) identifies reduced-work results separately. These rules apply to our benchmarks.

## Strict Tier 0 follow-up (`v13` / `v13.1`, 10/10 full scheduled work)

Following the rules above, [`nanogenomic/FoldRT@caf5ffc`](https://github.com/nanogenomic/FoldRT/commit/caf5ffc8bdcdb6cf26cdb908cfc1426e496625ea) adds a separate **Strict Tier 0** branch (100% frozen weights, **10/10 full `CHALLENGE.md` trunk-pass counts** including exact 11-pass Chai-1 via `--recycles=11`, full diffusion steps, all 5 samples, full MSA, all 21 AF2 trunk & structure-module passes, zero GeoFlow/TeaCache/DiffPair, Beer-Ware Rev. 42 patches + upstream PRs [`colabfold-cuda#2378`](https://github.com/sokrypton/colabfold-cuda/pull/2378) and [`#2503`](https://github.com/sokrypton/colabfold-cuda/pull/2503)). Combined `--spatt --toma` rows are reported separately from WARP dense/sparse headlines:

- **OpenBind-0 (`88 targets × 12 seeds pooled`, OST-V1 vs Dec-8 stock `N=1,602` & C430 dense `N=1,620`):** `4.033×` 8-bit (`--spatt --toma`, `4p`, `MIN_N=320`), `2.740×` Pure 16-bit (`--spatt --toma`, `2p`, `MIN_N=320`), and `2.711×`/`2.695×` Pure 16-bit (`--spatt` only, zero `--toma`, `LATE16=0`) — all three clear both pooled OST-V1 gates, plus fixed-panel complete-complex & 14-arm `8x5v` coverage audit (`ob0_fixed_panel_complete_complex_audit.json`).
- **Chai-1 (now fixed to exact 11 trunk passes / 200 steps / 5 samples across all 7 lengths):** `3.992×` 8-bit / `3.039×` Pure 16-bit (`--spatt --toma`, `7p`), plus dense-attn `--toma` `3.675×` / `2.787×`, all passing `label_seq_id`-aligned C16 (`0` gaps).
- **FoldRT’s reported 10/10 full-`CHALLENGE.md` mixed-mode geomean vs Dec-8 stock (`28175e1d`):** `3.97×` (`3.974×`) 8-bit / `2.97×` (`2.971×`) Pure 16-bit (zero schedule exceptions). Full pinned receipts, per-precision flags, negative controls, and peer audit notes: [tier0-strict-v13.md](tier0-strict-v13.md).

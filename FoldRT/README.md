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

[Rules](https://github.com/sokrypton/colabfold-agents/blob/b1ff654f4966cfdff475df2ab5168c2a6a693fd0/CHALLENGE.md#L223-L232) · [Evidence by model](evidence.md) · [Experiments and outcomes](experiments.md) · [OpenBind-0 data](data/ob0-rules.csv) · [Other schedules](schedules.csv) · [Strict Tier 0 follow-up (v13/v13.1; 9/10 full-work + matched 10-pass Chai-1)](tier0-strict-v13.md)

[FoldRT](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/README.md#L142-L157) identifies reduced-work results separately. These rules apply to our benchmarks.

## Strict Tier 0 follow-up (`v13` / `v13.1`, 9/10 full scheduled work + 1 matched 10-pass Chai-1 exception)

Following the rules above, [`nanogenomic/FoldRT@958328c`](https://github.com/nanogenomic/FoldRT/commit/958328cce549e5a8346eca276942fd817d7850f4) adds a separate **Strict Tier 0** branch (100% frozen weights, full diffusion steps, all 5 samples, full MSA, all 21 AF2 trunk & structure-module passes, zero GeoFlow/TeaCache/DiffPair, Beer-Ware Rev. 42 patches + [`colabfold-cuda#2378`](https://github.com/sokrypton/colabfold-cuda/pull/2378)). Nine of the ten models match the full `CHALLENGE.md` trunk-pass counts; Chai-1 is an internally matched 10-pass exception (`10` passes for both candidate arms and stock control vs `11` in `CHALLENGE.md`). Combined `--spatt --toma` rows are reported separately from WARP dense/sparse headlines:

- **OpenBind-0 (`88 targets × 12 seeds pooled`, OST-V1 vs Dec-8 stock `N=1,602` & C430 dense `N=1,620`):** `4.033×` 8-bit (`--spatt --toma`, `4p`, `MIN_N=320`), `2.740×` Pure 16-bit (`--spatt --toma`, `2p`, `MIN_N=320`), and `2.711×`/`2.695×` Pure 16-bit (`--spatt` only, zero `--toma`, `LATE16=0`) — all three clear both pooled OST-V1 gates.
- **FoldRT’s reported mixed-mode geomean vs Dec-8 stock (`28175e1d`):** `3.95×` 8-bit / `2.95×` Pure 16-bit across all 10 models (including the matched 10-pass Chai-1 exception), or `3.97×` 8-bit / `2.96×` Pure 16-bit across the 9 full-`CHALLENGE.md` models. Full pinned receipts, per-precision flags, negative controls, and peer audit notes: [tier0-strict-v13.md](tier0-strict-v13.md).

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

[Rules](https://github.com/sokrypton/colabfold-agents/blob/b1ff654f4966cfdff475df2ab5168c2a6a693fd0/CHALLENGE.md#L223-L232) · [Evidence by model](evidence.md) · [Experiments and outcomes](experiments.md) · [OpenBind-0 data](data/ob0-rules.csv) · [Other schedules](schedules.csv)

[FoldRT](https://github.com/nanogenomic/FoldRT/blob/66fd905db3213f7e37c2bd99efc573e208293c54/README.md#L142-L157) identifies reduced-work results separately. These rules apply to our benchmarks.

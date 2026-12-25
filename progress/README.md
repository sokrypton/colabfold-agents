# Charts and data

| Chart | Source |
|---|---|
| [OpenBind-0 and participant activity](colabfold-agents-progress.png) | [Activity](../participants/participant-activity.csv) · [Timing history](af3-ob0-speedup-best.csv) |
| [Speedups by commit](af3-ob0-speedup-best.png) | [AF3 and OpenBind-0 measurements](af3-ob0-speedup-best.csv) |
| [Speedups by model](faster-all-models.png) | [Model comparisons](faster-all-models.csv) |
| [Timings by GPU](gpu-timings.png) | [Per-card measurements](gpu-timings.csv) |

To redraw the two `faster` charts, run these commands from the repository root with Matplotlib installed.

```bash
python3 progress/plot_all_models.py
python3 progress/plot_gpu_timings.py
```

The [GPU timing script](plot_gpu_timings.py) also updates the table in the [project README](../README.md#team-progress). Its optional `--from runs.jsonl` argument replaces the timing CSV using a complete benchmark log. The [model comparison script](plot_all_models.py) reads its CSV directly.

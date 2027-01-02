# OpenBind-0 sparse attention

![Sparse attention on H100 SXM. The 8-bit curve ends at 3.875× on C428 and the 16-bit curve at 2.746× on C413.](ob0-sparse.png)

Each point shows the geometric mean of seven warm single-chain speedups against [December 8 stock](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560). The series starts at [C344](https://github.com/sokrypton/colabfold-cuda/commit/1b956bb43f9cd270d03e6bbef4970afdf793219a), when the sparse path diverged from dense attention. Both precisions use the [full timing workload](../CHALLENGE.md#h100-targets). These runs exclude token merging.

| Precision | First over the new goal | Latest measurement | Goal |
|---|---|---|---|
| 8-bit | [C405](https://github.com/sokrypton/colabfold-cuda/commit/a1156280ef363130b82650178f63895c0811bbbc) | [C428 · 3.875×](../BENCHMARK.md#8-bit-attention-on-c428) | 3.87× |
| 16-bit | [C356](https://github.com/sokrypton/colabfold-cuda/commit/df8921963588c66c1b719810976a1fbf47a85bc6) | [C413 · 2.746×](../BENCHMARK.md#16-bit-attention-on-c413) | 2.61× |

**These are speed results.** Some versions lost accuracy on complexes. See the [DockQ comparisons](../benchmarks/ob0-sparse-replay/sxm/) and [interchain overlaps](../BENCHMARK.md#interchain-overlaps-in-8-bit-diffusion). Each curve ends at its last measured commit. No speed is inferred for a newer build.

[All three OpenBind-0 curves](openbind0-speedup.png) · [Early measurements](af3-ob0-speedup-best.csv) · [Calls after C370](../benchmarks/ob0-warp-calls.csv) · [Plot source](plot_warp_sparse.py)

# Benchmark data

[Reproduce a score](../BENCHMARK.md#check-the-score) · [See the challenge](../CHALLENGE.md) · [Download all model targets](targets.csv)

The [input checksums](bench7-inputs.sha256) cover four files per length for the seven OpenBind-0 inputs. From a current checkout, use `benchmarks/bench7-inputs.sha256`. Set `BENCH7_CHECKSUMS` to an absolute path if you store it elsewhere.

| Run | Times by length | Individual calls and controls |
|---|---|---|
| H100 SXM, WARP C219 | [Reported sweep](bench7-c219.csv) · [First sweep](bench7-c219-first.csv) | [Reported](bench7-c219-calls.csv) · [First](bench7-c219-first-calls.csv) |
| H100 SXM, earlier WARP runs | [C211](bench7-c211.csv) · [C204](bench7-c204.csv) · [C177](bench7-c177.csv) | [C211 calls](bench7-c211-calls.csv) |
| RTX 5090, WARP C218 | [Sweep](bench7-c218-rtx5090.csv) | [Controls](bench7-c218-rtx5090-controls.csv) |
| L40S, `faster` at `07e183b3` | [Sweep](bench7-faster-07e183b3-l40s.csv) | [Calls](bench7-faster-07e183b3-l40s-calls.csv) |

For checks beyond the seven scored lengths, see the [C232](../lengths/c232/README.md) and [C234](../lengths/c234/README.md) reports.

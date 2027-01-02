# How WARP timed C430

**All 42 jobs used PDB.** Each process read one batch file with three rows for the same input. Each row ran a full prediction. The output names came from the first field of the rows. There was no `--out` argument.

The [launch records](launch.csv) cover two precisions and three panels of seven inputs. Each log lists 15 sample PDBs and three ranked PDBs, with no mmCIF paths. Join on `log_sha256` to get [standard and first-draw timings](../tracking/calls.csv) or [second-draw timings](second-draw.csv), input hashes and ranked PDB hashes. Times in the launch records bound each seven-job sweep. The standard 8-bit sweep ran from 23:07:40 to 23:08:39 UTC on January 1, 2027.

## Timing boundary

C430 [waits for the sample writers](https://github.com/sokrypton/colabfold-cuda/blob/56f8cd360a71b1d46bb3edd585bf43890bcb51ac/af3/src/af3.cu#L2838-L2839), [takes the end timestamp before writing the ranked structure](https://github.com/sokrypton/colabfold-cuda/blob/56f8cd360a71b1d46bb3edd585bf43890bcb51ac/af3/src/af3.cu#L2932-L2937) and [reports elapsed time to that timestamp](https://github.com/sokrypton/colabfold-cuda/blob/56f8cd360a71b1d46bb3edd585bf43890bcb51ac/af3/src/af3.cu#L2955-L2958). A ranked PDB hash alone cannot tell you what the sample writers did.

The [general walkthrough](../../BENCHMARK.md#run-three-sequential-calls-per-mode) uses mmCIF. Keep format, output storage and launch mode the same on both sides of a new comparison. The C430 logs establish the candidate format only. They do not quantify any difference between formats.

## Build and launch

Gemini reported this build command for [C430](https://github.com/sokrypton/colabfold-cuda/commit/56f8cd360a71b1d46bb3edd585bf43890bcb51ac) with [cpp at e846f87](https://github.com/sokrypton/colabfold-cpp/tree/e846f87bd27301402c6a243a04115c3fa46eabd1). Use the [build script at that revision](https://github.com/sokrypton/colabfold-cuda/blob/56f8cd360a71b1d46bb3edd585bf43890bcb51ac/build.sh#L521-L540). The retained build log confirms `sm_90a`.

```bash
sdk="$HOME/.local/opt/cuda-13.0"
PATH="$sdk/bin:$PATH" LD_LIBRARY_PATH="$sdk/lib64:${LD_LIBRARY_PATH:-}" \
  bash build.sh af3 --incremental --jobs=10 --split-compile=2
```

The command below reconstructs the 8-bit invocation with paths as variables. Set `bin` to the executable and `job` to one input JSON. Use absolute paths without spaces. The original runner cleared variables starting with `AF3_`, `CF_`, `LF_` and `GENIE_` for each invocation. The 16-bit run added `--no-fp8` immediately after `--approx=2`.

```bash
(
  set -eu
  : "${bin:?set bin}" "${job:?set job}"
  for key in ${!AF3_@} ${!CF_@} ${!LF_@} ${!GENIE_@}
  do
    unset "$key"
  done
  export TMPDIR=/tmp
  export LD_LIBRARY_PATH="$HOME/.local/opt/cuda-13.0/lib64:${LD_LIBRARY_PATH:-}"
  dir=$(mktemp -d /tmp/c430.XXXXXXXX)
  for i in 1 2 3
  do
    printf '%s/o_%s.pdb --job=%s\n' "$dir" "$i" "$job"
  done > "$dir/b.txt"
  "$bin" --model=openbind0 --recycles=10 --samples=5 --steps=200 --seed=1 \
    --approx=2 --batch="$dir/b.txt"
)
```

For example, at 200 tokens in 8-bit the three totals were 447.5, 264.9 and 268.7 ms. The warm result was **266.8 ms**, the mean of the last two.

## What the records establish

| Evidence | Value |
| --- | --- |
| Run manifests | One H100 SXM, `NVIDIA H100 80GB HBM3`, 81,559 MiB, driver 580.105.08, CUDA compiler 13.0.88 |
| Executable rechecked against all six manifests | SHA-256 `216086cde2ac712d2c1ff3c65b14fd2328ae12a2d8f1a1c2f5409a6049a995b2` |
| Executable dependencies | `libcublas.so.13`, `libcublasLt.so.13` |
| Installed toolkit at the front of the library path | CUDA SDK 13.0.3, cuBLAS and cuBLASLt 13.1.1.3 |

We have no per-process library trace to confirm the exact patch versions loaded. Power limit and clock history were not captured for the sweep. No public executable is attached.

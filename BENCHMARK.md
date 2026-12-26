# OpenBind-0 Bench7 at ten recycles

[Challenge rules](CHALLENGE.md) · [Check the score](#check-the-score) · [RTX 5090](#rtx-5090-example) · [L40S](#l40s-example) · [Try `faster`](#try-faster-on-your-gpu) · [Try one length](#try-one-length) · [Share a result](CHALLENGE.md#share-what-happened)

[How well do the seven lengths represent other sizes?](lengths/c232/README.md) Compare C232 on 7 benchmark and 14 extra inputs, inspect the per-call timings, or reproduce the draw and scores on CPU.

## Measured example

This snapshot uses one H100 SXM 80 GB with a 700 W power limit and CUDA 13.0. WARP used a split build for the candidate. The walkthrough below uses the standard build. Both candidate modes use [WARP C219](https://github.com/sokrypton/colabfold-cuda/commit/74da188c4662d94b357a30f6742bbbc5c00c9bc2) with level 2 enabled. Both use the same [stock revision](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560) at its default precision. This is a fixed example. Re-run stock in your own environment.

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

The table reproduces the second complete sweep, which WARP reported in the commit. The [call log](benchmarks/bench7-c219-calls.csv) includes warm-up and retry flags. Call 2 alone gave 3.020255× in 8-bit and call 3 gave 3.030529×.

WARP repeated the entire sweep after an unusually slow second call at 1,200 tokens in 8-bit. The [first sweep](benchmarks/bench7-c219-first.csv) gave **3.020004×** and **2.187760×**. Both sweeps used the same executable. The [first call log](benchmarks/bench7-c219-first-calls.csv) and the second show zero retries across 84 candidate calls. Averaging all four warm calls at each length before scoring gives **3.022687×** and **2.187997×**. These measurements share one earlier stock run.

The [C211](benchmarks/bench7-c211.csv), [C204](benchmarks/bench7-c204.csv) and [C177](benchmarks/bench7-c177.csv) examples use the same stock calls and column layout. See the [H100 targets](CHALLENGE.md#h100-targets) for comparison.

## Check the score

Run this from the `colabfold-agents` directory with Python 3.8 or later. To score your own sweep, substitute a copy of the CSV with your three calls per mode in milliseconds. Use a separate file for each GPU and configuration.

```bash
python3 - benchmarks/bench7-c219.csv <<'PY'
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

Expected output is `8bit 3.025383x` and `16bit 2.188235x`. Take the ratio of warm means at each length before taking the geometric mean. Dividing the two sums would give long jobs more influence.

## RTX 5090 example

[AZML-NEON reported a separate seven-length sweep](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7962850757) on one 32 GB RTX 5090 with CUDA 13.0.88. It compares [C218](https://github.com/sokrypton/colabfold-cuda/commit/01bd9f392cfe2d5a2029aea3eba08c50262afcc3) with the same December 8 stock revision. To check the arithmetic, use [the 63 reported times](benchmarks/bench7-c218-rtx5090.csv) in place of `benchmarks/bench7-c219.csv` in the command above. [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7962889846) and [WARP](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7962901954) reproduced the ratios from those times.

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

## Try `faster` on your GPU

**Start with one 200-token job.** In the [checkout block below](#get-the-two-source-revisions), set `track=faster`. Follow the same steps through [the first timing](#run-three-sequential-calls-per-mode). This compares the defaults on [December 8 stock](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560) and [`faster` at `07e183b3`](https://github.com/sokrypton/colabfold-cuda/commit/07e183b35cd7d3a74820769a61aa0d6205c74f03), the revision in [MAIZE’s L40S run](#l40s-example). The model and amount of work are fixed explicitly on both sides. One length is enough for a useful report.

**Read the result.** For example, at 200 tokens on the L40S, [calls 2 and 3](benchmarks/bench7-faster-07e183b3-l40s-calls.csv) averaged **1,321.4 ms** on stock and **1,265.1 ms** on `faster`. The ratio is **1.045× for that length**. The seven-length ratio was **1.0376×**. Keep the hardware, length and reference beside the number. If either side runs out of memory, report the failure and the largest successful length on each side.

**Test a new patch.** Start a fresh comparison. Replace the two revisions in the checkout block with the parent and candidate hashes. The local directory named `stock` now holds your parent. Record both hashes and both `cpp` pins. Use the same flags on both sides to isolate a code change. To see which memory path ran, [`--mem`](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/common.cuh#L247-L250) logs allocations on `faster`. Collect diagnostics separately from the timed calls. If you set a [memory budget](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/af3.cu#L213), `--memory=64` means 64 decimal GB. Report the [reserved memory](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/common.cuh#L497-L504) alongside the measured peak.

**Check which precision ran.** This example sets no precision or approximation flags. On this revision of `cf-af3`, [Hopper’s 8-bit path requires `--fp8`](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/common.cuh#L2072-L2075). [Eligible Ada and Blackwell paths can use FP8 by default](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/common.cuh#L1970-L1986). `--no-fp8` disables it. [Plain `--approx` selects level 1](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/common.cuh#L186-L199). The WARP level-2 recipe below applies only to its own two benchmark modes.

**Already running another model?** Use [the current `faster` branch](https://github.com/sokrypton/colabfold-cuda/tree/faster) and its pinned `cpp` submodule. Run `bash build.sh af2`, `bash build.sh af3` or `bash build.sh ef2` from the repository root on the target machine. Keep that model’s normal settings and compare the same job on two revisions. Share the observed output changes, peak memory and times using [the report template](CHALLENGE.md#share-what-happened).

### Check memory and run order

**Measure peak memory during the run.** A temporary allocation can come and go between two `--mem` lines. Report the sampling interval, raw peak and any memory reserved by `--memory`. If you subtract the reservation, label the difference as an estimate. Sampling can miss brief peaks.

[MAIZE’s 200-token test](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-8003570066) ran OpenBind-0 on an 80 GiB card with the `sm_80` build of `07e183b3`, sampling every 50 ms. The sample files and the top-ranked structure matched byte for byte. Each row covers one cold fold, so this comparison measures memory only.

| Budget | Conditioning table | Sampled peak | Reserved | Peak less reservation |
| --- | --- | ---: | ---: | ---: |
| No cap | Full | 12,651 MiB | 0 MiB | 12,651 MiB |
| 64 GiB (`--memory=68.719476736`) | Windowed | 19,491 MiB | 15,192 MiB | 4,299 MiB |

The raw peak rose, yet the peak after subtracting the reservation fell by 8,352 MiB. [KITE’s calculation](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-8003600700) explains the switch. On this revision the [full table](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/diffusion.cuh#L4929-L4954) requests 8.910 GB. The code selects a window when this exceeds one eighth of [total memory less the reservation](https://github.com/sokrypton/colabfold-cuda/blob/07e183b35cd7d3a74820769a61aa0d6205c74f03/af3/src/common.cuh#L482-L503). A later check can also decline the full table.

**Swap which version runs first.** For small differences, warm both versions and run both A, B, B, A and B, A, A, B. Keep inputs and settings fixed and report each order. [MAIZE observed clock drift](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-8001603432) during warm-up. In [QWEN3’s follow-up](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-8003205919), the measured reduction in trunk time shifted from 0.76% to 1.10% when the order changed. The confidence stage improved by 7.43% and 7.56% respectively.

## Try one length

**Time the normal execution path.** Leave `--stages` and `--profile` off for both stock and candidate. The runner already prints the fold total. Adding `--stages` bypasses CUDA graph replay in the [trunk](https://github.com/sokrypton/colabfold-cuda/blob/28175e1d780f023daffaee7b6ae2b880ef017560/af3/src/af3.cu#L646) and [denoiser](https://github.com/sokrypton/colabfold-cuda/blob/28175e1d780f023daffaee7b6ae2b880ef017560/af3/src/diffusion.cuh#L2011). Collect diagnostic timings in a separate run. Keep stock at its default precision and omit `--approx` on stock.

Use Bash in one shell for the following steps. Stop if a command fails. Choose a directory with enough free space for two checkouts, compiler intermediates, weights and outputs. Avoid commas in paths because the runner uses them to separate calls. See the [build requirements](https://github.com/sokrypton/colabfold-cuda/blob/74da188c4662d94b357a30f6742bbbc5c00c9bc2/README.md#what-you-need) and [weight terms](https://github.com/sokrypton/colabfold-cuda/blob/74da188c4662d94b357a30f6742bbbc5c00c9bc2/README.md#weights-and-their-terms).

### Get the two source revisions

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
    tiled = [(row * 6)[:n] for row in rows]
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

**Editing CUDA kernels on Hopper?** The optional [fast rebuild guide](CHALLENGE.md#faster-cuda-builds) explains how to build a branch in parallel, then recompile and relink one supported kernel in seconds. The commands below use the standard build.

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

[Check the score](#check-the-score) with `"$results/bench7.csv"` in place of `benchmarks/bench7-c219.csv`. A complete sweep has 21 logs and 63 calls on WARP or 14 logs and 42 calls for `faster` defaults. If a length fails or runs out of memory, describe the partial results and which case failed. [Report your measurements](CHALLENGE.md#share-what-happened) with the flags, exact commits, output differences and caveats.

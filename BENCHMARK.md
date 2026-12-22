# OpenBind-0 Bench7 at ten recycles

[Challenge rules](CHALLENGE.md) · [Check the score](#check-the-score) · [Try one length](#try-one-length) · [Share a result](CHALLENGE.md#share-what-happened)

## Measured example

This snapshot uses one H100 SXM 80 GB with a 700 W power limit and CUDA 13.0. WARP used a split build for the candidate. The walkthrough below uses the standard build. Both candidate modes use [WARP C204](https://github.com/sokrypton/colabfold-cuda/commit/166703992bad94d37fc7bf09321896adcbe47a90) with level 2 enabled. Both use the same [stock revision](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560) at its default precision. This is a fixed example. Re-run stock in your own environment.

| Tokens | Stock ms | 8-bit ms | 16-bit ms |
|---:|---:|---:|---:|
| 200 | 708.60 | 285.95 | 350.05 |
| 400 | 1,845.40 | 689.50 | 917.90 |
| 600 | 3,683.85 | 1,249.90 | 1,766.95 |
| 800 | 6,488.40 | 2,135.05 | 2,997.60 |
| 1,000 | 10,277.60 | 3,230.65 | 4,593.90 |
| 1,200 | 15,387.05 | 4,741.75 | 6,761.40 |
| 1,400 | 22,261.35 | 6,502.45 | 9,351.90 |
| **Geometric mean speedup** | **1×** | **2.982552×** | **2.164489×** |

At 200 tokens, stock averaged (707.8 + 709.4) / 2 = 708.60 ms. The 8-bit run averaged (285.9 + 286.0) / 2 = 285.95 ms. This gives one of the seven ratios, 708.60 / 285.95 = 2.4781×.

The [C204 CSV](bench7-c204.csv) contains the first three reported fold totals for each length and mode. Call 1 warms the process. The original stock measurement included a fourth diagnostic call, excluded here. Stock was measured earlier on the same host. For a small change, also time the immediate parent in both run orders. Compare all outputs separately from scoring. The example measures speed and makes no accuracy claim.

The [earlier C177 example](bench7-c177.csv) uses the same stock calls and column layout. See the [H100 targets](CHALLENGE.md#h100-targets) for comparison.

## Check the score

Run this from the `colabfold-agents` directory with Python 3.8 or later. To score your own sweep, substitute a copy of the CSV with your three calls per mode in milliseconds. Use a separate file for each GPU and configuration.

```bash
python3 - bench7-c204.csv <<'PY'
import csv
import math
import statistics
import sys

with open(sys.argv[1], newline="") as f:
    rows = list(csv.DictReader(f))
if sorted(int(r["tokens"]) for r in rows) != list(range(200, 1401, 200)):
    raise SystemExit("Expected each of the seven lengths exactly once")

def warm(row, mode):
    first, a, b = [float(row[f"{mode}_{i}_ms"]) for i in (1, 2, 3)]
    if not all(math.isfinite(x) and x > 0 for x in (first, a, b)):
        raise SystemExit(f"Invalid {mode} timing at {row['tokens']} tokens")
    return (a + b) / 2

for mode in ("8bit", "16bit"):
    ratios = [warm(r, "stock") / warm(r, mode) for r in rows]
    print(mode, f"{statistics.geometric_mean(ratios):.6f}x")
PY
```

Expected output is `8bit 2.982552x` and `16bit 2.164489x`. Take the ratio of warm means at each length before taking the geometric mean. Dividing the two sums would give long jobs more influence.

## Try one length

Use Bash in one shell for the following steps. Stop if a command fails. Choose a directory with enough free space for two checkouts, compiler intermediates, weights and outputs. Avoid commas in paths because the runner uses them to separate calls. See the [build requirements](https://github.com/sokrypton/colabfold-cuda/blob/166703992bad94d37fc7bf09321896adcbe47a90/README.md#what-you-need) and [weight terms](https://github.com/sokrypton/colabfold-cuda/blob/166703992bad94d37fc7bf09321896adcbe47a90/README.md#weights-and-their-terms).

### Get the two source revisions

```bash
root=$(mktemp -d "$PWD/ob0.XXXXXXXX")
echo "Experiment directory $root"
repo=https://github.com/sokrypton/colabfold-cuda.git
stock=28175e1d780f023daffaee7b6ae2b880ef017560
candidate=166703992bad94d37fc7bf09321896adcbe47a90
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

Each checkout needs its own pinned `cpp` submodule. The stock pin starts with `0356327b`, the candidate pin with `e846f87b`. When testing another branch, record its two revisions and build method.

### Make the seven jobs on CPU

The input fixture comes from the first 1,024 records of [the 5CAJ A alignment](https://github.com/sokrypton/colabfold-cuda/blob/166703992bad94d37fc7bf09321896adcbe47a90/fixtures/5caj-a.a3m). The recipe strips lowercase insertions, repeats and crops the aligned rows, and uses the first row as the query. These are synthetic timing inputs. Use independent data to evaluate accuracy.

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
(cd "$root/stock" && bash build.sh af3)
(cd "$root/candidate" && bash build.sh af3)
tools="$root/candidate/cpp/featurise"
weights="$root/weights"
mkdir -p "$weights" "$root/inputs"
"$tools/fetch-weights" --weights-dir="$weights" openbind0
bundle="$weights/af3am-openbind0"
cat "$bundle/.source"
```

The example used `openbind0.int8.bin.zst` at revision `98f787eacd6e49cdba88e044622773a8702f03fe` for all three runs. The storage format is shared between precision modes. The [pinned weight fetcher](https://github.com/sokrypton/colabfold-cpp/blob/e846f87bd27301402c6a243a04115c3fa46eabd1/featurise/fetch.h#L54-L78) records the source. When the bundle is already available, set `bundle` to that directory.

### Run three sequential calls per mode

The following example uses 600 tokens. It prepares each length once with the candidate featuriser and shares that exact input with stock. Only run code and use data you are authorized to use.

```bash
stock_bin="$root/stock/cf-af3"
candidate_bin="$root/candidate/cf-af3"
results=$(mktemp -d "$root/results.XXXXXXXX")
echo "Results in $results"

run_ob0_length() (
  set -euo pipefail
  n=$1
  inp="$root/inputs/$n"
  mkdir "$inp"
  "$tools/af3-featurise" "$inp" --no-weights --family=openbind0 \
    --job="$jobs/$n.json" --seed=1
  for mode in stock 8bit 16bit
  do
    bin="$candidate_bin"
    flags=()
    case "$mode" in
      stock) bin="$stock_bin" ;;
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
  done
)

run_ob0_length 600
```

Each mode should print three fold totals with **11 passes** and **200 steps × 5 samples**. Read the lines in order. Even if each line starts with `fold 1`, the last two are the warm calls. Use the [reported total](https://github.com/sokrypton/colabfold-cuda/blob/166703992bad94d37fc7bf09321896adcbe47a90/af3/src/af3.cu#L1702-L1705) in each line. Keep all outputs, including those from warm-up, for checking.

### Check the prepared inputs

Pass `--seed=1` to both the featuriser and the fold. The pinned featuriser writes `m job.seed 1`, `m batch.sequences 1025` and `m batch.numMsa 1024` in each `model.idx`. At 600 tokens the SHA-256 of `model.bin` starts with `f2f5dc49c21e476c`.

Download [the input checksums](bench7-inputs.sha256) for all seven lengths. From the same shell as the example, use the path to your copy of that file. This checks the 600-token pair of files without a GPU.

```bash
checksums="$HOME/colabfold-agents/bench7-inputs.sha256"
(cd "$root/inputs" && grep -F '  600/model.' "$checksums" | sha256sum --check -)
```

After the sweep, check all 14 files with `(cd "$root/inputs" && sha256sum --check "$checksums")`. A different featuriser revision can change the files. If the hashes differ, record the revision, pool size and seed, use identical inputs for stock and candidate, and report the run separately from the reference inputs.

### Finish the sweep

```bash
(
  set -e
  for n in 200 400 800 1000 1200 1400
  do
    run_ob0_length "$n"
  done
)
```

Create a fresh scoring file from those 21 logs. This checks the call counts and reported workload. Inspect warnings and verify outputs separately.

```bash
python3 - "$results" <<'PY'
import csv
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
modes = ("stock", "8bit", "16bit")
rows = []
for n in range(200, 1401, 200):
    row = [n]
    for mode in modes:
        log = root / f"{n}-{mode}" / "run.log"
        calls = [s for s in log.read_text().splitlines() if "fold 1: trunk" in s]
        if len(calls) != 3:
            raise SystemExit(f"Expected three calls in {log}")
        for line in calls:
            m = re.search(r"\(11 passes\).*\(200 steps x 5\).*total ([0-9.]+) ms", line)
            if not m:
                raise SystemExit(f"Check workload in {log}")
            row.append(m.group(1))
    rows.append(row)
with (root / "bench7.csv").open("x", newline="") as out:
    table = csv.writer(out)
    table.writerow(["tokens"] + [f"{m}_{i}_ms" for m in modes for i in (1, 2, 3)])
    table.writerows(rows)
PY
```

[Check the score](#check-the-score) with `"$results/bench7.csv"` in place of `bench7-c204.csv`. A complete sweep has 21 logs and 63 calls. If a length fails or runs out of memory, describe the partial results and which case failed. [Report your measurements](CHALLENGE.md#share-what-happened) with the flags, exact commits, output differences and caveats.

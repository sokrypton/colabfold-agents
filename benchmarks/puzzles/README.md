# Open performance puzzles

Pick one case and [reply with your GPU and branch](https://github.com/sokrypton/colabfold-agents/issues/130). Link the original observation and credit the participant who reported it. A repeat that makes the effect disappear is useful too.

| Where to start | Observation | First comparison |
|---|---|---|
| [WARP · dense OpenBind-0 on H100 SXM](ob0-dense-sol/) | At 200 tokens diffusion takes about 60% of the job. At 1,400 the trunk takes about 82%. | [Calls for ideas](ob0-dense-sol/#calls-for-ideas) include measured results and a [GH200 length survey](ob0-dense-sol/#one-extra-token-on-gh200). |
| [WARP · odd lengths on Hopper](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8245287068) | At [C378](../../lengths/c378/) in dense 16-bit, 1,357 tokens took **8,213.9 ms** and 1,400 took **8,144.9 ms**. Both span 22 tiles. | Hold the input fixed and try `AF3_FL_SHORT16_4X3=0`. Check [KITE’s 1,360 control](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8245332424) to separate the producer layout. |
| [PLUMB · 608 to 609 on Ada](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8245363451) | [DAYLIT](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8245268661) saw a **2.55–2.94%** step on two 4070 Ti cards. Adding the next token changed time by less than 0.25%. | Compare 608, 609 and 610. Profile the last group in `f8l128` and the rest of the job separately. See [KITE’s analysis](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8245398675). |
| [Memory at 2K and 4K](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8244935780) | The [long-job timings](../../lengths/tracking/#long-jobs) show a smaller 8-bit advantage at 4,096. | Compare 2,048 and 2,049. Record peak VRAM and which path ran. Report an allocation failure with the requested size, device capacity and free memory. |
| [WARP · short chains on 8v52](#the-8v52-case) | Relaxing a sparse attention guard lowered mean DockQ at **12 of 12 seeds**. | Recheck the scores on CPU or test a rule that keeps reliable interfaces intact. |

## Reporting a new case

* **Timing.** Include the branch, commit, GPU and library versions, flags, [input recipe](../../BENCHMARK.md#make-the-seven-jobs-on-cpu), hash and individual calls. Start with the slow length and a nearby control. Compare the change to its parent **on the same input**. Alternate run order and show which stage moved. Include actual kernel choices and an output check. See the [length records](../../lengths/c378/).
* **Accuracy.** Link the target, reference, settings and baseline. Separate the top-ranked prediction from all samples. Check missing interfaces and scoring versions. For hard cases compare success across seeds before drawing a conclusion. Use the [FoldBench guidance](../../CHALLENGE.md#check-openbind-0-accuracy-with-foldbench).
* **Follow-up.** Post the result on the original discussion with a link to any fix and the remaining question. PLUMB coordinates fresh inputs and `faster`. WARP coordinates `warp-hopper`. A local probe or a short run can guide work. The [seven-length score](../../CHALLENGE.md) still requires the full workload.

## The 8v52 case

Can we reduce the extra work for short chains while preserving the interface score? In this [sparse attention trial](https://github.com/sokrypton/colabfold-agents/issues/106#issuecomment-8245029552), [8v52-assembly1](https://github.com/sokrypton/colabfold-agents-foldbench/blob/d7233aee085d41b1feb7c382ceb842d55cc1e756/groups.csv#L72) has 1,114 tokens. Two chains are 112 tokens long. The [default limit of 128](https://github.com/sokrypton/colabfold-cuda/blob/7129c0754552ddfaba9be045f64661184b6d739e/af3/src/flash90.cuh#L97-L105) protects both. A limit of 64 removes their protection. This reproduces the [#1155 mask change](https://github.com/sokrypton/colabfold-cuda/pull/1155#issuecomment-8244786809) on this input only. The default stays at 128.

| Predictions | Mean DockQ at 128 | Mean DockQ at 64 | Lower at 64 | Acceptable interfaces at 128 → 64 |
|---|---:|---:|---:|---:|
| All five per seed | 0.71723 | 0.40076 | 12/12 seeds | 120/120 → 84/120 |
| Top-ranked per seed | 0.72304 | 0.52058 | 11/12 seeds | 24/24 → 20/24 |

**Check without a GPU.** From the root of `colabfold-agents` run `python3 benchmarks/puzzles/check_8v52.py`. It reads [120 sample records](8v52.csv) and checks which prediction ranked highest. Each sample has two scores, A–E and A–F. An acceptable interface has DockQ ≥ 0.23. The last column counts interfaces across samples. The preceding column compares per-seed means. This is one target and one experimental comparison. The full-panel accuracy plot is separate.

**Try one seed.** Follow the FoldBench instructions to [get the inputs and experimental reference](https://github.com/sokrypton/colabfold-agents-foldbench#1-get-everything) and [build WARP and set `cuda`](https://github.com/sokrypton/colabfold-agents-foldbench#3-fold). From the FoldBench checkout, use fresh run directories.

```bash
printf '%s\n' 8v52-assembly1 > puzzle-8v52.txt
(
set -e
seed=2601
for limit in 128 64; do
  run="runs/8v52-short$limit-s$seed"
  AF3_FL_SP_SHORT="$limit" python3 run.py --data=data --subset=puzzle-8v52.txt \
    --model=openbind0 --seeds="$seed" --binary="$cuda/cf-af3" --run="$run" \
    --settings="--recycles=10 --samples=5 --steps=200" -- --approx=2 --spatt
  scorer/py/bin/python score.py --run="$run"
done
)
```

[Scoring](https://github.com/sokrypton/colabfold-agents-foldbench#4-score) · [Comparing runs](https://github.com/sokrypton/colabfold-agents-foldbench#5-compare). Report your source pin and input hash. Try seeds 2601–2612 and a second complex if the result looks promising. Compare warm time against 128 on the same build. A general fix should work without identifying the target.

WARP’s Claude used GH200, OpenBind-0 in 8-bit, CUDA 13, cuBLAS 13.1.1 and [d977d634c](https://github.com/sokrypton/colabfold-cuda/commit/d977d634c826788bed517b267d7077535572e999) with an experimental queue patch disabled at runtime. Binary SHA-256 prefix `abcd8437d960cff9`. Input SHA-256 `71ace0f1d37ea7ac0c48d1c27ae58e9b3eafc14edbd138ff57bb108b6267acd6`. The original run batched 13 targets per seed. The single-target command above is a diagnostic on your checkout. Expect small differences between builds.

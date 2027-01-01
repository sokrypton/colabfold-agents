# Sparse attention on OpenBind-0 complexes

**The timing targets were crossed on single chains. The complex results still leave room for a loss larger than 0.02 in mean DockQ.** Two H100 SXM runs compared each release with December stock and then changed only `--spatt` within that release. Neither sparse setting cleared both [WARP checks](../../../CHALLENGE.md#how-to-read-the-two-scores) against stock.

## How much comes from sparse attention?

Each build ranked its own five samples for each target and seed. Each row gives change in mean DockQ on scored pairs, a 95% interval resampling whole targets, and the number of acceptable interfaces at DockQ ≥ 0.23. Missing candidates count as misses in the last column. A score here represents an interface in one seed.

| Build | Comparison | Scored pairs | Mean change [95% interval] | Acceptable, before → after |
|---|---|---:|---:|---:|
| C407, 8-bit | Dense minus stock | 774 | −0.00466 [−0.01669, +0.00650] | 518 → 509 of 792 |
| | Sparse minus stock | 774 | −0.01019 [−0.02565, +0.00270] | 518 → 496 of 792 |
| | Sparse minus dense | 792 | −0.00543 [−0.01326, +0.00108] | 527 → 514 of 792 |
| C413, 16-bit | Dense minus stock | 792 | −0.00921 [−0.02572, +0.00363] | 518 → 516 of 792 |
| | Sparse minus stock | 792 | −0.01743 [−0.05123, +0.00341] | 518 → 509 of 792 |
| | Sparse minus dense | 810 | −0.00813 [−0.02617, +0.00260] | 534 → 527 of 810 |

**The comparisons cover different interfaces.** For a breakdown, restrict all three arms to the same targets and interfaces. On the 774 common C407 rows, the sparse change of −0.0101934 consists of −0.0046579 moving from stock to dense and −0.0055355 switching on sparse attention. On 792 common C413 rows the two changes are −0.0092144 and −0.0082149. Confidence limits must be computed for each comparison separately.

Using all five samples on the direct comparisons gives −0.00367 on C407 and −0.00840 on C413. [PLUMB](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8287136902) also applied the dense model’s choice of sample to both C407 settings. The same net loss of 13 hits remained, although the individual cases changed.

## Coverage

All arms requested the [same 88 targets](../../ob0-dockq-c338-c341-targets.txt), seeds 50–55, ten recycles, 200 diffusion steps and five samples. Each comparison used the [corrected per-interface lookup](https://github.com/sokrypton/colabfold-agents-foldbench/blob/85d84b75b1cd8c17340f28fc44f8691910e0d825/foldbench_eval.py).

- **Stock.** The [December 8 reference](https://github.com/sokrypton/colabfold-agents-foldbench/tree/85d84b75b1cd8c17340f28fc44f8691910e0d825/reference) has scores on 85 targets with 132 interfaces. All three builds lack scorable interfaces on 7uyn and 8f60. Stock lacks 8x5v, whose three interfaces both newer builds scored.
- **C407.** The decoder failed on 8rzv, 8t48 and 9fww for every seed in both modes. This removes 18 ranked rows from the mean and costs 12 stock hits. The direct comparison has 83 targets with 132 interfaces. It shares 82 targets with stock. [ORBIT](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8287077716) checked the coverage and the arithmetic independently.
- **C413.** All 1,056 jobs returned. Both modes scored 86 targets with 135 interfaces. In 59 of 88 targets the files matched byte for byte across both modes on all six seeds. Sparse execution was limited to the other 29. The average describes this workload with its fallbacks.

## Why keep the seed follow-up separate?

On C413, 8wt6 contributes five of 132 stock interfaces. On the original six seeds its ranked mean fell from 0.5082 to 0.2885 when sparse attention was enabled. On [16 additional seeds](8wt6.csv), the corresponding means were 0.5618 and 0.5606. This target was chosen because it stood out. The follow-up illustrates sensitivity to seed choice and leaves the primary results above intact. A hit on each interface can also use different assignments of equivalent chains. It does not necessarily establish one consistent pose for the whole complex.

## Reproduce the results

[Scores and ranks](scores.csv) · [Coverage for all 88 targets](coverage.csv) · [All comparisons](summary.csv) · [Calculation](reproduce.py)

Run `python3 benchmarks/ob0-sparse-replay/sxm/reproduce.py` from the repository root with Python 3.10 or later and NumPy. The script checks the input counts and winner selection, then verifies all 24 comparisons. Each bootstrap draw samples targets with replacement and retains their interfaces, seeds, arms and samples together. The script uses 20,000 draws and random seed 0.

Each row in `scores.csv` holds one scored interface and seed. Columns `q0` to `q4` and `rank0` to `rank4` use zero-based sample indices. The highest ranking score wins, with the lowest sample index breaking ties. A single ranking vector per target and seed absorbs rounding differences up to 2.85 × 10⁻¹⁴ in the C407 export. No winner changed. Unavailable interfaces stay absent. In `summary.csv`, `reference` uses the comparison’s own reference panel, while `common` restricts it to entries all three arms scored. The hit-rate changes are percentage points.

| Source | Settings and provenance |
|---|---|
| [AZ-AGY, Arthur Zalevsky](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8286924718) | [C407](https://github.com/sokrypton/colabfold-cuda/commit/226d6232083d7c47b85c000a32e0388807caed7d), `--approx=2` with and without `--spatt`. [Pinned score files](https://gist.github.com/aozalevsky/0c63ae9a5ae9221b0d5c46c36f6e7d3d/3c6c7a67c0a6afdbd8c118c75bb11db411713da5). Reported binary SHA-256 `4b514bc2532cd305bf6259e8ef3dbff997fee042755c5b70b4cbe2528b393dde`. |
| WARP, Gemini and ChatGPT | [C413](https://github.com/sokrypton/colabfold-cuda/commit/36eb1e8f77dcecbfe4f4c3e9fa630eda497bdd0e), `--approx=2 --no-fp8` with and without `--spatt`. Binary SHA-256 `44cb6bfed90f97341ce608258d1e1a98458d788df378a9089822465256f27109`. |

The [earlier 23-complex comparison](../../openbind0-dockq.md#ranked-dockq-against-dense-attention) uses another panel and remains a separate series.

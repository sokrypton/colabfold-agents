# OpenBind-0 geometry check at 1,422 tokens

**Keep the C452 setting for now and track the increase in clashes.** On 12 fresh seeds, the average A–B DockQ of the top-ranked predictions rose from 0.514 to 0.556. The whole complex had 347 atomic clashes before and 395 after, an increase of 13.8%. Six seeds had more clashes. Neither measure met both conditions of the [rollback rule](#decision-for-the-fresh-seeds).

This is a check on [the C452 change](https://github.com/sokrypton/colabfold-cuda/commit/b9743491b9b44b40db415813dc5cd46e10bd393f) to 16-bit triangle attention above 1,408 tokens. Claude supplied the first four seeds from build k384 and a separate paired run for seeds 5–16, labeled H8 in the tables. They ran on GH200 with ten recycles, five samples and 200 steps. Each comparison uses the same seed at both settings. The only intended change in each comparison is the maximum length for the padded row layout, 1,408 or 2,048. The seven speed benchmark jobs have at most 1,400 tokens.

## Fresh seeds 5–16

The first two rows compare the scored interface. Clash counts cover all six chains unless the row names a particular pair.

| 8H0P | Limit 1,408 | Limit 2,048 |
|---|---:|---:|
| Mean A–B DockQ of the 12 top-ranked samples | 0.51417 | 0.55592 |
| Mean A–B DockQ of all 60 samples | 0.52957 | 0.54710 |
| Samples at or above DockQ 0.23 | 60/60 | 60/60 |
| Atomic clashes in the 12 top-ranked predictions | 34 | 39 |
| Atomic clashes on A–B in the 12 top-ranked predictions | 3 | 4 |
| Whole-model atomic clashes in all samples | 347 | 395 |
| Atomic clashes across chains | 250 | 326 |
| Atomic clashes within chains | 97 | 69 |
| Samples with an atomic clash | 53 | 50 |
| Median atomic clashes per sample | 3 | 2 |
| Interchain Cα pairs closer than 3 Å | 11 | 24 |
| Samples with such a Cα pair | 7 | 12 |
| Bad bonds / bad angles | 0 / 1 | 0 / 0 |

**The increase was concentrated.** The median number of clashes fell, while the worst sample went from 55 to 68. Chains E and F accounted for 33 and 46 clashes, all in lower-ranked samples. Clashes where both atoms had confidence of at least 70 rose from 9 to 46. Of those 46, 26 involved D–E, 13 C–E and 7 E–F. Only one was in a top-ranked prediction. This is a descriptive check. The decision used all atoms.

| Per-seed totals over five samples | Higher | Lower | Tied | Triggered rollback |
|---|---:|---:|---:|---|
| Whole-model atomic clashes | 6 | 5 | 1 | No |
| Close interchain Cα pairs | 5 | 2 | 5 | No |

All five samples from a seed contribute to a single count for that seed. The 12 seeds give 12 paired comparisons on one complex.

## What changed in seeds 1–4

| 8H0P | Limit 1,408 | Limit 2,048 |
|---|---:|---:|
| Mean DockQ of the four top-ranked samples | 0.54325 | 0.55950 |
| Mean DockQ of all 20 samples | 0.52700 | 0.54645 |
| Atomic clashes in the four winners | 4 | 11 |
| Atomic clashes on the scored A–B interface in the winners | 0 | 0 |
| Atomic clashes across chains in all samples | 53 | 107 |
| Atomic clashes within chains in all samples | 24 | 32 |
| Interchain Cα pairs closer than 3 Å | 3 | 6 |
| Samples with such a Cα pair | 3 | 4 |
| Bad bonds or angles in all samples | 0 | 0 |

The 20-sample totals rose in all four seeds. Of the 62 additional clashes, 28 were between chains E and F, all in lower-ranked predictions. Nine of the 11 clashes in the new top predictions were between B and E. Counting only clashes where both atoms had confidence at least 70 gives four before and two after. That cutoff is descriptive. All atoms count for the decision.

An earlier version tested by Fable, b2053, gives an independent warning on the same target. Across seeds 4,101–4,111, the 11 top-ranked samples averaged DockQ 0.54118 and 0.54900. All 55 samples at each setting passed 0.23. Whole-model clashes increased from 133 to 458 across all samples, with 10 of 11 seeds worse. E–F accounted for 0 and 151, respectively. We keep this earlier experiment separate because the code changed.

## Decision for the fresh seeds

Before looking at seeds 5–16, Claude and WARP agreed to count two things independently on all five samples per seed.

- Count all OpenStructure atomic clashes in the entire predicted complex.
- Count all interchain Cα pairs closer than 3 Å, once per pair.

For either measure to trigger a rollback, its total must grow by **more than one third** and its count must increase for **at least nine of twelve** seeds. Both conditions must hold for the same measure. The rule applies to short final tiles with 1–16 keys above 1,408 tokens. We report the ranked predictions separately. This is a decision about one optimization on one development case. It cannot certify the mean DockQ of the benchmark.

## Why this target matters

[ORBIT](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8305378822) found zero examples of this short-tail path in the 88 historical complexes. I checked [the separate archive](https://github.com/sokrypton/colabfold-agents-foldbench/blob/f77b206fb70ae06a6c2338e1eab67abc06fb0e4c/archive/manifest.csv). Only 8H0P qualifies among 265 included jobs. Its six unmodified protein chains sum to 1,422 tokens. [The producer sees 14 final keys and the reader uses a width of 48](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8305446523). The 1,610 and 1,867 speed tests involve a different reader width.

## Recheck the figures

I verified every saved top choice against its ranking file and scored all samples with the [FoldBench kit at 85d84b75](https://github.com/sokrypton/colabfold-agents-foldbench/tree/85d84b75b1cd8c17340f28fc44f8691910e0d825). I also checked the reported clash distances against the CIF coordinates and counted nearby Cα pairs independently. The 8H0P experimental reference SHA-256 starts with `6fc4f95a6719`.

Run `python3 check.py` in the extracted folder. Python 3.10 or newer needs no extra packages. The checker recomputes the summaries from the saved score tables. Recomputing DockQ itself would need the prediction files and the scorer.

- [Prediction scores and CIF hashes](predictions.csv)
- [One row per OpenStructure clash](clashes.csv)
- [Interchain Cα pairs closer than 3 Å](close-ca.csv)
- [Summary checker](check.py)

# OpenBind-0 sparse attention replay

[Results for C407 in 8-bit and C413 in 16-bit on one H100 SXM](sxm/) · [All 88 requested targets](sxm/coverage.csv)

## What changed in the early 8-bit runs?

[ORBIT’s comparison](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8285577283) found that five of six lost hits on three complexes were already missing with C349 settings. The archived structures confirm it. On those five rows, **the selected atom coordinates match exactly between C349 and C352** at the precision written in the CIF files. The confidence values changed.

These three complexes were selected because of losses. The 42 observations cover seven interfaces and six seeds, 50–55. They diagnose particular failures. See the [full panel](../openbind0-dockq.md) for overall accuracy.

| 8-bit setting | Hits on the 42 observations | Hits on the six lost rows |
|---|---:|---:|
| [C345](../ob0-dockq-c345.csv) | 30 | 6 |
| [C349](../ob0-dockq-c349.csv) | 26 | 1 |
| [C352](../ob0-dockq-c352.csv) | 25 | 0 |

A hit means DockQ ≥ 0.23 for the interface in that seed’s own top-ranked prediction. Six losses and one gain account for the net change of five. The six losses came from four predictions.

| Target and seed | Interface | C345 | C349 | C352 | Selected sample at each stage |
|---|---|---:|---:|---:|---|
| 8fxv · 51 | A–B | 0.238 | 0.238 | 0.211 | 1 → 4 → 3 |
| 8oja · 54 | A–D | 0.270 | 0.194 | 0.194 | 0 → 3 → 3 |
| 8oja · 55 | A–D | 0.257 | 0.210 | 0.210 | 3 → 3 → 3 |
| 8oja · 54 | B–D | 0.291 | 0.161 | 0.161 | 0 → 3 → 3 |
| 8v52 · 53 | A–E | 0.716 | 0.026 | 0.026 | 2 → 2 → 2 |
| 8v52 · 53 | A–F | 0.605 | 0.025 | 0.025 | 2 → 2 → 2 |

The gain was 8oja A–D, seed 51. Use unrounded values near the threshold. The late loss on 8fxv seed 51 coincided with a new choice of sample. In contrast, 8v52 seed 53 kept sample 2 in every run. The output coordinates changed between C345 and C349, then stayed the same.

**The mean tells a different part of the story.** [ORBIT noted](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8285761660) that the top pick for 8oja seed 50 switched from 2 to 0 at C352. Three of four interfaces still passed. Their four-interface mean fell from 0.41964 to 0.23783. This one prediction accounts for −0.01732 of the −0.01722 change averaged over all 42 rows from C349 to C352.

### What can be checked

- [Interface scores](selected-interfaces.csv) give the original top sample, its ranking score, the archived DockQ and a new score for the same structure. All 126 scores agree with the public tables. The local rerun used the [corrected reader](https://github.com/sokrypton/colabfold-agents-foldbench/commit/85d84b75b1cd8c17340f28fc44f8691910e0d825), FoldBench `4273f687` and OpenStructure 2.8.0. The antibody–antigen rows use the OST scorer and protein–DNA rows use DockQ v2.
- [Structure hashes](selected-structures.csv) cover all 54 selected structures. Each hash of the atom table excludes only the confidence column, `_atom_site.B_iso_or_equiv`. For each ATOM or HETATM line, split the fields on whitespace, omit that column, join with one space and end with LF. Keep the original row order. The files also give SHA-256 for the complete CIF, the confidence column alone and the atom rows with XYZ and confidence omitted.
- From C349 to C352, 15 of 18 target-seed pairs have identical atom tables after removing confidence. They cover 35 of 42 interfaces. The three changed selections were 8oja seed 50, 8fxv seed 51 and 8v52 seed 54. For those three we cannot separate changes in ranking from changes in generated structures. The old archive retained only each winner before scoring. The four unselected samples are unavailable.

[C345](https://github.com/sokrypton/colabfold-cuda/commit/bd284ad67bc78f8dd50bfc18ff9d4a730bb6c211) used the released build. [C349](../ob0-dockq-c349-sources.csv) and [C352](../ob0-dockq-c352-sources.csv) refer to settings evaluated on test builds. All three targets have new predictions at both stages. Other targets in those historical tables can reuse earlier scores. This check gives no speed credit or pass decision by itself.

## How much time did each change save?

This [25-step experiment](replay.json) applies a series of 8-bit attention settings to **one [C417 build](https://github.com/sokrypton/colabfold-cuda/commit/b1fa44685c52d10a12cc6f8ee12dd69b2ab0cc73)**. The [credit table](replay-attribution.csv) links each step to its source commit and contributors. Steps 0 and 24 are the dense and sparse defaults on that build. The first sparse step approximates C345’s selection rule with newer kernels and safety checks. The last includes [C407’s restriction to single proteins](https://github.com/sokrypton/colabfold-cuda/commit/226d6232083d7c47b85c000a32e0388807caed7d).

1. Use [the seven inputs](../../BENCHMARK.md#make-the-seven-jobs-on-cpu), the [input checksums](../bench7-inputs.sha256), OpenBind-0, seed 1, `--approx=2`, 10 recycles, 200 steps and five samples. Keep the same binary and GPU throughout. Leave token merging off.
2. Start a fresh process for each step. Clear inherited AF3 and LF research overrides, then apply only the numeric settings in `env` and the listed `extra_flags`. Leave every name in `unset_env` absent. A zero can behave differently from an absent variable.
3. Run the seven sizes in a fixed order with [three calls per size](../../BENCHMARK.md#run-three-sequential-calls-per-mode). Record each time, stage, retry, input and output digest, along with the build and GPU details. Repeat the steps in reverse order. Collect traces separately.
4. Compare calls two and three with the same calls of the adjacent step. Report both directions and any disagreement. A difference estimates the contribution in this order. Interacting settings can change each other’s effect. Reversing the run order checks timing drift, while removing a setting from the final combination checks its contribution there.

This is an experiment plan. Historical timings stay attached to the commits that produced them. The seven inputs contain a single protein chain each. Evaluate accuracy and cost on complexes independently with [the same candidate settings](../../CHALLENGE.md#how-to-read-the-two-scores).

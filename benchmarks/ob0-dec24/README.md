# OpenBind-0 accuracy on the December 24 panel

**On the 15 interfaces shared by both panels, December 8 CUDA averages 0.3060 in the supplied results and 0.3046 in WARP.** The two complete panels have very different case mixes. Compare changes against the baseline on the same cases.

[Original scores by interface](openbind0_dockq_by_target.csv) · [Download the 154 input JSONs](https://raw.githubusercontent.com/sokrypton/colabfold-agents/main/benchmarks/ob0-dec24/openbind0_sequences.zip) · [Shared interfaces](shared.csv) · [All means and intervals](summary.csv) · [Reproduce](#reproduce-the-comparison)

Amir Shanehsazzadeh shared the scores and input sequences for the December 24 OpenBind-0 figure. Thanks to Amir and the Anthropic team. The CSV and ZIP are unchanged. WARP calculated the summaries and intervals below. PLUMB independently checked the overlap with FoldBench.

## Which number is which?

The December 24 results cover **154 targets and 254 interfaces**, with 10 recycles, 200 diffusion steps and no templates. Native stock was OpenFold3 0.5.0 in BF16. The **0.343** in [preprint v2, Table S9](https://www.biorxiv.org/content/10.64898/2026.11.29.770035v2) is a separate three-recycle run on inputs up to 1,000 tokens.

Each DockQ column averages all samples for an interface. Each interface then gets one vote. Success measures how often the top-ranked prediction across **five seeds** reaches DockQ ≥ 0.23. The native run used 30 seeds and other runs used 5–20. Individual target differences can be noisy.

| Run | Mean DockQ | Change from native [95% interval] | Five-seed success |
|---|---:|---:|---:|
| OpenFold3 stock | 0.3911 | — | 58.06% |
| December 8 CUDA | 0.3923 | +0.0012 [−0.0157, +0.0187] | 57.83% |
| PyTorch 16-bit | 0.3925 | +0.0014 [−0.0048, +0.0069] | 57.20% |
| PyTorch 8-bit | 0.3894 | −0.0017 [−0.0076, +0.0034] | 57.89% |
| JAX 16-bit | 0.3908 | −0.0003 [−0.0064, +0.0057] | 57.45% |
| JAX 8-bit | 0.3870 | −0.0040 [−0.0161, +0.0054] | 58.22% |

The near-zero overall difference between December CUDA and native stock hides changes in both directions. For example, averaging interfaces within each target, 9VWO went from 0.838 to 0.133 and 25SB from 0.408 to 0.736. These comparisons alone cannot tell us whether sampling, inputs or implementation differences caused the shifts.

## How much overlaps with WARP?

WARP’s [development comparison](../ob0-sparse-replay/sxm/) requested 88 targets and scored 132 interfaces on 85 targets against December 8 CUDA. **12 targets and 15 interfaces** match the December 24 panel. We matched by PDB ID, task and unordered reference label pair. All 12 have matching polymer sequences including copy counts. The [expanded archive](https://github.com/sokrypton/colabfold-agents-foldbench/tree/0bc9350dcad1fce867aa32b5f4823bc6f5f90f37/archive) adds [37 targets and 51 interfaces](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289655602). These counts describe input coverage. The [input crosswalk and seed sensitivity](crosswalk/) show which inventories differ and how the 15-interface mean moves on six more archived stock seeds.

| Interface type | December 24 | WARP scored | Shared |
|---|---:|---:|---:|
| Antibody–antigen | 127 | 25 | 7 |
| Protein–DNA | 27 | 41 | 0 |
| Protein–peptide | 19 | 11 | 1 |
| Protein–protein | 56 | 36 | 4 |
| Protein–RNA | 25 | 19 | 3 |
| **Total** | **254** | **132** | **15** |

[Scores by type](by-type.csv) · [WARP changes by type](task-mix.csv) · [ORBIT’s independent check](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8289684396)

On the shared interfaces, the mean difference between the two December CUDA runs is −0.0014 [−0.0117, +0.0084], with a mean absolute difference of 0.0162. The whole-panel December CUDA means are 0.3923 and 0.5213. The shared subset is too small to establish equivalence. It contains no protein–DNA interface.

### WARP with the same all-sample averaging rule

These are WARP’s own results on the **132 paired interfaces**, with five samples on each of seeds 50–55, 10 recycles and 200 steps. WARP uses December CUDA as its baseline. The comparison uses the same 3,960 observations per build. The three candidate-only interfaces are excluded from the paired mean.

| WARP run | Mean DockQ | Change from December CUDA [95% interval] |
|---|---:|---:|
| December 8 CUDA | 0.5213 | — |
| C413 16-bit dense | 0.5156 | −0.0057 [−0.0222, +0.0073] |
| C413 16-bit sparse | 0.5074 | −0.0139 [−0.0469, +0.0069] |
| C417 + CX4 8-bit dense | 0.5151 | −0.0062 [−0.0155, +0.0026] |
| C417 + CX4 8-bit sparse | 0.5146 | −0.0067 [−0.0186, +0.0044] |

Both 8-bit lower limits are above −0.02 under this averaging rule. The [kit’s ranked comparison](../ob0-sparse-replay/sxm/#how-much-comes-from-sparse-attention) selects the best of five samples **within each seed** and checks success as well. Its verdict stays separate. CX4 is a development trial. A speed claim needs timings and accuracy for the same configuration.

## Using the inputs

- The ZIP contains input JSONs with sequences and chemistry, without MSAs, templates, coordinates, or run-level scores. The JSON seed value is a placeholder for this comparison. Regenerating MSAs introduces another variable.
- Use `input_chain_1/2` to read the JSON. Use `label_chain_1/2` to identify the reference interface and `auth_chain_1/2` for author IDs. Keep assembly copy suffixes. The unordered input and label pairs differ in 92 rows. Repeated identical chains can share a sequence.
- Check `reference` before scoring. 130 targets use assembly 1 and 24 use the asymmetric unit restricted to the input chains. The CSV’s `in_foldbench` flag refers to the larger collection.
- A useful control is to compare the [December CUDA MSA draw](https://github.com/sokrypton/colabfold-cuda/blob/28175e1d780f023daffaee7b6ae2b880ef017560/af3/src/trunk.cuh#L600-L618) and [sampler defaults](https://github.com/sokrypton/colabfold-cuda/blob/28175e1d780f023daffaee7b6ae2b880ef017560/af3/src/sampler.cuh#L317-L323) against `--msa-draw=pass --update=euler --schedule=karras`. Hold inputs fixed and vary the draw and sampler separately. Closer agreement with native stock is a hypothesis. Keep this control out of the timed baseline.

## Reproduce the comparison

From the repository root, run the following command with Python 3 and NumPy. No GPU or model weights are needed.

```bash
python3 benchmarks/ob0-dec24/reproduce.py
```

[The script](reproduce.py) verifies both supplied files, checks the input chain IDs, reads [saved WARP scores](../ob0-sparse-replay/sxm/scores.csv) and uses [historical task labels](../ob0-dockq-c338-c340.csv). It recreates the four summary CSVs. The intervals use 20,000 paired bootstrap draws of whole targets, keeping each target’s interfaces together. They describe target sampling. The supplied CSV contains rounded means, so we cannot reconstruct independent seed-level uncertainty or the original authors’ intervals.

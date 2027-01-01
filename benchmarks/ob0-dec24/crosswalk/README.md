# Which December 24 comparisons share an input?

All 12 targets shared with the original panel and all 37 shared with the expanded archive have matching ordered polymer sequences, including copies. **Only 5 of the 12 and 17 of the 37 also have the same inventory of nonpolymers.** Neither count establishes identical model inputs. The [supplied files](../) omit the original alignments.

## Which rows match?

Match assembly 1, task and unordered reference label pair. Preserve copy suffixes such as `A-2`. Use input chain IDs only to look up entities in a job. The parent comparison covers the first row. The archive adds the other 51 interfaces. Keep both panels and the predeclared archive groups separate.

| Group | Targets | Interfaces | Antibody–antigen | Protein–protein | Protein–peptide | Protein–RNA |
|---|---:|---:|---:|---:|---:|---:|
| Original panel | 12 | 15 | 7 | 4 | 1 | 3 |
| Archive, included | 37 | 51 | 39 | 11 | 1 | 0 |
| ↳ dev6 | 0 | 0 | 0 | 0 | 0 | 0 |
| ↳ dev15 | 4 | 7 | 6 | 1 | 0 | 0 |
| ↳ broad | 23 | 28 | 17 | 10 | 1 | 0 |
| ↳ stress | 10 | 16 | 16 | 0 | 0 | 0 |

No protein–DNA interface is shared. The 59 targets flagged `in_foldbench` (83 interfaces) are in the full 1,522-entry catalog. Only 12 overlap the original 150. The [archive](https://github.com/sokrypton/colabfold-agents-foldbench/tree/0bc9350dcad1fce867aa32b5f4823bc6f5f90f37/archive) lists 274 targets including nine exclusions. Of 39 overlaps by ID, 37 are in the included 265. The archive roster is public. These are counts of matching records, without new scores on those targets.

## What differs?

For each job we expand chain copies and preserve entity type, polymer sequence, modifications, chemical component codes and SMILES where supplied. The inventory comparison disregards IDs and ordering. Two equivalent chemical descriptions can still differ as strings. The polymer order is checked separately.

| Comparison | Same inventory | Extra entities in kit only | Extras on both sides | Input and reference IDs differ | Repeated sequence on at least one side of a pair |
|---|---:|---:|---:|---:|---:|
| Original | 5 targets | 6 targets | 1 target | 6/15 interfaces | 5/15 interfaces |
| Archive | 17 targets | 19 targets | 1 target | 13/51 interfaces | 15/51 interfaces |

A repeated sequence alone cannot identify which copy participates. The last column counts any interface with at least one nonunique chain sequence. The ID column compares unordered chain pairs in the supplied CSV. Those two columns can overlap. See [all counts by group](inventory.csv).

## Sensitivity to the stock seeds

The supplied December 8 CUDA mean is 0.30600 over the 15 original shared interfaces. We compared this published aggregate with the archived December CUDA sample scores. Each interface receives one vote after averaging all five samples within each seed and then all seeds in the window. The first row reproduces [WARP’s comparison](../shared.csv). The next two are sensitivity checks on existing records.

| Kit stock seeds | Sample scores | Kit mean | Kit minus supplied [95% interval] | Mean absolute difference |
|---|---:|---:|---:|---:|
| 50–55 | 450 | 0.30461 | −0.00139 [−0.01168, +0.00841] | 0.01623 |
| 44–49 | 450 | 0.31502 | +0.00902 [−0.00006, +0.01918] | 0.01579 |
| 44–55 | 900 | 0.30981 | +0.00381 [−0.00333, +0.01237] | 0.01166 |

All 900 cells are present. The intervals resample the 12 whole targets 20,000 times, keeping their interfaces and seeds together. The supplied table has no sample-level records to pair by seed. All intervals span zero, with the second one close to it. The sign changes with the window. These data cannot isolate a sampler, implementation or input effect. Keep this check separate from the ranked FoldBench decision and the supplied five-seed success measure. [Seven-decimal results](stock-windows.csv)

## Reproduce

The [script](crosswalk.py) reads the files in the parent directory and the [FoldBench kit](https://github.com/sokrypton/colabfold-agents-foldbench/tree/263ae95e65ebc073ca752f44712da4fa37419276). Use Python 3.10 or later and NumPy. From this directory, point the first argument to the kit. Both commands are offline.

```sh
python3 crosswalk.py /path/to/kit /tmp/dec24-overlap
python3 crosswalk.py /path/to/kit /tmp/dec24-full --inputs /path/to/kit/data/inputs
```

The first command reconstructs all 37 archive job templates from their published layouts and supplied polymer sequences. It verifies each against its pre-alignment `template_sha256` and checks the 900 archived stock scores, including agreement with all 15 parent means to their published precision. The original 12 inventory fields stay blank. With the optional directory of [original prepared inputs](https://github.com/sokrypton/colabfold-agents-foldbench/blob/263ae95e65ebc073ca752f44712da4fa37419276/get_inputs.py), the second command verifies those 12 file hashes too and reproduces both CSVs here. No sequences, alignments or per-target results are copied into the output.

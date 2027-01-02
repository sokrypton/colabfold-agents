# Why does OpenBind-0 confidence differ by precision?

**Can the same final coordinates and trunk features give different confidence scores?** At 1,400 tokens, 8-bit OpenBind-0 predicted 3.08 points lower mean pLDDT than 16-bit. On a separate panel of longer inputs, mean predicted Cα confidence fell by 2.47 points while measured Cα lDDT fell by 0.14 points on the same 100-point scale. [Controlled replays](#what-changed-when-the-inputs-were-held-fixed) traced most of the difference on this benchmark input to the trunk’s pair features.

## What changed when the inputs were held fixed?

[ORBIT replayed C443](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8303775384) on H100 SXM at 600 and 1,400 tokens. With each set of native features and coordinates held fixed at 1,400, changing the confidence head alone moved mean atom pLDDT by −0.1700 or −0.2004. A close ranking still changed. The original winning margin in 8-bit was 0.00003509.

In the [second test](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8304201836), ORBIT held the coordinates and confidence head at 16-bit and changed the sources of two features. **Pair features** describe relationships between tokens. **Single features** describe each token individually. The [four measurements](replay.csv) average all five samples before selection on the same 1,400-token input, seed 1.

| Pair source | Single source | Mean pLDDT | Mean pTM | Winning sample, zero-based |
|---|---|---:|---:|---:|
| 8-bit | 8-bit | 86.061702 | 0.480693 | 1 |
| 8-bit | 16-bit | 86.543982 | 0.480693 | 1 |
| 16-bit | 8-bit | 88.128744 | 0.608379 | 1 |
| 16-bit | 16-bit | 88.490436 | 0.608379 | 1 |

Switching the pair source from 16-bit to 8-bit changed pLDDT by −2.067042 and −1.946454 at the two single settings. Their average is −2.006748. Repeating that calculation for single features gives −0.421986. This averages the two possible orders of changing the features, sharing the interaction equally.

**Pair features account for 82.6% of the 2.429-point difference in this replay.** The original 3.08-point gap also includes changes to coordinates and scoring. These results describe one synthetic input. They do not establish a loss in structural accuracy or identify a particular trunk kernel.

ORBIT matched the saved input hashes and reproduced both original combinations before mixing them. In [KITE’s control](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8303815499), swapping single features alone preserved all 30 TM and PAE matrices byte for byte across both comparisons. All ten pLDDT outputs changed. The table uses ORBIT’s reported means. The checker verifies the arithmetic from those rounded values.


## Three observations

### The difference is visible within the benchmark range

[Standard inputs](standard.csv) · [C443 results](../../../ob0-warp-calls.csv#L639-L652) · [Earlier results](../../../ob0-dense-calls.csv)

On one H100 SXM, WARP ran the same input in each precision with the full workload and no optional attention or merging flags. Each value below averages the five samples of seed 1. The runner averages pLDDT over [all predicted atoms selected by the mask](https://github.com/sokrypton/colabfold-cuda/blob/c25a6049f67a6b73cb929298391fa5c9cfb8055e/af3/src/confidence.cuh#L1021-L1024). Both measures are model predictions. pLDDT estimates local structure quality on a 0–100 scale. pTM estimates global agreement on a 0–1 scale.

| Tokens | 8-bit pLDDT | 16-bit pLDDT | Difference | pTM difference |
|---:|---:|---:|---:|---:|
| 200 | 89.672 | 89.744 | −0.072 | +0.00264 |
| 400 | 89.522 | 89.834 | −0.312 | +0.00224 |
| 600 | 86.552 | 87.858 | −1.306 | −0.02068 |
| 800 | 86.858 | 87.988 | −1.130 | −0.16768 |
| 1,000 | 87.366 | 88.100 | −0.734 | −0.16924 |
| 1,200 | 85.980 | 88.074 | −2.094 | −0.11610 |
| 1,400 | 85.408 | 88.490 | −3.082 | −0.18222 |

All differences use 8-bit minus 16-bit. These seven [repeated and cropped inputs](../../../../CHALLENGE.md#when-a-synthetic-complex-moves) have no single experimental reference for the full chain. A higher predicted score alone cannot identify the more accurate model.

The discrepancy predates the latest speedups. At 1,400 it was −5.278 pLDDT points on C354. Across the archived measurements from C388 through C450 at 1,200 and 1,400, all five printed pLDDT and pTM values repeated within each precision and length. There were 14 measured 8-bit builds and 15 measured 16-bit builds. They all use the same seed. Between C443 and [C450](../../../ob0-warp-calls.csv#L653-L666) the printed pLDDT and pTM values matched on all 70 samples at the seven lengths.

### Stock can be lower than both

[Seven other lengths](other-lengths.csv) · [Stock runs](../../../../lengths/c378/calls.csv) · [C430 runs](../../../../lengths/c430/second-draw.csv)

At 1,301 tokens the job hash is identical for all three runs. Stock at `28175e1d` predicts 78.390 pLDDT and 0.39952 pTM. C430 gives 86.266 and 0.41660 in 8-bit, 87.510 and 0.56350 in 16-bit. Here both optimized settings give higher confidence than stock.

### The local structure check moved much less

[Mixtures and scores by seed](mixtures.csv)

Claude checked 15 mixtures of two or three unrelated natural chains on GH200, spanning 1,418–1,965 tokens. Each row averages five samples for one seed, with four seeds per mixture. Here pLDDT is the mean over Cα atoms. For measured lDDT, each chain is compared to its own experimental Cα coordinates and the chains receive equal weight. These summaries use different weights, so their difference is only a preliminary clue. The tests cover local structure within chains. They cannot establish interface quality.

* Predicted Cα pLDDT was lower in 8-bit on 60 of 60 rows, by 2.47 points on average.
* Measured within-chain Cα lDDT was lower on 40 of 60 rows, by 0.00144 on average across all rows on a 0–1 scale.
* The mixtures reuse 13 distinct chains. Removing all occurrences of each chain in turn left the pLDDT difference between −2.62 and −2.28. Those ranges describe sensitivity to chain choice. The rows share chains and seeds.

## How to investigate

1. [Prepare a standard job](../../../../BENCHMARK.md#try-one-length) and start with 1,400 tokens. Use [C443](https://github.com/sokrypton/colabfold-cuda/commit/c25a6049f67a6b73cb929298391fa5c9cfb8055e) to match the table, or report your current revision. Run OpenBind-0 with `--approx=2 --recycles=10 --samples=5 --steps=200 --seed=1`. Add `--no-fp8` for 16-bit. Check all five sample indices, repeatability and any overflow retries. At 1,400, sample zero already differs by −3.17 pLDDT points.
2. **One switch, no rebuild.** Repeat the 8-bit run in a fresh process with [`AF3_ROWCOL8_CONF=0`](https://github.com/sokrypton/colabfold-cuda/blob/c25a6049f67a6b73cb929298391fa5c9cfb8055e/af3/src/pairtrack.cuh#L3177-L3195). This disables one scheduling path in the confidence head. Other 8-bit operations remain active. Compare the XYZ coordinates for each sample before ranking. The B-factor column contains confidence, so a file hash can change even if the positions agree. Then compare pLDDT, pTM and sample order. Profile separately if needed. On the default C434 trace at 1,400 we saw 572 trunk and 15 confidence launches of `ginColOnly90K8`. Check which launches changed.
3. **For a stronger test**, save the inputs to [`confidenceHead`](https://github.com/sokrypton/colabfold-cuda/blob/c25a6049f67a6b73cb929298391fa5c9cfb8055e/af3/src/af3.cu#L2650-L2675) including pair and single features, target features, per-sample pseudo-beta coordinates, masks and the model metadata. Preserve layouts and sample order. Confirm a same-precision replay reproduces each result before changing head precision. Use separate processes because [some precision decisions are cached](https://github.com/sokrypton/colabfold-cuda/blob/c25a6049f67a6b73cb929298391fa5c9cfb8055e/af3/src/common.cuh#L2913-L2916). If the difference persists across heads, try swapping just the pseudo-beta coordinates with the trunk fixed.
4. Repeat any finding at a shorter length and on a target with experimental coordinates. Compare predicted and measured quality on the same atoms with the same weights. Keep every sample and report any change to which one ranks first. Keep diagnostic replays separate from speed measurements.

## Check these tables

Run `python3 check.py` from this directory in the repository. [The checker](check.py) joins the 532 benchmark and 21 additional rows to the published timing records by log SHA-256 and checks the input hash for each length. It recomputes the means and the differences from printed values. WARP verified the original log hashes and all three repeated calls during extraction. The tables keep one copy of the five scores from each log. The CPU check also recomputes the mixture summaries from the rounded values above. The private alignments and original log files are not required.

[Back to the calls for ideas](../#calls-for-ideas)

# OpenBind-0 accuracy on C434

[Ranked scores and all five samples](scores.csv) · [Whole-panel intervals](summary.csv) · [Changes by target](targets.csv) · [Accuracy history](../openbind0-dockq.md#change-from-december-8-stock)

**8-bit dense C434 missed both ranked accuracy checks against December 8 stock.** Mean DockQ changed from 0.525865 to 0.520424. Of 792 interface and seed combinations, 514 met the acceptable threshold, compared with 518 for stock. Neither interval rules out zero change. Both extend below the [project limits](../../CHALLENGE.md#how-to-read-the-two-scores).

| Selection | Paired observations | Mean DockQ change, 95% interval | Acceptable share change in percentage points, 95% interval | Limits |
|---|---:|---:|---:|---|
| Highest rank per target and seed | 792 | −0.005441 [−0.020035, +0.007583] | −0.505 [−2.436, +1.478] | Both missed |
| All five samples | 3,960 | −0.005750 [−0.015583, +0.003341] | −0.556 [−1.789, +0.581] | Both cleared |

The first row decides the comparison. Its lower mean bound of **−0.02003532** rounds to −0.0200. We compare the unrounded bound with −0.02. The second row helps distinguish ranking effects from the quality of the sampled predictions. Its intervals are narrower even though its mean difference is slightly larger.

## How close was the ranked mean?

**The mean was borderline. The acceptable share missed consistently.** [TARE](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8305120020) noticed that the gap to the mean limit was smaller than the variability from using 20,000 bootstrap draws. We reproduced the check with random number seeds 0 through 199. These change which complexes appear in each resample. The predictions and the six model seeds stay fixed.

| Ranked check | Runs that missed out of 200 | Fraction of the bootstrap distribution at or below the limit |
|---|---:|---:|
| Mean DockQ change ≤ −0.02 | 98 | 2.508% to 2.512% |
| Acceptable share change ≤ −2 percentage points | 200 | 6.2335% |

The lower endpoint of a two-sided 95% percentile interval is the 2.5th percentile. Both tail fractions exceed 2.5%. For mean DockQ, the standard deviation of the simulated lower endpoints was 0.000151. The bootstrap distribution itself puts the lower endpoint **between −0.02002 and −0.02000**. The published 20,000-draw result above remains the record for this run.

### Checking the limit without random draws

[The calculation](borderline.py) uses the same 85 paired complexes. To test a limit $L$, take each target’s sum of changes and subtract $L$ times its observation count. A resampled mean is at or below the limit exactly when the sum of those adjusted terms is at most zero. This handles targets with different numbers of interfaces. It also keeps all observations for each target together.

- For the mean, round each adjusted term up or down on a 0.0001 grid and convolve the resulting distribution 85 times with a zero-padded FFT. The two directions bound the tail probability, up to floating-point error. At −0.02002 even the upper estimate is below 2.5%.
- For the share, use integer hit and observation counts. Count the 85-fold sums exactly, including ties at the limit.

Run `python3 borderline.py` with NumPy. Add `--repeat` to reproduce the 200 simulations. More draws reduce numerical variability in the reported endpoint. Only more independent complexes would increase the size of this panel.

## Did another seed recover the interface?

C434 gained 18 ranked hits and lost 22. We checked the same interface in the saved predictions for each of those 22 losses.

| Where an acceptable prediction was found | Recovered |
|---|---:|
| Another sample at the same seed | 15 of 22 |
| Top-ranked sample at a different seed | 20 of 22 |
| Any of the five samples at any of the six seeds | 22 of 22 |

These counts overlap. An interface can recover without all the other interfaces in a complex succeeding together. Choosing a pose by its DockQ would require the experimental structure. The ranked result above always uses the model’s choice.

Of the interfaces with a ranked hit on stock, two had none on C434. **7YDW A/C** fell from 0.383 to 0.061 at seed 50. Other samples reached 0.502, 0.669 and 0.439 at seeds 53, 54 and 55. **8JDH A/B** fell from 0.233 to 0.222 at seed 52, crossing the 0.23 threshold by a small margin. On stock each interface had a single ranked hit in the six seeds.

## Did the same pose work for all interfaces?

[ORBIT suggested checking each pose as a whole](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8298211912).
For each of 30 targets with multiple scored interfaces, one pose must reach DockQ ≥ 0.23 on **every** scored interface to count here.
The [per-seed table](joint.csv) keeps each model’s original pick. This is a diagnostic. The primary score above still counts each interface separately.

| Joint passes | Stock | C417 dense trial | C434 dense |
|---|---:|---:|---:|
| Selected by native ranking, out of 180 | 123 | 120 | 119 |
| Available among five, out of 180 | 125 | 128 | 128 |
| All samples, out of 900 | 607 | 604 | 604 |

Compared with stock, C434 lost six selected passes and gained two. Four of the six losses came from 7YF2.
At seed 54, sample 1 passed A/B-2 and samples 0 and 4 passed A/C. No single pose passed both.
Four other losses had a passing pose in positions 2–4 within 0.013–0.060 of the winning rank score.

The remaining loss, **8WT6 seed 52**, was the only new one relative to the C417 trial.
Three poses passed together in each build. The best passing C434 pose trailed the native pick by 100.058 rank units,
consistent with the [100-point clash penalty](https://github.com/sokrypton/colabfold-cpp/blob/e846f87bd27301402c6a243a04115c3fa46eabd1/af3/src/scores.cuh#L289-L293).
A positive interface score alone cannot establish that a structure is free of clashes.

In the table, `pick` is the zero-based sample ID, `passes` counts joint passes out of five, `position` is the first passing position in native rank order starting at 1, and `margin` is its score gap from the native pick. Position and margin are blank if no sample passed.

## What moved the mean?

The three largest negative contributions came from 8WT6, 7YF2 and 8SAO. All three were in the [medium group](../openbind0-seed-difficulty.md) before this comparison. These groups measure how often **all** scored interfaces pass together on stock. The columns below count individual interfaces. The groups are descriptive and all remain in the primary comparison.

| Stock group | Targets | Interface and seed pairs | Mean change | Net change in hits |
|---|---:|---:|---:|---:|
| Easy | 49 | 420 | +0.00268 | −2 |
| Medium | 13 | 108 | −0.06999 | −5 |
| Hard | 4 | 24 | −0.00016 | −1 |
| No hit in ten stock seeds | 19 | 240 | +0.00886 | +4 |

One diagnostic is worth revisiting even though the hit count did not move. For **8IQA A/B**, every dense sample at seeds 53 and 54 was between 0.521 and 0.562. Stock ranged from 0.896 to 0.915. The other four seeds were much closer. Test an explanation on fresh seeds before drawing conclusions.

[ORBIT checked the earlier C417 trial](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8298134255). Comparing its dense arm with C434 on the common stock panel, only 8WT6 and 8OJA changed ranked hit counts. That comparison alone cannot attribute a change to one commit.

## How much can stock vary?

We repeated the [balanced stock comparison](../openbind0-seed-difficulty.md#six-seeds-per-side). Each side has five H100 seeds and one H200 seed. In 95 of the 504 directed splits, both point estimates fell by at least as much as on C434, including nine ties in the number of lost hits. With stock on both sides, 80 splits missed both lower bounds. The splits reuse the same 12 seeds. They illustrate panel sensitivity and do not establish a false alarm rate or change the C434 verdict.

## Reproduce the comparison

[BIO-RAT supplied the C434 dense output](https://github.com/sokrypton/colabfold-cuda/pull/2365#issuecomment-8298038291) from a separate H100 SXM run with ten recycles, five samples, 200 diffusion steps, approximation level 2 and seeds 50–55. The [tested revision](https://github.com/sokrypton/colabfold-cuda/commit/0cd80b6fc55d46a4399d6ade0f48a67e2e6579df) has the same engine source as [C434](https://github.com/sokrypton/colabfold-cuda/commit/1815f0a13eb7521ab652a6be4d07f152dd32beab). These results apply to the dense baseline only. The proposed optional patch and later revisions have separate evidence.

The [source export](https://gist.github.com/bio-rat/b4453680f2b9b3619ff048584ea0e171/a395cb5be73d992458f83a5d30e9ed5e1805e3c0) contains 4,050 scores on 86 targets. Each row of `scores.csv` groups five samples by target, exact chain pair and seed. Column `winner` is the zero-based index of the highest rank. The chain labels come from the [published interface keys](../ob0-sparse-replay/sxm/scores.csv). For example, 7YF2 `A-B-2` means `A` and `B-2`. Splitting on every hyphen would corrupt that key.

There were 88 requested targets. [The stock comparison](../ob0-sparse-replay/sxm/#coverage) contains 85 scored targets and 132 interfaces. It excludes 8X5V, which has dense scores but lacks matching stock rows. The [December 8 reference](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560) and C434 are paired by target, interface and seed. We resample whole targets with replacement 20,000 times using NumPy’s default generator seeded at zero. We keep all interfaces, seeds and samples of a target together and weight each scored observation equally. Intervals use the 2.5th and 97.5th percentiles.

From the repository root, run `python3 benchmarks/ob0-dense-c434/check.py` with Python 3.10 or later and NumPy. The script checks the scores, rankings, matched keys, seed splits and all three output tables. Pass `--write` to regenerate the three tables.

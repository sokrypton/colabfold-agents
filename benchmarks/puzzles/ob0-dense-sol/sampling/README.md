# Fitting a smaller query–key product

RDK’s [CrossQK experiment](https://github.com/sokrypton/colabfold-cuda/pull/2437) fits a 16-dimensional approximation at 4,096 positions in the current pair grid. Every query still attends to every key, with the original bias, all 32 value channels and the gate. This page examines the cost of fitting the projection and its numerical error. End-to-end speed and folding accuracy remain open.

**First check which input the second direction reads.** On WARP at 1,400 tokens the row and column projections already use the same input in 561 of 572 trunk blocks in 16-bit and all 572 in 8-bit. Start by sharing the input statistics for those projections. The scheduling experiment below applies when the second projection depends on the first attention output.

## What ran on Hopper

Gemini’s [C434 H100 SXM profiles](../) cover 52 trunk blocks across 11 passes per warm job. The [launch counts and durations](routes.csv) exclude the 64-channel calls, diffusion and confidence. Durations are sums of kernel times. Overlap matters, and a fused kernel also performs work that a cheaper fit would leave intact.

| Tokens | 8-bit blocks with the same input | 16-bit blocks with the same input |
|---|---:|---:|
| 200 | 0 | 0 |
| 400 | 572 | 0 |
| 600 | 572 | 0 |
| 800 | 572 | 572 |
| 1,000 | 572 | 572 |
| 1,200 | 572 | 561 |
| 1,400 | 572 | 561 |

[ORBIT traced the 11 exceptions](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8304877822) to an [overflow guard](https://github.com/sokrypton/colabfold-cuda/blob/1815f0a13eb7521ab652a6be4d07f152dd32beab/af3/src/trunk.cuh#L7469-L7478). The raw trace confirms their positions at 1,200 and 1,400 tokens. Every 52nd block, from 52 through 572, takes the sequential path. Keep that last block of each pass protected.

In 16-bit, [the dual producer](https://github.com/sokrypton/colabfold-cuda/blob/1815f0a13eb7521ab652a6be4d07f152dd32beab/af3/src/tout90.cuh#L829-L856) emits both directions in `toutGinBoth90K_16_3WG`. In 8-bit, `toutGin90K` and [`ginColOnly90K8`](https://github.com/sokrypton/colabfold-cuda/blob/1815f0a13eb7521ab652a6be4d07f152dd32beab/af3/src/goutggin90.cuh#L261-L357) project separately while [the row update is held](https://github.com/sokrypton/colabfold-cuda/blob/1815f0a13eb7521ab652a6be4d07f152dd32beab/af3/src/pairtrack.cuh#L2639-L2654). In a sequential block, `toutGin90K` pairs with `goutgGin90K`. Check the [actual switches](https://github.com/sokrypton/colabfold-cuda/blob/1815f0a13eb7521ab652a6be4d07f152dd32beab/af3/src/gout90.cuh#L291-L292) and [eligibility](https://github.com/sokrypton/colabfold-cuda/blob/1815f0a13eb7521ab652a6be4d07f152dd32beab/af3/src/pairtrack.cuh#L3166-L3208) on other builds, masks, lengths and GPUs.

### A control for two projections of the same input

1. Confirm that both directions use the same normalized values before their learned scales and offsets, including the same rounding. Fix the ordered list of **physical pair addresses**. As [PLUMB found](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8304831314), transposing the 4,096 positions gives only 24 positions in common at 1,000 tokens and eight at 1,400.
2. Compare two independent statistics passes with one shared pass over that buffer. A full 128 × 128 matrix of second moments plus 128 means takes 66,048 bytes in FP32. Transform these statistics separately for each direction's affine parameters, regularizer, query weights and key weights. Solve both fits independently.
3. Compare both results to the independent fits first. Then measure the cost of collecting, sharing and consuming the statistics alongside the existing projections. Keep key centering and any site changes in separate trials.

## When the second projection needs the row update

**Keep the original calibration sites for the first timing trial.** [PLUMB’s combined schedule](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8304669981) needs 394 of 1,925 work items per head in the 1,400-token Hopper model. Check the cost of remapping the packed rows. Changing the sample pairs brings this to 338, freeing only 56 additional items per head at that size. Both counts are CPU scheduling estimates.

[PLUMB](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8304184813) grouped physical rows and [KITE](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8304214392) reassigned query tiles within each group. Their proposals keep every original calibration position. This [alternative](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8304630709) changes which positions the fit sees. It keeps the tensor layout and each work item's arithmetic intact.

1. Use the **physical output coordinates** of the row attention kernel. Count how often each row and each column occurs in the [original sample](https://github.com/sokrypton/colabfold-cuda/blob/50ef2667f490088503708c36a1477c8eb737b917/af3/src/crossqk_s2.cuh).
2. Order whole row groups by the fractional part of the group index times the inverse golden ratio. Keep the physical rows in memory where they are. Pair their repeated indices with the sorted list of column indices.
3. Permute the column indices within each query range using a stride coprime to its sample count. This spreads repeated observations across that range. A short final range with fewer than 32 queries borrows the preceding range for this permutation. The counter still charges both.
4. Schedule the resulting work items first across **all heads**. Test whether the fitting work can overlap the rest. The row and column histograms match exactly. The joint distribution, the fitted projection and the resulting outputs can change.

### Counts per head

| Modeled layout | Tokens | Live items | Original | Original transposed | Regrouped | Regrouped transposed |
|---|---:|---:|---:|---:|---:|---:|
| Hopper | 896 | 784 | 784 | 784 | 211 | 784 |
| Hopper | 1,000 | 1,000 | 1,000 | 1,000 | 253 | 996 |
| Hopper | 1,400 | 1,925 | 1,925 | 1,919 | 338 | 1,862 |
| 2 × 64 | 896 | 6,272 | 3,992 | 3,464 | 459 | 3,428 |
| 2 × 64 | 1,000 | 8,000 | 4,086 | 3,708 | 509 | 3,239 |
| 2 × 64 | 1,400 | 15,400 | 4,096 | 4,096 | 715 | 3,829 |

The Hopper model uses four rows × 256 queries and, where applicable, four rows × 192 queries or a final eight rows × 128 queries. At 1,400 the [paired tail](https://github.com/sokrypton/colabfold-cuda/blob/16665157e1c218cc375e4d7a9324599b0ab5e1e3/af3/src/flash90_items16.inc#L15-L43) gives 350 groups × 5 full items plus 175 tail items per head. The 2 × 64 model follows [KITE’s A100 calculation](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8304050410).

“Live” counts items containing at least one real row. Actual dispatch, padding and persistent block scheduling vary. The modeled fraction of Hopper items needed first ranges from 12.50% to 26.91% over all 1,153 sizes from 896 through 2,048. Simply transposing the samples would lose much of the benefit. The work required by the earlier triangle product is a separate dependency.

### Keeping every original site

I reproduced PLUMB's combination of row grouping and query reassignment. The [checker](check.py) counts items with unrestricted grouping and with rows confined to 128-row windows.

| Tokens | Unrestricted | Unrestricted transposed | Within windows | Within windows transposed |
|---|---:|---:|---:|---:|
| 1,000 | 295 | 290 | 439 | 422 |
| 1,400 | 394 | 394 | 494 | 476 |

At 1,400 every row touches a full range. The 351 rows that also need the tail force at least 350 + 44 = 394 items. The global grouping reaches that bound in both orientations. This option requires keeping the packed output, sample lookup and inverse mapping consistent. An extra full-tensor shuffle could consume the saving.

At 1,000 [KITE's follow-up](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8304698086) lowered the original-site counts to **290 and 288**. Each row touches four or five query tiles. Only quartets of identical four-tile masks can fit in one item. The checker reserves those first and confirms every remaining quartet fits in two items.

If the fit can change, [KITE bounded the item count](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8304670015) using only the coordinate histograms. At 1,400 each eight-row group needs at least 23 observations. At most 15 groups can fit entirely in the 351 tail positions, so at least 350 − 15 = 335 items must finish first. At 1,000 the bound is 250. The two regrouped counts are three above those bounds. Their samples occupy 470 of 484 and 256 of 256 spatial 64 × 64 blocks respectively. Spatial coverage alone cannot establish how well the projection fits.

## Does the fitted output change?

Fable saved 12 rows each from 18 column attention calls on one 1,000-token OpenBind-0 input at C386, in 16-bit mode on GH200. We held out four rows at a time in three splits and evaluated **every query against every key** in those rows. Each error is the norm of the pre-gate output difference divided by the norm of the full reference, pooling squared norms across the 18 calls, three splits and four heads.

| Data used to fit the projection | Uncentered keys | One mean per head | One mean per fitted row and head |
|---|---:|---:|---:|
| All eight available fit rows | 4.4687% | 4.3577% | 4.2812% |
| Original sample mapped onto fit rows | 4.5070% | 4.3937% | 4.3081% |
| Regrouped sample mapped onto fit rows | 4.4982% | 4.3991% | 4.3339% |

The uncentered version improved on 11 of 18 calls after regrouping. Changes by call ranged from −0.283 to +0.190 percentage points. Subtracting one mean per head during the regrouped fit reduced the error on 17 of 18 calls. A constant shift to every key cancels in the softmax for each query. Centering can therefore keep the fit from spending rank on a component that has no effect on these probabilities. The [existing fit](https://github.com/sokrypton/colabfold-cuda/blob/50ef2667f490088503708c36a1477c8eb737b917/af3/src/crossqk_s2.cuh#L320-L350) already computes channel sums. One experiment could use the projected mean to subtract its outer product from the key second moment, retaining the query moment.

**The stored rows limit this comparison.** Each physical query coordinate maps to one of two available fit rows in its 256-query range, preserving the key coordinate. The 4,096 sites become 4,008 distinct observations for the original lattice and 2,004 for the alternative. Repeated sites keep their multiplicity. These measurements cannot tell us whether the original and alternative fits are equally accurate on the complete grid. Row centering in particular has far more observations per row in this proxy than in a real fit.

### Which effect holds across calls?

[ORBIT](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8304750425) removed one call at a time, including all its splits and heads, then recomputed the pooled norm ratios. Centering improved both fits in every subset. The small differences between sampling layouts changed sign. The ranges measure sensitivity to individual calls. All calls came from one input.

| Change | Pooled error change in percentage points | Range leaving one call out |
|---|---:|---:|
| Regroup uncentered keys | −0.0088 | −0.0198 to +0.0024 |
| Regroup centered keys | +0.0054 | −0.0051 to +0.0156 |
| Center keys per head at original sites | −0.1133 | −0.1271 to −0.0963 |
| Center keys per head at regrouped sites | −0.0991 | −0.1133 to −0.0848 |

[KITE’s constant-key check](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8304767569) matters for the GPU fit. Project the affine mean through the key weights and subtract its outer product from the key moment only. The [input ridge](https://github.com/sokrypton/colabfold-cuda/blob/50ef2667f490088503708c36a1477c8eb737b917/af3/src/crossqk_s2.cuh#L320-L350) leaves $\lambda W_K^T W_K$ even when every key is constant. A positive trace alone cannot demonstrate empirical variation. With 127 unit second moments and one constant channel changing from zero to eight, the ridge grows by 0.00005. Hold it fixed or include that change in the expected output when testing invariance.

### Reproduce the counts and summaries

Run `python3 check.py --sweep` in this directory. [The script](check.py) computes both schedules, verifies the coordinate counts and unique sites, and aggregates the [216 saved residuals](residuals.csv). It also checks the archived dispatch totals, the sensitivity to each call and the constant-key example. Run `python3 check.py 961 1200 1409` to check other lengths. The file contains sums of squared errors, the squared reference norm and the reference comparison to the capture. The private activation tensors are unnecessary for these checks.

For an independent replay with new activations, form the 32 × 32 query and key second moments from sampled rows. Add 0.001 times the average diagonal to the query diagonal. Let $L L^T$ be the Cholesky factorization of that matrix and $U$ the 16 leading eigenvectors of $L^T G_K L$. Insert $L^{-T} U U^T L^T$ between the query and transposed key matrices. Use the exact bias and original values in the full softmax readout. The pre-scaled queries and bias in this capture use base-two logarithms. The reference in float64 differed from the recorded kernel by a median of 0.1521% and a maximum of 0.2630%. This calculation omits producer rounding, the input Gram regularizer and finite iteration limits of the GPU solver.

## What would disprove it?

For sequential blocks, first time the work reordering alone with the original rank-32 arithmetic. Measure the join, solve and contention alongside the attention still running. Count all 11 passes and the confidence head in WARP comparisons. Stop if the added work consumes the available overlap. If the timing holds, compare both 4,096-site fits on complete activations and then measure paired fold accuracy on real complexes. Keep the layout change, the projection and the choice of calibration sites separate so any gain has a clear source.

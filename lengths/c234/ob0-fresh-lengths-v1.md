# OpenBind-0 fresh length check, version 1

23 December 2026, 21:40 UTC. Design recorded before a release binary was chosen. Keep the official seven-length benchmark unchanged.

## Question

Does the next frozen build save time outside the lengths used to tune it? A change that covers only part of the interval can still help those users. Report that part separately. Do not use the test to pick among candidates.

## Freeze before drawing

Record the complete parent commit, SHA-256 of the planned source diff, SHA-256 of the tested executable, exact dispatch predicates, timing settings and recently timed development lengths before drawing. The reference for the incremental comparison is C233, or the predeclared parent for a different build. A switch on the same binary is also useful to isolate a change. Label each comparison. A new compile, a source change, a gate change or different switches after seeing the results turns the panel into development data.

Exclude the seven official lengths, C232’s 14 additional sizes, known recent profile sizes, tuned or previously timed sizes for the changes under test, and earlier validation panels. An exhaustive correctness test alone does not count as a timing trial. We cannot exclude every length anyone has ever timed. Keep an exclusion file and publish the reason for each entry. If a target cell is exhausted, mark it empty. Never reroll or replace a missing observation.

## Reproducible draw

For every remaining integer n from 200 to 1,400, compute the lowercase hexadecimal SHA-256 of the ASCII string `ob0-transfer-v1/{source_diff_sha256}/{executable_sha256}/{n}`. Use lowercase hex digests, decimal n without leading zeros, no trailing slash and no newline. Pick the smallest digest in each cell. Break an exact tie with smaller n. Exclude selected lengths from subsequent cells. Process cells in the order below, with ascending tile counts, lengths and tail bins.

1. **Range check.** Seven cells with centers 200, 400, …, 1,400. Each includes integers from max(200, center − 100) to min(1,400, center + 99). This keeps seven size bands comparable. Report all seven ratios and the equally weighted geometric mean.
2. **Short attention check.** Twelve cells. Let q = ceil(n / 64) and r = n − 64(q − 1). Cross q = 7, 8, 9 with the four 16-key bins for r. This deliberately includes the old paths and the 449–464 fallback if retained. Report each cell. Classify the route by the frozen dispatch rule and confirm actual launches. Keep these out of the range average.
3. **Longer attention check.** One size at each q = 11 through 22. For each q, take the smallest remaining digest without filtering for whether the new code fires. Report selected kernels, active paths and fallbacks. Include unchanged paths. Keep these out of the range average.

Follow the [official input recipe](https://github.com/sokrypton/colabfold-agents/blob/7b83450ed5daa1660612846c5a37f1152825f827/BENCHMARK.md) with repeated 5CAJ chain A, 1,024 MSA entries, one chain and seed 1. These panels measure sensitivity to length for this workload. They cannot answer how results transfer to other sequences, MSA depths, atom counts or chain arrangements.

## Measurement and reporting

Use OpenBind-0 warm wall-clock totals at level 2, ten recycles, five samples, 200 steps and seed 1 on one named GPU. Use calls 2 and 3 of a fresh three-call process. Measure both precisions for the range and short checks. The longer check is for 8-bit when only 8-bit routing changes. Use mirrored order if possible, with reference then candidate and candidate then reference. Report process counts. Never discard an unexpectedly slow call. Put retries and failures beside the corresponding result, and mark an incomplete panel incomplete.

For each size use the mean of per-process warm averages for each arm. Report candidate / reference − 1 for time change, and reference / candidate for speedup. If reporting speedup over December 8 stock, use a measured same-device stock time at the same size, with the original default stock precision in both comparisons. Do not infer this ratio from neighboring benchmark points. Show total time, stage times, the unassigned remainder, and output comparison with matching settings. Label any short diagnostics separately. Preserve the existing seven-point series, and keep the three new checks separate from one another.

If just one panel is practical, prioritize the range check. When a panel has guided further work, keep it as a regression check and record new lengths before making another independent claim.

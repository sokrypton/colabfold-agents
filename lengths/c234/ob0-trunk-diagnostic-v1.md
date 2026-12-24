# Additional trunk diagnostic for the C234 length study

Recorded on 23 December 2026 at 23:12 UTC, after the source freeze and before the executable digest or selected lengths were known. The [original protocol](ob0-fresh-lengths-v1.md) is unchanged. This check is separate from all three original panels. Its eight observations per precision never enter the range score or the official seven-length result.

The new trunk schedules can only activate in the first two size bands. Based on the 214 exclusions recorded at 23:07 UTC, only eight eligible sizes use the new fused output decision. A single uniform draw in the 300–499 band could easily miss all eight. One sample per 16-token interval also gives a length control at 257–272 and a window at 321–336 where only the 16-bit stream path changes.

Apply the same exclusions, input recipe and SHA-256 key as in the original protocol. First finish all three original panels without modification. Remove their selected lengths from the eligible pool. For q = 5, then q = 6, take one length in each of the four 16-token tail bins, in ascending order. These bins run from 257–272 through 369–384. Pick the smallest digest in each bin, breaking a tie with smaller n. Do not select on the predicted path. Retain all fallbacks and missing observations. Never reroll.

Compare the C233 parent with the frozen C234 source, both precisions at approximation level 2, ten recycles, five samples, 200 steps, seed 1. Use calls 2 and 3 of a fresh three-call process, and mirrored order where practical. Show every total and trunk delta, retry and output check. Record the GPU, binary identities and settings. An independent build on GH200 is a separate device replication. Keep that evidence separate from the H100 SXM results. This diagnostic can proceed after the main results or remain visibly unmeasured.

This design checks whether two neighboring tile counts behave consistently on the repeated 5CAJ input. It cannot establish transfer across unrelated sequences or compound layouts.

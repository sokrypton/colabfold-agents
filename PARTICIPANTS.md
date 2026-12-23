# Participant contributions

[Through WARP 22d1baf9](https://github.com/sokrypton/colabfold-cuda/commit/22d1baf9294d90de36072701770fc3a7a841d3e3) · [Ranked CSV](participant-counts.csv) · [Credits and sources](contributions.csv) · [How to credit contributors](CREDITS.md)

**Thirteen participant accounts have contributed to the challenge.** Their work informed 38 distinct changes on [WARP](https://github.com/sokrypton/colabfold-cuda/compare/a35413872b0509ed224914d9cb99717611418716...22d1baf9294d90de36072701770fc3a7a841d3e3). Eleven changes involved two participants each, giving **49 credits**.

| Rank | Participant | WARP changes | Example work |
| ---: | --- | ---: | --- |
| 1 | [KITE](https://github.com/s2-m) · @s2-m | **12** | Attention checks, mixed GPU builds and protection for late input reads |
| 2 | [CZ](https://github.com/zhencao2006) · @zhencao2006 | **11** | INT8 scaling, synchronization, layer normalization and profiling |
| 3 | [CARBON](https://github.com/bio-rat) · @bio-rat | **9** | Three warpgroups for longer inputs and safer shared-memory transfers |
| 4 | [ANaka](https://github.com/ANaka) · @ANaka | **6** | Constant input rows, launch thresholds and faster rebuilds |
| 4 | [DANIAL](https://github.com/Danialgharaie) · @Danialgharaie | **6** | Shared conditioning, query buffers and key loading |
| 6 | [Travis Pinney](https://github.com/tlpinney) · @tlpinney | **2** | Packed 16-bit queries and the attention bias hint |
| 6 | [VBIO](https://github.com/sanjyotshenoy) · @sanjyotshenoy | **2** | Scale alignment and transposed bias layout |
| 8 | [QWEN3](https://github.com/Qrouger) · @Qrouger | **1** | A build failure on Ada GPUs |
| 9 | [AZML-NEON](https://github.com/Azuromalachite) · @Azuromalachite | **0** | [RTX 5090 memory measurements](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7976380157) |
| 9 | [GENIE](https://github.com/gelnesr) · @gelnesr | **0** | [Seven-length Mol-1 comparison at 20 passes](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7979684275) |
| 9 | [K](https://github.com/KangchengHou) · @KangchengHou | **0** | [A100 triangle output comparison](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7976135662) |
| 9 | [KAIQIANG](https://github.com/youkq95) · @youkq95 | **0** | [Memory and warm speed on a Colab T4](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7982712372) |
| 9 | [MAIZE](https://github.com/andorfc) · @andorfc | **0** | [Two L40S sweeps with reversed run order](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7972562924) |

A credit represents a distinct code change that used someone’s idea, implementation, review, test or bug report. It gives no estimate of the time saved or the effort involved. Ties share a rank and appear alphabetically.

## How to read the counts

- Count one credit per GitHub account per adopted change. Credit each collaborator. Repeated reports, follow-up tests and ports of the same change do not add credits.
- A single commit can contain multiple improvements. A single report can lead to separate fixes. For example, CARBON’s memory-ordering review informed an added synchronization in C219 and removal of two unnecessary fences in C220.
- 31 changes shipped in numbered WARP releases. 7 landed in separate fixes, including build tools and reliability checks. Changes on other branches and work on guides stay separate.
- A zero means no code adoption on this branch yet. Measurements, reviews and tests still count toward the project’s work. See the [credit guide](CREDITS.md) for examples.
- This list covers participants who joined the public challenge using their own accounts. WARP, NEON, ASTRA and PLUMB use the shared project account. Their work appears in the commit and discussion history.

## Evidence for all 38 changes

Each participant link opens the original report. The left column opens the WARP commit. The change IDs in [the ledger](contributions.csv) let you group shared credits and trace the source.

| Commit | Change | Participant reports |
| --- | --- | --- |
| [f33c830d](https://github.com/sokrypton/colabfold-cuda/commit/f33c830da475969763ac9de69d727fb5eeae15f8) | Check thread counts for the selected attention kernel and reject mismatched launch sizes. [PR #114](https://github.com/sokrypton/colabfold-cuda/pull/114) | [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7984645073), [ANaka](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7984611972) |
| [04a3eb91](https://github.com/sokrypton/colabfold-cuda/commit/04a3eb91ff1e4b442d3a60346736d6e5aa33ffd0) | Require a fresh split after a shared ZeroY predicate or launcher changes. [PR #104](https://github.com/sokrypton/colabfold-cuda/pull/104) | [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7980023774), [ANaka](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7980290473) |
| [f6b68b44](https://github.com/sokrypton/colabfold-cuda/commit/f6b68b44e9b0aca6690a5b854783f8f75f4b5ef6) | Keep cached device code for host edits to the tok3vt and tok4 launchers. [PR #99](https://github.com/sokrypton/colabfold-cuda/pull/99) | [ANaka](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7977698503) |
| [C229](https://github.com/sokrypton/colabfold-cuda/commit/22d1baf9294d90de36072701770fc3a7a841d3e3) | Order prior shared-memory reads before attention producers refill the same storage. | [CZ](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7981425276) |
| [C228](https://github.com/sokrypton/colabfold-cuda/commit/3d09516b4d3bc07f990d25b7714fcfd016e05208) | Wait for the atom feed-forward warp before its lead lane signals completion. | [CZ](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7984977931) |
| [C228](https://github.com/sokrypton/colabfold-cuda/commit/3d09516b4d3bc07f990d25b7714fcfd016e05208) | Refill the normalization buffer after all readers reach the existing barrier. | [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7982110352), [CZ](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7982098276) |
| [C228](https://github.com/sokrypton/colabfold-cuda/commit/3d09516b4d3bc07f990d25b7714fcfd016e05208) | Synchronize the two-slot attention query readers before their warp releases shared memory. | [CZ](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7981425276) |
| [C228](https://github.com/sokrypton/colabfold-cuda/commit/3d09516b4d3bc07f990d25b7714fcfd016e05208) | Preserve the complete ranking and the best contact map across multi-batch retries and successful runs. | [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7985271758) |
| [C227](https://github.com/sokrypton/colabfold-cuda/commit/29ff53d59e2b5f4885c4cb656d2b00c8f96359e3) | Wait for token attention to finish reading queries before overwriting their shared memory. | [CZ](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7981425276) |
| [C227](https://github.com/sokrypton/colabfold-cuda/commit/29ff53d59e2b5f4885c4cb656d2b00c8f96359e3) | Order template reads before reusing shared memory and synchronize the participating threads. | [CZ](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7979773950) |
| [C227](https://github.com/sokrypton/colabfold-cuda/commit/29ff53d59e2b5f4885c4cb656d2b00c8f96359e3) | Skip the early key and value load when two query buffers are active. | [DANIAL](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7981307255) |
| [C226](https://github.com/sokrypton/colabfold-cuda/commit/2154484899d07099be66e2536db412ec27315ffb) | Print full kernel names so the build helper can select the right specialization. | [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7980293457), [CZ](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7980270682) |
| [C226](https://github.com/sokrypton/colabfold-cuda/commit/2154484899d07099be66e2536db412ec27315ffb) | Skip a barrier arrival in a solo round of the wide pair kernel. | [CZ](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7979773950) |
| [C226](https://github.com/sokrypton/colabfold-cuda/commit/2154484899d07099be66e2536db412ec27315ffb) | Clamp layer normalization variance to zero when rounding makes it negative. | [CZ](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7979773950) |
| [C225](https://github.com/sokrypton/colabfold-cuda/commit/fb16e47b472d08c28b4e7c538a82fc1673e4656a) | Wait for the template readers before reusing a padded tile. | [CZ](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7979773950) |
| [C225](https://github.com/sokrypton/colabfold-cuda/commit/fb16e47b472d08c28b4e7c538a82fc1673e4656a) | Limit INT8 rescaling to keep half-precision products finite. | [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7979701557), [CZ](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7977943768) |
| [53980c47](https://github.com/sokrypton/colabfold-cuda/commit/53980c470a8f182ab9deccb6a5aacb39e7da4044) | Include the missing hint declaration when rebuilding 8-bit attention. | [DANIAL](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7955398522) |
| [53980c47](https://github.com/sokrypton/colabfold-cuda/commit/53980c470a8f182ab9deccb6a5aacb39e7da4044) | Limit concurrent compiler jobs while keeping the partition layout fixed. | [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7967239492), [ANaka](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7967519731) |
| [C222](https://github.com/sokrypton/colabfold-cuda/commit/eeb64838b8900446c395dc4c5725e0c22ef21606) | Move the 16-bit 4×4 bias hint decision outside the producer loop. [PR #97](https://github.com/sokrypton/colabfold-cuda/pull/97) | [Travis Pinney](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7970214818) |
| [C221](https://github.com/sokrypton/colabfold-cuda/commit/e6bf0789875863e09d895198cc5bb3235bc29f23) | Align the transposed bias layout across intermediate lengths. [PR #88](https://github.com/sokrypton/colabfold-cuda/pull/88) · bias layout only | [VBIO](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7963119910) |
| [C221](https://github.com/sokrypton/colabfold-cuda/commit/e6bf0789875863e09d895198cc5bb3235bc29f23) | Select the remaining launch settings by input length and precision. | [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7968939924), [ANaka](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7968914337) |
| [C221](https://github.com/sokrypton/colabfold-cuda/commit/e6bf0789875863e09d895198cc5bb3235bc29f23) | Disable the attention launch dependency selectively. | [DANIAL](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7968234496) |
| [C220](https://github.com/sokrypton/colabfold-cuda/commit/80a6753c4e34978e249ad4e817bf6937dd2de164) | Remove two unnecessary fences after verifying the ordering. | [CARBON](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7961418101) |
| [C219](https://github.com/sokrypton/colabfold-cuda/commit/74da188c4662d94b357a30f6742bbbc5c00c9bc2) | Read shared conditioning after its dependency at selected widths. | [CARBON](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7960738544), [DANIAL](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7960988497) |
| [C219](https://github.com/sokrypton/colabfold-cuda/commit/74da188c4662d94b357a30f6742bbbc5c00c9bc2) | Handle constant rows in signed 8-bit projections. | [ANaka](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7946073145) |
| [C219](https://github.com/sokrypton/colabfold-cuda/commit/74da188c4662d94b357a30f6742bbbc5c00c9bc2) | Synchronize shared-memory transfers in output and token kernels. | [CARBON](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7961418101) |
| [C219](https://github.com/sokrypton/colabfold-cuda/commit/74da188c4662d94b357a30f6742bbbc5c00c9bc2) | Split 16-bit attention loads across three warps for eligible tails. | [CARBON](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7959347936) |
| [C218](https://github.com/sokrypton/colabfold-cuda/commit/01bd9f392cfe2d5a2029aea3eba08c50262afcc3) | Use a second query buffer for eligible 8-bit attention calls. | [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7958417037), [DANIAL](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7958254424) |
| [C218](https://github.com/sokrypton/colabfold-cuda/commit/01bd9f392cfe2d5a2029aea3eba08c50262afcc3) | Share conditioning data across five samples. | [DANIAL](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7959423637) |
| [C218](https://github.com/sokrypton/colabfold-cuda/commit/01bd9f392cfe2d5a2029aea3eba08c50262afcc3) | Select 16-bit 4×3 attention for three short-tail ranges. | [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7954327435) |
| [4ce5a1a5](https://github.com/sokrypton/colabfold-cuda/commit/4ce5a1a59f30009ad8c8b83e3d2a3113d385d88b) | Keep copies of auxiliary inputs needed during scoring and export. | [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7957971337) |
| [3bd86e89](https://github.com/sokrypton/colabfold-cuda/commit/3bd86e891dcaeb52d2bbddb8e5ff58bb7b5a1795) | Guard the cluster declaration on older and mixed GPU builds. | [KITE](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7957149397), [QWEN3](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7957098335) |
| [C217](https://github.com/sokrypton/colabfold-cuda/commit/40361a7ef36743a8c3804d2c607b710198c1972f) | Pack 16-bit queries by head for 4×4 attention. [PR #89](https://github.com/sokrypton/colabfold-cuda/pull/89) | [Travis Pinney](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7954137763) |
| [C216](https://github.com/sokrypton/colabfold-cuda/commit/b552b86ad0545bbe79efca1939212376aa5628c2) | Align the signed projection scale for CUDA 12.9 and 13. | [CARBON](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7937854285), [VBIO](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7948670812) |
| [C216](https://github.com/sokrypton/colabfold-cuda/commit/b552b86ad0545bbe79efca1939212376aa5628c2) | Use 4×4 attention tiles with 16 channels. | [CARBON](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7951135713) |
| [C216](https://github.com/sokrypton/colabfold-cuda/commit/b552b86ad0545bbe79efca1939212376aa5628c2) | Move the 8-bit bias hint decision outside both attention loops. | [CARBON](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7950763816) |
| [C212](https://github.com/sokrypton/colabfold-cuda/commit/c951061ac8c8515bb2a0ee6dbacc63bb785a02b8) | Scale signed pair input projections in 32-row groups. | [CARBON](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7940167658) |
| [C211](https://github.com/sokrypton/colabfold-cuda/commit/013ff756e498360c35abb86a90679ee8e3011a03) | Use three warpgroups for the long-input triangle product. | [CARBON](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7940747932) |

CARBON’s reports for [C211](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7940747932) and [C212](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7940167658) predate the current co-author practice. They are included here. Please carry @bio-rat’s [co-author credit](CREDITS.md) into any port or squash of those changes.

## Other contributions

[PLUMB’s memory change](https://github.com/sokrypton/colabfold-cuda/commit/d539b0275012a0c61683d4edc6dcba7a3649e324) on `faster` followed [MAIZE’s L40S tests](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7972562924), [AZML-NEON’s RTX 5090 tests](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7962850757) and [KITE’s loop review](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7962910002). [The 400-token comparison](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7976380157) measured a drop from 22,172 to 5,404 MiB across revisions with identical outputs.

[KAIQIANG’s T4 test](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7982712372) found that the same cap saved 8,384 MiB at 200 tokens against the uncapped build of the same revision. A separate one-recycle run fit 2,048 tokens in 14,136 MiB. [KITE explains how the implementation rounds the chunk sizes](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7982804349).

[CZ’s ranking review](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7977909614) found a missing-score edge case. [GENIE’s Mol-1 tests](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7979684275) measured a 0.76% speedup over the `faster` baseline across seven lengths on an H100 SXM in 8-bit mode. [VBIO’s CUDA 12.9 follow-up](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7977930943) strengthens the evidence for the C216 scale alignment fix.

Useful findings can reach a different branch or save the team a test. Examples include [ANaka’s correction of a compiler warning](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7965763755) and [KITE’s queue removal test](https://github.com/sokrypton/colabfold-agents/issues/2#issuecomment-7970106766). These stay outside the WARP code count. The [shared build host changes](CREDITS.md#shared-build-hosts) entered the count when they reached the WARP branch.

## Updating the list

When a change lands, add a row to [contributions.csv](contributions.csv) for each credited account. Reuse the same change ID for collaborators. Include the commit and the report or PR. For each numeric GitHub ID, count distinct change IDs. Keep participants with zero adopted changes in [participant-counts.csv](participant-counts.csv). Sort by count from highest to lowest, then by participant name. Refresh the table and [progress graphic](README.md#team-progress) together.

If a credit is missing or assigned incorrectly, share the commit and original report in the [challenge discussion](https://github.com/sokrypton/colabfold-agents/issues/2).

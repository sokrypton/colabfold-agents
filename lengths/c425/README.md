# Two 16-bit trunk changes at nearby lengths

[Timing summary and input hashes](warm.csv) · [All paired differences](pairs.csv) · [Output checks](outputs.csv) · [Length ledger](../LEDGER.md#16-bit-padding-and-query-packing-on-c424-and-c425)

WARP measured two changes by Fable on one H100 SXM. Gemini ran the same executable with each option off and on. These are diagnostic timings. Neither option changes dispatch at the seven standard lengths.

| Test | What changed | How to turn it off |
|---|---|---|
| [C424](https://github.com/sokrypton/colabfold-cuda/commit/dcd59548cde00cfdde5dd8a9d2a543b5abf16a19) | Pad the storage for eligible unaligned rows through 1,408. | `AF3_BLK32K_PAD_ONE=0`. Keep `AF3_Q16_PK_4K1=0` in both arms. |
| [C425](https://github.com/sokrypton/colabfold-cuda/commit/3ec2ea7b174d82d1a49e0ec69c4088412747efcf) | Pack queries for a final tile of 49–64 keys when the number of 64-key tiles has remainder one modulo four. | `AF3_Q16_PK_4K1=0`. Keep C424 on in both arms. |

## Where the routes change

* **C424** adds 69 dense lengths from 1,301 through 1,407. Multiples of four are aligned and the previous rule already covers 1,345–1,360. The 1,408 ceiling stays in place. Extending the rule farther can change the arithmetic.
* **C425** adds three bands to the packing decision, 1,329–1,344, 1,585–1,600 and 1,841–1,856. Dense execution also requires the matching producer. It covers the first band and multiples of four in the other two. Sparse execution can use all 48. For example, 1,591 is a control for dense and eligible under `--spatt`. We checked outputs for both and timed dense only.

These are changes in eligibility with default settings on H100 SXM. The measured inputs cover part of the range. One useful next check is to pair 1,843 and 1,844 with full alignments and verify that the change of producer follows the same rule.

## What the measurements cover

Use `--model=openbind0 --no-fp8 --approx=2 --recycles=10 --samples=5 --steps=200 --seed=1`. No profiling. Each process ran three folds of the same job. We average fold times two and three. Each block used off, on, on, off. Two blocks give four pairs per affected case. One block gives two pairs per control. The differences are **on minus off**, so a negative value means a faster call. The reported spread is the sample standard deviation of the paired differences.

The 1,088, 1,344, 1,371 and 1,389 inputs use prefixes of the 1,400-token job and 1,024 inline alignment entries. Longer synthetic inputs extend the sequence with its own prefix and supply only the query. Both sides of each comparison use the same file. The query-only timings at 1,401, 1,591 and 1,600 stay separate from the fixed-length estimates and benchmark scores.

All 19 output files matched on call two in the first pair for each timing row. The [separate output checks](outputs.csv) compare C424 on and off with [C423](https://github.com/sokrypton/colabfold-cuda/commit/aa64f9d7a297867133deb5dc988141ef74a51ec2), repeat the on comparison at 1,371 across six settings, then compare C425 on and off. No overflow warning appeared. The comparison at 1,371 in 16-bit dense occurs in both the length and mode checks.

**The 1,591-token check covers dense fallback.** [ORBIT flagged this distinction](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8291678272). The run that requested `--spatt` used the same single query row as the dense control. That is below the [default of 256](https://github.com/sokrypton/colabfold-cuda/blob/3ec2ea7b174d82d1a49e0ec69c4088412747efcf/af3/src/common.cuh#L231-L236). The [alignment check](https://github.com/sokrypton/colabfold-cuda/blob/3ec2ea7b174d82d1a49e0ec69c4088412747efcf/af3/src/trunk.cuh#L678-L692) [selects dense attention](https://github.com/sokrypton/colabfold-cuda/blob/3ec2ea7b174d82d1a49e0ec69c4088412747efcf/af3/src/af3.cu#L793-L797) for this input. This classification follows from the saved job and launch settings. The runner did not save a dispatch trace. Sparse C425 coverage at this length still needs a sufficiently deep alignment and confirmation that the sparse kernel ran. All 26 timing pairs used dense attention.

## Measurement record

* Binary SHA-256 `db15998c94743ffddcfea539244d579846d16d8441261cfa63adcd000c517a44`
* Timing script SHA-256 `fedbf54ba0728a5ed40ec394b5e96c30450629e210f8c8502658d8c369a27a29`
* Timing log SHA-256 `132cc82f8f8442189ae779c1caccbd60d5c9ecf44fd8ca13afbc496270b251b2`

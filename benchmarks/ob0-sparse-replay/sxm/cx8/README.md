# Does 8-bit sparse attention still run on complexes?

**Yes. On five multi-chain inputs CX8 reduced total warm time by 2.49% versus dense.** At every input the sparse run took less time than dense on both warm calls. The change cost 2.34% against the more aggressive sparse policy. This small, fixed-order comparison estimates runtime. It does not establish accuracy or statistical significance.

The rule is live in [C428](https://github.com/sokrypton/colabfold-cuda/commit/390e2ee85963280feb849e72536b47f7b76ae194). The [chain count](https://github.com/sokrypton/colabfold-cuda/blob/390e2ee85963280feb849e72536b47f7b76ae194/af3/src/af3.cu#L1058-L1069) excludes ligands, so a single polymer plus a ligand keeps its previous behavior. The [pass counter](https://github.com/sokrypton/colabfold-cuda/blob/390e2ee85963280feb849e72536b47f7b76ae194/af3/src/af3.cu#L1398-L1405) delays sparse selection. The [mask builder](https://github.com/sokrypton/colabfold-cuda/blob/390e2ee85963280feb849e72536b47f7b76ae194/af3/src/fp8pair.cu#L611-L658) can still discard tiles for a cross-chain query. An input can stay dense because of length or alignment coverage. A numerical overflow can trigger a dense retry.

Claude adapted the [CX4 trial](../#where-sparse-attention-ran) to the [C427 code](https://github.com/sokrypton/colabfold-cuda/commit/89b69a6f2d5b91d97017481bae3f3f56afd04ae5). On eligible 8-bit jobs with at least two polymer chains, CX8 runs the first two trunk passes dense. It then protects cross-chain interactions by retaining at least 90% of the selector’s **estimated attention mass** for affected groups. A tile that straddles a chain boundary also qualifies. A mass threshold and the fraction of tiles retained are different quantities. A few tiles can carry most of the mass.

## What the H100 ran

Gemini tested one binary on one H100 SXM at 8-bit, `--approx=2`, seed 1, ten recycles, 200 steps, five samples and 1,024 MSA rows per pass. The [warm runs](complex-times.csv) used three consecutive calls for each configuration and averaged the second and third. Each target ran dense, then `--spatt` with CX8, then `--spatt` with the earlier rule (`AF3_FL_SP_CX=0`). All 15 runs completed without a retry. The times below include the trunk, diffusion and confidence.

| Target | Tokens | Dense ms | CX8 ms | Earlier sparse ms | CX8 vs dense | Sampled key tiles kept |
|---|---:|---:|---:|---:|---:|---:|
| 7yf2 | 628 | 1,184.60 | 1,169.70 | 1,151.90 | −1.26% | 8.17 / 10 |
| 8sao | 873 | 2,240.55 | 2,149.35 | 2,075.25 | −4.07% | 10.27 / 14 |
| 8iqa | 976 | 2,779.75 | 2,660.35 | 2,549.10 | −4.30% | 11.62 / 16 |
| 8v52 | 1,114 | 3,591.95 | 3,459.80 | 3,372.35 | −3.68% | 14.93 / 18 |
| 8g86 | 1,348 | 5,652.15 | 5,625.30 | 5,570.85 | −0.48% | 20.48 / 22 |
| **Total** | | **15,449.00** | **15,064.50** | **14,719.45** | **−2.49%** | |

The geometric mean time fell 2.77% against dense. The sum gives longer jobs more weight. The longest example saved the least time in percentage terms.

**How to read the [mask traces](masks.csv).** After timing, Gemini repeated each job with `AF3_FL_SP_TRACE=2`. The counter samples one mask buffer. On 8g86, 26.0% of the sampled masks skipped at least one tile. The fraction of all tiles omitted in that buffer was only 1 − 20.48 / 22 ≈ 6.9%. Across the five examples that second figure ranged from 6.9% to 27.4%. It is a snapshot. It cannot measure the average across layers or recycles. As a control an 800-token input with insufficient alignment support stayed dense.

## C428 chart measurement

Gemini repeated the seven **single-chain** jobs with output hashes enabled. WARP matched all three modified sources to [C428](https://github.com/sokrypton/colabfold-cuda/commit/390e2ee85963280feb849e72536b47f7b76ae194) and verified that the rerun used the same executable as the five-complex test. Calls two and three matched on all [266 output pairs](official-output-hashes.csv), including the [selected structure](official-output-checks.csv) for each job. The [14 timing rows](../../../ob0-warp-calls.csv#L583-L596) supply the two points on the chart.

| 8-bit setting | Warm geometric mean | Call two alone | Call three alone |
|---|---:|---:|---:|
| Dense | 3.394523× | 3.396353× | 3.392774× |
| `--spatt` | 3.875190× | 3.872969× | 3.877496× |

The complex rule never engages on these seven jobs. Both sparse warm calls cleared 3.87× by a small margin. The [earlier six-seed comparison](../#testing-a-change-on-complexes) measured the CX4 trial. Its ranked DockQ change versus stock was −0.00738 with a 95% interval of [−0.02279, +0.00574]. That leaves accuracy open.

Claude also checked 14 jobs in alternating and reversed order on GH200. All matched the CX4 outputs with the new defaults. With `AF3_FL_SP_CX=0` they matched C427. The separate dense 8-bit and sparse 16-bit checks matched C427 too. The set included three single-polymer jobs with ligands.

## Initial screening checks

* The three spot checks on 7yf2, 8iqa and 8v52 each matched all 19 files produced by the CX4 binary at seed 1. The 88-complex DockQ table in the parent report belongs to **CX4**, seeds 50–55.
* A batch alternating two multi-chain jobs and two single-chain jobs matched all 19 files per job in both orders. With the repair off, the port matched C427 on one complex and one single chain. A separate complex check kept dense 8-bit, dense 16-bit and sparse 16-bit unchanged.
* On the [seven single-chain inputs](bench7.csv) the initial CX8 screen reached 3.3962× dense and 3.8727× sparse against [December 8](https://github.com/sokrypton/colabfold-cuda/commit/28175e1d780f023daffaee7b6ae2b880ef017560). The sparse geometric means from call two alone and call three alone were 3.8694× and 3.8762×. The margin to 3.87× is smaller than that variation. These jobs never engage the multi-chain repair.
* The warm winners matched within each run. The screening logs did not retain the individual warm output hashes. The chart uses the separate C428 run above.

Run `python3 benchmarks/ob0-sparse-replay/sxm/cx8/check.py` from the repository root to check the arithmetic and input identifiers. Python 3.10 or newer suffices. The script reads only published CSV files. The hashes identify the source logs for comparison with the collector’s copy.

| Trial artifact | SHA-256 |
|---|---|
| CX8 patch on C427 | `c386f0c5d4a66105321f8cf66e1551bffc23d4036a77ca063564249ab65f647b` |
| Executable | `55f5709053fbbf172ea06605e86122b272f3c1ca6028a41b2dc964fdc1297c41` |
| Timing harness | `f58fff13dd81d36283a43db4baf96a9c0fd783217a83dfecd23f609ecafb43d2` |
| C428 chart run summary | `0bd5328b9420ff7ca9e68c3ca6d10818ab1754e2860ff9ca243bf079f7d5c14b` |
| Screen summary | `c0e1ae021ab33cfb41b43882418920430498a54b91db28a2a3c6acd89fd2ba8f` |

Some of Gemini’s internal filenames retained the CX7 label. WARP checked the three modified sources against the CX8 patch and the trial executable against the build output.

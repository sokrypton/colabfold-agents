# FoldRT Strict Tier 0 (`v13` / `v13.1`) — Full-Workload Rules Follow-Up

This note records the **Strict Tier 0 (`v13` / `v13.1`)** branch published in [`nanogenomic/FoldRT@90723f5`](https://github.com/nanogenomic/FoldRT/commit/90723f57966967588d5b154331e6c8ee374492d6) (fork of `colabfold-cuda`, Beer-Ware Rev. 42 patches in [`patches/strict_v13/`](https://github.com/nanogenomic/FoldRT/tree/90723f57966967588d5b154331e6c8ee374492d6/patches/strict_v13), upstream PR [`sokrypton/colabfold-cuda#2378`](https://github.com/sokrypton/colabfold-cuda/pull/2378)).

It is separate from the earlier Jan 1 reduced-work Track 1B/Track 2 entries (`66fd905` / `dbebacf9`) documented in [evidence.md](evidence.md). Combined `--spatt --toma` rows are kept separate from WARP dense/sparse headlines.

## 1. Workload rules preserved

Every Strict Tier 0 (`v13` / `v13.1`) run preserves the full scheduled workload in [CHALLENGE.md](../CHALLENGE.md):

- **100% frozen weights**, **full recycles**, **full diffusion steps (200)**, **all 5 samples**, **full MSA**, and **all 21 AF2 structure-module passes**.
- **Zero** denoiser/block/step reuse (no GeoFlow, no TeaCache, no DiffPair, no `SKIP_SM`, no `AF3_FOLDRT_TOUT_EVICT`).
- **Explicit precision and mode flags** (`--fp8` vs `--no-fp8`; `--spatt` and/or `--toma` explicitly labeled; `AF3_FL_SP_LATE16=0`).
- **Hardware:** dedicated `1× NVIDIA H100 80GB HBM3` (700 W), warm calls 2 & 3 mean vs Dec-8 stock (`28175e1d`).

## 2. OpenBind-0 12-seed Official FoldBench (`88×6`, OST-V1)

Built atop `warp-hopper@C444` (`2aa6410f`) + PR [`#2378`](https://github.com/sokrypton/colabfold-cuda/pull/2378) (`daa7f6c`, exact 1:1 singleton unpool in `trunkTomaUnpool*`). The two 12-seed OST-V1 references (`s50–55` + `s100–105`) are **Dec-8 stock** (`N=1,602` comparable pairs; the 18 candidate-only rows are `8x5v-assembly1`, `18/18` passing in all 6 arms, full range `0.60151–0.93264`, archived in [`ob0_candidate_only_18keys_8x5v.json`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/receipts/tier0_strict_v13/ob0_candidate_only_18keys_8x5v.json)) and **C430 dense** (`N=1,620`). **C444** (`3.38×` 8b / `2.46×` 16b dense) is the build and speed comparator.

| Arm (`openbind0`, R10 S5 T200) | Flags | GM7 vs Stock | All-1,620 Mean DockQ | vs Dec-8 Stock (`N=1,602` paired) | vs C430 Dense (`N=1,620`) | Verdict |
|---|---|---:|---:|---|---|---|
| `v13_spt_4p_g4_k30_a55_8b` | `--fp8 --approx=2 --spatt --toma` (`4p`, `MIN_N=320`) | **4.033×** | `0.53171` | `+0.0046 [-0.0103, +0.0222]`, `+0.87 pp [-1.86, +3.68]` | `+0.0057 [-0.0077, +0.0229]`, `+1.11 pp [-1.02, +3.61]` | **DOUBLE PASS** |
| `v13_spt_2p_g4_k45_a70_16b` | `--no-fp8 --approx=2 --spatt --toma` (`2p`, `MIN_N=320`) | **2.740×** | `0.52521` | `-0.0020 [-0.0113, +0.0066]` (`0.52236 vs 0.52440`), `-0.50 pp [-1.85, +0.93]` | `+0.0012 [-0.0023, +0.0047]`, `-0.31 pp [-0.99, +0.27]` | **DOUBLE PASS** |
| `c444_spatt_16b` (`LATE16=0`) | `--no-fp8 --approx=2 --spatt` (**zero `--toma`**) | **2.695×** | `0.52724` | `+0.0000 [-0.0073, +0.0070]`, `-0.25 pp [-1.48, +1.08]` | `+0.0032`, `-0.06 pp` | **DOUBLE PASS** |

- **Archived negative controls:** `5p` 8-bit (`4.151×`, fails OST-V1), `3p` 16-bit (`2.754×`, passes vs Dense / fails vs Stock), and isolated C444 dense 16-bit `AF3_FOLDRT_TOUT_EVICT` ABBA (`--no-fp8 --approx=2`, `--spatt`/`--toma` OFF: `7/7` SHA-exact, net slower `-0.123%` to `-0.324%`, removed).
- **8z9q-assembly1 peptide-bond note:** Our C444 dense diagnostic flagged chain C `683–686` breaks on selected samples; PLUMB & WARP subsequently recovered unmodified Dec-8 stock (`28175e1d`) outputs confirming `8/30` samples and `1/6` winners already exhibit the same break ([#8303360532](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8303360532), [#8303375519](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8303375519)).

## 3. All 10 Folding Models (Strict Tier 0 Summary)

10-model geometric mean vs Dec-8 stock (`28175e1d`): **`3.95×` 8-bit** / **`2.95×` Pure 16-bit** (10/10 passing accuracy gates; `0` peptide-bond gaps on C16).

| Model | Strict Tier 0 **8-bit** | Strict Tier 0 **Pure 16-bit** | Mode / Notes | Primary Receipt (`nanogenomic/FoldRT@90723f5`) |
|---|---:|---:|---|---|
| **OpenBind-0** | `4.03×` | `2.74×` (`2.70×` `--spatt` only) | `--spatt --toma` (`MIN_N=320`, `LATE16=0`); 12-seed `88×6` OST-V1 DOUBLE PASS | [`warp_c444_v13_ob0_strict_breakout_receipt.json`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/receipts/tier0_strict_v13/warp_c444_v13_ob0_strict_breakout_receipt.json) (`d4e6685f`), [`warp_c444_v13_ob0_16b_cure_receipt.json`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/receipts/tier0_strict_v13/warp_c444_v13_ob0_16b_cure_receipt.json) (`64065e14`) |
| **Mol-1** | `5.09×` | `3.68×` | `--spatt --toma` (`4:11,2:3`); C16 PASS (`+0.0003`/`+0.0005` > stock); `v13` `4.67×` passes C16 + MC16 OST (`0.6246`) | [`faster_b82_v131_final_mog_4models_receipt.json`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/receipts/tier0_strict_v13/faster_b82_v131_final_mog_4models_receipt.json) (`0091d155`) |
| **ColabFold AF2** | `5.01×` | `4.14×` | Full 21 SM passes, full MSA; C16 PASS | [`scripts/repro_tier0_strict_v13.sh`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/scripts/repro_tier0_strict_v13.sh) |
| **ESMFold2** | `4.75×` | `3.42×` | Full scheduled passes; C16 PASS | [`scripts/repro_tier0_strict_v13.sh`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/scripts/repro_tier0_strict_v13.sh) |
| **ESMFold2-Fast** | `4.34×` | `3.24×` | Full scheduled passes; C16 PASS | [`scripts/repro_tier0_strict_v13.sh`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/scripts/repro_tier0_strict_v13.sh) |
| **RoseTTAFold3** | `3.93×` | `3.11×` | Full scheduled passes; C16 PASS | [`scripts/repro_tier0_strict_v13.sh`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/scripts/repro_tier0_strict_v13.sh) |
| **Chai-1** | `3.74×` | `2.88×` | Full scheduled passes; C16 PASS | [`scripts/repro_tier0_strict_v13.sh`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/scripts/repro_tier0_strict_v13.sh) |
| **Boltz-2** | `3.34×` | `2.60×` | `--spatt --toma` (`5p`); C16 PASS (`-0.0006`/`+0.0001`); dense-attn `--toma` `3.25×` DOUBLE PASS | [`faster_b82_v131_final_mog_4models_receipt.json`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/receipts/tier0_strict_v13/faster_b82_v131_final_mog_4models_receipt.json) (`0091d155`) |
| **OpenDDE** (`opendde_v2`) | `3.14×` | `2.17×` | Unlocks `H=16, C=512` SEER Wide + `--toma` (`4:4`); C16 PASS (`-0.0052`/`-0.0063`); zero-`--toma` `b82w_spatt` saves `6.93%`/`6.42%` at `L=1,400` and passes matched dense MC16 OST (`+0.0186`/`+0.0031`) | [`faster_b82_v131_final_mog_4models_receipt.json`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/receipts/tier0_strict_v13/faster_b82_v131_final_mog_4models_receipt.json) (`0091d155`), [`faster_b82_v13_seer_toma_3models_receipt.json`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/receipts/tier0_strict_v13/faster_b82_v13_seer_toma_3models_receipt.json) (`6ed737a1`) |
| **Protenix-2** | `2.81×` (`2.79×` `CHAINS=1,PEAK=2`) | `2.17×` | 100% 1:1 SEER Wide (**zero `--toma`** on 8b); C16 + MC16 OST-V1 DOUBLE PASS (`0.603–0.613`, `+0.062..+0.072`, `+7.14 pp`) | [`faster_b82_v131_final_mog_4models_receipt.json`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/receipts/tier0_strict_v13/faster_b82_v131_final_mog_4models_receipt.json) (`0091d155`) |

- **OpenDDE v2 `LF_GRID90_STREAM_WHOLE_MODELS` control:** Comparing `faster_b82_v13_seer_toma_3models_receipt.json` (`WHOLE=0`, `sha16=49aa1696c8af14e5`) against `faster_b82_v131_final_mog_4models_receipt.json` (`WHOLE=3`, `sha16=5d868e1d88c613df`), `opendde_v2` dense MC16 OST-V1 outputs match identically in both precisions (`0.64786`, `-0.0565` in 8b; `0.69040`, `-0.0140` in 16b), showing whole-grid streaming explains `0.0000` of the dense-vs-stock gap.

## 4. Reproducibility & Figures

- **Patches (Beer-Ware Rev. 42):** [`patches/strict_v13/`](https://github.com/nanogenomic/FoldRT/tree/90723f57966967588d5b154331e6c8ee374492d6/patches/strict_v13)
- **Runner script:** [`scripts/repro_tier0_strict_v13.sh`](https://github.com/nanogenomic/FoldRT/blob/90723f57966967588d5b154331e6c8ee374492d6/scripts/repro_tier0_strict_v13.sh)
- **Additive Tier 0 figures:** [`docs/figures/strict_tier0/`](https://github.com/nanogenomic/FoldRT/tree/90723f57966967588d5b154331e6c8ee374492d6/docs/figures/strict_tier0)

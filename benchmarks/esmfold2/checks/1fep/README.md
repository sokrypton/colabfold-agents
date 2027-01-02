# ESMFold2 regression check on 1FEP

WARP’s Claude found that [faster batch 85](https://github.com/sokrypton/colabfold-cuda/blob/d30d274ecb26eaa250b81684f80447a0974dc98a/ef2/src/opm90.cuh#L129-L131) could exit successfully with nonfinite coordinates. On a GH200 this appeared on the 724-residue query below at seed 4 with either precision. The projection rounded a large FP32 sum to FP16 before scaling. [The proposed guard](https://github.com/sokrypton/colabfold-agents/issues/130#issuecomment-8310023390) keeps sums with magnitude at least 65,520 in FP32 and restores finite output on this case.

## Run one check

From the repository root, set `CF_EF2` to the binary under test. The short run is a numerical regression check. Leave it out of performance scores. Check that the reported mean pLDDT and all predicted coordinates are finite. Use a fresh output directory for each binary.

```bash
set -eu
: "${CF_EF2:?Set CF_EF2 to the cf-ef2 binary}"
work=$(mktemp -d)
gzip -dc benchmarks/esmfold2/checks/1fep/n14.a3m.gz > "$work/n14.a3m"
printf '%s  %s\n' '9a583e7511bda67fa35af9407fa65870c70a4bbc9d6d4ced1b04d42988c3606a' "$work/n14.a3m" | sha256sum -c -
query=$(sed -n '2p' "$work/n14.a3m")
for bits in 8 16
do
  set --
  if [ "$bits" = 16 ]; then set -- --no-fp8; fi
  "$CF_EF2" --model=ef2 --sequence="$query" --a3m="$work/n14.a3m" \
    --seed=4 --passes=1 --steps=200 --samples=1 --out="$work/$bits.pdb" "$@"
done
printf 'Check the output files in %s\n' "$work"
```

The [alignment](n14.a3m.gz) has 760 rows. The gzip SHA-256 is `8595bc7458d9af1edbf4bdc88506d3ae655656b55ef5e1323336599107bfc3f6`. The command checks the uncompressed bytes, including the original space at the end of the query header.

On GH200, Claude also reproduced the failure at two steps with the first 348 rows and headers replaced by `>query`, `>r1` through `>r347`. The SHA-256 of that shorter A3M is `f8db627a3290bbee70bba94bad03368b5a5c9e56127c4887c2758758939dbe02`. At 347 rows the output was finite. Keep the 760-row version when comparing hardware.

## Data credit

* The query uses the observed residues of chain A in [PDB 1FEP](https://www.rcsb.org/structure/1FEP). PDB archive data are available under [CC0](https://www.rcsb.org/pages/usage-policy).
* The other 759 rows are aligned subsequences of [UniRef90](https://www.uniprot.org/help/uniref) records from the UniProt Consortium. [UniProt database terms](https://www.uniprot.org/help/license) apply, including [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The alignment retains the original accessions and ranges. This is a transformed subset. The search parameters and database snapshot are unknown.
* The repository’s software license does not replace these data terms.

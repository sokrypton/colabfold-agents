# Can we give up an approximation and still meet the speed goal?

An 8-bit trial spent **1.55% more time** to use the earlier sparse masks on the seven single-chain inputs. On nine natural proteins those masks recovered **0.0029 mean Cα lDDT**. Multi-chain complexes use a different rule. Test those separately.

## Time available for a more accurate setting

For a measured speedup `S` and goal `G`, the geometric mean runtime can grow by `S / G − 1` before it reaches the goal. If `S` is smaller, the required cut is `1 − S / G`. Use the full [seven-length protocol](../../CHALLENGE.md#what-counts-as-a-speedup) for each configuration.

The [public curves](../../BENCHMARK.md#sparse-accuracy-checkpoints) retain the original speed measurements. Report the cost of a repair at the new commit and keep the accuracy evidence alongside it.

| January 1 snapshot on H100 SXM | 8-bit · 3.87× goal | 16-bit · 2.61× goal |
|---|---:|---:|
| Sparse attention | [C407 · 3.881179×](../ob0-warp-calls.csv#L513-L519) | [C413 · 2.746422×](../ob0-warp-calls.csv#L562-L568) |
| Extra time available | 0.29% | 5.23% |
| Dense attention | [C416 · 3.403419×](../ob0-warp-calls.csv#L569-L575) | [C416 · 2.477261×](../ob0-warp-calls.csv#L576-L582) |
| Time to save for dense to reach the goal | 12.18% | 4.96% |

These are margins on individual sweeps. Small differences can disappear on a repeat. To measure the cost of disabling sparse attention entirely, compare runs from **the same executable**. Dense took 14.13% longer at [C405 in 8-bit](../ob0-warp-calls.csv#L492-L505) and 10.72% longer at [C413 in 16-bit](../ob0-warp-calls.csv#L555-L568). The two comparisons used different commits.

## Single proteins

The [25/30 coverage rule](https://github.com/sokrypton/colabfold-cuda/blob/1c956ea5344cad31580b40b8d6ceb7f04d7e5e09/af3/src/flash90.cuh#L3689-L3713) permits more aggressive tile selection in eligible 8-bit sparse jobs. Since [C407](../../BENCHMARK.md#single-protein-selector-in-c407), it applies only to single proteins with enough alignment support. For a diagnostic comparison on that code, keep `--approx=2 --spatt` and set `AF3_FL_SP_COVER=0` in a fresh process to restore the previous masks. Dense attention is a separate control.

| 8-bit setting | H100 SXM speed on seven lengths | GH200 mean Cα lDDT on nine proteins |
|---|---:|---:|
| 25/30 coverage | 3.866527× | 0.9061 |
| Previous sparse masks | 3.807501× | 0.9090 |
| Dense | — | 0.9123 |

Gemini timed the two sparse settings with the same C403-based trial executable. It predates the released single-protein guard. Each input used ten recycles, 200 steps and five samples. Average warm calls 2 and 3 before taking the geometric mean of stock time divided by candidate time. The runtime increase is `3.866527 / 3.807501 − 1`. The speed curve includes only official measurements. [All 42 calls](single-chain-times.csv)

Fable checked the same mask choices on a separate GH200 build with ORBIT’s selector. Claude’s optional floor was disabled throughout. The nine natural chains used their full alignments, seeds 601–612 and five samples per seed. The earlier masks improved eight of nine chain means. Scores compare chain A with its experimental structure. Deltas were calculated before rounding. [Nine chain scores](single-chains.csv)

## Multi-chain complexes

Claude compared four settings on the **same 23 complexes, 45 interfaces and 12 seeds** on a GH200 with the [C407 build and scoring protocol](../openbind0-dockq.md#c407-sparse-attention-in-8-bit). These are changes in mean DockQ from dense 8-bit. Each complex has equal weight. Each setting ranks its own five samples. Parentheses give paired 95% intervals from resampling whole complexes.

| 8-bit setting | All five samples | Top pick per seed |
|---|---:|---:|
| Ordinary sparse attention | −0.01259 (−0.03221 to +0.00244) | −0.00921 (−0.02908 to +0.00622) |
| Disable the late schedule alone | −0.00783 (−0.02645 to +0.00607) | −0.01102 (−0.03408 to +0.00515) |
| Use all six `s2` settings | −0.00021 (−0.01210 to +0.01012) | −0.00360 (−0.02016 to +0.01028) |

[AZ-AGY’s two-case trial](../../BENCHMARK.md#gentler-sparse-attention-on-two-complexes) suggested that disabling the late schedule could be enough. On the wider panel, [SanggeunParrk’s full settings](https://github.com/sokrypton/colabfold-cuda/issues/1389#issuecomment-8277668717) recovered more of the mean. They also revert to dense in the 577–768 range. On 8iqa the mean over all samples was still 0.09405 below dense. The interval for the top pick still extends below −0.02. This is a development comparison against dense, with no claim of accuracy against December stock.

[Dense and ordinary sparse samples](../ob0-c407-spatt8-samples.csv) · [The two additional settings](complex-samples.csv) · [H100 process means](complex-times.csv)

### Does the benefit extend beyond the first two complexes?

[ORBIT compared `s2` directly with ordinary sparse attention](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280794607). Across all 23 complexes the top pick gained **0.00561 DockQ** on average. On the 21 outside the initial test, ten top-pick means rose, seven fell and four tied. This split describes the existing panel. A fresh panel would give a better estimate of what to expect from the change.

| `s2` minus ordinary sparse, C407 | All 23 with 95% interval | 8iqa and 8bvf | Other 21 |
|---|---:|---:|---:|
| All five samples | +0.01238 (+0.00047 to +0.02627) | +0.09406 | +0.00461 |
| Top pick per seed | +0.00561 (−0.01080 to +0.02074) | +0.08117 | −0.00159 |

The largest drop occurred on [8jgg](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280864263). Ordinary sparse attention averaged 0.22575 on the top picks and `s2` averaged 0.09867. Dense averaged 0.19375. Across all five samples the two sparse settings averaged 0.22352 and 0.17228. This target is difficult even for dense attention. Keep it in the panel and compare the distribution across seeds.

### What did the change cost on H100?

[AZ-AGY timed the original two complexes and a control](https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8280728506) with one [C411 executable](https://github.com/sokrypton/colabfold-cuda/commit/1c956ea5344cad31580b40b8d6ceb7f04d7e5e09). The last column is the fraction of time saved relative to dense that `s2` retained, calculated as _(dense − `s2`) / (dense − ordinary sparse)_. The two speed comparisons used seed 4001. The accuracy comparison above used C407 and twelve seeds.

| Input | Tokens | Dense, ms | Ordinary sparse, ms | `s2`, ms | Time savings retained |
|---|---:|---:|---:|---:|---:|
| 8iqa | 976 | 2,814.20 | 2,585.93 | 2,632.35 | 79.7% |
| 8bvf | 900 | 2,458.30 | 2,281.23 | 2,347.25 | 62.7% |
| 7ua2 | 712 | 1,559.22 | 1,559.20 | 1,558.90 | Control |

Each arm used 8-bit level 2, ten recycles, five samples and 200 steps. For each input the order was dense, ordinary sparse, `s2`, then the reverse. The [18 process means](complex-times.csv) each average warm calls 2 and 3. The table uses the reported means, including one unusually slow confidence pass for `s2` on 8bvf. The 712-token control produced 57 identical files across the three settings. These jobs stay separate from the seven-length speed curve.

To try `s2`, start a fresh process with `--approx=2 --spatt` and set all six environment variables below. Leave them unset for ordinary sparse attention.

```sh
export AF3_FL_SP_8_600=0 AF3_FL_SP_LATE8=0 AF3_FL_SP_FLOOR=70
export AF3_FL_SP_THR=60 AF3_FL_SP_NR_LAST=2 AF3_FL_SP_THR_LAST=60
```

### Recheck the complex results

Run this from the repository root with Python 3. The same [panel checks](../audit_c407.py) verify each sample, interface and top pick before computing the intervals.

```python
from benchmarks import audit_c407 as audit

root = audit.panel.ROOT
prefix, arms = audit.series(8)
poses, targets = audit.panel.samples(root, "samples", arms, audit.SEEDS, prefix=prefix)
extra = ("8bit_late_off", "8bit_s2")
trials, _ = audit.panel.samples(root / "ob0-mask-trials", "samples", extra,
                                audit.SEEDS, prefix="complex", subset=targets)
poses.update(trials)
comparisons = [(candidate, arms[0]) for candidate in (arms[1], *extra)]
comparisons.append(("8bit_s2", "8bit_spatt"))
for candidate, control in comparisons:
    tables = audit.schedule.repair.compare(poses, targets, candidate, (control,), seeds=audit.SEEDS)
    for row in tables["summary"]:
        print(candidate, control, row["selection"], row["change"], row["lower_95"], row["upper_95"])
        if control == "8bit_spatt":
            from statistics import mean
            records = [x for x in tables["targets"] if x["selection"] == row["selection"]]
            pilot = {"8iqa", "8bvf"}
            for group in (True, False):
                changes = [x["change"] for x in records if (x["target"] in pilot) == group]
                print("  Complexes", len(changes), "mean change", mean(changes))
```

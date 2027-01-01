"""Read the 11 named Track 2 timings and distinguish logged and requested counts.

Usage: python3 check_schedules.py /path/to/FoldRT > schedules.csv
No inference runs. The two OpenBind-0 pass counts follow from the reported
recycle settings. The EF2 and AF2 script settings are author annotations.
No counts are inferred from a configuration name.
"""

import csv
import json
import math
import subprocess
import sys
from statistics import geometric_mean

REV = "dbebacf93e5430edd6c3131232c2e5b5ae298795"
ALL = "track2_all9_crystal16_comprehensive"
FIX = "track2_cpo_mol_af2_ob07l_fix"
IG = "af2ig_16cryst_comprehensive"
OB0 = "ob0_c404_v9_wave3_7len"

# Source, model key, selected run, number of lengths, expected stock and candidate
# (passes, steps, samples) if present. None means that the fields are absent.
ROWS = [
    (ALL, "boltz2", "t2_r1_s10_s1_8b", 7, (11, 200, 5), (2, 10, 1)),
    (FIX, "chai1", "t2_r2_s12_s1_8b", 7, (11, 200, 5), (2, 12, 1)),
    (FIX, "mol1", "t2_r3_s24_s1_16b", 7, (20, 200, 5), (4, 24, 1)),
    (FIX, "opendde", "t2_r2_s12_s1_8b", 7, (11, 200, 5), (3, 12, 1)),
    (FIX, "protenix2", "t2_r1_s10_s1_16b", 7, (11, 200, 5), (2, 10, 1)),
    (ALL, "rosettafold3", "t2_r1_s10_s1_8b", 7, (11, 50, 5), (2, 10, 1)),
    (OB0, "openbind0", "c404_dp_b12_40_r9_geo1_s10s2_8b", 7, None, None),
    (ALL, "esmfold2", "t2_p2_s14_lm_8b", 5, None, None),
    (ALL, "esmfold2_fast", "t2_p2_s16_lm_8b", 5, None, None),
    (FIX, "colabfold_af2", "t2_r1_msa256_8b", 7, None, None),
    (IG, "af2_initial_guess", "faster_r0_fp8", 5, None, None),
]
FIELDS = ("passes", "steps", "samples")
SCRIPT_SOURCE = "https://github.com/sokrypton/colabfold-agents/issues/127#issuecomment-8290485105"
# Reported options, not measurements. EF2 --defaults sets 21 passes and a
# 200-step schedule at 28175e1d. Its sampler can filter the schedule by sigma.
# The AF2 flag caps the main alignment independently of extra rows.
SCRIPTS = {
    ("esmfold2", "t2_p2_s14_lm_8b"): ((21, 200, None), (2, 14, 1), None),
    ("esmfold2_fast", "t2_p2_s16_lm_8b"): ((21, 200, None), (2, 16, 1), None),
    ("colabfold_af2", "t2_r1_msa256_8b"): ((21, None, None), (2, None, None), 256),
}


def read(repo, filename):
    return json.loads(
        subprocess.check_output(["git", "-C", repo, "show", f"{REV}:receipts/{filename}"])
    )


def checked_rows(repo):
    files = {}
    for src, model, name, count, expected_a, expected_b in ROWS:
        filename = f"modal_h100_{src}_receipt.json"
        if filename not in files:
            files[filename] = read(repo, filename)
        doc = files[filename]
        if src == OB0:
            doc = doc["timing_7len"]
        elif src != IG:
            doc = doc["models"][model]
        timings = doc[f"timing_{count}len"]
        stock = timings["stock_28175e1d"]
        run = timings[name]
        lengths = {str(200 * i) for i in range(1, count + 1)}
        for config, expected in ((stock, expected_a), (run, expected_b)):
            if set(config["by_L"]) != lengths:
                raise ValueError(f"Unexpected lengths for {model} {name}")
            for length, row in config["by_L"].items():
                values = tuple(row[key] for key in FIELDS if key in row)
                if values != (expected or ()):
                    raise ValueError(f"Unexpected counts for {model} {name} at {length}: {values}")
        speed = geometric_mean(
            stock["by_L"][l]["warm_ms"] / run["by_L"][l]["warm_ms"] for l in sorted(lengths)
        )
        reported = run[f"geomean_{count}len_vs_stock_x"]
        if not math.isclose(speed, reported, abs_tol=0.000051):
            raise ValueError(f"Speed mismatch for {model} {name}")
        max_msa = source = None
        if src == OB0:
            if (stock["recycles"], run["recycles"]) != (10, 9):
                raise ValueError("Unexpected OpenBind-0 recycles")
            a = (stock["recycles"] + 1, None, None)
            b = (run["recycles"] + 1, None, None)
            evidence = "passes from recycles + 1"
        elif expected_a is not None:
            a, b = expected_a, expected_b
            evidence = "counts at every length"
        elif (model, name) in SCRIPTS:
            a, b, max_msa = SCRIPTS[model, name]
            evidence = "author script settings, not executed counts"
            source = SCRIPT_SOURCE
        else:
            a = b = (None, None, None)
            evidence = "timing only"
        yield [model, name, count, *a, *b, evidence, f"{speed:.4f}", filename, max_msa, source]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    rows = list(checked_rows(sys.argv[1]))
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(
        [
            "model",
            "configuration",
            "lengths",
            *(f"{prefix}_{field}" for prefix in ("stock", "candidate") for field in FIELDS),
            "evidence",
            "vs_stock_x",
            "receipt",
            "candidate_max_msa_setting",
            "script_source",
        ]
    )
    out.writerows(rows)


if __name__ == "__main__":
    main()

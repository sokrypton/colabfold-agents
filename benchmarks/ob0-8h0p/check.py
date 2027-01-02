"""Recompute the paired summaries for 8H0P from the three observation tables."""

from collections import defaultdict
from csv import DictReader
from decimal import Decimal
from pathlib import Path
from statistics import mean, median
import re

ROOT = Path(__file__).resolve().parent
CAPS = (1408, 2048)
KEY = ("build", "cap", "seed", "sample")
MEASURES = ("all_clashes", "ca_inter_lt3")


def read(name):
    with (ROOT / name).open(newline="") as source:
        yield from DictReader(source)


def key(row):
    return tuple(row[field] for field in KEY)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def groups():
    predictions = {}
    pairs = defaultdict(list)
    ca = defaultdict(list)
    for row in read("predictions.csv"):
        k = key(row)
        require(k not in predictions, f"duplicate prediction {k}")
        require(row["ranked"] in ("0", "1"), f"bad winner {k}")
        require(re.fullmatch(r"[a-f0-9]{64}", row["cif_sha256"]), f"bad hash {k}")
        predictions[k] = row
    for name, table in (("clashes.csv", pairs), ("close-ca.csv", ca)):
        for row in read(name):
            k = key(row)
            require(k in predictions, f"unknown model {k}")
            require(predictions[k]["ranked"] == row["ranked"], f"rank disagreement {k}")
            a, b = row["pair"]
            require("A" <= a <= b <= "F", f"invalid chain pair {k}")
            if name == "close-ca.csv":
                require(a != b and 0 <= float(row["distance"]) < 3, f"bad distance {k}")
            require(0 <= float(row["lower_confidence"]) <= 100, f"invalid confidence {k}")
            table[k].append(row)

    saved = defaultdict(list)
    for k, row in predictions.items():
        contacts = pairs[k]
        counts = {
            "all_clashes": len(contacts),
            "inter": sum(x["pair"][0] != x["pair"][1] for x in contacts),
            "intra": sum(x["pair"][0] == x["pair"][1] for x in contacts),
            "AB": sum(x["pair"] == "AB" for x in contacts),
            "overlap_ge_05": sum(Decimal(x["tolerated"]) - Decimal(x["distance"])
                                 >= Decimal(".5") for x in contacts),
            "both_conf_ge70": sum(float(x["lower_confidence"]) >= 70 for x in contacts),
            "ca_inter_lt3": len(ca[k]),
        }
        for field, n in counts.items():
            require(n == int(row[field]), f"{k} mismatch in {field}")
        row["EF"] = sum(x["pair"] == "EF" for x in contacts)
        row["BE"] = sum(x["pair"] == "BE" for x in contacts)
        for pair in ("DE", "CE", "EF"):
            row["conf_" + pair] = sum(
                x["pair"] == pair and float(x["lower_confidence"]) >= 70
                for x in contacts
            )
        row["any_clash"] = int(len(contacts) > 0)
        row["any_ca"] = int(bool(ca[k]))
        require(0 <= float(row["dockq"]) <= 1, f"DockQ out of range {k}")
        group = (row["build"], int(row["cap"]), int(row["seed"]))
        saved[group].append(row)

    for k, rows in saved.items():
        require(len(rows) == 5 and {int(x["sample"]) for x in rows} == set(range(5)),
                f"missing samples {k}")
        select = min(rows, key=lambda x: (-float(x["ranking"]), int(x["sample"])))
        require([x for x in rows if int(x["ranked"])] == [select], f"wrong winner {k}")
    return saved


def aggregate(rows):
    metrics = ("all_clashes", "inter", "intra", "AB", "EF", "BE", "any_clash",
               "ca_inter_lt3", "any_ca", "both_conf_ge70", "overlap_ge_05",
               "bad_bonds", "bad_angles", "conf_DE", "conf_CE", "conf_EF")
    return {
        "samples": len(rows),
        "dockq": mean(float(x["dockq"]) for x in rows),
        "hits": sum(float(x["dockq"]) >= .23 for x in rows),
        "maximum": max(int(x["all_clashes"]) for x in rows),
        "median": median(int(x["all_clashes"]) for x in rows),
        **{k: sum(int(x[k]) for x in rows) for k in metrics},
    }


def compare(saved, build, seeds):
    result, counts = {}, {}
    for cap in CAPS:
        group = [saved[build, cap, i] for i in seeds]
        rows = [x for seed in group for x in seed]
        result[cap] = {
            "all": aggregate(rows),
            "top": aggregate([x for x in rows if int(x["ranked"])]),
            "by_seed": [aggregate(g) for g in group],
        }
    for name in MEASURES:
        old, new = ([x[name] for x in result[c]["by_seed"]] for c in CAPS)
        counts[name] = sum(y > x for x, y in zip(old, new))
    return result, counts


def flag(old, new, worse):
    """A single metric must cross both boundaries in the twelve fresh seeds."""
    return 3 * new > 4 * old and worse >= 9


def run():
    saved = groups()
    plans = [("b2053", range(4101, 4112)), ("k384", range(1, 5))]
    fresh = {b for b, _, s in saved if 5 <= s <= 16}
    if fresh:
        require(len(fresh) == 1, "multiple builds in fresh set")
        plans.append((next(iter(fresh)), range(5, 17)))
    require(set(saved) == {(b, c, s) for b, seeds in plans for c in CAPS for s in seeds},
            "unexpected builds, caps or seed IDs")
    for build, seeds in plans:
        result, counts = compare(saved, build, seeds)
        print(f"{build}  {min(seeds)}–{max(seeds)}")
        for cap in CAPS:
            for mode in ("top", "all"):
                r = result[cap][mode]
                print(f"{cap} {mode}  DockQ {r['dockq']:.5f}  hits {r['hits']}/{r['samples']}"
                      f"  OST {r['all_clashes']}  inter {r['inter']}  A–B {r['AB']}"
                      f"  E–F {r['EF']}  Cα {r['ca_inter_lt3']}")
                if seeds == range(5, 17):
                    print(f"  Predictions with clashes {r['any_clash']}  median {r['median']}"
                          f"  max {r['maximum']}  close Cα {r['any_ca']}"
                          f"  bonds {r['bad_bonds']}  angles {r['bad_angles']}")
                    print(f"  Both atom scores ≥70  {r['both_conf_ge70']}"
                          f"  D–E {r['conf_DE']}  C–E {r['conf_CE']}  E–F {r['conf_EF']}")
        print("Seeds with higher counts", counts)
        if seeds == range(5, 17):
            passed = {m: flag(result[1408]["all"][m], result[2048]["all"][m], counts[m])
                      for m in MEASURES}
            print("Revert conditions met", passed)
            for metric in MEASURES:
                for cap in CAPS:
                    print(metric, cap, [r[metric] for r in result[cap]["by_seed"]])


if __name__ == "__main__":
    run()

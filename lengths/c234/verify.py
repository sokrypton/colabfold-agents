"""Audit the archived OpenBind-0 C234 timing tables. Python 3.9+, standard library."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import geometric_mean, mean
import csv
import hashlib
import json
import math
import re
import sys

import draw

if not __debug__:
    sys.exit("Run the verifier without -O")

ROOT = Path(__file__).resolve().parent
MODES = ("8a2", "16a2")
PANELS = ("range", "short", "longer", "trunk")
ARMS = ("C233", "C234")
ABBA = ("C233", "C234", "C234", "C233")
STAGES = ("trunk_ms", "diffusion_ms", "confidence_ms", "total_ms", "remainder_ms")
LABELS = ("R3", "Stream", "NoSplit", "PairTriple", "UP")
STOCK = "28175e1d780f023daffaee7b6ae2b880ef017560"
PARENT = "8b2d4e517583333c35d99b76d956f2156fab75ac"
CANDIDATE = "0b96854a01c4e11447487aa78c1e4f0a583df803"


def rows(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as src:
        entries = list(csv.DictReader(src))
    assert entries and all(None not in r and None not in r.values() for r in entries), name
    return entries


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def check_files():
    sums = {}
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        assert re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", name) and name not in sums
        assert sha(name) == digest, name
        sums[name] = digest
    required = {"verify.py", "draw.py", "README.md", "frozen.json", "draw.csv",
                "ob0-fresh-lengths-v1.md", "ob0-trunk-diagnostic-v1.md", "trunk-draw.csv",
                "exclusions.csv", "bench7.csv", "calls.csv", "samples.csv", "inputs.csv",
                "pairs.csv", "launches.csv", "ten-step-launches.csv", "source-digests.csv", "eligibility.csv",
                "trunk-launches.csv", "trunk-digests.csv", "ob0-fresh-lengths.png", "bench7-parent.csv"}
    assert required == set(sums), required ^ set(sums)
    assert sha("bench7.csv") == "f710471a78dbe417488ab64db0576a0b53ef369da7c21df1fce3496696cdc8b9"
    assert sha("bench7-parent.csv") == "aeede268e8a76a3fe16b2c530c8fe5fb3091ef3c27484da576509fe83514fcbb"


def check_draw():
    # The original selection is fixed by the public protocol and lock hashes.
    assert sha("draw.py") == "64074b270212bcd15009b9118e9ac568014d407504ad9d850f629a4a65104020"
    assert sha("frozen.json") == "c348a3dd7f901a69cfd6cb907463cb37c71921929701406005b143fac4e996a6"
    assert sha("ob0-trunk-diagnostic-v1.md") == "ed3ff1e523a8986c9d0342f509eb64545886b6469ce70175eacb4e388290f7e3"
    frozen = json.loads((ROOT / "frozen.json").read_bytes())
    assert frozen["base_commit"] == PARENT
    assert sha("ob0-fresh-lengths-v1.md") == frozen["spec_sha256"]
    assert draw.report(ROOT / "frozen.json") == (ROOT / "draw.csv").read_bytes()
    excluded = frozen["excluded"]
    exc = rows("exclusions.csv")
    assert len(exc) == len(excluded) == 230
    assert {r["tokens"] for r in exc} == set(excluded)
    for r in exc:
        reasons = excluded[r["tokens"]]
        assert int(r["reason_count"]) == len(reasons)
        assert r["reasons"] == " / ".join(reasons)
    left = set(range(200, 1401)) - set(map(int, excluded))
    assert len(left) == 971
    draws = rows("draw.csv") + rows("trunk-draw.csv")
    assert len(draws) == 39
    result = defaultdict(list)

    def digest(n):
        seed = f"ob0-transfer-v1/{frozen['source_diff_sha256']}/{frozen['executable_sha256']}/{n}"
        return hashlib.sha256(seed.encode("ascii")).hexdigest()

    for i, r in enumerate(draws):
        panel = r["panel"]
        lo, hi, n = (int(r[k]) for k in ("low", "high", "tokens"))
        if i >= 31:
            elo = 257 + (i - 31) * 16
            assert panel == "trunk" and (lo, hi) == (elo, elo + 15)
            assert r["cell"] == f"Q{(lo + 63) // 64}-R{(lo-1)%64+1:02d}-{(hi-1)%64+1:02d}"
        available = {j for j in left if lo <= j <= hi}
        assert len(available) == int(r["eligible"])
        assert n == min(available, key=lambda x: (digest(x), x))
        assert digest(n) == r["rank_digest"]
        assert (n + 63) // 64 == int(r["tile_count"]) and (n - 1) % 64 + 1 == int(r["tail"])
        left.remove(n)
        result[panel].append(n)
    assert [len(result[p]) for p in PANELS] == [7, 12, 12, 8]
    inputs = rows("inputs.csv")
    assert [int(r["tokens"]) for r in inputs] == sorted(int(x["tokens"]) for x in draws[:31])
    assert all(int(r["atoms"]) > 0 and all(re.fullmatch(r"[0-9a-f]{64}", r[c]) for c in
               ("json", "idx", "bin", "components", "template")) for r in inputs)
    sources = rows("source-digests.csv")
    source = {r["record"]: r["sha256"] for r in sources}
    assert len(sources) == len(source) == 15
    assert all(re.fullmatch(r"[0-9a-f]{64}", v) for v in source.values())
    assert source["SXM C234"] == frozen["executable_sha256"]
    assert source["SXM C233"] == frozen["timing"]["reference_executable_sha256"]
    return result


def route(n, bits):
    # Closed forms for this release on 132 SMs, five samples and level 2.
    q, tail = (n + 63) // 64, (n - 1) % 64 + 1
    r3 = q in (7, 8, 9) and (tail > 16 or q == 8)
    stream = 273 <= n <= 384 and (bits == 16 or tail > 16)
    nosplit = n in (225, 289, 290, 317, 318) or 353 <= n <= 367
    pair = bits == 8 and (q in (11, 12, 14, 15) or
                         (q in (17, 18, 20, 21) and not 16 < tail <= 32))
    plan = 0
    if bits == 8 and 5 * n > 2048:
        a, b = (5 * n + 191) // 192, (5 * n + 127) // 128
        ceil_waves = lambda c: (c + 131) // 132
        original = min(ceil_waves(16 * a), ceil_waves(12 * b))
        k = original - 2
        wide = 33 * k - 2 * a
        narrow = a - wide
        if ceil_waves(12 * a) <= 2 and ceil_waves(12 * a) < original:
            plan = 1
        elif k in (2, 3) and min(wide, narrow) >= 2 and narrow * 8 <= 132:
            assert 12 * wide + 8 * narrow == 132 * k
            plan = k
    return [int(z) for z in (r3, stream, nosplit, pair, plan > 0)], plan


def check_routes():
    data = rows("eligibility.csv")
    assert len(data) == 2402
    coverage = Counter()
    seen = set()
    for r in data:
        n, b = int(r["n"]), int(r["bits"])
        assert 200 <= n <= 1400 and b in (8, 16) and (n, b) not in seen
        seen.add((n, b))
        flags, plan = route(n, b)
        actual = [int(r[k]) for k in LABELS + ("Gates", "Any", "Plan")]
        assert actual == flags + [sum(flags), int(any(flags)), plan], (n, b)
        coverage[b] += int(any(flags))
    assert coverage == {8: 931, 16: 273}

def expect_schedule(sizes):
    for p in PANELS:
        i = 0
        if p == "range":
            for n in sizes[p]:
                yield p, i, n, "stock", "28175e1d", 1
                i += 1
        modes = MODES[:1] if p == "longer" else MODES
        if p == "trunk":
            cells = [(k, n, m) for k, n in enumerate(sizes[p]) for m in modes]
        else:
            cells = [(k, n, m) for m in modes for k, n in enumerate(sizes[p])]
        for k, n, m in cells:
            versions = ABBA if p in ("trunk", "range") else ARMS[::1 if k % 2 == 0 else -1]
            for a, v in enumerate(versions):
                yield p, i, n, m, v, 1 + a // 2
                i += 1


def close(x, y, label=""):
    assert math.isclose(float(x), float(y), abs_tol=1e-8, rel_tol=1e-10), (label, x, y)


def check_calls(sizes):
    samples = defaultdict(list)
    for r in rows("samples.csv"):
        key = (r["panel"], int(r["process"]), int(r["call"]))
        samples[key].append(r)
    procs = defaultdict(list)
    for r in rows("calls.csv"):
        procs[r["panel"], int(r["process"])].append(r)
    assert len(procs) == 199
    assert sum(map(len, procs.values())) == 533
    assert sum(map(len, samples.values())) == 2025
    warm = defaultdict(list)
    sxm = []
    for p, i, n, m, a, pair in expect_schedule(sizes):
        seq = procs.pop((p, i))
        assert [int(r["call"]) for r in seq] == ([2, 3] if p == "trunk" else [1, 2, 3])
        for r in seq:
            call = int(r["call"])
            assert (int(r["tokens"]), r["mode"], r["arm"], int(r["pair"])) == (n, m, a, pair)
            assert int(r["warm"]) == (call > 1)
            assert r["retry"] == "0"
            assert all(math.isfinite(float(r[f])) and float(r[f]) > 0 for f in STAGES[:4])
            close(sum(float(r[k]) for k in STAGES[:3]) + float(r["remainder_ms"]), r["total_ms"])
            if p == "trunk":
                assert re.fullmatch(r"[a-f0-9]{8}", r["fingerprint"])
                assert not any(r[k] for k in ("winner", "ranking", "ptm", "plddt"))
                r["tags"] = (r["fingerprint"],)
            else:
                ss = samples.pop((p, i, call))
                winner = int(r["winner"])
                assert [int(z["sample"]) for z in ss] == list(range(5))
                assert all(z["chosen"] in ("0", "1") for z in ss)
                assert [j for j, z in enumerate(ss) if int(z["chosen"])] == [winner]
                for k in ("plddt", "ptm", "ranking", "fingerprint"):
                    assert r[k] == ss[winner][k]
                assert max(float(s["ranking"]) for s in ss) <= float(r["ranking"]) + .000101
                assert all(0 <= float(s["plddt"]) <= 100 and 0 <= float(s["ptm"]) <= 1 for s in ss)
                tags = tuple(s["fingerprint"] for s in ss)
                assert all(re.fullmatch(r"[0-9a-f]{16}", x) if call > 1 else not x for x in tags)
                r["tags"] = (r["fingerprint"], *tags)
                for k in ("plddt", "ptm"):
                    r["mean_" + k] = mean(float(s[k]) for s in ss)
                if call > 1 and a == "C234":
                    sxm.append(float(r["remainder_ms"]) / float(r["total_ms"]))
            if call > 1:
                warm[p, n, m, a].append(r)
        assert seq[-1]["tags"] == seq[-2]["tags"]
    assert not procs and not samples and len(sxm) == 128
    assert max(sxm) < .0095
    return warm


def aggregate(group, k):
    return mean(float(r[k]) for r in group)


def verify_pair(r, warm):
    p, n, m = r["panel"], int(r["tokens"]), r["mode"]
    old, new = (warm[p, n, m, a] for a in ARMS)
    flags, _ = route(n, int(m[:-2]))
    elig = " + ".join(k for k, flag in zip(LABELS, flags) if flag) or "unchanged"
    assert r["eligible"] == elig
    assert len(old) == len(new) == (4 if p in ("trunk", "range") else 2)
    assert all(len({z["tags"] for z in g}) == 1 for g in (old, new))
    assert int(r["same_digests"]) == (old[0]["tags"] == new[0]["tags"])
    a, b = [aggregate(g, "total_ms") for g in (old, new)]
    close(a, r["parent_ms"])
    close(b, r["new_ms"])
    close(a / b, r["speed_ratio"])
    close(100 * (b / a - 1), r["elapsed_change_pct"])
    for k in STAGES:
        close(aggregate(new, k) - aggregate(old, k), r["delta_" + k], k)
    for j in (1, 2):
        values = [[z for z in g if int(z["pair"]) == j] for g in (old, new)]
        col = f"comparison_{j}_ms"
        if j == 2 and len(old) == 2:
            assert not r[col]
        else:
            assert all(len(g) == 2 for g in values)
            close(aggregate(values[1], "total_ms") - aggregate(values[0], "total_ms"), r[col])
    if p == "range":
        base = warm[p, n, "stock", STOCK[:8]]
        assert len(base) == 2
        t = aggregate(base, "total_ms")
        close(t, r["stock_ms"])
        close(t / a, r["parent_vs_stock"])
        close(t / b, r["new_vs_stock"])
    else:
        assert not any(r[k] for k in ("stock_ms", "parent_vs_stock", "new_vs_stock"))
    if p == "trunk":
        close(min(float(t["total_ms"]) for t in old) - max(float(t["total_ms"]) for t in new),
              r["slowest_lead_ms"])
        close(100 * (aggregate(new, "trunk_ms") / aggregate(old, "trunk_ms") - 1), r["trunk_pct"])
        assert (float(r["slowest_lead_ms"]) > 0) == any(flags)
        assert not r["winner_change"]
    else:
        assert r["repeat_stable"] == "1" and r["retries"] == "0"
        for col, g in (("parent_winners", old), ("new_winners", new)):
            assert all(u["winner"] == v["winner"] for u, v in zip(g[::2], g[1::2]))
            assert r[col] == ",".join(z["winner"] for z in g[::2])
        assert int(r["winner_change"]) == (r["parent_winners"] != r["new_winners"])
        for k in ("plddt", "ptm"):
            close(aggregate(new, k) - aggregate(old, k), r["delta_top_" + k])
            close(aggregate(new, "mean_" + k) - aggregate(old, "mean_" + k), r["delta_mean_" + k])
    return p, n, m


def check_pairs(sizes, warm):
    data = rows("pairs.csv")
    keys = {(p, n, m) for p, n, m, a in warm if a == "C234"}
    assert len(keys) == len(data) == 66
    groups = defaultdict(list)
    for r in data:
        p, n, m = verify_pair(r, warm)
        keys.remove((p, n, m))
        groups[p, m].append(r)
    assert not keys
    for (p, m), group in groups.items():
        assert sorted(int(r["tokens"]) for r in group) == sorted(sizes[p])
        latency = geometric_mean(float(r["new_ms"]) / float(r["parent_ms"]) for r in group)
        live = [r for r in group if r["eligible"] != "unchanged"]
        wins = sum(float(r["new_ms"]) < float(r["parent_ms"]) for r in live)
        assert wins == len(live)
        stock = ""
        if p == "range":
            a, b = (geometric_mean(float(r["stock_ms"]) / float(r[col]) for r in group)
                    for col in ("parent_ms", "new_ms"))
            close(a / b, latency)
            stock = f"   vs stock {a:.5f}x to {b:.5f}x"
        print(f"{p:7} {m:4}  n={len(group):2d}   change {100*(latency-1):+.3f}%   eligible wins {wins}/{len(live)}{stock}")
    return groups

def check_profiles(groups):
    profiles = defaultdict(list)
    for count, name in [(1, "launches.csv"), (10, "ten-step-launches.csv")]:
        rr = rows(name)
        assert len(rr) == (2000 if count == 1 else 200)
        for r in rr:
            key = (r["panel"], int(r["tokens"]), r["mode"], count)
            profiles[key].append((int(r["calls"]), r["name"]))
    assert len(profiles) == 55 and all(len(g) == 40 for g in profiles.values())
    extras = {n for p, n, m, c in profiles if c == 10}
    assert extras == {411, 1010, 1313, 1357, 1369}
    hits = Counter()
    for (p, m), group in groups.items():
        if p == "trunk":
            continue
        for r in group:
            n, b = int(r["tokens"]), int(m[:-2])
            flags, plan = route(n, b)
            main = profiles[p, n, m, 1]
            assert len(main) == 40
            if flags[0]:
                assert any(c == 24 and "tok90R3FullK" in k for c, k in main)
                hits["R3"] += 1
            if flags[1]:
                assert any(c == 144 and f"streamRows{b}_4x2K" in k for c, k in main)
                hits["Stream"] += 1
            if flags[3]:
                assert any(c == 24 and "tok90_5s3q_pv8tK" in k for c, k in main)
                hits["PairTriple"] += 1
            if plan:
                name = ("upSwigluE8ZeroY192x256PersistK<768>" if plan == 1
                        else f"upSwigluE8Mix192K<{plan}>")
                steps = 10 if n in extras else 1
                assert any(c == 24 * steps and name in k for c, k in profiles[p, n, m, steps])
                hits["UP"] += 1
    assert hits == {"R3": 20, "Stream": 4, "PairTriple": 11, "UP": 10}
    names = defaultdict(set)
    digests = {}
    diagnostics = rows("trunk-launches.csv")
    assert len(diagnostics) == 101
    for r in diagnostics:
        key = (int(r["tokens"]), r["mode"], r["arm"])
        names[key].add((int(r["calls"]), r["family"]))
    for r in rows("trunk-digests.csv"):
        key = (int(r["tokens"]), r["mode"], r["arm"])
        assert key not in digests and re.fullmatch(r"[a-f0-9]{64}", r["sha256"])
        digests[key] = r["sha256"]
    assert len(digests) == len(names) == 32
    for m in MODES:
        for r in groups["trunk", m]:
            n, b = int(r["tokens"]), int(m[:-2])
            a, z = (n, m, "C233"), (n, m, "C234")
            assert (digests[a] == digests[z]) == bool(int(r["same_digests"]))
            assert (320, "fl90::flash90K") in names[a]
            if "Stream" in r["eligible"]:
                family = "fl90::streamRows8_4x4K" if b == 8 and n > 320 else f"fl90::streamRows{b}_4x2K"
                assert any(k == family for _, k in names[z])
            else:
                assert (320, "fl90::flash90K") in names[z]
            if "NoSplit" in r["eligible"]:
                assert (160, "tr90::trans90K") in names[a]
                assert (160, "gout90::goutTrans3K" if b == 8 else "gout90::goutTrans90K") in names[z]


def check_bench(groups, warm):
    data = rows("bench7.csv")
    prior = rows("bench7-parent.csv")
    assert len(data) == len(prior) == 70
    assert [r for r in data if r["mode"] == "base"] == [r for r in prior if r["mode"] == "base"]
    assert {r["commit"] for r in prior if r["mode"] != "base"} == {PARENT}
    bench = defaultdict(list)
    for r in data:
        n, call = int(r["tokens"]), int(r["call"])
        assert n in range(200, 1401, 200) and r["model"] == "openbind0"
        assert tuple(int(r[k]) for k in ("seed", "recycles", "trunk_passes", "samples", "steps")) == (1, 10, 11, 5, 200)
        base = r["mode"] == "base"
        assert r["commit"] == (STOCK if base else CANDIDATE)
        assert int(r["approx"]) == (0 if base else 2)
        assert int(r["in_warm_mean"]) == (call in (2, 3))
        assert call in range(1, 5 if base else 4)
        if call in (2, 3):
            bench[n, r["mode"]].append((call, float(r["total_ms"])))
    assert len(bench) == 21 and all(sorted(c for c, t in g) == [2, 3] for g in bench.values())

    def elapsed(n, mode):
        return mean(t for c, t in bench[n, mode])

    for mode in MODES:
        metric = "approx2-" + mode[:-2] + "b"
        bench7 = geometric_mean(elapsed(n, "base") / elapsed(n, metric) for n in range(200, 1401, 200))
        parent = geometric_mean(
            elapsed(n, "base") / mean(float(r["total_ms"]) for r in prior
                                       if r["mode"] == metric and int(r["tokens"]) == n
                                       and int(r["call"]) in (2, 3))
            for n in range(200, 1401, 200))
        print(f"{mode:4} Bench7 C233 {parent:.5f}x to C234 {bench7:.5f}x   elapsed {100*(parent/bench7-1):+.3f}%")
        group = groups["range", mode]
        fresh = geometric_mean(float(r["stock_ms"]) / float(r["new_ms"]) for r in group)
        residual = []
        for r in group:
            n = int(r["tokens"])
            seq = warm["range", n, mode, "C234"]
            residual.append(1 - aggregate(seq, "remainder_ms") / aggregate(seq, "total_ms"))
        print(f"{mode:4} Bench7 {bench7:.5f}x   fresh {fresh:.5f}x   relative difference {100*(fresh/bench7-1):+.2f}%")
        print(f"     Geometric mean latency without the printed remainder {100*(geometric_mean(residual)-1):+.3f}%")


def main():
    check_files()
    sizes = check_draw()
    check_routes()
    warm = check_calls(sizes)
    groups = check_pairs(sizes, warm)
    check_profiles(groups)
    check_bench(groups, warm)
    print("Verified 39 lengths, 66 comparisons, 533 recorded calls and 2,025 sample scores.")


if __name__ == "__main__":
    main()

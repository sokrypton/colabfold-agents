"""Recompute the C434 dense timing estimates with the Python standard library.

    python3 analyze.py --out measurements
    python3 analyze.py --traces /path/to/exported_sqlite --out measurements

The first command uses the checked-in interval summaries. The second regenerates
them from Nsight Systems SQLite files. No CUDA runtime is used.
"""
import argparse
import csv
import math
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
LENGTHS = tuple(range(200, 1401, 200))
TARGETS = {8: 3.87, 16: 2.61}
PHASES = ("trunk", "diffusion", "confidence")
FAMILIES = ("grid", "token", "transition", "triangle-out", "contraction",
            "opm", "atom", "confidence", "other-trunk", "other-diffusion")
PEAK = {8: 1979.0, 16: 989.5}  # dense tera-operations per second
HBM = 3.35                      # TB/s, decimal


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def key(r):
    return int(r["bits"]), int(r["tokens"])


def family(phase, name):
    """Classification of C434 short names, local to the warm stage."""
    if phase == "confidence":
        return phase
    if phase == "trunk":
        if name.startswith(("streamRows", "flash90", "ginColOnly")):
            return "grid"
        if name.startswith(("goutTrans", "goutgGin", "tin90K")):
            return "transition"
        if name.startswith("tout"):
            return "triangle-out"
        if name.startswith(("nvjet_sm90_bsb_", "nvjet_sm90_tst_", "nvjet_sm90_qqtst_",
                            "nvjet_sm90_qqtsq_", "nvjet_sm90_s8", "ctrPb8", "contract")):
            return "contraction"
        if name.startswith("opm"):
            return "opm"
        return "other-trunk"
    if name.startswith(("fp8Zero", "fp8Tile", "f16Zero", "f16Tile", "upSwiglu", "mixXa",
                        "outDownXa", "mixOneWave", "gatedAddAdaLn", "adaLnNoRes",
                        "addLnHalf768", "tok90", "tokAttn")):
        return "token"
    if name.startswith(("atom", "packAtom", "aggregateGather")):
        return "atom"
    return "other-diffusion"


def load_stages(path):
    uri = path.resolve().as_uri() + "?mode=ro&immutable=1"
    con = sqlite3.connect(uri, uri=True)
    try:
        gpu = con.execute("SELECT name,smCount FROM TARGET_INFO_GPU").fetchall()
        require(any("H100" in name and sm == 132 for name, sm in gpu), "expected H100 SXM")
        errors = con.execute("SELECT COUNT(*) FROM DIAGNOSTIC_EVENT WHERE severity>1").fetchone()[0]
        require(errors == 0, "trace diagnostics")
        a = con.execute("""
            SELECT k.start,k.end,short.value,full_name.value,k.gridX*k.gridY*k.gridZ
            FROM CUPTI_ACTIVITY_KIND_KERNEL k
            JOIN StringIds short ON short.id=k.shortName
            JOIN StringIds full_name ON full_name.id=k.demangledName
            ORDER BY k.start
        """).fetchall()
    finally:
        con.close()
    atom = [i for i, row in enumerate(a) if row[2] == "perAtomK"]
    bins = [i for i, row in enumerate(a) if row[2] == "confidenceBinK"]
    pae = [i for i, row in enumerate(a) if row[2] == "paeExpectationFused64K"]
    require(len(atom) == 4 and len(bins) == len(pae) == 10, "expected two folds of five samples")
    t, d = atom[2:]
    c = bins[5] - 1  # first confidence projection
    require(pae[4] + 4 == t < d < c < pae[5], "stage markers moved")
    require(a[t - 1][2] == a[-1][2] == "expectationK", "incomplete fold")
    require(sum(r[2] == "onehotK" for r in a[t:d]) == 11, "expected 11 trunk passes")
    return a[t:d], a[d:c], a[c:]


def timing_windows(b, n, phase, rows):
    """Charge each active nanosecond exactly once, leave idle gaps visible."""
    labels = [family(phase, row[2]) for row in rows]
    events = sorted((ts, flag, i) for i, row in enumerate(rows)
                    for ts, flag in ((row[0], 1), (row[1], -1)))
    active = set()
    previous = events[0][0]
    span = events[-1][0] - previous
    idle = 0
    counters = defaultdict(Counter)
    kernel_counts = Counter()
    kernel_raw = Counter()
    kernel_charge = Counter()
    for stamp, flag, j in events:
        dt = stamp - previous
        if not active:
            idle += dt
        elif dt:
            families = {labels[i] for i in active}
            for f in families:
                counters[f]["union"] += dt
                if len(families) == 1:
                    counters[f]["alone"] += dt
            for i in active:
                part = dt / len(active)
                counters[labels[i]]["sum"] += dt
                counters[labels[i]]["allocated"] += part
                kernel_charge[rows[i][2]] += part
        if flag == 1:
            active.add(j)
            name = rows[j][2]
            kernel_counts[name] += 1
            kernel_raw[name] += rows[j][1] - rows[j][0]
        else:
            active.remove(j)
        previous = stamp
    used = sum(c["allocated"] for c in counters.values())
    require(not active and abs(used + idle - span) < 1, "time lost in sweep")
    count = Counter(labels)
    if phase == "trunk":
        require(count["contraction"] == count["triangle-out"] == 1188, "unexpected contraction count")
    windows, detail = [], []
    for f, c in sorted(counters.items()):
        windows.append(dict(bits=b, tokens=n, phase=phase, family=f, calls=count[f],
                            trace_ms=span / 1e6, idle_ms=idle / 1e6, sum_ms=c["sum"] / 1e6,
                            union_ms=c["union"] / 1e6, alone_ms=c["alone"] / 1e6,
                            allocated_ms=round(c["allocated"] / 1e6, 6)))
    # Retain the top 16 per phase plus totals of every family above.
    for name in sorted(kernel_counts, key=lambda v: (-kernel_charge[v], v))[:16]:
        detail.append(dict(bits=b, tokens=n, phase=phase, family=family(phase, name),
                           short_name=name, labels_seen=kernel_counts[name],
                           sum_ms=kernel_raw[name] / 1e6,
                           allocated_ms=round(kernel_charge[name] / 1e6, 6)))
    return windows, detail


def window_details(b, n, trunk):
    """Pair the two kernels at a concurrent launch and select large full-grid shapes."""
    forks = []
    medians = defaultdict(list)
    counts = Counter()
    for s, e, name, full, grid in trunk:
        if name.startswith("ginColOnly") and grid < 132:
            counts["aux"] += 1
            continue
        if name.startswith("streamRows8") and grid < 132:
            matches = [r for r in trunk if r[0] < e and r[1] > s
                       and r[2].startswith("ginColOnly") and r[4] < 132]
            require(b == 8 and len(matches) == 1, "reader without unique producer")
            gs, ge, _, _, gg = matches[0]
            require(gg + grid == 132, "unexpected work split")
            forks.append(dict(tokens=n, reader_ctas=grid, producer_ctas=gg,
                              start_offset_ns=gs - s, reader_ns=e - s, producer_ns=ge - gs))
            continue
        if n < 800 or grid != 132:
            continue
        if name.startswith(("streamRows8", "streamRows16_4x")):
            kind = "reader"
        elif name.startswith("goutTrans3Tin") and ", (int)11>" in full:
            kind = "update"
        elif name.startswith("toutGinBoth90") and b == 16:
            kind = "both"
        elif name.startswith(("nvjet_sm90_bsb_", "nvjet_sm90_tst_")):
            kind = "product"
        else:
            continue
        medians[kind].append(e - s)
    require(counts["aux"] == len(forks), "unmatched producer")
    shapes = [dict(bits=b, tokens=n, piece=k, calls=len(v), median_us=median(v) / 1000)
              for k, v in sorted(medians.items())]
    return forks, shapes


def trace_data(folder, out):
    windows, top, pairs, shapes = [], [], [], []
    for b in TARGETS:
        for n in LENGTHS:
            stages = load_stages(folder / f"{b}a2_L{n}.sqlite")
            for phase, events in zip(PHASES, stages):
                win, detail = timing_windows(b, n, phase, events)
                windows.extend(win)
                top.extend(detail)
            joint, big = window_details(b, n, stages[0])
            pairs.extend(joint)
            shapes.extend(big)
    for name, rows in (("windows", windows), ("hotspots", top), ("pairs", pairs), ("shapes", shapes)):
        write(out / (name + ".csv"), rows)


def fork_summary(rows):
    by_size = defaultdict(list)
    for r in rows:
        n = int(r["tokens"])
        by_size[n].append({name: int(val) for name, val in r.items()})
    require(set(by_size) == set(LENGTHS[1:]), "expected six fork sizes")
    table = []
    for n, pairs in sorted(by_size.items()):
        grids = {(r["reader_ctas"], r["producer_ctas"]) for r in pairs}
        require(len(grids) == 1, "mixed grid sizes")
        (rd, wr), = grids
        require(rd + wr == 132, "unexpected grid")
        joins, tails, overlaps, gaps = [], [], [], []
        for r in pairs:
            dt, reader, producer = r["start_offset_ns"], r["reader_ns"], r["producer_ns"]
            end = dt + producer
            overlap = min(end, reader) - max(0, dt)
            require(overlap > 0, "disjoint pair")
            joins.append(max(end, reader) - min(0, dt))
            tails.append(max(0, end - reader))
            gaps.append(abs(end - reader))
            overlaps.append(overlap / reader)
        table.append(dict(tokens=n, pairs=len(pairs), reader_ctas=rd, producer_ctas=wr,
                          median_window_us=median(joins) / 1000, join_sum_ms=sum(joins) / 1e6,
                          median_finish_gap_us=median(gaps) / 1000,
                          median_reader_overlap_pct=round(100 * median(overlaps), 3),
                          producer_last=sum(t > 0 for t in tails), producer_tail_ms=sum(tails) / 1e6))
    return table


def split_screen(rows):
    # ORBIT and KITE's proposed perturbations. These are trial cases, never dispatch rules.
    cases = ((400, 47, 50, 33, 35), (400, 47, 44, 33, 32),
             (1200, 26, 28, 216, 220), (1200, 26, 25, 216, 214))
    result = []
    for n, c0, c1, q0, q1 in cases:
        tiles = n * math.ceil(n / 64)
        before, after = [math.ceil(tiles / (4 * c)) for c in (c0, c1)]
        deltas = []
        for r in rows:
            if int(r["tokens"]) != n:
                continue
            require(int(r["producer_ctas"]) == c0, "different starting split")
            dr, dp, offset = [int(r[k]) for k in ("reader_ns", "producer_ns", "start_offset_ns")]
            finish = max(dr, offset + dp)
            revised = max(dr * q1 / q0, offset + dp * after / before)
            deltas.append(revised - finish)
        result.append(dict(tokens=n, producer_now=c0, producer_trial=c1, reader_work_now=q0,
                           reader_work_trial=q1, producer_work_now=before, producer_work_trial=after,
                           pairs=len(deltas), shorter=sum(v < 0 for v in deltas),
                           predicted_delta_ms=round(sum(deltas) / 1e6, 4)))
    return result


def check_split_labels(rows):
    """Replay the two C434 specialization guards with the default dense settings."""
    for row in rows:
        n = int(row["tokens"])
        c = int(row["requested_producer_ctas"])
        tiles = (n + 63) // 64
        raw = (n - 1) % 64 + 1
        # flTail8 promotes before the rounding to 16 keys in the caller.
        promote = 961 <= n <= 1408 and tiles % 4 != 1 and 16 < raw <= 32
        last = 48 if promote else 16 * ((raw + 15) // 16)
        require(int(row["last_keys"]) == last, f"wrong effective tail for {n}")
        require(n % 8 == 0 and 385 <= n <= 1408 and 0 < c < 132, "invalid split probe")

        def split16(grid):
            # Only used at 16 tiles, 4 heads, 4 rows per item group.
            remainder = (4 * n) % grid
            return 0 < remainder <= grid // 2

        disabled = last == 48 and (
            (tiles == 16 and split16(132) != split16(132 - c))
            or (tiles == 19 and (132 - c) % 5 == 0))
        expected = 0 if disabled else c
        require(int(row["after_guard_ctas"]) == expected, f"wrong split label for {n}, {c}")


def roofline(shapes):
    result = []
    for row in shapes:
        b, n = key(row)
        variant, us = row["piece"], float(row["median_us"])
        w = b // 8
        # Useful dense products only. One logical payload, no weights or padding.
        if variant == "reader":
            ops = 4 * 128 * n**3
            payload = (128 + 2 * 128 * w + 8 + 128) * n**2
        elif variant == "product":
            ops = 2 * 128 * n**3
            payload = 3 * 128 * w * n**2
        elif variant == "both":
            require(b == 16, "unexpected QKV format")
            ops = 2 * 128**2 * 8 * n**2
            payload = (3 * 256 + 2 * (128 + 2 * 256 + 8)) * n**2
        elif variant == "update":
            ops = 2 * 128**2 * 20 * n**2
            payload = (256 + 128 * 2 + 256 + 2 * 128 * w + 32) * n**2
        else:
            raise ValueError(variant)
        compute = ops / (PEAK[b] * 1e6)
        traffic = payload / (HBM * 1e6)
        result.append(dict(**row, useful_ops=ops, logical_bytes=payload,
                           tops=round(ops / us / 1e6, 2),
                           useful_pct_of_tensor_peak=round(100 * compute / us, 2),
                           logical_tb_s=round(payload / us / 1e6, 3),
                           product_us=round(compute, 3), payload_us=round(traffic, 3),
                           max_us=round(max(compute, traffic), 3), sum_us=round(compute + traffic, 3)))
    return result


def geomean(values):
    return math.exp(mean(math.log(x) for x in values))


def leverage(warm, windows):
    allocated = defaultdict(float)
    traces = defaultdict(set)
    shares = defaultdict(dict)
    for row in windows:
        b, n = key(row)
        phase, name = row["phase"], row["family"]
        ref = warm[b, n]
        phase_fraction = float(ref[phase + "_ms"]) / float(ref["warm_ms"])
        duration = float(row["trace_ms"])
        gap = float(row["idle_ms"])
        portion = float(row["allocated_ms"])
        used = duration - gap
        require(0 < used <= duration, "invalid duration")
        allocated[b, n, phase] += portion
        traces[b, n, phase].add((duration, gap))
        require(name not in shares[b, n], "duplicate family")
        shares[b, n][name] = phase_fraction * portion / duration, phase_fraction * portion / used
    for b, n in warm:
        require(set(shares[b, n]) == set(FAMILIES), "incomplete families")
        for phase in PHASES:
            (duration, gap), = traces[b, n, phase]
            require(abs(duration - gap - allocated[b, n, phase]) < 1.e-4, "incomplete timing")
    summary = []
    for b, target in TARGETS.items():
        stock = [float(warm[b, n]["stock_ms"]) for n in LENGTHS]
        times = [float(warm[b, n]["warm_ms"]) for n in LENGTHS]
        current = geomean(s / t for s, t in zip(stock, times))
        print(f"{b}-bit {current:.6f}x. Time cut needed {100*(1-current/target):.3f}%")
        for name in FAMILIES + ("first-four",):
            group = (name,) if name != "first-four" else FAMILIES[:4]
            def weights(index):
                return [sum(shares[b, n][k][index] for k in group) for n in LENGTHS]
            a, active = weights(0), weights(1)

            def score(cut, fractions):
                return current / geomean(1 - cut * v for v in fractions)

            need = ""
            if score(1, a) >= target:
                lo, hi = 0, 1
                for _ in range(48):
                    mid = (lo + hi) / 2
                    if score(mid, a) >= target:
                        hi = mid
                    else:
                        lo = mid
                need = round(100 * hi, 4)
            summary.append(dict(bits=b, family=name, mean_pct=round(mean(a) * 100, 4),
                                busy_only_pct=round(mean(active) * 100, 4),
                                score_if_time_cut_10pct=round(score(.1, a), 6),
                                speed_gain_pct=round(100*(score(.1, a)/current-1), 4),
                                cut_pct_to_target=need,
                                **{f"pct_{n}": round(f*100, 4) for n, f in zip(LENGTHS, a)}))
    return summary



def budget_svg(levers):
    """A small text SVG of the time shares, one common 0-40% color scale."""
    labels = ("Grid + column input", "Diffusion tokens", "Pair transition + input",
              "Triangle output", "Triangle contraction")
    palette = {8: (0, 106, 108), 16: (53, 78, 150)}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 704" width="1100" height="704" role="img">',
           '<title>Estimated share of warm OpenBind-0 runtime at seven lengths</title>',
           '<desc>Grid attention grows with length. The diffusion token chain leads at short lengths. Both precisions have the same color scale.</desc>',
           '<style>text{font-family:Arial,Helvetica,sans-serif;font-size:21px;font-variant-numeric:tabular-nums}</style>',
           '<rect width="1100" height="704" fill="#fff"/>']

    def text(x, y, v, size=21, color="#253444", bold=False, anchor="start"):
        weight = 700 if bold else 400
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" '
                   f'style="font-size:{size}px;font-weight:{weight}">{v}</text>')

    text(25, 42, "Where dense OpenBind-0 spends time", 32, bold=True)
    text(25, 73, "Estimated share of a warm fold on one H100 SXM, by token count", 21, "#4d6173")
    for i, b in enumerate(TARGETS):
        y = 121 + i*272
        tint = palette[b]
        text(25, y, f"{b}-bit", 25, "rgb(%s)" % ",".join(map(str, tint)), True)
        for j, n in enumerate(LENGTHS):
            text(325 + j*100, y, f"{n:,}", 19, anchor="middle")
        text(1030, y, "Mean", 19, bold=True, anchor="middle")
        for k, (label, family_id) in enumerate(zip(labels, FAMILIES)):
            row, = [r for r in levers if r["bits"] == b and r["family"] == family_id]
            top = y + 13 + k*43
            text(25, top+27, label, 20)
            for j, n in enumerate(LENGTHS):
                v = row[f"pct_{n}"]
                # Linear interpolation between white and the precision's base color.
                w = min(v/40, 1.)
                rgb = [round(255*(1-w) + c*w) for c in tint]
                color = "#" + "".join(f"{v:02x}" for v in rgb)
                lum = sum(f * ((v/255 + .055)/1.055)**2.4
                          for f, v in zip((.2126, .7152, .0722), rgb))
                svg.append(f'<rect x="{277 + j*100}" y="{top}" width="96" height="39" rx="4" fill="{color}"/>')
                text(325 + j*100, top+27, f"{v:.1f}%", 20,
                     "#ffffff" if lum < .18 else "#030b12", False, "middle")
            text(1030, top+27, f'{row["mean_pct"]:.1f}%', 20, bold=True, anchor="middle")
    text(25, 672, "C434   ·   Dense, level 2   ·   Concurrent time is split across active kernels. Other work and gaps are omitted.",
         18, "#4d6173")
    svg.append("</svg>")
    return "\n".join(svg) + "\n"

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--traces", type=Path, help="folder with 8a2_L200.sqlite etc.")
    ap.add_argument("--out", type=Path, required=True, help="new or empty output directory")
    args = ap.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    require(not any(out.iterdir()), "use an empty output directory")
    inputs = HERE
    if args.traces:
        trace_data(args.traces, out)
        inputs = out
    source = read(HERE / "warm.csv")
    warm = {key(r): r for r in source}
    require(len(source) == len(warm) == 14, "expected 14 timings")
    for r in warm.values():
        require(abs((float(r["call2_ms"])+float(r["call3_ms"]))/2-float(r["warm_ms"])) < .001,
                "timing is not the two-call warm mean")
    for trials in ("split-trials.csv", "split-neighbors.csv"):
        check_split_labels(read(HERE / trials))
    pairs = read(inputs / "pairs.csv")
    joins = fork_summary(pairs)
    costs = [1 - row["producer_tail_ms"] / float(warm[8, row["tokens"]]["warm_ms"]) for row in joins]
    print(f"Fixed-grid tail-only scenario +{100*(1/geomean(costs + [1])-1):.4f}%")
    write(out / "fork.csv", joins)
    write(out / "screen.csv", split_screen(pairs))
    write(out / "roofline.csv", roofline(read(inputs / "shapes.csv")))
    levers = leverage(warm, read(inputs / "windows.csv"))
    write(out / "leverage.csv", levers)
    (out / "budget.svg").write_text(budget_svg(levers), encoding="utf-8")


if __name__ == "__main__":
    main()

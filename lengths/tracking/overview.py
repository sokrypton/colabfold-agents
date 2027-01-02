"""Check timings at 21 lengths and render the transfer comparison."""

import argparse
import csv
import io
import math
from pathlib import Path
from statistics import geometric_mean

from checkpoint import BITS, PANELS, latest, modes

HERE = Path(__file__).resolve().parent
RELEASES = {bits: latest(bits) for bits in BITS}
RELEASE = (RELEASES[8] if RELEASES[8] == RELEASES[16]
           else f"8-bit {RELEASES[8]}   ·   16-bit {RELEASES[16]}")
CENTERS = range(200, 1401, 200)
INK, SUB, GRID = "#102D43", "#456176", "#DFE8EC"
COLORS = {8: "#007665", 16: "#6537BD"}
BANDS = (("200–499", 200, 499), ("500–1,400", 500, 1400), ("All lengths", 200, 1400))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def points():
    rows = []
    for tag in dict.fromkeys(RELEASES.values()):
        path = HERE.parent / tag.lower() / "comparison.csv"
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                bits = int(row["precision_bits"])
                check(bits in modes(tag), f"Wrong precision for {tag}")
                if tag == RELEASES[bits]:
                    rows.append(row)
    data, jobs, stock = {}, {}, {}
    times = {"stock": stock, 8: {}, 16: {}}
    for r in rows:
        bits, center, n = map(int, (r["precision_bits"], r["center"], r["tokens"]))
        panel = r["panel"]
        key = bits, panel, center
        check(key not in data, f"Repeated measurement {key}")
        check(bits in BITS and center in CENTERS and panel in PANELS, f"Unexpected panel {key}")
        check(200 <= n <= 1400 and -100 <= n - center < 100, f"Outside band {key}")
        check((panel == "standard") == (n == center), f"Unexpected benchmark size {key}")
        check(jobs.setdefault((panel, center), n) == n, f"Unpaired lengths at {key}")
        base, time = float(r["stock_ms"]), float(r["warm_ms"])
        check(math.isfinite(base) and math.isfinite(time) and min(base, time) > 0, f"Bad time {key}")
        check(stock.setdefault(n, base) == base, f"Different stock runs for {n}")
        check(abs(base / time - float(r["speedup"])) <= 1e-8, f"Wrong speedup {key}")
        data[key] = n, base / time
        times[bits][n] = time
    check(len(data) == 42 and len(stock) == 21, "Need 21 distinct lengths in both precisions")
    return data, times


def summarize(data):
    summary = {}
    for bits in BITS:
        for label, low, high in BANDS:
            seen, other = [], []
            for (k, panel, center), (n, ratio) in data.items():
                if k == bits and low <= n <= high:
                    (seen if panel == "standard" else other).append(ratio)
            check(len(other) == 2 * len(seen), "Each band needs both draws")
            a, b = geometric_mean(seen), geometric_mean(other)
            summary[bits, label] = a, b, 100 * (b / a - 1)
    return summary


def time_gaps(times):
    """Split the speedup gap into candidate and stock timing deviations."""
    out = []
    for bits in BITS:
        for n in sorted(set(times[bits]) - set(CENTERS)):
            a = max(k for k in CENTERS if k < n)
            b = min(k for k in CENTERS if k > n)
            w = math.log(n / a) / math.log(b / a)

            def fitted(precision):
                t = times[precision]
                return t[a] ** (1 - w) * t[b] ** w

            stock, warm = times["stock"][n], times[bits][n]
            ref, expected = fitted("stock"), fitted(bits)
            warp_cost = warm - expected
            stock_effect = expected * (1 - stock / ref)
            gap = warm - stock / (ref / expected)
            check(math.isclose(gap, warp_cost + stock_effect, abs_tol=1e-8), "Inconsistent gap")
            out.append(dict(release=RELEASES[bits], precision_bits=bits, tokens=n, lower_tokens=a, upper_tokens=b,
                            stock_ms=stock, fitted_stock_ms=f"{ref:.4f}", warm_ms=warm,
                            fitted_warm_ms=f"{expected:.4f}", stock_pct=f"{100*(stock/ref-1):.5f}",
                            warp_pct=f"{100*(warm/expected-1):.5f}", warp_difference_ms=f"{warp_cost:.4f}",
                            stock_effect_ms=f"{stock_effect:.4f}", gap_ms=f"{gap:.4f}"))
    check(len(out) == 28, "Incomplete extra lengths")
    return out


def sync_gaps(rows, verify):
    path = HERE / "time-fit.csv"
    table = io.StringIO()
    writer = csv.DictWriter(table, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    if verify:
        check(path.read_text() == table.getvalue(), "Stale time-fit.csv")
    else:
        path.write_text(table.getvalue())


def render_times(rows):
    import matplotlib.pyplot as plt

    points = {}
    for row in rows:
        n, b = row["tokens"], row["precision_bits"]
        points[0, n] = float(row["stock_pct"])
        points[b, n] = float(row["warp_pct"])
    lengths = sorted(n for b, n in points if b == 0)
    extent = max(8, math.ceil(max(map(abs, points.values())))) * 1.46
    fig = plt.figure(figsize=(13.8, 6.9), facecolor="white")
    fig.text(.037, .924, "Warm time at the 14 extra lengths", color=INK, weight="bold", fontsize=20)
    fig.text(.963, .928, RELEASE + "   /   H100 SXM", color=SUB, ha="right", fontsize=13)
    fig.text(.037, .862, "Each run compared with its own curve between the nearest benchmark sizes.",
             fontsize=13, color=SUB)
    fig.text(.088, .79, "Tokens", color=SUB, ha="right", weight="bold", fontsize=12)
    for b, left, label, color in [(0, .11, "Dec 8 stock", "#5F7889"), (8, .405, "WARP  8-bit", COLORS[8]),
                                  (16, .70, "WARP  16-bit", COLORS[16])]:
        ax = fig.add_axes([left, .105, .26, .652])
        ax.set_axis_off()
        ax.set_ylim(len(lengths)-.5, -.5)
        ax.set_xlim(-extent, extent)
        ax.axvline(0, color="#C4D4DC", lw=1, zorder=0)
        fig.text(left+.13, .79, label, fontsize=13, color=color, ha="center", weight="bold")
        for i, n in enumerate(lengths):
            v = points[b, n]
            ax.barh(i, v, height=.54, color=color)
            side = -1 if v < 0 else 1
            txt = f"{v:+.1f}%".replace("-", "−") if abs(v) >= .05 else "0.0%"
            ax.text(v+side*extent*.038, i, txt, fontsize=10.8, color=color, va="center",
                    ha="left" if side == 1 else "right")
            if b == 0:
                ax.text(-extent*1.17, i, f"{n:,}", color=INK, va="center", ha="right", fontsize=11.1)
            if i and n // 200 != lengths[i-1] // 200:
                ax.axhline(i-.5, color=GRID, lw=.9)
    fig.text(.037, .036, "Left of zero is faster than expected. Right is slower. Each bar uses the mean of calls 2 and 3.",
             color=SUB, fontsize=11.5)
    fig.savefig(HERE / "ob0-time-fit.png", dpi=150, facecolor="white")
    plt.close(fig)


def render(data, summary):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FuncFormatter, MaxNLocator

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.unicode_minus": False})
    fig = plt.figure(figsize=(13.6, 7.05), facecolor="white")

    def label(x, y, s, size=12, color=SUB, bold=False, align="left"):
        fig.text(x, y, s, va="center", ha=align, color=color, fontsize=size,
                 weight="bold" if bold else "normal")

    label(.045, .931, "OpenBind-0 speedup by input length", 23, INK, True)
    label(.045, .863, f"H100 SXM   ·   {RELEASE}   ·   Relative to Dec 8 stock at each length", 12)
    for x, text, face, edge in [(.684, "Benchmark", "white", SUB), (.835, "Other lengths", INK, INK)]:
        fig.add_artist(Line2D([x], [.931], transform=fig.transFigure, marker="o",
                              markersize=9, markerfacecolor=face, markeredgecolor=edge, markeredgewidth=1.6))
        label(x+.015, .931, text, 12, INK)

    for i, bits in enumerate(BITS):
        color, left = COLORS[bits], .045 + .485 * i
        label(left, .775, f"{bits}-bit", 17, color, True)
        ax = fig.add_axes([left + .047, .408, .375, .308])
        series = sorted((n, y, p == "standard") for (b, p, _), (n, y) in data.items() if b == bits)
        ax.axvspan(175, 500, color=color, alpha=.055, linewidth=0)
        ax.set_axisbelow(True)
        ax.grid(axis="y", linewidth=.9, color=GRID)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(length=0, pad=8, labelsize=11, colors=SUB)
        for official in (True, False):
            x, y = zip(*[(n, y) for n, y, std in series if std == official])
            if official:
                ax.plot(x, y, color="#B9C9D2", linewidth=1.6, marker="o", markersize=9,
                        markerfacecolor="white", markeredgewidth=1.55, markeredgecolor="#6B8595")
            else:
                ax.scatter(x, y, color=color, s=60, edgecolors="white", linewidths=1, zorder=4)
        ax.set_xlim(165, 1430)
        ax.margins(y=.085)
        ax.set_xticks(list(CENTERS), labels=[f"{n:,}" for n in CENTERS])
        ax.set_xlabel("Tokens", labelpad=8, fontsize=11, color=SUB)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5, steps=[1, 2, 2.5, 4, 5, 10]))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:g}×"))
        for x, name in [(0, "Tokens"), (.206, "Benchmark"), (.332, "Other lengths"), (.425, "Gap")]:
            label(left+x, .267, name, 11, align="right" if x else "left")
        for j, (band, _, _) in enumerate(BANDS):
            a, b, gap = summary[bits, band]
            y = .204 - .065*j
            if j == 2:
                fig.add_artist(Line2D([left, left+.425], [y+.033]*2, transform=fig.transFigure,
                                      color=GRID, linewidth=1.3))
            label(left, y, band, 12, INK, j == 2)
            label(left+.206, y, f"{a:.3f}×", 12, INK, j == 2, "right")
            label(left+.332, y, f"{b:.3f}×", 12, color, True, "right")
            label(left+.425, y, f"{gap:+.1f}%".replace("-", "−"), 12, INK, j == 2, "right")
    fig.savefig(HERE / "ob0-transfer.png", dpi=155, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate and summarize using only standard Python")
    args = parser.parse_args()
    measurements, timings = points()
    gaps = time_gaps(timings)
    sync_gaps(gaps, args.check)
    report = summarize(measurements)
    for (bits, label), (a, b, gap) in report.items():
        print(f"{bits:2} bit  {label:12}  benchmark {a:.5f}  other {b:.5f}  gap {gap:+.3f}%")
    if not args.check:
        render(measurements, report)
        render_times(gaps)

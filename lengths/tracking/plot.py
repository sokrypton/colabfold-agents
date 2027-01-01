"""Plot dense OpenBind-0 checks. Run track.py first. Requires Matplotlib."""
from pathlib import Path
import csv
import math
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MaxNLocator

from checkpoint import modes

HERE = Path(__file__).resolve().parent
INK, SUB, GRID, GUIDE = "#102D43", "#456176", "#DFE8EC", "#7790A0"
COLORS = {8: "#007665", 16: "#6537BD"}
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.unicode_minus": False})


def records():
    with (HERE / "by-length.csv").open(newline="") as f:
        return list(csv.DictReader(f))


def label(fig, x, y, s, size=12, color=SUB, bold=False, align="left"):
    fig.text(x, y, s, ha=align, va="center", color=color, fontsize=size,
             weight="bold" if bold else "normal")


def rule(fig, x1, x2, y, color=GRID, width=1, style="-"):
    fig.add_artist(Line2D([x1, x2], [y, y], transform=fig.transFigure,
                          color=color, lw=width, ls=style, solid_capstyle="round"))


def blank(ax):
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0, pad=7, labelsize=11, colors=SUB)
    ax.set_axisbelow(True)


def export(fig, name):
    fig.savefig(HERE / (name + ".png"), facecolor="white", dpi=160)
    plt.close(fig)


def checkpoint_ticks(tags):
    """Show every measurement when it fits, then sample evenly including both ends."""
    if len(tags) <= 6:
        return list(range(len(tags)))
    return [round(i * (len(tags) - 1) / 5) for i in range(6)]


def gap_plot():
    """Compare the same two panels within each build, keeping absolute speeds visible."""
    with (HERE / "summary.csv").open(newline="") as f:
        data = list(csv.DictReader(f))
    cells = {(r["release"], int(r["precision_bits"])): r for r in data}
    tags = sorted({key[0] for key in cells}, key=lambda s: int(s[1:]))
    if not tags or len(cells) != len(data) or set(cells) != {(t, b) for t in tags for b in modes(t)}:
        raise ValueError("Expected one comparison for each measured precision")
    all_tags = tags
    floor, ceiling = -2., 0.
    for row in data:
        bench, extra, gap = (float(row[k]) for k in ("standard_speedup", "random_speedup", "random_vs_standard_pct"))
        if not (bench > 0 and extra > 0 and math.isclose(gap, 100 * (extra/bench-1), abs_tol=1e-6)):
            raise ValueError(f"Wrong reference speedup for {row['release']}")
        floor, ceiling = min(floor, gap), max(ceiling, gap)
    step = max(1, math.ceil((ceiling-floor)/5))
    ticks = list(range(math.floor(floor / step)*step, math.ceil(ceiling / step)*step+1, step))
    fig = plt.figure(figsize=(14.4, 5.55))
    label(fig, .043, .911, "Closing the speedup gap", 24, INK, True)
    label(fig, .044, .827, "OpenBind-0   ·   H100 SXM   ·   Dense attention   ·   Same seven extra lengths at every commit", 13)
    label(fig, .955, .909, "Goal   0% gap", 17, INK, True, "right")
    for bits, left in ((8, .043), (16, .527)):
        tags = [t for t in all_tags if (t, bits) in cells]
        idx = checkpoint_ticks(tags)
        color = COLORS[bits]
        label(fig, left, .718, f"{bits}-bit", 17, color, True)
        gap = [float(cells[t,bits]["random_vs_standard_pct"]) for t in tags]
        label(fig, left+.431, .718, f"{tags[-1]}   {gap[-1]:+.2f}%".replace("-", "−"), 16, color, True, "right")
        ax = fig.add_axes([left+.102, .337, .305, .314])
        blank(ax)
        ax.set_yticks(ticks, [f"{i}%".replace("-", "−") for i in ticks])
        ax.set_ylim(ticks[0]-.18*step, ticks[-1]+.18*step)
        ax.set_xlim((-.015, len(tags)-.985) if len(tags)>1 else (-.5,.5))
        ax.yaxis.grid(color=GRID, lw=.85)
        ax.axhline(0, lw=1.7, color=INK, ls=(0,(5,3)))
        ax.set_xticks(idx, [tags[i] for i in idx])
        ax.tick_params(axis="x", pad=7, labelsize=12)
        ax.fill_between(range(len(tags)), gap, 0, color=color, alpha=.075, edgecolor="none")
        ax.plot(range(len(tags)), gap, color=color, lw=3, solid_capstyle="round")
        for key, name, y, c in (("standard_speedup", "Benchmark", .191, SUB),
                                ("random_speedup", "Extra", .13, color)):
            label(fig, left, y, name, 11.5, c, key=="random_speedup")
            for i in idx:
                x = fig.transFigure.inverted().transform(ax.transData.transform((i,0)))[0]
                val = float(cells[tags[i], bits][key])
                label(fig, x, y, f"{val:.3f}×", 12, c, key=="random_speedup", "center")
    rule(fig, .043, .957, .091)
    label(fig, .043, .047, "Gap = extra ÷ benchmark − 1.   Each speedup is a geometric mean against Dec 8 stock.", 11.5)
    label(fig, .957, .047, "Higher is better", 11.5, INK, True, "right")
    export(fig, "ob0-gap")


def random_plot(data):
    series = {}
    for r in data:
        if r["panel"] in ("random", "standard"):
            k = r["release"], int(r["precision_bits"]), r["panel"]
            series.setdefault(k, {})[int(r["tokens"])] = float(r["speedup"])
    tags_by_bits = {b: sorted({t for t, mode, _ in series if mode == b}, key=lambda t: int(t[1:]))
                    for b in COLORS}
    latest = {b: tags[-1] for b, tags in tags_by_bits.items()}
    lengths = sorted(series[latest[8], 8, "random"])
    if len(lengths) != 7 or any(sorted(vals) != lengths for k, vals in series.items() if k[2] == "random"):
        raise ValueError("All random points must use the same seven lengths")
    fig = plt.figure(figsize=(14.4, 8.25))
    label(fig, .049, .934, "OpenBind-0 at seven random lengths", 24, INK, True)
    label(fig, .05, .872, "H100 SXM   ·   Dense attention   ·   Geometric mean speedup over Dec 8 stock", 13)
    rule(fig, .726, .757, .875, GUIDE, 2.3, (0, (4, 3)))
    label(fig, .766, .875, "Bench7", 12, SUB)
    rule(fig, .851, .882, .875, INK, 3)
    label(fig, .891, .875, "Random", 12, INK)
    for bits, x in ((8, .092), (16, .574)):
        tags = tags_by_bits[bits]
        color = COLORS[bits]
        label(fig, x - .042, .784, f"{bits}-bit", 17, color, True)
        ax = fig.add_axes([x, .452, .301, .274])
        blank(ax)
        ax.yaxis.grid(color=GRID, lw=.8)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}×"))
        ax.yaxis.set_major_locator(MaxNLocator(4, steps=[1, 2, 2.5, 5, 10]))
        vals = {}
        for key, style, col, width in (("standard", (0,(4,3)), GUIDE, 2.0),
                                        ("random", "-", color, 3.0)):
            y = [statistics.geometric_mean(series[t, bits, key].values())
                 if (t, bits, key) in series else math.nan for t in tags]
            ax.plot(range(len(tags)), y, ls=style, color=col, lw=width,
                    solid_capstyle="round", marker="o" if len(tags) == 1 else None)
            vals[key] = y
        finite = [v for y in vals.values() for v in y if math.isfinite(v)]
        low, high = min(finite), max(finite)
        pad = max((high-low)*.14, .04)
        ax.set_ylim(low - pad, high + pad)
        ax.set_xlim((-.04, len(tags)-.96) if len(tags)>1 else (-.5,.5))
        idx = checkpoint_ticks(tags)
        ax.set_xticks(idx, [tags[i] for i in idx])
        a, b = vals["random"][-1], vals["standard"][-1]
        gap = (high - low + 2 * pad) * .145
        shift = max(0., (gap - abs(a-b)) / 2) if math.isfinite(b) else 0
        direction = 1 if a >= b else -1
        for val, offset, col in [(a, direction*shift, color), (b, -direction*shift, SUB)]:
            if math.isfinite(val):
                ax.text(1.025, val + offset, f"{val:.3f}×", transform=ax.get_yaxis_transform(),
                        color=col, va="center", ha="left", weight="bold", size=14)
    rule(fig, .05, .95, .36)
    caption = (f"Speedup by length at {latest[8]}" if latest[8] == latest[16]
               else f"Speedup by length    ·    8-bit {latest[8]}    ·    16-bit {latest[16]}")
    label(fig, .05, .303, caption, 15, INK, True)
    label(fig, .949, .303, "Change in speedup since C234", 11.5, SUB, False, "right")
    label(fig, .05, .238, "Tokens", 11.5)
    for j, n in enumerate(lengths):
        x = .219 + .1125*j
        label(fig, x, .238, f"{n:,}", 12, SUB, True, "center")
    for bits, y in ((8,.171), (16,.106)):
        label(fig, .05, y, f"{bits}-bit", 12.5, COLORS[bits], True)
        for j,n in enumerate(lengths):
            x = .219 + .1125*j
            v = series[latest[bits],bits,"random"][n]
            gain = 100 * (v/series["C234",bits,"random"][n]-1)
            label(fig, x-.004, y, f"{v:.2f}×", 12, INK, True, "right")
            label(fig, x+.003, y, f"{gain:+.1f}%", 10.4, COLORS[bits] if gain>=0 else "#A93822")
    label(fig,.05,.038,"Same fixed draw at every checkpoint. One length per band, sampled on Dec 23.",10.5)
    label(fig,.95,.038,"sokrypton/colabfold-agents",10.5,SUB,False,"right")
    export(fig,"ob0-random-lengths")


def long_plot(data):
    rows = {(r["release"], int(r["tokens"]), int(r["precision_bits"])): r
            for r in data if r["panel"] == "long"}
    tags = sorted({k[0] for k in rows}, key=lambda x:int(x[1:]))
    if not tags:
        return
    for t in tags:
        if any((t,n,b) not in rows for n in (2048,4096) for b in COLORS):
            raise ValueError(f"Incomplete long checkpoint {t}")
    shown = tags[-8:]
    count = len(shown)
    height = 5.4 + 1.02 * (count-1)
    fig = plt.figure(figsize=(14.4, height))
    def down(inches):
        return 1 - inches / height
    label(fig,.049,down(.5),"OpenBind-0 at 2,048 and 4,096 tokens",24,INK,True)
    label(fig,.05,down(.98),"H100 SXM   ·   Dense attention   ·   Seconds per warm prediction   ·   Lower is faster",13)
    for bits,x in ((8,.768),(16,.874)):
        rule(fig,x,x+.023,down(.98),COLORS[bits],6)
        label(fig,x+.035,down(.98),f"{bits}-bit",12,COLORS[bits],True)
    y1 = down(1.95)
    y0 = down(height-1.58)
    for n,x in ((2048,.12),(4096,.575)):
        label(fig,x,down(1.62),f"{n:,} tokens",16,INK,True)
        ax=fig.add_axes([x,y0,.346,y1-y0])
        blank(ax)
        ax.xaxis.grid(color=GRID,lw=.9)
        ax.xaxis.set_major_locator(MaxNLocator(4,steps=[1,2,2.5,5,10]))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:f"{v:g} s"))
        peak=max(float(rows[t,n,b]["warm_ms"])/1000 for b in COLORS for t in shown)
        ax.set_xlim(0,peak*1.28)
        ax.set_ylim(-.65,count-.35)
        ax.set_yticks(list(range(count)), shown)
        ax.tick_params(axis="y", pad=13, labelsize=12)
        for i,t in enumerate(shown):
            for b, off in ((8,.182),(16,-.182)):
                seconds=float(rows[t,n,b]["warm_ms"])/1000
                ax.barh(i+off,seconds,height=.242,color=COLORS[b])
                ax.text(seconds+peak*.022,i+off,f"{seconds:.2f} s",va="center",
                        ha="left",color=COLORS[b],size=12,weight="bold")
    rule(fig,.05,.95,down(height-1.03))
    t=shown[-1]
    factors = {b:float(rows[t,4096,b]["warm_ms"])/float(rows[t,2048,b]["warm_ms"]) for b in COLORS}
    label(fig,.05,down(height-.69),
          f"At {t}, doubling length took {factors[8]:.2f}× as long at 8-bit and {factors[16]:.2f}× at 16-bit.",13,INK,True)
    label(fig,.05,down(height-.31),"Mean of two warm calls after one warm-up. Each length has its own time scale.",10.5)
    label(fig,.95,down(height-.31),"sokrypton/colabfold-agents",10.5,SUB,False,"right")
    export(fig,"ob0-long-lengths")


if __name__ == "__main__":
    data = records()
    gap_plot()
    random_plot(data)
    long_plot(data)

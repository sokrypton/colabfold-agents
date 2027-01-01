"""Draw the ranked OpenBind-0 intervals from the two published summary tables."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parent
INK = "#14283c"
GREY = "#536573"
LIMIT = "#ba531b"
BLUE = "#1766a6"
GREEN = "#087669"


def read(name):
    with (ROOT / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def panel():
    rows = [(7.0, "C407   Dense", BLUE, "c407", "dense"),
            (6.0, "C407   Sparse", BLUE, "c407", "sparse"),
            (5.0, "C417   Dense", BLUE, "cx4", "dense"),
            (4.0, "C417   Sparse, CX4", BLUE, "cx4", "sparse"),
            (2.3, "C413   Dense", GREEN, "c413", "dense"),
            (1.3, "C413   Sparse", GREEN, "c413", "sparse"),
            (0.3, "C417   Sparse, late off", GREEN, "late16", None)]
    standard = read("summary.csv")
    late = read("late16-summary.csv")
    for y, label, color, build, mode in rows:
        if mode:
            row, = (r for r in standard if r["build"] == build and r["mode"] == "ranked"
                    and r["scope"] == "reference" and r["comparison"] == mode + "-stock")
        else:
            row, = (r for r in late if r["mode"] == "ranked" and r["reference"] == "stock"
                    and r["scope"] == "all")
        assert row["judged"] == "792" and row["targets"] == "85"
        yield y, label, color, row


def signed(value, digits):
    if value == 0:
        return "0"
    return f"{value:+.{digits}f}".replace("-", "−")


def main():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "text.color": INK})
    fig = plt.figure(figsize=(14, 6.7), facecolor="white")
    fig.text(0.032, 0.911, "OpenBind-0 accuracy against December stock", fontsize=22, weight="bold")
    fig.text(0.032, 0.85, "The dots show changes in top-ranked predictions. Bars give 95% confidence intervals from resampling whole targets.",
             fontsize=13, color=GREY)
    settings = [
        (0.27, "Mean DockQ", ("mean_low", "mean", "mean_high"), 4, -0.02,
         (-0.055, 0.011), [-0.05, -0.04, -0.03, -0.02, -0.01, 0, 0.01]),
        (0.627, "Acceptable share (pp)", ("low_pp", "change_pp", "high_pp"), 2, -2.0,
         (-7.1, 2.9), [-6, -4, -2, 0, 2]),
    ]
    for i, (left, title, keys, digits, limit, xr, ticks) in enumerate(settings):
        ax = fig.add_axes((left, 0.205, 0.261, 0.495))
        ax.set(xlim=xr, ylim=(-0.33, 7.7), yticks=[], xticks=ticks)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, pos, places=0 if i else 2: signed(v, places)))
        ax.tick_params(axis="x", length=0, labelsize=9.7, pad=6, colors=GREY)
        ax.spines[:].set_visible(False)
        for v in ticks:
            if v != limit:
                ax.axvline(v, color="#a3b0bb" if v == 0 else "#edf1f5", linewidth=1)
        ax.axvline(limit, color=LIMIT, linestyle=(0, (4, 3)), linewidth=1.6)
        ax.text(0, 1.094, title, transform=ax.transAxes, fontsize=14, weight="bold")
        ax.text(1.255, 1.094, "Lower bound", transform=ax.transAxes, ha="right",
                fontsize=11.5, color=GREY, weight="bold")
        for y, label, color, r in panel():
            lo, mid, hi = [float(r[k]) for k in keys]
            assert xr[0] < lo <= mid <= hi < xr[1]
            ax.plot([lo, hi], [y, y], color=color, linewidth=2.3, solid_capstyle="round")
            ax.scatter([mid], [y], color=color, s=77, edgecolor="white", linewidth=1.1, zorder=3)
            ax.text(1.24, y, signed(lo, digits), va="center", ha="right",
                    color=color if lo > limit else GREY, fontsize=12,
                    weight="bold" if lo > limit else "normal", transform=ax.get_yaxis_transform())
            if i == 0:
                fig.text(0.072, 0.205 + (y + 0.33) / 8.03 * 0.495, label, va="center", fontsize=12.2)
    for y, name, color in ((5.5, "8-bit", BLUE), (1.3, "16-bit", GREEN)):
        fig.text(0.036, 0.205 + (y + 0.33) / 8.03 * 0.495, name, va="center", ha="center",
                 weight="bold", rotation=90, fontsize=14, color=color)
    fig.add_artist(plt.Line2D([0.032, 0.968], [0.42, 0.42], color="#dfe6eb", linewidth=1))
    fig.text(0.032, 0.079, "Dashed cutoffs", color=LIMIT, weight="bold", fontsize=12)
    fig.text(0.178, 0.079, "The lower bound must exceed −0.02 for mean DockQ and −2 percentage points for acceptable share.", fontsize=12)
    fig.text(0.032, 0.028, "85 stock targets  ·  6 seeds  ·  5 samples per seed  ·  Acceptable means DockQ ≥ 0.23  ·  C417 results use experimental settings.", color=GREY, fontsize=11.3)
    fig.savefig(ROOT / "intervals.png", dpi=140, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()

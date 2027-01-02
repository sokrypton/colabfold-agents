"""Render the WARP sparse supplement from the same history as the web explorer."""

import json
from datetime import datetime, timedelta
from math import isfinite
from pathlib import Path
from zoneinfo import ZoneInfo

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

HERE = Path(__file__).resolve().parent
BOSTON = ZoneInfo("America/New_York")
SERIES = {8: ("#007364", 3.25, 3.87), 16: ("#6740AD", 2.46, 2.61)}


def sparse_points(data):
    """WARP shared one series until C343. Later points in warp are sparse."""
    tracks = {bits: [] for bits in SERIES}
    for row in data["warp"]:
        release = int(row["name"].removeprefix("C"))
        if release < 344:
            continue
        bits = int(row["precision"].removesuffix("-bit"))
        time = datetime.fromisoformat(row["time"].replace("Z", "+00:00")).astimezone(BOSTON)
        speed = float(row["speedup"])
        history = tracks[bits]
        if not isfinite(speed) or speed <= 0:
            raise ValueError(f"Invalid speed at C{release}")
        if history and (release <= history[-1][0] or time <= history[-1][1]):
            raise ValueError(f"Out-of-order measurement at C{release}")
        history.append((release, time, speed))
    for bits, rows in tracks.items():
        if not rows or rows[0][0] != 344:
            raise ValueError(f"Missing C344 measurement in {bits}-bit")
    return tracks


def draw(tracks, path):
    ink, muted = "#142335", "#4C6177"
    fig = Figure(figsize=(11.6, 5.7), facecolor="white")
    FigureCanvasAgg(fig)
    ax = fig.add_axes([.09, .20, .72, .59])
    fig.text(.037, .902, "OpenBind-0 sparse attention", fontsize=22,
             weight="bold", color=ink)
    fig.text(.039, .846, "Warm speedup over December 8 stock on one H100 SXM",
             fontsize=11, color=muted)
    start = min(v[0][1] for v in tracks.values()).replace(hour=0, minute=0, second=0)
    end = max(v[-1][1] for v in tracks.values())
    ticks = [start + timedelta(days=i) for i in range((end - start).days + 1)]
    ax.set_xlim(start, end)
    ax.set_ylim(2.30, max(4, max(y for v in tracks.values() for _, _, y in v) + .08))
    stride = max(1, (len(ticks) + 5) // 6)
    ax.set_xticks(ticks[::stride], [t.strftime("%b %-d") for t in ticks[::stride]])
    levels = [2.5, 3, 3.5, 4]
    ax.set_yticks(levels, [f"{v:g}×" for v in levels])
    ax.tick_params(colors=muted, length=0, labelsize=11, pad=9)
    for spine in ax.spines.values():
        spine.set_visible(False)
    for bits, (color, original, goal) in SERIES.items():
        rows = tracks[bits]
        for level, name in ((original, "Original goal"), (goal, "New goal")):
            ax.axhline(level, color=color, alpha=.40, ls=(0, (5, 4)), lw=1.05, zorder=1)
            ax.text(.32, level, f"{name} {level:.2f}×", transform=ax.get_yaxis_transform(),
                    va="center", fontsize=10, weight="normal", color=color, zorder=2,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.8})
        ax.plot([t for _, t, _ in rows], [y for _, _, y in rows], color=color,
                lw=2.9, solid_capstyle="round", solid_joinstyle="round", zorder=3)
        release, _, y = rows[-1]
        ax.text(1.03, y, f"{bits}-bit  {y:.3f}×", transform=ax.get_yaxis_transform(),
                va="center", color=color, fontsize=12, weight="bold")
        ax.annotate(f"C{release}", xy=(1.03, y), xycoords=ax.get_yaxis_transform(),
                    xytext=(0, -17), textcoords="offset points", color=muted, fontsize=10)
    fig.text(.04, .047, "Commit time in Boston", color=muted, fontsize=10.5)
    fig.text(.962, .047, "Single-chain speed only   ·   Complex accuracy under review",
             ha="right", color=muted, fontsize=10.5)
    fig.savefig(path, dpi=180)


if __name__ == "__main__":
    source = HERE.parent / "docs" / "data.json"
    draw(sparse_points(json.loads(source.read_text(encoding="utf-8"))),
         HERE / "ob0-sparse.png")

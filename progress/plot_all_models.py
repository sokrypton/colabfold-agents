"""Draw faster-all-models.png from faster-all-models.csv: python3 progress/plot_all_models.py (needs matplotlib).
Add a row per model and precision when a new `faster` is measured. The newest row of each pair is drawn."""
import csv, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
INK, SOFT, GRID = "#10263f", "#4a5b70", "#e3e9ef"
HUE = {"16-bit": ("#007085", "#a9ced6"), "8-bit": ("#b3224f", "#ebb9c8")}
rows = list(csv.DictReader(open(os.path.join(HERE, "faster-all-models.csv"))))
last = {}
for r in rows:
    k = (r["model"], r["precision"])
    if k not in last or r["measured"] >= last[k]["measured"]: last[k] = r
num = lambda r, c: float(r[c]) if r and r[c] else None
def share(m):       # how much of the paper's speedup is reached, the mean of the precisions it reports; no figure: last
    s = [num(last.get((m, p)), "speedup") / num(last[(m, p)], "paper") for p in HUE if num(last.get((m, p)), "paper")]
    return sum(s) / len(s) if s else -1
models = sorted({m for m, _ in last}, key=lambda m: (share(m), m))
day = max(r["measured"] for r in last.values()); commits = [r["commit"] for r in last.values() if r["measured"] == day]
newest = {"measured": day, "commit": max(commits, key=commits.count)}      # (the commit most bars were measured on)
xmax = 5.2; OURS, PAPER = xmax + 0.86, xmax + 1.68      # (the two columns of numbers, right of the bars)

plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": SOFT})
fig, axes = plt.subplots(1, 2, figsize=(13, 7.4), sharey=True, dpi=200)
fig.subplots_adjust(left=0.185, right=0.975, top=0.765, bottom=0.165, wspace=0.07)
for ax, (p, (full, pale)) in zip(axes, HUE.items()):
    for y, m in enumerate(models):
        r = last.get((m, p)); v, t = num(r, "speedup"), num(r, "paper")
        if v is None: continue
        if r["accuracy"] == "untested": ax.barh(y, v, height=0.5, color="white", edgecolor=full, hatch="////", lw=0, zorder=2)
        else: ax.barh(y, v, height=0.5, color=pale if r["accuracy"] == "miss" else full, zorder=2)
        if t: ax.plot([t, t], [y - 0.34, y + 0.34], color=INK, lw=2.6, solid_capstyle="butt", zorder=4)
        ax.text(OURS, y, f"{v:.2f}×", va="center", ha="right", fontsize=12, fontweight="bold", color=INK)
        ax.text(PAPER, y, f"{t:.2f}×" if t else "–", va="center", ha="right", fontsize=12, color=SOFT)
        if r["paper_note"]: ax.text(PAPER + 0.02, y, "†", va="center", ha="left", fontsize=12, color=SOFT)
    top = len(models) - 0.28
    ax.text(OURS, top, "Ours", ha="right", va="bottom", fontsize=11, fontweight="bold", color=INK)
    ax.text(PAPER, top, "Paper", ha="right", va="bottom", fontsize=11, color=SOFT)
    ax.set_xlim(0, PAPER + 0.02); ax.set_ylim(-0.6, len(models) - 0.4)
    ax.set_xticks(range(6)); ax.set_xticklabels([f"{k}×" for k in range(6)], fontsize=11, color=SOFT)
    ax.set_yticks(range(len(models))); ax.set_yticklabels(models, fontsize=12.5, color=INK)
    ax.grid(axis="x", color=GRID, lw=1, zorder=0); ax.set_axisbelow(True); ax.tick_params(length=0)
    for s in ax.spines.values(): s.set_visible(False)
    ax.axvline(0, color="#b7c3cf", lw=1.2, zorder=3)
    ax.set_title(p, loc="left", fontsize=15, fontweight="bold", color=INK, pad=12)
fig.text(0.03, 0.94, "Speedup on every model: faster branch and paper", fontsize=21, fontweight="bold", va="center")
fig.text(0.03, 0.89, "One warm prediction on H100 SXM. 1× is December 8 stock (28175e1d). Geometric mean over lengths.", fontsize=12, color=SOFT, va="center")
fig.text(0.975, 0.94, newest["measured"], fontsize=12, color=SOFT, ha="right", va="center")
fig.text(0.975, 0.89, "faster " + newest["commit"], fontsize=12, color=SOFT, ha="right", va="center")
fig.legend(handles=[Line2D([], [], color=INK, lw=2.6, marker="|", markersize=13, markeredgewidth=2.6, linestyle="none", label="Paper, Table S4"),
                    Patch(color="#6b7a8a", label="Ours, fastest measured setting"), Patch(color="#c9d1d9", label="Ours, accuracy limit not met yet"),
                    Patch(facecolor="white", edgecolor="#6b7a8a", hatch="////", lw=0, label="Ours, accuracy not tested yet")],
           loc="lower center", bbox_to_anchor=(0.5, 0.058), ncol=4, frameon=False, fontsize=11, columnspacing=1.6, labelcolor=INK)
fig.text(0.5, 0.032, "200–1,400 tokens (ESMFold2 models to 1,000). † The paper reuses its 16-bit version for this 8-bit figure. A dash means no figure.", fontsize=10.5, color=SOFT, ha="center")
old = sorted({(r["model"], r["commit"]) for r in last.values() if r["commit"] != newest["commit"]})     # (bars another commit measured)
if old: fig.text(0.5, 0.010, "Measured on another commit: " + ", ".join(f"{m} ({c})" for m, c in old) + ".", fontsize=10.5, color=SOFT, ha="center")
fig.savefig(os.path.join(HERE, "faster-all-models.png"), facecolor="white")

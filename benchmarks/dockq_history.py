"""Read complete OpenBind-0 stock comparisons, with trials separate from releases."""
import csv
import io
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SXM = ROOT / "ob0-sparse-replay/sxm"
HISTORY = ROOT / "ob0-dockq-stock.csv"


def read(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def stock_reference():
    old = {(r["target"], r["chain_1"], r["chain_2"], int(r["seed"])):
           (int(r["stock_sample"]), float(r["stock"]))
           for r in read(ROOT / "ob0-dockq-c338-c340.csv") if r["stock"]}
    reference = {}
    for r in read(SXM / "scores.csv"):
        if r["build"] != "stock":
            continue
        key = r["target"], r["chain1"], r["chain2"], int(r["seed"])
        winner = max(range(5), key=lambda i: float(r[f"rank{i}"]))
        require(winner == int(r["winner"]) and key not in reference, "Bad stock ranking or duplicate")
        reference[key] = (winner, float(r[f"q{winner}"]))
    require(old == reference and len(reference) == 792, "Stock samples or scores changed")
    require(len({k[0] for k in old}) == 85 and len({k[:3] for k in old}) == 132
            and {k[3] for k in old} == set(range(50, 56)), "Stock panel mismatch")
    require(sum(score >= .23 for _, score in old.values()) == 518, "Stock hit count changed")
    return reference


def recent():
    # C417 plus CX4, including the 16-bit override, is an experimental build.
    builds = {"c407": ("C407", 8, "release"), "c413": ("C413", 16, "release"),
              "cx4": ("C417", 8, "trial")}
    rows = read(SXM / "summary.csv")
    for r in rows:
        if (r["mode"], r["scope"]) != ("ranked", "reference") or r["comparison"] == "sparse-dense":
            continue
        arm, reference = r["comparison"].split("-")
        require(reference == "stock" and arm in ("sparse", "dense"), "Non-stock comparison")
        name, bits, kind = builds[r["build"]]
        mode = "sparse CX4" if arm == "sparse" and kind == "trial" else arm
        yield name, bits, kind, mode, r, "summary.csv"
    late, = (r for r in read(SXM / "late16-summary.csv")
             if (r["reference"], r["scope"], r["mode"]) == ("stock", "all", "ranked"))
    yield "C417", 16, "trial", "sparse, late off", late, "late16-summary.csv"


def history(check):
    reference = stock_reference()
    stock_mean = sum(v[1] for v in reference.values()) / len(reference)
    rows = []

    def add(tag, bits, kind, setting, matched, src, dockq, share):
        for low, center, high in (dockq, share):
            require(all(map(math.isfinite, (low, center, high))) and low <= center <= high,
                    f"Bad interval at {tag}")
        require(-1 <= dockq[0] and dockq[2] <= 1 and -100 <= share[0] and share[2] <= 100,
                f"Bad units at {tag}")
        require(bits in (8, 16) and tag.startswith("C") and tag[1:].isdigit(), "Bad series key")
        rows.append(dict(commit=tag, precision_bits=bits, kind=kind, setting=setting,
                         targets=85, interfaces=132, seeds=6, matched=matched, judged=792,
                         mean=dockq[1], mean_low=dockq[0], mean_high=dockq[2],
                         change_pp=share[1], low_pp=share[0], high_pp=share[2],
                         mean_clears=dockq[0] > -.02, share_clears=share[0] > -2,
                         source=src))

    for r in read(ROOT / "ob0-dockq-history.csv"):
        if r["track"] != "main":
            continue
        require(tuple(int(r[k]) for k in ("targets", "interfaces", "seeds", "matched"))
                == (85, 132, 6, 792), "Unexpected historical panel")
        mean = tuple(float(r[k]) for k in ("mean_low", "mean_change", "mean_high"))
        share = tuple(float(r[k]) for k in ("share_low_pp", "share_change_pp", "share_high_pp"))
        require(math.isclose(stock_mean, float(r["stock_mean"]), abs_tol=1e-10)
                and math.isclose(float(r["candidate_mean"]) - stock_mean, mean[1], abs_tol=2e-10),
                "Different historical baseline")
        kind = "partly reused" if r["setting"] in ("C349", "C352") else "historical"
        add(r["setting"], int(r["precision_bits"]), kind, "main", 792, "ob0-dockq-history.csv", mean, share)

    for tag, bits, kind, setting, r, source in recent():
        require((r["targets"], r["judged"], r["hits_before"]) == ("85", "792", "518"),
                f"Expected all six seeds against stock at {tag}")
        matched = int(r["paired"])
        require(matched == (774 if tag == "C407" else 792), f"Unexpected coverage at {tag}")
        mean = tuple(float(r[k]) for k in ("mean_low", "mean", "mean_high"))
        share = tuple(float(r[k]) for k in ("low_pp", "change_pp", "high_pp"))
        require(math.isclose(share[1], 100 * (int(r["hits_after"]) - 518) / 792, abs_tol=1e-9),
                f"Bad acceptable share at {tag}")
        add(tag, bits, kind, setting, matched, f"ob0-sparse-replay/sxm/{source}", mean, share)

    # Only the ranked dense selection enters history. The five-sample mean is a secondary check.
    source = "ob0-dense-c434/summary.csv"
    [r] = [row for row in read(ROOT / source) if row["selection"] == "ranked"]
    require((r["commit"], r["precision_bits"], r["setting"]) == ("C434", "8", "dense")
            and (r["targets"], r["interfaces"], r["seeds"], r["matched"], r["judged"])
            == ("85", "132", "6", "792", "792"), "Wrong C434 build or coverage")
    mean = tuple(float(r[k]) for k in ("mean_low", "mean", "mean_high"))
    share = tuple(float(r[k]) for k in ("low_pp", "change_pp", "high_pp"))
    require(math.isclose(stock_mean, float(r["stock_mean"]), abs_tol=1e-10)
            and math.isclose(float(r["dense_mean"]) - stock_mean, mean[1], abs_tol=2e-10)
            and r["hits_before"] == "518"
            and math.isclose(share[1], 100 * (int(r["hits_after"]) - 518) / 792, abs_tol=1e-9),
            "Unexpected C434 reference or change")
    add("C434", 8, "release", "dense", 792, source, mean, share)
    require(rows[-1]["mean_clears"] == (r["mean_clears"] == "True")
            and rows[-1]["share_clears"] == (r["share_clears"] == "True"), "C434 verdict mismatch")

    def key(r):
        return int(r["commit"][1:]), r["precision_bits"], r["kind"], r["setting"]

    require(len({key(r) for r in rows}) == len(rows), "Duplicate comparison")
    rows.sort(key=key)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f"{v:.10f}" if isinstance(v, float) else v for k, v in row.items()})
    payload = buf.getvalue().encode()
    if check:
        require(HISTORY.read_bytes() == payload, f"Regenerate {HISTORY.name}")
    else:
        HISTORY.write_bytes(payload)
    return rows


def draw_history(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    colors = {8: "#BA2050", 16: "#087498"}
    ink, sub, grid = "#102D43", "#49647A", "#DFE8EC"
    limit = "#B14C18"
    newer = [r for r in rows if r["kind"] in ("release", "trial")]
    newer.sort(key=lambda r: (-int(r["commit"][1:]), r["precision_bits"], r["setting"]))
    earlier = {(r["commit"], r["precision_bits"]): r for r in rows if r["setting"] == "main"}
    n = len(newer)
    # Leave the text at the same size when another measured release is added.
    height = 7.4 + .45 * n
    fig = plt.figure(figsize=(14.4, height))

    def label(x, y, text, size=12, color=sub, bold=False, align="left"):
        fig.text(x, 1-y/height, text, ha=align, va="center", color=color, size=size,
                 weight="bold" if bold else "normal")

    def rule(y, color=grid):
        fig.add_artist(Line2D([.037, .963], [1-y/height] * 2, color=color, lw=1,
                              transform=fig.transFigure))

    def number(value, digits):
        return f"{value:+.{digits}f}".replace("-", "−") if value else "0"

    def dot(ax, x, y, bit):
        ax.plot(x, y, "o" if bit == 8 else "s", color=colors[bit],
                ms=9, markeredgecolor="white", markeredgewidth=1.1, zorder=3)

    def axes(left, top, width, h):
        ax = fig.add_axes([left, 1-(top+h)/height, width, h/height])
        ax.tick_params(axis="both", colors=sub, labelsize=11.5, length=0, pad=6)
        for spine in ax.spines.values():
            spine.set_visible(False)
        return ax

    def guides(ax, ticks, boundary, digits, horizontal=False):
        line, set_ticks, labels = ((ax.axhline, ax.set_yticks, ax.get_yticklabels) if horizontal
                                    else (ax.axvline, ax.set_xticks, ax.get_xticklabels))
        set_ticks(ticks, [number(t, digits) for t in ticks])
        for t, text in zip(ticks, labels()):
            color = limit if t == boundary else ("#89A2B3" if t == 0 else grid)
            line(t, color=color, lw=1.25 if t in (0, boundary) else .85,
                 ls="--" if t == boundary else "-", zorder=0)
            if t == boundary:
                text.set_color(limit)
                text.set_weight("bold")

    label(.037, .40, "OpenBind-0 accuracy by commit", 24, ink, True)
    label(.871, .40, "●  8-bit", 14, colors[8], True, "right")
    label(.963, .40, "■  16-bit", 14, colors[16], True, "right")
    label(.038, .86, "Top-ranked sample vs Dec 8 stock   ·   85 complexes   ·   6 seeds   ·   95% intervals   ·   Higher is better", 13)
    rule(1.19)
    for x, text in ((.037, "Build"), (.155, "Setting"), (.333, "Mean DockQ change"),
                    (.665, "Acceptable share change  (pp)")):
        label(x, 1.55, text, 13, ink, True)
    h, top = n * .45, 1.84
    rule(top)
    for i, r in enumerate(newer):
        y = top + (i+.5)*.45
        bit = r["precision_bits"]
        if i and r["commit"] != newer[i-1]["commit"]:
            rule(top + i*.45)
        name = r["commit"] + (" trial" if r["kind"] == "trial" else "")
        label(.037, y, name, 12, ink, True)
        label(.155, y, str(bit) + "-bit " + r["setting"], 12, colors[bit], True)
    for left, right, center, low, high, scale, precision in (
            (.333, .623, "mean", "mean_low", "mean_high", .02, 4),
            (.665, .963, "change_pp", "low_pp", "high_pp", 2, 2)):
        ax = axes(left, top, .216, h)
        ax.set_yticks([])
        ax.set_ylim(n-.5, -.5)
        a = min(-3, math.floor(min(r[low] for r in newer)/scale))
        z = max(1, math.ceil(max(r[high] for r in newer)/scale))
        ax.set_xlim((a-.08)*scale, (z+.08)*scale)
        guides(ax, [j*scale for j in range(a,z+1)], -scale, 2 if scale < 1 else 0)
        for i, r in enumerate(newer):
            bit = r["precision_bits"]
            ax.plot([r[low],r[high]], [i,i], color=colors[bit], lw=2.4, solid_capstyle="round")
            dot(ax, r[center], i, bit)
            label(right, top + (i+.5)*.45, number(r[center], precision), 12, ink, True, "right")
    y = top + h
    label(.037, y+.59, "The lower bounds must exceed −0.02 DockQ and −2 percentage points for the share at DockQ ≥ 0.23.", 12)
    label(.037, y+.94, "C407 has 774 paired scores. C417 used trial builds. C434’s lower mean bound is −0.020035, just below the limit.", 11.5)
    rule(y+1.27)
    label(.037, y+1.65, "Earlier settings", 17, ink, True)
    label(.963, y+1.65, "Mean DockQ change vs the same stock predictions", 12, sub, False, "right")
    tags = sorted({t for t, _ in earlier}, key=lambda tag: int(tag[1:]))
    ax = axes(.095, y+2.06, .865, 2.4)
    ax.set_xlim(-.5, len(tags)-.5)
    ax.set_ylim(min(-.035, min(r["mean_low"] for r in earlier.values()) - .002),
                max(.02, max(r["mean_high"] for r in earlier.values()) + .002))
    ticks = [-.03, -.02, -.01, 0, .01, .02]
    guides(ax, ticks, -.02, 2, horizontal=True)
    reused = {r["commit"] for r in earlier.values() if r["kind"] == "partly reused"}
    ax.set_xticks(range(len(tags)), [t + ("*" if t in reused else "") for t in tags])
    for i, tag in enumerate(tags):
        bits = [b for b in colors if (tag, b) in earlier]
        for b in bits:
            x = i + (0 if len(bits) == 1 else (-.105 if b == 8 else .105))
            r = earlier[tag, b]
            lo, mid, hi = r["mean_low"], r["mean"], r["mean_high"]
            ax.errorbar(x, mid, [[mid-lo], [hi-mid]], color=colors[b], capsize=5,
                        lw=1.8, capthick=1.7, alpha=.8)
            dot(ax, x, mid, b)
    label(.037, y+5.16, "* C349 and C352 reuse earlier predictions on unchanged inputs. Only measured settings are shown.", 11.5)
    fig.savefig(ROOT.parent / "progress/ob0-dockq-history.png", dpi=160, facecolor="white")
    plt.close(fig)

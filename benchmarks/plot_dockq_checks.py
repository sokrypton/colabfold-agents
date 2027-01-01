"""Plot the OpenBind-0 stock history and the separate 23-complex DockQ comparisons."""
import argparse
import csv
import io
import math
from statistics import fmean

if __package__:
    from . import audit_c407 as fresh
    from .dockq_history import draw_history, history
else:
    import audit_c407 as fresh
    from dockq_history import draw_history, history

schedule = fresh.schedule
panel = schedule.panel
repair = schedule.repair
ROOT = panel.ROOT
NAME = "ob0-dockq-vs-dense"


def samples():
    poses, interfaces = repair.load_panel(ROOT)
    additions = []
    for bits in fresh.BITS:
        prefix, arms = fresh.series(bits)
        additions.append(("samples", arms, fresh.SEEDS, prefix))
    additions.extend((
        ("samples", (schedule.SCHEDULE,), repair.SEEDS, schedule.PREFIX),
        ("dockq-extra", ("8bit_dense", "8bit_spatt"), panel.EXTRA, "ob0-c370"),
    ))
    for suffix, arms, seeds, prefix in additions:
        more, targets = panel.samples(ROOT, suffix, arms, seeds, prefix=prefix)
        panel.require(targets == interfaces and not poses.keys() & more.keys(),
                      "Different target set or duplicate poses")
        poses.update(more)
    panel.require(len(interfaces) == 23 and sum(map(len, interfaces.values())) == 45,
                  "Unexpected panel size")
    return poses, sorted(interfaces)


def difference(a, b, scale=1):
    differences = [(y - x) * scale for x, y in zip(a, b, strict=True)]
    low, high = panel.interval(differences)
    return fmean(differences), low, high


def comparisons():
    poses, targets = samples()
    choices = [
        ("C370", 8, "spatt", "8bit_spatt", panel.SEEDS + panel.EXTRA),
        ("C407", 8, "spatt", "8bit_spatt", fresh.SEEDS),
        ("C370", 8, "toma", "8bit_toma", repair.SEEDS),
        ("C370", 16, "spatt", "16bit_spatt", repair.SEEDS),
        ("C373", 16, "spatt", schedule.OWN, repair.SEEDS),
        ("C374", 16, "spatt", schedule.SCHEDULE, repair.SEEDS),
        ("C407", 16, "spatt", "16bit_spatt", fresh.SEEDS),
        ("C370", 16, "toma", "16bit_toma", repair.SEEDS),
    ]
    for release, bits, flag, candidate, seeds in choices:
        dense = f"{bits}bit_dense"
        arms = [[panel.summarize(poses, arm, t, "rank_selected", seeds)
                 for t in targets] for arm in (dense, candidate)]
        scores = [[fmean(t.means) for t in arm] for arm in arms]
        shares = [[t.share for t in arm] for arm in arms]
        mean, lo, hi = difference(*scores)
        change, a, b = difference(*shares, scale=100)
        row = dict(release=release, precision_bits=bits, option=flag, control=dense,
                   candidate=candidate, targets=len(targets), interfaces=45,
                   seeds=len(seeds), selection="rank_selected",
                   dense_mean=fmean(scores[0]), candidate_mean=fmean(scores[1]),
                   change=mean, lower_95=lo, upper_95=hi,
                   dense_acceptable_pct=100 * fmean(shares[0]),
                   candidate_acceptable_pct=100 * fmean(shares[1]),
                   change_pp=change, lower_95_pp=a, upper_95_pp=b)
        cross_check(row)
        yield row


def cross_check(row):
    """Require agreement with the published per-release tables."""
    tag = row["release"].lower()
    old = tag == "c370"
    bits = row["precision_bits"]
    name = "ob0-c370-current-summary.csv" if old else f"ob0-{tag}-spatt{bits}-summary.csv"
    with (ROOT / name).open(newline="") as f:
        ref, = (r for r in csv.DictReader(f)
                if r["selection"] == "rank_selected"
                and r.get("panel", "all") == "all"
                and int(r.get("precision_bits", bits)) == row["precision_bits"]
                and r["control"] == ("dense" if old else row["control"])
                and r["candidate"] == (row["option"] if old else row["candidate"]))
    for key in ("targets", "interfaces", "seeds", "candidate_mean", "change", "lower_95", "upper_95"):
        panel.require(math.isclose(float(ref[key]), row[key], abs_tol=5.1e-9), f"Mismatch at {tag} {key}")
    if not old:
        # The C374 table includes the previous 16-bit schedule as a control.
        source = "ob0-c374-spatt16" if tag in ("c373", "c374") else f"ob0-{tag}-spatt{bits}"
        with (ROOT / f"{source}-shares.csv").open(newline="") as f:
            share, = (r for r in csv.DictReader(f)
                      if r["selection"] == row["selection"] and r["control"] == row["control"]
                      and r["candidate"] == row["candidate"])
        for key in ("change_pp", "lower_95_pp", "upper_95_pp"):
            panel.require(abs(float(share[key]) - row[key]) < 5.1e-9, f"Mismatch at {tag} {key}")
    prefix = "dense" if old else "control"
    panel.require(abs(float(ref[f"{prefix}_mean"]) - row["dense_mean"]) < 5.1e-9,
                  "Dense mean mismatch")
    for name, key in ((prefix, "dense"), ("candidate", "candidate")):
        rate = float(ref[f"{name}_acceptable_share"])
        panel.require(abs(100 * rate - row[f"{key}_acceptable_pct"]) < 5.1e-7, "Share mismatch")


def record(rows, check):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f"{v:.8f}" if isinstance(v, float) else v for k, v in row.items()})
    path = ROOT / f"{NAME}.csv"
    data = buf.getvalue().encode("utf-8")
    if check:
        panel.require(path.read_bytes() == data, f"Regenerate {path.name}")
    else:
        path.write_bytes(data)


def draw(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    colors = {8: "#007665", 16: "#6537BD"}
    ink, sub, rule = "#102D43", "#456176", "#DFE8EC"
    fig = plt.figure(figsize=(14, 7.5))
    plt.rcParams["axes.unicode_minus"] = False

    def label(x, y, text, size=12, color=sub, bold=False, align="left"):
        fig.text(x, y, text, ha=align, va="center", color=color, size=size,
                 weight="bold" if bold else "normal")

    def line(y):
        fig.add_artist(Line2D([.04, .96], [y, y], color=rule, lw=1,
                              transform=fig.transFigure))

    label(.04, .927, "OpenBind-0 accuracy relative to dense attention", 23, ink, True)
    label(.04, .852, "Top-ranked predictions   ·   23 complexes   ·   45 interfaces   ·   Five samples per seed", 13)
    label(.96, .852, "95% intervals", 12, sub, False, "right")
    label(.04, .76, "Setting", 12, ink, True)
    label(.277, .76, "Seeds", 12, ink, True, "center")
    label(.466, .76, "Change in mean DockQ", 13, ink, True, "center")
    label(.801, .76, "Change in acceptable share", 13, ink, True, "center")
    line(.715)
    bottom, top = .22, .712
    n = len(rows)

    def ordinate(index):
        return top - (index + .5) * (top - bottom) / n

    for i, r in enumerate(rows):
        c = colors[r["precision_bits"]]
        y = ordinate(i)
        label(.04, y, r["release"], 12, ink, True)
        label(.098, y, f'{r["precision_bits"]}-bit', 12, c, True)
        label(.169, y, "--spatt" if r["option"] == "spatt" else "ToMA", 12, ink)
        label(.277, y, str(r["seeds"]), 12, sub, False, "center")
        if i and r["precision_bits"] != rows[i-1]["precision_bits"]:
            line((y + ordinate(i-1)) / 2)

    for left, extent, marks, suffix, places in ((.319, .033, (-.02, 0, .02), "", 4),
                                                 (.656, 8.1, (-6, 0, 6), "_pp", 2)):
        ax = fig.add_axes([left, bottom, .224, top - bottom])
        ax.set_facecolor("none")
        ax.set_xlim(-extent, extent)
        ax.set_ylim(n - .5, -.5)
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_xticks(marks, [(f"{x:+g}".replace("-", "−") if x else "0") +
                              (" pp" if suffix else "") for x in marks])
        ax.tick_params(length=0, pad=5, labelsize=10.5, colors=sub)
        for x in marks:
            ax.axvline(x, lw=1.1, color=rule if x else "#8DA2B2", zorder=0)
        for i, row in enumerate(rows):
            color = colors[row["precision_bits"]]
            a, m, b = [row[k + suffix] for k in ("lower_95", "change", "upper_95")]
            ax.plot([a, b], [i, i], color=color, lw=2.7, solid_capstyle="round")
            ax.plot(m, i, "o", color=color, markersize=9, mec="white", mew=1)
            label(left + .298, ordinate(i), f"{m:+.{places}f}".replace("-", "−"),
                  12, color, True, "right")
    line(.145)
    label(.04, .098, "Each setting uses the dense control at the same precision. An interface counts as acceptable at DockQ ≥ 0.23.", 11.5, ink)
    label(.04, .048, "Each complex has equal weight. Bars show paired bootstrap intervals across complexes. Share changes use percentage points (pp).", 10.5)
    fig.savefig(ROOT / f"{NAME}.png", dpi=160, facecolor="white")
    plt.close(fig)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Verify both CSVs without rendering")
    args = cli.parse_args()
    rows = list(comparisons())
    series = history(args.check)
    record(rows, args.check)
    if not args.check:
        draw(rows)
        draw_history(series)
    print(f"Verified {len(series)} stock comparisons on 85 complexes.")
    print(f"Verified {len(rows)} comparisons across 23 complexes and 45 interfaces.")


if __name__ == "__main__":
    main()

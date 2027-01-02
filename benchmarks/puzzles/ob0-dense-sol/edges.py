"""Recompute warm one-token steps from the C434 GH200 length map. Standard library only."""
import argparse
import csv
import hashlib
import io
from decimal import Decimal as D
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
PHASES = ("trunk", "diffusion", "confidence", "total")
PINS = {
    8: "810218a70c13f624ecbd67d08fa7e0b2aed924b6932bbec236d72594ccd57206",
    16: "bc931bf9f0fab7db16733d59ab2fd5cfb896131b92b42411052a34bc5d9ad8a2",
}


def load(bits):
    file = HERE / f"edges-{bits}.csv"
    text = file.read_text(encoding="utf-8")
    if hashlib.sha256(text.encode()).hexdigest() != PINS[bits]:
        raise ValueError(f"Changed source {file.name}")
    times = {}
    for row in csv.DictReader(io.StringIO(text)):
        n = int(row["tokens"])
        if n in times or not 200 <= n <= 1408:
            raise ValueError(f"Unexpected length {n}")
        v = times[n] = {}
        for phase in PHASES:
            for call in (2, 3):
                value = D(row[f"fold{call}_{phase}_ms"])
                if not (value.is_finite() and value > 0):
                    raise ValueError(f"Invalid time for {bits}-bit at {n}")
                v[call, phase] = value
            v[0, phase] = (v[2, phase] + v[3, phase]) / 2
    if len(times) != 171:
        raise ValueError(f"Missing {bits}-bit data")
    return times


def measure(bits, times):
    for n in sorted(times):
        if n + 1 not in times:
            continue
        a, b = times[n], times[n + 1]
        group = next((str(w) for w in (128, 64, 16) if n % w == 0), "other")
        r = dict(bits=bits, before=n, after=n + 1, boundary=group)
        for phase in PHASES:
            x, y = a[0, phase], b[0, phase]
            r[f"{phase}_delta_ms"] = f"{y - x:.2f}"
            r[f"{phase}_change_pct"] = f"{100 * (y - x) / x:.5f}"
        for call in (2, 3):
            x, y = a[call, "total"], b[call, "total"]
            r[f"call{call}_change_pct"] = f"{100 * (y - x) / x:.5f}"
        yield r


def chart(rows):
    """One panel per precision. Labels give the smaller of two consecutive lengths."""
    samples = [r for r in rows if r["boundary"] in ("128", "64")]
    sets = {bits: [r for r in samples if r["bits"] == bits] for bits in sorted(PINS)}
    w, h = 940, 91 + len(sets) * 262
    left, pitch = 82, 65
    ymax = max(12, int(max(float(r["total_change_pct"]) for r in samples) // 3 + 1) * 3)
    ymin = min(0, int(min(float(r["total_change_pct"]) for r in samples) // 3) * 3)
    ink, grey = "#142C41", "#465E72"
    colors = {"128": "#086970", "64": "#B65420"}
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
         '<title id="title">Cost of one more token in dense OpenBind-0</title>',
         '<desc id="desc">Percent change in warm job time for measured multiples of 64. Each label gives the original length. Results on one GH200.</desc>',
         f'<rect width="{w}" height="{h}" fill="white"/>',
         '<g font-family="DejaVu Sans,Arial,sans-serif">']

    def label(x, y, text, size=13, color=ink, align="start", bold=False):
        wt = 700 if bold else 400
        s.append(f'<text x="{x}" y="{y:.1f}" font-size="{size}" text-anchor="{align}" fill="{color}" font-weight="{wt}">{text}</text>')

    label(18, 28, "Cost of adding one token", 22, bold=True)
    label(18, 52, "Change in warm job time  ·  OpenBind-0  ·  C434  ·  GH200", 14, grey)
    for group, x, name in [("128", 542, "Multiple of 128"), ("64", 715, "Other multiple of 64")]:
        s.append(f'<rect x="{x}" y="17" width="13" height="13" fill="{colors[group]}"/>')
        label(x + 20, 29, name, 14)
    for i, (bits, data) in enumerate(sets.items()):
        def pos(v):
            return 100 + 262 * i + 161 * (ymax - v) / (ymax - ymin)
        label(18, 85 + i * 262, f"{bits}-bit", 16, bold=True)
        for v in range(ymin, ymax + 1, 3):
            y = pos(v)
            stroke = "#99AFBD" if v == 0 else "#E4EBF0"
            s.append(f'<path d="M56 {y:.1f}H916" stroke="{stroke}" stroke-width="1"/>')
            label(45, y + 4, f"{v}%", 12, grey, "end")
        for j, row in enumerate(data):
            x = left + j * pitch
            rate = float(row["total_change_pct"])
            color = colors[row["boundary"]]
            y = pos(rate)
            s.append(f'<rect x="{x - 21}" y="{min(y, pos(0)):.1f}" width="42" height="{abs(y - pos(0)):.1f}" fill="{color}"/>')
            label(x, y - 6 if rate >= 0 else y + 14, f"{rate:.2f}", 13, color, "middle", True)
            label(x, pos(ymin) + 23, f"{row['before']:,}", 13, ink, "middle")
        label(w // 2, pos(ymin) + 50, "Initial length in tokens", 14, grey, "middle")
    s.extend(["</g>", "</svg>"])
    return "\n".join(s) + "\n"


def main(check):
    rows = []
    for bits in sorted(PINS):
        data = list(measure(bits, load(bits)))
        for key, expected in (("128", 7), ("64", 6), ("16", 5), ("other", 20)):
            group = [r for r in data if r["boundary"] == key]
            if len(group) != expected:
                raise ValueError(f"Unexpected number of {key} steps")
            m = median(D(r["total_change_pct"]) for r in group)
            print(f"{bits}-bit {key:>5} {len(group):2d} pairs   median {m:.2f}%")
        rows.extend(data)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    for name, text in [("edges.csv", out.getvalue()), ("edges.svg", chart(rows))]:
        file = HERE / name
        if check:
            if file.read_text(encoding="utf-8") != text:
                raise ValueError(f"Stale {name}")
        else:
            file.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check outputs without writing")
    main(parser.parse_args().check)

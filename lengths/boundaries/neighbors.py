"""Reproduce ORBIT's C439 H100 comparison from 42 matched jobs, using the standard library."""
import argparse
import csv
import hashlib
import io
import math
from pathlib import Path
from statistics import geometric_mean, mean

HERE = Path(__file__).resolve().parent
CENTERS = range(200, 1401, 200)
SHA256 = "9993d67be03d63cb67bb8dde0c7506997b0504ccbc5b48e8f9236c60be72ad9e"


def load():
    raw = (HERE / "neighbors-c439.csv").read_text(encoding="utf-8")
    if hashlib.sha256(raw.encode()).hexdigest() != SHA256:
        raise ValueError("The archived C439 input has changed")
    rows = {}
    for r in csv.DictReader(io.StringIO(raw)):
        k = int(r.pop("bits")), int(r.pop("tokens"))
        if k in rows:
            raise ValueError(f"Duplicate job {k}")
        rows[k] = [float(r[x]) for x in ("A2", "A3", "B2", "B3", "trunk", "diffusion", "confidence")]
    expect = {(b, n + d) for b in (8, 16) for n in CENTERS for d in (-1, 0, 1)}
    if rows.keys() != expect:
        raise ValueError("Incomplete triplets")
    return rows


def compare(rows):
    out = []
    for bits in (8, 16):
        midpoints = []
        orders = {"A": [], "B": []}
        wins = 0
        for n in CENTERS:
            center = rows[bits, n]
            t = mean(center[:4])
            sides = []
            for k in (n - 1, n + 1):
                a = rows[bits, k]
                v = mean(a[:4])
                sides.append(v)
                deltas = [x - y for x, y in zip(a, center)]
                slower = sum(x > 0 for x in deltas[:4])
                out.append(dict(bits=bits, center=n, neighbor=k, center_ms=t, neighbor_ms=v,
                                percent=100 * (v / t - 1), slower_calls=slower, delta_ms=v - t,
                                trunk_ms=deltas[4], diffusion_ms=deltas[5], confidence_ms=deltas[6]))
            midpoints.append(t / math.sqrt(sides[0] * sides[1]))
            wins += t < min(sides)
            for group, first in (("A", 0), ("B", 2)):
                left, mid, right = (mean(rows[bits, k][first:first + 2]) for k in (n - 1, n, n + 1))
                orders[group].append(mid / math.sqrt(left * right))
        print(f"{bits}-bit center vs geometric midpoint    {100 * (geometric_mean(midpoints) - 1):+.3f}%")
        print(f"Faster than both neighbors    {wins} of 7")
        for group, v in orders.items():
            print(f"Order {group}    {100 * (geometric_mean(v) - 1):+.3f}%")
    return out


def plot(results):
    chart = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="490" viewBox="0 0 960 490">',
             '<title>Warm runtime relative to each benchmark length on C439</title>',
             '<desc>ORBIT measured one fewer and one more token in dense 8-bit and 16-bit. '
             'The largest changes are at 401, 801 and 1201 tokens.</desc>',
             '<rect width="100%" height="100%" fill="#fff"/>',
             '<g font-family="DejaVu Sans,sans-serif">']

    def label(x, y, text, size=13, color="#213449", bold=False, anchor="start"):
        chart.append(f'<text x="{x:.1f}" y="{y}" text-anchor="{anchor}" fill="{color}" '
                     f'font-size="{size}" font-weight="{700 if bold else 400}">{text}</text>')

    def rect(x, y, w, h, color):
        chart.append(f'<rect x="{x:.2f}" y="{y}" width="{w:.2f}" height="{h}" fill="{color}"/>')

    gray, blue = "#92a1b3", "#146ea2"
    label(25, 35, "One token either side of the benchmark", 24, bold=True)
    label(25, 62, "Warm runtime change from the center length · H100 SXM · C439", 14)
    for i, key in enumerate(("One fewer", "One more")):
        x = 703 + i * 125
        rect(x, 44, 12, 12, (gray, blue)[i])
        label(x + 19, 55, key, 14)
    for col, bits in enumerate((8, 16)):
        origin = 113 + col * 469
        label(origin - 86, 102, f"{bits}-bit", 18, bold=True)
        for tick in range(6):
            x = origin + 60 * tick
            label(x, 103, f"{tick}%", color="#53667b", anchor="middle")
            rect(x, 117, 1, 337, "#adbac9" if tick == 0 else "#edf1f5")
        for i, n in enumerate(CENTERS):
            y = 140 + i * 48
            label(origin - 24, y + 5, f"{n:,}", 15, bold=True, anchor="end")
            for j, k in enumerate((n - 1, n + 1)):
                p = next(r["percent"] for r in results if r["bits"] == bits and r["neighbor"] == k)
                row = y + 16 * j - 8
                rect(origin + min(p, 0) * 60, row - 5, abs(p) * 60, 10, (gray, blue)[j])
                label(origin + max(p, 0) * 60 + 6, row + 4, f"{p:+.2f}%".replace("-", "−"),
                      color="#4c627a" if j == 0 else blue, bold=j == 1)
    label(25, 479, "Four warm calls per length. Positive values mean the neighbor took longer.", color="#53667b")
    return "\n".join(chart + ["</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    results = compare(load())
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=results[0], lineterminator="\n")
    writer.writeheader()
    for row in results:
        writer.writerow({k: f"{v:.6f}" if isinstance(v, float) else v for k, v in row.items()})
    for file, data in [("neighbors-deltas.csv", buf.getvalue()), ("neighbors.svg", plot(results))]:
        path = HERE / file
        if args.write:
            path.write_bytes(data.encode())
        elif data != path.read_text(encoding="utf-8"):
            raise ValueError(f"Stale output {file}")

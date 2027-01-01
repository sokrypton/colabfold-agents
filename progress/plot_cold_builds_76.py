#!/usr/bin/env python3
"""Render the cf-ef2 release and isolated patch comparisons from their recorded build orders."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
CSV = HERE / 'cold-builds-76.csv'
TARGETS = {
    ('release', 'sm_90a'): 'H100',
    ('isolated', 'sm_90a'): 'H100',
    ('isolated', 'sm_80'): 'A100',
    ('isolated', 'sm_75'): 'T4',
}
BUILDS = {'release': ('n846', 'n848'), 'isolated': ('6cd56ba3a', '6cd56ba3a+EF2')}


def times():
    groups = {k: {} for k in TARGETS}
    sources = set()
    with CSV.open(newline='', encoding='utf8') as f:
        for r in csv.DictReader(f):
            k = r['comparison'], r['arch']
            source = r['source']
            if k not in groups or r['cpus'] != '16' or r['program'] != 'cf-ef2':
                raise ValueError(f'Unexpected configuration at {source}')
            if not source or source in sources:
                raise ValueError(f'Repeated or missing observation at {source}')
            sources.add(source)
            values = Decimal(r['wall_s']), Decimal(r['compiler_cpu_s'])
            if any(not v.is_finite() or v <= 0 for v in values):
                raise ValueError(f'Invalid duration at {source}')
            groups[k].setdefault(r['order'], []).append((r['run'], values))
    for k, orders in groups.items():
        if set(orders) != {'AB', 'BA'}:
            raise ValueError(f'Need both orders for {k}')
        for order, rows in orders.items():
            names = BUILDS[k[0]]
            if tuple(r[0] for r in rows) != (names if order == 'AB' else names[::-1]):
                raise ValueError(f'Unexpected {order} rows for {k}')
    return groups


def fmt(value, places=1):
    return str(value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


def figure(groups):
    ink, muted, teal, amber = '#112a3c', '#455c6d', '#006c5e', '#a23b17'
    title = 'Clean builds of cf-ef2 on 16 CPUs'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="860" viewBox="0 0 1200 860"',
           ' role="img" aria-labelledby="title desc">',
           f'<title id="title">{title}</title>',
           '<desc id="desc">Elapsed seconds and compiler CPU seconds for H100 release builds,'
           ' followed by a separate comparison of the kernel change for three GPU targets.'
           ' The lower table gives elapsed times for each build order.</desc>',
           '<g font-family="DejaVu Sans, sans-serif" style="font-variant-numeric:tabular-nums">']

    def rect(x, y, w, h, fill):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')

    def text(x, y, label, size=19, color=ink, weight=400, anchor='start'):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                   f'fill="{color}" font-weight="{weight}">{escape(label)}</text>')

    rect(0, 0, 1200, 860, 'white')
    text(40, 42, 'COLABFOLD CUDA     /     FASTER     /     BATCH 76', 16, teal, 700)
    text(40, 95, title, 40, ink, 700)
    text(40, 135, 'Each row compares the mean of two builds before and after the change.', 22, muted)
    text(40, 195, 'GPU target', 20, ink, 700)
    text(212, 195, 'Elapsed seconds', 20, ink, 700)
    text(706, 195, 'Compiler CPU seconds', 20, ink, 700)
    rect(40, 208, 1120, 2, '#cddcdf')
    text(40, 244, 'Release builds    /    Batch 75 to Batch 76', 18, teal, 700)
    text(40, 353, 'Isolated change    /    NEON removed unused kernels from cf-ef2', 18, teal, 700)
    text(40, 559, 'Elapsed seconds by build order', 25, ink, 700)
    text(40, 601, 'Comparison', 18, muted, 700)
    text(425, 601, 'Target', 18, muted, 700)
    text(844, 601, 'Baseline built first', 18, muted, 700, 'end')
    text(1150, 601, 'Change built first', 18, muted, 700, 'end')
    for i, (k, device) in enumerate(TARGETS.items()):
        orders = groups[k]
        # Both columns always read baseline to candidate, including the reverse run.
        a1, b1 = (r[1] for r in orders['AB'])
        b2, a2 = (r[1] for r in orders['BA'])
        y = (287, 395, 444, 493)[i]
        rect(36, y-30, 1128, 43, '#f0f6f5' if i in (0, 2) else '#fff')
        text(48, y, device, 20, ink, 700)
        text(117, y, k[1], 15, muted)
        for metric, x in enumerate((212, 706)):
            before, after = (a1[metric]+a2[metric])/2, (b1[metric]+b2[metric])/2
            change = 100*(after/before - 1)
            color = teal if change <= 0 else amber
            sign = '−' if change < 0 else '+' if change else ''
            text(x, y, f'{fmt(before)} → {fmt(after)}')
            rect(x+185, y-17, 168, 16, '#dce8e8')
            if abs(change) > 50:
                raise ValueError(f'Change exceeds the chart scale for {k}')
            rect(x+185, y-17, fmt(abs(change)*168/50, 2), 16, color)
            text(x+444, y, sign + fmt(abs(change)) + '%', 19, color, 700, 'end')
        y = 640 + 39*i
        rect(36, y-27, 1128, 36, '#f0f6f5' if i % 2 == 0 else '#fff')
        text(48, y, 'Release builds' if k[0] == 'release' else 'Isolated change')
        text(425, y, device)
        for x, a, b in ((844, a1, b1), (1150, a2, b2)):
            text(x, y, f'{a[0]} → {b[0]}', anchor='end')
    text(40, 803, 'Bars show the size of the percentage change on a 0–50% scale. Every arrow runs from baseline to change.', 18, muted)
    text(40, 834, 'The two H100 rows use different build setups. Compare times within each row.', 18, muted)
    return '\n'.join(out+['</g></svg>', ''])


if __name__ == '__main__':
    CSV.with_suffix('.svg').write_text(figure(times()), encoding='utf8')

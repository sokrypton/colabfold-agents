#!/usr/bin/env python3
"""Plot cold builds for consecutive batches for H100 and optionally T4 from a paired CSV."""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROGRAMS = {
    'sm_75': ('cf-af3', 'cf-af2', 'cf-ef2'),
    'sm_90a': ('cf-af3', 'cf-af2', 'cf-ef2', 'cf-msap', 'cf-rfd4p', 'cf-bioemu2', 'cf-plm'),
}
SMALL = {'sm_90a': ('cf-rfd4p', 'cf-msap', 'cf-plm')}
METRICS = ('wall_s', 'compiler_cpu_s')


def read_pairs(path, base, new, programs):
    if base == new:
        raise ValueError('Expected two distinct source bundles')
    pairs = {(arch, name): {} for arch, names in programs.items() for name in names}
    sources = set()
    with path.open(newline='', encoding='utf8') as stream:
        for r in csv.DictReader(stream):
            key = r['arch'], r['program']
            source = r['source']
            if r['cpus'] != '16' or key not in pairs or not source or source in sources:
                raise ValueError(f'Unexpected build or repeated source at {source}')
            sources.add(source)
            trial = r['order'], source.split('#L')[0]
            pairs[key].setdefault(trial, []).append(r)

    rows = {}
    for key, trials in pairs.items():
        ab = sum(order == 'AB' for order, _ in trials)
        ba = sum(order == 'BA' for order, _ in trials)
        if not ab or ab != ba or len(trials) != ab + ba:
            raise ValueError(f'Need balanced AB and BA orders for {key}')
        for (order, label), runs in trials.items():
            expected = [base, new] if order == 'AB' else [new, base]
            if [r['run'] for r in runs] != expected:
                raise ValueError(f'Expected {expected} for {key} in {label}')
        row = rows[key] = {}
        for name, tag in [('base', base), ('new', new)]:
            for field in METRICS:
                arms = [Decimal(r[field]) for runs in trials.values() for r in runs if r['run'] == tag]
                if any(not x.is_finite() or x <= 0 for x in arms):
                    raise ValueError(f'Invalid duration for {key} in {tag}')
                row[name + '_' + field] = sum(arms) / len(arms)
            for order in ('AB', 'BA'):
                elapsed = [Decimal(r['wall_s']) for (o, _), runs in trials.items()
                           if o == order for r in runs if r['run'] == tag]
                row[name + '_' + order] = sum(elapsed) / len(elapsed)
    for arch, names in programs.items():
        rows[arch, 'Total'] = {k: sum(rows[arch, p][k] for p in names) for k in rows[arch, names[0]]}
    return rows


def change(row, field):
    return 100 * (row['new_' + field] / row['base_' + field] - 1)


def pct(n):
    return (f'{n:+.1f}%' if n else '0.0%').replace('-', '−')


def figure(batch, base, new, rows, programs):
    peak = max(abs(change(row, field)) for row in rows.values() for field in METRICS)
    limit = max(10, 10 * int((peak / 10).to_integral_value(rounding='ROUND_CEILING')))
    h100 = pct(change(rows['sm_90a', 'Total'], 'wall_s'))
    if programs == SMALL:
        desc = (f'Elapsed time across three H100 builds changed by {h100}. '
                'The second table gives elapsed times in both build orders.')
    else:
        t4 = pct(change(rows['sm_75', 'Total'], 'wall_s'))
        desc = (f'Elapsed time across three T4 builds changed by {t4}, and across seven H100 builds by {h100}. '
                'Each row compares elapsed and compiler CPU seconds for the two batches.')
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="956" '
         'viewBox="0 0 1200 956" role="img" aria-labelledby="title desc">',
         f'<title id="title">Batch {batch} cold builds on 16 CPUs</title>',
         f'<desc id="desc">{escape(desc)}</desc>',
         '<rect width="1200" height="956" fill="#fafbf9"/>',
         '<g font-family="Inter, Arial, DejaVu Sans, sans-serif" style="font-variant-numeric:tabular-nums">']
    ink, muted, green, rust = '#112a3c', '#455c6d', '#006c5e', '#a23b17'

    def rect(x, y, w, h, fill):
        s.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h}" fill="{fill}"/>')

    def txt(x, y, label, size=18, color=ink, weight=400, right=False):
        anchor = 'end' if right else 'start'
        s.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                 f'fill="{color}" font-weight="{weight}">{escape(str(label))}</text>')

    def fmt(n):
        rounded = n.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
        return f'{rounded:,.1f}'.removesuffix('.0')

    txt(36, 43, f'COLABFOLD CUDA     /     FASTER     /     BATCH {batch}', 16, green, 700)
    txt(36, 96, 'Clean build times on 16 CPUs', 39, ink, 700)
    txt(36, 134, f'Batch {batch-1} ({base})  →  Batch {batch} ({new})     ·     Mean across both build orders',
        21, muted)

    def display(architecture, title, y):
        rect(35, y-28, 1130, 43, '#e2ebec')
        txt(49, y+1, title, 21, ink, 700)
        txt(648, y, 'Elapsed seconds', 18, ink, 700, True)
        txt(1145, y, 'Compiler CPU seconds', 18, ink, 700, True)
        for i, program in enumerate((*programs[architecture], 'Total')):
            row = rows[architecture, program]
            total = program == 'Total'
            yy = y + 46 + 46*i
            weight = 700 if total else 400
            if total:
                rect(35, yy-29, 1130, 43, '#ecf4ef')
            elif i % 2 == 0:
                rect(35, yy-29, 1130, 43, '#ffffff')
            txt(49, yy, program, 19, ink, weight)
            for end, field in ((648, 'wall_s'), (1145, 'compiler_cpu_s')):
                a, b = (row[k+'_'+field] for k in ('base', 'new'))
                d = change(row, field)
                txt(end-268, yy, f'{fmt(a)} → {fmt(b)}', 18, ink, weight, True)
                x = end - 177
                width = float(abs(d)) * 72 / limit
                color = green if d <= 0 else rust
                rect(x-72, yy-13, 144, 11, '#e4eaec')
                rect(x-width if d < 0 else x, yy-13, width, 11, color)
                rect(x, yy-19, 1, 23, muted)
                txt(end, yy, pct(d), 18, color, 700, True)

    if programs == SMALL:
        display('sm_90a', 'H100   ·   sm_90a', 196)
        txt(36, 454, 'Does the build order matter?', 28, ink, 700)
        txt(36, 496, f'Elapsed seconds, always shown as Batch {batch-1} → {batch}. Each column is one pair per program.', 20, muted)
        rect(35, 529, 1130, 43, '#e2ebec')
        txt(49, 557, 'Program', 20, ink, 700)
        for x, order in ((648, 'AB'), (1145, 'BA')):
            first = batch-1 if order == 'AB' else batch
            txt(x, 557, f'{order}   ·   Batch {first} first', 18, ink, 700, True)
        for i, name in enumerate((*programs['sm_90a'], 'Total')):
            y = 605 + 53*i
            w = 700 if name == 'Total' else 400
            row = rows['sm_90a', name]
            rect(35, y-31, 1130, 46, '#ecf4ef' if w == 700 else '#ffffff')
            txt(49, y, name, 19, ink, w)
            for x, order in ((648, 'AB'), (1145, 'BA')):
                a, b = row['base_' + order], row['new_' + order]
                txt(x-139, y, f'{fmt(a)} → {fmt(b)}', 19, ink, w, True)
                delta = b-a
                color = green if delta < 0 else rust if delta > 0 else muted
                label = f'{fmt(abs(delta))} s'
                label = '−' + label if delta < 0 else '+' + label if delta > 0 else 'Equal'
                txt(x, y, label, 19, color, w, True)
        txt(36, 833, 'Only the three programs measured in both orders are included.', 19, ink, 700)
    else:
        display('sm_75', 'T4   ·   sm_75', 196)
        display('sm_90a', 'H100   ·   sm_90a', 457)
    txt(36, 887, f'Bars show time changes from −{limit}% to +{limit}%. Each total sums the program means.', 18, muted)
    txt(36, 921, 'Each program was built in both orders. Lower values mean less time spent building.', 18, muted)
    return '\n'.join(s + ['</g></svg>', ''])


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('batch', type=int)
    args.add_argument('base', help='Previous source bundle')
    args.add_argument('new', help='New source bundle')
    args.add_argument('--small', action='store_true', help='Only cf-rfd4p, cf-msap and cf-plm on sm_90a')
    opts = args.parse_args()
    programs = SMALL if opts.small else PROGRAMS
    path = HERE / f'cold-builds-{opts.batch}.csv'
    data = read_pairs(path, opts.base, opts.new, programs)
    path.with_suffix('.svg').write_text(figure(opts.batch, opts.base, opts.new, data, programs), encoding='utf8')

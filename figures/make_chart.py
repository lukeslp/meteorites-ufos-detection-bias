#!/usr/bin/env python3
"""Draw figures/reports_vs_falls_by_year.svg from meteorites_ufos_detection_bias.json.

Two panels on a shared year axis, each with its own y-scale (the two counts are
not on comparable scales, so they never share an axis). Standard library only.

    python3 figures/make_chart.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'meteorites_ufos_detection_bias.json'
OUT = ROOT / 'figures' / 'reports_vs_falls_by_year.svg'

W, H = 760, 520
LEFT, RIGHT = 64, 20
PLOT_W = W - LEFT - RIGHT
PANEL_H = 150
TOPS = (64, 300)  # y of each panel's top edge
GAP = 2           # surface gap between neighboring bars


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def bar_path(x, y0, w, h, r):
    """Column with rounded top corners and a square foot on the baseline."""
    if h <= 0:
        return ''
    r = min(r, w / 2, h)
    top = y0 - h
    return (f'M{x:.2f},{y0:.2f}V{top + r:.2f}Q{x:.2f},{top:.2f} {x + r:.2f},{top:.2f}'
            f'H{x + w - r:.2f}Q{x + w:.2f},{top:.2f} {x + w:.2f},{top + r:.2f}V{y0:.2f}Z')


def panel(rows, key, top, ymax, ticks, title, note_after=None, peak_label=None):
    years = [r['year'] for r in rows]
    y0, y1 = min(years), max(years)
    pitch = PLOT_W / (y1 - y0 + 1)
    base = top + PANEL_H
    out = [f'<text class="title" x="{LEFT}" y="{top - 14}">{esc(title)}</text>']
    for t in ticks:
        y = base - PANEL_H * t / ymax
        cls = 'axis' if t == 0 else 'grid'
        out.append(f'<line class="{cls}" x1="{LEFT}" x2="{W - RIGHT}" y1="{y:.2f}" y2="{y:.2f}"/>')
        out.append(f'<text class="tick" x="{LEFT - 8}" y="{y + 4:.2f}" text-anchor="end">{t:,}</text>')
    if note_after is not None:
        x = LEFT + (note_after + 1 - y0) * pitch
        out.append(f'<rect class="nodata" x="{x:.2f}" y="{top}" width="{W - RIGHT - x:.2f}" height="{PANEL_H}"/>')
        out.append(f'<text class="note" x="{x + 6:.2f}" y="{top + 16}">No catalog</text>')
        out.append(f'<text class="note" x="{x + 6:.2f}" y="{top + 30}">data after</text>')
        out.append(f'<text class="note" x="{x + 6:.2f}" y="{top + 44}">{note_after}</text>')
    d = []
    for r in rows:
        v = r[key]
        x = LEFT + (r['year'] - y0) * pitch + GAP / 2
        d.append(bar_path(x, base, pitch - GAP, PANEL_H * v / ymax, 1.5))
    out.append(f'<path class="bar" d="{"".join(d)}"/>')
    for yr in range(1900, y1 + 1, 20):
        x = LEFT + (yr - y0 + 0.5) * pitch
        out.append(f'<text class="tick" x="{x:.2f}" y="{base + 18}" text-anchor="middle">{yr}</text>')
    if peak_label:
        pk = max(rows, key=lambda r: r[key])
        x = LEFT + (pk['year'] - y0 + 0.5) * pitch
        y = base - PANEL_H * pk[key] / ymax
        out.append(f'<text class="label" x="{x - 8:.2f}" y="{y + 4:.2f}" text-anchor="end">'
                   f'{pk[key]:,} in {pk["year"]}</text>')
    return out


def main():
    data = json.load(open(DATA))
    rows = data['temporal_comparison']
    body = []
    body += panel(rows, 'ufo_sightings', TOPS[0], 9000, [0, 3000, 6000, 9000],
                  'UFO reports to NUFORC per year (mostly United States)', peak_label=True)
    last_fall = max(r['year'] for r in rows if r['meteorite_falls'])
    body += panel(rows, 'meteorite_falls', TOPS[1], 20, [0, 5, 10, 15, 20],
                  'Witnessed meteorite falls per year (whole world)',
                  note_after=last_fall, peak_label=True)
    desc = ('Two bar charts sharing a year axis from 1900 to 2023. Top: UFO reports per year, '
            'near zero before 1950, a few hundred a year by the 1970s, then a climb after 1995 '
            'to a peak of 8,797 in 2014. Bottom: witnessed meteorite falls worldwide, usually '
            '3 to 10 a year with a peak of 17 in 1933, and no data after 2013 because the '
            'catalog snapshot ends there.')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">UFO reports and witnessed meteorite falls per year, 1900 to 2023</title>
<desc id="d">{esc(desc)}</desc>
<style>
svg {{ --surface:#fcfcfb; --ink:#0b0b0b; --ink2:#52514e; --muted:#898781; --grid:#e1e0d9; --axis:#c3c2b7; --series:#2a78d6; --nodata:#f1f0ec; }}
@media (prefers-color-scheme: dark) {{
  svg {{ --surface:#1a1a19; --ink:#f0efec; --ink2:#c3c2b7; --muted:#898781; --grid:#2c2c2a; --axis:#383835; --series:#3987e5; --nodata:#232322; }}
}}
text {{ font-family: system-ui, -apple-system, "Segoe UI", sans-serif; }}
.bg {{ fill: var(--surface); }}
.title {{ fill: var(--ink); font-size: 15px; font-weight: 600; }}
.tick {{ fill: var(--muted); font-size: 11px; font-variant-numeric: tabular-nums; }}
.label {{ fill: var(--ink2); font-size: 12px; }}
.note {{ fill: var(--ink2); font-size: 11px; }}
.source {{ fill: var(--muted); font-size: 11px; }}
.grid {{ stroke: var(--grid); stroke-width: 1; }}
.axis {{ stroke: var(--axis); stroke-width: 1; }}
.bar {{ fill: var(--series); }}
.nodata {{ fill: var(--nodata); }}
</style>
<rect class="bg" width="{W}" height="{H}" rx="6"/>
{chr(10).join(body)}
<text class="source" x="{LEFT}" y="{H - 30}">Each panel has its own scale. Meteorite falls before 1900 (380) and the 19 with no year are not shown.</text>
<text class="source" x="{LEFT}" y="{H - 14}">Data: temporal_comparison table. Sources: NUFORC; Meteoritical Society catalog via NASA.</text>
</svg>
'''
    OUT.write_text(svg)
    print('wrote', OUT)


if __name__ == '__main__':
    main()

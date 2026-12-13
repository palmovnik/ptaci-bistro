#!/usr/bin/env python3
"""Sada PLUS: do str. 3 („Než začneš“) natiskne přímo poznámku „Něco ti zbylo?“ z doplňků
(PLUS se tiskne znovu; na ostatní strany návodu se lepí nálepky z doplňků).

Spouštět po build.py. Výstup: Ptaci-bistro-plus.pdf (+ rastrová kopie v tisk/).
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import doplnky as D   # noqa: E402  (při importu přegeneruje i doplňky – nevadí)

src = os.path.join(ROOT, 'vystup', 'plus.html')
html = open(src).read()
cls, obsah = D.ZACATEK
div = '<div class="nal"><div class="st %s" style="left:161mm;top:99.6mm">%s</div></div>' % (cls, obsah)
i = html.index('</section>')            # první strana = Než začneš
html = html[:i] + div + html[i:]

css = []
for sel, body in re.findall(r'([^{}]+)\{([^{}]*)\}', D.CSS):
    sel = sel.strip()
    if sel in ('*', 'body'):
        continue
    css.append(', '.join('.nal ' + s.strip() for s in sel.split(',')) + ' {' + body + '}')
css.append('.nal * { box-sizing: border-box; margin: 0; }')
css.append('.nal .st { position: absolute; outline: none; z-index: 6; font-family: Rubik, sans-serif; color: #1d2430; }')
html = html.replace('</head>', '<style>%s</style></head>' % '\n'.join(css), 1)

out = os.path.join(ROOT, 'vystup', 'plus-tisk.html')
open(out, 'w').write(html)
pdf = os.path.join(ROOT, 'vystup', 'Ptaci-bistro-plus.pdf')
D.pdf(out, pdf)
subprocess.run(['swift', os.path.join(ROOT, 'tools', 'tisk_raster.swift'), pdf, os.path.join(ROOT, 'tisk', 'Ptaci-bistro-plus.pdf'), '450'],
               check=True, capture_output=True)
print('Ptaci-bistro-plus.pdf (+ tisk/)')

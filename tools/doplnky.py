#!/usr/bin/env python3
"""Doplňky k už vytištěnému návodu – nálepky (vystřihnout a nalepit), 8 sad na A4.

1. Str. 3 – do mezery pod „Pravidla stavitele“: „Něco ti zbylo? Nelekej se…“
2. Str. 4 – přes text „21× Vrut 3,5 × 30 (z toho 3 náhradní)“ → 27× (9 náhradních)
3. Str. 4 – přes text „18× Vrut 3 × 16 (z toho 2 náhradní)“ → 22× (6 náhradních)

Velikosti písma a barvy odpovídají návodu (1 cqw = 2,97 mm na A4 na šířku).
Výstup: doplnky.html, Ptaci-bistro-doplnky.pdf (+ kopie v tisk/) a náhled
umístění /tmp/doplnky-nahled.html (strany 3 a 4 z ../krmitko-kontrola/pg).
"""
import os, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
NB = '&nbsp;'

ICON = ('<svg viewBox="0 0 40 40"><rect x="6" y="14" width="28" height="20" rx="2" fill="#F2D9A6" stroke="#1d2430" stroke-width="2"/>'
        '<path d="M6 14 L11 7 H29 L34 14" fill="#E8C98B" stroke="#1d2430" stroke-width="2" stroke-linejoin="round"/>'
        '<circle cx="20" cy="24" r="6" fill="#58AB41" stroke="#1d2430" stroke-width="2"/>'
        '<path d="M17 24 L19.3 26.3 L23.5 21.8" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')

# (třída, šířka × výška výřezu v mm, obsah)
ZACATEK = ('zac', '<div class="card">%s<div><b>Něco ti zbylo? Nelekej se – je to náhradní díl.</b>'
           '<span>Vruty navíc, druhý hřebík a%svrtáky ø2. Spadlý díl ale vždycky posbírej.</span></div></div>' % (ICON, NB))
VRUT30 = ('vrut', '<b>27×</b> Vrut 3,5%s×%s30 (z%stoho 9%snáhradních)<small>lišty, štíty a%sstřecha · nerez</small>' % (NB, NB, NB, NB, NB))
VRUT16 = ('vrut', '<b>22×</b> Vrut 3%s×%s16 (z%stoho 6%snáhradních)<small>plexi a%spanty · nerez</small>' % (NB, NB, NB, NB, NB))

CSS = '''
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: Rubik, sans-serif; color: #1d2430; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.st { position: relative; outline: 0.25mm dashed #aab3c0; outline-offset: -0.125mm; background: #fff; }
.zac { width: 127mm; height: 17mm; padding: 1.2mm 1mm; }
.zac .card { height: 100%; display: flex; align-items: center; gap: 2.6mm; background: #EAF4FD; border-radius: 2.97mm; padding: 0 3mm; }
.zac svg { flex: none; width: 10mm; height: 10mm; }
.zac b { display: block; font-weight: 800; font-size: 3.6mm; line-height: 1.25; }
.zac span { display: block; font-size: 3.1mm; line-height: 1.25; color: #5d6877; }
.vrut { width: 56mm; height: 14.5mm; padding: 1.6mm 1.2mm 0 1.25mm; font-size: 3.42mm; line-height: 1.25; }
.vrut b { font-weight: 800; }
.vrut small { display: block; color: #5d6877; font-size: 2.97mm; line-height: 1.3; margin-top: .3mm; }
'''

def st(s):
    return '<div class="st %s">%s</div>' % s

ARCH = '''<!doctype html><html lang="cs"><head><meta charset="utf-8"><title>Doplňky do návodu – Ptačí bistro</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700;800&display=swap">
<style>@page { size: A4 portrait; margin: 0; }%s
.arch { width: 210mm; height: 297mm; padding: 8mm 9mm; }
.hl { font-size: 3.2mm; line-height: 1.35; color: #5d6877; margin-bottom: 4mm; }
.hl b { color: #1d2430; }
.r { display: flex; gap: 3mm; margin-bottom: 2.2mm; }
</style></head><body><div class="arch">
<p class="hl"><b>Doplňky do návodu</b> – tiskni na 100 %%, ideálně na samolepicí papír (jinak nalep lepidlem). Na každou sadu jeden řádek + jedna nálepka „22×“.<br>
<b>Něco ti zbylo?</b> → str. 3 pod „Pravidla stavitele“ · <b>27×</b> → str. 4 přes „21×“ · <b>22×</b> → str. 4 přes „18×“</p>
%s
</div></body></html>'''

rows = ''.join('<div class="r">%s%s</div>' % (st(ZACATEK), st(VRUT30)) for _ in range(8))
rows += ''.join('<div class="r">%s</div>' % (st(VRUT16) * 3) for _ in range(3))
html = ARCH % (CSS, rows)
out = os.path.join(ROOT, 'doplnky.html')
open(out, 'w').write(html)

# Náhled umístění na stranách 3 a 4 (mm od levého horního rohu A4 na šířku).
PG = os.path.join(os.path.dirname(ROOT), 'krmitko-kontrola', 'pg')
NAHLED = '''<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700;800&display=swap">
<style>@page { size: 297mm 420mm; margin: 0; }%s
.p { position: relative; width: 297mm; height: 210mm; background-size: 100%% 100%%; }
.p .st { position: absolute; outline: none; }
</style></head><body>
<div class="p" style="background-image:url('file://%s/03.png')"><div class="st zac" style="left:161mm;top:99.6mm">%s</div></div>
<div class="p" style="background-image:url('file://%s/04.png')">
<div class="st vrut" style="left:232.6mm;top:26.2mm">%s</div>
<div class="st vrut" style="left:232.6mm;top:43.6mm">%s</div></div>
</body></html>''' % (CSS, PG, ZACATEK[1], PG, VRUT30[1], VRUT16[1])
open('/tmp/doplnky-nahled.html', 'w').write(NAHLED)

def pdf(src, dst):
    subprocess.run([CHROME, '--headless', '--disable-gpu', '--no-pdf-header-footer', '--virtual-time-budget=5000',
                    '--allow-file-access-from-files', '--print-to-pdf=' + dst, 'file://' + src],
                   check=True, capture_output=True, timeout=120)

dst = os.path.join(ROOT, 'Ptaci-bistro-doplnky.pdf')
pdf(out, dst)
shutil.copy(dst, os.path.join(ROOT, 'tisk', 'Ptaci-bistro-doplnky.pdf'))
pdf('/tmp/doplnky-nahled.html', '/tmp/doplnky-nahled.pdf')
print('Ptaci-bistro-doplnky.pdf + /tmp/doplnky-nahled.pdf')

#!/usr/bin/env python3
"""Lísteček „Náhradní díly“ do sáčku Nářadí (8 na A4, rozstřihnout).

Návod je už vytištěný se staršími počty (strana Díly: 21 a 18 vrutů, 1 hřebík).
V sáčcích je víc – lísteček to vysvětlí. Výstup: listek-nahradni.html a Ptaci-bistro-listek.pdf
(+ kopie v tisk/).
"""
import os, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

POLOZKY = [  # (počet, co, kde / kolik navíc)
    ('3', 'vruty navíc', 'v&nbsp;každém sáčku s&nbsp;vruty'),
    ('2', 'hřebíky', '1 náhradní · sáček Nářadí'),
    ('2', 'dřívka na kolík H', '1 náhradní · sáček 3'),
    ('3', 'vrtáky ø2', '2 náhradní · sáček Nářadí'),
    ('2', 'kotoučky navíc', 'vyrobíš je v&nbsp;kroku 10'),
]

LISTEK = '''<div class="l">
  <div class="h"><svg viewBox="0 0 24 24"><circle cx="10" cy="10" r="6.5" fill="#fff" stroke="#0B5CAD" stroke-width="2.4"/><path d="M15 15 L21 21" stroke="#0B5CAD" stroke-width="3" stroke-linecap="round"/></svg>Náhradní díly</div>
  <p class="lead">Něco ti zbylo? To není chyba – je to <b>náhradní</b>, kdyby se něco ztratilo nebo zlomilo.</p>
  <ul>%s</ul>
  <p class="pozn">Vrut ti spadl a nemůžeš ho najít? Vezmi jiný. Co zbyde, schovej do krabice.</p>
  <p class="tata">Pro tátu: v sáčku 4 je 13 vrutů 3,5 × 30, v sáčcích 5 a 6 po 7 vrutech 3,5 × 30 a 11 vrutech 3 × 16. Strana Díly uvádí starší počty.</p>
</div>''' % ''.join('<li><span class="n">%s×</span><span><b>%s</b><small>%s</small></span></li>' % p for p in POLOZKY)

HTML = '''<!doctype html><html lang="cs"><head><meta charset="utf-8"><title>Náhradní díly – Ptačí bistro</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700;800&display=swap">
<style>
@page { size: A4 portrait; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: Rubik, sans-serif; color: #1d2433; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.list { width: 210mm; height: 297mm; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: repeat(4, 74.25mm); }
.l { border: 0.3mm dashed #b7bfcc; padding: 4mm 6mm 3.5mm; display: flex; flex-direction: column; gap: 1.6mm; overflow: hidden; min-height: 0; }
.h { display: flex; align-items: center; gap: 2mm; font-weight: 800; font-size: 14pt; color: #0B5CAD; }
.h svg { width: 7mm; height: 7mm; }
.lead { font-size: 9pt; line-height: 1.25; }
ul { list-style: none; display: flex; flex-direction: column; gap: 0.9mm; }
li { display: flex; align-items: center; gap: 2.5mm; font-size: 9pt; line-height: 1.15; }
li .n { flex: none; width: 8.5mm; height: 5.2mm; border-radius: 1.6mm; background: #E8F0FA; color: #0B5CAD; font-weight: 800; display: grid; place-items: center; font-size: 10pt; }
li small { color: #5b6475; font-size: 8pt; } li small::before { content: ' – '; }
.pozn { font-size: 8.5pt; font-weight: 600; margin-top: auto; }
.tata { font-size: 6.5pt; color: #5b6475; line-height: 1.25; }
</style></head><body><div class="list">%s</div></body></html>''' % (LISTEK * 8)

out = os.path.join(ROOT, 'listek-nahradni.html')
open(out, 'w').write(HTML)
pdf = os.path.join(ROOT, 'Ptaci-bistro-listek.pdf')
subprocess.run([CHROME, '--headless', '--disable-gpu', '--no-pdf-header-footer', '--virtual-time-budget=5000',
                '--print-to-pdf=' + pdf, 'file://' + out], check=True, capture_output=True, timeout=120)
shutil.copy(pdf, os.path.join(ROOT, 'tisk', 'Ptaci-bistro-listek.pdf'))
print('Ptaci-bistro-listek.pdf')

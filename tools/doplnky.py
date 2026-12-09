#!/usr/bin/env python3
"""Doplňky k už vytištěnému návodu – nálepky (vystřihnout a nalepit), 8 sad na 2 listech A4.

1. Str. 3 – do mezery pod „Pravidla stavitele“: „Něco ti zbylo? Nelekej se…“
2. Str. 4 – přes text „21× Vrut 3,5 × 30 (z toho 3 náhradní)“ → 27× (9 náhradních)
3. Str. 4 – přes text „18× Vrut 3 × 16 (z toho 2 náhradní)“ → 22× (6 náhradních)
4. Str. 8, krok 4 – pod obrázek nad text: pilka řeže tahem, zuby na obou stranách
5. Str. 8, krok 5 – do volného místa nad hranolkem: jak řezat v pokosnici
6. Str. 21, krok 22 – nad obrázek dna: každý štětec je jiný, vyber si

Velikosti písma a barvy odpovídají návodu (1 cqw = 2,97 mm na A4 na šířku).
Výstup: doplnky.html, Ptaci-bistro-doplnky.pdf (+ kopie v tisk/) a náhled
umístění /tmp/doplnky-nahled.html (strany 3, 4, 8 a 21 z ../krmitko-kontrola/pg).
"""
import os, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
NB = '&nbsp;'

ICON = ('<svg viewBox="0 0 40 40"><rect x="6" y="14" width="28" height="20" rx="2" fill="#F2D9A6" stroke="#1d2430" stroke-width="2"/>'
        '<path d="M6 14 L11 7 H29 L34 14" fill="#E8C98B" stroke="#1d2430" stroke-width="2" stroke-linejoin="round"/>'
        '<circle cx="20" cy="24" r="6" fill="#58AB41" stroke="#1d2430" stroke-width="2"/>'
        '<path d="M17 24 L19.3 26.3 L23.5 21.8" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')

I = '#1d2430'
SAW = ('<svg viewBox="0 0 40 40"><g transform="rotate(-22 20 20)"><polygon points="4,13 28,13 28,22 26.5,25.5 25,22 23.5,25.5 22,22 20.5,25.5 19,22 17.5,25.5 16,22 14.5,25.5 13,22 11.5,25.5 10,22 8.5,25.5 7,22 5.5,25.5 4,22 4,22" fill="#D5D9DF" stroke="%s" stroke-width="1.4" stroke-linejoin="round"/>'
       '<rect x="27" y="11" width="10" height="13" rx="3" fill="#DA291C" stroke="%s" stroke-width="2"/><rect x="30.5" y="15" width="3.5" height="5" rx="1.5" fill="#fff" stroke="%s" stroke-width="1.2"/></g>'
       '<path d="M30 35 H8 M13 31 L8 35 L13 39" fill="none" stroke="#0B5CAD" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>') % (I, I, I)

def _stetec(x, w, h, barva):   # štětec jako ikona v návodu, různě široký, špička v barvě
    return ('<g transform="translate(%s 0)"><rect x="%s" y="3" width="5" height="%s" rx="2.5" fill="#C88B4A" stroke="%s" stroke-width="1.6"/>'
            '<rect x="%s" y="%s" width="%s" height="5" fill="#C3C8CF" stroke="%s" stroke-width="1.6"/>'
            '<path d="M%s %s h%s l1 %s h-%s Z" fill="%s" stroke="%s" stroke-width="1.6" stroke-linejoin="round"/></g>') % (
        x, (w - 5) / 2, 18, I, 0, 20, w, I, 0, 25, w, h, w + 2, barva, I)
STETCE = ('<svg viewBox="-2 0 50 40">' + _stetec(0, 8, 8, '#758264') + _stetec(14, 11, 10, '#E0B33E') + _stetec(31, 14, 12, '#925948') + '</svg>')

# Pokosnice shora: zadní stěna nahoře, díl přitlačený k ní, čára proti drážce.
POKOS_SVG = ('<svg viewBox="0 0 92 56">'
    '<rect x="4" y="8" width="84" height="40" rx="1.5" fill="#F4D7A6" stroke="%(I)s" stroke-width="1.2"/>'
    '<rect x="4" y="8" width="84" height="6" fill="#3b8a3e" stroke="%(I)s" stroke-width="1.2"/>'
    '<rect x="4" y="42" width="84" height="6" fill="#3b8a3e" stroke="%(I)s" stroke-width="1.2"/>'
    '<rect x="44.2" y="7.4" width="2.6" height="7.2" fill="#fff" stroke="%(I)s" stroke-width=".8"/><rect x="44.2" y="41.4" width="2.6" height="7.2" fill="#fff" stroke="%(I)s" stroke-width=".8"/>'
    '<rect x="1" y="14.6" width="90" height="12" fill="#E2BF85" stroke="%(I)s" stroke-width="1.2"/>'
    '<path d="M45.5 15.5 V26" stroke="#C8102E" stroke-width="1.6"/>'
    '<path d="M45.5 2 V54" stroke="#C8102E" stroke-width=".9" stroke-dasharray="2.2 1.6"/>'
    '<path d="M22 40 V30 M18.5 33.5 L22 29 L25.5 33.5 M68 40 V30 M64.5 33.5 L68 29 L71.5 33.5" fill="none" stroke="#0B5CAD" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<text x="48" y="5.2" text-anchor="start" font-size="4.6" font-weight="700" fill="#C8102E">drážka</text>'
    '<text x="4" y="5.2" text-anchor="start" font-size="4.2" font-weight="600" fill="#5d6877">zadní stěna</text>'
    '<text x="33.5" y="38.6" text-anchor="middle" font-size="4.6" font-weight="700" fill="#0B5CAD">přitlač</text>'
    '</svg>') % {'I': I}

# (třída, šířka × výška výřezu v mm, obsah)
ZACATEK = ('zac', '<div class="card">%s<div><b>Něco ti zbylo? Nelekej se – je to náhradní díl.</b>'
           '<span>Vruty navíc, druhý hřebík a%svrtáky ø2. Spadlý díl ale vždycky posbírej.</span></div></div>' % (ICON, NB))
VRUT30 = ('vrut', '<b>27×</b> Vrut 3,5%s×%s30 (z%stoho 9%snáhradních)<small>lišty, štíty a%sstřecha · nerez</small>' % (NB, NB, NB, NB, NB))
VRUT16 = ('vrut', '<b>22×</b> Vrut 3%s×%s16 (z%stoho 6%snáhradních)<small>plexi a%spanty · nerez</small>' % (NB, NB, NB, NB, NB))

PILA = ('pila', '<div class="card">%s<div><b>Pilka řeže, když ji táhneš k%ssobě. Netlač!</b>'
        '<span>Zuby má z%sobou stran. Řež tou s%smenšími – nejde to? Zkus druhou.</span></div></div>' % (SAW, NB, NB, NB))
STETEC = ('stetec', '<div class="card">%s<div><b>Každý štětec je jiný.</b>'
          '<span>Který na kterou barvu? To je na tobě.</span></div></div>' % STETCE)
POKOS = ('pokos', '<div class="card"><b class="t">Jak řezat v%spokosnici</b><div class="in">%s<ol>'
         '<li>Díl přitlač k%szadní stěně.</li><li>Čáru dej proti drážce.</li><li>Pilu do drážky a%stáhni.</li></ol></div>'
         '<span>Táta drží pokosnici. Kulatinu (krok 10) taky.</span></div>' % (NB, POKOS_SVG, NB, NB))

CSS = '''
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: Rubik, sans-serif; color: #1d2430; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.st { position: relative; outline: 0.25mm dashed #aab3c0; outline-offset: -0.125mm; background: #fff; }
.zac { width: 127mm; height: 17mm; padding: 1.2mm 1mm; }
.zac .card { height: 100%; display: flex; align-items: center; gap: 2.6mm; background: #EAF4FD; border-radius: 2.97mm; padding: 0 3mm; }
.zac svg { flex: none; width: 10mm; height: 10mm; }
.zac b { display: block; font-weight: 800; font-size: 3.6mm; line-height: 1.25; }
.zac span { display: block; font-size: 3.1mm; line-height: 1.25; color: #5d6877; }
.pila { width: 130mm; height: 16mm; padding: 1mm 1mm; }
.zac .card, .pila .card { height: 100%; display: flex; align-items: center; gap: 2.6mm; background: #EAF4FD; border-radius: 2.97mm; padding: 0 3mm; }
.pila svg { flex: none; width: 10mm; height: 10mm; }
.pila b { display: block; font-weight: 800; font-size: 3.6mm; line-height: 1.25; }
.pila span { display: block; font-size: 3.1mm; line-height: 1.25; color: #5d6877; }
.stetec { width: 92mm; height: 14mm; padding: 1mm; }
.stetec .card { height: 100%; display: flex; align-items: center; gap: 2.6mm; background: #EAF4FD; border-radius: 2.97mm; padding: 0 3mm; }
.stetec svg { flex: none; width: 13mm; height: 10.4mm; }
.stetec b { display: block; font-weight: 800; font-size: 3.6mm; line-height: 1.25; }
.stetec span { display: block; font-size: 3.1mm; line-height: 1.25; color: #5d6877; }
.pokos { width: 94mm; height: 42mm; padding: 1mm; }
.pokos .card { height: 100%; background: #EAF4FD; border-radius: 2.97mm; padding: 2.2mm 3mm; display: flex; flex-direction: column; gap: 1.2mm; }
.pokos .t { font-weight: 800; font-size: 3.6mm; line-height: 1.2; }
.pokos .in { display: flex; align-items: center; gap: 2.5mm; }
.pokos svg { flex: none; width: 42mm; height: 25.6mm; font-family: Rubik, sans-serif; }
.pokos ol { padding-left: 4mm; font-size: 3.1mm; line-height: 1.25; font-weight: 600; display: flex; flex-direction: column; gap: 1mm; }
.pokos span { font-size: 2.9mm; color: #5d6877; }
.vrut { width: 56mm; height: 14.5mm; padding: 1.6mm 1.2mm 0 1.25mm; font-size: 3.42mm; line-height: 1.25; }
.vrut b { font-weight: 800; }
.vrut small { display: block; color: #5d6877; font-size: 2.97mm; line-height: 1.3; margin-top: .3mm; }
'''

def st(s):
    return '<div class="st %s">%s</div>' % s

ARCH = '''<!doctype html><html lang="cs"><head><meta charset="utf-8"><title>Doplňky do návodu – Ptačí bistro</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700;800&display=swap">
<style>@page { size: A4 portrait; margin: 0; }%s
.arch { width: 210mm; height: 297mm; padding: 8mm 9mm; page-break-after: always; }
.hl { font-size: 3.2mm; line-height: 1.35; color: #5d6877; margin-bottom: 4mm; }
.hl b { color: #1d2430; }
.r { display: flex; gap: 3mm; margin-bottom: 2.2mm; }
</style></head><body><div class="arch">
<p class="hl"><b>Doplňky do návodu</b> – tiskni na 100 %%, ideálně na samolepicí papír (jinak nalep lepidlem). Do každého návodu 6 nálepek, 2 listy stačí na 8 sad.<br>
<b>Něco ti zbylo?</b> → str. 3 pod „Pravidla stavitele“ · <b>27×</b> → str. 4 přes „21×“ · <b>22×</b> → str. 4 přes „18×“<br>
<b>Pilka</b> → str. 8, krok 4 mezi obrázek a text · <b>Pokosnice</b> → str. 8, krok 5 nad hranolek · <b>Štětec</b> → str. 21, krok 22 nad dno</p>
%s
</div><div class="arch">%s</div></body></html>'''

rows = ''.join('<div class="r">%s%s</div>' % (st(ZACATEK), st(VRUT30)) for _ in range(8))
rows += ''.join('<div class="r">%s%s</div>' % (st(PILA), st(VRUT16)) for _ in range(4))
rows += ''.join('<div class="r">%s</div>' % (st(STETEC) * 2) for _ in range(2))
rows2 = ''.join('<div class="r">%s%s</div>' % (st(PILA), st(VRUT16)) for _ in range(4))
rows2 += ''.join('<div class="r">%s</div>' % (st(POKOS) * 2) for _ in range(4))
rows2 += ''.join('<div class="r">%s</div>' % (st(STETEC) * 2) for _ in range(2))
html = ARCH % (CSS, rows, rows2)
out = os.path.join(ROOT, 'doplnky.html')
open(out, 'w').write(html)

# Náhled umístění na stranách 3 a 4 (mm od levého horního rohu A4 na šířku).
PG = os.path.join(os.path.dirname(ROOT), 'krmitko-kontrola', 'pg')
NAHLED = '''<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700;800&display=swap">
<style>@page { size: 297mm 840mm; margin: 0; }%s
.p { position: relative; width: 297mm; height: 210mm; background-size: 100%% 100%%; }
.p .st { position: absolute; outline: none; }
</style></head><body>
<div class="p" style="background-image:url('file://%s/03.png')"><div class="st zac" style="left:161mm;top:99.6mm">%s</div></div>
<div class="p" style="background-image:url('file://%s/04.png')">
<div class="st vrut" style="left:232.6mm;top:26.2mm">%s</div>
<div class="st vrut" style="left:232.6mm;top:43.6mm">%s</div></div>
<div class="p" style="background-image:url('file://%s/08.png')">
<div class="st pila" style="left:9mm;top:155.4mm">%s</div>
<div class="st pokos" style="left:158mm;top:56mm">%s</div></div>
<div class="p" style="background-image:url('file://%s/21.png')">
<div class="st stetec" style="left:11mm;top:58mm">%s</div></div>
</body></html>''' % (CSS, PG, ZACATEK[1], PG, VRUT30[1], VRUT16[1], PG, PILA[1], POKOS[1], PG, STETEC[1])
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

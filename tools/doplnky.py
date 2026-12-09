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
def _pila_hr():
    """Pilka jako ta v krabici (oboustranná, BAT): rovný list, nahoře zuby ve dvou řadách (napříč vlákny), dole v jedné (po vláknech),
    dírka u špičky, tmavomodrá rukojeť se žlutým pruhem a mosazným šroubem."""
    x0, x1, y0, y1 = 30, 96, 6, 22          # list
    st = 2.4   # rozteč zubů – obě hrany stejně velké zuby
    n = int((x1 - x0) / st)
    horni = ' '.join('%.1f,%.1f' % (x0 + i * st, y0 - (1.8 if i % 2 else 0)) for i in range(n + 1))
    dolni = ' '.join('%.1f,%.1f' % (x0 + i * st, y1 + (1.8 if i % 2 else 0)) for i in range(n + 1))
    # nahoře zuby „ve dvou řadách“ (střídavě zkosené – řez napříč vlákny): druhá řada hrotů posunutá o půl zubu
    druha = ' '.join('M%.1f %.1f l%.1f %.1f l%.1f %.1f' % (x0 + (i + .5) * st - st / 2, y0 + .9, st / 2, -1.5, st / 2, 1.5) for i in range(1, n - 1, 2))
    return ('<svg viewBox="0 0 100 36">'
        '<path d="M88 33 H46" stroke="#0B5CAD" stroke-width="2.4" stroke-linecap="round"/><path d="M40 33 l7 -3.6 v7.2 z" fill="#0B5CAD"/>'
        '<polygon points="%s %.1f,%.1f %.1f,%.1f %s" fill="#D5D9DF" stroke="%s" stroke-width="1" stroke-linejoin="round"/>'
        '<path d="%s" fill="none" stroke="%s" stroke-width=".6" stroke-linejoin="round"/>'
        '<rect x="84" y="11.4" width="7" height="3.6" rx="1.8" fill="#EAF4FD" stroke="%s" stroke-width=".8"/>'
        '<path d="M31 4 C20 3 8 6 4 9 C0 12 0 19 4 21 C8 24 20 26 31 24 Z" fill="#26306E" stroke="%s" stroke-width="1.1"/>'
        '<path d="M8 12.5 C16 10.5 24 11 30 12 L30 15 C24 14.5 16 14.6 8 16 Z" fill="#F2B51B"/>'
        '<circle cx="24.5" cy="14" r="2.3" fill="#C9A24A" stroke="%s" stroke-width=".7"/>'
        '<circle cx="7" cy="15" r="3.6" fill="#26306E" stroke="#1b2350" stroke-width=".7"/></svg>') % (
        horni, x0 + n * st + 1.5, y0 + 1, x0 + n * st + 1.5, y1 - 1, ' '.join(reversed(dolni.split())), I, druha, I, I, I, I)
SAW = _pila_hr()

def _stetec(x, w, h, barva):   # štětec jako ikona v návodu, různě široký, špička v barvě
    return ('<g transform="translate(%s 0)"><rect x="%s" y="3" width="5" height="%s" rx="2.5" fill="#C88B4A" stroke="%s" stroke-width="1.6"/>'
            '<rect x="%s" y="%s" width="%s" height="5" fill="#C3C8CF" stroke="%s" stroke-width="1.6"/>'
            '<path d="M%s %s h%s l1 %s h-%s Z" fill="%s" stroke="%s" stroke-width="1.6" stroke-linejoin="round"/></g>') % (
        x, (w - 5) / 2, 18, I, 0, 20, w, I, 0, 25, w, h, w + 2, barva, I)
STETCE = ('<svg viewBox="-2 0 50 40">' + _stetec(0, 8, 8, '#758264') + _stetec(14, 11, 10, '#E0B33E') + _stetec(31, 14, 12, '#925948') + '</svg>')

# Pokosnice jako v návodu (render3d), podle skutečné: černá U-lišta, rovné drážky naproti sobě, šikmé 45°.
import sys, re as _re
sys.path.insert(0, ROOT)
from render3d import box as _box, render as _render, MATS as _MATS
_MATS['navy'] = ('#26306E', 1.0); _MATS['yel'] = ('#F2B51B', 1.0)
def _pokos_svg():
    RED, BLUE, GREEN = '#C8102E', '#0B5CAD', '#1E8A3A'
    L0, L1, H, XS = 25, 260, 55, 142
    def wall(y0, y1, slots, sw=3.0):
        xs = [L0] + sum(([q - sw / 2, q + sw / 2] for q in sorted(slots)), []) + [L1]
        return [_box(a, b, y0, y1, 5, H, 'dark') for a, b in zip(xs[::2], xs[1::2])]
    sol = [_box(0, 285, -5, 85, 0, 5, 'dark')] + wall(70, 80, [XS, 165, 130])
    cuts = [-30, L0, XS, L1, 330]   # hranolek po kouscích podle drážek, ať ho zadní stěna nepřekreslí
    sol += [_box(a, b, 11, 31, 5, 25, 'wood2') for a, b in zip(cuts, cuts[1:])] + wall(0, 10, [XS, 95, 200])
    b0, b1 = XS - .6, XS + .6   # pilka jako ta z krabice: celý list sedí v rovných drážkách (začátek řezu)
    sol += [_box(b0, b1, -30, 100, H - 4, H + 34, 'metal'),
            _box(XS - 6, XS + 6, -105, -30, H + 2, H + 30, 'navy')]
    ov = [{'t': 'path', 'pts': [(XS, 11, 25), (XS, 31, 25)], 'col': RED, 'w': 0.35},
          {'t': 'arrow', 'pts': [(XS, -30, H + 48), (XS, -100, H + 48)]},
          {'t': 'path', 'pts': [(XS - 6.1, -96, H + 16), (XS - 6.1, -40, H + 16)], 'col': '#F2B51B', 'w': 0.5},
          {'t': 'tag', 'pts': [(XS + 14, 5, H + 6)], 'text': '✓', 'col': GREEN},
          {'t': 'tag', 'pts': [(95, 5, H + 6)], 'text': '✕', 'col': RED}, {'t': 'tag', 'pts': [(200, 5, H + 6)], 'text': '✕', 'col': RED}]
    return _re.sub(r' style="width:[^"]*"', '', _render(sol, az=222, el=58, overlays=ov, max_w=60, max_h=40, pad=6), count=1)
POKOS_SVG = _pokos_svg()

# (třída, šířka × výška výřezu v mm, obsah)
ZACATEK = ('zac', '<div class="card">%s<div><b>Něco ti zbylo? Nelekej se – to jsou náhradní díly.</b>'
           '<span>Spadlý díl ale vždycky posbírej.</span></div></div>' % ICON)
VRUT30 = ('vrut', '<b>27×</b> Vrut 3,5%s×%s30 (z%stoho 9%snáhradních)<small>lišty, štíty a%sstřecha · nerez</small>' % (NB, NB, NB, NB, NB))
VRUT16 = ('vrut', '<b>22×</b> Vrut 3%s×%s16 (z%stoho 6%snáhradních)<small>plexi a%spanty · nerez</small>' % (NB, NB, NB, NB, NB))

PILA = ('pila', '<div class="card">%s<div><b>Japonská pilka řeže, když ji táhneš k%ssobě.</b>'
        '<span>Klasická pila řeže tlakem. Netlač a%sřež dvojitou řadou zubů.</span></div></div>' % (SAW, NB, NB))
STETEC = ('stetec', '<div class="card">%s<div><b>Každá barva má svůj štětec.</b>'
          '<span>Který na kterou? To je na tobě.<br>Štětec hned umyj vodou a mýdlem.</span></div></div>' % STETCE)
POKOS = ('pokos', '<div class="card"><b class="t">Jak řezat v%spokosnici</b><div class="in">%s<div class="pr"><ol>'
         '<li>Dřevo k%spřední stěně.</li><li>Přitlač ho prsty k%sní – daleko od drážky.</li><li>Pilku do <b class="ok">rovné</b> drážky, táhni k%ssobě.</li></ol>'
         '<span>Táta drží pokosnici. Stejně v%skrocích 6 a%s10.</span></div></div></div>' % (NB, POKOS_SVG, NB, NB, NB, NB, NB))

CSS = '''
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: Rubik, sans-serif; color: #1d2430; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.st { position: relative; outline: 0.25mm dashed #aab3c0; outline-offset: -0.125mm; background: #fff; }
.zac { width: 127mm; height: 17mm; padding: 1.2mm 1mm; }
.zac .card { height: 100%; display: flex; align-items: center; gap: 2.6mm; background: #EAF4FD; border-radius: 2.97mm; padding: 0 3mm; }
.zac svg { flex: none; width: 10mm; height: 10mm; }
.zac b { display: block; font-weight: 800; font-size: 3.6mm; line-height: 1.25; }
.zac span { display: block; font-size: 3.1mm; line-height: 1.25; color: #5d6877; }
.pila { width: 130mm; height: 13mm; padding: 1mm 1mm; }
.zac .card, .pila .card { height: 100%; display: flex; align-items: center; gap: 2.6mm; background: #EAF4FD; border-radius: 2.97mm; padding: 0 3mm; }
.pila svg { flex: none; width: 25mm; height: 9mm; }
.pila b { display: block; font-weight: 800; font-size: 3.6mm; line-height: 1.25; }
.pila span { display: block; font-size: 3.1mm; line-height: 1.25; color: #5d6877; }
.stetec { width: 92mm; height: 16mm; padding: 1mm; }
.stetec .card { height: 100%; display: flex; align-items: center; gap: 2.6mm; background: #EAF4FD; border-radius: 2.97mm; padding: 0 3mm; }
.stetec svg { flex: none; width: 13mm; height: 10.4mm; }
.stetec b { display: block; font-weight: 800; font-size: 3.6mm; line-height: 1.25; }
.stetec span { display: block; font-size: 3.1mm; line-height: 1.25; color: #5d6877; }
.pokos { width: 94mm; height: 43mm; padding: 1mm; }
.pila .card, .pokos .card, .stetec .card { border: 0.42mm solid #8DB4DA; }
.pokos .card { height: 100%; background: #EAF4FD; border-radius: 2.97mm; padding: 2.2mm 3mm; display: flex; flex-direction: column; gap: 1.2mm; }
.pokos .t { font-weight: 800; font-size: 3.6mm; line-height: 1.2; }
.pokos .in { display: flex; align-items: center; gap: 1.5mm; margin: -1mm 0; }
.pokos .pr { display: flex; flex-direction: column; gap: 1.6mm; }
.pokos svg { flex: none; width: 40mm; height: auto; font-family: Rubik, sans-serif; }
.pokos .ok { color: #1E8A3A; }
.pokos ol { padding-left: 3.6mm; font-size: 2.9mm; line-height: 1.25; font-weight: 600; display: flex; flex-direction: column; gap: 1mm; }
.pokos span { font-size: 2.9mm; color: #5d6877; }
.vrut { width: 60mm; height: 15mm; padding: 2mm 1.5mm 0 3.5mm; font-size: 3.42mm; line-height: 1.25; }
.vrut b { font-weight: 800; }
.vrut small { display: block; color: #5d6877; font-size: 2.97mm; line-height: 1.3; margin-top: .3mm; }
'''

def st(s):
    return '<div class="st %s">%s</div>' % s

ARCH = '''<!doctype html><html lang="cs"><head><meta charset="utf-8"><title>Doplňky do návodu – Ptačí bistro</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700;800&display=swap">
<style>@page { size: A4 portrait; margin: 0; }%s
.arch { width: 210mm; height: 297mm; padding: 7mm 9mm; page-break-after: always; overflow: hidden; }
.hl { font-size: 3.2mm; line-height: 1.35; color: #5d6877; margin-bottom: 4mm; }
.hl b { color: #1d2430; }
.r { display: flex; gap: 3mm; margin-bottom: 1.2mm; }
</style></head><body><div class="arch">
<p class="hl"><b>Doplňky do návodu</b> – tiskni na 100 %%, ideálně na samolepicí papír (jinak nalep lepidlem). Do každého návodu 6 nálepek, 2 listy stačí na 8 sad.<br>
<b>Něco ti zbylo?</b> → str. 3 doprostřed volného místa pod „Pravidla stavitele“ · <b>27×</b> → str. 4 přes celý řádek „21× Vrut 3,5 × 30…“ (obrázek vrutu nech) · <b>22×</b> → str. 4 přes řádek „18× Vrut 3 × 16…“<br>
<b>Pilka</b> → str. 8, krok 4 mezi kótu 130 a „S TÁTOU“ · <b>Pokosnice</b> → str. 8, krok 5 do volného místa nad hranolkem, vlevo od kreslené pilky · <b>Štětec</b> → str. 21, krok 22 nad dno · Platí i pro návod PLUS</p>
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

# ---------- Doplňky 2 (po kontrole 9. 12.): nové nálepky, 8 sad na 3 listech A4 ----------
KOLIK_SVG = ('<svg viewBox="0 0 40 40"><rect x="4" y="27" width="32" height="7" rx="1.5" fill="#925948" stroke="#1d2430" stroke-width="1.8"/>'
             '<rect x="17" y="9" width="6" height="22" rx="1" fill="#E0BC86" stroke="#1d2430" stroke-width="1.8"/>'
             '<path d="M20 22 V5" stroke="#0B5CAD" stroke-width="2.6" stroke-linecap="round"/><path d="M14 9 L20 2 L26 9 Z" fill="#0B5CAD"/></svg>')
KOLIK = ('kolik', '<div class="card">%s<div><b>Kolík táhni nahoru – ven z%svíka.</b>'
         '<span>Šedá šipka u%sštítu míří ven, ne dolů. Po nasypání kolík zase zastrč.</span></div></div>' % (KOLIK_SVG, NB, NB))
NATIRANI = ('natir', '<div class="card">%s<div><b>Zatímco barva schne, natírej další díl.</b>'
            '<span>Druhou vrstvu dej všem dílům, až první zaschne.</span></div></div>' % STETCE)
PASKY = ('pasky', '<div class="card"><div><b>Pásky sundej, až štíty a%sdno zaschnou – mezitím natírej kroky 27–29.</b>'
         '<span>Pak tužkou znovu napiš písmena dílů.</span></div></div>' % NB)
TATA = ('tata', '<div class="card"><div><b>Bezpečnost:</b> vlasy svázat, rukávy vyhrnout, vrtačka na nízké otáčky. Krok%s4: ruce aspoň 10%scm od čáry. '
        'Hřebík drž dole u%spapíru, kladívko co nejlehčí. Piliny nefoukat, vrták je po vrtání horký. Lepidlo: kapku na papírek, kotouček jen namočit.<br>'
        '<b>Natírání:</b> zatímco jeden díl schne, natírej další. Druhou vrstvu dej všem najednou.</div></div>' % (NB, NB, NB))
CSS2 = CSS + '''
.kolik { width: 94mm; height: 24mm; padding: 1mm; }
.natir { width: 94mm; height: 17mm; padding: 1mm; }
.pasky { width: 94mm; height: 17mm; padding: 1mm; }
.tata { width: 126mm; height: 22mm; padding: 1mm; }
.kolik .card, .natir .card, .pasky .card, .tata .card { height: 100%; display: flex; align-items: center; gap: 2.6mm; background: #EAF4FD; border-radius: 2.97mm; padding: 0 3mm; border: 0.42mm solid #8DB4DA; }
.kolik svg { flex: none; width: 14mm; height: 14mm; }
.natir svg { flex: none; width: 13mm; height: 10.4mm; }
.kolik b, .natir b, .pasky b { display: block; font-weight: 800; font-size: 3.4mm; line-height: 1.22; }
.kolik span, .natir span, .pasky span { display: block; font-size: 3mm; line-height: 1.25; color: #5d6877; margin-top: .4mm; }
.tata .card { background: #fff; }
.tata .card { padding: 0 2.5mm; }
.tata .card div { font-size: 2.7mm; line-height: 1.28; }
.tata b { font-weight: 800; }
'''
ARCH2 = '''<!doctype html><html lang="cs"><head><meta charset="utf-8"><title>Doplňky 2 – Ptačí bistro</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700;800&display=swap">
<style>@page { size: A4 portrait; margin: 0; }%s
.arch { width: 210mm; height: 297mm; padding: 9mm 9mm; page-break-after: always; overflow: hidden; }
.hl { font-size: 3.1mm; line-height: 1.35; color: #5d6877; margin-bottom: 3mm; }
.hl b { color: #1d2430; }
.r { display: flex; gap: 3mm; margin-bottom: 1.5mm; }
</style></head><body>
<div class="arch"><p class="hl"><b>Doplňky 2</b> – tiskni na 100 %%. <b>Pokosnice</b> → str. 8 přes starou nálepku pokosnice · <b>Natírání</b> → str. 21 vpravo nahoře nad lištami (krok 23).</p>%s</div>
<div class="arch"><p class="hl"><b>Kolík</b> → str. 50, krok 66 vpravo od obrázku · <b>Pásky</b> → str. 23, krok 26 pod obrázek nad text.</p>%s</div>
<div class="arch"><p class="hl"><b>Bezpečnost a natírání</b> → list Pro tátu, str. 1, do volného místa dole v rámečku „Rychlé záchrany“ (i v sadě PLUS).</p>%s</div>
</body></html>'''
p1 = ''.join('<div class="r">%s</div>' % (st(POKOS) * 2) for _ in range(4)) + ''.join('<div class="r">%s</div>' % (st(NATIRANI) * 2) for _ in range(4))
p2 = ''.join('<div class="r">%s</div>' % (st(KOLIK) * 2) for _ in range(4)) + ''.join('<div class="r">%s</div>' % (st(PASKY) * 2) for _ in range(4))
p3 = ''.join('<div class="r">%s</div>' % st(TATA) for _ in range(8))
out2 = os.path.join(ROOT, 'doplnky-2.html')
open(out2, 'w').write(ARCH2 % (CSS2, p1, p2, p3))
dst2 = os.path.join(ROOT, 'Ptaci-bistro-doplnky-2.pdf')
pdf(out2, dst2)
shutil.copy(dst2, os.path.join(ROOT, 'tisk', 'Ptaci-bistro-doplnky-2.pdf'))
print('Ptaci-bistro-doplnky-2.pdf')

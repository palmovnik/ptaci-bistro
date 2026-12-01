"""Šablony 1:1 na A3 (420 × 297 mm). SVG je v milimetrech, tiskne se ve 100 %."""
import os
from model import STUD_X, STUD_D, PIN_P, E_SCREW_D, DRAIN, HINGE_X, HINGE_L, HINGE_LEAF

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sablony.html')
INK = '#1d2430'
COL = {'red': '#C8102E', 'green': '#1E8A3A', 'blue': '#0B5CAD', 'purple': '#7B3FB5'}
F = "Rubik, system-ui, sans-serif"


class Sheet:
    def __init__(self, n, title, w=420, h=297, fmt='A3'):
        self.n, self.title, self.e = n, title, []   # n = číslo sáčku
        self.w, self.h, self.fmt = w, h, fmt

    def add(self, s): self.e.append(s)

    def text(self, x, y, s, size=4, w=600, col=INK, anchor='start', rot=0):
        tr = ' transform="rotate(%g %g %g)"' % (rot, x, y) if rot else ''
        self.add('<text x="%g" y="%g" font-size="%g" font-weight="%s" fill="%s" text-anchor="%s" font-family="%s"%s>%s</text>' % (x, y, size, w, col, anchor, F, tr, s))

    def part(self, x, y, w, h, name, sub='', ty=None):
        """obrys dílu + rohové značky pro zarovnání."""
        self.add('<rect x="%g" y="%g" width="%g" height="%g" fill="#FFF8EC" stroke="%s" stroke-width="0.6"/>' % (x, y, w, h, INK))
        for cx, cy, sx, sy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
            self.add('<path d="M%g %g h%g M%g %g v%g" stroke="%s" stroke-width="1.6"/>' % (cx, cy, 12 * sx, cx, cy, 12 * sy, INK))
        cy = y + (ty if ty is not None else h / 2)
        self.text(x + w / 2, cy + 4, name, 13, 800, '#c8baa3', 'middle')
        if sub: self.text(x + w / 2, cy + 12, sub, 3.6, 600, '#8a7a62', 'middle')

    def hole(self, x, y, d, col, label=True, left=False, dx=None, dy=None, bg=False):
        c = COL[col]
        fill = '#FFF8EC' if bg else 'none'
        self.add('<g><circle cx="%g" cy="%g" r="%g" fill="%s" stroke="%s" stroke-width="0.5"/>'
                 '<path d="M%g %g h%g M%g %g v%g" stroke="%s" stroke-width="0.35"/></g>'
                 % (x, y, d / 2 + 1.5, fill, c, x - 5, y, 10, x, y - 5, 10, c))
        if label:
            ox = (-(d / 2 + 3.4) if left else (d / 2 + 3.4)) if dx is None else dx
            oy = -(d / 2 + 2.0) if dy is None else dy
            self.text(x + ox, y + oy, 'ø%d' % d, 3.85, 800, c, 'end' if ox < 0 else 'start')

    def mark(self, x, y):
        """značka tužkou (roh obrysu)"""
        self.add('<path d="M%g %g l2.2 3.8 h-4.4 z" fill="%s"/>' % (x, y - 2.2, INK))

    def stud(self, x, y):
        self.add('<circle cx="%g" cy="%g" r="10" fill="none" stroke="#E07B00" stroke-width="0.5" stroke-dasharray="1.6 1.2"/>'
                 '<circle cx="%g" cy="%g" r="0.9" fill="#E07B00"/>' % (x, y, x, y))

    def ruler(self, x, y, compact=False):
        self.add('<rect x="%g" y="%g" width="100" height="6" fill="#fff" stroke="%s" stroke-width="0.4"/>' % (x, y, INK))
        for i in range(0, 101, 10):
            self.add('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="0.3"/>' % (x + i, y, x + i, y + (6 if i % 50 == 0 else 3.5), INK))
        lbl = 'Kontrola tisku: tento pruh musí měřit přesně 100 mm.'
        self.text(x, y + (10 if compact else 11), lbl, 3.1 if compact else 3.2, 600)

    def svg(self):
        hx, hy = getattr(self, 'hpos', (0, 0))
        if getattr(self, 'compact_head', False):
            # kompaktní hlavička pro list S (horní okraj 20 mm, spodní okraj 10 mm)
            head = ('<g transform="translate(%g %g)">' % (hx, hy)) + (
                '<g transform="translate(18.5 3.5) scale(0.58)">'
                '<path d="M0 3 h14 l1.5 14 a2 2 0 0 1 -2 2 h-13 a2 2 0 0 1 -2 -2 Z" fill="#0B5CAD" stroke="%s" stroke-width="1.1"/>'
                '<path d="M0 3 h14 v-2 a1 1 0 0 0 -1 -1 h-12 a1 1 0 0 0 -1 1 Z" fill="#fff" stroke="%s" stroke-width="1.1"/>'
                '<text x="7" y="14.6" font-size="9" font-weight="800" fill="#fff" text-anchor="middle" font-family="%s">%d</text></g>'
                '<text x="31" y="9.2" font-size="4.8" font-weight="800" fill="%s" font-family="%s">%s</text>'
                '<text x="31" y="15.2" font-size="3.2" font-weight="500" fill="#5d6877" font-family="%s">do sáčku %d · tisk %s</text>'
                '<rect x="65" y="10.8" width="90" height="6.2" rx="1.2" fill="#FDECEC" stroke="#C8102E" stroke-width="0.45"/>'
                '<text x="110" y="15.2" font-size="3.6" font-weight="800" fill="#C8102E" text-anchor="middle" font-family="%s">TISKNI VE SKUTEČNÉ VELIKOSTI 100 %%</text>'
                % (INK, INK, F, self.n, INK, F, self.title, F, self.n, self.fmt, F)) + '</g>'
        else:
            # hlavička: sáček s číslem (stejný jako v návodu) + název + výrazný rámeček 100 %
            head = ('<g transform="translate(%g %g)">' % (hx, hy)) + (
                '<path d="M12 12 h14 l1.5 14 a2 2 0 0 1 -2 2 h-13 a2 2 0 0 1 -2 -2 Z" fill="#0B5CAD" stroke="%s" stroke-width="0.8"/>'
                '<path d="M12 12 h14 v-2 a1 1 0 0 0 -1 -1 h-12 a1 1 0 0 0 -1 1 Z" fill="#fff" stroke="%s" stroke-width="0.8"/>'
                '<text x="19" y="23.6" font-size="9" font-weight="800" fill="#fff" text-anchor="middle" font-family="%s">%d</text>'
                '<text x="33" y="17" font-size="5.5" font-weight="800" fill="%s" font-family="%s">%s</text>'
                '<text x="33" y="24.2" font-size="3.4" font-weight="500" fill="#5d6877" font-family="%s">do sáčku %d · tisk %s</text>'
                '<rect x="69" y="19.5" width="96" height="6.8" rx="1.4" fill="#FDECEC" stroke="#C8102E" stroke-width="0.5"/>'
                '<text x="117" y="24.2" font-size="3.8" font-weight="800" fill="#C8102E" text-anchor="middle" font-family="%s">TISKNI VE SKUTEČNÉ VELIKOSTI 100 %%</text>'
                % (INK, INK, F, self.n, INK, F, self.title, F, self.n, self.fmt, F)) + '</g>'
        return ('<section class="sheet %s"><svg viewBox="0 0 %g %g" width="%gmm" height="%gmm" xmlns="http://www.w3.org/2000/svg">%s%s</svg></section>'
                % ('a4p' if (self.w, self.h) == (210, 297) else 'a4l' if (self.w, self.h) == (297, 210) else 'a3', self.w, self.h, self.w, self.h, head, ''.join(self.e)))


def legend(sh, x, y, items):
    sh.text(x, y, 'Jak na to', 4.2, 800)
    yy = y + 7
    for kind, txt in items:
        if kind in COL:
            sh.hole(x + 5, yy - 1.5, 4, kind, label=False)
        elif kind == 'stud':
            sh.stud(x + 5, yy - 1.5) if False else sh.add('<circle cx="%g" cy="%g" r="4" fill="none" stroke="#E07B00" stroke-width="0.5" stroke-dasharray="1.6 1.2"/><circle cx="%g" cy="%g" r="0.9" fill="#E07B00"/>' % (x + 5, yy - 1.5, x + 5, yy - 1.5))
        elif kind == 'eyemark':
            sh.add('<circle cx="%g" cy="%g" r="3.2" fill="#fff" stroke="#5d6877" stroke-width="0.8"/><circle cx="%g" cy="%g" r="1.1" fill="#5d6877"/>' % (x + 5, yy - 1.5, x + 5, yy - 1.5))
        elif kind == 'mark':
            # trojúhelníková značka + malý hřebík (polygon, aby simulace nepočítala legendu jako roh štítu)
            sh.add('<polygon points="%g,%g %g,%g %g,%g" fill="%s"/>' % (x + 2.5, yy - 3.6, x + 4.7, yy + 0.2, x + 0.3, yy + 0.2, INK))
            sh.add('<g stroke="%s" stroke-width="0.6" stroke-linecap="round"><line x1="%g" y1="%g" x2="%g" y2="%g"/><line x1="%g" y1="%g" x2="%g" y2="%g"/></g>'
                   % (INK, x + 7.2, yy - 4.4, x + 10.0, yy - 4.4, x + 8.6, yy - 4.4, x + 8.6, yy + 0.6))
        elif kind == 'nail':
            sh.add('<g stroke="%s" stroke-width="0.65" stroke-linecap="round"><line x1="%g" y1="%g" x2="%g" y2="%g"/><line x1="%g" y1="%g" x2="%g" y2="%g"/></g>'
                   % (INK, x + 3.2, yy - 4.4, x + 6.8, yy - 4.4, x + 5.0, yy - 4.4, x + 5.0, yy + 1.0))
        elif kind == 'lath':
            sh.add('<rect x="%g" y="%g" width="9" height="4" fill="none" stroke="#9aa3ad" stroke-width="0.55" stroke-dasharray="1.8 1.2"/>' % (x + 0.5, yy - 3.5))
        elif kind == 'hinge':
            sh.add('<rect x="%g" y="%g" width="9" height="4" fill="#e9edf2" stroke="#5d6877" stroke-width="0.5"/>' % (x + 0.5, yy - 3.5))
        elif kind == 'corner':
            sh.add('<path d="M%g %g h6 M%g %g v6" stroke="%s" stroke-width="1.6"/>' % (x + 2, yy - 4.5, x + 2, yy - 4.5, INK))
        elif kind == 'cut':
            sh.add('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="1.4"/>' % (x + 0.5, yy - 1.5, x + 9.5, yy - 1.5, INK))
        lines = txt.split('|')
        for i, l in enumerate(lines):
            sh.text(x + 13, yy + i * 4.6, l, 3.5, 500)
        yy += 6 + 4.6 * len(lines)
    return yy


sheets = []

# ------------------------------------------------------------------ LIST 1: dno A
s = Sheet(2, 'Šablona A · dno (krok 10–12)')
X0, Y0 = 14, 36
s.part(X0, Y0, 300, 220, 'A', 'dno · pohled shora · krok 10–12')
# lišty (obrys) – 30 mm od rohů
for x0, x1, y0, y1 in [(30, 270, 0, 20), (30, 270, 200, 220), (0, 20, 30, 190), (280, 300, 30, 190)]:
    s.add('<rect x="%g" y="%g" width="%g" height="%g" fill="none" stroke="#9aa3ad" stroke-width="0.4" stroke-dasharray="2 1.5"/>' % (X0 + x0, Y0 + y0, x1 - x0, y1 - y0))
for x in (60, 150, 240):
    for y in (10, 210): s.hole(X0 + x, Y0 + y, 4, 'red')
for x in (10, 290):
    for y in (70, 150): s.hole(X0 + x, Y0 + y, 4, 'red', left=x > 150)
for x, y in DRAIN: s.hole(X0 + x, Y0 + y, 6, 'purple')
for x in (39, 261):
    for y in (80, 140): s.hole(X0 + x, Y0 + y, 4, 'red')
legend(s, 326, 44, [
    ('corner', 'Rohy šablony přilož|přesně na rohy dna. Přilep páskou.'),
    ('red', 'Červený křížek:|vrták ø4.'),
    ('purple', 'Fialový křížek:|vrták ø6 (odtok vody).'),
    ('lath', 'Čárkovaný pruh:|poloha lišt B a C.'),
    ('nail', 'Do všech křížků hřebíkem|udělej důlek skrz papír.'),
])
s.ruler(14, 268)
sheets.append(s)

# ------------------------------------------------------------------ LIST 2: střecha E (A3)
s = Sheet(2, 'Šablona E · střecha (krok 13–14)')
X0, YE = 14, 46
s.part(X0, YE, 300, 158, 'E', 'střecha · pohled zvenku · krok 13–14, 26 a 41–42', ty=26)
s.text(X0 + 150, YE - 3, 'horní hrana (ke špičce)', 3.4, 700, '#5d6877', 'middle')
for x in STUD_X:
    for d in STUD_D: s.stud(X0 + x, YE + d + 18)
for x in (39, 261):
    for d in E_SCREW_D: s.hole(X0 + x, YE + d, 4, 'red', label=False, bg=True)
legend(s, 326, 48, [
    ('corner', 'Rohy přilož na rohy desky.|Horní hrana nahoře!'),
    ('red', 'Červený křížek: vrták ø4|(krok 14).'),
    ('stud', 'Kotoučky G (krok 26):|hřebíkem udělej důlek do středu,|kotouček G polož na tečku.|Na křížky až na konci (krok 50).'),
])
s.ruler(14, 268)
sheets.append(s)

# ------------------------------------------------------------------ LIST 3: víko F (A3)
s = Sheet(2, 'Šablona F · víko (krok 16–17)')
X0, YF = 14, 52
s.part(X0, YF, 300, 140, 'F', 'víko · pohled zvenku · krok 16, 17, 25 a 43–45', ty=16)
s.text(X0 + 150, YF - 3, 'horní hrana (u pantů)', 3.4, 700, '#5d6877', 'middle')
for hx in HINGE_X:
    s.add('<rect x="%g" y="%g" width="%g" height="%g" fill="#e9edf2" stroke="#5d6877" stroke-width="0.5"/>' % (X0 + hx, YF, HINGE_L, HINGE_LEAF))
    s.add('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#C8102E" stroke-width="1.2"/><circle cx="%g" cy="%g" r="1.8" fill="#C8102E"/><path d="M%g %g h7 M%g %g v7" stroke="#C8102E" stroke-width="0.45"/>'
          % (X0 + hx, YF + 0.8, X0 + hx, YF + HINGE_LEAF - 0.8, X0 + hx, YF + 6.2, X0 + hx - 3.5, YF + 6.2, X0 + hx, YF + 2.7))
    s.text(X0 + hx + HINGE_L / 2, YF + 8.5, 'pant', 3.4, 700, '#5d6877', 'middle')
# víko F je kreslené tak, jak ho vidíš zepředu: kolík (x=261 v modelu) je vlevo
for x in STUD_X:
    for d in STUD_D:
        if (x, d) != PIN_P: s.stud(X0 + 300 - x, YF + d)
s.add('<circle cx="%g" cy="%g" r="10" fill="none" stroke="#0B5CAD" stroke-width="0.5" stroke-dasharray="1.6 1.2"/>' % (X0 + 300 - PIN_P[0], YF + PIN_P[1]))
s.hole(X0 + 300 - PIN_P[0], YF + PIN_P[1], 8, 'blue', dx=11.5, dy=-6)
legend(s, 326, 48, [
    ('corner', 'Rohy přilož na rohy desky.|Horní hrana nahoře!'),
    ('blue', 'Modrý křížek: vrták ø8 (kolík H,|krok 17) – s odřezkem pod víkem.'),
    ('stud', 'Kotoučky G (krok 25):|hřebíkem udělej důlek do středu,|kotouček G polož na tečku.'),
    ('hinge', 'Pant (krok 43–45): u obou pantů|hřebíkem udělej důlek do levé|červené značky u horní hrany.'),
])
s.ruler(14, 268)
sheets.append(s)

# ------------------------------------------------------------------ SÁČEK 1: štít D (A4 na výšku)
s = Sheet(1, 'Šablona D · štít (krok 2–3)', 210, 297, 'A4')
X0, Y0 = 40, 44
s.add('<path d="M%g %g h130 v65 l-65 -65 l-65 65 z" fill="#F6C9C4"/>' % (X0, Y0))
s.add('<rect x="%g" y="%g" width="130" height="205" fill="none" stroke="#9aa3ad" stroke-width="0.4" stroke-dasharray="2 1.5"/>' % (X0, Y0))
s.add('<path d="M%g %g L%g %g L%g %g L%g %g L%g %g Z" fill="#FFF8EC" stroke="%s" stroke-width="1.4"/>' % (X0, Y0 + 205, X0 + 130, Y0 + 205, X0 + 130, Y0 + 65, X0 + 65, Y0, X0, Y0 + 65, INK))
s.text(X0 + 65, Y0 + 112, 'D', 14, 800, '#b9ab95', 'middle')
legend(s, X0 + 18, Y0 + 132, [
    ('cut', 'Vystřihni po tlusté čáře.'),
    ('corner', 'Přilož na desku D a obkresli|tužkou (použij 2×).'),
])
s.text(X0 + 18, Y0 + 20, 'odpad', 3.4, 700, '#C8102E', 'middle')
s.text(X0 + 112, Y0 + 20, 'odpad', 3.4, 700, '#C8102E', 'middle')
s.ruler(40, 262)
sheets.append(s)

# ------------------------------------------------------------------ SÁČEK 5: plexi P (A4 na šířku)
s = Sheet(5, 'Šablona P · plexi (krok 35–36)', 297, 210, 'A4')
PX, PY = 28, 43
s.part(PX, PY, 240, 110, 'P', 'plexi · použij 2×')
for x in (9, 231):
    for y in (15, 95): s.hole(PX + x, PY + y, 4, 'red', left=x > 120)
legend(s, 28, 166, [
    ('corner', 'Rohy šablony přilož na rohy plexi (ochrannou fólii nech) a přilep páskou.'),
    ('red', 'Červený křížek: vrták ø4 – vrtej přímo skrz šablonu, pomalu. Pak totéž na druhém plexi.'),
])
s.ruler(168, 188, compact=True)
sheets.append(s)

# ------------------------------------------------------------------ SÁČEK 5: poloha štítů S (A4 na šířku, 260 × 180 mm dovnitř mezi lišty)
s = Sheet(5, 'Šablona S · poloha štítů D (krok 31)', 297, 210, 'A4')
s.compact_head = True
SX, SY = 18.5, 20
s.ruler(178.5, 4, compact=True)
s.add('<rect x="%g" y="%g" width="260" height="180" fill="#FFF8EC" stroke="%s" stroke-width="1.2"/>' % (SX, SY, INK))
for gx in (10, 232):
    s.add('<rect x="%g" y="%g" width="18" height="130" fill="none" stroke="#5d6877" stroke-width="0.5" stroke-dasharray="2 1.5"/>' % (SX + gx, SY + 25))
    for cx, cy in ((gx, 25), (gx + 18, 25), (gx, 155), (gx + 18, 155)):
        s.mark(SX + cx, SY + cy)
    s.text(SX + gx + 9, SY + 90, 'štít D', 6.2, 700, '#5d6877', 'middle', -90)
s.text(SX + 130, SY + 56, 'S', 14, 800, '#b9ab95', 'middle')
s.text(SX + 130, SY + 68, 'poloha štítů D na dně · krok 31', 3.6, 600, '#6e604b', 'middle')
legend(s, SX + 58, SY + 86, [
    ('cut', 'Vystřihni po tlusté čáře a vlož|dovnitř dna přesně mezi lišty.'),
    ('mark', 'V každém černém trojúhelníčku ▲ (8×)|udělej hřebíkem důlek – to jsou rohy štítů D.'),
])
sheets.append(s)
sheets.sort(key=lambda q: q.n)

CSS = '''
@page { margin: 0; }
@page a3 { size: 420mm 297mm; margin: 0; }
@page a4p { size: 210mm 297mm; margin: 0; }
@page a4l { size: 297mm 210mm; margin: 0; }
html, body { margin: 0; background: #fff; }
.sheet { break-after: page; overflow: hidden; }
.a3 { page: a3; width: 420mm; height: 297mm; }
.a4p { page: a4p; width: 210mm; height: 297mm; }
.a4l { page: a4l; width: 297mm; height: 210mm; }
.sheet svg { display: block; }
'''
html = ('<!doctype html><html lang="cs"><head><meta charset="utf-8"><title>Ptačí bistro – šablony</title>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:wght@500;600;700;800&display=swap">'
        '<style>%s</style></head><body>%s</body></html>' % (CSS, ''.join(sh.svg() for sh in sheets)))
open(OUT, 'w').write(html)
print('sheets', len(sheets))

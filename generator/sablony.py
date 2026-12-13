"""Šablony 1:1 na A3 (420 × 297 mm). SVG je v milimetrech, tiskne se ve 100 %."""
import os, math
from model import E_W, F_W, STUD_X, STUD_D, PIN_P, E_SCREW_D, DRAIN, HINGE_X, HINGE_L, HINGE_LEAF

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sablony.html')   # výstup v kořeni repa (živá adresa)
INK = '#1d2430'
PHASE_COL = {1: '#E07B00', 2: '#0B5CAD', 3: '#B83280', 4: '#2E8B57', 5: '#0E8C8C', 6: '#C8402E', 7: '#7A55C2'}   # jako v návodu
COL = {'red': '#C8102E', 'green': '#1E8A3A', 'blue': '#0B5CAD', 'purple': '#7B3FB5'}
F = "Rubik, system-ui, sans-serif"


class Sheet:
    def __init__(self, n, title, w=420, h=297, fmt='A3'):
        self.n, self.title, self.e = n, title, []   # n = číslo sáčku
        self.top = []   # řezné obrysy + rohové značky: kreslí se až nakonec, nad vším ostatním
        self.w, self.h, self.fmt = w, h, fmt

    def add(self, s): self.e.append(s)

    def text(self, x, y, s, size=4, w=600, col=INK, anchor='start', rot=0):
        tr = ' transform="rotate(%g %g %g)"' % (rot, x, y) if rot else ''
        self.add('<text x="%g" y="%g" font-size="%g" font-weight="%s" fill="%s" text-anchor="%s" font-family="%s"%s>%s</text>' % (x, y, size, w, col, anchor, F, tr, s))

    def part(self, x, y, w, h, name, sub='', ty=None):
        """obrys dílu + rohové značky pro zarovnání."""
        self.add('<rect x="%g" y="%g" width="%g" height="%g" fill="#FFF8EC"/>' % (x, y, w, h))
        # řezná čára plnou tloušťkou až nad pruhy, panty a značkami
        self.top.append('<rect x="%g" y="%g" width="%g" height="%g" fill="none" stroke="%s" stroke-width="1.4" stroke-linejoin="miter"/>' % (x, y, w, h, INK))
        # rohová značka: jeden plný „L“ úhelník lícující s vnější hranou řezné čáry (bez schodu), zesílený jen dovnitř
        o, t, a = 0.7, 1.5, 12   # o = polovina čáry, t = zesílení dovnitř, a = délka ramene
        for cx, cy, sx, sy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
            pts = [(-o, -o), (a, -o), (a, t), (t, t), (t, a), (-o, a)]
            self.top.append('<path d="M%s Z" fill="%s"/>' % (' L'.join('%g %g' % (round(cx + sx * u, 3), round(cy + sy * v, 3)) for u, v in pts), INK))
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
        self.add('<circle class="tgt" cx="%g" cy="%g" r="2.6" fill="#fff" stroke="%s" stroke-width="0.45"/>'
                 '<path d="M%g %gh7.2M%g %gv7.2" stroke="%s" stroke-width="0.3"/>' % (x, y, INK, x - 3.6, y, x, y - 3.6, INK))

    def stud(self, x, y):
        """kotouček G: jen oranžová tečka (důlek), bez obrysu kotoučku"""
        self.add('<circle cx="%g" cy="%g" r="2.4" fill="none" stroke="#E07B00" stroke-width="0.5"/>'
                 '<circle cx="%g" cy="%g" r="0.9" fill="#E07B00"/>' % (x, y, x, y))

    def ruler(self, x, y, compact=False):
        self.add('<rect x="%g" y="%g" width="100" height="6" fill="#fff" stroke="%s" stroke-width="0.4"/>' % (x, y, INK))
        for i in range(0, 101, 10):
            self.add('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="0.3"/>' % (x + i, y, x + i, y + (6 if i % 50 == 0 else 3.5), INK))
        lbl = 'Kontrola tisku: tento pruh musí měřit přesně 100 mm.'
        self.text(x, y + (10 if compact else 11), lbl, 3.1 if compact else 3.2, 600)

    def svg(self):
        hx, hy = getattr(self, 'hpos', (0, 0)); hs = getattr(self, 'hscale', 1)
        # hlavička: sáček s číslem (stejný jako v návodu) + název + výrazný rámeček 100 %
        head = ('<g transform="translate(%g %g) scale(%g)">' % (hx, hy, hs)) + (
            '<path d="M12 12 h14 l1.5 14 a2 2 0 0 1 -2 2 h-13 a2 2 0 0 1 -2 -2 Z" fill="%s" stroke="%s" stroke-width="0.8"/>'
            '<path d="M12 12 h14 v-2 a1 1 0 0 0 -1 -1 h-12 a1 1 0 0 0 -1 1 Z" fill="#fff" stroke="%s" stroke-width="0.8"/>'
            '<text x="19" y="23.6" font-size="9" font-weight="800" fill="#fff" text-anchor="middle" font-family="%s">%d</text>'
            '<text x="33" y="21" font-size="5.5" font-weight="800" fill="%s" font-family="%s">%s</text>'
            % (PHASE_COL.get(self.n, '#0B5CAD'), INK, INK, F, self.n, INK, F, self.title)) + '</g>'   # jen sáček a název: číslo sáčku je v ikoně, formát v názvu souboru, 100 % řeší dospělý (pokyny k tisku)
        return ('<section class="sheet %s"><svg viewBox="0 0 %g %g" width="%gmm" height="%gmm" xmlns="http://www.w3.org/2000/svg">%s%s</svg></section>'
                % ('a4p' if (self.w, self.h) == (210, 297) else 'a4l' if (self.w, self.h) == (297, 210) else 'a3', self.w, self.h, self.w, self.h, ''.join(self.e), head + ''.join(self.top)))


def legend(sh, x, y, items):
    sh.text(x, y, 'Jak na to', 4.2, 800)
    yy = y + 7
    for kind, txt in items:
        lines = txt.split('|')
        yt = yy; yy = yt + 2.3 * (len(lines) - 1)   # ikona na střed víceřádkového textu
        if kind == 'blue':   # zmenšená (0,5×) kresba ze šablony F: křížek ø8 v čárkovaném kruhu
            cx, cy, c = x + 5, yy - 1.5, COL['blue']
            sh.add('<circle cx="%g" cy="%g" r="5" fill="none" stroke="%s" stroke-width="0.35" stroke-dasharray="0.8 0.6"/>'
                   '<circle cx="%g" cy="%g" r="2.75" fill="none" stroke="%s" stroke-width="0.4"/>'
                   '<path d="M%g %g h5 M%g %g v5" stroke="%s" stroke-width="0.3"/>' % (cx, cy, c, cx, cy, c, cx - 2.5, cy, cx, cy - 2.5, c))
        elif kind in COL:
            sh.hole(x + 5, yy - 1.5, 4, kind, label=False)
        elif kind == 'stud':
            sh.add('<circle cx="%g" cy="%g" r="2.4" fill="none" stroke="#E07B00" stroke-width="0.5"/><circle cx="%g" cy="%g" r="0.9" fill="#E07B00"/>' % (x + 5, yy - 1.5, x + 5, yy - 1.5))
        elif kind == 'eyemark':
            sh.add('<circle cx="%g" cy="%g" r="3.2" fill="#fff" stroke="#5d6877" stroke-width="0.8"/><circle cx="%g" cy="%g" r="1.1" fill="#5d6877"/>' % (x + 5, yy - 1.5, x + 5, yy - 1.5))
        elif kind == 'mark':
            # terčík + malý hřebík (bez class=tgt, aby simulace nepočítala legendu jako roh štítu)
            sh.add('<circle cx="%g" cy="%g" r="2.2" fill="#fff" stroke="%s" stroke-width="0.45"/><path d="M%g %gh6M%g %gv6" stroke="%s" stroke-width="0.3"/>'
                   % (x + 2.5, yy - 1.7, INK, x - 0.5, yy - 1.7, x + 2.5, yy - 4.7, INK))
            sh.add('<path d="M%g %g h3.6 v0.8 h-1.3 v3.6 l-0.5 1.2 l-0.5 -1.2 v-3.6 h-1.3 Z" fill="#9aa3ad" stroke="%s" stroke-width="0.3" stroke-linejoin="round"/>' % (x + 6.8, yy - 4.8, INK))
        elif kind == 'nail':   # hřebík: hlavička, dřík, hrot
            sh.add('<path d="M%g %g h4.4 v0.9 h-1.6 v4.4 l-0.6 1.4 l-0.6 -1.4 v-4.4 h-1.6 Z" fill="#9aa3ad" stroke="%s" stroke-width="0.35" stroke-linejoin="round"/>' % (x + 2.8, yy - 5, INK))
        elif kind == 'lath':
            sh.add('<rect x="%g" y="%g" width="9" height="4" fill="none" stroke="#9aa3ad" stroke-width="0.55" stroke-dasharray="1.8 1.2"/>' % (x + 0.5, yy - 3.5))
        elif kind == 'hinge':   # pant + černá značka na levém konci (jako na šabloně)
            sh.add('<rect x="%g" y="%g" width="9" height="4" fill="#e9edf2" stroke="#5d6877" stroke-width="0.5"/>' % (x + 0.5, yy - 3.5))
            sh.add('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="0.8"/><circle cx="%g" cy="%g" r="1.1" fill="%s"/>' % (x + 0.5, yy - 3.5, x + 0.5, yy + 0.5, INK, x + 0.5, yy - 1.5, INK))
        elif kind == 'corner':
            sh.add('<path d="M%g %g H%g V%g" fill="none" stroke="%s" stroke-width="1.6" stroke-linejoin="miter" stroke-linecap="butt"/>' % (x + 8, yy - 4.5, x + 2, yy + 1.5, INK))
        elif kind == 'pencil':   # tužka (obkreslení)
            sh.add('<g transform="rotate(-35 %g %g)"><rect x="%g" y="%g" width="7" height="2.4" fill="#F2B33D" stroke="%s" stroke-width="0.4"/>'
                   '<path d="M%g %g l2.4 1.2 l-2.4 1.2 Z" fill="#f3dfbf" stroke="%s" stroke-width="0.4" stroke-linejoin="round"/></g>'
                   % (x + 5, yy - 1.5, x + 0.8, yy - 2.7, INK, x + 7.8, yy - 2.7, INK))
        elif kind == 'cut':
            sh.add('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="1.4"/>' % (x + 0.5, yy - 1.5, x + 9.5, yy - 1.5, INK))
        yy = yt
        for i, l in enumerate(lines):
            sh.text(x + 13, yy + i * 4.6, l, 3.5, 500)
        yy += 6 + 4.6 * len(lines)
    return yy


sheets = []

# ------------------------------------------------------------------ LIST 1: dno A
s = Sheet(2, 'Šablona A · dno (kroky 12–13)')
X0, Y0 = 14, 36
s.part(X0, Y0, 300, 220, 'A', 'dno · pohled shora · kroky 12–13')
# lišty (obrys) – 30 mm od rohů
for x0, x1, y0, y1 in [(30, 270, 0, 20), (30, 270, 200, 220), (0, 20, 30, 190), (280, 300, 30, 190)]:
    s.add('<rect x="%g" y="%g" width="%g" height="%g" fill="none" stroke="#9aa3ad" stroke-width="0.4" stroke-dasharray="2 1.5"/>' % (X0 + x0, Y0 + y0, x1 - x0, y1 - y0))
for x in (70, 150, 230):
    for y in (10, 210): s.hole(X0 + x, Y0 + y, 4, 'red')
for x in (10, 290):   # popisek dovnitř pruhu lišty (dál od řezné čáry)
    for y in (70, 150): s.hole(X0 + x, Y0 + y, 4, 'red', dx=2 if x < 150 else -2, dy=-5.5)
for x, y in DRAIN: s.hole(X0 + x, Y0 + y, 4, 'red')
for x in (39, 261):
    for y in (80, 140): s.hole(X0 + x, Y0 + y, 4, 'red')
legend(s, 326, 44, [
    ('cut', 'Vystřihni po tlusté čáře.'),
    ('corner', 'Rohy šablony přilož|přesně na rohy dna. Přilep páskou.'),
    ('red', 'Červený křížek: VRTÁ SE – vrták ø4,|všech 24 (vnitřní 2 řady po 5 = odtok).'),
    ('lath', 'Čárkovaný pruh:|poloha lišt B a C.'),
    ('nail', 'Do všech křížků hřebíkem|udělej důlek skrz papír.'),
])
s.ruler(14, 268)
sheets.append(s)

# ------------------------------------------------------------------ LIST 2: střecha E (A3)
s = Sheet(2, 'Šablona E · střecha (kroky 14–18)')
X0, YE = 14, 46
s.part(X0, YE, 300, E_W, 'E', 'střecha · pohled zvenku · kroky 14–18, 31 a 52–54', ty=26)
s.text(X0 + 150, YE - 3, 'horní hrana (u hřebene)', 3.4, 700, '#5d6877', 'middle')
for x in STUD_X:
    for d in STUD_D: s.stud(X0 + x, YE + d + 18)
for x in (39, 261):
    for d in E_SCREW_D: s.hole(X0 + x, YE + d, 4, 'red', bg=True)
legend(s, 326, 48, [
    ('cut', 'Vystřihni po tlusté čáře.'),
    ('corner', 'Rohy přilož na rohy desky.|Horní hrana nahoře!'),
    ('red', 'Červený křížek: VRTÁ SE – vrták ø4|(krok 15). Kotouček na něj přilepíš|až na konci (krok 65).'),
    ('stud', 'Oranžová tečka: NEVRTÁ SE – jen důlek,|v kroku 31 sem přilepíš kotouček G.'),
    ('nail', 'Do všech značek hřebíkem|udělej důlek skrz papír.'),
])
s.ruler(14, 268)
sheets.append(s)

# ------------------------------------------------------------------ LIST 3: víko F (A3)
s = Sheet(2, 'Šablona F · víko (kroky 19–20)')
X0, YF = 14, 52
s.part(X0, YF, 300, F_W, 'F', 'víko · pohled zvenku · kroky 19–20, 30, 55–58 a 61', ty=16)
s.text(X0 + 150, YF - 3, 'horní hrana (u pantů)', 3.4, 700, '#5d6877', 'middle')
for hx in HINGE_X:
    s.add('<rect x="%g" y="%g" width="%g" height="%g" fill="#e9edf2" stroke="#5d6877" stroke-width="0.5"/>' % (X0 + hx, YF, HINGE_L, HINGE_LEAF))
    s.add('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#1d2430" stroke-width="1.2"/><circle cx="%g" cy="%g" r="1.8" fill="#1d2430"/><path d="M%g %g h7 M%g %g v7" stroke="#1d2430" stroke-width="0.45"/>'
          % (X0 + hx, YF + 0.8, X0 + hx, YF + HINGE_LEAF, X0 + hx, YF + 6.2, X0 + hx - 3.5, YF + 6.2, X0 + hx, YF + 2.7))
    s.text(X0 + hx + HINGE_L / 2, YF + 8.5, 'pant', 3.4, 700, '#5d6877', 'middle')
# víko F je kreslené tak, jak ho vidíš zepředu: kolík (x=261 v modelu) je vlevo
for x in STUD_X:
    for d in STUD_D:
        if (x, d) != PIN_P: s.stud(X0 + 300 - x, YF + d)
_n = round(2 * math.pi * 10 / 2.8); _k = 2 * math.pi * 10 / (_n * 2.8)   # celý počet dílků po obvodu
s.add('<circle cx="%g" cy="%g" r="10" fill="none" stroke="#0B5CAD" stroke-width="0.5" stroke-dasharray="%.4f %.4f"/>' % (X0 + 300 - PIN_P[0], YF + PIN_P[1], 1.6 * _k, 1.2 * _k))
s.hole(X0 + 300 - PIN_P[0], YF + PIN_P[1], 8, 'blue', dx=11.5, dy=-6)
legend(s, 326, 48, [
    ('cut', 'Vystřihni po tlusté čáře.'),
    ('corner', 'Rohy přilož na rohy desky.|Horní hrana nahoře!'),
    ('blue', 'Modrý křížek: ZATÍM NEVRTEJ – jen důlek,|díra pro kolík H se vrtá až v kroku 61.'),
    ('stud', 'Oranžová tečka: NEVRTÁ SE – jen důlek,|v kroku 30 sem přilepíš kotouček G.'),
    ('nail', 'Do všech značek hřebíkem|udělej důlek skrz papír.'),
    ('hinge', 'Pant (kroky 55–58): u obou pantů|ťukni hřebíkem do černé značky|na levém konci pantu (jen důlek).'),
])
s.ruler(14, 268)
sheets.append(s)

# ------------------------------------------------------------------ SÁČEK 1: štít D (A4 na výšku)
s = Sheet(1, 'Šablona D · štít (kroky 2–3)', 210, 297, 'A4')
X0, Y0 = 40, 44
s.add('<path d="M%g %g h130 v65 l-65 -65 l-65 65 z" fill="#F6C9C4"/>' % (X0, Y0))
s.add('<rect x="%g" y="%g" width="130" height="205" fill="none" stroke="#9aa3ad" stroke-width="0.4" stroke-dasharray="2 1.5"/>' % (X0, Y0))
s.add('<path d="M%g %g L%g %g L%g %g L%g %g L%g %g Z" fill="#FFF8EC"/>' % (X0, Y0 + 205, X0 + 130, Y0 + 205, X0 + 130, Y0 + 65, X0 + 65, Y0, X0, Y0 + 65))
s.top.append('<path d="M%g %g L%g %g L%g %g L%g %g L%g %g Z" fill="none" stroke="%s" stroke-width="1.4" stroke-linejoin="miter"/>' % (X0, Y0 + 205, X0 + 130, Y0 + 205, X0 + 130, Y0 + 65, X0 + 65, Y0, X0, Y0 + 65, INK))
s.text(X0 + 65, Y0 + 112, 'D', 14, 800, '#b9ab95', 'middle')
legend(s, X0 + 18, Y0 + 132, [
    ('cut', 'Vystřihni po tlusté čáře.'),
    ('pencil', 'Přilož na desku D a obkresli|tužkou (použij 2×).'),
])
s.text(X0 + 18, Y0 + 20, 'odpad', 3.4, 700, '#C8102E', 'middle')
s.text(X0 + 112, Y0 + 20, 'odpad', 3.4, 700, '#C8102E', 'middle')
s.ruler(40, 262)
sheets.append(s)

# ------------------------------------------------------------------ SÁČEK 5: plexi P (A4 na šířku)
s = Sheet(5, 'Šablona P · plexi (kroky 43–44)', 297, 210, 'A4')
PX, PY = 28, 38
s.part(PX, PY, 240, 110, 'P', 'plexi · použij 2×')
for x in (9, 231):
    for y in (15, 95): s.hole(PX + x, PY + y, 4, 'red', left=x > 120)
legend(s, 28, 160, [
    ('cut', 'Vystřihni po tlusté čáře.'),
    ('corner', 'Rohy šablony přilož na rohy plexi|(ochrannou fólii nech) a přilep páskou.'),
    ('red', 'Červený křížek: vrták ø4 – vrtej přímo skrz|šablonu, pomalu. Pak totéž na druhém plexi.'),
])
s.ruler(168, 188, compact=True)
sheets.append(s)

# ------------------------------------------------------------------ SÁČEK 5: poloha štítů S (A4 na šířku, 260 × 180 mm dovnitř mezi lišty)
s = Sheet(5, 'Šablona S · poloha štítů D (krok 38)', 297, 210, 'A4')
SX, SY = 18.5, 15   # rámeček 260 × 180 svisle na střed listu: okraj 15 mm nahoře i dole
s.hpos, s.hscale = (SX + 3 - 10 * 0.65, SY + 3 - 9 * 0.65), 0.65   # list S je skoro celý šablona: menší hlavička uvnitř rámečku vlevo nahoře
s.add('<rect x="%g" y="%g" width="260" height="180" fill="#FFF8EC"/>' % (SX, SY))
s.top.append('<rect x="%g" y="%g" width="260" height="180" fill="none" stroke="%s" stroke-width="1.2" stroke-linejoin="miter"/>' % (SX, SY, INK))
def dashed(x1, y1, x2, y2, skip=3.6, d=2.0, g=1.5):
    """čárkovaná úsečka mezi terčíky: začíná i končí celou čárkou hned za ramenem křížku (souměrně)"""
    L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L
    ln = L - 2 * skip; n = max(1, round((ln + g) / (d + g))); k = ln / (n * d + (n - 1) * g)
    s.add('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#5d6877" stroke-width="0.5" stroke-dasharray="%.4f %.4f"/>'
          % (round(x1 + ux * skip, 3), round(y1 + uy * skip, 3), round(x2 - ux * skip, 3), round(y2 - uy * skip, 3), d * k, g * k))
for gx in (10, 232):
    c = [(SX + gx, SY + 25), (SX + gx + 18, SY + 25), (SX + gx + 18, SY + 155), (SX + gx, SY + 155)]
    for i in range(4): dashed(*c[i], *c[(i + 1) % 4])
    for cx, cy in c: s.mark(cx, cy)
    # otočený text: střed výšky velkých písmen (~0,36 em) leží 2,2 mm vlevo od účaří → posun doprava
    s.text(SX + gx + 9 + 0.36 * 6.2, SY + 90, 'štít D', 6.2, 700, '#5d6877', 'middle', -90)
s.text(SX + 130, SY + 46, 'S', 14, 800, '#b9ab95', 'middle')
s.text(SX + 130, SY + 58, 'poloha štítů D na dně · krok 38', 3.6, 600, '#6e604b', 'middle')
legend(s, SX + 58, SY + 76, [
    ('cut', 'Vystřihni po tlusté čáře a polož|na dno přesně mezi lišty.'),
    ('mark', 'Do středu každého terčíku (8×)|ťukni hřebíkem důlek – to jsou rohy štítů D.'),
])
s.ruler(SX + 58, SY + 154, compact=True)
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
open(OUT, 'w').write(html)   # všechny listy (pro simulaci a kontrolu)
# k tisku dva soubory podle formátu papíru: A4 (D, P, S) a A3 (A, E, F)
for fmt in ('A4', 'A3'):
    part = [sh for sh in sheets if sh.fmt == fmt]
    open(OUT.replace('sablony.html', 'sablony-%s.html' % fmt), 'w').write(html.replace(''.join(sh.svg() for sh in sheets), ''.join(sh.svg() for sh in part)))
print('sheets', len(sheets))

import math
# NOVÉ KROKY – jeden úkon = jeden krok, dva kroky na stránku (jako u stavebnice).
# Spouští se z build.py (exec), takže vidí všechny jeho funkce a hotové obrázky.

W2, H2 = 40, 31          # velikost 3D obrázku ve sloupci
PH = {1: (1, 'Řezání', 1, '2,5–3,5 h'), 2: (2, 'Šablony a vrtání', 2, '1–1,5 h'), 3: (3, 'Barvy a výstupky', 3, '2,5 h + noc schnutí'),
      4: (4, 'Dno', 4, '30–40 min'), 5: (5, 'Zásobník', 5, '1,5–2 h'), 6: (6, 'Střecha', 6, '1,5–2 h + noc schnutí'), 7: (7, 'Ptačí menu', 7, '15 min')}
GR, YE, RD = 'green', 'yellow', 'red'     # od fáze 3 jsou díly natřené (vrtá se PŘED barvením, montuje PO něm)


def P2(ph, a, b):
    page('<div class="s-two">' + a + b + '</div>', *PH[ph])


def P1(ph, a):
    page('<div class="s-one">' + a + '</div>', *PH[ph])


T_HR = lambda w=6, h=2.4: thumb([box(0, 300, 0, 20, 0, 20)], w, h)
T_ROD = lambda w=6, h=2.4: thumb([cyl((0, 0, 0), (1, 0, 0), 10, 260, 'wood2')], w, h)
T_PEG = lambda w=1.4, h=3.2: thumb([cyl((0, 0, 0), (0, 0, 1), 4, 60, 'wood2')], w, h)
ODR_W, ODR_L = 75, 300   # odřezek ze zbytku spárovky: 75 × 300 × 18 (simulace.py, nákupní seznam)
T_ODR = lambda w=2.6, h=2: thumb([box(0, ODR_L, 0, ODR_W, 0, 18, 'wood2')], w, h)   # odřezek desky
T_DB = lambda w=2.6, h=2.6: thumb([box(0, 130, 0, 205, 0, 18)], w, h)   # deska D před řezáním
SCR = lambda L, d, n, head='flat': (screw_svg(L, d, 0.55, head), '%d×' % n, ('%g × %d' % (d, L)).replace('.', ','))
def drill_down(sz=5):   # vrtačka špičkou dolů – kde se vrtá svisle shora
    return '<span style="display:inline-block;transform:rotate(-90deg)">' + icon('drill', sz) + '</span>'
def drill_up(sz=5):     # vrtačka špičkou nahoru – kde se vrtá zespodu
    return '<span style="display:inline-block;transform:rotate(90deg)">' + icon('drill', sz) + '</span>'

# ---------------------------------------------------------------- obrázky nových kroků
# 2: šablona D na desce D
d = D2(-30, -30, 200, 270, 22); k = d.k
d.rect(0, 0, 130, 205, '#F4D7A6', INKC, 0.18); d.grain(0, 0, 130, 205, 14, '#E6C08A')
d.poly([(0, 205), (130, 205), (130, 65), (65, 0), (0, 65)], '#FFF8EC', INKC, 0.14, op=0.85)
d.line(0, 65, 65, 0, '#56606e', 0.12, (0.6, 0.4)); d.line(130, 65, 65, 0, '#56606e', 0.12, (0.6, 0.4))
d.text(65, 120, 'šablona D', 1.3, '#8a7a62', 700, halo=False)
fig_2 = '<div class="row2">' + d.svg() + icon('pencil', 5) + '</div>'


def lath_fig(L, name, start=0, note=''):
    d = D2(-20, -50, 1100, 150, 46); k = d.k   # stejná šířka plátna = stejné měřítko v krocích 5 a 6
    d.rect(0, 0, 1020 - start, 34, '#FBEBD0', INKC, 0.15); d.grain(0, 0, 1020 - start, 34, 9, '#EDD3A6')
    x = 0
    for i in range(2):
        d.rect(x, 0, L, 34, '#F4D7A6', INKC, 0.18)
        d.circle(x + L / 2, 17, 1.1 * k, INKC, '#fff', 0.15); d.text(x + L / 2, 17.5, name, 1.2, '#fff', 800, halo=False)
        d.dim(x, 34, x + L, 34, str(L), off=18)
        x += L + 3
        d.line(x - 1.5, -12, x - 1.5, 46, RED, 0.24, (1.0, 0.55))
    d.text(1020 - start, -30, note, 1.1, '#56606e', 600, anchor='end', halo=False)
    return d.svg()


fig_4 = lath_fig(240, 'B', 0, 'zbytek schovej – krok 6')
fig_5 = lath_fig(160, 'C', 486, 'zbytek z kroku 5')
def tapebit(depth, disp=15, r=4):
    """Vrták s namotanou páskou jako hloubkovým dorazem – měřeno OD ŠPIČKY (tak, jak to dítě změří metrem)."""
    sh = 4                        # kuželová špička vrtáku (od x=0 do x=sh)
    xt = depth                    # začátek pásky = depth mm od špičky
    w_box = 66 if depth < 15 else 96
    x_end = w_box - 12
    d = D2(-8, -22, w_box, 48, disp); k = d.k
    # dřík vrtáku do dřeva: středící špička sh mm, pak plný ø8 dřík se šroubovicí
    d.poly([(0, 0), (sh, -r), (x_end, -r), (x_end, r), (sh, r)], '#D5D9DF', INKC, 0.16)   # jasná špička – odtud se měří
    for x in range(int(sh) + 2, x_end - 4, 6):
        d.line(x, -r + .5, x + r - .5, r - .5, '#7d8590', 0.1)
    # páska od xt dál
    d.rect(xt, -5.5, 16, 11, '#EFE3C4', '#a8956a', 0.15, rx=1)
    d.text(xt + 8, -11, 'páska', 1.05, '#56606e', 700, halo=False)
    if depth < 15:
        # úzká kóta od plošky břitu (sh) k pásce (xt): pomocné čáry a šipky zvenku
        d.line(0, 1, 0, 14, BLUE, 0.07)
        d.line(xt, 6, xt, 14, BLUE, 0.07)
        d.line(-3, 11.5, 0, 11.5, BLUE, 0.1)
        d.line(xt, 11.5, xt + 3, 11.5, BLUE, 0.1)
        d.line(0, 11.5, xt, 11.5, BLUE, 0.1)
        t = 0.5 * k
        d.poly([(0, 11.5), (-t, 11.5 - t * 0.4), (-t, 11.5 + t * 0.4)], BLUE, BLUE, 0.02)
        d.poly([(xt, 11.5), (xt + t, 11.5 - t * 0.4), (xt + t, 11.5 + t * 0.4)], BLUE, BLUE, 0.02)
        d.text(xt / 2, 17, '%d mm' % depth, 1.25, BLUE, 800)
    else:
        d.line(0, 1, 0, 14, BLUE, 0.07)
        d.line(xt, 6, xt, 14, BLUE, 0.07)
        d.dim(0, 12, xt, 12, '%d mm' % depth, off=0, col=BLUE, size=1.25)
    return d.svg()

# 7: díra do kotoučku
disc = render([cyl((0, 0, 70.6), (0, 0, 1), 4, 0.2, 'dark', n=20), cyl((0, 0, -80), (0, 0, 1), 10, 150, 'wood2'), cyl((0, 0, 70.05), (0, 0, 1), 7, 0.5, 'mark', n=32)], az=35, el=30, max_w=14, max_h=20, pad=6,
              overlays=[arrow((0, 0, 115), (0, 0, 72), RED)])
disc_dent = render([cyl((0, 0, -80), (0, 0, 1), 10, 150, 'wood2'), cyl((0, 0, 70.05), (0, 0, 1), 7, 0.5, 'mark', n=32), cyl((0, 0, 71), (0, 0, 1), 1.2, 40, 'metal', n=8), cyl((0, 0, 111), (0, 0, 1), 3, 1.5, 'metal', n=12)],
                   az=35, el=30, max_w=14, max_h=22, pad=6)
import re as _re
_vb8 = [float(v) for v in _re.search(r'viewBox="([^"]+)"', disc_dent).group(1).split()]
_w8 = float(_re.search(r'width:([\d.]+)cqw', disc_dent).group(1))
_hy8 = (View(35, 30).p((0, 0, 112.5))[1] - _vb8[1]) / _vb8[3] * _w8 * _vb8[3] / _vb8[2]   # výška hlavičky hřebíku od horního okraje obrázku (cqw)
# kladívko: hlava vodorovně ve výšce hlavičky hřebíku, čelem k ní, násada svisle dolů (ikona je v .zdrill zrcadlená, proto -22°)
fig_7a = ('<div class="subasm"><div class="row2">' + disc_dent + '<span class="zdrill" style="position:static;align-self:flex-start;margin-left:-0.8cqw;margin-top:%.2fcqw"><span style="display:inline-block;transform:rotate(-22deg)">' % (_hy8 - 1.2) + icon('hammer', 5) + '</span><b style="color:#1d2430;margin-top:0.6cqw">ťukni</b></span></div>'
          + '<small>kulatina svisle · táta drží</small></div>')
fig_7 = ('<div class="subasm"><div class="row2">' + disc + '<span class="zdrill" style="position:static">' + drill_down() + '<b style="color:#0B5CAD">ø8</b></span></div>'
         + tapebit(8, 12) + '<small>kulatina svisle · táta drží · vrtej po pásku</small></div>')
def gauge(depth, dia):
    """Měrka 1 : 1 (při tisku na 100 %): obrys vrtáku, špička na černé čáře, odkud začíná páska."""
    x0, L = 8, depth + 34
    W, H, cy, r = x0 + L + 4, 34, 16, dia / 2
    cone = min(dia * 0.7, 4)
    s = ['<rect x="0.3" y="0.3" width="%.1f" height="%.1f" rx="2" fill="#fff" stroke="#9aa3ad" stroke-width="0.3" stroke-dasharray="1.5 1"/>' % (W - .6, H - .6),
         '<line x1="%g" y1="6" x2="%g" y2="29" stroke="%s" stroke-width="0.6"/>' % (x0, x0, INKC),
         '<text x="%g" y="5" font-size="3" font-weight="700" fill="%s" text-anchor="middle">špička</text>' % (x0, INKC),
         '<path d="M%g %g L%g %g L%g %g L%g %g L%g %g Z" fill="#EEF1F4" stroke="#7d8590" stroke-width="0.35" stroke-dasharray="1.2 0.8"/>'
         % (x0, cy, x0 + cone, cy - r, x0 + L, cy - r, x0 + L, cy + r, x0 + cone, cy + r),
         '<rect x="%g" y="%g" width="14" height="%g" rx="0.8" fill="#EFE3C4" stroke="#a8956a" stroke-width="0.35"/>' % (x0 + depth, cy - r - 2.2, 2 * r + 4.4),
         '<line x1="%g" y1="6" x2="%g" y2="29" stroke="%s" stroke-width="0.6"/>' % (x0 + depth, x0 + depth, RED),
         '<text x="%g" y="5" font-size="3" font-weight="700" fill="%s" text-anchor="%s">páska od sem</text>' % (x0 + depth + 1, RED, 'start'),
         '<path d="M%g 27 H%g" stroke="%s" stroke-width="0.35"/>' % (x0, x0 + depth, BLUE),
         '<text x="%g" y="31.5" font-size="2.8" font-weight="700" fill="%s" text-anchor="%s">%d mm</text>'
         % (x0 + depth / 2, BLUE, 'middle', depth)]   # popisek vždy pod kótou (i u 8 mm)
    return ('<svg class="gauge" viewBox="0 0 %g %g" style="width:%.3fcqw;max-width:none;max-height:none;flex:none" xmlns="http://www.w3.org/2000/svg" font-family="Rubik, sans-serif">%s</svg>'
            % (W, H, W * 100 / 297, ''.join(s)))


def tapefig(depth, disp=24, r=4, dia=8):   # samostatný krok: páska na vrták podle měrky 1 : 1
    return ('<div class="pinbox">' + tapebit(depth, disp, r) + gauge(depth, dia)
            + '<small><b>Měrka 1&nbsp;:&nbsp;1</b> – polož vrták na obrys, špičkou na černou čáru</small></div>')
f_tape7 = tapefig(8, 30)
# 10: šablona A na dně – stejné značky jako na šabloně + legenda
d = D2(-20, -20, 340, 260, 30); k10 = d.k
d.rect(0, 0, 300, 220, '#FFF8EC', INKC, 0.18)
def xh(x, y, col, r):
    d.add('<g><circle cx="%g" cy="%g" r="%g" fill="#fff" stroke="%s" stroke-width="%.2f"/>'
          '<path d="M%g %g h%g M%g %g v%g" stroke="%s" stroke-width="%.2f"/></g>' % (x, y, r, col, 0.16 * k10, x - r - 3, y, 2 * r + 6, x, y - r - 3, 2 * r + 6, col, 0.1 * k10))
for x, y in [(70, 10), (150, 10), (230, 10), (70, 210), (150, 210), (230, 210), (10, 70), (10, 150), (290, 70), (290, 150)]: xh(x, y, '#C8102E', 4)
for x, y in DRAIN: xh(x, y, '#C8102E', 4)
for x in (39, 261):
    for y in (80, 140): xh(x, y, '#C8102E', 4)
for x, y in [(30, 45), (48, 45), (30, 175), (48, 175), (252, 45), (270, 45), (252, 175), (270, 175)]:
    d.poly([(x, y - 4.5), (x + 4.5, y + 4), (x - 4.5, y + 4)], INKC, INKC, 0.02)
for cx, cy, sx, sy in ((0, 0, 1, 1), (300, 0, -1, 1), (0, 220, 1, -1), (300, 220, -1, -1)):
    d.add('<path d="M%g %g h%g M%g %g v%g" stroke="%s" stroke-width="%.2f"/>' % (cx, cy, 22 * sx, cx, cy, 22 * sy, INKC, 0.35 * k10))
d.text(150, 110, 'šablona A', 1.6, '#b9ab95', 800, halo=False)

def pscrew(tip, w, L, head=3.0, m='metal'):
    """Vrut 3 × 16 s půlkulatou hlavou (jako ikona v kalíšku): špička, dřík, klenutá hlava s křížkem."""
    w = nrm(w)
    t = (1, 0, 0) if abs(w[0]) < 0.9 else (0, 1, 0)
    u = nrm(cross(w, t)); v = cross(w, u)
    top = add(tip, sc(w, L + 1.9))
    out = [frustum(tip, w, 0.25, 1.5, 3, m, n=10), cyl(add(tip, sc(w, 3)), w, 1.5, L - 3, m, n=10),
           frustum(add(tip, sc(w, L)), w, head, head * 0.8, 1.0, m, n=18), frustum(add(tip, sc(w, L + 1.0)), w, head * 0.8, head * 0.4, 0.9, m, n=18)]
    for a, b in ((u, v), (v, u)):
        out.append(para(add(add(top, sc(a, -head * 0.45)), sc(b, -0.3)), sc(a, head * 0.9), sc(b, 0.6), sc(w, 0.2), 'dark'))
    return out


def phead(p, w, head=3.0):
    """Zašroubovaná půlkulatá hlava vrutu 3 × 16 (klenutá hlava s křížkem) sedící na ploše v bodě p, osa w ven z plochy."""
    w = nrm(w)
    t = (1, 0, 0) if abs(w[0]) < 0.9 else (0, 1, 0)
    u = nrm(cross(w, t)); v = cross(w, u)
    top = add(p, sc(w, 1.9))
    out = [frustum(p, w, head, head * 0.8, 1.0, 'metal', n=18), frustum(add(p, sc(w, 1.0)), w, head * 0.8, head * 0.4, 0.9, 'metal', n=18)]
    for a, b in ((u, v), (v, u)):   # tenký křížek – v malém obrázku nesmí z hlavy udělat černou tečku (jako díru)
        out.append(para(add(add(top, sc(a, -head * 0.36)), sc(b, -0.2)), sc(a, head * 0.72), sc(b, 0.4), sc(w, 0.2), 'dark'))
    for q in out[1:]: q.outline = False   # obrys jen kolem celé hlavy – obrysy horní části a křížku by malou hlavu zalily černou
    return out


def hingesK(heads='FE'):
    """Panty při zavřeném víku (model.hinges bez hlav) + zašroubované hlavy vrutů s křížkem na listu F a/nebo E."""
    out = hinges(heads='')
    for x in HINGE_X:
        for xo in (8, 32):
            for which, dirv in (('F', uF), ('E', nE)):
                if which in heads:
                    out += phead(add(add(add(AX, X(x + xo)), sc(dirv, 6)), sc(nF, HINGE_T + 0.15)), nF)
    return out


# 12–22: díl nad místem přistání (modrý průsvitný obrys) a šipka ze spodku dílu přesně do středu obrysu
def mark(x0, x1, y0, y1, z=18):
    return box(x0, x1, y0, y1, z, z + 0.5, 'mark')


R = rims(GR)
B, C = R[:2], R[2:]
# 12–13 bez svěrky: lišty leží na stole, otočené dno se na ně položí a šroubuje se shora
TBL = -20                                     # deska stolu = spodek lišt
Bt = [box(30, 270, 0, 20, TBL, 0), box(30, 270, 200, 220, TBL, 0)]
Ct = [box(0, 20, 30, 190, TBL, 0), box(280, 300, 30, 190, TBL, 0)]
flip = lambda dz=0: box(0, 300, 0, 220, dz, dz + 18, GR)
HB = [(x, y) for x in (70, 150, 230) for y in (10, 210)]          # díry ø4 pro lišty B
HC = [(x, y) for x in (10, 290) for y in (70, 150)]               # díry ø4 pro lišty C
HD = [(x, y) for x in (39, 261) for y in (80, 140)]               # díry ø4 pro štíty
def holes(pts, z, r=2.2):            # vyvrtané díry = tmavé kotoučky na ploše
    return [cyl((x, y, z), (0, 0, 1), r, 0.35, 'dark', n=14) for x, y in pts]
def heads(pts, z):                   # hlavy vrutů 3 × 30 (půlkulaté)
    return [cyl((x, y, z), (0, 0, 1), 3, 1.2, 'metal', n=16) for x, y in pts]
bA = lambda: [base(GR)] + drainsA()   # dno po vrtání: odtoky jsou vidět shora
import render3d as _r3
def nohump(sol, az, el):
    """Díry (tenké tmavé kotoučky), které lišta nebo štít v daném pohledu zakryje jen zčásti, by vykukovaly jako hrbolky – vynech je."""
    V = View(az, el)
    def hidden(q):
        rest = [s for s in sol if s is not q]
        return any(_r3._occluded(v, V, rest, eps=0.3) for v in q.verts)
    return [q for q in sol if not (q.mat == 'dark' and len(q.verts) <= 40 and hidden(q))]
UP12 = 88
_Bm = [box(30, 270, 0, 20, 0, 0.8, 'mark'), box(30, 270, 200, 220, 0, 0.8, 'mark')]
for _q in _Bm: _q.post = False
fig_12 = render([q.recolor(GR) for q in Bt] + _Bm + [flip(UP12)] + holes(HB + HC + HD, UP12 + 18) + holes(DRAIN, UP12 + 18), az=35, el=22, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((270, 10, UP12 - 2), (270, 10, 2)), arrow((270, 210, UP12 - 2), (270, 210, 2)), arrow((30, 210, UP12 - 2), (30, 210, 2)),
                          tag3((150, 210, TBL + 28), 'B'),
                          {'t': 'text', 'pts': [(150, -25, UP12 + 22)], 'text': 'dno spodem nahoru', 'size': 1.25, 'col': '#56606e', 'dy': -1.5},
                          {'t': 'text', 'pts': [(285, 220, TBL + 10)], 'text': '3 cm', 'size': 1.35, 'col': BLUE},
                          {'t': 'text', 'pts': [(12, 220, TBL + 10)], 'text': '3 cm', 'size': 1.35, 'col': BLUE}])
PINPT = Fpt(PIN_P[0], PIN_P[1])
SF = studs(RD, 'F')
_SE = studs(RD, 'E')
SE10 = [s for s in _SE if min(abs(s.c[0] - 39), abs(s.c[0] - 261)) > 15]
SE4 = [s for s in _SE if min(abs(s.c[0] - 39), abs(s.c[0] - 261)) <= 15]
EYE_HOLES = [cyl(add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (xs, 0, 0)), (sgn, 0, 0), 2.2, 0.45, 'dark', n=14) for xs, sgn in ((300, 1), (0, -1))]
RE = [roofE(RD)] + SE10 + EYE_HOLES
RF = [roofF(RD), cyl(add(PINPT, sc(nF, 0.05)), nF, 1.5, 0.35, 'dark', n=12)] + SF   # důlek po šabloně F – díra se vrtá až v kroku 61
G = [gable(30, YE).recolor(YE, {1: 'wood'}), gable(252, YE).recolor(YE, {0: 'wood'})]   # nenatřená strana dovnitř
UPG = 90
fig_14 = render(nohump(bA() + holes(HD, 18) + R + [cyl((x, y, 18.7), (0, 0, 1), 1.3, 0.3, 'dark', n=10) for x in (30, 48) for y in (45, 175)] + [mark(30, 48, 45, 175), G[0].moved((0, 0, UPG))], 35, 30), az=35, el=30, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((39, 110, 18 + UPG - 1), (39, 110, 20)), tag3((48, 175, 18 + UPG + 150), 'D')])
fig_15 = render(nohump(bA() + holes([p for p in HD if p[0] > 150], 18) + R + [cyl((x, y, 18.7), (0, 0, 1), 1.3, 0.3, 'dark', n=10) for x in (252, 270) for y in (45, 175)] + [G[0], mark(252, 270, 45, 175), G[1].moved((0, 0, UPG))], 325, 40), az=325, el=40, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((261, 110, 18 + UPG - 1), (261, 110, 20)), tag3((270, 175, 18 + UPG + 150), 'D')])
# 16: plexi – 1) šablona + fixa, 2) vrtání s odřezkem pod plexi
d = D2(-14, -14, 268, 144, 19); k16 = d.k
d.rect(0, 0, 240, 116, '#BFE4F7', INKC, 0.15, op=0.9)
d.rect(0, 0, 240, 116, '#FFF8EC', INKC, 0.1, op=0.55)
for x in (9, 231):
    for y in (15, 101):
        d.add('<g><circle cx="%g" cy="%g" r="7" fill="#fff" stroke="#C8102E" stroke-width="%.2f"/><path d="M%g %g h22 M%g %g v22" stroke="#C8102E" stroke-width="%.2f"/></g>' % (x, y, 0.2 * k16, x - 11, y, x, y - 11, 0.12 * k16))
        d.circle(x, y, 0.45 * k16, INKC, INKC, 0)
for cx, cy, sx, sy in ((0, 0, 1, 1), (240, 0, -1, 1), (0, 116, 1, -1), (240, 116, -1, -1)):
    d.add('<path d="M%g %g h%g M%g %g v%g" stroke="%s" stroke-width="%.2f"/>' % (cx, cy, 20 * sx, cx, cy, 20 * sy, INKC, 0.3 * k16))
d.text(120, 52, 'šablona P', 1.3, '#b9ab95', 800, halo=False)
d.text(120, 70, 'na plexi', 1.1, '#56606e', 600, halo=False)
p16a = d.svg()
d = D2(-26, -56, 292, 130, 19); k16 = d.k
d.rect(-20, 30, 280, 26, '#EDC98F', INKC, 0.15)            # odřezek / prkénko
d.rect(0, 22, 240, 8, '#BFE4F7', INKC, 0.15, op=0.9)        # plexi
d.text(250, 42, 'odřezek', 1.15, '#56606e', 700, anchor='end', halo=False)
d.text(250, 15, 'plexi', 1.15, BLUE, 700, anchor='end', halo=False)
for x in (9, 231):
    d.line(x, -45, x, 18, BLUE, 0.3)
    d.poly([(x, 22), (x - 5, 12), (x + 5, 12)], BLUE, BLUE, 0.02)
d.text(120, -30, 'ø4 · pomalu', 1.4, '#C8102E', 800, halo=False)
p16b = d.svg()

# 17–18: plexi – průsvitný obrys tam, kde plexi skončí (na hranách štítů)
PFR, PBK = plexi()
PLX_OUT = 70
spac = [cyl((x, 176.5, z), (0, 0, 1), 10, 9.7, RD) for x in (90, 210) for z in (18, 27.7)]   # o 0,6 mm nižší, ať horní plocha neprosvítá nad hranou plexi
spac_b = [cyl((x, 43.5, z), (0, 0, 1), 10, 9.7, RD) for x in (90, 210) for z in (18, 27.7)]
sol = bA() + R + G + spac + [box(30, 270, 175, 175.6, 34, 150, 'mark'), PFR.moved((0, PLX_OUT, 0))]
for x in (39, 261):
    for z in (49, 135):
        sol += [q.moved((0, PLX_OUT + 34, 0)) for q in pscrew((x, 178, z), (0, 1, 0), 16, 3.6)]
sol = bA() + R + G + [PFR, box(30, 270, 44.4, 45, 34, 150, 'mark'), PBK.moved((0, -PLX_OUT, 0))]
for x in (39, 261):
    for z in (49, 135):
        sol += [q.moved((0, -PLX_OUT - 34, 0)) for q in pscrew((x, 42, z), (0, -1, 0), 16, 3.6)]
# 19: kotoučky G ven zpod předního plexi
spac_out = [q.moved((0, 65, 0)) for q in spac_b]

# 20: střecha E – obrysy na šikmých hranách štítů, kam E dosedne
UPE = 75
slope_marks = [para((x0, 110, 223), (18, 0, 0), sc(uE, 92), sc(nE, 0.5), 'mark') for x0 in GABLE_X]
E_under = lambda x, d: Ept(x, d, -18)          # bod na spodní ploše E
# 22: panty – průsvitné obrysy na víku a hraně E
# 23: panty – 1) na víko ležící na stole, 2) víko s panty pod hranu E
def flat_hinge(x0, z=18, up=0):
    out = [box(x0, x0 + HINGE_L, 0, HINGE_LEAF, z + up, z + up + 1, 'metal'),
           box(x0, x0 + HINGE_L, -HINGE_LEAF, 0, z + up, z + up + 1, 'metal'),
           cyl((x0, 0, z + up + 2.85), (1, 0, 0), 1.8, HINGE_L, 'metal', n=12)]
    holes_ = [cyl((x0 + xo, 6, z + up + 1.02), (0, 0, 1), 1.5, 0.3, 'dark', n=12) for xo in (8, 32)]   # dírky v listu pantu
    for q in holes_: q.post = True   # jen dírky navrch – kdyby byl post i list, schoval by podle hloubky středu jednu z dírek
    return out + holes_
F_flat = box(0, 300, 0, F_W, 0, 18, RD)
p23a = render([F_flat] + [box(hx, hx + HINGE_L, 0, HINGE_LEAF, 18, 18.5, 'mark') for hx in HINGE_X] +
              [q for hx in HINGE_X for q in flat_hinge(hx, up=30)], az=200, el=42, max_w=20, max_h=26, pad=6,
              overlays=[arrow((hx + 20, 6, 46), (hx + 20, 6, 20)) for hx in HINGE_X] + [tag3((150, 70, 18), 'F')])
lid_unit = RF + hinges()
OUTF = 45
hinge_marks = [q.recolor('mark') for q in hinges() if len(q.verts) == 8]
UPH = 34
lidopen = render(bA() + R + G + plexi() + RE + hinges() + [q.rotx(AX[1], AX[2], 1.75) for q in RF], az=35, el=28, max_w=26, max_h=w, pad=8,
                 overlays=[{'t': 'curvearrow', 'pts': [add(Fpt(150, 115), sc(nF, 20)), add(Fpt(150, 40), sc(nF, 150)), add(AX, add((150, 0, 0), sc(nF, 120)))], 'col': RED}])
# 24–25: kolík – oba obrázky ze stejného pohledu z boku, ať je vidět šikmé víko a směr do díry
SIDE = dict(az=78, el=14, max_w=W2, max_h=H2, pad=10)
base24 = bA() + R + G + plexi() + RE + RF + hinges()
# 27: očka kolmo do rovné plochy střechy E, kousek pod hřebenem (značky ze šablony E)
# očka vodorovně do boku střechy E (do čela desky), EYE_D pod horní hranou, uprostřed tloušťky
eyes27, ov27 = [], []
for xs, sgn in ((300, 1), (0, -1)):
    p = add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (xs, 0, 0))
    eyes27 += eye(xs, sgn, off=84) + [cyl(add(eye_base(xs, sgn), (sgn * 59, 0, 0)), (sgn, 0, 0), 1.6, 29, 'metal', n=10)]   # letící očko i se závitem
    ov27 += [eye_ov(xs, sgn, off=84), arrow(add(p, (sgn * 54, 0, 0)), add(p, (sgn * 1, 0, 0)))]   # šipka v ose závitu, hrot přímo do dírky
SCRE = [q for x in (39, 261) for dd in E_SCREW_D for q in [cyl(Ept(x, dd, 0.02), nE, 4, 0.4, 'metal', n=18)] + [c.moved(sc(nE, 0.4)) for c in screw(Ept(x, dd, -SCR_STIT), nE, SCR_STIT, 4)[3:]]]
EYES_IN, RINGS_IN, EYES_OV = [], [], []
for xs, sgn in ((300, 1), (0, -1)):
    p = add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (xs, 0, 0))
    EYES_IN += eye(xs, sgn); EYES_OV.append(eye_ov(xs, sgn))

UP4 = 50
SCRE_FULL = [q for x in (39, 261) for dd in E_SCREW_D for q in screw(Ept(x, dd, -SCR_STIT), nE, SCR_STIT, 4)]
# zašroubované vruty: vidět je jen zápustná hlava v rovině střechy (dřík je schovaný ve dřevě)

# 14–15: výstupky na holá prkna (dřevo na dřevo drží nejlíp), jeden ukázkový přilétá shora
LIFT = 100   # kotouček nad deskou s mezerou – nedotýká se hrany desky
def flatboard(L, pts, hole_pts, rr, m=RD, idx=None):
    # natřená deska, všechna místa pro výstupky modře (kam dopadnou), jeden výstupek přilétá shora na své modré místo
    out = [box(0, 300, 0, L, 0, 18, m)] + [cyl((x, y, 0), (0, 0, 1), rr, 0.35, 'dark', n=16).moved((0, 0, 18)) for x, y in hole_pts]
    out += [cyl((x, y, 18), (0, 0, 1), 10, 0.5, 'mark', n=24) for x, y in pts]
    x, y = pts[len(pts) // 2 if idx is None else idx]
    s = cyl((x, y, 18 + LIFT), (0, 0, 1), 10, 10, m)
    out.append(s)
    return out
PIN_F = PIN_P   # při az=35 leží x=261 vlevo u horní hrany (y=0), přesně shodně se Šablonou F i krokem 63
ptsF = [(x, d) for d in STUD_D for x in STUD_X if (x, d) != PIN_F]
fig_sF = render(flatboard(F_W, ptsF, [PIN_F] + [(300 - hx, HINGE_LEAF / 2) for hx in HINGE_X], 1.5), az=35, el=40, max_w=W2, max_h=H2, pad=8, extra_pts=[(305, F_W + 60, 18), (230, F_W + 60, 18)],
                overlays=[arrow(ptsF[len(ptsF) // 2] + (18 + LIFT - 12,), ptsF[len(ptsF) // 2] + (20,)), tag3((150, 128, 18.5), 'F'),
                          {'t': 'ring3d', 'pts': [(PIN_F[0], PIN_F[1], 18.6)], 'u': (1, 0, 0), 'v': (0, 1, 0), 'R': 5, 'w': 1.2, 'col': '#0B5CAD', 'plain': True},
                          {'t': 'path', 'pts': [(PIN_F[0] - 6, PIN_F[1] - 8, 18.6), (PIN_F[0] - 30, -22, 18.6)], 'col': '#0B5CAD', 'w': 0.15},
                          {'t': 'text', 'pts': [(PIN_F[0] - 30, -26, 18.6)], 'text': 'kolík – nelep', 'size': 1.0, 'col': '#0B5CAD', 'anchor': 'middle', 'dy': -0.6}])
ptsE = [(x, d + 18) for d in STUD_D for x in STUD_X[1:-1]]
fig_sE = render(flatboard(E_W, ptsE, [(x, d) for x in (39, 261) for d in E_SCREW_D], 2.2, idx=2) + [cyl((xs, EYE_D, 9), (sg, 0, 0), 2.2, 0.45, 'dark', n=14) for xs, sg in ((300.05, 1), (-0.05, -1))], az=35, el=40, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow(ptsE[2] + (18 + LIFT - 12,), ptsE[2] + (20,)), tag3((150, 146, 18.5), 'E')])

# 10–12: barvy – každý díl se natře dřív, než se cokoli smontuje (panty a plexi zůstanou čisté)
def pcan(col): return icon('paint', 2.6).replace('<path d="M8 14 h8 v7 h-8 Z" fill="#758264"/><path d="M16 14 h8 v7 h-8 Z" fill="#E0B33E"/><path d="M24 14 h8 v7 h-8 Z" fill="#925948"/>', '<path d="M8 14 h24 v18 a4 4 0 0 1 -4 4 h-16 a4 4 0 0 1 -4 -4 Z" fill="%s"/>' % col)
_GPROF = [(0, 0), (130, 0), (130, 140), (65, 205), (0, 140)]   # štít D naležato (x, y), tloušťka 18 nahoru
def _lying_gable(x0):
    return prism([(x0 + u, v, 18) for u, v in _GPROF], (0, 0, 18), YE, face_mat={0: 'wood'})
fig_py = render([_lying_gable(0), _lying_gable(160)] + [box(-5, -5 + ODR_L, y, y + ODR_W, 0, 18, 'wood2') for y in (15, 115)], az=35, el=30, max_w=W2, max_h=H2, pad=8,
                overlays=[tag3((65, 100, 40), 'D')])
_PRY = (E_W + 32 + F_W - ODR_L) / 2   # odřezky 300 mm napříč pod E i F (uprostřed)
fig_pr = render([box(x0, x0 + ODR_W, _PRY, _PRY + ODR_L, -18, 0, 'wood2') for x0 in (15, 210)] + [ box(0, 300, 0, E_W, 0, 18, RD), box(0, 300, E_W + 32, E_W + 32 + F_W, 0, 18, RD)] + holes([(x, d) for x in (39, 261) for d in E_SCREW_D], 18) + [cyl((xs, EYE_D, 9), (sg, 0, 0), 2.2, 0.45, 'dark', n=14) for xs, sg in ((300.05, 1), (-0.05, -1))] +
                [cyl((PIN_F[0], (E_W + 32) + PIN_F[1], 18), (0, 0, 1), 1.5, 0.35, 'dark', n=12)] + [cyl((x, (E_W + 32) + y, 18), (0, 0, 1), 1.3, 0.35, 'dark', n=10) for x, y in [(x, d) for d in STUD_D for x in STUD_X if (x, d) != PIN_F] + [(300 - hx, HINGE_LEAF / 2) for hx in HINGE_X]] + [cyl((x, y, 18), (0, 0, 1), 1.3, 0.35, 'dark', n=10) for x, y in [(x, d + 18) for d in STUD_D for x in STUD_X[1:-1]]], az=35, el=36, max_w=W2, max_h=H2, pad=8,
                overlays=[tag3((150, 145, 18.5), 'E'), tag3((150, E_W + 32 + 125, 18.5), 'F')])
# 30 kotoučků stojí v jedné řadě na 3 pruzích 48mm pásky lepivou stranou nahoru – drží a spodek zůstane bez barvy (tím se pak lepí)
tapes = [box(0, 276, s * 62, s * 62 + 48, 0, 0.6, 'tape') for s in range(3)]
tapes += [box(x0, x0 + 16, s * 62 - 5, s * 62 + 53, 0.6, 1.0, 'tape') for s in range(3) for x0 in (-10, 272)]   # konce pásů přichycené ke stolu kouskem pásky
_TAG_H = [{'t': 'path', 'pts': [(-18, 24, 0.6), (8, 24, 10.6)], 'col': INK, 'w': 0.12}, tag3((-30, 24, 0.6), 'H')]       # H vedle kotoučku s dírou (dírou dolů)
_TAG_G = [{'t': 'path', 'pts': [(126, -14, 0.6), (126, 14, 10.6)], 'col': INK, 'w': 0.12}, tag3((126, -26, 0.6), 'G')]   # G u běžného kotoučku
discs = [cyl((18 + 27 * c, s * 62 + 24, 0.6), (0, 0, 1), 10, 10, RD) for s in range(3) for c in range(10)]
fig_pg30w = render(tapes + [q.recolor('wood2') for q in discs], az=35, el=40, max_w=W2, max_h=H2, pad=8,
                  overlays=_TAG_H, extra_pts=[(-15, 212, 0), (290, 212, 0), (-45, 24, 0), (126, -42, 0)])
fig_pg30 = render(tapes + discs,
                  az=35, el=40, max_w=W2, max_h=H2, pad=8,
                  overlays=_TAG_H + _TAG_G,
                  extra_pts=[(-15, 212, 0), (290, 212, 0), (-45, 24, 0), (126, -42, 0)])
sw3 = [('#758264', 'zelená', 'dno A + lišty B, C'), ('#E0B33E', 'žlutá', 'štíty D'), ('#925948', 'červená', 'střecha, víko, kotoučky')]
legend3 = '<div class="legend">%s<div class="sw no"><i></i><span><b>Nebarvi</b> horní plochu dna a&nbsp;vnitřní stranu štítů – tam je zrní</span></div></div>' % ''.join(
    '<div class="sw"><i style="background:%s"></i><span><b>%s</b> %s</span></div>' % q for q in sw3)
# 32: nasypat zrní
openf = [roofF('red').rotx(AX[1], AX[2], 1.75)] + [q.rotx(AX[1], AX[2], 1.75) for q in studs('red', 'F')]
fig_32 = render(bA() + R + G + plexi() + plexi_screws() + [roofE('red')] + hinges() + studs('red', 'E') + openf + seeds(),
                az=35, el=30, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((150, 140, 300), (150, 120, 190))])

# piktogram nástroje přímo v obrázku (pila u řezání, vrtačka u vrtání)
def withtool(fig, ic, label='', side='right', pos=None):   # pos = (left %, top %) – ikona přímo u místa řezu
    st = (' style="left:%g%%;top:%g%%;right:auto"' % pos) if pos else ''
    return ('<div class="figwrap">' + fig + '<span class="figtool %s"%s>' % (side, st) + '' + icon(ic, 5) +
            (('<b>%s</b>' % label) if label else '') + '</span></div>')


# ---------------------------------------------------------------- nářadí ke každému kroku
TL = {'metr': ('tape', 'metr'), 'tuzka': ('pencil', 'tužka'), 'pila': ('saw', 'pilka'), 'pokos': ('mitre', 'pokosnice'),
      'nuzky': ('scissors', 'nůžky'), 'paska': ('mask', 'páska'), 'spendlik': ('nail', 'hřebík'), 'fixa': ('marker', 'fixa'),
      'sroub': ('driver', 'šroubovák PH2'), 'sroub1': ('driver', 'malý šroubovák PH1'), 'stetec': ('brush', 'štětec'), 'houb': ('sponge', 'houbička'), 'houb2': ('sponge', '2 houbičky'),
      'vrtacka': ('drill', 'vrtačka'), 'v2': ('bit2', 'vrták ø2'), 'v4': ('bit4', 'vrták ø4'), 'v8': ('bit8', 'vrták ø8'), 'kladivo': ('hammer', 'kladívko')}


def toolbox(keys):
    if not keys:
        return ''
    items = ''.join('<div class="part">%s<div class="pc"><i>%s</i></div></div>' % (icon(TL[q][0], 2.2), TL[q][1]) for q in keys)
    return '<div class="toolsbox"><span class="tbh">nářadí</span><div class="tbi">%s</div></div>' % items


_step_base = step


def step(n, cal='', *a, **kw):
    return _step_base(n, cal + toolbox(STEP_TOOLS.get(n, [])), *a, **kw)


# ================================================================ v45: jeden úkon = jeden krok, jednotný styl šablon a vrtání
# Pohled shora na desku: stejný styl pro šablonu (papír) i pro vrtání (dřevo/plexi s propíchnutými značkami)
_TV_CLIP = 0
MK = {'r': ('#C8102E', 4, 'ø4'), 'b': ('#0B5CAD', 6, 'ø8'), 'g': ('#C8102E', 5, 'ø4')}   # plexi ø4: červeně jako ostatní ø4
def tview(Wd, Ht, marks, surf='paper', hi=None, disp=28, top=None, holes_done=(), under=False, tape=False, peel=False, label=None, peel2=False):
    d = D2(-16, -18 if top else -14, Wd + 32, Ht + (36 if top else 30), disp); kk = d.k
    if peel2:   # spodní fólie odchlípnutá v protějším rohu: cíp vykukuje zpod plexi (kreslí se pod deskou, čárkovaně)
        d.add('<path d="M-11 -11 L36 0 L0 36 Z" fill="#DCE7E2" stroke="%s" stroke-width="%.2f" stroke-dasharray="%.2f %.2f"/>' % (INKC, 0.12 * kk, 0.5 * kk, 0.3 * kk))
    if under:   # odřezek pod deskou (podložka při vrtání)
        rx, ry = max(((x, y) for k_, x, y in marks if k_ in ('r', 'g')), key=lambda q: (q[0], -q[1]))   # odřezek pod horním křížkem nejvíc vpravo, vyčnívá za hranu
        ux0, uy0 = Wd - 52, ry - 13                       # ve všech krocích stejný: 52 mm pod deskou (pod krajním křížkem i u E), horní okraj kousek nad křížkem
        ux1, uy1 = Wd + 13, uy0 + ODR_W                   # proužek 75 mm (ODR_W) podél hrany, vpravo vyčnívá o 13 mm (vejde se do okraje obrázku)
        global _TV_UNDER; _vy0, _vh = (-18 if top else -14), Ht + (36 if top else 30)
        _TV_UNDER = (((uy0 + uy1) / 2 - _vy0) / _vh, disp * _vh / (Wd + 32))   # (poloha odřezku 0–1 shora, výška obrázku v cqw) pro drillfig
        ux0 = Wd - 150   # prkénko 75 × 300 jde dál pod desku – kreslí se jen kus, levý konec otevřený (čárkovaně se ztrácí)
        d.rect(Wd, uy0, ux1 - Wd, uy1 - uy0, '#EDC98F', 'none', 0); d.grain(Wd, uy0, ux1 - Wd, uy1 - uy0, 12, '#E2B97C')   # výplň jen vyčnívajícího konce (pod průsvitným plexi by tvrdý levý okraj mátl)
        d.add('<path d="M%g %g H%g V%g H%g" fill="none" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"/>' % (Wd, uy0, ux1, uy1, Wd, INKC, 0.15 * kk))   # vyčnívající konec: plný obrys
    if surf == 'plexi':
        d.rect(0, 0, Wd, Ht, '#BFE4F7', INKC, 0.15, op=0.9)
    elif surf == 'paperplexi':
        d.rect(0, 0, Wd, Ht, '#BFE4F7', INKC, 0.15, op=0.9); d.rect(0, 0, Wd, Ht, '#FFF8EC', INKC, 0.1, op=0.6)
    elif surf == 'foil':   # plexi s ochrannou fólií
        d.rect(0, 0, Wd, Ht, '#DCE7E2', INKC, 0.15)
    elif surf == 'paper':
        d.rect(0, 0, Wd, Ht, '#FFF8EC', INKC, 0.18)
    else:
        d.rect(0, 0, Wd, Ht, '#F4D7A6', INKC, 0.18); d.grain(0, 0, Wd, Ht, 14, '#E6C08A')
    if surf in ('paper', 'paperplexi'):
        for cx, cy, sx, sy in ((0, 0, 1, 1), (Wd, 0, -1, 1), (0, Ht, 1, -1), (Wd, Ht, -1, -1)):
            d.add('<path d="M%g %g h%g M%g %g v%g" stroke="%s" stroke-width="%.2f"/>' % (cx, cy, 16 * sx, cx, cy, 16 * sy, INKC, 0.32 * kk))
    if tape:    # proužky maskovací pásky přes rohy šablony
        global _TV_CLIP
        _TV_CLIP += 1
        if under:   # páska přes rohy celá (jako v krocích 12 a 14); oříznutá jen tam, kde by ležela na vyčnívajícím odřezku (u plexi P)
            d.add('<clipPath id="tvc%d"><path clip-rule="evenodd" d="M-50 -50 H%g V%g H-50 Z M%g %g H%g V%g H%g Z"/></clipPath><g clip-path="url(#tvc%d)">' % (_TV_CLIP, Wd + 50, Ht + 50, Wd, uy0, ux1 + 1, uy1, Wd, _TV_CLIP))
        for cx, cy in ((0, 0), (Wd, 0), (0, Ht), (Wd, Ht)):
            d.add('<rect x="%g" y="%g" width="22" height="9" fill="#EFE3C4" fill-opacity="0.9" stroke="#c9b98f" stroke-width="%.2f" transform="rotate(-35 %g %g)"/>' % (cx - 11, cy - 4.5, 0.08 * kk, cx, cy))
        if under: d.add('</g>')
    if label: d.text(Wd / 2, Ht / 2, label, 1.3, '#b9ab95', 800, halo=False)
    if top: d.text(Wd / 2, -13, top, 1.05, '#56606e', 600, halo=False)
    for kind, x, y in marks:
        op = 1 if (hi is None or kind in hi) else 0.3
        g = '<g opacity="%g">' % op
        if kind in MK:
            col, r, _ = MK[kind]
            if (kind, x, y) in holes_done:
                d.add(g + '<circle cx="%g" cy="%g" r="%g" fill="#3b4250"/></g>' % (x, y, {'r': 3, 'b': 4, 'v': 3, 'g': 3}[kind])); continue
            d.add(g + '<circle cx="%g" cy="%g" r="%g" fill="#fff" stroke="%s" stroke-width="%.2f"/>'
                  '<path d="M%g %g h%g M%g %g v%g" stroke="%s" stroke-width="%.2f"/>' % (x, y, r, col, 0.16 * kk, x - r - 2.5, y, 2 * r + 5, x, y - r - 2.5, 2 * r + 5, col, 0.1 * kk)
                  + ('<circle cx="%g" cy="%g" r="%g" fill="%s"/>' % (x, y, 0.22 * kk, INKC) if surf not in ('paper', 'paperplexi') else '')
                  + ('<circle cx="%g" cy="%g" r="10" fill="none" stroke="%s" stroke-width="%.2f" stroke-dasharray="%.2f %.2f"/>' % (x, y, col, 0.12 * kk, 0.45 * kk, 0.32 * kk) if kind == 'b' else '')   # čárkovaný kruh ø20 (kolík H) jako na šabloně F
                  + '</g>')
        elif kind == 'stud':
            d.add(g + '<circle cx="%g" cy="%g" r="%.2f" fill="#fff" stroke="#E07B00" stroke-width="%.2f"/>'
                  '<circle cx="%g" cy="%g" r="%.2f" fill="#E07B00"/></g>' % (x, y, 0.6 * kk, 0.12 * kk, x, y, 0.24 * kk))
        elif kind == 'tri':
            d.add(g + '<path d="M%g %g L%g %g L%g %g Z" fill="%s"/></g>' % (x, y - 4.5, x + 4.5, y + 4, x - 4.5, y + 4, INKC))
        elif kind == 'hinge':
            d.add(g + '<rect x="%g" y="%g" width="%g" height="%g" fill="#e9edf2" stroke="#5d6877" stroke-width="%.2f"/>'
                  '<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#1d2430" stroke-width="%.2f"/>'
                  '<circle cx="%g" cy="%g" r="%.2f" fill="#1d2430"/></g>' % (x, y, HINGE_L, HINGE_LEAF, 0.1 * kk, x, y, x, y + HINGE_LEAF, 0.25 * kk, x, y + HINGE_LEAF / 2, 0.3 * kk))
    if peel:    # odchlípnutý roh: pod ním čiré plexi s vyvrtanou dírou, nahoře ohnutá chlopeň
        d.add('<path d="M%g %g L%g %g L%g %g Z" fill="#BFE4F7" stroke="none"/>' % (Wd - 34, Ht, Wd, Ht - 34, Wd, Ht))
        for _k, x, y in marks:
            if (Wd - x) + (Ht - y) < 34: d.add('<circle cx="%g" cy="%g" r="2.6" fill="#3b4250"/>' % (x, y))
        d.add('<path d="M%g %g L%g %g L%g %g Z" fill="#ffffff" stroke="%s" stroke-width="%.2f"/>' % (Wd - 34, Ht, Wd, Ht - 34, Wd - 14, Ht - 14, INKC, 0.12 * kk))
    if under:   # obrys odřezku pod deskou (čárkovaně): horní a spodní hrana pokračují doleva a ztrácejí se – pruh jde dál pod desku
        for yy in (uy0, uy1):
            if yy > Ht: continue
            for xa, xb, o in ((Wd, ux0 + 50, 1), (ux0 + 50, ux0 + 22, 0.55), (ux0 + 22, ux0, 0.25)):
                d.add('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#a8895a" stroke-opacity="%g" stroke-width="%.2f" stroke-dasharray="%.2f %.2f"/>' % (xa, yy, xb, yy, o, 0.12 * kk, 0.6 * kk, 0.4 * kk))
    return d.svg()

def _leg_xh(col):
    return ('<svg viewBox="0 0 24 24" style="width:1.6cqw;height:1.6cqw;flex:none">'
            '<circle cx="12" cy="12" r="7" fill="#fff" stroke="%s" stroke-width="2.2"/>'
            '<path d="M2 12h20M12 2v20" stroke="%s" stroke-width="1.5"/></svg>' % (col, col))
LEGT = {'r': (_leg_xh('#C8102E'), 'červený křížek', '<span style="color:#C8102E;font-weight:800">vrtá se</span> – vrták ø4'),
        'rE': (_leg_xh('#C8102E'), 'červený křížek', '<span style="color:#C8102E;font-weight:800">vrtá se</span> – vrták ø4. Kotouček na něj přilepíš až v&nbsp;kroku 65.'),
        'bF': (_leg_xh('#0B5CAD'), 'modrý křížek', 'jen důlek pro kolík H – vrtá se až v&nbsp;kroku 61'),
        'b': (_leg_xh('#0B5CAD'), 'modrý křížek', '<span style="color:#0B5CAD;font-weight:800">zatím nevrtej</span> – díra pro kolík H, vrtá se až v&nbsp;kroku 61'),
        'g': (_leg_xh('#C8102E'), 'červený křížek', 'vrták ø4 – skrz šablonu'),
        'tri': ('<svg viewBox="0 0 24 24" style="width:1.6cqw;height:1.6cqw;flex:none"><path d="M12 4L20 19H4Z" fill="#1d2430"/></svg>', 'terčík', 'roh štítu (krok 39)'),
        'studE': ('<svg viewBox="0 0 24 24" style="width:1.6cqw;height:1.6cqw;flex:none"><circle cx="12" cy="12" r="6" fill="#fff" stroke="#E07B00" stroke-width="2"/><circle cx="12" cy="12" r="2.4" fill="#E07B00"/></svg>', 'oranžová tečka', '<span style="color:#B85F00;font-weight:800">nevrtá se</span> – jen důlek, sem přilepíš kotouček G (krok 31).'),
        'studF': ('<svg viewBox="0 0 24 24" style="width:1.6cqw;height:1.6cqw;flex:none"><circle cx="12" cy="12" r="6" fill="#fff" stroke="#E07B00" stroke-width="2"/><circle cx="12" cy="12" r="2.4" fill="#E07B00"/></svg>', 'oranžová tečka', '<span style="color:#B85F00;font-weight:800">nevrtá se</span> – jen důlek, sem přilepíš kotouček G (krok 30)'),
        'hinge': ('<svg viewBox="0 0 24 24" style="width:1.6cqw;height:1.6cqw;flex:none"><rect x="3" y="6" width="18" height="12" fill="#e9edf2" stroke="#5d6877" stroke-width="1.6"/><line x1="3" y1="6" x2="3" y2="18" stroke="#1d2430" stroke-width="2.6"/><circle cx="3" cy="12" r="2.4" fill="#1d2430"/></svg>', 'šedý obdélník', 'pant – ťukni hřebíkem do černé značky na levém konci pantu')}
def legx(kinds, note='Na každou značku přilož hřebík a&nbsp;ťukni kladívkem skrz papír.'):
    return '<div class="leg10">' + ''.join('<div>%s<span><b>%s</b>%s</span></div>' % LEGT[q] for q in kinds) + (
        '<div class="leg10n">%s</div>' % note if note else '') + '</div>'

mA = [('r', x, y) for x, y in HB + HC + HD + DRAIN]
_rE = [(x, d) for x in (39, 261) for d in E_SCREW_D]
mE = [('stud', x, d + 18) for x in STUD_X for d in STUD_D if (x, d + 18) not in _rE] + [('r', x, d) for x, d in _rE]   # kde je červený křížek, tečka se nekreslí (jako na šabloně E)
mF = [('hinge', hx, 0) for hx in HINGE_X] + [('stud', 300 - x, d) for x in STUD_X for d in STUD_D if (x, d) != PIN_P] + [('b', 300 - PIN_P[0], PIN_P[1])]
mP = [('g', x, y) for x in (9, 231) for y in (15, 95)]
DIA_COL = {'ø2': '#1E8A3A', 'ø4': '#C8102E', 'ø8': '#0B5CAD'}   # jako proužky vrtáků na str. 3
def drillfig(svg, dia, col=None, down=False, low=None, up=False, right=False):   # vrtačka vedle obrázku; průměr v barvě vrtáku; low = odsazení zdola (cqw) – vrtačka u odřezku
    col = col or DIA_COL.get(dia[:2], '#7B3FB5')
    st = 'position:static' + (';margin-top:%.2fcqw' % (2 * (_TV_UNDER[0] - 0.5) * _TV_UNDER[1]) if low else '')   # střed vrtačky na úrovni odřezku z posledního tview
    return '<div class="row2">' + svg + '<span class="zdrill" style="%s">' % st + (drill_down() if down else drill_up() if up else icon('drill', 5).replace('style="', 'style="transform:none;', 1) if right else icon('drill', 5)) + '<b style="color:%s">%s</b></span></div>' % (col, dia)
f_tA = '<div class="row2">' + tview(300, 220, mA, tape=True) + legx([], 'Hřebík přilož na každou značku a&nbsp;ťukni kladívkem skrz papír.') + '</div>'
f_dA3 = drillfig(tview(300, 220, mA, 'paper', hi={'r'}, under=True, tape=True), 'ø4', MK['r'][0], down=True, low=True)
f_tE = '<div class="row2">' + tview(300, E_W, mE, top='horní hrana', tape=True) + legx([], 'Hřebík přilož na každou značku a&nbsp;pořádně ťukni kladívkem skrz papír.') + '</div>'
f_dE = drillfig(tview(300, E_W, mE, 'paper', hi={'r'}, top='horní hrana', under=True, tape=True), 'ø4', MK['r'][0], down=True, low=True)
f_tF = '<div class="row2">' + tview(300, F_W, mF, top='horní hrana (u pantů)', tape=True) + legx(['b', 'studF', 'hinge']) + '</div>'
mF19 = [q for q in mF if q[0] != 'stud']
f_tF19 = '<div class="row2">' + tview(300, F_W, mF, hi={'b', 'hinge'}, top='horní hrana (u pantů)', tape=True) + legx([], 'Ťukni jen do černé značky u&nbsp;každého pantu a&nbsp;do modrého křížku.') + '</div>'
def dentview(Wd, Ht, marks, top=None, disp=28, name=None, small=False):
    """Deska po sundání šablony: holé dřevo jen s důlky; důlek pro kolík (modrý křížek) zakroužkovaný modře."""
    d = D2(-16, -18 if top else -14, Wd + 32, Ht + (36 if top else 30), disp); kk = d.k
    d.rect(0, 0, Wd, Ht, '#F4D7A6', INKC, 0.18); d.grain(0, 0, Wd, Ht, 14, '#E6C08A')
    if name: d.text(Wd / 2, Ht * (0.55 if name == 'A' else 0.5), name, 3.2 if Ht > 150 else 2.4, '#c9a877', 800, halo=False)   # písmeno napsané tužkou
    if top: d.text(Wd / 2, -13, top, 1.05, '#56606e', 600, halo=False)
    for kind, x, y in marks:
        if kind == 'hinge': x, y = x, y + HINGE_LEAF / 2
        d.add('<circle cx="%g" cy="%g" r="%.2f" fill="%s"/>' % (x, y, 3.2 if kind == 'r' else min(0.15 * kk, 1.6), '#3b4250' if kind == 'r' else INKC))
        if kind == 'b':
            d.add('<circle cx="%g" cy="%g" r="9" fill="none" stroke="#0B5CAD" stroke-width="%.2f"/>' % (x, y, 0.22 * kk))
            if not small: d.text(x, y + 17, 'kolík H', 1.0, '#0B5CAD', 800, halo=False)
    return d.svg()
f_dF = dentview(300, F_W, mF, top='horní hrana (u pantů)', name='F')
f_offE = dentview(300, E_W, mE, top='horní hrana', name='E')
f_offA = dentview(300, 220, mA, name='A')
f_tP = '<div class="row2">' + tview(240, 110, mP, 'paperplexi', disp=24, tape=True, label='šablona P') + legx(['g'], 'Šablonu nech na plexi – vrtá se skrz ni.') + '</div>'
f_dP = drillfig(tview(240, 110, mP, 'paperplexi', disp=26, under=True, tape=True, label='šablona P'), 'ø4<br>pomalu', MK['g'][0], down=True, low=True)
f_tF20 = '<div class="row2">' + tview(300, F_W, mF, top='horní hrana (u pantů)', tape=True, hi={'stud'}, disp=27) + '<div style="display:flex;flex-direction:column;align-items:center;gap:2cqw">' + legx([], 'Pořádně ťukni do všech 13 oranžových teček.') + '<div class="pinbox">' + dentview(300, F_W, mF, disp=11, small=True) + '<small>pak šablonu sundej</small></div></div></div>'   # „pak šablonu sundej“ jako v krocích 13 a 18
# šablonu D vystřihnout
d = D2(-30, -30, 200, 270, 22)
d.rect(-14, -10, 158, 232, '#fff', '#c9ced6', 0.12)
d.poly([(0, 205), (130, 205), (130, 65), (65, 0), (0, 65)], '#FFF8EC', INKC, 0.3)
d.text(65, 125, 'D', 3, '#e7dccb', 800, halo=False)
f_cutD = '<div class="row2">' + d.svg() + icon('scissors', 5) + '</div>'
# důlky pro očka na bocích E (deska leží na stole)
EB = box(0, 300, 0, E_W, 0, 18)
_EYE_TIP = 316   # hrot šipky končí těsně před tužkovou značkou (tečka v x = 300), nezajíždí do ní
def _eyeE(drill):
    col = RED if drill else '#5d6877'      # červená = vrtej, šedá = jen ukazuje místo
    ov = [{'t': 'dot', 'pts': [(300, EYE_D, 9)], 'col': '#5d6877', 'r': 0.45},
          arrow((400, EYE_D, 9), (_EYE_TIP, EYE_D, 9), col), arrow((-60, EYE_D, 18), (0, EYE_D, 18), col),   # druhý konec je odvrácený – hrot končí přesně na jeho horní hraně
          {'t': 'text', 'pts': [(-60, EYE_D, 18)], 'text': 'i na druhém konci', 'size': 1.05, 'col': '#56606e', 'dy': -1.6},
          {'t': 'text', 'pts': [(430, EYE_D, 9)], 'text': ('%g cm od horní hrany' % (EYE_D / 10)).replace('.', ','), 'size': 1.05, 'col': '#56606e', 'dy': 2.2},
          tag3((150, 135, 18.2), 'E'),
          {'t': 'text', 'pts': [(150, -48, 18)], 'text': 'horní hrana', 'size': 1.05, 'col': '#56606e'}]
    marks = [cyl((x, d + 18, 18.3), (0, 0, 1), 1.2, 0.2, 'orange', n=10) for d in STUD_D for x in STUD_X[1:-1]]
    ov += [{'t': 'ring3d', 'pts': [(x, d + 18, 18.35)], 'u': (1, 0, 0), 'v': (0, 1, 0), 'R': 3.2, 'w': 0.5, 'col': '#E07B00', 'plain': True} for d in STUD_D for x in STUD_X[1:-1]]
    tape = [box(cx - 8, cx + 8, cy - 8, cy + 8, 18.25, 18.5, 'tape') for cx in (0, 300) for cy in (0, E_W)]
    return render([EB, box(0, 300, 0, E_W, 18, 18.25, 'paper')] + marks + tape + [cyl((x, d, 18.3), (0, 0, 1), 2.2, 0.3, 'dark', n=14) for x in (39, 261) for d in E_SCREW_D],
                  az=62, el=26, max_w=W2, max_h=H2, pad=10, overlays=ov, extra_pts=[(600, EYE_D, -10), (-90, EYE_D, 30), (150, -70, 18)])
f_markE = _eyeE(False)   # šablona E je pořád na desce (sundá se až v kroku 18)
_ES = [box(0, 18, 0, E_W, 0, 300, 'wood'), box(18, 18.25, 0, E_W, 0, 300, 'paper'), cyl((9, EYE_D, 300.05), (0, 0, 1), 1.2, 0.3, 'dark', n=12)] + \
      [cyl((18.3, d, z), (1, 0, 0), 2.2, 0.3, 'dark', n=14) for z in (39, 261) for d in E_SCREW_D] + [cyl((18.3, d + 18, z), (1, 0, 0), 1.2, 0.2, 'orange', n=10) for d in STUD_D for z in STUD_X[1:-1]]
_ES += [box(18.25, 18.5, cy - 8, cy + 8, cz - 8, cz + 8, 'tape') for cy in (0, E_W) for cz in (0, 300)]
def _lv(az, el):   # stejné světlo jako render() v render3d
    V = View(az, el); return nrm(add(add(sc(V.d, 0.55), (0, 0, 0.9)), sc(V.r, -0.35)))
f_eyeE = drillfig(render(_ES, az=50, el=24, max_w=W2, max_h=H2, pad=10,
                         overlays=[{'t': 'ring3d', 'pts': [(18.45, d + 18, z)], 'u': (0, 1, 0), 'v': (0, 0, 1), 'R': 3.2, 'w': 0.5, 'col': '#E07B00', 'plain': True} for d in STUD_D for z in STUD_X[1:-1]] + [arrow((9, EYE_D, 370), (9, EYE_D, 303), RED),
                                   {'t': 'text', 'pts': [(18, -8, 150)], 'text': 'horní hrana', 'size': 1.05, 'col': '#56606e', 'anchor': 'end'},
                                   tag3((18.3, 142, 150), 'E'),
                                   ],
                         extra_pts=[(9, EYE_D, 380), (9, -150, 300), (9, 260, 300), (9, -150, -10), (9, 300, -10)]).replace('fill="%s"' % shade(MATS['paper'][0], (1, 0, 0), _lv(50, 24)), 'fill="%s"' % shade(MATS['paper'][0], (0, 0, 1), _lv(62, 26))), "ø2", "#1E8A3A", down=True)   # šablona na boku má stejnou krémovou barvu jako v kroku 17 (shora)
f_tape15 = tapefig(27, 26, 1.6, 2)
# lišty: šrouby nad dírami
def vscrews(pts, z0, L=30):
    out, ov = [], []
    for x, y in pts:
        out += screw((x, y, z0 + 58), (0, 0, 1), L, 3.2)   # vrut dál od šipky – mezera vrut/šipka/díra
        ov.append(arrow((x, y, z0 + 56), (x, y, z0 + 1)))
    return out, ov
s25, o25 = vscrews(HB, 18, 30)
f_scrB = render([q.recolor(GR) for q in Bt + Ct] + [flip(0)] + holes(HB + HC + HD, 18) + holes(DRAIN, 18) + s25, az=35, el=32, max_w=W2, max_h=H2, pad=8, overlays=o25)
f_dBC = drillfig(render([q.recolor(GR) for q in Bt + Ct] + [flip(0)] + holes(HB + HC + HD, 18) + holes(DRAIN, 18), az=35, el=32, max_w=36, max_h=H2, pad=8,
                        overlays=[arrow((x, y, 18 + 52), (x, y, 19), RED) for x, y in HB + HC]), 'ø2', down=True)
s26, o26 = vscrews(HC, 18, 30)
_Cm = [box(0, 20, 30, 190, 0, 0.8, 'mark'), box(280, 300, 30, 190, 0, 0.8, 'mark')]
for _q in _Cm: _q.post = False
f_C = render([q.recolor(GR) for q in Bt + Ct] + [flip(0)] + heads(HB, 18) + holes(HC + HD, 18) + holes(DRAIN, 18) + s26, az=35, el=32, max_w=W2, max_h=H2, pad=8, overlays=o26)
# 28: dno nahoru, lišty B i C na kraje přes dírky, zarovnat s hranou a přilepit páskou (dítě vidí dírky shora)
# páska končí na vnitřní hraně lišty – přečnívající konec by v pohledu zakryl dírky ve dně
_TP = [box(x0, x0 + 14, y0, y1, 38, 38.6, 'tape') for x0 in (60, 226) for (y0, y1) in ((-1, 21), (199, 221))] + \
      [box(x0, x1, y0, y0 + 14, 38, 38.6, 'tape') for (x0, x1) in ((-1, 21), (279, 301)) for y0 in (100,)] + \
      [box(x0, x0 + 14, -1.6, -1, 6, 38.6, 'tape') for x0 in (60, 226)] + [box(x0, x0 + 14, 221, 221.6, 6, 38.6, 'tape') for x0 in (60, 226)] + \
      [box(-1.6, -1, 100, 114, 6, 38.6, 'tape'), box(301, 301.6, 100, 114, 6, 38.6, 'tape')]   # páska přes vnější hranu lišty až na bok dna
_f28 = render(bA() + holes(HD, 18) + R + _TP, az=35, el=46, max_w=W2 + 14, max_h=H2, pad=15, extra_pts=[(15, -30, 85), (-30, 15, 85)],
              overlays=[tag3((150, 10, 38.5), 'B'), tag3((296, 172, 38.5), 'C'),
                        {'t': 'dim', 'pts': [(0, -30, 38), (30, -30, 38)], 'text': '3 cm', 'col': BLUE, 'dy': -2.2}, {'t': 'path', 'pts': [(0, 0, 38), (0, -30, 38)], 'col': BLUE, 'w': 0.12}, {'t': 'path', 'pts': [(30, 0, 38), (30, -30, 38)], 'col': BLUE, 'w': 0.12}, {'t': 'dim', 'pts': [(-30, 0, 38), (-30, 30, 38)], 'text': '3 cm', 'col': BLUE, 'dx': 2.6, 'dy': -2.2}, {'t': 'path', 'pts': [(0, 0, 38), (-30, 0, 38)], 'col': BLUE, 'w': 0.12}, {'t': 'path', 'pts': [(0, 30, 38), (-30, 30, 38)], 'col': BLUE, 'w': 0.12}, {'t': 'path', 'pts': [(0, 0, 18), (0, 0, 38)], 'col': BLUE, 'w': 0.12}])   # kóty v úrovni horní plochy lišt – vynášecí čáry z horních rohů konců lišt; svislá spojnice z rohu desky nahoru, ať kóta navazuje na roh (krok 33)
_d = D2(-12, -16, 120, 70, 24); _k = _d.k
_d.rect(0, 28, 110, 18, '#758264', INKC, 0.16)            # dno A z boku
_d.rect(0, 8, 20, 20, '#758264', INKC, 0.16)              # lišta 20 × 20 na kraji
_d.line(0, -8, 0, 52, BLUE, 0.14, (0.8, 0.5))
_d.text(26, 4, 'stejně s hranou', 1.6, BLUE, 800, anchor='start', halo=False)
_d.text(60, 41, 'dno', 1.6, '#fff', 700, halo=False)
_d.text(10, 21, 'lišta', 1.45, '#fff', 700, halo=False)
fig_12 = _f28   # boční pohled už není potřeba (Jan)
# štít: šroubování zespodu (dno přes hranu stolu)
def under(x, extra=(), ov=(), az=35):
    # bez lišty C u x=280 – zpoza dna by vykukovala jako pahýl
    return render(bA() + R[:3] + [G[0]] + ([G[1]] if x > 150 else []) + [cyl((xx, yy, -0.05), (0, 0, -1), 2.2, 0.35, 'dark', n=14) for xx, yy in HD] + [cyl((xx, yy, -0.05), (0, 0, -1), 2, 0.35, 'dark', n=16) for xx, yy in DRAIN] +
                  [cyl((xx, yy, -0.05), (0, 0, -1), 3, 1.2, 'metal', n=16) for xx, yy in HB + HC] + list(extra),
                  az=az, el=-26, max_w=W2, max_h=H2, pad=10, overlays=list(ov))
# krok 41: pohled zespodu od konce se štítem, aby díry pod štítem byly blízko; šipky až do děr, díry v kroužku
_GW = (0, 0, -1)   # šipky (a vruty) svisle zespodu – ve stejném směru jako štít nad nimi (Jan: šikmé vypadaly nepřirozeně)
sG = [q for y in (80, 140) for q in screw(add((39, y, -3), sc(_GW, 100)), _GW, SCR_STIT, 3.6)]
f_scG = under(39, sG, [arrow(add((39, y, -3), sc(_GW, 98)), (39, y, -3)) for y in (80, 140)])
f_scGd = drillfig(under(39, [], [arrow(add((39, y, -3), sc(_GW, 68)), (39, y, -3), RED) for y in (80, 140)]), 'ø2', up=True)
sG2 = [q for y in (80, 140) for q in screw((261, y, -70), (0, 0, -1), SCR_STIT, 3.6)]
_H42 = [cyl((xx, yy, -0.05), (0, 0, -1), 3.8, 1.2, 'metal', n=18) for xx, yy in HB + HC + [p for p in HD if p[0] < 150]]   # 12 hlav: 10 lišty + 2 štít (krok 41)
for _q in _H42: _q.post = True   # na spodku dna je nic nezakrývá – bez post by štít v řazení schoval hlavu u (70, 10)
for _q in _H42: _q.outline = False   # v malém okénku by silný obrys z hlavy udělal tmavou tečku jako díru – jen tenká hrana víčka (světlé hlavy jako v krocích 36/40/41)
def _f34u_fn(A, w=20):
    return render(bA() + R[:2] + R[3:] + G + [cyl((xx, yy, -0.05), (0, 0, -1), 2.2, 0.35, 'dark', n=14) for xx, yy in HD if xx > 150] + _H42 + [cyl((xx, yy, -0.05), (0, 0, -1), 2, 0.35, 'dark', n=16) for xx, yy in DRAIN],
               az=35, el=-26, max_w=w, max_h=24 if w == 20 else w, pad=8, overlays=[arrow((261 + A[0], y + A[1], -72), (261, y, -2), RED) for y in (80, 140)])
_f34u = _f34u_fn((0, 0))   # svisle zespodu jako štít (krok 41)   # okénko jen ukazuje, kam zespodu předvrtat (červená přímo do dírky); vruty říká popisek a box dílů – v tomto pohledu se šipky s vruty nedají čistě nakreslit
f_34 = '<div class="row2">' + fig_15 + '<div class="pinbox">' + _f34u + '<small>pak zespodu předvrtej ø2<br>a&nbsp;zašroubuj 2 vruty</small></div></div>'
# plexi: díry v plexi (vidět, než se zašroubuje) a hlavy vrutů potom
PZ = [(x, z) for x in (39, 261) for z in (53, 133)]
def plexi_holes(y, sgn): return [cyl((x, y + sgn * 0.05, z), (0, sgn, 0), 2, 0.35, 'dark', n=14) for x, z in PZ]
def plexi_heads(y, sgn): return [cyl((x, y, z), (0, sgn, 0), 3, 1.2, 'metal', n=16) for x, z in PZ]
PLXH = plexi_heads(178, 1) + plexi_heads(42, -1)
TAG_P1, TAG_P2 = (20, 178, 178), (150, 41, 118)   # P2 uprostřed plexi (ne na šikmé hraně štítu)   # štítek P nad horním rohem plexi za koncem (nezakrývá roh)
sol = [base(GR)] + drainsA() + R + G + spac + [box(30, 270, 175, 175.6, 38, 148, 'mark'), PFR.moved((0, PLX_OUT, 0))] + [q.moved((0, PLX_OUT, 0)) for q in plexi_holes(178, 1)]
for x, z in PZ: sol += [q.moved((0, PLX_OUT + 34, 0)) for q in pscrew((x, 178, z), (0, 1, 0), 16, 3.6)]
_p2h = [q.moved((0, -PLX_OUT, 0)) for q in plexi_holes(42, -1)]
for _q in _p2h: _q.post = True
_p2h = plexi_holes(42, -1)
for _q in _p2h: _q.post = True
sol = [base(GR)] + drainsA() + R + G + spac_b + [PFR] + plexi_heads(178, 1) + [PBK] + _p2h
for x, z in PZ: sol += [q.moved((0, -79, 0)) for q in pscrew((x, 42, z), (0, -1, 0), 16, 3.6)]   # špička vrutu za začátkem šipky – mezera vrut/šipka
f_P2 = render(sol, az=145, el=24, max_w=W2, max_h=H2, pad=8,
              overlays=[tag3(TAG_P2, 'P')] +
                       [arrow((x, 42 - 77, z), (x, 42 - 6, z)) for x, z in PZ])
_p2m = [Solid([(x0, 45.0, 34), (x0 + 18, 45.0, 34), (x0 + 18, 45.0, 150), (x0, 45.0, 150)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'mark') for x0 in (30, 252)]   # pruh na hraně štítu jako v kroku 47
_sol_d = [base(GR)] + drainsA() + R + G + spac_b + _p2m + [PFR] + plexi_heads(178, 1) + [PBK] + _p2h
f_P2d = drillfig(render(_sol_d, az=145, el=24, max_w=36, max_h=H2, pad=8,
                 overlays=[tag3(TAG_P2, 'P'), tag3((90, 43.5, 55), 'G'), {'t': 'text', 'pts': [(90, 43.5, 55)], 'text': '2×', 'size': 1.3, 'col': INK, 'dx': 1.9, 'anchor': 'start'}] +
                          [arrow((x, 42 - 51, z), (x, 42 - 3, z), RED) for x, z in PZ]), 'ø2', right=True)   # vrtačka špičkou doprava jako šipky
f_foil2 = ('<div class="row2">' + tview(240, 110, mP, 'foil', disp=26, holes_done=set(mP), peel=True, peel2=True) + '<span class="zdrill" style="position:static"><b style="color:#1d2430">fólii strhni<br>z&nbsp;obou<br>stran</b></span></div>')
f_foil = ('<div class="row2">' + render([base(GR)] + drainsA() + R + G + plexi() + PLXH, az=145, el=24, max_w=W2, max_h=H2, pad=8) +
          '<span class="zdrill" style="position:static">' + icon('mask', 5) + '<b style="color:#1d2430">fólii<br>strhni</b></span></div>')
_SPY = 98   # kotoučky vysunuté kousek za plexi (blíž k divákovi) – pravý sloupek nezajede za hranu plexi a štít
spac_out51 = [q.moved((0 if q.c[0] < 150 else -25, _SPY - 43.5, 0)) for q in spac_b]   # pravý sloupek o 25 mm doleva – jinak ho zakrývá hrana plexi na štítu
f_spac = render([base(GR)] + drainsA() + R + G + plexi() + PLXH + spac_out51, az=145, el=24, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((x, 40, 23), (x, _SPY - 11, 23)) for x in (90, 185)] + [arrow((x, _SPY, 42), (x, _SPY, 118), '#5d6877') for x in (90, 185)] + [tag3((52, _SPY, 30), 'G')])   # oba sloupky: krátká modrá šipka zpod plexi (hrot před kotoučkem) a šipka „vyndej“ nahoru
# střecha E: položit, vrtat, šroubovat (díry v E jsou vidět)
EH = [cyl(Ept(x, dd, 0.05), nE, 2.2, 0.35, 'dark', n=14) for x in (39, 261) for dd in E_SCREW_D]
BODY = bA() + R + G + plexi() + PLXH
GAUGE = para(add(P0, X(10)), (280, 0, 0), sc(uF, 45), sc(nF, 18), 'wood2')   # odřezek přes oba štíty místo víka
GAUGE_TAPE = [q for xs, xe, xo in ((29.3, 29.9, 14), (270.1, 270.7, 271)) for q in (
    para(add(add(P0, X(xs)), add(sc(uF, 16), sc(nF, 0.1))), (0.6, 0, 0), sc(uF, 13), sc(nF, -40), 'tape'),       # na boku štítu
    para(add(add(P0, X(xo)), add(sc(uF, 16), sc(nF, -0.7))), (15, 0, 0), sc(uF, 13), sc(nF, 0.6), 'tape'))      # a zespodu na přečnívající odřezek
]   # malířská páska z boku štítu na odřezek (Jan: drží líp než přes horní hranu)
# 2D boční pohled na špičku štítu: odřezek na přední hraně ukazuje rovinu víka – čelo E na něj navazuje bez schůdku (není to doraz, E po něm klouže)
_d = D2(0, -10, 140, 150, 14)   # řez hřebenem v měřítku 0,5: štít D 130 × 205, E (E_W) × 18, odřezek 45 × 18
_pk = (70, 22)
_s2 = 1 / S2
_d.poly([_pk, (102.5, 54.5), (102.5, 124.5), (37.5, 124.5), (37.5, 54.5)], '#E0B33E', INKC, 0.16)
_d.poly([_pk, (_pk[0] + 22 * _s2, _pk[1] + 22 * _s2), (_pk[0] + 22 * _s2 + 9 * _s2, _pk[1] + 22 * _s2 - 9 * _s2), (_pk[0] + 9 * _s2, _pk[1] - 9 * _s2)], '#EDC98F', INKC, 0.16)
# páska na boku štítu D (rovina obrázku) – přes spodní hranu odřezku dolů na štít
_tp = lambda s, tt: (_pk[0] + _s2 * (s + tt), _pk[1] + _s2 * (s - tt))
_d.poly([_tp(8, 3), _tp(14.5, 3), _tp(14.5, -13), _tp(8, -13)], '#EDE2C2', INKC, 0.11, op=0.95)
_ep0 = (_pk[0] + 9 * _s2, _pk[1] - 9 * _s2)
_d.poly([_ep0, (_ep0[0] - (E_W / 2) * _s2, _ep0[1] + (E_W / 2) * _s2), (_ep0[0] - (E_W / 2) * _s2 - 9 * _s2, _ep0[1] + (E_W / 2) * _s2 - 9 * _s2), (_ep0[0] - 9 * _s2, _ep0[1] - 9 * _s2)], '#925948', INKC, 0.16)
_d.text(70, 95, 'D', 1.3, INKC, 800, halo=False)
_d.text(30, 34, 'E', 1.0, INKC, 800, halo=True)
_d.text(100, 4, 'odřezek', 1.0, '#56606e', 700, anchor='middle', halo=True)
_d.text(84, 62, 'páska', 0.85, '#7c7158', 700, anchor='middle', halo=True)
f_E1 = ('<div class="row2">' +
        render(BODY + slope_marks + [GAUGE] + GAUGE_TAPE + [q.moved(sc(nE, UPE)) for q in RE + EH], az=145, el=28, max_w=27, max_h=H2, pad=8,
               overlays=[arrow(add(E_under(x, 109), sc(nE, UPE - 1)), add(E_under(x, 109), sc(nE, 1))) for x in (39, 261)] + [tag3(add(Ept(20, 120), sc(nE, UPE + 10)), 'E')]) +
        '<div class="pinbox">' + _d.svg() + '<small>odřezek na srovnání</small></div></div>')
# díry v E jako „post“ (kreslí se navrch podle hloubky) – v cyklu řazení těla (lišta/plexi/štít) by je jinak fallback
# vykreslil dřív než střechu a levé 2 díry (x=39) by zmizely pod ní
EHP = [q.moved((0, 0, 0)) for q in EH]
for _q in EHP: _q.post = True
# cesty šipek (a vrutů) k dírám v E: vlevo z boku, vpravo podél krajního sloupce x=261 (kotoučky tam ještě nejsou) – nevedou přes kotoučky
E_LEN = {39: 170, 261: 170}   # šipky kolmo ke střeše (osa −nE); pohled az=170 – z az=145 by šipky vpravo vedly přes kotoučky
E_PATHS = [(x, dd, Ept(x, dd, E_LEN[x])) for x in (39, 261) for dd in E_SCREW_D]
def _e_screw(x, dd, S):   # vrut 3,5 × 40 (skutečná délka) v ose šipky, špičkou kousek za začátkem šipky
    H = Ept(x, dd, 0); w = nrm(sub(S, H)); L = dot(sub(S, H), w)
    return screw(add(H, sc(w, L + 4)), w, SCR_STIT, 4)
f_E3 = render(BODY + [GAUGE] + GAUGE_TAPE + RE + EHP + [q for x, dd, S in E_PATHS for q in _e_screw(x, dd, S)], az=170, el=28, max_w=W2, max_h=H2 - 4, pad=8,
              overlays=[arrow(S, Ept(x, dd, 2)) for x, dd, S in E_PATHS])
f_E3d = drillfig(render(BODY + [GAUGE] + GAUGE_TAPE + RE + EHP, az=170, el=28, max_w=36, max_h=H2 - 4, pad=8,
                        overlays=[arrow(Ept(x, dd, 170), Ept(x, dd, 2), RED) for x, dd, S in E_PATHS]), 'ø2', down=True)   # bez vrutů: šipka delší, pořád mimo kotoučky
# panty: dva samostatné kroky (velké obrázky)
# kolík a očka – se šrouby ve střeše a hlavami vrutů na plexi
base24 = BODY + RE + SCRE + RF + hingesK()
# kroky 61 a 63: pohled zepředu jako v krocích 57–58 (kotoučky se nepřekrývají, panty i s vruty), kolík kolmo k víku
PINV = dict(az=20, el=10)
base24_side = BODY + RE + SCRE + RF + hingesK()
PINHOLE = pin_hole()   # od kroku 61: díra ø8 kolmo skrz víko
_RF_DRILLED = [PINHOLE, pin_hole(top=False)]   # ústí nahoře i na spodku víka
f_pinD = ('<div class="row2">' +
          drillfig(render(base24_side, overlays=[arrow(add(PINPT, sc(nF, 75)), add(PINPT, sc(nF, 1.5)), RED)],
                          extra_pts=[add(PINPT, sc(nF, 85))], max_w=30, max_h=H2, pad=10, **PINV), 'ø8', down=True) + '</div>')
f_tape49 = tapefig(PIN_TAPE, 26)
base24_side = base24_side + [PINHOLE]   # zavřené víko: spodní ústí díry leží na štítu a není vidět
base24 = base24 + [PINHOLE]
PIN_FLY = 100
MATS['graphite'] = ('#5b5f66', 1.0)   # dřívko kolíku začerněné tužkou (krok 62) – od kroku 63
def pin_g(**kw): return [q.recolor('graphite') if q.mat == 'wood2' else q for q in pin(**kw)]
T_Hg = lambda w=2.6, h=4, m='wood': thumb([cyl((0, 0, -52), (0, 0, 1), 4, 58, 'graphite'), cyl((0, 0, 0), (0, 0, 1), 10, 10, m)], w, h)
_pinfly = [q.moved(sc(nF, PIN_FLY)) for q in pin_g(m=RD, shaft=True)]
for _q in _pinfly: _q.post = True   # letící kolík je nad víkem – kreslit navrch (z tohoto pohledu je čelo vidět)
def _pin_half():   # kolík H s dřívkem napůl začerněným tužkou (začerňuje se od konce dřívka)
    q = pin(m=RD, shaft=True); p = Fpt(PIN_P[0], PIN_P[1], 0); a0 = add(p, sc(nF, 8 - PIN_LEN))
    return [cyl(a0, nF, 4, PIN_LEN / 2, 'graphite'), cyl(add(a0, sc(nF, PIN_LEN / 2)), nF, 4, PIN_LEN / 2, 'wood2')] + q[1:]
f_pinsand = ('<div class="row2">' + render(pin(m=RD, shaft=True), az=35, el=20, max_w=12, max_h=H2, pad=8, overlays=[tag3(add(Fpt(PIN_P[0], PIN_P[1]), sc(nF, 14)), 'H')]) +
             '<span class="zdrill" style="position:static">' + icon('sponge', 4.5) + '<b style="color:#1d2430">1. jemná<br>houbička</b></span>' +
             render(pin_g(m=RD, shaft=True), az=35, el=20, max_w=12, max_h=H2, pad=8) +
             '<span class="zdrill" style="position:static">' + icon('pencil', 4.5) + '<b style="color:#1d2430">2. celé<br>začerni</b></span></div>')   # navazuje na krok 63 (grafitové dřívko)
f_pin = render(base24_side + _pinfly,
               overlays=[arrow(add(PINPT, sc(nF, PIN_FLY + 8 - PIN_LEN - 4)), add(PINPT, sc(nF, 3))), tag3(add(add(PINPT, sc(nF, PIN_FLY + 5)), (48, 0, 22)), 'H')],
               max_w=W2 - 6, max_h=H2 - 6, pad=10, **PINV)   # menší – mezera k textu jako jinde (≥ 10 mm)
f_eyes = render(base24 + pin(m=RD, shaft='stub') + eyes27, az=145, el=24, max_w=W2, max_h=H2, pad=8, overlays=ov27,
                extra_pts=[add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (sg, 0, 0)) for sg in (-115, 415)])
_L4OFF = {(x, d): (0, 0, 133) for x in (39, 261) for d in E_SCREW_D}
_L4OFF[(39, E_SCREW_D[0])] = (30, 0, 133)   # levý horní: šipka trochu doprava, ať nezakrývá očko na levém konci střechy (krok 65)
_L4OFF[(261, E_SCREW_D[1])] = (300, 0, 128)   # svisle by šipka vedla přes kotouček (224, 58); takhle vede pod očkem nad víkem   # dolní pravý kotouček přilétá šikmo zprava nad víkem – šipka nevede přes přilepené kotoučky
f_last4 = render(BODY + RE + SCRE + RF + [PINHOLE] + pin(m=RD, shaft='stub') + EYES_IN + [cyl(Ept(x, d, 0.05), nE, 10, 0.5, 'mark', n=24) for x in (39, 261) for d in E_SCREW_D] + [q.moved(add(_L4OFF[min(_L4OFF, key=lambda k: (k[0] - q.c[0]) ** 2 + (Ept(*k)[1] - q.c[1]) ** 2)], sc(nrm(_L4OFF[min(_L4OFF, key=lambda k: (k[0] - q.c[0]) ** 2 + (Ept(*k)[1] - q.c[1]) ** 2)]), 15))) for q in SE4], az=128, el=24, max_w=54, max_h=37, pad=8,
                 overlays=EYES_OV + [arrow(add(Ept(x, d, 2), _L4OFF[(x, d)]), add(Ept(x, d, 2), sc(nrm(_L4OFF[(x, d)]), 6))) for x in (39, 261) for d in E_SCREW_D])   # panty za hřebenem by z tohoto pohledu trčely jako bludné čárky; kotoučky celé nad hřebenem
# pak: kotouček přelepený páskou (proužek přes kotouček až na střechu)
_TW = 7
_l4tape = [box(-10.5, 10.5, -_TW, _TW, 10, 10.5, 'tape'), box(-10.5, -10, -_TW, _TW, 0.5, 10, 'tape'), box(10, 10.5, -_TW, _TW, 0.5, 10, 'tape'),
           box(-30, -10, -_TW, _TW, 0, 0.5, 'tape'), box(10, 30, -_TW, _TW, 0, 0.5, 'tape')]   # jeden proužek: přes vršek, dolů po bocích, konce na střeše
for _q in _l4tape: _q.outline = False; _q.smooth = set(range(len(_q.faces)))   # bez obrysu kolem každého kousku – jinak to vypadá jako 3 samostatná prkýnka
f_last4t = render([box(-36, 36, -18, 18, -8, 0, RD), cyl((0, 0, 0), (0, 0, 1), 10, 10, RD)] + _l4tape, az=20, el=40, max_w=14, max_h=12, pad=4)   # výřez střechy menší – kotouček s páskou větší
def hinges_open(a=1.75):
    """Panty při otevřeném víku: list na víku F (i s hlavami vrutů) se otáčí s víkem, list na E a kloub stojí.
    Každý díl má .grp: 'E' (list a hlavy na E), 'F' (list a hlavy na F), 'K' (kloub), 'h' navíc u hlav vrutů."""
    out = []
    def tag(qs, g):
        for q in qs: q.grp = g
        return qs
    for x in HINGE_X:
        o = AX
        for xo in (8, 32):
            out += tag(phead(add(add(add(o, X(x + xo)), sc(nE, 6)), sc(nF, HINGE_T + 0.15)), nF), 'Eh')
            out += tag([q.rotx(AX[1], AX[2], a) for q in phead(add(add(add(o, X(x + xo)), sc(uF, 6)), sc(nF, HINGE_T + 0.15)), nF)], 'Fh')
        out += tag([para(add(o, X(x)), (HINGE_L, 0, 0), sc(uF, HINGE_LEAF), sc(nF, HINGE_T), 'metal').rotx(AX[1], AX[2], a)], 'F')
        out += tag([para(add(o, X(x)), (HINGE_L, 0, 0), sc(nE, HINGE_LEAF), sc(nF, HINGE_T), 'metal')], 'E')
        out += tag([cyl(add(add(o, X(x)), sc(nF, 0.5)), (1, 0, 0), 2.0, HINGE_L, 'metal', n=12)], 'K')   # kloub v ose otáčení (ve špičce rozevřeného pantu)
    return out
def _rot_pt(p, a):   # bod otočený stejně jako víko (kolem osy pantů)
    return cyl(p, (1, 0, 0), 0.1, 0.1).rotx(AX[1], AX[2], a).c
def _try59(az=145, el=28, w=26, post=True, a=1.75):
    ho = hinges_open(a)
    Vd = View(az, el).d
    for q in ho:   # z pohledu zezadu je vidět list na víku F s hlavami a kloub (list na E leží na odvrácené hraně E) – kreslit navrch, jinak je víko v řazení schová
        if q.grp in ('F', 'Fh', 'K'):
            q.post = True
            q.c = add(q.c, sc(Vd, {'K': -30, 'F': 0, 'Fh': 30}[q.grp]))   # pořadí: kloub, list, hlavy
    scr = []   # hlavy vrutů ve střeše E: světlý kovový kotouček s tenkým křížkem bez obrysu (v malém obrázku by obrysy křížku z hlavy udělaly černou tečku jako díru)
    _t = (1, 0, 0); _u = nrm(cross(nE, _t)); _v = cross(nE, _u)
    for x in (39, 261):
        for dd in E_SCREW_D:
            p0 = Ept(x, dd, 0.02); top = add(p0, sc(nE, 0.45))
            hd = cyl(p0, nE, 4.6, 0.4, 'metal', n=24); hd.smooth = set(range(len(hd.faces))); hd.outline = False; scr.append(hd)   # bez čar mezi ploškami – jen obrys kolem hlavy
            for aa, bb in ((_u, _v), (_v, _u)):
                c = para(add(add(top, sc(aa, -2.7)), sc(bb, -0.4)), sc(aa, 5.4), sc(bb, 0.8), sc(nE, 0.1), 'dark'); c.outline = False; c.smooth = set(range(len(c.faces))); scr.append(c)
    for q in scr: q.post = post
    return render(BODY + RE + scr + ho + [q.rotx(AX[1], AX[2], a) for q in RF], az=az, el=el, max_w=w, max_h=26 if w <= 26 else w, pad=8,
                  overlays=[{'t': 'curvearrow', 'pts': [_rot_pt(add(Fpt(300, 150), sc(nF, 25)), a), _rot_pt(add(Fpt(300, 185), sc(nF, 30)), a * 0.57), _rot_pt(add(Fpt(300, 150), sc(nF, 25)), a * 0.17)], 'col': '#5d6877'}])   # zavírání: oblouk kolem pravého konce víka
def _hinge_zoom(az=200, el=58, w=9):   # samostatný pant zblízka: rozložený naplocho, kloub uprostřed, 4 hlavy vrutů celé na listech s odstupem od kloubu
    sol = []
    for sg in (-1, 1):
        sol.append(box(0, HINGE_L, min(0, sg * HINGE_LEAF), max(0, sg * HINGE_LEAF), 0, HINGE_T, 'metal'))
    for i in range(4):   # kloub ze 4 článků (jako skutečný pant)
        sol.append(cyl((i * 10 + 0.3, 0, HINGE_T + 0.6), (1, 0, 0), 2.0, 9.4, 'metal', n=14))
    for xo in (8, 32):
        for sg in (-1, 1):
            for q in phead((xo, sg * 7.6, HINGE_T + 0.05), (0, 0, 1), 2.6):
                q.post = True; sol.append(q)
    return render(sol, az=az, el=el, max_w=w, max_h=w, pad=3)
f_try = ('<div class="try big"><div class="try-h">Vyzkoušej!</div><div class="row2">' + _try59() +
         '<div class="pinbox" style="letter-spacing:normal;font-weight:400">' + _hinge_zoom() + '<small>pant zblízka</small></div></div></div>')   # .big jinak dědí záporné prostrkání

# předvrtání ø2 pro vruty 3 mm: do lišt skrz díry v dně, do štítů skrz díry v plexi
def markq(pts):   # místo přistání jako jediná plocha (tenký kvádr by měl čárkovaný i boky – zubatý obrys se zdvojenou čarou)
    return Solid(pts, [[0, 1, 2, 3], [3, 2, 1, 0]], 'mark')
_p1m = [markq([(x0, 175.0, 34), (x0 + 18, 175.0, 34), (x0 + 18, 175.0, 150), (x0, 175.0, 150)]) for x0 in (30, 252)]
_p1h = plexi_holes(178, 1)
for _q in _p1h: _q.post = True
sol = [base(GR)] + drainsA() + R + G + spac + _p1m + [PFR] + _p1h
f_P1d = drillfig(render(sol, az=35, el=24, max_w=36, max_h=H2, pad=8,
                        overlays=[arrow((x, 230, z), (x, 179, z), RED) for x, z in PZ] + [tag3(TAG_P1, 'P'), tag3((210, 176.5, 55), 'G'), {'t': 'text', 'pts': [(210, 176.5, 55)], 'text': '2×', 'size': 1.3, 'col': INK, 'dx': 1.9, 'anchor': 'start'}]), 'ø2')
sol = [base(GR)] + drainsA() + R + G + spac + [PFR] + plexi_holes(178, 1)
for x, z in PZ: sol += [q.moved((0, 75, 0)) for q in pscrew((x, 178, z), (0, 1, 0), 16, 3.6)]
f_P1s = render(sol, az=35, el=24, max_w=W2, max_h=H2, pad=8, overlays=[arrow((x, 251, z), (x, 180, z)) for x, z in PZ] + [tag3(TAG_P1, 'P')])   # štítek P jako v krocích 47, 49, 50

pinfig_r = render([cyl((0, 0, -53), (0, 0, 1), 4, 59, 'wood2').moved((0, 0, -30)), cyl((0, 0, 0), (0, 0, 1), 10, 10, RD, face_mat={0: 'wood'}), cyl((0, 0, -0.02), (0, 0, -1), 4, 0.3, 'dark', n=20)],   # nenatřený spodek jako plocha kotoučku (žádná zdvojená kontura)
                  az=30, el=-28, max_w=22, max_h=29, pad=6, overlays=[arrow((0, 0, -26), (0, 0, -2))])
f_pinH = '<div class="subasm"><span class="subn">H</span>' + pinfig_r + '<small>kapka lepidla do díry</small></div>'
HSF = [(hx + xo, 6) for hx in HINGE_X for xo in (8, 32)]      # dírky pantu na víku F
_F_STUDS = [cyl((x, d, 18), (0, 0, 1), 10, 10, RD) for x in STUD_X for d in STUD_D if (x, d) != PIN_F]
_F_HOLE = cyl((PIN_F[0], PIN_F[1], 18.02), (0, 0, 1), 1.5, 0.35, 'dark', n=12)   # důlek
for _q in _F_STUDS + [_F_HOLE]: _q.post = True
_F_SCR = [q for x, y in HSF for q in pscrew((x, y, 85), (0, 0, 1), 16, 3.2)]
for _q in _F_SCR: _q.post = True
f_H1s = render([F_flat.recolor(RD)] + _F_STUDS + [q for hx in HINGE_X for q in flat_hinge(hx)] + [_F_HOLE] + _F_SCR,
               az=35, el=42, max_w=W2, max_h=H2, pad=8, overlays=[arrow((x, y, 82), (x, y, 23)) for x, y in HSF])
f_H1d = drillfig(render([F_flat.recolor(RD)] + _F_STUDS + [q for hx in HINGE_X for q in flat_hinge(hx)] + [_F_HOLE],
               az=35, el=42, max_w=36, max_h=H2, pad=8, overlays=[arrow((x, y, 82), (x, y, 23), RED) for x, y in HSF]), 'ø2', down=True)
HSE = [add(add(AX, X(hx + xo)), sc(nE, 6)) for hx in HINGE_X for xo in (8, 32)]   # dírky pantu na hraně E
# kroky 57–58 (az=55, el=18): pohled víc z boku – vruty 3 × 16 letí v ose nF a z az=35/el=28 byly zkrácené skoro na polovinu
HSE_HOLES = [cyl(add(p, sc(nF, HINGE_T + 0.12)), nF, 1.4, 0.3, 'dark', n=12) for p in HSE]   # dírky v listu pantu na E (před šroubováním)
f_H2d = drillfig(render(BODY + RE + SCRE + RF + hingesK('F') + HSE_HOLES, az=55, el=18, max_w=36, max_h=H2, pad=8,
                        overlays=[arrow(add(p, sc(nF, 145)), add(p, sc(nF, HINGE_T + 1.5)), RED) for p in HSE] + [arrow(add(add(AX, X(xx)), sc(uF, 150)), add(add(AX, X(xx)), sc(uF, 70))) for xx in (328,)]), 'ø2', down=True)   # modré šipky: víko přisuň k hraně E (kontrola kolo 6)
f_H2s = render(BODY + RE + SCRE + RF + hingesK('F') + HSE_HOLES + [q for p in HSE for q in pscrew(add(p, sc(nF, 165)), nF, 16, 3.2)], az=55, el=18, max_w=W2, max_h=H2, pad=8,
               overlays=[arrow(add(p, sc(nF, 145)), add(p, sc(nF, HINGE_T + 1.5))) for p in HSE])

_PIN66D = PIN_LEN + 45   # vytažený kolík v ose díry (osa nF zavřeného víka jako v kroku 63 – vytahuje se před otevřením), dřívkem k dírce ve štítu
_PIN66 = [q.moved(sc(nF, _PIN66D)) for q in pin_g(m=RD, shaft=True)]
for _q in _PIN66: _q.post = True
SEEDS66 = [box(48, 252, 45, 175, 18, 145, 'seed')] + seeds()[1:]   # zásobník nasypaný po horní hranu plexi (148): jedna hladina těsně pod ní
GHOLE = pin_hole(top=False, out=0.0)        # díra pro kolík v šikmé hraně štítu (kolmo k ní)
A66 = math.pi   # (panty: listy sevřené mezi víkem a hranou E, kreslí se jen kloub) víko otevřené na doraz pantů (listy na sobě): stojí šikmo dozadu nad hřebenem a drží samo. Dál nejde – víc by prošlo střechou E (kontrola kolo 4)
fig_32 = render(bA() + R + G + plexi() + plexi_screws() + RE + SE4 + [q for q in hinges_open(A66) if q.grp == 'K'] + EYES_IN + [GHOLE] + _PIN66 + [q.rotx(AX[1], AX[2], A66) for q in RF + _RF_DRILLED] + SEEDS66,
                az=35, el=30, max_w=54, max_h=37, pad=8, overlays=EYES_OV + [arrow((150, 140, 300), (150, 120, 190)), arrow(add(PINPT, sc(nF, -14)), add(PINPT, sc(nF, _PIN66D + 8 - PIN_LEN - 16)), '#5d6877')])   # šňůra je až v kroku 67 (zavěšené krmítko)
# 32: šablona S vložená do dna mezi lišty – terčíky = rohy štítů
d = D2(-12, -12, 324, 244, 28)
d.rect(0, 0, 300, 220, '#F4D7A6', INKC, 0.18)
for x0, x1, y0, y1 in [(30, 270, 0, 20), (30, 270, 200, 220), (0, 20, 30, 190), (280, 300, 30, 190)]:
    d.rect(x0, y0, x1 - x0, y1 - y0, '#758264', INKC, 0.15)
d.rect(20, 20, 260, 180, '#FFF8EC', INKC, 0.2)
for gx in (30, 252):
    d.add('<rect x="%g" y="45" width="18" height="130" fill="none" stroke="#5d6877" stroke-width="%.2f" stroke-dasharray="%.2f %.2f"/>' % (gx, 0.1 * d.k, 0.5 * d.k, 0.35 * d.k))
    for cx in (gx, gx + 18):
        for cy in (45, 175):
            d.add('<circle cx="%g" cy="%g" r="5.5" fill="#fff" stroke="%s" stroke-width="%.2f"/><path d="M%g %gh16M%g %gv16" stroke="%s" stroke-width="%.2f"/>'
                  % (cx, cy, INKC, 0.12 * d.k, cx - 8, cy, cx, cy - 8, INKC, 0.07 * d.k))
d.text(150, 108, 'šablona S', 1.5, '#b9ab95', 800, halo=False)
f_tplS = '<div class="row2">' + d.svg() + icon('nail', 4.5) + '</div>'



STEP_TOOLS = {1: ['tuzka'], 2: ['nuzky'], 3: ['tuzka'], 4: ['pila'], 5: ['metr', 'tuzka', 'pila', 'pokos'], 6: ['metr', 'tuzka', 'pila', 'pokos'], 7: ['paska', 'v8'], 8: ['spendlik', 'kladivo'], 9: ['vrtacka', 'v8'], 10: ['metr', 'tuzka', 'pila', 'pokos'], 11: ['houb2', 'tuzka'], 12: ['nuzky', 'paska', 'spendlik', 'kladivo'], 13: ['vrtacka', 'v4'], 14: ['nuzky', 'paska', 'spendlik', 'kladivo'], 15: ['vrtacka', 'v4'], 16: ['paska', 'v2'], 17: ['metr', 'tuzka'], 18: ['vrtacka', 'v2'], 19: ['nuzky', 'paska', 'spendlik', 'kladivo'], 20: ['spendlik', 'kladivo'], 21: ['paska'], 22: ['stetec'], 23: ['stetec'], 24: ['paska'], 25: ['stetec'], 27: ['stetec'], 28: ['paska'], 29: ['stetec'], 33: ['metr', 'paska'], 34: ['vrtacka', 'v2'], 35: ['sroub'], 36: ['sroub'], 38: ['nuzky', 'spendlik', 'kladivo'], 40: ['vrtacka', 'v2'], 41: ['sroub'], 42: ['vrtacka', 'v2', 'sroub'], 43: ['nuzky', 'paska'], 44: ['vrtacka', 'v4', 'paska'], 45: ['houb'], 47: ['vrtacka', 'v2'], 48: ['sroub1'], 49: ['vrtacka', 'v2'], 50: ['sroub1'], 52: ['metr', 'paska'], 53: ['vrtacka', 'v2'], 54: ['sroub'], 55: ['vrtacka', 'v2'], 56: ['sroub1'], 57: ['vrtacka', 'v2'], 58: ['sroub1'], 59: ['sroub1'], 60: ['paska', 'v8'], 61: ['vrtacka', 'v8'], 62: ['houb', 'tuzka'], 64: ['sroub', 'spendlik'], 65: ['sroub', 'paska']}

def rep2(fig, n=2):   # jako u Lega: rámeček „2×“ = celý krok udělej dvakrát
    return '<div class="figwrap">' + fig + '<span class="rep">%d×</span></div>' % n


# barvení: nejdřív páskou olepit, co má zůstat bez barvy, pak natírat
TAPE, TAPEL = '#EFE3C4', '#a8956a'
def _inset(pts, w):
    # vnitřní obrys konvexního mnohoúhelníku posunutý o w dovnitř (průsečíky posunutých hran)
    n = len(pts); sgn = 1 if sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) > 0 else -1
    L = []
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1; ln = (dx * dx + dy * dy) ** .5
        nx, ny = -dy / ln * sgn, dx / ln * sgn
        L.append(((x1 + nx * w, y1 + ny * w), (dx, dy)))
    out = []
    for i in range(n):
        (p, d1), (q, d2) = L[i - 1], L[i]
        den = d1[0] * d2[1] - d1[1] * d2[0]
        t = ((q[0] - p[0]) * d2[1] - (q[1] - p[1]) * d2[0]) / den
        out.append((p[0] + d1[0] * t, p[1] + d1[1] * t))
    return out
def tapeband(d, pts, w=14):
    inn = _inset(pts, w)
    path = 'M' + ' L'.join('%g %g' % p for p in pts) + ' Z M' + ' L'.join('%g %g' % p for p in inn) + ' Z'
    d.add('<path d="%s" fill="%s" fill-rule="evenodd" stroke="%s" stroke-width="%.2f"/>' % (path, TAPE, TAPEL, 0.1 * d.k))
d = D2(-16, -40, 332, 276, 30)   # nahoře místo pro popisek „páska po okrajích“
d.rect(0, 0, 300, 220, '#F4D7A6', INKC, 0.18); d.grain(0, 20.5, 300, 180, 15, '#E6C08A')   # letokruhy jen uvnitř pásky (y 28 … 193) – žádný těsně u vnitřní hrany pásky (dojem dvojité čáry)
tapeband(d, [(0, 0), (300, 0), (300, 220), (0, 220)])
for x, y in HB + HC + HD + DRAIN: d.add('<circle cx="%g" cy="%g" r="2" fill="#3b4250"/>' % (x, y))   # všech 24 děr jako na šabloně A (krajní prosvítají páskou)
d.rect(0, 0, 300, 220, 'none', INKC, 0.18)
d.text(150, 112, 'A · horní plocha', 1.3, '#8a7a62', 700, halo=False)
d.text(150, -20, 'páska po okrajích', 1.1, '#56606e', 600, halo=False)
f_tapeA = '<div class="row2">' + d.svg() + '<span class="zdrill" style="position:static">' + icon('mask', 4.5) + '<b style="color:#1d2430">páska</b></span></div>'   # jako v kroku 24
d = D2(-16, -26, 162, 247, 16)   # nahoře odsazený popisek nad špičkou štítu
GP = [(0, 205), (130, 205), (130, 65), (65, 0), (0, 65)]
d.poly(GP, '#F4D7A6', INKC, 0.18)
tapeband(d, GP, 12)
d.poly(GP, 'none', INKC, 0.18)
d.text(65, 125, 'D · vnitřní', 1.2, '#8a7a62', 700, halo=False); d.text(65, 140, 'strana', 1.2, '#8a7a62', 700, halo=False)
d.text(65, -15, 'páska po okrajích', 1.05, '#56606e', 600, halo=False)
f_tapeD = rep2('<div class="row2">' + d.svg() + '<span class="zdrill" style="position:static">' + icon('mask', 4.5) + '<b style="color:#1d2430">páska</b></span></div>')
def painttool(fig, lab='2 vrstvy'):   # štětec vedle obrázku, ne přes něj
    return '<div class="row2">' + fig + '<span class="zdrill" style="position:static">' + icon('brush', 5) + '<b style="color:#1d2430">%s</b></span></div>' % lab
f_pA = painttool(render([q.moved((0, 0, 18)) for q in [box(0, 300, 0, 220, 0, 18, GR)] + holes(HB + HC + HD, 18) + holes(DRAIN, 18)] + [box(x0, x0 + ODR_W, (220 - ODR_L) / 2, (220 + ODR_L) / 2, 0, 18, 'wood2') for x0 in (30, 195)],
                       az=35, el=30, max_w=36, max_h=H2, pad=8,
                       overlays=[]))
f_pBC = painttool(render([box(0, 240, 0, 20, 0, 20, GR), box(0, 240, 40, 60, 0, 20, GR), box(40, 200, 80, 100, 0, 20, GR), box(40, 200, 120, 140, 0, 20, GR, face_mat={1: 'wood'})],   # přední lišta C otočená spodkem nahoru: holá spodní strana je vidět shora
                        az=35, el=32, max_w=W2, max_h=H2, pad=8, overlays=[tag3((x, y, 20.5), n) for x, y, n in ((120, 10, 'B'), (120, 50, 'B'), (120, 90, 'C'), (95, 130, 'C'))] +
                        [{'t': 'path', 'pts': [(165, 130, 20.3), (165, 178, -22)], 'col': '#56606e', 'w': 0.1},
                         {'t': 'text', 'pts': [(165, 184, -26)], 'text': 'spodní stranu nech holou', 'size': 1.05, 'col': '#56606e', 'dy': 0.9},
                         {'t': 'text', 'pts': [(165, 184, -26)], 'text': '(tahle lišta je otočená spodkem nahoru)', 'size': 0.9, 'col': '#56606e', 'dy': 2.4}], extra_pts=[(120, 175, -20), (170, 200, -40)]), '2 vrstvy')   # písmeno na každé liště, popisek s čárkou na holou spodní stranu otočené přední lišty
f_pD = painttool(fig_py)
f_offP = tview(240, 110, mP, 'paperplexi', disp=26, peel=True, label='šablona P')
# krok 37: přední pásky (x=290, y=210) se zvedají nahoru – vodorovně ven by šipka v pohledu vedla podél lišty
f_flipA = ('<div class="row2">' + render(nohump(bA() + holes(HD, 18) + R + _TP, 35, 46), az=35, el=46, max_w=36, max_h=H2, pad=8, overlays=[arrow((x, y, 40), (x, y + dy, 75), '#5d6877') for x, y, dy in ((67, 10, -40), (233, 10, -40))] + [arrow((x, y, 40), (x, y + dy, 95), '#5d6877') for x, y, dy in ((67, 210, 12), (233, 210, 12))] + [arrow((10, 107, 40), (-30, 107, 75), '#5d6877'), arrow((290, 107, 40), (302, 107, 95), '#5d6877')]) + '<span class="zdrill" style="position:static">' + icon('mask', 5) +
           '<b style="color:#1d2430">pásky<br>sundej</b></span></div>')
f_sandP = ('<div class="row2">' + tview(240, 110, mP, 'foil', disp=26, holes_done=set(mP)) + '<span class="zdrill" style="position:static">' + icon('sponge', 5) + '<b style="color:#1d2430">obrus hrany<br>jemnou<br>houbičkou</b></span></div>')
_TAPE_A = [box(0, 300, 0, 14, 18, 18.6, 'tape'), box(0, 300, 206, 220, 18, 18.6, 'tape'), box(0, 14, 14, 206, 18, 18.6, 'tape'), box(286, 300, 14, 206, 18, 18.6, 'tape')]   # 14 mm jako v kroku 21
_GIN = [(57, 30), (163, 30), (163, 153), (110, 206), (57, 153)]   # vnitřní holá plocha štítu uvnitř pásky (páska ≈ 12 mm)
_HBC26 = holes(HB + HC, 18.65)   # krajní dírky na pásce (24 děr jako v krocích 21/22/34); navrch – nic je nezakrývá
for _q in _HBC26: _q.post = True
def _gable_taped(x0):
    return [gable(x0, YE).recolor(YE, {0: 'tape'}), prism([(x0 - 0.3, y, z) for y, z in _GIN], (0.3, 0, 0), 'wood')]
fig_tapeoff = render([q.moved((0, -40, 0)) for q in [base(GR)] + _TAPE_A + holes(HD, 18) + holes(DRAIN, 18) + _HBC26] + [q.moved((0, 230, 0)) for x in (40, 200) for q in _gable_taped(x)],
                     az=215, el=32, max_w=36, max_h=H2, pad=8, overlays=[tag3((150, 70, 40), 'A'), tag3((39.5, 340, 120), 'D')] +
                     [arrow(a3, b3, '#5d6877') for a3, b3 in (((268, -34, 19), (268, -64, 75)), ((6, 70, 19), (-8, 70, 80)), ((294, 70, 19), (308, 70, 80)), ((130, 174, 19), (130, 204, 75)))] +   # pásky ze dna se odlupují (jako v kroku 37)
                     [arrow((x0 - 0.5, 399, 100), (x0 - 30, 440, 150), '#5d6877') for x0 in (40, 200)])   # páska ze štítů
f_tapeoff = ('<div class="row2">' + fig_tapeoff + '<span class="zdrill" style="position:static">' + icon('mask', 5) +
             '<b style="color:#1d2430">pásky<br>sundej</b></span></div>')



# ---------------------------------------------------------------- fáze 1 ve 3D (stejný styl jako zbytek návodu)
def _dimx(x0, x1, y, z, t, dy=1.6): return {'t': 'dim', 'pts': [(x0, y, z), (x1, y, z)], 'text': t, 'col': BLUE, 'dy': dy}
def _dimy(x, y0, y1, z, t, dx=-2.2): return {'t': 'dim', 'pts': [(x, y0, z), (x, y1, z)], 'text': t, 'col': BLUE, 'dx': dx}
# krok 1: desky z krabice
_B1 = [(0, 'A', 300, 220, 0), (340, 'E', 300, E_W, 0), (340, 'F', 300, F_W, E_W + 55), (690, 'D', 130, 205, 0), (870, 'D', 130, 205, 0)]
fig1 = render([box(x, x + w, y, y + h, 0, 18, 'wood') for x, n, w, h, y in _B1], az=200, el=42, max_w=62, max_h=30, pad=8,
              overlays=[tag3((x + w / 2, y + h / 2, 18), n) for x, n, w, h, y in _B1])
# krok 3: šablona D na desce D, obkreslit tužkou
_DPROF = [(0, 0), (130, 0), (130, 140), (65, 205), (0, 140)]
fig_2 = ('<div class="row2">' + render([box(0, 130, 0, 205, 0, 18, 'wood'), prism([(u, v, 18.05) for u, v in _DPROF], (0, 0, 0.4), 'paper')], az=200, el=40, max_w=W2 - 8, max_h=H2, pad=8,
                                       overlays=[{'t': 'text', 'pts': [(65, 90, 18.6)], 'text': 'šablona D', 'size': 1.3, 'col': '#b9ab95'}, tag3((65, 40, 18.6), 'D')]) + icon('pencil', 5) + '</div>')
# krok 4: červené rohy uříznout
fig2 = render([prism([(u, v, 0) for u, v in _DPROF], (0, 0, 18), 'wood'), prism([(0, 140, 0), (65, 205, 0), (0, 205, 0)], (0, 0, 18), 'waste'), prism([(130, 140, 0), (130, 205, 0), (65, 205, 0)], (0, 0, 18), 'waste')],
              az=200, el=40, max_w=W2 - 6, max_h=H2, pad=8,
              overlays=[{'t': 'path', 'pts': [(0, 140, 18.2), (65, 205, 18.2), (130, 140, 18.2)], 'col': RED, 'w': 0.3}, tag3((65, 70, 18), 'D'),
                        _dimx(0, 65, 235, 18, '65'), _dimy(150, 140, 205, 18, '65', dx=2.2), _dimx(0, 130, -40, 0, '130'), _dimy(-22, 0, 205, 18, '205', dx=-2.2)])
# kroky 5 a 6: dva hranolky 20 × 20 × 500 – stejný rám, ať je měřítko v obou krocích stejné
def _lath3d(L, name, note):
    sol, ov, x = [box(0, 500, 0, 20, 0, 20, 'wood2')], [], 0
    for i in range(2):
        ov += [tag3((x + L / 2, 10, 20), name), _dimx(i * L, (i + 1) * L, -28, 0, str(L), dy=2.4),
               {'t': 'path', 'pts': [(x + L, 0, 0), (x + L, 0, 20), (x + L, 20, 20)], 'col': RED, 'w': 0.3}]   # řez: přední hrana + horní plocha
        x += L + 3
    if note:
        ov.append({'t': 'text', 'pts': [(500, 10, 60)], 'text': note, 'size': 1.15, 'col': '#56606e', 'anchor': 'end'})
    return render(sol, az=200, el=35, max_w=W2, max_h=H2, pad=8, overlays=ov, extra_pts=[(0, -60, 0), (540, 60, 60), (0, -28, -45), (160, -28, -45)])
fig_4 = _lath3d(240, 'B', '')
fig_5 = _lath3d(160, 'C', '')
# krok 10: kulatina ø20 – řezy po 1 cm, první kotouček má díru
_rod = [cyl((0, 0, 0), (1, 0, 0), 10, 260, 'wood2', n=24), cyl((260.05, 0, 0), (1, 0, 0), 4, 0.3, 'dark', n=16)]
_discs = [cyl((60 + i * 34, 0, -70), (1, 0, 0), 10, 10, 'wood2', n=24) for i in range(5)] + [cyl((206.05, 0, -70), (1, 0, 0), 4, 0.3, 'dark', n=16)]   # H (s dírou) je nejblíž vyvrtanému konci
fig4a = render(_rod + _discs, az=160, el=22, max_w=W2, max_h=H2, pad=8,
               overlays=[{'t': 'ring3d', 'pts': [(260 - i * 11.5, 0, 0)], 'u': (0, 1, 0), 'v': (0, 0, 1), 'R': 10.2, 'w': 0.5, 'col': RED, 'plain': True, 'front': True} for i in range(1, 8)] +
                        [{'t': 'dim', 'pts': [(248.5, 0, -17), (260, 0, -17)], 'text': '1 cm', 'col': BLUE, 'dy': 1.8},
                         {'t': 'text', 'pts': [(100, 0, 30)], 'text': 'kulatina ø20', 'size': 1.2, 'col': '#56606e'}, tag3((196, 0, -48), 'H')])

# krok 11: oba štíty D přiložené k sobě – červeně přesah, který se zabrousí
_d11 = D2(-12, -50, 160, 270, 9)
_GP11 = [(0, 205), (130, 205), (130, 65), (65, 0), (0, 65)]
_d11.poly([(x + 4, y - 8) for x, y in _GP11], '#F4B9B2', RED, 0.16)     # zadní štít o kousek přečnívá (červeně)
_d11.poly(_GP11, '#F4D7A6', INKC, 0.16)                                   # přední štít
_d11.text(65, 135, 'D', 2.2, '#c9a877', 800, halo=False)
_d11.text(65, -31, 'přečnívá', 1.3, RED, 800, halo=False)   # odsazeno od obrysu přečnívajícího štítu (ten začíná v y = -8)
fig11 = '<div class="row2">' + fig5b + '<div class="pinbox">' + _d11.svg() + '<small>štíty k&nbsp;sobě:<br>červené zabrus</small></div></div>'
# „šablonu sundej“ jako malé okénko „pak:“ u předchozího kroku
def _then(fig, inset, note): return '<div class="row2">' + fig + '<div class="pinbox">' + inset + '<small>%s</small></div></div>' % note
f_dA3x = _then(f_dA3, dentview(300, 220, mA, name='A', disp=11), 'pak šablonu sundej')
f_eyeEx = _then(rep2(f_eyeE), dentview(300, E_W, mE, disp=11), 'pak pásku z&nbsp;vrtáku i&nbsp;šablonu sundej')
f_tFx = _then(f_tF, dentview(300, F_W, mF, disp=11, small=True), 'pak šablonu sundej – kroužek = kolík')
f_dPx = _then(f_dP, tview(240, 110, mP, 'foil', disp=11, holes_done=set(mP)), 'pak šablonu sundej')
f_last4x = _then(f_last4, f_last4t, 'pak přelep páskou')

# ---------------------------------------------------------------- stránky
c = callout
gA = lambda: (T_A(4, 2.6), '1×', 'A'); gE = lambda: (T_E(4, 2.6), '1×', 'E'); gF = lambda: (T_F(4, 2.6), '1×', 'F')
P1(1, step(1, c([(T_A(3, 2.2), '1×', 'A'), (T_E(3, 2.2), '1×', 'E'), (T_F(3, 2.2), '1×', 'F'), (T_DB(), '2×', 'D')]), fig1 + '<ul class="check">' + chk + '</ul>',
           'Vybal desky z&nbsp;krabice. A, E a&nbsp;F jsou skoro stejně velké – polož je na sebe: nejširší je A, pak E, nejužší F. Pak podle obrázku napiš na každou desku tužkou její písmeno.'))
P2(1, step(2, '', f_cutD, 'Šablonu D vystřihni po tlusté čáře.', tpl=['D']),
      step(3, c([(T_DB(3, 3), '1×', 'D')]), rep2(fig_2), tpl=['D'], cap='Šablonu přilož přesně na hrany desky D a&nbsp;obkresli.'))
P2(1, step(4, c([(T_DB(3, 3), '1×', 'D')]), rep2(withtool(fig2, 'saw')), 'Rohy za čarou (na obrázku červeně) uřízni – řež těsně vedle čáry na straně odpadu, táta drží desku.', dad=True),
      step(5, c([(T_HR(), '1×', 'hranolek')]), withtool(fig_4, 'saw'), 'Vezmi jeden hranolek. Metrem odměř od konce 240&nbsp;mm, označ tužkou a&nbsp;v&nbsp;pokosnici uřízni. Druhou lištu odměř stejně od nového konce. Obě jsou lišty B – napiš na ně B.', dad=True))
P2(1, step(6, c([(T_HR(), '1×', 'hranolek')]), withtool(fig_5, 'saw'), 'Vezmi druhý hranolek. Metrem odměř od konce 160&nbsp;mm, označ tužkou a&nbsp;v&nbsp;pokosnici uřízni. Druhou lištu odměř stejně od nového konce. Obě jsou lišty C – napiš na ně C.', dad=True),
      step(7, '', f_tape7, 'Vrták ø8 polož na měrku, špičkou na černou čáru. Pásku nalep od červené čáry – 8&nbsp;mm od špičky.'))
P2(1, step(8, c([(T_ROD(), '1×', 'kulatina ø20')]), fig_7a, 'Kulatinu postav svisle na zem, táta ji drží. Do středu horního konce ťukni hřebíkem a&nbsp;kladívkem – vznikne důlek.', dad=True),
      step(9, c([(T_ROD(), '1×', 'kulatina ø20')]), fig_7, 'Táta drží kulatinu. Vrtej do důlku, dokud se páska nedotkne dřeva – <b>ne hlouběji</b>. Pak pásku z&nbsp;vrtáku sundej.', dad=True))
P1(1, step(10, c([(T_ROD(), '1×', 'kulatina ø20')]), rep2(withtool(fig4a, 'saw'), 30), 'V&nbsp;pokosnici uřízni kotouček 1&nbsp;cm – začni od navrtaného konce a&nbsp;řež vedle čáry na straně kulatiny. Další 1&nbsp;cm měř vždy od nového konce. První kotouček má díru – dej ho stranou, bude z&nbsp;něj kolík H. Zbytek kulatiny schovej.', dad=True))
P1(1, step(11, c([(T_A(2.6, 2), '1×', 'A'), (T_E(2.6, 2), '1×', 'E'), (T_F(2.6, 2), '1×', 'F'), (T_D(1.8, 2.2), '2×', 'D'), (T_B(2.6, 1.4), '2×', 'B'), (T_C(2, 1.4), '2×', 'C'), (T_G(1.6, 1.6), '30×', 'kotouček')]), sand + fig11, 'Oba štíty D přilož k&nbsp;sobě – musí být stejné. Když jeden přečnívá, zabrus ho hrubou houbičkou. Pak obrus desky, štíty a&nbsp;lišty – nejdřív hrubou, pak jemnou houbičkou. Ostré hrany lehce zabrus. Kotoučky jen otři o&nbsp;houbičku na stole. Pak písmena napiš znovu.'))

P2(2, step(12, c([gA()]), f_tA, 'Šablonu A vystřihni po tlusté čáře, přilož přesně na hrany a&nbsp;přilep páskou na dno A. Hřebík přilož na každou značku a&nbsp;lehce ťukni kladívkem – vznikne důlek asi 1&nbsp;mm hluboký.', tpl=['A']),
      step(13, c([gA(), (T_ODR(), '1×', 'odřezek')]), f_dA3x, 'Šablonu nech na dně. Všechny červené křížky vyvrtej ø4 – pod desku dej odřezek a&nbsp;posouvej ho pod každý křížek, ať nevrtáš do stolu. Pak šablonu sundej.', dad=True))
P2(2, step(14, c([gE()]), f_tE, 'Šablonu E vystřihni po tlusté čáře, přilož přesně na hrany a&nbsp;přilep páskou na střechu E. Hřebík přilož na každou značku a&nbsp;pořádně ťukni kladívkem – důlek asi 2&nbsp;mm, ať&nbsp;ho barva nezalije.', tpl=['E']),
      step(15, c([gE(), (T_ODR(), '1×', 'odřezek')]), f_dE, 'Šablonu nech na střeše. Všechny červené křížky vyvrtej ø4 – pod desku dej odřezek a&nbsp;posouvej ho pod každý křížek, ať nevrtáš do stolu.', dad=True))
P2(2, step(16, '', f_tape15, 'Vrták ø2 polož na měrku, špičkou na černou čáru. Pásku nalep od červené čáry – 27&nbsp;mm od špičky.'),
      step(17, c([gE()]), f_markE, 'Na obou úzkých koncích střechy E udělej tužkou bod 1,2&nbsp;cm od horní hrany, uprostřed tloušťky desky.'))
P1(2, step(18, c([gE()]), f_eyeEx, 'Střechu E postav na úzký konec, táta ji drží. Vrtej v&nbsp;bodě rovně dovnitř, dokud se páska nedotkne dřeva. Mezitím vrták 2–3× vytáhni a&nbsp;vyklep piliny. Po druhém konci pásku z&nbsp;vrtáku i&nbsp;šablonu E sundej.', dad=True))
P2(2, step(19, c([gF()]), f_tF19, 'Šablonu F vystřihni po tlusté čáře, přilož přesně na hrany a&nbsp;přilep páskou na víko F. Hřebík přilož na černou značku u&nbsp;každého pantu a&nbsp;na modrý křížek a&nbsp;pořádně ťukni kladívkem – důlek asi 2&nbsp;mm, ať&nbsp;ho barva nezalije.', tpl=['F']),
      step(20, c([gF()]), f_tF20, 'Šablonu nech na víku. Do všech 13 oranžových teček pořádně ťukni hřebíkem – důlek asi 2&nbsp;mm. Podle nich v&nbsp;kroku 30 přilepíš kotoučky. Pak šablonu sundej.'))

P1(3, step(21, c([(T_A(3, 2.2), '1×', 'A')]), f_tapeA,
           'Horní plochu dna (kde byla šablona) olep po okrajích páskou – zůstane bez barvy, bude na ní zrní.'))
P2(3, step(22, c([(T_A(3, 2.2), '1×', 'A'), (T_ODR(), '2×', 'odřezek'), (pcan('#758264'), '1×', 'zelená')]), f_pA,
           'Dno otoč páskou dolů a&nbsp;podlož dvěma odřezky. Zelenou&nbsp;natři spodek a&nbsp;hrany. Dvě tenké vrstvy, mezi nimi nech 2–4 hodiny schnout.'),
      step(23, c([(T_B(3, 1.4), '2×', 'B'), (T_C(2.2, 1.4), '2×', 'C'), (pcan('#758264'), '1×', 'zelená')]), f_pBC,
           'Zelenou natři lišty, spodní stranu nech holou – na ní bude lišta ležet na dně. Dvě tenké vrstvy, mezi nimi nech 2–4 hodiny schnout.'))
P2(3, step(24, c([(T_D(2.4, 3), '1×', 'D')]), f_tapeD,
           'Na jedné straně štítu olep okraje páskou. Tahle strana bude uvnitř u&nbsp;zrní – zůstane bez barvy.'),
      step(25, c([(T_D(2.4, 3), '2×', 'D'), (T_ODR(), '2×', 'odřezek'), (pcan('#E0B33E'), '1×', 'žlutá')]), f_pD,
           'Štíty polož páskou dolů na odřezky. Žlutou natři druhou stranu a&nbsp;hrany. Dvě tenké vrstvy, mezi nimi nech 2–4 hodiny schnout.'))
P1(3, step(26, c([(T_A(3, 2.2, GR), '1×', 'A'), (T_D(2.4, 3, YE), '2×', 'D')]), f_tapeoff, 'Až barva zaschne, sundej pásky ze štítů i&nbsp;dna.'))
P2(3, step(27, c([(T_E(3, 2.2), '1×', 'E'), (T_F(3, 2.2), '1×', 'F'), (T_ODR(), '2×', 'odřezek'), (pcan('#925948'), '1×', 'červená')]), painttool(fig_pr, 'důlky + hrany 2×<br>spodek 1×'),
           'Střechu E&nbsp;a&nbsp;víko F polož důlky dolů na odřezky a&nbsp;spodek natři červenou jednou. Po zaschnutí je otoč a&nbsp;natři stranu s&nbsp;důlky a&nbsp;hrany – dvě tenké vrstvy, mezi nimi nech 2–4 hodiny schnout.'),
      step(28, c([(T_G(1.8, 1.8), '30×', 'kotouček')]), fig_pg30w, 'Na stůl dej 3 pásky lepivou stranou nahoru, konce přichyť ke stolu kouskem pásky. Postav na ně kotoučky, ten s&nbsp;dírou postav dírou dolů.'))
P2(3, step(29, c([(T_G(1.8, 1.8), '30×', 'kotouček'), (pcan('#925948'), '1×', 'červená')]), painttool(fig_pg30),
           'Natři kotoučky červenou. Dvě tenké vrstvy, mezi nimi nech 2–4 hodiny schnout. Pak nech přes noc schnout a&nbsp;ráno je z&nbsp;pásky sundej.'),
      step(30, c([(T_F(4, 2.6, RD), '1×', 'F'), (T_G(2, 2, RD), '1×', 'G'), (icon('glue', 2.2), '1×', 'lepidlo')]), rep2(fig_sF, 13),
           'Víko F (to bez vyvrtaných dírek) leží hranou s&nbsp;důlky pantů od tebe, důlek pro kolík vlevo. Nenatřený spodek kotoučku G potři lepidlem, posaď ho středem na důlek z&nbsp;kroku 20 a&nbsp;přitlač. Důlky pantů a&nbsp;důlek pro kolík nech volné.'))
P2(3, step(31, c([(T_E(4, 2.6, RD), '1×', 'E'), (T_G(2, 2, RD), '1×', 'G'), (icon('glue', 2.2), '1×', 'lepidlo')]), rep2(fig_sE, 10),
           'Stejně na střechu E, na důlky z&nbsp;kroku 14 – 4 vyvrtané dírky nech prázdné, půjdou do nich vruty.'),
      step(32, c([(thumb([cyl((0, 0, 0), (0, 0, 1), 10, 10, RD, face_mat={1: 'wood'}), cyl((0, 0, 10.05), (0, 0, 1), 4, 0.3, 'dark', n=16)], 2, 2), '1×', 'kotouček s dírou'), (T_PEG(), '1×', 'dřívko ø8 × 60'), (icon('glue', 2.2), '1×', 'lepidlo')]), f_pinH,
           'Zbylých 6 kotoučků schovej (4 použiješ později, 2 jsou náhradní). Do kotoučku s&nbsp;dírou kápni lepidlo a&nbsp;zastrč dřívko. Máš kolík H. Vše nech aspoň 2 hodiny zaschnout.'))

P2(4, step(33, c([(T_A(4, 2.6, GR), '1×', 'A'), (T_B(4, 2, GR), '2×', 'B'), (T_C(3, 2, GR), '2×', 'C')]), fig_12,
           'Na kraje dna polož 4 lišty nenatřenou stranou dolů, přes dírky a&nbsp;zarovnané s&nbsp;hranou – 3&nbsp;cm od rohů. Přilep je páskou.'),
      step(34, '', f_dBC, 'Dno i&nbsp;s&nbsp;lištami opatrně otoč, táta drží. Do 10 dírek nejblíž okrajům předvrtej ø2 skrz dno a&nbsp;asi 1&nbsp;cm do lišt. Řada dírek o&nbsp;kousek dál (odtoky) a&nbsp;dírky pro štíty nech.', dad=True))
P2(4, step(35, c([SCR(SCR_LIST, 3.5, 6)]), f_scrB, 'Do 3 dírek nejblíž každé dlouhé hraně (celkem 6) zašroubuj vruty do lišt B. Přestaň, jakmile se hlava schová do dřeva.', dad=True),
      step(36, c([SCR(SCR_LIST, 3.5, 4)]), f_C, 'Stejně 4 vruty do lišt C – do 2 dírek nejblíž každé krátké hraně. Dírky o&nbsp;kus dál jsou pro štíty, ty nech prázdné. Přestaň, jakmile se hlava schová do dřeva.', dad=True))
P1(4, step(37, c([(T_A(4, 2.6, GR), '1×', 'A')]), f_flipA, 'Dno otoč zpátky a&nbsp;pásky sundej.'))

P2(5, step(38, c([(T_A(4, 2.6, GR), '1×', 'A')]), f_tplS,
           'Vystřihni šablonu S a&nbsp;polož ji na dno mezi lišty. Do středu všech 8 terčíků (kroužek s&nbsp;křížkem) ťukni hřebíkem a&nbsp;kladívkem, pak šablonu vyndej.', tpl=['S']),
      step(39, c([(T_D(2.6, 3.4, YE), '1×', 'D')]), fig_14,
           'Dno vysuň přes hranu stolu, ať jsou dírky u&nbsp;jednoho konce asi 3&nbsp;cm za hranou. Postav štít D rohy na značky, nenatřenou stranou dovnitř. Táta ho podrží.', dad=True))
P2(5, step(40, '', f_scGd, 'Táta jednou rukou drží štít, druhou tiskne dno ke stolu. Zespodu dírkami předvrtej ø2 skrz dno a&nbsp;asi 1,5&nbsp;cm do štítu (obrázek ukazuje dno zespodu).', dad=True),
      step(41, c([SCR(SCR_STIT, 3.5, 2)]), f_scG, 'Táta pořád drží štít a&nbsp;tiskne dno ke stolu. Zespodu zašroubuj 2 vruty do štítu. Přestaň, jakmile se hlava schová do dřeva.', dad=True))
P1(5, step(42, c([(T_D(2.6, 3.4, YE), '1×', 'D'), SCR(SCR_STIT, 3.5, 2)]), f_34, 'Totéž s&nbsp;druhým štítem: dno na stole pootoč a&nbsp;vysuň přes hranu druhým koncem (dírky asi 3&nbsp;cm za hranou), štít postav na značky nenatřenou stranou dovnitř, zespodu předvrtej ø2 skrz dno a&nbsp;asi 1,5&nbsp;cm do štítu a&nbsp;zašroubuj 2 vruty. Přestaň, jakmile se hlava schová do dřeva.', dad=True))
P2(5, step(43, c([(T_P(4, 2.6), '1×', 'P')]), f_tP, 'Šablonu P vystřihni po tlusté čáře, polož ji rohy přesně na rohy plexi a&nbsp;přilep páskou (ochrannou fólii na plexi nech). Do plexi hřebíkem neťukej – praskne!', tpl=['P']),
      step(44, c([(T_P(4, 2.6), '2×', 'P'), (T_ODR(), '1×', 'odřezek')]), f_dPx, 'Plexi se šablonou polož na odřezek a&nbsp;skrz šablonu vrtej ø4 přesně do křížků – pomalu, odřezek posouvej pod každý křížek. Táta tlačí plexi k&nbsp;odřezku. Šablonu přelep na druhé plexi a&nbsp;udělej totéž, pak ji sundej. Ochrannou fólii nech.', dad=True))
P2(5, step(45, c([(T_P(4, 2.6), '2×', 'P')]), f_sandP, 'Hrany obou plexi přejeď jemnou houbičkou, ať nejsou ostré. Ochrannou fólii nech.'),
      step(46, c([(T_P(4, 2.6), '2×', 'P')]), f_foil2, 'Z&nbsp;obou plexi strhni ochrannou fólii z&nbsp;obou stran – pod hlavami vrutů by zůstala. Plexi pak drž za hrany.'))
P2(5, step(47, c([(T_P(4, 2.6), '1×', 'P'), (T_G(1.8, 1.8, RD), '4×', 'G')]), f_P1d,
           'Krmítko posuň k&nbsp;hraně stolu, plexi stranou ven, ať vrtačka nenarazí do stolu. Plexi postav na 2 sloupky po 2 kotoučcích G (nelep je), konce zarovnej s&nbsp;vnějšími stranami štítů. Táta plexi drží, ty dírkami předvrtej ø2 asi 1&nbsp;cm do hran štítů. U&nbsp;spodních dírek překáží lišta: zadní konec vrtačky trochu zvedni, ať vrták míří mírně dolů.', dad=True),
      step(48, c([SCR(16, 3, 4, 'pan')]), f_P1s, 'Zašroubuj 4 vruty. Přestaň, jakmile se hlava dotkne plexi – jinak praskne.', dad=True))
P2(5, step(49, c([(T_P(4, 2.6), '1×', 'P'), (T_G(1.8, 1.8, RD), '4×', 'G')]), f_P2d, 'Otoč krmítko druhou stranou k&nbsp;sobě, zase k&nbsp;hraně stolu. Kotoučky vysuň zpod prvního plexi dovnitř a&nbsp;dej je pod druhé. Táta plexi drží, ty dírkami předvrtej ø2 asi 1&nbsp;cm do hran štítů – jako v&nbsp;kroku 47.', dad=True),
      step(50, c([SCR(16, 3, 4, 'pan')]), f_P2, 'Zašroubuj 4 vruty. Přestaň, jakmile se hlava dotkne plexi – jinak praskne.', dad=True))
P1(5, step(51, c([(T_G(1.8, 1.8, RD), '4×', 'G')]), f_spac, 'Kotoučky G zpod plexi vysuň dovnitř a&nbsp;vyndej horem. Schovej je – zakryjí vruty na střeše.'))

P2(6, step(52, c([(T_E(4, 2.6, RD), '1×', 'E'), (T_ODR(), '1×', 'dlouhý odřezek')]), f_E1,
           'Na jednu šikmou hranu štítů polož dlouhý odřezek (aspoň 26&nbsp;cm) horní hranou přesně ke špičce štítů (zastoupí víko) a&nbsp;přilep ho páskou z&nbsp;boku štítu. Střechu E polož kotoučky ven na druhou hranu a&nbsp;posuň nahoru, až navazuje rovně na odřezek – bez schůdku (malý obrázek). Vlevo i&nbsp;vpravo přečnívá 3&nbsp;cm – změř metrem. Dírky pro očka jsou nahoře. Táta ji drží.', dad=True),
      step(53, '', f_E3d, 'Táta střechu pořád drží. Dírkami ve střeše předvrtej ø2 skrz střechu a&nbsp;asi 1,5&nbsp;cm do štítů.', dad=True))
P2(6, step(54, c([SCR(SCR_STIT, 3.5, 4)]), f_E3, 'Táta střechu pořád drží. Dírkami ve střeše zašroubuj 4 vruty do štítů. Přestaň, jakmile se hlava schová do dřeva. Pak odřezek vyndej a&nbsp;pásku sundej.', dad=True),
      step(55, c([(T_F(4, 2.6, RD), '1×', 'F'), (icon('hinge', 2.4), '2×', 'pant')]), f_H1d,
           'Víko F polož na stůl, místo bez kotoučku vlevo nahoře. Každý pant přilož kloubem k&nbsp;horní hraně (váleček kloubu nahoru, jako na obrázku) a&nbsp;levým koncem k&nbsp;jeho důlku. Táta pant drží, ty jeho dírkami předvrtej ø2 asi 1&nbsp;cm do víka – ne hlouběji.', dad=True))
P1(6, step(56, c([SCR(16, 3, 4, 'pan')]), f_H1s, 'Přišroubuj panty – 2&nbsp;vruty do každého. Přestaň, jakmile hlava dosedne.', dad=True))
P2(6, step(57, c([(T_F(4, 2.6, RD), '1×', 'F')]), f_H2d, 'Krmítko otoč střechou E od sebe. Víko přilož k&nbsp;horní hraně střechy E, konce zarovnej s&nbsp;E a&nbsp;přitlač těsně – táta ho podrží. Dírkami v&nbsp;pantech předvrtej ø2 asi 1,5&nbsp;cm do střechy E.', dad=True),
      step(58, c([SCR(16, 3, 4, 'pan')]), f_H2s, 'Přišroubuj panty ke střeše E. Přestaň, jakmile hlava dosedne.', dad=True))
P2(6, step(59, '', f_try, 'Otoč krmítko střechou E k&nbsp;sobě. Víko se musí lehce otevřít a&nbsp;samo zavřít. Když drhne, táta povolí vruty pantů o&nbsp;čtvrt otáčky, víko posune a&nbsp;vruty zase dotáhne – jen dokud hlava nedosedne.', dad=True),
      step(60, '', f_tape49, 'Vrták ø8 polož na měrku, špičkou na černou čáru. Pásku nalep od červené čáry – 58&nbsp;mm od špičky.'))
P2(6, step(61, '', f_pinD, 'Otoč krmítko víkem k&nbsp;sobě a&nbsp;víko zavři. Táta přiloží vrták do důlku kolmo k&nbsp;víku a&nbsp;vrtá pořád kolmo k&nbsp;víku přes víko do štítu. Ty se dívej zepředu (od plexi) a&nbsp;hlídej, ať vrták nemíří doleva ani doprava – štít je tenký. Až se páska dotkne víka, táta přestane. Piliny z&nbsp;díry vyklepej a&nbsp;pásku z&nbsp;vrtáku sundej.', dad=True),
      step(62, c([(T_H(2, 3, RD), '1×', 'H')]), f_pinsand, 'Dřívko kolíku H obrus jemnou houbičkou, až v&nbsp;díře ve víku volně klouže. Pak ho celé začerni tužkou – tuha klouže jako mazivo, kolík pak nedrhne.'))
P2(6, step(63, c([(T_Hg(2, 3, RD), '1×', 'H')]), f_pin, 'Zastrč kolík H do díry ve víku – drží víko zavřené.'),
      step(64, c([(icon('eye', 2.6), '2×', 'očko')]), f_eyes, 'Otoč krmítko střechou E k&nbsp;sobě. Když je dírka zalitá barvou, nejdřív ji prošťouchni hřebíkem. Pak do dírek na úzkých koncích střechy zašroubuj očka. Přestaň, jakmile se závit celý schová do dřeva. Když se očko nechce točit, prostrč očkem šroubovák a&nbsp;otáčej jím jako klikou, táta přidrží střechu.', dad=True))
P1(6, step(65, c([(T_G(2, 2, RD), '4×', 'G'), (icon('glue', 2.2), '1×', 'lepidlo')]), f_last4x,
           'Nejdřív zkontroluj 4 vruty ve střeše E: když hlava trčí, dotáhni ji šroubovákem, až se schová do dřeva – jinak kotouček nedosedne. Pak na každý vrut přilep kotouček G (lepidlo na spodek). Přelep ho páskou, ať nesjede, a&nbsp;nech přes noc schnout. Ráno pásku sundej.', dad=True))

P1(7, step(66, c([(icon('seeds', 3), '1×', 'slunečnice')]), fig_32, 'Otoč krmítko víkem k&nbsp;sobě. Vytáhni kolík a&nbsp;víko zvedni dozadu, až se samo zastaví – zůstane stát otevřené. Dál ho netlač, vytrhl bys panty. Nasyp slunečnici asi po horní hranu plexi – zbytek schovej na doplňování. Zavři a&nbsp;zastrč kolík.', dad=True))

P1(7, '<div class="s-final" style="display:contents">' + step(67, c([(icon('string', 2.4), '2×', 'šňůra 1 m')]),
       '<div class="finalwrap">' + fig15 + '<div class="fbird">' + bird(1.0) + '</div></div>',
       'Do každého očka uvaž jednu šňůru dvojitým uzlem. Táta každou šňůru 2× omotá kolem větve a&nbsp;uváže – obě vedou rovně nahoru jako na obrázku, aby nepřekážely víku, a&nbsp;jsou stejně dlouhé, ať krmítko visí rovně. Ptačí bistro je otevřené!', extra='<div class="tips">' + tips_html + '</div>', dad=True) + '</div>')

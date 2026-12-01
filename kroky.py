# NOVÉ KROKY – jeden úkon = jeden krok, dva kroky na stránku (jako u stavebnice).
# Spouští se z build.py (exec), takže vidí všechny jeho funkce a hotové obrázky.

W2, H2 = 40, 31          # velikost 3D obrázku ve sloupci
PH = {1: (1, 'Řezání', 1, '2,5 h'), 2: (2, 'Šablony a vrtání', 2, '1 h'), 3: (3, 'Barvy a výstupky', 3, '2 dny + 2 dny schnutí'),
      4: (4, 'Dno', 4, '20 min'), 5: (5, 'Zásobník', 5, '1–1,5 h'), 6: (6, 'Střecha', 6, '1,5–2 h'), 7: (7, 'Ptačí menu', 7, '15 min')}
GR, YE, RD = 'green', 'yellow', 'red'     # od fáze 3 jsou díly natřené (vrtá se PŘED barvením, montuje PO něm)


def P2(ph, a, b):
    page('<div class="s-two">' + a + b + '</div>', *PH[ph])


def P1(ph, a):
    page('<div class="s-one">' + a + '</div>', *PH[ph])


T_HR = lambda w=6, h=2.4: thumb([box(0, 300, 0, 20, 0, 20)], w, h)
T_ROD = lambda w=6, h=2.4: thumb([cyl((0, 0, 0), (1, 0, 0), 10, 260, 'wood2')], w, h)
T_PEG = lambda w=1.4, h=3.2: thumb([cyl((0, 0, 0), (0, 0, 1), 4, 40, 'wood2')], w, h)
T_ODR = lambda w=2.6, h=2: thumb([box(0, 80, 0, 60, 0, 18, 'wood2')], w, h)   # odřezek desky
T_DB = lambda w=2.6, h=2.6: thumb([box(0, 130, 0, 205, 0, 18)], w, h)   # deska D před řezáním
SCR = lambda L, d, n, head='flat': (screw_svg(L, d, 0.55, head), '%d×' % n, ('%g × %d' % (d, L)).replace('.', ','))

# ---------------------------------------------------------------- obrázky nových kroků
# 2: šablona D na desce D
d = D2(-30, -30, 200, 270, 22); k = d.k
d.rect(0, 0, 130, 205, '#F4D7A6', INKC, 0.18); d.grain(0, 0, 130, 205, 14, '#E6C08A')
d.poly([(0, 205), (130, 205), (130, 65), (65, 0), (0, 65)], '#FFF8EC', INKC, 0.14, op=0.85)
d.line(0, 65, 65, 0, '#56606e', 0.12, (0.6, 0.4)); d.line(130, 65, 65, 0, '#56606e', 0.12, (0.6, 0.4))
d.text(65, 120, 'šablona D', 1.3, '#8a7a62', 700, halo=False)
fig_2 = '<div class="row2">' + d.svg() + icon('pencil', 5) + '</div>'


def lath_fig(L, name, start=0, note=''):
    d = D2(-20, -50, 1100 - start, 150, 38 * (1100 - start) / 1100 + 8); k = d.k
    d.rect(0, 0, 1020 - start, 34, '#FBEBD0', INKC, 0.15); d.grain(0, 0, 1020 - start, 34, 9, '#EDD3A6')
    d.text(1020 - start + 8, 22, '…', 2, '#8a7a62', 800, anchor='start', halo=False)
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
def tapebit(depth, disp=15):
    """Vrták ø8 s namotanou páskou jako hloubkovým dorazem (měřeno od plošky břitu)."""
    sh = 2.5                      # středící špička vrtáku do dřeva (od x=0 do x=sh)
    xt = sh + depth               # začátek pásky = depth mm od plošky břitu
    w_box = 66 if depth < 15 else 96
    x_end = w_box - 12
    d = D2(-8, -22, w_box, 48, disp); k = d.k
    # dřík vrtáku do dřeva: středící špička sh mm, pak plný ø8 dřík se šroubovicí
    d.poly([(0, 0), (sh, -1.3), (sh, -4), (x_end, -4), (x_end, 4), (sh, 4), (sh, 1.3)], '#D5D9DF', INKC, 0.16)
    for x in range(int(sh) + 2, x_end - 4, 6):
        d.line(x, -3.5, x + 3.5, 3.5, '#7d8590', 0.1)
    # páska od xt dál
    d.rect(xt, -5.5, 16, 11, '#EDCB6B', '#a8873a', 0.15, rx=1)
    d.text(xt + 8, -11, 'páska', 1.05, '#8a6d1f', 700, halo=False)
    if depth < 15:
        # úzká kóta od plošky břitu (sh) k pásce (xt): pomocné čáry a šipky zvenku
        d.line(sh, 4.5, sh, 14, BLUE, 0.07)
        d.line(xt, 6, xt, 14, BLUE, 0.07)
        d.line(sh - 6, 11.5, sh, 11.5, BLUE, 0.1)
        d.line(xt, 11.5, xt + 6, 11.5, BLUE, 0.1)
        d.line(sh, 11.5, xt, 11.5, BLUE, 0.1)
        t = 0.5 * k
        d.poly([(sh, 11.5), (sh - t, 11.5 - t * 0.4), (sh - t, 11.5 + t * 0.4)], BLUE, BLUE, 0.02)
        d.poly([(xt, 11.5), (xt + t, 11.5 - t * 0.4), (xt + t, 11.5 + t * 0.4)], BLUE, BLUE, 0.02)
        d.text((sh + xt) / 2, 19.5, '%d mm' % depth, 1.25, BLUE, 800)
    else:
        d.line(sh, 4.5, sh, 14, BLUE, 0.07)
        d.line(xt, 6, xt, 14, BLUE, 0.07)
        d.dim(sh, 12, xt, 12, '%d mm' % depth, off=0, col=BLUE, size=1.25)
    return d.svg()

# 7: díra do kotoučku
disc = render([box(-45, 45, -35, 35, -18, 0, 'wood2'), cyl((0, 0, 0), (0, 0, 1), 10, 120, 'wood2')], az=35, el=24, max_w=10, max_h=16, pad=6,
              overlays=[arrow((0, 0, 165), (0, 0, 122), RED), {'t': 'dot', 'pts': [(0, 0, 120)], 'col': BLUE, 'r': 0.6},
                        {'t': 'text', 'pts': [(45, 0, 0)], 'text': 'odřezek', 'size': 1.0, 'col': '#56606e', 'anchor': 'start', 'dx': 1}])
fig_7 = ('<div class="subasm"><span class="subn">H</span><div class="row2">' + disc + '<span class="zdrill" style="position:static">' + icon('drill', 5) + '<b>ø8</b></span></div>'
         + tapebit(6, 16) + '<small>kulatina svisle · táta drží · jen 6 mm</small></div>')
fig_8 = '<div class="subasm"><span class="subn">H</span>' + pinfig + '<small>kapka lepidla do díry</small></div>'
# 10: šablona A na dně – stejné značky jako na šabloně + legenda
d = D2(-20, -20, 340, 260, 30); k10 = d.k
d.rect(0, 0, 300, 220, '#FFF8EC', INKC, 0.18)
def xh(x, y, col, r):
    d.add('<g><circle cx="%g" cy="%g" r="%g" fill="#fff" stroke="%s" stroke-width="%.2f"/>'
          '<path d="M%g %g h%g M%g %g v%g" stroke="%s" stroke-width="%.2f"/></g>' % (x, y, r, col, 0.16 * k10, x - r - 3, y, 2 * r + 6, x, y - r - 3, 2 * r + 6, col, 0.1 * k10))
for x, y in [(60, 10), (150, 10), (240, 10), (60, 210), (150, 210), (240, 210), (10, 70), (10, 150), (290, 70), (290, 150)]: xh(x, y, '#C8102E', 4)
for x, y in DRAIN: xh(x, y, '#0B5CAD', 6)
for x in (39, 261):
    for y in (80, 140): xh(x, y, '#C8102E', 4)
for x, y in [(30, 45), (48, 45), (30, 175), (48, 175), (252, 45), (270, 45), (252, 175), (270, 175)]:
    d.poly([(x, y - 4.5), (x + 4.5, y + 4), (x - 4.5, y + 4)], INKC, INKC, 0.02)
for cx, cy, sx, sy in ((0, 0, 1, 1), (300, 0, -1, 1), (0, 220, 1, -1), (300, 220, -1, -1)):
    d.add('<path d="M%g %g h%g M%g %g v%g" stroke="%s" stroke-width="%.2f"/>' % (cx, cy, 22 * sx, cx, cy, 22 * sy, INKC, 0.35 * k10))
d.text(150, 110, 'šablona A', 1.6, '#b9ab95', 800, halo=False)
LG = [('#C8102E', 'červený křížek', 'vrták ø3'),
      ('#0B5CAD', 'modrý křížek', 'vrták ø8'),
      (None, 'trojúhelníček', 'roh štítu (krok 32)')]
leg10 = '<div class="leg10">' + ''.join(
    '<div><i style="%s"></i><span><b>%s</b>%s</span></div>' % (
        ('border:.25cqw solid %s;border-radius:50%%;background:#fff' % c) if c else 'width:0;height:0;border-left:.7cqw solid transparent;border-right:.7cqw solid transparent;border-bottom:1.2cqw solid #1d2430;background:none;border-radius:0',
        a, b) for c, a, b in LG) + '<div class="leg10n">Všechno propíchni špendlíkem skrz papír do dřeva.</div></div>'
fig_10 = '<div class="row2">' + d.svg() + leg10 + '</div>'

# 12–22: díl nad místem přistání (modrý průsvitný obrys) a šipka ze spodku dílu přesně do středu obrysu
def mark(x0, x1, y0, y1, z=18):
    return box(x0, x1, y0, y1, z, z + 0.5, 'mark')


R = rims(GR)
B, C = R[:2], R[2:]
UP = 60
# 12–13 bez svěrky: lišty leží na stole, otočené dno se na ně položí a šroubuje se shora
TBL = -20                                     # deska stolu = spodek lišt
Bt = [box(30, 270, 0, 20, TBL, 0), box(30, 270, 200, 220, TBL, 0)]
Ct = [box(0, 20, 30, 190, TBL, 0), box(280, 300, 30, 190, TBL, 0)]
flip = lambda dz=0: box(0, 300, 0, 220, dz, dz + 18, GR)
HB = [(x, y) for x in (60, 150, 240) for y in (10, 210)]          # díry ø3 pro lišty B
HC = [(x, y) for x in (10, 290) for y in (70, 150)]               # díry ø3 pro lišty C
HD = [(x, y) for x in (39, 261) for y in (80, 140)]               # díry ø3 pro štíty
def holes(pts, z, r=2.2):            # vyvrtané díry = tmavé kotoučky na ploše
    return [cyl((x, y, z), (0, 0, 1), r, 0.35, 'dark', n=14) for x, y in pts]
def heads(pts, z):                   # hlavy vrutů 3 × 30 (půlkulaté)
    return [cyl((x, y, z), (0, 0, 1), 3, 1.2, 'metal', n=16) for x, y in pts]
bA = lambda: [base(GR)] + drainsA()   # dno po vrtání: odtoky jsou vidět shora
UP12 = 88
_Bm = [box(30, 270, 0, 20, 0, 0.8, 'mark'), box(30, 270, 200, 220, 0, 0.8, 'mark')]
for _q in _Bm: _q.post = False
fig_12 = render([q.recolor(GR) for q in Bt] + _Bm + [flip(UP12)] + holes(HB + HC + HD, UP12 + 18) + holes(DRAIN, UP12 + 18, 4), az=35, el=22, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((270, 10, UP12 - 2), (270, 10, 2)), arrow((270, 210, UP12 - 2), (270, 210, 2)), arrow((30, 210, UP12 - 2), (30, 210, 2)),
                          tag3((150, 210, TBL + 28), 'B'),
                          {'t': 'text', 'pts': [(150, -25, UP12 + 22)], 'text': 'dno spodem nahoru', 'size': 1.25, 'col': '#56606e', 'dy': -1.5},
                          {'t': 'text', 'pts': [(285, 220, TBL + 10)], 'text': '3 cm', 'size': 1.15, 'col': BLUE},
                          {'t': 'text', 'pts': [(12, 220, TBL + 10)], 'text': '3 cm', 'size': 1.15, 'col': BLUE}])
fig_13 = render([q.recolor(GR) for q in Bt] + [flip(0)] + heads(HB, 18) + holes(HC + HD, 18) + holes(DRAIN, 18, 4) + [Ct[0].recolor(GR).moved((-60, 0, 0)), Ct[1].recolor(GR).moved((60, 0, 0))], az=35, el=32, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((-50, 110, -10), (8, 110, -10)), arrow((350, 110, -10), (292, 110, -10)), tag3((350, 60, 15), 'C')])
PINPT = Fpt(PIN_P[0], PIN_P[1])
SF = studs(RD, 'F')
_SE = studs(RD, 'E')
SE10 = [s for s in _SE if min(abs(s.c[0] - 39), abs(s.c[0] - 261)) > 15]
SE4 = [s for s in _SE if min(abs(s.c[0] - 39), abs(s.c[0] - 261)) <= 15]
EYE_HOLES = [cyl(add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (xs, 0, 0)), (sgn, 0, 0), 2.2, 0.45, 'dark', n=14) for xs, sgn in ((300, 1), (0, -1))]
RE = [roofE(RD)] + SE10 + EYE_HOLES
RF = [roofF(RD), cyl(add(PINPT, sc(nF, 0.05)), nF, 4, 0.35, 'dark', n=16), cyl(add(PINPT, sc(nF, -18.05)), sc(nF, -1), 4, 0.35, 'dark', n=16)] + SF
G = [gable(30, YE).recolor(YE, {1: 'wood'}), gable(252, YE).recolor(YE, {0: 'wood'})]   # nenatřená strana dovnitř
UPG = 90
fig_14 = render(bA() + holes(HD, 18) + R + [mark(30, 48, 45, 175), G[0].moved((0, 0, UPG))], az=35, el=30, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((39, 110, 18 + UPG - 1), (39, 110, 20)), tag3((48, 175, 18 + UPG + 150), 'D')])
fig_15 = render(bA() + holes([p for p in HD if p[0] > 150], 18) + R + [G[0], mark(252, 270, 45, 175), G[1].moved((0, 0, UPG))], az=35, el=30, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((261, 110, 18 + UPG - 1), (261, 110, 20)), tag3((270, 175, 18 + UPG + 150), 'D')])
# 16: plexi – 1) šablona + fixa, 2) vrtání s odřezkem pod plexi
d = D2(-14, -14, 268, 144, 19); k16 = d.k
d.rect(0, 0, 240, 116, '#CFEFFA', INKC, 0.15, op=0.9)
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
d.rect(0, 22, 240, 8, '#CFEFFA', INKC, 0.15, op=0.9)        # plexi
d.text(250, 42, 'odřezek', 1.15, '#8a7a62', 700, anchor='end', halo=False)
d.text(250, 15, 'plexi', 1.15, BLUE, 700, anchor='end', halo=False)
for x in (9, 231):
    d.line(x, -45, x, 18, BLUE, 0.3)
    d.poly([(x, 22), (x - 5, 12), (x + 5, 12)], BLUE, BLUE, 0.02)
d.text(120, -30, 'ø4 · pomalu', 1.4, '#C8102E', 800, halo=False)
p16b = d.svg()
fig_16 = ('<div class="zooms"><div class="zoomp col"><span class="subn">1</span>' + p16a + '<span class="figtool">' + icon('marker', 3.6) + '</span><small>Přilep šablonu, fixou udělej 4 tečky.</small></div>'
          '<div class="zoomp col"><span class="subn">2</span>' + p16b + '<span class="figtool">' + icon('drill', 3.6) + '</span><small>Plexi polož na odřezek a vrtej.</small></div></div>')

# 17–18: plexi – průsvitný obrys tam, kde plexi skončí (na hranách štítů)
PFR, PBK = plexi()
PLX_OUT = 70
spac = [cyl((x, 176.5, z), (0, 0, 1), 10, 10, RD) for x in (90, 210) for z in (18, 28)]
spac_b = [cyl((x, 43.5, z), (0, 0, 1), 10, 10, RD) for x in (90, 210) for z in (18, 28)]
sol = bA() + R + G + spac + [box(30, 270, 175, 175.6, 34, 150, 'mark'), PFR.moved((0, PLX_OUT, 0))]
for x in (39, 261):
    for z in (49, 135):
        sol += [q.moved((0, PLX_OUT + 34, 0)) for q in screw((x, 178, z), (0, 1, 0), 16, 3.6)]
fig_17 = render(sol, az=35, el=24, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((150, 175 + PLX_OUT - 1, 92), (150, 177, 92)), tag3((40, 178 + PLX_OUT, 172), 'P', BLUE), tag3((210, 189, 50), 'G')])
sol = bA() + R + G + [PFR, box(30, 270, 44.4, 45, 34, 150, 'mark'), PBK.moved((0, -PLX_OUT, 0))]
for x in (39, 261):
    for z in (49, 135):
        sol += [q.moved((0, -PLX_OUT - 34, 0)) for q in screw((x, 42, z), (0, -1, 0), 16, 3.6)]
fig_18 = render(sol, az=145, el=24, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((150, 45 - PLX_OUT + 1, 92), (150, 43, 92)), tag3((260, 42 - PLX_OUT, 172), 'P', BLUE)])
# 19: kotoučky G ven zpod předního plexi
spac_out = [q.moved((0, 65, 0)) for q in spac_b]
fig_19 = render(bA() + R + G + plexi() + spac_out, az=35, el=24, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((90, 200, 34), (90, 252, 34)), arrow((210, 200, 34), (210, 252, 34)), tag3((210, 259, 60), 'G')])

# 20: střecha E – obrysy na šikmých hranách štítů, kam E dosedne
UPE = 75
slope_marks = [para((x0, 110, 223), (18, 0, 0), sc(uE, 92), sc(nE, 0.5), 'mark') for x0 in GABLE_X]
E_under = lambda x, d: Ept(x, d, -18)          # bod na spodní ploše E
fig_20 = render(bA() + R + G + plexi() + slope_marks + [q.moved(sc(nE, UPE)) for q in RE] +
                [q.moved(sc(nE, UPE + 40)) for x in (39, 261) for dd in E_SCREW_D for q in screw(Ept(x, dd, -40), nE, 40, 4)],
                az=145, el=28, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow(add(E_under(x, 70), sc(nE, UPE - 1)), add(E_under(x, 70), sc(nE, 1))) for x in (39, 261)] +
                         [tag3(add(Ept(20, 120), sc(nE, UPE + 10)), 'E')])
# 22: panty – průsvitné obrysy na víku a hraně E
# 23: panty – 1) na víko ležící na stole, 2) víko s panty pod hranu E
def flat_hinge(x0, z=18, up=0):
    out = [box(x0, x0 + HINGE_L, 0, HINGE_LEAF, z + up, z + up + 1, 'metal'),
           box(x0, x0 + HINGE_L, -HINGE_LEAF, 0, z + up, z + up + 1, 'metal'),
           cyl((x0, 0, z + up + 2.85), (1, 0, 0), 1.8, HINGE_L, 'metal', n=12)]
    for q in out: q.post = True
    return out
F_flat = box(0, 300, 0, 140, 0, 18, RD)
p23a = render([F_flat] + [box(hx, hx + HINGE_L, 0, HINGE_LEAF, 18, 18.5, 'mark') for hx in HINGE_X] +
              [q for hx in HINGE_X for q in flat_hinge(hx, up=30)], az=200, el=42, max_w=20, max_h=26, pad=6,
              overlays=[arrow((hx + 20, 6, 46), (hx + 20, 6, 20)) for hx in HINGE_X] + [tag3((150, 70, 18), 'F')])
lid_unit = RF + hinges()
OUTF = 45
p23b = render(bA() + R + G + plexi() + RE + [para(add(AX, X(hx)), (HINGE_L, 0, 0), sc(nE, 12.5), sc(nF, 0.6), 'mark') for hx in HINGE_X] +
              [q.moved(sc(uF, -0) if False else sc(nF, OUTF)) for q in lid_unit], az=35, el=28, max_w=20, max_h=26, pad=6,
              overlays=[arrow(add(Fpt(hx + 20, 2), sc(nF, OUTF - 2)), add(Fpt(hx + 20, 2), sc(nF, 2))) for hx in HINGE_X])
fig_hinge = ('<div class="zooms"><div class="zoomp col"><span class="subn">1</span>' + p23a + '<small>Panty polož na značky na víku<br>a přišroubuj – víko leží na stole.</small></div>'
          '<div class="zoomp col"><span class="subn">2</span>' + p23b + '<small>Víko přilož pod hranu E, táta podrží,<br>druhou půlku pantů přišroubuj do hrany E.</small></div></div>')
hinge_marks = [q.recolor('mark') for q in hinges() if len(q.verts) == 8]
UPH = 34
fig_22 = render(bA() + R + G + plexi() + RE + RF + hinge_marks + [q for q in hinges(off=UPH)], az=35, el=28, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow(add(Fpt(hx + 20, 0), sc(nF, UPH - 1)), add(Fpt(hx + 20, 0), sc(nF, 2))) for hx in HINGE_X] +
                         [tag3(add(Fpt(150, 60), sc(nF, 6)), 'F')])
lidopen = render(bA() + R + G + plexi() + RE + hinges() + [q.rotx(AX[1], AX[2], 1.75) for q in RF], az=35, el=28, max_w=26, max_h=26, pad=8,
                 overlays=[{'t': 'curvearrow', 'pts': [add(Fpt(150, 115), sc(nF, 20)), add(Fpt(150, 40), sc(nF, 150)), add(AX, add((150, 0, 0), sc(nF, 120)))], 'col': RED}])
fig_23 = '<div class="try big"><div class="try-h">Vyzkoušej!</div>' + lidopen + '</div>'
# 24–25: kolík – oba obrázky ze stejného pohledu z boku, ať je vidět šikmé víko a směr do díry
SIDE = dict(az=78, el=14, max_w=W2, max_h=H2, pad=10)
base24 = bA() + R + G + plexi() + RE + RF + hinges()
fig_24 = ('<div class="zoomp">' + render(base24, overlays=[arrow(add(PINPT, sc(nF, 70)), add(PINPT, sc(nF, 5)))],
                         extra_pts=[add(PINPT, sc(nF, 80))], **SIDE), 'ø8')
fig_25 = render(base24 + [q.moved(sc(nF, 55)) for q in pin(m=RD, shaft=True)],
                overlays=[arrow(add(PINPT, sc(nF, 46)), add(PINPT, sc(nF, 4))), tag3(add(add(PINPT, sc(nF, 75)), (0, 0, 0)), 'H')], **SIDE)
# 27: očka kolmo do rovné plochy střechy E, kousek pod hřebenem (značky ze šablony E)
# očka vodorovně do boku střechy E (do čela desky), 10 mm pod horní hranou, uprostřed tloušťky
eyes27, ov27 = [], []
for xs, sgn in ((300, 1), (0, -1)):
    p = add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (xs, 0, 0))
    eyes27.append(cyl(add(p, (sgn * 26, 0, 0)), (sgn, 0, 0), 1.6, 14, 'metal', n=10))
    ov27 += [arrow(add(p, (sgn * 24, 0, 0)), add(p, (sgn * 7, 0, 0))), {'t': 'ring', 'pts': [add(p, (sgn * 48, 0, 0))], 'r': 0.85},
             {'t': 'dot', 'pts': [p], 'col': '#1d2430', 'r': 0.7}]
SCRE = [q for x in (39, 261) for dd in E_SCREW_D for q in [cyl(Ept(x, dd, 0.02), nE, 4, 0.4, 'metal', n=18)] + [c.moved(sc(nE, 0.4)) for c in screw(Ept(x, dd, -40), nE, 40, 4)[3:]]]
EYES_IN, RINGS_IN = [], []
for xs, sgn in ((300, 1), (0, -1)):
    p = add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (xs, 0, 0))
    EYES_IN.append(cyl(p, (sgn, 0, 0), 1.4, 6, 'metal', n=10))
    RINGS_IN.append({'t': 'ring', 'pts': [add(p, (sgn * 13, 0, 0))], 'r': 0.85})
fig_eyes = render(bA() + R + G + plexi() + RE + RF + hinges() + pin(m=RD) + eyes27 + SCRE, az=145, el=24,
                  max_w=W2, max_h=H2, pad=8, overlays=ov27)

UP4 = 50
SCRE_FULL = [q for x in (39, 261) for dd in E_SCREW_D for q in screw(Ept(x, dd, -40), nE, 40, 4)]
# zašroubované vruty: vidět je jen zápustná hlava v rovině střechy (dřík je schovaný ve dřevě)
fig_last4 = render(bA() + R + G + plexi() + RE + RF + hinges() + pin(m=RD) + eyes27 + SCRE + [q.moved(sc(nE, UP4)) for q in SE4],
                   az=128, el=24, max_w=W2, max_h=H2, pad=8,
                   overlays=RINGS_IN + [arrow(add(Ept(x, d, 8), sc(nE, UP4 - 2)), add(Ept(x, d, 8), sc(nE, 2))) for x in (39, 261) for d in E_SCREW_D])

# 14–15: výstupky na holá prkna (dřevo na dřevo drží nejlíp), jeden ukázkový přilétá shora
LIFT = 45
def flatboard(L, pts, hole_pts, rr, m=RD):
    # natřená deska, všechna místa pro výstupky modře (kam dopadnou), jeden výstupek přilétá shora na své modré místo
    out = [box(0, 300, 0, L, 0, 18, m)] + [cyl((x, y, 0), (0, 0, 1), rr, 0.35, 'dark', n=16).moved((0, 0, 18)) for x, y in hole_pts]
    out += [cyl((x, y, 18), (0, 0, 1), 10, 0.5, 'mark', n=24) for x, y in pts]
    x, y = pts[len(pts) // 2]
    s = cyl((x, y, 18 + LIFT), (0, 0, 1), 10, 8, m)
    out.append(s)
    return out
PIN_F = PIN_P   # při az=35 leží x=261 vlevo u horní hrany (y=0), přesně shodně se Šablonou F i krokem 48
ptsF = [(x, d) for d in STUD_D for x in STUD_X if (x, d) != PIN_F]
fig_sF = render(flatboard(140, ptsF, [PIN_F], 4), az=35, el=40, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow(ptsF[len(ptsF) // 2] + (18 + LIFT - 2,), ptsF[len(ptsF) // 2] + (20,)), tag3((150, 140, 30), 'F')])
ptsE = [(x, d + 18) for d in STUD_D for x in STUD_X[1:-1]]
fig_sE = render(flatboard(158, ptsE, [(x, d) for x in (39, 261) for d in E_SCREW_D], 2.2) + [cyl((xs, EYE_D, 9), (sg, 0, 0), 2.2, 0.45, 'dark', n=14) for xs, sg in ((300.05, 1), (-0.05, -1))], az=35, el=40, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow(ptsE[len(ptsE) // 2] + (18 + LIFT - 2,), ptsE[len(ptsE) // 2] + (20,)), tag3((150, 158, 30), 'E')])

# 10–12: barvy – každý díl se natře dřív, než se cokoli smontuje (panty a plexi zůstanou čisté)
def pcan(col): return icon('paint', 2.6).replace('#DA291C', col)
fig_pg = render([base(GR)] + drainsA() + holes(HB + HC + HD, 18) + [box(20, 260, -70, -50, 0, 20, GR), box(20, 260, -110, -90, 0, 20, GR),
                 box(-60, -40, 20, 180, 0, 20, GR), box(-100, -80, 20, 180, 0, 20, GR)], az=35, el=32, max_w=W2, max_h=H2, pad=8,
                overlays=[{'t': 'text', 'pts': [(150, 110, 18)], 'text': 'nahoře bez barvy', 'size': 1.25, 'col': '#56606e'},
                          tag3((150, 0, 30), 'A'), tag3((20, -100, 30), 'B'), tag3((-90, 180, 30), 'C')])
fig_py = render([gable(0, YE).recolor(YE, {0: 'wood'}), gable(70, YE).recolor(YE, {0: 'wood'})], az=35, el=20, max_w=W2, max_h=H2, pad=8,
                overlays=[tag3((88, 175, 200), 'D')])
fig_pr = render([box(0, 300, 0, 158, 0, 18, RD), box(0, 300, 190, 330, 0, 18, RD)] + holes([(x, d) for x in (39, 261) for d in E_SCREW_D], 18) + [cyl((xs, EYE_D, 9), (sg, 0, 0), 2.2, 0.45, 'dark', n=14) for xs, sg in ((300.05, 1), (-0.05, -1))] +
                [cyl((PIN_F[0], 190 + PIN_F[1], 18), (0, 0, 1), 4, 0.35, 'dark')], az=35, el=36, max_w=W2, max_h=H2, pad=8,
                overlays=[tag3((150, 79, 30), 'E'), tag3((150, 260, 30), 'F')])
# 30 kotoučků stojí v jedné řadě na 3 pruzích 48mm pásky lepivou stranou nahoru – drží a spodek zůstane bez barvy (tím se pak lepí)
tapes = [box(0, 276, s * 62, s * 62 + 48, 0, 0.6, 'tape') for s in range(3)]
discs = [cyl((18 + 27 * c, s * 62 + 24, 0.6), (0, 0, 1), 10, 8, RD) for s in range(3) for c in range(10)]
fig_pg30 = render(tapes + discs,
                  az=35, el=40, max_w=W2, max_h=H2, pad=8,
                  overlays=[tag3((18, 24, 30), 'G'), {'t': 'text', 'pts': [(138, 222, 0)], 'text': '3 pruhy pásky lepivou stranou nahoru', 'size': 1.05, 'col': '#56606e', 'dy': 3}],
                  extra_pts=[(-15, 212, 0), (290, 212, 0)])
sw3 = [('#4E6E58', 'šalvějová zelená', 'dno A + lišty B, C'), ('#E6C27A', 'písková', 'štíty D'), ('#B84A39', 'cihlová', 'střecha, víko, kotoučky')]
legend3 = '<div class="legend">%s<div class="sw no"><i></i><span><b>Nebarvi</b> horní plochu dna a&nbsp;vnitřní stranu štítů – tam je zrní</span></div></div>' % ''.join(
    '<div class="sw"><i style="background:%s"></i><span><b>%s</b> %s</span></div>' % q for q in sw3)
# 32: nasypat zrní
openf = [roofF('red').rotx(AX[1], AX[2], 1.75)] + [q.rotx(AX[1], AX[2], 1.75) for q in studs('red', 'F')]
fig_32 = render(bA() + R + G + plexi() + plexi_screws() + [roofE('red')] + hinges() + studs('red', 'E') + openf + seeds(),
                az=35, el=30, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((150, 140, 300), (150, 120, 190))])

# piktogram nástroje přímo v obrázku (pila u řezání, vrtačka u vrtání)
def withtool(fig, ic, label='', side='right'):
    return ('<div class="figwrap">' + fig + '<span class="figtool %s">' % side + '' + icon(ic, 5) +
            (('<b>%s</b>' % label) if label else '') + '</span></div>')


# ---------------------------------------------------------------- nářadí ke každému kroku
TL = {'metr': ('tape', 'metr'), 'tuzka': ('pencil', 'tužka'), 'pila': ('saw', 'pila'), 'pokos': ('mitre', 'pokosnice'),
      'nuzky': ('scissors', 'nůžky'), 'paska': ('mask', 'páska'), 'spendlik': ('nail', 'hřebík'), 'fixa': ('marker', 'fixa'),
      'sroub': ('driver', 'šroubovák'), 'stetec': ('brush', 'štětec'), 'houb': ('sponge', 'houbička'),
      'v2': ('drill', 'vrták ø2'), 'v3': ('drill', 'vrták ø3'), 'v4': ('drill', 'vrták ø4'), 'v8': ('drill', 'vrták ø8'), 'v38': ('drill', 'vrták ø3 + ø8')}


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
MK = {'r': ('#C8102E', 4, 'ø3'), 'b': ('#0B5CAD', 6, 'ø8'), 'g': ('#1E8A3A', 5, 'ø4')}
def tview(Wd, Ht, marks, surf='paper', hi=None, disp=28, top=None, holes_done=()):
    d = D2(-16, -18 if top else -14, Wd + 32, Ht + (36 if top else 30), disp); kk = d.k
    if surf == 'plexi':
        d.rect(0, 0, Wd, Ht, '#CFEFFA', INKC, 0.15, op=0.9)
    elif surf == 'paperplexi':
        d.rect(0, 0, Wd, Ht, '#CFEFFA', INKC, 0.15, op=0.9); d.rect(0, 0, Wd, Ht, '#FFF8EC', INKC, 0.1, op=0.6)
    elif surf == 'paper':
        d.rect(0, 0, Wd, Ht, '#FFF8EC', INKC, 0.18)
    else:
        d.rect(0, 0, Wd, Ht, '#F4D7A6', INKC, 0.18); d.grain(0, 0, Wd, Ht, 14, '#E6C08A')
    if surf in ('paper', 'paperplexi'):
        for cx, cy, sx, sy in ((0, 0, 1, 1), (Wd, 0, -1, 1), (0, Ht, 1, -1), (Wd, Ht, -1, -1)):
            d.add('<path d="M%g %g h%g M%g %g v%g" stroke="%s" stroke-width="%.2f"/>' % (cx, cy, 16 * sx, cx, cy, 16 * sy, INKC, 0.32 * kk))
    if top: d.text(Wd / 2, -9, top, 1.05, '#56606e', 600, halo=False)
    for kind, x, y in marks:
        op = 1 if (hi is None or kind in hi) else 0.3
        g = '<g opacity="%g">' % op
        if kind in MK:
            col, r, _ = MK[kind]
            if (kind, x, y) in holes_done:
                d.add(g + '<circle cx="%g" cy="%g" r="%g" fill="#3b4250"/></g>' % (x, y, {'r': 1.6, 'b': 4, 'g': 2}[kind])); continue
            d.add(g + '<circle cx="%g" cy="%g" r="%g" fill="#fff" stroke="%s" stroke-width="%.2f"/>'
                  '<path d="M%g %g h%g M%g %g v%g" stroke="%s" stroke-width="%.2f"/>' % (x, y, r, col, 0.16 * kk, x - r - 2.5, y, 2 * r + 5, x, y - r - 2.5, 2 * r + 5, col, 0.1 * kk)
                  + ('<circle cx="%g" cy="%g" r="%g" fill="%s"/>' % (x, y, 0.22 * kk, INKC) if surf not in ('paper', 'paperplexi') else '') + '</g>')
        elif kind == 'stud':
            d.add(g + '<circle cx="%g" cy="%g" r="10" fill="none" stroke="#E07B00" stroke-width="%.2f" stroke-dasharray="%.2f %.2f"/>'
                  '<circle cx="%g" cy="%g" r="%.2f" fill="#E07B00"/></g>' % (x, y, 0.12 * kk, 0.5 * kk, 0.35 * kk, x, y, 0.22 * kk))
        elif kind == 'tri':
            d.add(g + '<path d="M%g %g L%g %g L%g %g Z" fill="%s"/></g>' % (x, y - 4.5, x + 4.5, y + 4, x - 4.5, y + 4, INKC))
        elif kind == 'hinge':
            d.add(g + '<rect x="%g" y="%g" width="%g" height="%g" fill="#e9edf2" stroke="#5d6877" stroke-width="%.2f"/>'
                  '<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#C8102E" stroke-width="%.2f"/>'
                  '<circle cx="%g" cy="%g" r="%.2f" fill="#C8102E"/></g>' % (x, y, HINGE_L, HINGE_LEAF, 0.1 * kk, x, y, x, y + HINGE_LEAF, 0.25 * kk, x, y + HINGE_LEAF / 2, 0.3 * kk))
    return d.svg()

def _leg_xh(col):
    return ('<svg viewBox="0 0 24 24" style="width:1.6cqw;height:1.6cqw;flex:none">'
            '<circle cx="12" cy="12" r="7" fill="#fff" stroke="%s" stroke-width="2.2"/>'
            '<path d="M2 12h20M12 2v20" stroke="%s" stroke-width="1.5"/></svg>' % (col, col))
LEGT = {'r': (_leg_xh('#C8102E'), 'červený křížek', 'vrták ø4'),
        'b': (_leg_xh('#0B5CAD'), 'modrý křížek', 'vrták ø8'),
        'g': (_leg_xh('#1E8A3A'), 'zelený křížek', 'vrták ø4 – skrz šablonu'),
        'tri': ('<svg viewBox="0 0 24 24" style="width:1.6cqw;height:1.6cqw;flex:none"><path d="M12 4L20 19H4Z" fill="#1d2430"/></svg>', 'trojúhelníček', 'roh štítu (krok 32)'),
        'studE': ('<svg viewBox="0 0 24 24" style="width:1.6cqw;height:1.6cqw;flex:none"><circle cx="12" cy="12" r="9" fill="#fff" stroke="#E07B00" stroke-width="2" stroke-dasharray="3.2 2.2"/><circle cx="12" cy="12" r="2.2" fill="#E07B00"/></svg>', 'oranžové kolečko', 'kotouček G (krok 26)'),
        'studF': ('<svg viewBox="0 0 24 24" style="width:1.6cqw;height:1.6cqw;flex:none"><circle cx="12" cy="12" r="9" fill="#fff" stroke="#E07B00" stroke-width="2" stroke-dasharray="3.2 2.2"/><circle cx="12" cy="12" r="2.2" fill="#E07B00"/></svg>', 'oranžové kolečko', 'kotouček G (krok 25)'),
        'hinge': ('<svg viewBox="0 0 24 24" style="width:1.6cqw;height:1.6cqw;flex:none"><rect x="3" y="6" width="18" height="12" fill="#e9edf2" stroke="#5d6877" stroke-width="1.6"/><line x1="3" y1="6" x2="3" y2="18" stroke="#C8102E" stroke-width="2.6"/><circle cx="3" cy="12" r="2.4" fill="#C8102E"/></svg>', 'šedý obdélník', 'pant – propíchni levou červenou značku')}
def legx(kinds, note='Všechno propíchni hřebíkem skrz papír do dřeva.'):
    return '<div class="leg10">' + ''.join('<div>%s<span><b>%s</b>%s</span></div>' % LEGT[q] for q in kinds) + (
        '<div class="leg10n">%s</div>' % note if note else '') + '</div>'

mA = [('r', x, y) for x, y in HB + HC + HD] + [('b', x, y) for x, y in DRAIN]
mE = [('stud', x, d + 18) for x in STUD_X for d in STUD_D] + [('r', x, d) for x in (39, 261) for d in E_SCREW_D]
mF = [('hinge', hx, 0) for hx in HINGE_X] + [('stud', 300 - x, d) for x in STUD_X for d in STUD_D if (x, d) != PIN_P] + [('b', 300 - PIN_P[0], PIN_P[1])]
mP = [('g', x, y) for x in (9, 231) for y in (15, 95)]
def drillfig(svg, dia, col='#7B3FB5'):   # vrtačka vedle obrázku; průměr v barvě křížku na šabloně
    return '<div class="row2">' + svg + '<span class="zdrill" style="position:static">' + icon('drill', 5) + '<b style="color:%s">%s</b></span></div>' % (col, dia)
f_tA = '<div class="row2">' + tview(300, 220, mA) + legx(['r', 'b']) + '</div>'
f_dA3 = drillfig(tview(300, 220, mA, 'paper', hi={'r'}), 'ø4', MK['r'][0])
f_dA8 = drillfig(tview(300, 220, mA, 'paper', hi={'b'}, holes_done={q for q in mA if q[0] == 'r'}), 'ø8', MK['b'][0])
f_tE = '<div class="row2">' + tview(300, 158, mE, top='horní hrana (ke špičce)') + legx(['r', 'studE']) + '</div>'
f_dE = drillfig(tview(300, 158, mE, 'paper', hi={'r'}, top='horní hrana'), 'ø4', MK['r'][0])
f_tF = '<div class="row2">' + tview(300, 140, mF, top='horní hrana (u pantů)') + legx(['b', 'studF', 'hinge']) + '</div>'
f_dF = drillfig(tview(300, 140, mF, 'paper', hi={'b'}, top='horní hrana'), 'ø8', MK['b'][0])
f_tP = '<div class="row2">' + tview(240, 110, mP, 'paperplexi', disp=24) + legx(['g'], 'Šablonu nech na plexi – vrtá se skrz ni.') + '</div>'
f_dP = drillfig(tview(240, 110, mP, 'plexi', disp=26), 'ø4<br>pomalu', MK['g'][0])
# šablonu D vystřihnout
d = D2(-30, -30, 200, 270, 22)
d.rect(-14, -10, 158, 232, '#fff', '#c9ced6', 0.12)
d.poly([(0, 205), (130, 205), (130, 65), (65, 0), (0, 65)], '#FFF8EC', INKC, 0.3)
d.text(65, 125, 'D', 3, '#e7dccb', 800, halo=False)
f_cutD = '<div class="row2">' + d.svg() + icon('scissors', 5) + '</div>'
# důlky pro očka na bocích E (deska leží na stole)
EB = box(0, 300, 0, 158, 0, 18)
f_eyeE = render([EB, box(0, 300, 0, 158, 18, 18.3, 'paper')] + [cyl((x, d, 18.3), (0, 0, 1), 2.2, 0.3, 'dark', n=14) for x in (39, 261) for d in E_SCREW_D], az=62, el=26, max_w=W2, max_h=H2, pad=10,
                overlays=[{'t': 'dot', 'pts': [(300, 15, 9)], 'col': '#5d6877', 'r': 0.75}, arrow((360, 15, 9), (302, 15, 9), RED),
                          {'t': 'text', 'pts': [(300, 15, 60)], 'text': '1,5 cm od horní hrany', 'size': 1.2, 'col': '#56606e', 'dx': 3},
                          {'t': 'text', 'pts': [(150, 79, 18)], 'text': 'E', 'size': 2, 'col': INKC},
                          {'t': 'text', 'pts': [(150, 0, 18)], 'text': 'horní hrana', 'size': 1.1, 'col': '#56606e', 'dy': -1.2}],
                extra_pts=[(380, 15, 40)])
f_eyeE = drillfig(f_eyeE, 'ø2')
# lišty: šrouby nad dírami
def vscrews(pts, z0, L=30):
    out, ov = [], []
    for x, y in pts:
        out += screw((x, y, z0 + 14), (0, 0, 1), L, 3.2)
        ov.append(arrow((x, y, z0 + 12), (x, y, z0 + 1)))
    return out, ov
s25, o25 = vscrews(HB, 18)
f_scrB = render([q.recolor(GR) for q in Bt] + [flip(0)] + holes(HB + HC + HD, 18) + holes(DRAIN, 18, 4) + s25, az=35, el=32, max_w=W2, max_h=H2, pad=8, overlays=o25)
s26, o26 = vscrews(HC, 18, 35)
_Cm = [box(0, 20, 30, 190, 0, 0.8, 'mark'), box(280, 300, 30, 190, 0, 0.8, 'mark')]
for _q in _Cm: _q.post = False
f_C = render([q.recolor(GR) for q in Ct] + _Cm + [q.recolor(GR).moved((0, 0, UP12)) for q in Bt] + [flip(UP12)] + heads(HB, UP12 + 18) + holes(HC + HD, UP12 + 18) + holes(DRAIN, UP12 + 18, 4), az=35, el=22, max_w=54, max_h=37, pad=8,
             overlays=[arrow((290, 30, UP12 - 2), (290, 30, 2)), arrow((290, 190, UP12 - 2), (290, 190, 2)), arrow((10, 190, UP12 - 2), (10, 190, 2)),
                       tag3((290, 110, TBL + 28), 'C'),
                       {'t': 'text', 'pts': [(295, 195, TBL + 10)], 'text': '3 cm', 'size': 1.15, 'col': BLUE},
                       {'t': 'text', 'pts': [(295, 18, TBL + 10)], 'text': '3 cm', 'size': 1.15, 'col': BLUE}])
# štít: šroubování zespodu (dno přes hranu stolu)
def under(x, extra=(), ov=()):
    return render(bA() + R + [G[0]] + ([G[1]] if x > 150 else []) + [cyl((xx, yy, -0.05), (0, 0, -1), 2.2, 0.35, 'dark', n=14) for xx, yy in HD] + [cyl((xx, yy, -0.05), (0, 0, -1), 4, 0.35, 'dark', n=16) for xx, yy in DRAIN] +
                  [cyl((xx, yy, 0), (0, 0, -1), 3, 1.2, 'metal', n=16) for xx, yy in HB + HC] + list(extra),
                  az=35, el=-26, max_w=W2, max_h=H2, pad=10, overlays=list(ov))
f_drG = drillfig(under(39, ov=[arrow((39, y, -60), (39, y, -3), RED) for y in (80, 140)]), 'ø4')
sG = [q for y in (80, 140) for q in screw((39, y, -14), (0, 0, -1), 35, 3.6)]
f_scG = under(39, sG, [arrow((39, y, -50), (39, y, -16)) for y in (80, 140)])
# plexi: díry v plexi (vidět, než se zašroubuje) a hlavy vrutů potom
PZ = [(x, z) for x in (39, 261) for z in (53, 133)]
def plexi_holes(y, sgn): return [cyl((x, y + sgn * 0.05, z), (0, sgn, 0), 2, 0.35, 'dark', n=14) for x, z in PZ]
def plexi_heads(y, sgn): return [cyl((x, y, z), (0, sgn, 0), 3, 1.2, 'metal', n=16) for x, z in PZ]
PLXH = plexi_heads(178, 1) + plexi_heads(42, -1)
sol = [base(GR)] + drainsA() + R + G + spac + [box(30, 270, 175, 175.6, 38, 148, 'mark'), PFR.moved((0, PLX_OUT, 0))] + [q.moved((0, PLX_OUT, 0)) for q in plexi_holes(178, 1)]
for x, z in PZ: sol += [q.moved((0, PLX_OUT + 34, 0)) for q in screw((x, 178, z), (0, 1, 0), 16, 3.6)]
f_P1 = render(sol, az=35, el=24, max_w=W2, max_h=H2, pad=8,
              overlays=[arrow((150, 175 + PLX_OUT - 1, 93), (150, 177, 93)), tag3((40, 178 + PLX_OUT, 172), 'P', BLUE), tag3((210, 189, 50), 'G')])
_p2h = [q.moved((0, -PLX_OUT, 0)) for q in plexi_holes(42, -1)]
for _q in _p2h: _q.post = True
sol = [base(GR)] + drainsA() + R + G + spac_b + [PFR] + plexi_heads(178, 1) + [box(30, 270, 44.4, 45, 38, 148, 'mark'), PBK.moved((0, -PLX_OUT, 0))] + _p2h
for x, z in PZ: sol += [q.moved((0, -PLX_OUT - 34, 0)) for q in screw((x, 42, z), (0, -1, 0), 16, 3.6)]
f_P2 = render(sol, az=145, el=24, max_w=W2, max_h=H2, pad=8,
              overlays=[arrow((150, 45 - PLX_OUT + 1, 93), (150, 43, 93)), tag3((260, 42 - PLX_OUT, 172), 'P', BLUE)] +
                       [arrow((x, 42 - PLX_OUT - 36, z), (x, 42 - PLX_OUT - 6, z)) for x, z in PZ])
f_spac = render([base(GR)] + drainsA() + R + G + plexi() + PLXH + spac_out, az=145, el=24, max_w=W2, max_h=H2, pad=8,
                overlays=[arrow((90, 55, 30), (90, 100, 30)), arrow((210, 55, 30), (210, 100, 30)), tag3((210, 108, 50), 'G')])
# střecha E: položit, vrtat, šroubovat (díry v E jsou vidět)
EH = [cyl(Ept(x, dd, 0.05), nE, 2.2, 0.35, 'dark', n=14) for x in (39, 261) for dd in E_SCREW_D]
BODY = bA() + R + G + plexi() + PLXH
GAUGE = para(add(P0, X(30)), (18, 0, 0), sc(uF, 45), sc(nF, 18), 'wood2')
# 2D boční pohled na špičku štítu: odřezek na přední hraně jako doraz pro střechu E
_d = D2(0, -10, 140, 115, 14)
_pk = (70, 26)
_s2 = 1 / S2
_d.poly([_pk, (120, 76), (120, 96), (20, 96), (20, 76)], '#E6C27A', INKC, 0.16)
_d.poly([_pk, (_pk[0] + 34 * _s2, _pk[1] + 34 * _s2), (_pk[0] + 34 * _s2 + 18 * _s2, _pk[1] + 34 * _s2 - 18 * _s2), (_pk[0] + 18 * _s2, _pk[1] - 18 * _s2)], '#EDC98F', INKC, 0.16)
_ep0 = (_pk[0] + 18 * _s2, _pk[1] - 18 * _s2)
_d.poly([_ep0, (_ep0[0] - 58 * _s2, _ep0[1] + 58 * _s2), (_ep0[0] - 58 * _s2 - 18 * _s2, _ep0[1] + 58 * _s2 - 18 * _s2), (_ep0[0] - 18 * _s2, _ep0[1] - 18 * _s2)], '#B84A39', INKC, 0.16)
_d.text(70, 72, 'D', 1.3, INKC, 800, halo=False)
_d.text(43, 35, 'E', 1.2, '#fff', 800, halo=False)
_d.text(113, 21, 'odřezek', 1.0, '#6b5a1e', 700, halo=True)
f_E1 = ('<div class="row2">' +
        render(BODY + slope_marks + [GAUGE] + [q.moved(sc(nE, UPE)) for q in RE + EH], az=145, el=28, max_w=27, max_h=H2, pad=8,
               overlays=[arrow(add(E_under(x, 70), sc(nE, UPE - 1)), add(E_under(x, 70), sc(nE, 1))) for x in (39, 261)] + [tag3(add(Ept(20, 120), sc(nE, UPE + 10)), 'E')]) +
        '<div class="pinbox">' + _d.svg() + '<small>odřezek na srovnání</small></div></div>')
f_E2 = drillfig(render(BODY + RE + EH, az=130, el=34, max_w=W2, max_h=H2, pad=8,
                       overlays=[arrow(Ept(x, dd, 45), Ept(x, dd, 2), RED) for x in (39, 261) for dd in E_SCREW_D]), 'ø3')
f_E3 = render(BODY + RE + EH + [q.moved(sc(nE, 30)) for q in SCRE_FULL], az=130, el=34, max_w=W2, max_h=H2, pad=8,
              overlays=[arrow(Ept(x, dd, 28), Ept(x, dd, 2)) for x in (39, 261) for dd in E_SCREW_D])
# panty: dva samostatné kroky (velké obrázky)
f_H1 = render([F_flat.recolor(RD)] + [box(hx, hx + HINGE_L, 0, HINGE_LEAF, 18, 18.5, 'mark') for hx in HINGE_X] +
              [cyl((x, d, 18), (0, 0, 1), 10, 8, RD) for x in STUD_X for d in STUD_D if (x, d) != PIN_P] +
              [q for hx in HINGE_X for q in flat_hinge(hx, up=30)], az=200, el=42, max_w=W2, max_h=H2, pad=8,
              overlays=[arrow((hx + 20, 6, 46), (hx + 20, 6, 20)) for hx in HINGE_X] + [tag3((150, 100, 30), 'F')])
f_H2 = render(BODY + RE + SCRE + [para(add(AX, X(hx)), (HINGE_L, 0, 0), sc(nE, 12.5), sc(nF, 0.6), 'mark') for hx in HINGE_X] +
              [q.moved(sc(nF, OUTF)) for q in lid_unit], az=35, el=28, max_w=W2, max_h=H2, pad=8,
              overlays=[arrow(add(Fpt(hx + 20, 2), sc(nF, OUTF - 2)), add(Fpt(hx + 20, 2), sc(nF, 2))) for hx in HINGE_X])
# kolík a očka – se šrouby ve střeše a hlavami vrutů na plexi
base24 = BODY + RE + SCRE + RF + hinges()
_H_POST = hinges()
for _q in _H_POST: _q.post = True
base24_side = BODY + RE + SCRE + RF + _H_POST
f_pinD = ('<div class="row2">' +
          drillfig(render(base24_side, overlays=[arrow(add(PINPT, sc(nF, 70)), add(PINPT, sc(nF, 5)), RED)],
                          extra_pts=[add(PINPT, sc(nF, 80))], az=78, el=14, max_w=26, max_h=H2, pad=10), 'ø8') +
          '<div class="pinbox">' + tapebit(35, 14) + '<small>páska 35 mm</small></div></div>')
_pinfly = [q.moved(sc(nF, 55)) for q in pin(m=RD, shaft=True)]
for _q in _pinfly: _q.post = True   # letící kolík je nad víkem – kreslit navrch (z tohoto pohledu je čelo vidět)
f_pin = render(base24_side + _pinfly,
               overlays=[arrow(add(PINPT, sc(nF, 19)), add(PINPT, sc(nF, 3))), tag3(add(add(PINPT, sc(nF, 62)), sc(uF, -22)), 'H')], az=90, el=18, max_w=W2, max_h=H2, pad=10)
f_eyes = render(base24 + pin(m=RD) + eyes27, az=145, el=24, max_w=W2, max_h=H2, pad=8, overlays=ov27,
                extra_pts=[add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (sg, 0, 0)) for sg in (-60, 360)])
f_last4 = render(base24 + pin(m=RD) + EYES_IN + [cyl(Ept(x, d, 0.05), nE, 10, 0.5, 'mark', n=24) for x in (39, 261) for d in E_SCREW_D] + [q.moved(sc(nE, UP4)) for q in SE4], az=128, el=24, max_w=54, max_h=37, pad=8,
                 overlays=RINGS_IN + [arrow(add(Ept(x, d, 8), sc(nE, UP4 - 2)), add(Ept(x, d, 8), sc(nE, 2))) for x in (39, 261) for d in E_SCREW_D])
f_try = '<div class="try big"><div class="try-h">Vyzkoušej!</div>' + render(BODY + RE + SCRE + hinges() + [q.rotx(AX[1], AX[2], 1.75) for q in RF], az=35, el=28, max_w=26, max_h=26, pad=8,
        overlays=[{'t': 'curvearrow', 'pts': [add(Fpt(150, 115), sc(nF, 20)), add(Fpt(150, 40), sc(nF, 150)), add(AX, add((150, 0, 0), sc(nF, 120)))], 'col': BLUE}]) + '</div>'

# předvrtání ø2 pro vruty 3 mm: do lišt skrz díry v dně, do štítů skrz díry v plexi
f_dB = drillfig(render([q.recolor(GR) for q in Bt] + [flip(0)] + holes(HB + HC + HD, 18) + holes(DRAIN, 18, 4), az=35, el=32, max_w=36, max_h=H2, pad=8,
                       overlays=[arrow((x, y, 60), (x, y, 19), RED) for x, y in HB]), 'ø2')
_p1m = [box(30, 48, 174.4, 175.0, 34, 150, 'mark'), box(252, 270, 174.4, 175.0, 34, 150, 'mark')]
_p1h = plexi_holes(178, 1)
for _q in _p1h: _q.post = True
sol = [base(GR)] + drainsA() + R + G + spac + _p1m + [PFR] + _p1h
f_P1d = drillfig(render(sol, az=35, el=24, max_w=36, max_h=H2, pad=8,
                        overlays=[arrow((x, 230, z), (x, 179, z), RED) for x, z in PZ] + [tag3((40, 178, 165), 'P', BLUE), tag3((210, 189, 50), 'G')]), 'ø2')
sol = [base(GR)] + drainsA() + R + G + spac + [PFR] + plexi_holes(178, 1)
for x, z in PZ: sol += [q.moved((0, 34, 0)) for q in screw((x, 178, z), (0, 1, 0), 16, 3.6)]
f_P1s = render(sol, az=35, el=24, max_w=W2, max_h=H2, pad=8, overlays=[arrow((x, 210, z), (x, 180, z)) for x, z in PZ])

pinfig_r = render([cyl((0, 0, -33), (0, 0, 1), 4, 39, 'wood2').moved((0, 0, -20)), cyl((0, 0, 0), (0, 0, 1), 10, 8, RD)],
                  az=30, el=22, max_w=9, max_h=17, pad=6, overlays=[arrow((0, 0, -12), (0, 0, -3))])
f_pinH = '<div class="subasm"><span class="subn">H</span>' + pinfig_r + '<small>kapka lepidla do díry</small></div>'
HSF = [(hx + xo, 6) for hx in HINGE_X for xo in (8, 32)]      # dírky pantu na víku F
_F_STUDS = [cyl((x, d, 18), (0, 0, 1), 10, 8, RD) for x in STUD_X for d in STUD_D if (x, d) != PIN_F]
_F_HOLE = cyl((PIN_F[0], PIN_F[1], 18.02), (0, 0, 1), 4, 0.35, 'dark', n=16)
for _q in _F_STUDS + [_F_HOLE]: _q.post = True
_F_SCR = [q for x, y in HSF for q in screw((x, y, 44), (0, 0, 1), 16, 3.2)]
for _q in _F_SCR: _q.post = True
f_H1d = drillfig(render([F_flat.recolor(RD)] + _F_STUDS + [q for hx in HINGE_X for q in flat_hinge(hx)] + [_F_HOLE], az=35, el=42, max_w=36, max_h=H2, pad=8,
                        overlays=[arrow((x, y, 50), (x, y, 20), RED) for x, y in HSF] + [tag3((150, 115, 30), 'F')]), 'ø2')
f_H1s = render([F_flat.recolor(RD)] + _F_STUDS + [q for hx in HINGE_X for q in flat_hinge(hx)] + [_F_HOLE] + _F_SCR,
               az=35, el=42, max_w=W2, max_h=H2, pad=8, overlays=[arrow((x, y, 42), (x, y, 21)) for x, y in HSF])
HSE = [add(add(AX, X(hx + xo)), sc(nE, 6)) for hx in HINGE_X for xo in (8, 32)]   # dírky pantu na hraně E
f_H2d = drillfig(render(BODY + RE + SCRE + RF + hinges(heads='F'), az=35, el=28, max_w=36, max_h=H2, pad=8,
                        overlays=[arrow(add(p, sc(nF, 55)), add(p, sc(nF, 3)), RED) for p in HSE]), 'ø2')
f_H2s = render(BODY + RE + SCRE + RF + hinges(heads='F') + [q for p in HSE for q in screw(add(p, sc(nF, 34)), nF, 16, 3.2)], az=35, el=28, max_w=W2, max_h=H2, pad=8,
               overlays=[arrow(add(p, sc(nF, 32)), add(p, sc(nF, 3))) for p in HSE])

GHOLE = cyl(add(PINPT, sc(nF, -18.0)), nF, 4, 0.3, 'dark', n=16)        # díra pro kolík v hraně štítu
fig_32 = render(bA() + R + G + plexi() + plexi_screws() + RE + SE4 + hinges() + [GHOLE] + [q.rotx(AX[1], AX[2], 1.75) for q in RF] + seeds() + EYES_IN[:1],
                az=35, el=30, max_w=54, max_h=37, pad=8, overlays=RINGS_IN[:1] + [arrow((150, 140, 300), (150, 120, 190))] + [{'t': 'path', 'pts': [RINGS_IN[0]['pts'][0], add(RINGS_IN[0]['pts'][0], (-30, 0, 60))], 'col': '#8B5A2B', 'w': 0.28}])
# 32: šablona S vložená do dna mezi lišty – trojúhelníčky = rohy štítů
d = D2(-12, -12, 324, 244, 28)
d.rect(0, 0, 300, 220, '#F4D7A6', INKC, 0.18)
for x0, x1, y0, y1 in [(30, 270, 0, 20), (30, 270, 200, 220), (0, 20, 30, 190), (280, 300, 30, 190)]:
    d.rect(x0, y0, x1 - x0, y1 - y0, '#4E6E58', INKC, 0.15)
d.rect(20, 20, 260, 180, '#FFF8EC', INKC, 0.2)
for gx in (30, 252):
    d.add('<rect x="%g" y="45" width="18" height="130" fill="none" stroke="#5d6877" stroke-width="%.2f" stroke-dasharray="%.2f %.2f"/>' % (gx, 0.1 * d.k, 0.5 * d.k, 0.35 * d.k))
    for cx in (gx, gx + 18):
        for cy in (45, 175):
            d.poly([(cx, cy - 4.5), (cx + 4.5, cy + 4), (cx - 4.5, cy + 4)], INKC, INKC, 0.02)
d.text(150, 108, 'šablona S', 1.5, '#b9ab95', 800, halo=False)
f_tplS = '<div class="row2">' + d.svg() + icon('pencil', 4.5) + '</div>'

STEP_TOOLS = {1: ['tuzka'], 2: ['nuzky'], 3: ['tuzka'], 4: ['pila'], 5: ['metr', 'tuzka', 'pila', 'pokos'], 6: ['metr', 'tuzka', 'pila', 'pokos'], 7: ['metr', 'v8', 'paska'], 8: ['metr', 'tuzka', 'pila', 'pokos'], 10: ['paska', 'spendlik'], 11: ['v4'], 12: ['v8'], 13: ['paska', 'spendlik'], 14: ['v4'], 15: ['metr', 'tuzka', 'v2'], 16: ['paska', 'spendlik'], 17: ['v8'], 18: ['paska'], 19: ['stetec'], 20: ['stetec'], 21: ['paska'], 22: ['stetec'], 23: ['stetec'], 24: ['paska', 'stetec'], 28: ['metr'], 29: ['sroub'], 30: ['metr', 'sroub'], 31: ['nuzky', 'spendlik', 'tuzka'], 33: ['sroub'], 34: ['sroub'], 35: ['paska'], 36: ['v4', 'houb'], 37: ['v2'], 38: ['sroub'], 39: ['v2', 'sroub'], 41: ['metr'], 42: ['sroub'], 43: ['sroub'], 44: ['v2'], 45: ['sroub'], 47: ['metr', 'v8', 'paska'], 49: ['sroub']}

def rep2(fig, n=2):   # jako u Lega: rámeček „2×“ = celý krok udělej dvakrát
    return '<div class="figwrap">' + fig + '<span class="rep">%d×</span></div>' % n


# barvení: nejdřív páskou olepit, co má zůstat bez barvy, pak natírat
TAPE, TAPEL = '#EDCB6B', '#a8873a'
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
d = D2(-16, -14, 332, 250, 30)
d.rect(0, 0, 300, 220, '#F4D7A6', INKC, 0.18); d.grain(0, 0, 300, 220, 14, '#E6C08A')
tapeband(d, [(0, 0), (300, 0), (300, 220), (0, 220)])
for x, y in HB + HC + HD: d.add('<circle cx="%g" cy="%g" r="2" fill="#3b4250"/>' % (x, y))
for x, y in DRAIN: d.add('<circle cx="%g" cy="%g" r="4" fill="#3b4250"/>' % (x, y))
d.rect(0, 0, 300, 220, 'none', INKC, 0.18)
d.text(150, 112, 'A · horní plocha', 1.3, '#8a7a62', 700, halo=False)
d.text(150, -8, 'páska po okrajích', 1.1, '#56606e', 600, halo=False)
f_tapeA = '<div class="row2">' + d.svg() + icon('mask', 4.5) + '</div>'
d = D2(-16, -16, 162, 237, 16)
GP = [(0, 205), (130, 205), (130, 65), (65, 0), (0, 65)]
d.poly(GP, '#F4D7A6', INKC, 0.18)
tapeband(d, GP, 12)
d.poly(GP, 'none', INKC, 0.18)
d.text(65, 125, 'D · vnitřní', 1.2, '#8a7a62', 700, halo=False); d.text(65, 140, 'strana', 1.2, '#8a7a62', 700, halo=False)
d.text(65, -8, 'páska po okrajích', 1.05, '#56606e', 600, halo=False)
f_tapeD = rep2('<div class="row2">' + d.svg() + '<span class="zdrill" style="position:static">' + icon('mask', 4.5) + '<b>páska</b></span></div>')
def painttool(fig, lab='2 vrstvy'):   # štětec vedle obrázku, ne přes něj
    return '<div class="row2">' + fig + '<span class="zdrill" style="position:static">' + icon('brush', 5) + '<b>%s</b></span></div>' % lab
f_pA = painttool(render([box(0, 300, 0, 220, 0, 18, GR)] + holes(HB + HC + HD, 18) + holes(DRAIN, 18, 4),
                       az=35, el=30, max_w=36, max_h=H2, pad=8,
                       overlays=[]))
f_pBC = painttool(render([box(0, 240, 0, 20, 0, 20, GR), box(0, 240, 40, 60, 0, 20, GR), box(40, 200, 80, 100, 0, 20, GR), box(40, 200, 120, 140, 0, 20, GR)],
                        az=35, el=32, max_w=W2, max_h=H2, pad=8, overlays=[tag3((0, 10, 30), 'B'), tag3((40, 130, 30), 'C')]))
f_pD = painttool(fig_py)


# ---------------------------------------------------------------- stránky
c = callout
gA = lambda: (T_A(4, 2.6), '1×', 'A'); gE = lambda: (T_E(4, 2.6), '1×', 'E'); gF = lambda: (T_F(4, 2.6), '1×', 'F')
P1(1, step(1, c([(T_A(3, 2.2), '1×', 'A'), (T_E(3, 2.2), '1×', 'E'), (T_F(3, 2.2), '1×', 'F'), (T_DB(), '2×', 'D')]), fig1 + '<ul class="check">' + chk + '</ul>',
           'Vybal desky z&nbsp;krabice. Podle obrázku najdi každou desku a&nbsp;napiš na ni tužkou její písmeno.'))
P2(1, step(2, '', f_cutD, 'Šablonu D vystřihni po tlusté čáře.', tpl=['D']),
      step(3, c([(T_DB(3, 3), '2×', 'D')]), rep2(fig_2), 'Šablonu přilož na desku D a&nbsp;obkresli. Totéž s&nbsp;druhou deskou D.'))
P2(1, step(4, c([(T_DB(3, 3), '2×', 'D')]), rep2(withtool(fig2, 'saw')), 'Červené rohy uřízni. Pak oba štíty přilož k&nbsp;sobě – musí být stejné.', dad=True),
      step(5, c([(T_HR(), '1×', 'hranolek')]), withtool(fig_4, 'saw', side='left'), 'Metrem odměř 240 mm, označ tužkou a&nbsp;v&nbsp;pokosnici uřízni. Dvakrát – to jsou lišty B.', dad=True))
P2(1, step(6, c([(T_HR(), '1×', 'hranolek')]), withtool(fig_5, 'saw', side='left'), 'Teď odměř 160 mm, označ tužkou a&nbsp;v&nbsp;pokosnici uřízni. Dvakrát – lišty C.', dad=True),
      step(7, c([(T_ROD(), '1×', 'kulatina ø20'), (T_ODR(), '1×', 'odřezek')]), fig_7, 'Kulatinu postav svisle na odřezek, táta ji pevně drží. Do středu horního konce vyvrtej díru ø8 – jen po pásku (6&nbsp;mm), <b>ne skrz</b>.', dad=True))
P2(1, step(8, c([(T_ROD(), '1×', 'kulatina ø20')]), rep2(withtool(fig4a, 'saw', side='left'), 30), 'V&nbsp;pokosnici nařež 30 kotoučků po 1&nbsp;cm. První kotouček má díru – dej ho stranou, bude z&nbsp;něj kolík H. Klidně ve dvou dnech.', dad=True),
      step(9, c([(icon('sponge', 3), '2×', 'houbička')]), sand + fig5b, 'Obrus desky, štíty a&nbsp;lišty – nejdřív hrubou, pak jemnou houbičkou. Ostré hrany lehce zabrus. Kotoučky jen otři o&nbsp;houbičku na stole.'))

P2(2, step(10, c([gA()]), f_tA, 'Šablonu A přilep páskou na dno A&nbsp;a&nbsp;hřebíkem pořádně propíchni všechny značky.', tpl=['A']),
      step(11, c([gA(), (T_ODR(), '1×', 'odřezek pod desku')]), f_dA3, 'Šablonu nech na desce. Červené křížky vyvrtej ø4 – pod desku dej odřezek (jakýkoli zbytek dřeva), ať nevrtáš do stolu.', dad=True))
P2(2, step(12, c([gA(), (T_ODR(), '1×', 'odřezek pod desku')]), f_dA8, 'Modré křížky vyvrtej ø8 – s&nbsp;odřezkem pod deskou. Tudy z&nbsp;krmítka odteče voda. Pak šablonu sundej.', dad=True),
      step(13, c([gE()]), f_tE, 'Šablonu E přilep na střechu E&nbsp;a&nbsp;hřebíkem pořádně propíchni všechny značky – důlky musí být vidět i&nbsp;po natření.', tpl=['E']))
P2(2, step(14, c([gE(), (T_ODR(), '1×', 'odřezek pod desku')]), f_dE, 'Šablonu nech na desce. Červené křížky vyvrtej ø4 – pod desku dej odřezek, ať nevrtáš do stolu.', dad=True),
      step(15, c([gE()]), rep2(f_eyeE), 'Na obou bocích střechy E označ tužkou bod podle obrázku a&nbsp;vyvrtej dírku ø2 (asi 1,5&nbsp;cm hluboko) pro očka. Pak šablonu sundej.', dad=True))
P2(2, step(16, c([gF()]), f_tF, 'Šablonu F přilep na víko F&nbsp;a&nbsp;hřebíkem pořádně propíchni všechny značky – důlky musí být vidět i&nbsp;po natření.', tpl=['F']),
      step(17, c([gF(), (T_ODR(), '1×', 'odřezek pod víko')]), f_dF, 'Vyvrtej jednu díru ø8 na modrém křížku – s&nbsp;odřezkem pod víkem. Pak šablonu sundej.', dad=True))

P1(3, step(18, c([(T_A(3, 2.2), '1×', 'A')]), '<div class="row2 r14">' + f_tapeA + legend3 + '</div>',
           'Podlož stůl novinami. Horní plochu dna (kde byla šablona) olep po okraji páskou – zůstane bez barvy, bude na ní zrní.'))
P2(3, step(19, c([(T_A(3, 2.2, GR), '1×', 'A'), (pcan('#4E6E58'), '1×', 'šalvějová')]), f_pA,
           'Dno otoč páskou dolů. Šalvějovou zelenou natři spodek a&nbsp;hrany. Dvě tenké vrstvy, mezi nimi nech 2–4 hodiny schnout.'),
      step(20, c([(T_B(3, 1.4, GR), '2×', 'B'), (T_C(2.2, 1.4, GR), '2×', 'C'), (pcan('#4E6E58'), '1×', 'šalvějová')]), f_pBC,
           'Šalvějovou zelenou natři lišty ze 3 stran – čtvrtá leží na dně a&nbsp;není vidět. Dvě tenké vrstvy.'))
P2(3, step(21, c([(T_D(2.4, 3), '2×', 'D')]), f_tapeD,
           'Na jedné straně štítu olep okraje páskou. Tahle strana bude uvnitř u&nbsp;zrní – zůstane bez barvy.'),
      step(22, c([(T_D(2.4, 3, YE), '2×', 'D'), (pcan('#E6C27A'), '1×', 'písková')]), f_pD,
           'Pískovou barvou natři druhou stranu štítů a&nbsp;všechny hrany. Dvě tenké vrstvy.'))
P2(3, step(23, c([(T_E(3, 2.2, RD), '1×', 'E'), (T_F(3, 2.2, RD), '1×', 'F'), (pcan('#B84A39'), '1×', 'cihlová')]), painttool(fig_pr),
           'Cihlovou natři střechu E&nbsp;a&nbsp;víko F: vršek a&nbsp;hrany dvakrát. Po uschnutí je polož na kotoučky, otoč a&nbsp;spodek natři jednou.'),
      step(24, c([(T_G(1.8, 1.8, RD), '30×', 'G'), (pcan('#B84A39'), '1×', 'cihlová')]), painttool(fig_pg30),
           'Kotoučky postav na pásku lepivou stranou nahoru – ten s&nbsp;dírou dírou dolů. Natři je cihlovou dvakrát, tence. Až zaschnou, sundej pásky a&nbsp;nech je 2 dny schnout.'))
P2(3, step(25, c([(T_F(4, 2.6, RD), '1×', 'F'), (T_G(2, 2, RD), '13×', 'G'), (icon('glue', 2.2), '', 'lepidlo')]), rep2(fig_sF, 13),
           'Na každý důlek na víku F&nbsp;dej kapku lepidla a&nbsp;kotouček G – nenatřeným spodkem dolů. Díru nech volnou, tam bude kolík.'),
      step(26, c([(T_E(4, 2.6, RD), '1×', 'E'), (T_G(2, 2, RD), '10×', 'G'), (icon('glue', 2.2), '', 'lepidlo')]), rep2(fig_sE, 10),
           'Stejně na střechu E. 4 tmavé dírky nech prázdné – půjdou do nich vruty. Zbylých 7 kotoučků schovej.'))
P1(3, step(27, c([(T_G(2, 2, RD), '1×', 'G s dírou'), (T_PEG(), '1×', 'kolík 8 × 40'), (icon('glue', 2.2), '', 'lepidlo')]), f_pinH,
           'Do díry v&nbsp;cihlovém kotoučku kápni lepidlo a&nbsp;zastrč kolík. Máš kolík H.'))

P2(4, step(28, c([(T_A(4, 2.6, GR), '1×', 'A'), (T_B(4, 2, GR), '2×', 'B')]), fig_12,
           'Lišty B polož na stůl. Dno otoč spodem nahoru a&nbsp;polož na ně – lišty pod dírkami, 3&nbsp;cm od obou konců.'),
      step(29, c([SCR(35, 3.5, 6)]), f_scrB, 'Ručně zašroubuj 6 vrutů do lišt B. Přestaň, jakmile se hlava schová do dřeva – jinak vyleze špička.'))
P1(4, step(30, c([(T_C(3, 2, GR), '2×', 'C'), SCR(35, 3.5, 4)]), f_C, 'Stejně lišty C ke krátkým okrajům (3&nbsp;cm od konců): 4 vruty, hlava do dřeva. Pak dno otoč zpátky.'))

P2(5, step(31, c([(T_A(4, 2.6, GR), '1×', 'A')]), f_tplS,
           'Vystřihni šablonu S a&nbsp;vlož ji do dna mezi lišty. Hřebíkem propíchni rohy štítů, šablonu vyndej a&nbsp;důlky obtáhni tužkou.', tpl=['S']),
      step(32, c([(T_D(2.6, 3.4, YE), '1×', 'D')]), fig_14,
           'Postav štít D rohy na značky, nenatřenou stranou dovnitř. Táta ho podrží.', dad=True))
P2(5, step(33, c([SCR(35, 3.5, 2)]), f_scG, 'Táta pořád drží štít. Dno vysuň přes hranu stolu a&nbsp;zespodu zašroubuj 2 vruty do štítu.', dad=True),
      step(34, c([(T_D(2.6, 3.4, YE), '1×', 'D'), SCR(35, 3.5, 2)]), fig_15, 'Totéž s&nbsp;druhým štítem: postav na značky a&nbsp;zespodu zašroubuj 2 vruty.', dad=True))
P2(5, step(35, c([(T_P(4, 2.6), '2×', 'P')]), rep2(f_tP), 'Šablonu P přilep páskou na plexi (fólii z&nbsp;plexi nech).', tpl=['P']),
      step(36, c([(T_P(4, 2.6), '2×', 'P'), (T_ODR(), '1×', 'odřezek pod plexi')]), rep2(f_dP), 'Plexi se šablonou polož na odřezek a&nbsp;skrz šablonu vrtej ø4 přesně do křížků – pomalu. Šablonu přelep na druhé plexi a&nbsp;totéž. Pak strhni fólii a&nbsp;hrany plexi přejeď houbičkou.', dad=True))
P2(5, step(37, c([(T_P(4, 2.6), '1×', 'P'), (T_G(1.8, 1.8, RD), '4×', 'G')]), f_P1d,
           'Plexi postav na 2 sloupky po 2 kotoučcích G (nelepit). Táta plexi drží, ty dírkami předvrtej ø2 asi 1&nbsp;cm do hran štítů.', dad=True),
      step(38, c([SCR(16, 3, 4, 'pan')]), f_P1s, 'Zašroubuj 4 vruty – jen lehce, plexi nesmí prasknout.', dad=True))
P2(5, step(39, c([(T_P(4, 2.6), '1×', 'P'), SCR(16, 3, 4, 'pan'), (T_G(1.8, 1.8, RD), '4×', 'G')]), f_P2, 'Otoč krmítko. Kotoučky dej pod druhé plexi a&nbsp;stejně: předvrtej ø2 a&nbsp;zašroubuj.', dad=True),
      step(40, c([(T_G(1.8, 1.8, RD), '4×', 'G')]), f_spac, 'Kotoučky G zpod plexi vysuň dovnitř a&nbsp;vyndej horem. Schovej je – zakryjí vruty na střeše.'))

P2(6, step(41, c([(T_E(4, 2.6, RD), '1×', 'E'), (T_ODR(), '1×', 'odřezek na srovnání')]), f_E1,
           'Na přední šikmou hranu štítů polož odřezek (drží místo víka). Střechu E polož na zadní hranu a&nbsp;přisuň ji k&nbsp;odřezku – nahoře musí být stejně vysoko. Přesah vlevo a&nbsp;vpravo stejný. Táta ji drží.', dad=True),
      step(42, c([SCR(35, 3.5, 4)]), f_E3, 'Dírkami ve střeše zašroubuj 4 vruty do štítů – hlavy se musí schovat do dřeva, ať se na nich výstupky nekývou.', dad=True))
P1(6, step(43, c([(T_F(4, 2.6, RD), '1×', 'F'), (icon('hinge', 2.4), '2×', 'pant'), SCR(16, 3, 4, 'pan')]), f_H1s,
           'Víko F polož na stůl, díru ø8 vlevo nahoře. Panty dej na důlky kloubem nahoru a&nbsp;přišroubuj – 2&nbsp;vruty do každého.'))
P2(6, step(44, c([(T_F(4, 2.6, RD), '1×', 'F')]), f_H2d, 'Víko přilož pod hranu střechy E, táta ho podrží. Dírkami v&nbsp;pantech předvrtej ø2 asi 1&nbsp;cm do hrany E.', dad=True),
      step(45, c([SCR(16, 3, 4, 'pan')]), f_H2s, 'Přišroubuj panty ke střeše E.', dad=True))
P2(6, step(46, '', f_try, 'Víko se musí lehce otevřít a&nbsp;samo zavřít.'),
      step(47, '', f_pinD, 'Zavři víko a&nbsp;dírou ve víku vrtej ø8 dál do štítu – <b>ne skrz</b>. Pásku na vrtáku přelep na 35&nbsp;mm podle obrázku a&nbsp;vrtej, až dojde k&nbsp;víku.', dad=True))
P2(6, step(48, c([(T_H(2, 3, RD), '1×', 'H'), (icon('sponge', 2.6), '1×', 'houbička')]), f_pin, 'Kolík H lehce obrus houbičkou, ať jde do díry. Zastrč ho – drží víko zavřené.'),
      step(49, c([(icon('eye', 2.6), '2×', 'očko')]), f_eyes, 'Do dírek na bocích střechy zašroubuj očka. Když to jde ztuha, prostrč očkem šroubovák a&nbsp;točte s&nbsp;tátou jako klikou.', dad=True))
P1(6, step(50, c([(T_G(2, 2, RD), '4×', 'G'), (icon('glue', 2.2), '', 'lepidlo')]), f_last4,
           'Na každou hlavu vrutu dej kapku lepidla a&nbsp;kotouček G, chvilku přitlač. Nech přes noc schnout.'))

P1(7, step(51, c([(icon('string', 2.4), '2 m', 'šňůra'), (icon('seeds', 3), '', 'zrní')]), fig_32, 'Konce šňůry uvaž pevným uzlem do oček. Vytáhni kolík, otevři víko a&nbsp;nasyp zrní. Zavři a&nbsp;zastrč kolík.'))
P1(7, '<div class="s-final" style="display:contents">' + step(52, '',
       '<div class="finalwrap">' + fig15 + '<div class="fbird">' + bird(1.0) + '</div></div>',
       'Táta pověsí krmítko: šňůru 2× omotej kolem větve a&nbsp;uvaž. Ptačí bistro je otevřené!', extra='<div class="tips">' + tips_html + '</div>', dad=True) + '</div>')

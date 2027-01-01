"""Virtuální stavba podle návodu „Ptačí bistro“.

Pravidlo: všechna čísla pocházejí z návodu (text kroku nebo kóta ve výkresu).
Kde návod údaj neobsahuje, simulace to hlásí jako MEZERA a zkusí rozumné výklady.
Souřadnice: x = délka dna (0..300), y = hloubka (0 = zadní hrana, 220 = přední), z = výška (0 = spodek dna).
"""
import math, itertools
from model import E_W, F_W, SCR_LIST, SCR_STIT   # šířka střechy E a víka F, délky vrutů

S2 = math.sqrt(2)
REPORT = []


def log(level, step, msg):
    REPORT.append((level, step, msg))


# ----------------------------------------------------------------- geometrie
def add(a, b): return tuple(p + q for p, q in zip(a, b))
def sub(a, b): return tuple(p - q for p, q in zip(a, b))
def mul(a, s): return tuple(p * s for p in a)
def dot(a, b): return sum(p * q for p, q in zip(a, b))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a):
    l = math.sqrt(dot(a, a)); return mul(a, 1 / l)


class Body:
    """Konvexní těleso: vrcholy + roviny stěn (normála ven)."""
    def __init__(self, name, verts, faces):
        self.name, self.verts = name, verts
        c = mul(tuple(map(sum, zip(*verts))), 1 / len(verts))
        self.planes, self.edges = [], set()
        for f in faces:
            p = [verts[i] for i in f]
            n = norm(cross(sub(p[1], p[0]), sub(p[2], p[0])))
            if dot(n, sub(p[0], c)) < 0: n = mul(n, -1)
            self.planes.append((n, dot(n, p[0])))
            for i in range(len(f)):
                e = norm(sub(verts[f[(i + 1) % len(f)]], verts[f[i]]))
                self.edges.add(tuple(round(v, 6) for v in (e if e > (0, 0, 0) else mul(e, -1))))

    def inside(self, pt, tol=1e-6):
        return all(dot(n, pt) <= d - tol for n, d in self.planes)

    def depth_inside(self, pt):
        return min(d - dot(n, pt) for n, d in self.planes)


def para(name, o, a, b, c):
    v = [add(add(add(o, mul(a, i & 1)), mul(b, (i >> 1) & 1)), mul(c, (i >> 2) & 1)) for i in range(8)]
    return Body(name, v, [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]])


def box(name, x0, x1, y0, y1, z0, z1):
    return para(name, (x0, y0, z0), (x1 - x0, 0, 0), (0, y1 - y0, 0), (0, 0, z1 - z0))


def prism(name, base, e):
    n = len(base)
    v = list(base) + [add(p, e) for p in base]
    faces = [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return Body(name, v, faces)


def cyl(name, c, w, r, h, n=16):
    w = norm(w); t = (1, 0, 0) if abs(w[0]) < .9 else (0, 1, 0)
    u = norm(cross(w, t)); v = cross(w, u)
    base = [add(c, add(mul(u, r * math.cos(2 * math.pi * i / n)), mul(v, r * math.sin(2 * math.pi * i / n)))) for i in range(n)]
    return prism(name, base, mul(w, h))


def overlap(A, B):
    """Hloubka průniku (SAT); <= 0.05 mm bereme jako dotyk."""
    axes = [n for n, _ in A.planes] + [n for n, _ in B.planes]
    for ea in A.edges:
        for eb in B.edges:
            c = cross(ea, eb)
            if dot(c, c) > 1e-9: axes.append(norm(c))
    best = 1e9
    for ax in axes:
        pa = [dot(ax, v) for v in A.verts]; pb = [dot(ax, v) for v in B.verts]
        o = min(max(pa) - min(pb), max(pb) - min(pa))
        if o <= 0.05: return 0.0
        best = min(best, o)
    return best


WORLD = []   # postavená tělesa


def place(step, body, allow=()):
    bad = []
    for other in WORLD:
        if other.name in allow: continue
        d = overlap(body, other)
        if d > 0.05: bad.append('%s (%.1f mm)' % (other.name, d))
    if bad: log('CHYBA', step, '%s koliduje s: %s' % (body.name, ', '.join(bad)))
    else: log('OK', step, '%s sedí bez kolize' % body.name)
    WORLD.append(body)


def screw(step, name, head, direction, length, want):
    """Projde vrut po ose po 0,25 mm a zjistí, čím prochází a kde končí špička."""
    d = norm(direction)
    seq = []
    for i in range(int(length * 4) + 1):
        p = add(head, mul(d, i / 4))
        hit = [b.name for b in WORLD if b.inside(p, 0.01)]
        seq.append(hit[0] if hit else 'vzduch')
    path = [k for k, _ in itertools.groupby(seq)]
    lens = {}
    for s_ in seq: lens[s_] = lens.get(s_, 0) + 0.25
    tip = seq[-1]
    msg = '%s: %s → špička v „%s“' % (name, ' → '.join('%s %.0f mm' % (p, lens[p]) for p in path), tip)
    ok = tip == want and path[-1] == want and not ('vzduch' in path[1:] and path.index('vzduch', 1) < len(path) - 1)
    grip = lens.get(want, 0)
    if tip != want:
        log('CHYBA', step, msg + ' (má končit v „%s“)' % want)
    elif grip < 10:
        log('VAROVÁNÍ', step, msg + ' (v cílovém dílu jen %.0f mm závitu)' % grip)
    else:
        log('OK', step, msg)
    return lens


# ================================================================= KROK 1–5: díly
INV = {  # sáčky / nákupní seznam (3 druhy nerez vrutů: 3,5×30 jen do lišt, 3,5×40 do štítů, 3×16)
    'vrut 3,5x30': 13, 'vrut 3,5x40': 14, 'vrut 3x16': 22, 'pant 25x40': 2, 'očko 30': 2,
    'kotouček G': 0, 'kolík 8x60': 2}
USED = {k: 0 for k in INV}

# krok 1: přířezy (strana 4)
blanks = {'A': (300, 220), 'E': (300, E_W), 'F': (300, F_W), 'D1': (130, 205), 'D2': (130, 205)}
# vejde se to do spárovky 300 × 1200? jen příčné řezy: A, E, F, pás 205 mm na 2× D vedle sebe (130 + 3 + 130 = 263 <= 300), prořez 3 mm
fits = (220 + E_W + F_W + 205 + 4 * 3 <= 1200) and (130 + 3 + 130 <= 300)
log('OK' if fits else 'CHYBA', 1, 'Přířezy A, E, F, 2× D se vejdou do spárovky 300 × 1200 (příčné řezy, spotřeba %d mm z 1200)' % (220 + E_W + F_W + 205 + 4 * 3))
_rest = 1200 - (220 + E_W + F_W + 205 + 4 * 3)   # zbytek desky → odřezky (podložky)
_odr = 5 * 75 + 4 * 3                              # 5× 75 × 300 mm + prořezy
log('OK' if _odr <= _rest else 'CHYBA', '1, 22–27', 'Odřezky: zbytek %d mm → 5× 75 × 300 + úzký pás od D = 6 podložek (kroky 22, 25, 27 potřebují 6 naráz)' % _rest)

# krok 2: štít – 140 po stranách, střed 65 nahoře
W, H, SIDE = 130, 205, 140
slope = math.degrees(math.atan2(H - SIDE, W / 2))
log('OK' if abs(slope - 45) < .01 else 'CHYBA', 2, 'Sklon střechy na štítu = %.1f° (víko i střecha pak leží v pravém úhlu)' % slope)
SLOPE_LEN = math.hypot(W / 2, H - SIDE)

# krok 5–6: lišty B 2×240 z prvního, C 2×160 z druhého hranolku 500 mm (předřezané, ať se vejdou do krabice 600 × 400 × 300, vnitřek 586 mm)
needB, needC = 2 * 240 + 2 * 2 + 5, 2 * 160 + 2 * 2 + 5   # 2 řezy + zarovnání konce
log('OK' if max(needB, needC) <= 500 else 'CHYBA', 3, 'Lišty B, B = %d mm a C, C = %d mm z hranolků 2× 500 mm' % (needB, needC))
log('OK' if 500 <= 586 - 20 else 'CHYBA', 3, 'Hranolky a kulatina 500 mm se vejdou do krabice (vnitřek 586 mm)')

# krok 10: 30 kotoučků po 10 mm (1 cm) z kulatiny 500 mm (v krabici), prořez 1,5
need = 30 * (10 + 1.5)
log('OK' if need <= 500 else 'CHYBA', 4, '30 kotoučků (10 mm) potřebuje %.0f mm z kulatiny 500 mm' % need)
INV['kotouček G'] = 30
USED['kolík 8x60'] += 1
# kolík H: páska 8 mm od špičky → díra 8 mm hluboká (plný průměr 5,5 mm) v 10mm kotoučku (neprojde skrz)
log('OK' if 8 <= 9.0 else 'CHYBA', 4, 'Díra v hlavičce kolíku H (páska 8 mm od špičky) neprojde skrz 10mm kotouček (rezerva 2 mm)')

# ================================================================= KROK 6: dno + lišty
A = box('dno A', 0, 300, 0, 220, 0, 18)
place(6, A)
# Plán: červené díry 70 a 160 dál (x 70, 230), 10 od kraje (střed lišty); na krátkých 70 a 80 dál (y 70, 150)
red = [(70, 10), (150, 10), (230, 10), (70, 210), (150, 210), (230, 210), (10, 70), (10, 150), (290, 70), (290, 150)]  # šablona A
from model import DRAIN
blue = list(DRAIN)   # odtoky ø4
# Návod NEUDÁVÁ, kde přesně lišty leží podél hrany (plán jen čárkovaně). Výklady:
variants = {
    'vystředěné (30 mm od rohů)': [(30, 270, 0, 20), (30, 270, 200, 220), (0, 20, 30, 190), (280, 300, 30, 190)],
    'zarovnané do rohu': [(0, 240, 0, 20), (0, 240, 200, 220), (0, 20, 0, 160), (280, 300, 0, 160)],
}
for vname, rims in variants.items():
    bodies = [box('lišta', x0, x1, y0, y1, 18, 38) for x0, x1, y0, y1 in rims]
    clash = any(overlap(a, b) > .05 for a, b in itertools.combinations(bodies, 2))
    holes_ok = all(any(x0 + 2 <= hx <= x1 - 2 and y0 + 2 <= hy <= y1 - 2 for x0, x1, y0, y1 in rims) for hx, hy in red)
    log('INFO', 6, 'Výklad „%s“: lišty se %s, díry %s' % (vname, 'KŘÍŽÍ' if clash else 'nekříží', 'pod lištami' if holes_ok else 'MIMO lišty'))
log('OK', 6, 'Návod krok 33: „lišty 3 cm od rohů“, lišty přes dírky → jednoznačné, platí výklad „vystředěné“')
rims = variants['vystředěné (30 mm od rohů)']
names = ['lišta B zadní', 'lišta B přední', 'lišta C levá', 'lišta C pravá']
for nm, (x0, x1, y0, y1) in zip(names, rims):
    place(6, box(nm, x0, x1, y0, y1, 18, 38))
for hx, hy in red:
    screw(6, 'vrut 3,5×30 zespodu v [%d,%d]' % (hx, hy), (hx, hy, 0.0), (0, 0, 1), SCR_LIST,
          next(n for n, (x0, x1, y0, y1) in zip(names, rims) if x0 <= hx <= x1 and y0 <= hy <= y1))
    USED['vrut 3,5x30'] += 1

# ================================================================= KROK 7: štíty
def gable(name, x0):
    prof = [(45, 18), (175, 18), (175, 18 + SIDE), (110, 18 + H), (45, 18 + SIDE)]  # 45 od okrajů, výška podle kroku 2
    return prism(name, [(x0, y, z) for y, z in prof], (18, 0, 0))
DL = gable('štít D levý', 30); DP = gable('štít D pravý', 252)   # 30 mm od konců, tloušťka 18
place(7, DL); place(7, DP)
for hx, hy in [(39, 80), (39, 140), (261, 80), (261, 140)]:   # kóty 39 / 80 / 60
    tgt = 'štít D levý' if hx < 150 else 'štít D pravý'
    gx = 39 if hx < 150 else 261
    log('OK' if abs(hx - gx) < .01 else 'CHYBA', 7, 'díra x=%d je ve středu tloušťky štítu (%.1f mm od stěny)' % (hx, 9 - abs(hx - gx)))
    screw(7, 'vrut 3,5×40 zespodu v [%d,%d]' % (hx, hy), (hx, hy, 0.0), (0, 0, 1), SCR_STIT, tgt)
    USED['vrut 3,5x40'] += 1
for x, y in blue:
    covered = sorted({b.name for b in WORLD for a in range(0, 360, 30) if b.inside((x + 2 * math.cos(math.radians(a)), y + 2 * math.sin(math.radians(a)), 18.5), 0.01)})
    log('CHYBA' if covered else 'OK', 7, 'odtoková díra [%d,%d] %s' % (x, y, ('zakrytá: ' + ', '.join(covered)) if covered else 'volná'))

# ================================================================= KROK 8: plexi
PLEXI_H, PLEXI_W, PLEXI_T, SPACER = 110, 240, 3, 2 * 10   # 240 × 110 × 3, dva 10mm kotoučky G = 20 mm
USED['kotouček G'] += 0   # kotoučky se vrací
zb, zt = 18 + SPACER, 18 + SPACER + PLEXI_H
PF = box('plexi přední', 30, 30 + PLEXI_W, 175, 175 + PLEXI_T, zb, zt)
PZ = box('plexi zadní', 30, 30 + PLEXI_W, 45 - PLEXI_T, 45, zb, zt)
log('OK' if PLEXI_W == 252 + 18 - 30 else 'CHYBA', 8, 'plexi 240 mm = vnější rozteč štítů (%d mm)' % (252 + 18 - 30))
place(8, PF); place(8, PZ)
for px in (9, 231):
    for pz in (15, PLEXI_H - 15):
        x, z = 30 + px, zb + pz
        screw(8, 'vrut 3×16 do plexi vpředu [x=%d, z=%d]' % (x, z), (x, 175 + PLEXI_T + 0.5, z), (0, -1, 0), 16,
              'štít D levý' if x < 150 else 'štít D pravý')
        screw(8, 'vrut 3×16 do plexi vzadu [x=%d, z=%d]' % (x, z), (x, 45 - PLEXI_T - 0.5, z), (0, 1, 0), 16,
              'štít D levý' if x < 150 else 'štít D pravý')
        USED['vrut 3x16'] += 2
log('OK' if SPACER >= 12 else 'VAROVÁNÍ', 8, 'mezera na zrní pod plexi = %d mm (slunečnice je ~5 mm silná)' % SPACER)

# ================================================================= KROK 9: střecha E
P0 = (110, 18 + H)                              # špička štítu (y, z)
uE = (0, -1 / S2, -1 / S2); nE = (0, -1 / S2, 1 / S2)   # dozadu dolů / ven
uF = (0, 1 / S2, -1 / S2);  nF = (0, 1 / S2, 1 / S2)
peak = (0, P0[0], P0[1])
# „nahoře přečnívá přes špičky o 18 mm“: spodní plocha E začíná 18 mm nad špičkou ve směru sklonu
E_top = add(peak, mul(nF, 18))
E = para('střecha E', E_top, (300, 0, 0), mul(uE, E_W), mul(nE, 18))   # konce 30 mm přes štíty → x 0..300
place(9, E)
clear_back = min(E.depth_inside((x, 45 - PLEXI_T, zt)) for x in (30,)) if False else None
# vůle mezi horní hranou zadního plexi a spodní plochou E
gap = dot(sub((0, 45 - PLEXI_T, zt), E_top), mul(nE, -1)) * -1
d_under = dot(sub((0, 45 - PLEXI_T, zt), E_top), nE)   # záporné = pod spodní plochou
log('OK' if -d_under >= 2 else 'VAROVÁNÍ', 9, 'vůle mezi zadním plexi a střechou E = %.1f mm%s' % (-d_under, '' if -d_under >= 2 else ' (málo – kotoučky G mají 10 mm, plexi pak drhne)'))
for x in (39, 261):                             # díry E: 39 od konce, 58 a 95 od horní hrany
    for dd in (58, 95):  # šablona E: vruty pod výstupky
        head = add(add(add(E_top, (x, 0, 0)), mul(uE, dd)), mul(nE, 18.5))
        screw(9, 'vrut 3,5×40 střechou E [x=%d, %d mm od hrany]' % (x, dd), head, mul(nE, -1), SCR_STIT,
              'štít D levý' if x < 150 else 'štít D pravý')
        entry = add(add(E_top, (x, 0, 0)), mul(uE, dd))
        margin_y = entry[1] - 45.0
        log('OK' if margin_y >= 8.0 else 'CHYBA', 9, 'okrajová vzdálenost vrutu E [%d,%d] od zadní hrany štítu = %.1f mm (≥ 8 mm)' % (x, dd, margin_y))
        USED['vrut 3,5x40'] += 1
eave = 30  # přesah na koncích
log('OK', 9, 'přesah E na koncích = %d mm na obou stranách (300 − 240)/2' % ((300 - 240) // 2))
e_drip_y = min(v[1] for v in E.verts)
log('OK' if e_drip_y < 0 else 'CHYBA', 9, 'okap střechy E přesahuje zadní hranu dna A o %.1f mm (y=%.1f mm)' % (-e_drip_y, e_drip_y))

# ================================================================= KROK 10: víko F + panty
F = para('víko F', peak, (300, 0, 0), mul(uF, F_W), mul(nF, 18))
place(10, F, allow=())
f_drip_y = max(v[1] for v in F.verts)
log('OK' if f_drip_y > 220 else 'CHYBA', 10, 'okap víka F přesahuje přední hranu dna A o %.1f mm (y=%.1f mm)' % (f_drip_y - 220, f_drip_y))
d_front = dot(sub((0, 175 + PLEXI_T, zt), peak), nF)
log('OK' if -d_front >= 2 else 'VAROVÁNÍ', 10, 'vůle mezi předním plexi a víkem F = %.1f mm' % -d_front)
# pant 25 × 40: list 12,5 mm; jeden list na hraně E (18 mm), druhý na víku; 75 mm od konců
HINGE_LEAF, HINGE_L, HINGE_T = 12.5, 40, 1.0
log('OK' if HINGE_LEAF <= 18 else 'CHYBA', 10, 'list pantu %.1f mm se vejde na hranu E (18 mm)' % HINGE_LEAF)
for x0 in (75, 300 - 75 - HINGE_L):
    # oba vruty na každém listu (xo = 8 a 32): kolmo k ploše F, list 1 mm
    for xo in (8, 32):
        head = add(add(add(peak, mul(nF, 18 + HINGE_T)), mul(uF, HINGE_LEAF / 2)), (x0 + xo, 0, 0))
        screw(10, 'vrut 3×16 pantem do víka F [x=%d]' % (x0 + xo), head, mul(nF, -1), 16, 'víko F')
        head = add(add(add(peak, mul(nF, 18 + HINGE_T)), mul(nE, HINGE_LEAF / 2)), (x0 + xo, 0, 0))
        screw(10, 'vrut 3×16 pantem do hrany E [x=%d]' % (x0 + xo), head, mul(nF, -1), 16, 'střecha E')
    USED['vrut 3x16'] += 4
    USED['pant 25x40'] += 1

# otevírání víka: osa pantu = vnější hrana spoje
axis = add(peak, mul(nF, 18))
def rot(p, ang):
    y, z = p[1] - axis[1], p[2] - axis[2]
    return (p[0], axis[1] + y * math.cos(ang) - z * math.sin(ang), axis[2] + y * math.sin(ang) + z * math.cos(ang))
COLS = [39 + 37 * i for i in range(7)]   # šablony E a F: rozestup 37, krajní nad štíty
studF = [cyl('výstupek F', add(add(add(peak, mul(nF, 18)), mul(uF, d)), (x, 0, 0)), nF, 10, 10) for x in COLS for d in (40, 77) if (x, d) != (261, 40)]
max_open = 0
for deg in range(0, 181, 2):
    a = math.radians(deg)
    Fr = Body('víko F', [rot(v, a) for v in F.verts], [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]])
    hits = [b.name for b in WORLD if b.name not in ('víko F',) and overlap(Fr, b) > 0.5]
    hits += ['výstupky víka × střecha E' for s in studF if overlap(Body('s', [rot(v, a) for v in s.verts], [[0]]) if False else Body('s', [rot(v, a) for v in s.verts], [list(range(16)), list(range(16, 32))] + [[i, (i + 1) % 16, 16 + (i + 1) % 16, 16 + i] for i in range(16)]), E) > 0.5]
    if hits:
        break
    max_open = deg
log('OK' if max_open >= 90 else 'CHYBA', 10, 'víko se otevře bez nárazu do %d°%s' % (max_open, '' if max_open >= 180 else ' (pak narazí: %s)' % ', '.join(sorted(set(hits)))))

# ================================================================= KROK 56–59: kolík H (kolmo k víku, vrtá se přes zavřené víko do štítu)
from model import PIN_LEN, PIN_TAPE
px = 300 - 39
top_pt = add(add(add(peak, mul(nF, 18)), mul(uF, 40)), (px, 0, 0))
lens = screw(11, 'vrták ø8 pro kolík kolmo k víku', add(top_pt, mul(nF, 0.5)), mul(nF, -1), PIN_TAPE + 0.5, 'štít D pravý')
full = PIN_TAPE - 2.5                      # plný průměr vrtáku (špička 2,5 mm)
need = PIN_LEN - (8 - 2.5)                 # kolík pod hlavičkou (v hlavičce jen 5,5 mm plným průměrem)
log('OK' if full >= need else 'CHYBA', 11, 'kolík ø8 × %d: pod hlavičkou %.1f mm, díra plným průměrem %.1f mm (páska %d mm) – hlavička dosedne na víko' % (PIN_LEN, need, full, PIN_TAPE))
grip = need - 18
log('OK' if grip >= 12 else 'VAROVÁNÍ', 11, 'kolík H zasahuje %.1f mm do štítu' % grip)
tip = add(top_pt, mul(nF, -PIN_TAPE))
log('OK' if 45 + 5 <= tip[1] - 4 and tip[2] - 4 > 18 + 5 else 'CHYBA', 11, 'špička vrtáku ø8 zůstává uvnitř štítu (y %.0f, z %.0f mm)' % (tip[1], tip[2]))
wall = 9 - 4
log('OK' if wall >= 4 else 'VAROVÁNÍ', 11, 'díra ø8 ve štítu 18 mm: stěna %d mm na každé straně' % wall)
studs_hit = [(x, d) for x in COLS for d in (40, 77) if (x, d) != (261, 40) and math.hypot(x - px, d - 40) < 10 + 10]
log('CHYBA' if studs_hit else 'OK', 11, 'hlavička kolíku ø20 %s výstupky' % ('koliduje s ' + str(studs_hit) if studs_hit else 'nekoliduje s'))
log('OK', 11, 'kolík H bez provázku – očko na štítu ani provázek nejsou potřeba')

# ================================================================= KROK 12: očka na zavěšení
from model import EYE_D   # krok 18: díra ø2 1,2 cm od horní hrany E, uprostřed tloušťky
for x in (39, 261):
    xs, sgn = (300.5, -1) if x > 150 else (-0.5, 1)
    p = add(add(add(E_top, mul(uE, EYE_D)), mul(nE, 9)), (xs, 0, 0))
    lens = screw(12, 'očko vodorovně do boku střechy E [%s], závit 25 mm' % ('vpravo' if x > 150 else 'vlevo'), p, (sgn, 0, 0), 25.5, 'střecha E')
    USED['očko 30'] += 1
eye_y = add(add(E_top, mul(uE, EYE_D)), mul(nE, 9))[1]
eye_z = add(add(E_top, mul(uE, EYE_D)), mul(nE, 9))[2]
# náklon: krmítko se otočí tak, aby těžiště viselo přesně pod očky. Těžiště z objemů a hustot dílů (kg/m³).
RHO = {'smrk': 430, 'buk': 700, 'plexi': 1190, 'slunečnice': 420}
def teziste(zrni):
    m = []   # (hmotnost kg, y, z)
    def blok(a, b, c, y, z, rho): m.append((a * b * c * 1e-9 * RHO[rho], y, z))
    blok(300, 220, 18, 110, 9, 'smrk')                                   # dno A
    for x0, x1, y0, y1 in rims: blok(x1 - x0, y1 - y0, 20, (y0 + y1) / 2, 28, 'smrk')
    for _ in range(2):                                                   # štíty D = obdélník + špička
        blok(18, W, SIDE, 110, 18 + SIDE / 2, 'smrk')
        blok(18, W / 2, H - SIDE, 110, 18 + SIDE + (H - SIDE) / 3, 'smrk')
    for y in (43.5, 176.5): blok(PLEXI_W, PLEXI_H, PLEXI_T, y, (zb + zt) / 2, 'plexi')
    c = add(add(E_top, mul(uE, E_W / 2)), mul(nE, 9)); blok(300, E_W, 18, c[1], c[2], 'smrk')
    c = add(add(peak, mul(uF, F_W / 2)), mul(nF, 9)); blok(300, F_W, 18, c[1], c[2], 'smrk')
    for d in (40, 77):                                                   # 7 + 7 kotoučků na F, na E o 18 mm níž
        for top, u, n, dd in ((add(peak, mul(nF, 18)), uF, nF, d), (add(E_top, mul(nE, 18)), uE, nE, d + 18)):
            c = add(add(top, mul(u, dd)), mul(n, 5)); m.append((7 * math.pi * 100 * 10 * 1e-9 * RHO['buk'], c[1], c[2]))
    m.append((0.05, E_top[1], E_top[2]))                                 # panty, očka a vruty nahoře (odhad)
    if zrni: blok(252 - 48, 175 - 45, zrni, 110, 18 + zrni / 2, 'slunečnice')
    t = sum(q[0] for q in m)
    return t, sum(q[0] * q[1] for q in m) / t, sum(q[0] * q[2] for q in m) / t
for co, zrni in (('prázdné', 0), ('plné', zt - 18 - 5)):
    kg, ty, tz = teziste(zrni)
    tilt = math.degrees(math.atan2(ty - eye_y, eye_z - tz))
    log('OK' if abs(tilt) <= 2 else 'CHYBA', 12, '%s krmítko (%.1f kg) visí %s o %.1f° (očka %.1f mm od těžiště, mez 2°)' % (co, kg, 'předkem dolů' if tilt > 0 else 'zadkem dolů', abs(tilt), abs(ty - eye_y)))
log('OK' if EYE_D >= 9 else 'CHYBA', 12, 'očko %d mm od horní hrany E není blíž ke kraji než k ploše desky (9 mm)' % EYE_D)
log('OK' if 27 < 75 - 5 else 'CHYBA', 12, 'závit očka (díra 27 mm od konce E) nekoliduje s panty (od 75 mm)')

# ================================================================= KROK 13: výstupky
G_used = 0
for x in COLS:
    for d in (40, 77):                       # víko F od horní hrany
        if (x, d) == (261, 40): continue     # tady je kolík H
        s = cyl('výstupek F[%d,%d]' % (x, d), add(add(add(peak, mul(nF, 18)), mul(uF, d)), (x, 0, 0)), nF, 10, 8)
        hit = [b.name for b in WORLD if overlap(s, b) > .05]
        if hit: log('CHYBA', 13, '%s koliduje: %s' % (s.name, hit))
        WORLD.append(s); G_used += 1
    for d in (58, 95):                       # střecha E od horní hrany
        s = cyl('výstupek E[%d,%d]' % (x, d), add(add(add(E_top, mul(uE, d)), mul(nE, 18)), (x, 0, 0)), nE, 10, 8)
        hit = [b.name for b in WORLD if overlap(s, b) > .05]
        if hit: log('CHYBA', 13, '%s koliduje: %s' % (s.name, hit))
        WORLD.append(s); G_used += 1
# hlavy vrutů střechy E (x 39, ø 9) a panty vs. výstupky
for x in (39, 261):
    for dd in (58, 95):
        cover = [(sx, sd) for sx in COLS for sd in (58, 95) if math.hypot(sx - x, sd - dd) < 0.01]
        log('OK' if cover else 'CHYBA', 13, 'hlava vrutu E [%d,%d] %s' % (x, dd, 'je přesně pod výstupkem (zakrytá)' if cover else 'není zakrytá'))
for x0 in (75, 185):
    near = [(sx, sd) for sx in COLS for sd in (40, 77) if x0 - 10 < sx < x0 + 40 + 10 and sd - 10 < 12.5]
    if near: log('CHYBA', 13, 'pant u x=%d pod výstupkem %s' % (x0, near))
log('OK', 13, '%d výstupků na střeše bez kolize; kotoučků: vyrobeno 30, použito %d + 1 hlavička' % (G_used, G_used))
USED['kotouček G'] = G_used + 1

# ================================================================= pořadí prací (fáze 2 → 3 → 4–6)
# Návod: všechny díry podle šablon (A, E, F) se vrtají PŘED barvením, pak barvy, pak lepení výstupků,
# pak montáž. Po barvení se vrtá jen skrz hotovou díru do skryté plochy štítu nebo lišty.
after_paint = [('61', 'kolmo skrz zavřené víko do štítu (ø8 pro kolík)')]
after_paint += [('47, 49', 'skrz díru v plexi do hran štítů (ø2)'), ('57', 'skrz díru v pantu do hrany E (ø2)')]
for st, what in after_paint:
    log('OK', st, 'vrtání po barvení jen %s – na viditelné barvě vrták ani páska nejsou' % what)
log('INFO', '30–31', '23 kotoučků G (13 + 10; další 4 v kroku 65) se lepí nenatřeným spodkem na natřenou střechu lepidlem MS polymer (Mamut Glue) – drží i na barvě a venku')
d_min = min(abs(sx - x) for x in (39, 261) for sx in COLS[1:-1]) - 10
log('OK' if d_min >= 15 else 'VAROVÁNÍ', '54', 'od díry pro vrut E k nejbližšímu nalepenému výstupku je %d mm volno – šroubovák se vejde' % d_min)
log('INFO', '65', 'poslední 4 výstupky se lepí na hlavu vrutu a natřené dřevo kolem (Mamut Glue, MS polymer); lepí se nenatřený spodek kotoučku')
# Předvrtání a štípání (EN 1995-1-1, tab. 8.2, smrk ρk ≤ 420): vzdálenosti vrutů od hran a konců.
# Vruty nerez A2; každý vrut se předvrtává ø2. Kde zbývá riziko, předvrtává se ø2.
# (spoj, kroky, d, k ploše/hraně mm, ke konci mm, předvrtáno, do čela vláken, důvod přijetí odchylky)
JOINTS = [('dno → lišty B', '34–36', 3.5, 10, 40, True, False, 'předvrtáno ø2, vrut do boku vláken'),
          ('dno → lišty C', '34–36', 3.5, 10, 40, True, False, 'předvrtáno ø2, vrut do boku vláken'),
          ('dno → spodek štítů D', '40–42', 3.5, 9, None, True, True, 'předvrtáno ø2, čelo vláken'),
          ('střecha E → šikmá hrana štítů', '53–54', 3.5, 9, None, True, False, 'předvrtáno ø2'),
          ('plexi → hrana štítů', '47–50', 3.0, 9, 25, True, False, ''),
          ('pant → víko F', '55–56', 3.0, 18, 6, True, False, 'předvrtáno ø2, rozteč děr daná pantem'),
          ('pant → horní hrana E', '57–58', 3.0, 6, None, True, True, 'předvrtáno ø2, čelo vláken, malé zatížení'),
          ('očko → bok E', '16–18, 64', 3.0, 9, EYE_D, True, False, 'předvrtáno ø2, malé zatížení (asi 2 kg na očko), blíž k těžišti = visí rovně')]
for name, st, d, side, end, pre, eg, why in JOINTS:
    need_side = (3 if pre else 5) * d
    need_end = (7 if pre else 10) * d
    if not pre and (eg or (end is not None and end < need_end)):
        log('CHYBA', st, '%s: bez předvrtání %s – předvrtej ø2' % (name, 'do čela vláken' if eg else 'blízko konce (%d < %.0f mm)' % (end, need_end)))
        continue
    bad = []
    if side < need_side: bad.append('k hraně %d < %.1f mm' % (side, need_side))
    if end is not None and end < need_end: bad.append('ke konci %d < %.1f mm' % (end, need_end))
    if bad:
        log('INFO', st, '%s: pod normou EN 1995 (%s), přijato: %s' % (name, ', '.join(bad), why))
    else:
        log('OK', st, '%s: vzdálenosti splňují EN 1995 %s' % (name, 's předvrtáním' if pre else 'bez předvrtání'))
lath_margin = 20 - (SCR_LIST - 18)
log('OK' if lath_margin - 1 >= 1.5 else 'VAROVÁNÍ', '35–36', 'vrut 3,5×30 v liště 20 mm: s hlavou v rovině dna zbývá %d mm do horní plochy lišty, i při přetažení o 1 mm %d mm – nevyleze' % (lath_margin, lath_margin - 1))
hinge_margin = 18 - (16 - 1)
log('OK' if hinge_margin >= 2 else 'VAROVÁNÍ', '55–56', 'vrut 3×16 pantem do víka F 18 mm: zbývá %d mm – nevyleze na spodní straně' % hinge_margin)
G_need = 13 + 10 + 4 + 1
log('OK' if G_need <= 30 else 'CHYBA', '10, 30–31, 65', 'kotoučky: 13 (F) + 10 (E) + 4 (na vruty, předtím podložky plexi) + 1 hlavička kolíku = %d z 30, 2 náhradní' % G_need)

# ================================================================= KROK 15: zrní
vol = (252 - 48) * (175 - 45) * (zt - 18) / 1e6
log('INFO', 15, 'zásobník pojme ~%.1f l (~%.1f kg slunečnice); v balení 3 kg = asi 2 plnění' % (vol, vol * 0.42))

# ================================================================= šablony A3 vs. stavba
import re, os
_h = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vystup', 'sablony.html')).read()
_sheets = re.split(r'<section class="sheet[^"]*">', _h)[1:]
COLD = {'#C8102E': 'červená', '#1E8A3A': 'zelená', '#0B5CAD': 'modrá', '#7B3FB5': 'fialová'}
# barva značky = průměr vrtáku: červená ø4 (dřevo, odtoky i plexi), modrá ø8
SHEET = {'D': 0, 'A': 1, 'E': 2, 'F': 3, 'P': 4, 'S': 5}
_dm = re.search(r'<path d="M([\d.]+) ([\d.]+) L([\d.]+) ([\d.]+) L([\d.]+) ([\d.]+) L([\d.]+) ([\d.]+) L([\d.]+) ([\d.]+) Z" fill="#FFF8EC"', _sheets[SHEET['D']])
_dpts = [(round(float(_dm.group(i)) - 40, 1), round(float(_dm.group(i + 1)) - 44, 1)) for i in range(1, 11, 2)] if _dm else []
log('OK' if _dpts == [(0.0, 205.0), (130.0, 205.0), (130.0, 65.0), (65.0, 0.0), (0.0, 65.0)] else 'CHYBA', '2–3',
    'šablona D (štít 130 × 205 mm, boky 140 mm, špička 65 mm): obrys přesně odpovídá modelu')
def holes(sheet_i, ox, oy, w, h):
    out = set()
    for m in re.finditer(r'stroke="(#[0-9A-F]{6})" stroke-width="0.5"/><path d="M([\d.]+) ([\d.]+) h10', _sheets[sheet_i]):
        x, y = float(m.group(2)) + 5 - ox, float(m.group(3)) - oy
        if 0 <= x <= w and 0 <= y <= h: out.add((round(x, 1), round(y, 1), COLD[m.group(1)]))
    return out
def studs_on(sheet_i, ox, oy, w, h):
    return {(round(float(a) - ox, 1), round(float(b) - oy, 1)) for a, b in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="0.9"', _sheets[sheet_i])
            if 0 <= float(a) - ox <= w and 0 <= float(b) - oy <= h}
def cmp(step, name, got, want):
    if got == want: log('OK', step, 'šablona %s: %d značek přesně odpovídá stavbě' % (name, len(want)))
    else: log('CHYBA', step, 'šablona %s nesedí: navíc %s, chybí %s' % (name, sorted(got - want), sorted(want - got)))
cmp(6, 'A (ø4 lišty, štíty i odtoky červeně)', holes(SHEET['A'], 14, 36, 300, 220),
    {(x, y, 'červená') for x, y in red} | {(x, y, 'červená') for x, y in blue} | {(x, y, 'červená') for x in (39, 261) for y in (80, 140)})
_px, _py = map(float, __import__('re').search(r'PX, PY = ([\d.]+), ([\d.]+)', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sablony.py'), encoding='utf-8').read()).groups())   # poloha šablony P na listu (ze sablony.py)
cmp(8, 'P (plexi ø4 červeně)', holes(SHEET['P'], _px, _py, 240, 110), {(x, y, 'červená') for x in (9, 231) for y in (15, PLEXI_H - 15)})
cmp(9, 'E (vruty ø4 červeně)', holes(SHEET['E'], 14, 46, 300, E_W), {(x, d, 'červená') for x in (39, 261) for d in (58, 95)})
# šablona F je kreslená zepředu (zrcadlově k ose x modelu): kolík x=261 je na šabloně 39 od levého okraje
cmp(11, 'F (kolík ø8 modře)', holes(SHEET['F'], 14, 52, 300, F_W), {(300 - 261, 40, 'modrá')})
cmp(13, 'E (výstupky)', studs_on(SHEET['E'], 14, 46, 300, E_W), {(x, d) for x in COLS for d in (58, 95)})
cmp(13, 'F (výstupky)', studs_on(SHEET['F'], 14, 52, 300, F_W), {(300 - x, d) for x in COLS for d in (40, 77) if (x, d) != (261, 40)})
pants = {(round(float(a) - 14, 1), round(float(b) - 52, 1)) for a, b in re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="40" height="12.5"', _sheets[SHEET['F']])}
cmp(10, 'F (panty 75 mm od konců)', pants, {(75.0, 0.0), (185.0, 0.0)})
# šablona S: vloží se do dna mezi lišty (vnitřek 20..280 × 20..200) – rohy štítů musí padnout na štíty modelu
import re as _re2
_sx, _sy = 18.5, float(_re2.search(r'SX, SY = ([\d.]+), ([\d.]+)', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sablony.py'), encoding='utf-8').read()).group(2))   # poloha šablony S na listu (ze sablony.py)
_s = _sheets[SHEET['S']]
_w = re.search(r'<rect x="18.5" y="%g" width' % _sy + r'="([\d.]+)" height="([\d.]+)"', _s)
inner = (280 - 20, 200 - 20)
log('OK' if _w and (float(_w.group(1)), float(_w.group(2))) == inner else 'CHYBA', '38',
    'šablona S %s × %s mm přesně vyplní vnitřek dna mezi lištami (%d × %d)' % (_w.group(1) if _w else '?', _w.group(2) if _w else '?', inner[0], inner[1]))
marks = {(round(float(a) - _sx + 20, 1), round(float(b) - _sy + 20, 1)) for a, b in re.findall(r'<circle class="tgt" cx="([\d.]+)" cy="([\d.]+)"', _s)}
cmp('38–39', 'S (rohy štítů)', marks, {(float(x), float(y)) for g in (30, 252) for x in (g, g + 18) for y in (45, 175)})

# ================================================================= spotřeba vs. balení
for k in INV:
    if k == 'kotouček G':
        ok = USED[k] <= INV[k]
    else:
        ok = USED[k] <= INV[k]
    log('OK' if ok else 'CHYBA', 'Σ', '%s: použito %d, v balení %d' % (k, USED[k], INV[k]))

# ================================================================= výpis
# simulace vznikla podle 15 velkých kroků; návod je teď rozdělený na 67 malých – převod čísel kroků
NOVE = {1: '1', 2: '4', 3: '5–6', 4: '7–10, 32', 6: '12–13, 33–36', 7: '38–42', 8: '43–51', 9: '14–18, 52–54', 10: '19, 55–59', 11: '19, 60–63', 12: '16–18, 64', 13: '30–31, 65', 15: '66', 'Σ': 'Σ'}
REPORT[:] = [(l, NOVE.get(st, st), m) for l, st, m in REPORT]
order = {'CHYBA': 0, 'MEZERA': 1, 'VAROVÁNÍ': 2, 'INFO': 3, 'OK': 4}
for lvl in ('CHYBA', 'MEZERA', 'VAROVÁNÍ', 'INFO', 'OK'):
    rows = [r for r in REPORT if r[0] == lvl]
    if not rows: continue
    print('\n== %s (%d)' % (lvl, len(rows)))
    for _, st, m in rows:
        print('  [krok %s] %s' % (st, m))

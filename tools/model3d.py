#!/usr/bin/env python3
"""Geometrie hotového krmítka pro 3D prohlížeč v Pomocníkovi (pomocnik/3d/krmitko.json).

Bere tělesa přímo z model.py (jediný zdroj rozměrů), rozdělí je na díly (A–H, pant, očko …)
a pohybové skupiny (víko se otvírá, kolík se vytahuje, díly se rozkládají).
Souřadnice v mm jako v modelu: x délka, y hloubka (víko F vpředu = +y), z výška.

Spuštění: python3 tools/model3d.py   (pak cd viewer3d && npm run build, jen když se měnil viewer.js)
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'generator'))
from model import *          # noqa: E402,F403
from render3d import MATS    # noqa: E402

G_, Y_, R_ = 'green', 'yellow', 'red'


def r1(v): return round(v, 1)

solids = []   # (skupina, díl, Solid)
hide_x = []   # hlavičky vrutů, které v rentgenu nahradí celé vruty


def put(g, d, ss):
    for s in ss:
        solids.append((g, d, s))


put('A', 'A', [base(G_)])
put('A', 'odtok', drainsA())
r = rims(G_)
put('B1', 'B', [r[0]]); put('B2', 'B', [r[1]]); put('C1', 'C', [r[2]]); put('C2', 'C', [r[3]])
put('D1', 'D', [gable(GABLE_X[0], Y_)]); put('D2', 'D', [gable(GABLE_X[1], Y_)])
pl = plexi()
put('P1', 'P', [pl[0]]); put('P2', 'P', [pl[1]])
ps = plexi_screws()
put('P1', 'vrut', ps[:4]); put('P2', 'vrut', ps[4:]); hide_x.extend(ps)
put('E', 'E', [roofE(R_)])
for q in studs(R_, 'E'):   # 4 krajní kotoučky na E se lepí až v kroku 65 (zakryjí hlavy vrutů)
    put('E4' if abs(q.c[0] - 39) < 5 or abs(q.c[0] - 261) < 5 else 'E', 'G', [q])
put('O', 'ocko', eye(300, 1) + eye(0, -1))
put('F', 'F', [roofF(R_)])
put('F', 'G', studs(R_, 'F'))
put('F', 'dirka', [pin_hole()])
put('H', 'H', pin(m=R_, shaft=True))
put('D2', 'dirka', [cyl(add(Fpt(PIN_P[0], PIN_P[1], -18), sc(nF, 0.3)), sc(nF, -1), 4, 0.4, 'dark', n=24)])   # o 0,3 mm nad hranou štítu – jinak se plochy přetahují   # ústí díry pro kolík v hraně štítu (vidět po otevření)

# panty: list na víku F a jeho vruty se otáčí s víkem, zbytek zůstává na střeše E
for s in hinges():
    o = add(AX, (s.c[0], 0, 0))
    d = sub(s.c, o)
    f, e = dot(d, uF), dot(d, nE)
    put('F' if f > e + 1 else 'PE', 'pant', [s])
    if len(s.verts) == 28: hide_x.append(s)   # hlavička vrutu pantu (válec n=14)   # PE: při otvírání stojí se střechou E, při rozložení jede s víkem F (pant zůstane celý)

# ---- rentgen: vruty a díry (zobrazí se jen po zapnutí „Vruty“) ----
xray = []
def putx(g, d, ss):
    for s in ss:
        solids.append((g, d, s)); xray.append(s)

HB = [(x, y) for x in (70, 150, 230) for y in (10, 210)]      # dno → dlouhé lišty B
HC = [(x, y) for x in (10, 290) for y in (70, 150)]           # dno → krátké lišty C
HD = [(x, y) for x in (39, 261) for y in (80, 140)]           # dno → štíty D
D_OF = lambda x: 'D1' if x < 150 else 'D2'
screws = {}   # skupina vrutu → kam patří (pro rozložení a čárkovanou čáru k díře)
sets = {}     # skupina vrutu → (sada, etapa stavby)
hst = {}      # díra → etapa, kdy se do ní šroubuje
SET, ST = '', 0


def vrut(g_in, g_to, tip, w, L, head, t_in, pull, d, hole_in=True):
    """Vrut se špičkou tip, hlavou ve směru w; t_in = tloušťka dílu pod hlavou (průchozí díra ø4), zbytek jde do g_to (předvrt ø2)."""
    k = 'S%d' % len(screws)
    w = nrm(w)
    entry = add(tip, sc(w, L - t_in))
    putx(k, d, screw(tip, w, L, head))
    h2 = cyl(add(tip, sc(w, -1)), w, 1.1, L - t_in + 1.2, 'drill2', n=10); hst[id(h2)] = ST
    putx(g_to, 'dira2', [h2])
    if hole_in:
        h4 = cyl(add(entry, sc(w, -0.2)), w, 2.1, t_in + 0.4, 'drill4', n=12); hst[id(h4)] = ST
        putx(g_in, 'dira4', [h4])
    screws[k] = {'in': g_in, 'to': g_to, 'w': [r1(c) for c in w], 'pull': pull, 'a': [r1(c) for c in tip], 'b': [r1(c) for c in entry], 'set': SET, 'st': ST}
    sets[k] = (SET, ST)


SET, ST = 'vruty-dno-B', 19
for x, y in HB: vrut('A', 'B1' if y < 100 else 'B2', (x, y, 30), (0, 0, -1), 30, 4, 18, 45, 'vrut35')
SET = 'vruty-dno-C'
for x, y in HC: vrut('A', 'C1' if x < 150 else 'C2', (x, y, 30), (0, 0, -1), 30, 4, 18, 45, 'vrut35')
SET, ST = 'vruty-dno-D', 20
for x, y in HD: vrut('A', D_OF(x), (x, y, SCR_STIT), (0, 0, -1), SCR_STIT, 4, 18, 45, 'vrut35')
SET, ST = 'vruty-plexi', 22
for g, y, sg in (('P1', 178, 1), ('P2', 42, -1)):
    for x in (39, 261):
        for z in (53, 133):
            vrut(g, D_OF(x), (x, y - sg * 16, z), (0, sg, 0), 16, 3, 3, 30, 'vrut3')
SET, ST = 'vruty-strecha', 23
for x in (39, 261):
    for dd in E_SCREW_D:
        vrut('E', D_OF(x), Ept(x, dd, -SCR_STIT), nE, SCR_STIT, 4, 18, 45, 'vrut35')
SET = 'vruty-pant'
# panty: vruty 3 × 16 přes list pantu do víka F a do horní hrany střechy E
for x in HINGE_X:
    for xo in (8, 32):
        ST = 24
        vrut('F', 'F', add(add(add(AX, (x + xo, 0, 0)), sc(uF, 6)), sc(nF, -16 + HINGE_T)), nF, 16, 2.6, HINGE_T, 25, 'vrut3', hole_in=False)
        ST = 25
        vrut('PE', 'E', add(add(add(AX, (x + xo, 0, 0)), sc(nE, 6)), sc(nF, -16 + HINGE_T)), nF, 16, 2.6, HINGE_T, 25, 'vrut3', hole_in=False)
# očka: závit do čela střechy E
for xs, sg in ((300, 1), (0, -1)):
    putx('O', 'ocko', [cyl(eye_base(xs, sg), (-sg, 0, 0), 1.6, 16, 'metal', n=10)])
# díra ø8 pro kolík: přes víko F a do štítu D
putx('F', 'dira8', [cyl(Fpt(PIN_P[0], PIN_P[1], -18.1), nF, 4.3, 18.2, 'drill8', n=20)])
putx('D2', 'dira8', [cyl(add(Fpt(PIN_P[0], PIN_P[1], -18), sc(nF, -36.2)), nF, 4.3, 35.8, 'drill8', n=20)])
# odtoky ø4 skrz dno
putx('A', 'odtok', [cyl((x, y, -0.2), (0, 0, 1), 2.1, 18.4, 'drill4', n=12) for x, y in DRAIN])

SEED_BOXES = [[48, 252, 45, 175, 18, 92], [70, 230, 178, 194, 18, 22], [70, 230, 26, 42, 18, 22]]



# ---- stavba po etapách: jak vypadají díly po každém kroku návodu ----
# Na začátku leží na stole (y ≥ 280, před krmítkem) materiál z krabice: desky A, E, F, 2× D (ještě obdélníky),
# 2 hranolky a kulatina. Pak se řeže, vrtá, natírá a lepí; od kroku 33 díly ze stolu odlétají na místo.
NE = 99
ETAPY = [
    (1, 'V krabici', '1', 'Desky A, E, F, 2× D, 2 hranolky a kulatina'),
    (1, 'Štíty D', '2–3', 'Šablona D: rohy za čarou (červeně) půjdou pryč'),
    (1, 'Štíty D', '4', 'Rohy uříznuté – štíty mají tvar domečku'),
    (1, 'Lišty B', '5', 'Z prvního hranolku 2 dlouhé lišty B'),
    (1, 'Lišty C', '6', 'Z druhého hranolku 2 krátké lišty C'),
    (1, 'Kulatina', '7–9', 'Do konce kulatiny díra ø8 – bude z něj hlavička kolíku'),
    (1, 'Kotoučky', '10–11', '30 kotoučků po 1 cm, všechno obroušené'),
    (2, 'Dno A', '12–13', 'Díry ø4 podle šablony A: na vruty a odtoky'),
    (2, 'Střecha E', '14–15', 'Důlky na kotoučky a 4 díry ø4 na vruty'),
    (2, 'Střecha E', '16–18', 'Dírky ø2 na očka v obou koncích'),
    (2, 'Víko F', '19–20', 'Důlky na kotoučky a na kolík'),
    (3, 'Barvy', '21–22', 'Dno zelené – horní plocha zůstane holá'),
    (3, 'Barvy', '23', 'Lišty B a C zelené'),
    (3, 'Barvy', '24–26', 'Štíty žluté – vnitřní strana holá'),
    (3, 'Barvy', '27', 'Střecha E a víko F červené'),
    (3, 'Barvy', '28–29', 'Kotoučky červené'),
    (3, 'Výstupky', '30', '13 kotoučků na víko F'),
    (3, 'Výstupky', '31', '10 kotoučků na střechu E'),
    (3, 'Kolík', '32', 'Dřívko v kotoučku s dírou = kolík H'),
    (4, 'Dno', '33–37', 'Lišty B a C přišroubované zespodu ke dnu A'),
    (5, 'Zásobník', '38–42', 'Štíty D na dně – vruty zespodu'),
    (5, 'Plexi', '43–46', 'Díry ø4 v plexi, hrany obroušené, fólie pryč'),
    (5, 'Zásobník', '47–51', 'Plexi zepředu a zezadu, vruty 3 × 16'),
    (6, 'Střecha', '52–54', 'Pevná střecha E – 4 vruty do štítů'),
    (6, 'Panty', '55–56', 'Panty přišroubované k víku F'),
    (6, 'Víko', '57–59', 'Víko F na pantech ke střeše E'),
    (6, 'Kolík', '60–61', 'Díra ø8 přes víko do štítu'),
    (6, 'Kolík', '62–63', 'Kolík H drží víko zavřené'),
    (7, 'Očka', '64', 'Očka na šňůru v koncích střechy'),
    (7, 'Kotoučky', '65', 'Poslední 4 kotoučky zakryjí vruty ve střeše'),
    (7, 'Slunečnice', '66', 'Víko otevři a nasyp slunečnici'),
    (7, 'Na stromě', '67', 'Pověs na větev – a ptáci přiletí!'),
]
KROK_ETAPA = {}
for i, (_, _, kr, _) in enumerate(ETAPY):
    a_, b_ = (kr.split('–') + [kr])[:2]
    for n in range(int(a_), int(b_) + 1): KROK_ETAPA[n] = i
assert sorted(KROK_ETAPA) == list(range(1, 68)), 'etapy musí pokrýt kroky 1–67'
S_ = {k: i for i, k in enumerate(['krabice', 'sabD', 'rezD', 'rezB', 'rezC', 'kulatina', 'kotoucky', 'vrtA', 'vrtE', 'ockaE', 'dulkyF',
                                   'barvaA', 'barvaBC', 'barvaD', 'barvaEF', 'barvaG', 'lepF', 'lepE', 'kolik', 'dno', 'stity', 'vrtP',
                                   'plexi', 'strecha', 'pantyF', 'viko', 'vrt8', 'kolikH', 'ocka', 'G4', 'slunecnice', 'strom'])}
assert len(S_) == len(ETAPY)
# skupina → [na stole od etapy, namontovaná v etapě]
GRP_ST = {'A': [0, 19], 'B1': [3, 19], 'B2': [3, 19], 'C1': [4, 19], 'C2': [4, 19], 'D1': [0, 20], 'D2': [0, 20],
          'P1': [21, 22], 'P2': [21, 22], 'E': [0, 23], 'E4': [NE, 29], 'F': [0, 25], 'PE': [24, 25], 'H': [18, 27], 'O': [NE, 28], 'T': [0, 0]}
PAINT = {'A': 11, 'B1': 12, 'B2': 12, 'C1': 12, 'C2': 12, 'D1': 13, 'D2': 13, 'E': 14, 'F': 14}   # kdy se díl natře
EXTRA = {}    # id tělesa → [od, montáž, do, nátěr] pro tělesa, která jsou jen během stavby


def extra(g, d, ss, st):
    for s in ss:
        solids.append((g, d, s)); EXTRA[id(s)] = st


# štíty D jsou v krabici obdélníky 130 × 205: rohy za čarou (krok 3 červeně) se v kroku 4 uříznou
for g, x0 in (('D1', GABLE_X[0]), ('D2', GABLE_X[1])):
    rohy = lambda m: [prism([(x0, 45, 158), (x0, 45, 223), (x0, 110, 223)], (18, 0, 0), m),
                      prism([(x0, 175, 158), (x0, 110, 223), (x0, 175, 223)], (18, 0, 0), m)]
    extra(g, 'D', [box(x0, x0 + 18, 45, 175, 18, 223, 'wood')], [0, 20, 1, -1])   # celý obdélník (krok 1)
    extra(g, 'odpad', rohy('cut'), [1, 20, 2, -1])
# hranolky 20 × 20 × 500 a kulatina ø20 × 500 na stole
extra('T', 'hranolek', [box(-280, 220, 590, 610, 0, 20, 'wood')], [0, NE, 3, -1])
extra('T', 'hranolek', [box(-280, 220, 630, 650, 0, 20, 'wood')], [0, NE, 4, -1])
extra('T', 'kulatina', [cyl((-280, 690, 10), (1, 0, 0), 10, 500, 'wood2')], [0, NE, 6, -1])
extra('T', 'dirka', [cyl((220, 690, 10), (1, 0, 0), 4, 0.4, 'dark', n=20)], [5, NE, 6, -1])
# 30 kotoučků: 13 na víko F, 10 na střechu E, 1 s dírou na kolík, 4 na konec, 2 náhradní
pryc = [16] * 13 + [17] * 10 + [18] + [29] * 6
for i in range(30):
    x, y = 260 + (i % 10) * 26, 715 + (i // 10) * 26
    extra('T', 'G', [cyl((x, y, 0), (0, 0, 1), 10, 10, 'red')], [6, NE, pryc[i], 15])
    if pryc[i] == 18: extra('T', 'dirka', [cyl((x, y, 10), (0, 0, 1), 4, 0.4, 'dark', n=20)], [6, NE, 18, -1])
# důlky po šablonách E a F (zmizí pod kotoučky), dírky ø2 na očka
for x in STUD_X:
    for d in STUD_D:
        if x not in (39, 261):
            extra('E', 'dulek', [cyl(Ept(x, d + 18, 0.05), nE, 1.5, 0.35, 'dark', n=12)], [8, 23, 17, -1])
        extra('F', 'dulek', [cyl(Fpt(x, d, 0.05), nF, 1.5, 0.35, 'dark', n=12)], [10, 25, 26 if (x, d) == PIN_P else 16, -1])
for xs, sg in ((300, 1), (0, -1)):
    extra('E', 'dira2', [cyl(add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (xs, 0, 0)), (sg, 0, 0), 1.2, 0.45, 'dark', n=14)], [9, 23, 28, -1])


def etapa(g, d, s):
    if id(s) in EXTRA: return EXTRA[id(s)]
    if g in sets: return [NE, sets[g][1], NE, -1]
    if d == 'G': return {'E4': [NE, 29, NE, 15], 'E': [17, 23, NE, 15], 'F': [16, 25, NE, 15]}[g]
    if d == 'pant': return [24, 25, NE, -1]
    if d in ('dira8', 'dirka'): return [26, 26, NE, -1]
    if d == 'odtok': return [7, 19, NE, -1]
    if id(s) in hst:
        m = hst[id(s)]
        if d == 'dira4': return [{'A': 7, 'E': 8}.get(g, 21), m, m, -1]   # díra ø4 je vidět, dokud do ní nepřijde vrut
        return [NE, m, NE, -1]
    if d == 'vrut': return [NE, 22, NE, -1]
    if g == 'H': return [18, 27, NE, 15]
    if d == 'D': return [1, 20, NE, 13]   # tvar štítu (od kroku 2; v kroku 1 je místo něj obdélník)
    return GRP_ST[g] + [NE, PAINT.get(g, -1)]


# kde díly čekají na stole: otočení (kvaternion) a kam přijde jejich střed; dno stolu z = 0
def q_ax(ax, deg):
    h = math.radians(deg) / 2; ax = nrm(ax)
    return (ax[0] * math.sin(h), ax[1] * math.sin(h), ax[2] * math.sin(h), math.cos(h))
def q_mul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)
def q_rot(q, v):
    u = q[:3]; w = q[3]
    t_ = sc(cross(u, v), 2)
    return add(add(v, sc(t_, w)), cross(u, t_))
STUL = {   # skupina: (díly, otočení, střed x, y na stole)
    'A': (['A'], (0, 0, 0, 1), 150, 390),
    'B1': (['B'], (0, 0, 0, 1), -160, 600), 'B2': (['B'], (0, 0, 0, 1), 90, 600),
    'C1': (['C'], q_ax((0, 0, 1), 90), -200, 640), 'C2': (['C'], q_ax((0, 0, 1), 90), -30, 640),
    'D1': (['D'], q_ax((0, 1, 0), 90), -150, 345), 'D2': (['D'], q_mul(q_ax((0, 0, 1), 180), q_ax((0, 1, 0), -90)), -150, 495),
    'E': (['E'], q_ax((1, 0, 0), -45), 480, 372), 'F': (['F'], q_ax((1, 0, 0), 45), 480, 580),
    'P1': (['P'], q_ax((1, 0, 0), 90), 150, 345), 'P2': (['P'], q_ax((1, 0, 0), -90), 150, 465),
    'H': (['H'], q_ax((1, 0, 0), 225), 580, 740),
}
CEK = {}
for g, (ds, q, tx, ty) in STUL.items():
    V = [v for gg, d, s in solids if gg == g and d in ds and s not in xray for v in s.verts]
    c = tuple((min(v[i] for v in V) + max(v[i] for v in V)) / 2 for i in range(3))
    R = [q_rot(q, v) for v in V]
    rc = q_rot(q, c)
    CEK[g] = {'c': [r1(x) for x in c], 't': [tx, ty, r1(rc[2] - min(v[2] for v in R))], 'q': [round(x, 5) for x in q]}
CEK['PE'] = CEK['F']   # panty jedou s víkem


out_solids = []
for g, d, s in solids:
    m = s.mat
    out_solids.append({**({'x': 1} if s in xray else {'x': 2} if s in hide_x else {}), 'g': g, 'd': d, 'm': m, 'st': etapa(g, d, s),
                       **({'set': sets[g][0]} if g in sets else {}), 'v': [r1(c) for p in s.verts for c in p], 'f': s.faces,
                       **({'s': sorted(s.smooth)} if s.smooth else {}),
                       **({'fm': {str(k): v for k, v in s.face_mat.items()}} if s.face_mat else {})})

# rozměry dílů pro měření – spočítané z těles modelu (žádné rozměry natvrdo)
def ext(sol, osa): return max(dot(v, osa) for v in sol.verts) - min(dot(v, osa) for v in sol.verts)
def mm(*v): return ' × '.join(('%g' % round(x, 1)).replace('.', ',') for x in v) + ' mm'
_A, _B, _C, _D, _P = base(G_), rims(G_)[0], rims(G_)[2], gable(GABLE_X[0], Y_), plexi()[0]
_X, _Y, _Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
_G = studs(R_, 'E')[0]
_H = [q for q in pin(m=R_, shaft=True) if ext(q, nF) > 20][0]   # dřík kolíku
ROZMERY = {
    'A': mm(ext(_A, _X), ext(_A, _Y), ext(_A, _Z)), 'B': mm(ext(_B, _X), ext(_B, _Y), ext(_B, _Z)),
    'C': mm(ext(_C, _Y), ext(_C, _X), ext(_C, _Z)), 'D': mm(ext(_D, _Y), ext(_D, _Z), ext(_D, _X)),
    'P': mm(ext(_P, _X), ext(_P, _Z), ext(_P, _Y)),
    'E': mm(ext(roofE(R_), _X), E_W, ext(_A, _Z)), 'F': mm(ext(roofF(R_), _X), F_W, ext(_A, _Z)),
    'G': 'ø' + mm(ext(_G, _X), ext(_G, nE)), 'H': 'kolík ø' + mm(ext(_H, _X), ext(_H, nF)) + ' a kotouček G',
    # kování a vrtáky podle nákupního seznamu
    'pant': '40 × 25 mm', 'vrut35': '3,5 × 30 mm do lišt, 3,5 × 40 mm do štítů', 'vrut3': '3 × 16 mm', 'vrut': '3 × 16 mm',
    'odtok': 'ø4 mm', 'dira8': 'ø8 mm', 'dira2': 'ø2 mm', 'dira4': 'ø4 mm', 'dirka': 'ø8 mm',
}

GX = {'D1': -120, 'D2': 120}
mE = add(sc(nE, 120), (0, 0, 220)); mF = add(sc(nF, 210), (0, 0, 130))
data = {
    'mats': {**{k: {'c': v[0], 'a': v[1]} for k, v in MATS.items()}, 'cut': {'c': '#E58A8A', 'a': 1}, 'drill2': {'c': '#1E8A3A', 'a': 1}, 'drill4': {'c': '#C8102E', 'a': 1}, 'drill8': {'c': '#0B5CAD', 'a': 1}},
    'screws': screws,
    'solids': out_solids,
    'eyes': [{'c': [r1(c) for c in eye_ov(xs, sg)['pts'][0]], 'R': EYE_R - 1.3, 'w': 1.3} for xs, sg in ((300, 1), (0, -1))],
    'etapy': [{'faze': f, 'nazev': n, 'kroky': k, 'text': t} for f, n, k, t in ETAPY],
    'krok_etapa': KROK_ETAPA,
    'grp_st': GRP_ST,
    'cek': CEK,
    'eye_st': [NE, 28, NE, -1],
    'barvy_faze': {1: '#E07B00', 2: '#0B5CAD', 3: '#B83280', 4: '#2E8B57', 5: '#0E8C8C', 6: '#C8402E', 7: '#7A55C2'},
    # cíle, na které může ukázat Pomocník ([[3d:<cíl>:<stav>…]])
    'cile': {
        'A': {'t': 'Dno A', 'parts': ['A']}, 'B': {'t': 'Lišty B', 'parts': ['B']}, 'C': {'t': 'Lišty C', 'parts': ['C']},
        'D': {'t': 'Štíty D', 'parts': ['D']}, 'P': {'t': 'Plexi P', 'parts': ['P']}, 'E': {'t': 'Střecha E', 'parts': ['E']},
        'F': {'t': 'Víko F', 'parts': ['F']}, 'G': {'t': 'Kotoučky G', 'parts': ['G']}, 'H': {'t': 'Kolík H', 'parts': ['H']},
        'pant': {'t': 'Panty', 'parts': ['pant']}, 'ocko': {'t': 'Očka', 'parts': ['ocko']},
        'odtok': {'t': 'Odtokové dírky', 'parts': ['odtok']}, 'dira-kolik': {'t': 'Díra pro kolík', 'parts': ['dira8', 'dirka']},
        'slunecnice': {'t': 'Slunečnice', 'parts': ['seed']},
        'vruty-dno': {'t': 'Vruty ve dně', 'sets': ['vruty-dno-B', 'vruty-dno-C', 'vruty-dno-D']},
        'vruty-dno-B': {'t': 'Vruty ze dna do lišt B', 'sets': ['vruty-dno-B']},
        'vruty-dno-C': {'t': 'Vruty ze dna do lišt C', 'sets': ['vruty-dno-C']},
        'vruty-dno-D': {'t': 'Vruty ze dna do štítů D', 'sets': ['vruty-dno-D']},
        'vruty-plexi': {'t': 'Vruty v plexi', 'sets': ['vruty-plexi']},
        'vruty-strecha': {'t': 'Vruty ve střeše E', 'sets': ['vruty-strecha']},
        'vruty-pant': {'t': 'Vruty v pantech', 'sets': ['vruty-pant']},
    },
    'rozmery': ROZMERY,
    'seeds': SEED_BOXES,
    'lid': {'y': AX[1], 'z': AX[2], 'open': math.pi},
    'pin': {'dir': [r1(c) for c in nF], 'lift': 75},
    # rozložení: posun skupin (mm)
    'explode': {'A': [0, 0, 0], 'B1': [0, 0, 50], 'B2': [0, 0, 50], 'C1': [0, 0, 50], 'C2': [0, 0, 50], 'T': [0, 0, 0], 'D1': [-120, 0, 130], 'D2': [120, 0, 130],
                'P1': [0, 130, 130], 'P2': [0, -130, 130], 'E': [r1(c) for c in mE], 'F': [r1(c) for c in mF],
                'H': [r1(c) for c in add(mF, sc(nF, 90))], 'PE': [r1(c) for c in mF], 'E4': [r1(c) for c in add(mE, sc(nE, 40))], 'O': [r1(c) for c in mE]},
    # popisky (bod v mm, skupina, která ho nese)
    'tags': [['A', [265, 222, 9], 'A'], ['B', [150, 220, 28], 'B2'], ['C', [10, 160, 30], 'C1'],
             ['D', [41, 110, 120], 'D1'], ['D', [261, 110, 120], 'D2'],
             ['P', [150, 178, 60], 'P1'], ['P', [150, 42, 60], 'P2'],
             ['E', [r1(c) for c in Ept(130, 120, 2)], 'E'], ['F', [r1(c) for c in Fpt(130, 85, 2)], 'F'],
             ['G', [r1(c) for c in Fpt(224, 77, 12)], 'F'], ['H', [r1(c) for c in Fpt(261, 40, 14)], 'H']],
    'tag_st': {g: GRP_ST[g] for g in ('A', 'B2', 'C1', 'D1', 'D2', 'P1', 'P2', 'E', 'F', 'H')},
    'names': {'A': 'A · dno', 'B': 'B · dlouhá lišta', 'C': 'C · krátká lišta', 'D': 'D · štít', 'P': 'P · plexi',
              'E': 'E · pevná střecha', 'F': 'F · víko (otvírá se)', 'G': 'G · výstupek – kotouček', 'H': 'H · kolík (drží víko zavřené)',
              'pant': 'Pant', 'ocko': 'Očko na šňůru', 'vrut': 'Vrut 3 × 16 v plexi', 'vrut3': 'Vrut 3 × 16', 'vrut35': 'Vrut ø3,5', 'dira8': 'Díra ø8 pro kolík H (modrá)', 'dira2': 'Předvrtaná díra ø2 (zelená)', 'dira4': 'Průchozí díra ø4 (červená)', 'odtok': 'Odtoková dírka ø4 (červená)',
              'dirka': 'Dírka pro kolík H', 'seed': 'Slunečnice', 'hranolek': 'Hranolek 20 × 20 – nařežeš z něj lišty', 'kulatina': 'Kulatina ø20 – nařežeš z ní kotoučky', 'dulek': 'Důlek po šabloně – sem přijde kotouček', 'odpad': 'Roh za čarou – uřízne se'},
}
path = os.path.join(ROOT, 'pomocnik', '3d', 'krmitko.json')
with open(path, 'w') as f:
    json.dump(data, f, separators=(',', ':'), ensure_ascii=False)
# verze v adrese podle obsahu – prohlížeč pak nevezme starou kopii z mezipaměti
import hashlib, re
def verze(soubor):
    return hashlib.sha1(open(os.path.join(ROOT, 'pomocnik', '3d', soubor), 'rb').read()).hexdigest()[:8]
idx = os.path.join(ROOT, 'pomocnik', 'index.html')
h = open(idx).read()
h2 = re.sub(r"krmitko\.json\?v=[\w]+", 'krmitko.json?v=' + verze('krmitko.json'), h)
h2 = re.sub(r"\./3d/viewer\.js\?v=[\w]+", './3d/viewer.js?v=' + verze('viewer.js'), h2)
film = os.path.join(ROOT, 'film', 'viewer.js')   # film stavby (tlačítko Stavba a #ukazka)
if os.path.exists(film):
    h2 = re.sub(r"\.\./film/viewer\.js\?v=[\w]+", '../film/viewer.js?v=' + hashlib.sha1(open(film, 'rb').read()).hexdigest()[:8], h2)
if h2 != h:
    open(idx, 'w').write(h2)
print('%s: %d těles, %.0f kB' % (os.path.relpath(path, ROOT), len(out_solids), os.path.getsize(path) / 1024))

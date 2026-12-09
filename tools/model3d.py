#!/usr/bin/env python3
"""Geometrie hotového krmítka pro 3D prohlížeč v Pomocníkovi (pomocnik/3d/krmitko.json).

Bere tělesa přímo z model.py (jediný zdroj rozměrů), rozdělí je na díly (A–H, pant, očko …)
a pohybové skupiny (víko se otvírá, kolík se vytahuje, díly se rozkládají).
Souřadnice v mm jako v modelu: x délka, y hloubka (víko F vpředu = +y), z výška.

Spuštění: python3 tools/model3d.py   (pak cd viewer3d && npm run build, jen když se měnil viewer.js)
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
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
put('B', 'B', r[:2]); put('C', 'C', r[2:])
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


SET, ST = 'vruty-dno-B', 3
for x, y in HB: vrut('A', 'B', (x, y, 30), (0, 0, -1), 30, 4, 18, 45, 'vrut35')
SET = 'vruty-dno-C'
for x, y in HC: vrut('A', 'C', (x, y, 30), (0, 0, -1), 30, 4, 18, 45, 'vrut35')
SET, ST = 'vruty-dno-D', 4
for x, y in HD: vrut('A', D_OF(x), (x, y, 30), (0, 0, -1), 30, 4, 18, 45, 'vrut35')
SET, ST = 'vruty-plexi', 5
for g, y, sg in (('P1', 178, 1), ('P2', 42, -1)):
    for x in (39, 261):
        for z in (53, 133):
            vrut(g, D_OF(x), (x, y - sg * 16, z), (0, sg, 0), 16, 3, 3, 30, 'vrut3')
SET, ST = 'vruty-strecha', 6
for x in (39, 261):
    for dd in E_SCREW_D:
        vrut('E', D_OF(x), Ept(x, dd, -30), nE, 30, 4, 18, 45, 'vrut35')
SET, ST = 'vruty-pant', 7
# panty: vruty 3 × 16 přes list pantu do víka F a do horní hrany střechy E
for x in HINGE_X:
    for xo in (8, 32):
        vrut('F', 'F', add(add(add(AX, (x + xo, 0, 0)), sc(uF, 6)), sc(nF, -16 + HINGE_T)), nF, 16, 2.6, HINGE_T, 25, 'vrut3', hole_in=False)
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



# ---- stavba po etapách: [příprava, montáž] – v etapách 0–2 (fáze 1–3) leží díly rozložené, od etapy 3 se skládají ----
NE = 99
ETAPY = [
    (1, 'Řezání', '1–11', 'Nařezané díly: dno A, lišty B a C, štíty D, střecha E, víko F'),
    (2, 'Šablony a vrtání', '12–21', 'Podle šablon důlky a díry ø4 (červené) – zapnuté vruty a díry'),
    (3, 'Barvy a výstupky', '22–32', 'Natřené díly a nalepené kotoučky G'),
    (4, 'Dno', '33–36', 'Lišty B a C přišroubované zespodu ke dnu A'),
    (5, 'Zásobník', '37–42', 'Štíty D na dně – šablona S, vruty zespodu'),
    (5, 'Zásobník', '43–51', 'Plexi P zepředu a zezadu, vruty 3 × 16'),
    (6, 'Střecha', '52–54', 'Pevná střecha E – 4 vruty do štítů'),
    (6, 'Střecha', '55–59', 'Víko F na dvou pantech'),
    (6, 'Střecha', '60–63', 'Díra ø8 a kolík H – drží víko zavřené'),
    (7, 'Ptačí menu', '64–65', 'Očka na šňůru a poslední 4 kotoučky na hlavy vrutů'),
    (7, 'Ptačí menu', '66–67', 'Slunečnice a pověšení na strom'),
]
KROK_ETAPA = {}
for i, (_, _, kr, _) in enumerate(ETAPY):
    a, b = [int(v) for v in kr.split('–')]
    for n in range(a, b + 1): KROK_ETAPA[n] = i
GRP_ST = {'A': [0, 3], 'B': [0, 3], 'C': [0, 3], 'D1': [0, 4], 'D2': [0, 4], 'P1': [NE, 5], 'P2': [NE, 5], 'E': [0, 6],
          'E4': [NE, 9], 'F': [0, 7], 'PE': [NE, 7], 'H': [NE, 8], 'O': [NE, 9]}


def etapa(g, d, s):
    if g in sets: return [NE, sets[g][1]]
    if d == 'G': return [2, GRP_ST[g][1]] if g != 'E4' else [NE, 9]
    if d == 'pant': return [NE, 7]
    if d in ('dira8', 'dirka'): return [NE, 8]
    if d == 'odtok': return [1, 3]
    if id(s) in hst: return [1 if d == 'dira4' and g in ('A', 'E') else hst[id(s)], hst[id(s)]]
    if d == 'vrut': return [NE, 5]
    return GRP_ST[g]


out_solids = []
for g, d, s in solids:
    m = s.mat
    out_solids.append({**({'x': 1} if s in xray else {'x': 2} if s in hide_x else {}), 'g': g, 'd': d, 'm': m, 'st': etapa(g, d, s),
                       **({'set': sets[g][0]} if g in sets else {}), 'v': [r1(c) for p in s.verts for c in p], 'f': s.faces,
                       **({'s': sorted(s.smooth)} if s.smooth else {}),
                       **({'fm': {str(k): v for k, v in s.face_mat.items()}} if s.face_mat else {})})

GX = {'D1': -120, 'D2': 120}
mE = add(sc(nE, 120), (0, 0, 220)); mF = add(sc(nF, 210), (0, 0, 130))
data = {
    'mats': {**{k: {'c': v[0], 'a': v[1]} for k, v in MATS.items()}, 'drill2': {'c': '#1E8A3A', 'a': 1}, 'drill4': {'c': '#C8102E', 'a': 1}, 'drill8': {'c': '#0B5CAD', 'a': 1}},
    'screws': screws,
    'solids': out_solids,
    'eyes': [{'c': [r1(c) for c in eye_ov(xs, sg)['pts'][0]], 'R': EYE_R - 1.3, 'w': 1.3} for xs, sg in ((300, 1), (0, -1))],
    'etapy': [{'faze': f, 'nazev': n, 'kroky': k, 'text': t} for f, n, k, t in ETAPY],
    'krok_etapa': KROK_ETAPA,
    'grp_st': GRP_ST,
    'barvy_faze': {1: '#E07B00', 2: '#0B5CAD', 3: '#B83280', 4: '#2E8B57', 5: '#0E8C8C', 6: '#C8402E', 7: '#7A55C2'},
    # co je ve kterém sáčku (NAKUPNI-SEZNAM.md) → co se z toho ve 3D rozsvítí
    'sacky': {
        1: {'text': 'Šablona D – podle ní uřízneš štíty D.', 'parts': ['D']},
        2: {'text': 'Šablony A, E, F – důlky a díry ve dně, střeše a víku.', 'parts': ['A', 'E', 'F', 'dira4']},
        3: {'text': '3 barvy, štětce a kolík ø8 – z kulatiny jsou kotoučky G a kolík H.', 'parts': ['G', 'H']},
        4: {'text': '10 vrutů 3,5 × 30 – zespodu dnem do lišt B a C.', 'sets': ['vruty-dno-B', 'vruty-dno-C']},
        5: {'text': 'Plexi P, 4 vruty 3,5 × 30 (dno → štíty D) a 8 vrutů 3 × 16 (plexi).', 'parts': ['P'], 'sets': ['vruty-dno-D', 'vruty-plexi']},
        6: {'text': '2 panty, 2 očka, 4 vruty 3,5 × 30 (střecha → štíty) a 8 vrutů 3 × 16 (panty).', 'parts': ['pant', 'ocko'], 'sets': ['vruty-strecha', 'vruty-pant']},
        7: {'text': '2 šňůry a kartička s ptáky; slunečnice je v pytli vedle.', 'parts': ['seed', 'snura']},
    },
    'faze_etapa': {1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 6, 7: 9},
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
    'rozmery': {'A': '300 × 220 × 18 mm', 'B': '240 × 20 × 20 mm', 'C': '160 × 20 × 20 mm', 'D': '130 × 205 × 18 mm',
                'P': '240 × 110 × 3 mm', 'E': '300 × 185 × 18 mm', 'F': '300 × 170 × 18 mm', 'G': 'ø20 × 10 mm',
                'H': 'kolík ø8 × 60 mm + kotouček ø20', 'pant': '40 × 25 mm', 'vrut35': '3,5 × 30 mm', 'vrut3': '3 × 16 mm',
                'vrut': '3 × 16 mm', 'odtok': 'ø4 mm', 'dira8': 'ø8 mm', 'dira2': 'ø2 mm', 'dira4': 'ø4 mm', 'dirka': 'ø8 mm'},
    # pověšení: šňůry z oček do uzlu na větvi
    'hang': {'eyes': [[r1(c) for c in eye_top(xs, sg)] for xs, sg in ((300, 1), (0, -1))], 'knot': [150, 110, 520], 'lift': 230},
    # ptáci: kresba, šířka obrázku v mm (zobák–ocas), kde sedí (nohy)
    'ptaci': [['konadra', 105, [85, 214, 38], 1], ['modrinka', 88, [215, 214, 38], -1], ['brhlik', 105, [150, 6, 38], 1],
              ['vrabec', 110, [292, 125, 38], -1], ['zvonek', 110, [8, 90, 38], 1]],
    'seeds': SEED_BOXES,
    'lid': {'y': AX[1], 'z': AX[2], 'open': math.pi},
    'pin': {'dir': [r1(c) for c in nF], 'lift': 75},
    # rozložení: posun skupin (mm)
    'explode': {'A': [0, 0, 0], 'B': [0, 0, 50], 'C': [0, 0, 50], 'D1': [-120, 0, 130], 'D2': [120, 0, 130],
                'P1': [0, 130, 130], 'P2': [0, -130, 130], 'E': [r1(c) for c in mE], 'F': [r1(c) for c in mF],
                'H': [r1(c) for c in add(mF, sc(nF, 90))], 'PE': [r1(c) for c in mF], 'E4': [r1(c) for c in add(mE, sc(nE, 40))], 'O': [r1(c) for c in mE]},
    # popisky (bod v mm, skupina, která ho nese)
    'tags': [['A', [265, 222, 9], 'A'], ['B', [150, 220, 28], 'B'], ['C', [10, 160, 30], 'C'],
             ['D', [41, 110, 120], 'D1'], ['D', [261, 110, 120], 'D2'],
             ['P', [150, 178, 60], 'P1'], ['P', [150, 42, 60], 'P2'],
             ['E', [r1(c) for c in Ept(130, 120, 2)], 'E'], ['F', [r1(c) for c in Fpt(130, 85, 2)], 'F'],
             ['G', [r1(c) for c in Fpt(224, 77, 12)], 'F'], ['H', [r1(c) for c in Fpt(261, 40, 14)], 'H']],
    'tag_st': {'A': [0, 3], 'B': [0, 3], 'C': [0, 3], 'D1': [0, 4], 'D2': [0, 4], 'P1': [NE, 5], 'P2': [NE, 5], 'E': [0, 6], 'F': [0, 7], 'H': [NE, 8]},
    'names': {'A': 'A · dno', 'B': 'B · dlouhá lišta', 'C': 'C · krátká lišta', 'D': 'D · štít', 'P': 'P · plexi',
              'E': 'E · pevná střecha', 'F': 'F · víko (otvírá se)', 'G': 'G · výstupek – kotouček', 'H': 'H · kolík (drží víko zavřené)',
              'pant': 'Pant', 'ocko': 'Očko na šňůru', 'vrut': 'Vrut 3 × 16 v plexi', 'vrut3': 'Vrut 3 × 16', 'vrut35': 'Vrut 3,5 × 30', 'dira8': 'Díra ø8 pro kolík H (modrá)', 'dira2': 'Předvrtaná díra ø2 (zelená)', 'dira4': 'Průchozí díra ø4 (červená)', 'odtok': 'Odtoková dírka ø4 (červená)',
              'dirka': 'Dírka pro kolík H', 'seed': 'Slunečnice', 'snura': 'Šňůra (sáček 7)', 'vetev': 'Větev', 'ptak': 'Pták'},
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
h2 = re.sub(r"viewer\.js\?v=[\w]+", 'viewer.js?v=' + verze('viewer.js'), h2)
if h2 != h:
    open(idx, 'w').write(h2)
print('%s: %d těles, %.0f kB' % (os.path.relpath(path, ROOT), len(out_solids), os.path.getsize(path) / 1024))

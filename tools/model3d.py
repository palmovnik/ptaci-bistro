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
solids = []   # (skupina, díl, Solid)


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
put('P1', 'vrut', ps[:4]); put('P2', 'vrut', ps[4:])
put('E', 'E', [roofE(R_)])
put('E', 'G', studs(R_, 'E'))
put('E', 'ocko', eye(300, 1) + eye(0, -1))
put('F', 'F', [roofF(R_)])
put('F', 'G', studs(R_, 'F'))
put('F', 'dirka', [pin_hole()])
put('H', 'H', pin(m=R_, shaft=True))
put('D2', 'dirka', [pin_hole(top=False, out=0.0)])   # ústí díry pro kolík v hraně štítu (vidět po otevření)

# panty: list na víku F a jeho vruty se otáčí s víkem, zbytek zůstává na střeše E
for s in hinges():
    o = add(AX, (s.c[0], 0, 0))
    d = sub(s.c, o)
    f, e = dot(d, uF), dot(d, nE)
    put('F' if f > e + 1 else 'PE', 'pant', [s])   # PE: při otvírání stojí se střechou E, při rozložení jede s víkem F (pant zůstane celý)

# ---- rentgen: vruty a díry (zobrazí se jen po zapnutí „Vruty“) ----
xray = []
def putx(g, d, ss):
    for s in ss:
        solids.append((g, d, s)); xray.append(s)

HB = [(x, y) for x in (70, 150, 230) for y in (10, 210)]      # dno → dlouhé lišty B
HC = [(x, y) for x in (10, 290) for y in (70, 150)]           # dno → krátké lišty C
HD = [(x, y) for x in (39, 261) for y in (80, 140)]           # dno → štíty D
putx('A', 'vrut35', [q for x, y in HB + HC + HD for q in screw((x, y, 30), (0, 0, -1), 30, 4)])
for g, y, sg in (('P1', 178, 1), ('P2', 42, -1)):
    putx(g, 'vrut3', [q for x in (39, 261) for z in (53, 133) for q in screw((x, y - sg * 16, z), (0, sg, 0), 16, 3)])
putx('E', 'vrut35', [q for x in (39, 261) for dd in E_SCREW_D for q in screw(Ept(x, dd, -30), nE, 30, 4)])
# panty: vruty 3 × 16 kolmo do víka F a do střechy E (pod hlavičkami z hinges())
for x in HINGE_X:
    for xo in (8, 32):
        putx('F', 'vrut3', screw(add(add(add(AX, (x + xo, 0, 0)), sc(uF, 6)), sc(nF, -16 + HINGE_T)), nF, 16, 2.6))
        putx('PE', 'vrut3', screw(add(add(add(AX, (x + xo, 0, 0)), sc(nE, 6)), sc(nF, -16 + HINGE_T)), nF, 16, 2.6))
# očka: závit do čela střechy E
for xs, sg in ((300, 1), (0, -1)):
    putx('E', 'ocko', [cyl(eye_base(xs, sg), (-sg, 0, 0), 1.6, 16, 'metal', n=10)])
# díra ø8 pro kolík: přes víko F a do štítu D
putx('F', 'dira8', [cyl(Fpt(PIN_P[0], PIN_P[1], -18), nF, 4.3, 18.2, 'dark', n=20)])
putx('D2', 'dira8', [cyl(add(Fpt(PIN_P[0], PIN_P[1], -18), sc(nF, -36)), nF, 4.3, 36, 'dark', n=20)])
# odtoky ø4 skrz dno
putx('A', 'odtok', [cyl((x, y, -0.2), (0, 0, 1), 2.1, 18.4, 'dark', n=12) for x, y in DRAIN])

SEED_BOXES = [[48, 252, 45, 175, 18, 92], [70, 230, 178, 194, 18, 22], [70, 230, 26, 42, 18, 22]]


def r1(v): return round(v, 1)


out_solids = []
for g, d, s in solids:
    m = s.mat
    out_solids.append({**({'x': 1} if s in xray else {}), 'g': g, 'd': d, 'm': m, 'v': [r1(c) for p in s.verts for c in p], 'f': s.faces,
                       **({'s': sorted(s.smooth)} if s.smooth else {}),
                       **({'fm': {str(k): v for k, v in s.face_mat.items()}} if s.face_mat else {})})

GX = {'D1': -120, 'D2': 120}
mE = add(sc(nE, 120), (0, 0, 220)); mF = add(sc(nF, 210), (0, 0, 130))
data = {
    'mats': {k: {'c': v[0], 'a': v[1]} for k, v in MATS.items()},
    'solids': out_solids,
    'eyes': [{'c': [r1(c) for c in eye_ov(xs, sg)['pts'][0]], 'R': EYE_R - 1.3, 'w': 1.3} for xs, sg in ((300, 1), (0, -1))],
    'seeds': SEED_BOXES,
    'lid': {'y': AX[1], 'z': AX[2], 'open': math.pi},
    'pin': {'dir': [r1(c) for c in nF], 'lift': 75},
    # rozložení: posun skupin (mm)
    'explode': {'A': [0, 0, 0], 'B': [0, 0, 50], 'C': [0, 0, 50], 'D1': [-120, 0, 130], 'D2': [120, 0, 130],
                'P1': [0, 130, 130], 'P2': [0, -130, 130], 'E': [r1(c) for c in mE], 'F': [r1(c) for c in mF],
                'H': [r1(c) for c in add(mF, sc(nF, 90))], 'PE': [r1(c) for c in mF]},
    # popisky (bod v mm, skupina, která ho nese)
    'tags': [['A', [265, 222, 9], 'A'], ['B', [150, 220, 28], 'B'], ['C', [10, 160, 30], 'C'],
             ['D', [41, 110, 120], 'D1'], ['D', [261, 110, 120], 'D2'],
             ['P', [150, 178, 60], 'P1'], ['P', [150, 42, 60], 'P2'],
             ['E', [r1(c) for c in Ept(130, 120, 2)], 'E'], ['F', [r1(c) for c in Fpt(130, 85, 2)], 'F'],
             ['G', [r1(c) for c in Fpt(224, 77, 12)], 'F'], ['H', [r1(c) for c in Fpt(261, 40, 14)], 'H']],
    'names': {'A': 'A · dno', 'B': 'B · dlouhá lišta', 'C': 'C · krátká lišta', 'D': 'D · štít', 'P': 'P · plexi',
              'E': 'E · pevná střecha', 'F': 'F · víko (otvírá se)', 'G': 'G · výstupek – kotouček', 'H': 'H · kolík (drží víko zavřené)',
              'pant': 'Pant', 'ocko': 'Očko na šňůru', 'vrut': 'Vrut 3 × 16 v plexi', 'vrut3': 'Vrut 3 × 16', 'vrut35': 'Vrut 3,5 × 30', 'dira8': 'Díra ø8 pro kolík H', 'odtok': 'Odtoková dírka ø4',
              'dirka': 'Dírka pro kolík H', 'seed': 'Slunečnice'},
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

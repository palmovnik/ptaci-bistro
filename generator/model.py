"""Geometry of the 'Ptačí bistro' feeder (mm). x = délka, y = hloubka, z = výška."""
from render3d import *
from render3d import frustum

P0 = (0, 110, 223)                      # vrchol štítu (x se přičítá)
uE = (0, -1 / S2, -1 / S2); nE = (0, -1 / S2, 1 / S2)   # pevná střecha E (zadní)
uF = (0, 1 / S2, -1 / S2);  nF = (0, 1 / S2, 1 / S2)    # víko F (přední)
AX = add(P0, sc(nF, 18))                 # osa pantů
STUD_X = [39 + 37 * i for i in range(7)]   # 39 … 261: krajní sloupce nad štíty
STUD_D = [40, 77]                          # čtvercová mřížka 37 × 37 mm (vruty E v 58 a 95 mm mají ≥ 10 mm rezervu od zadní hrany štítu)
GABLE_X = [30, 252]


def X(x): return (x, 0, 0)


E_W, F_W = 185, 170   # šířka střechy E a víka F (okap ~65 mm nad lištou – ptáci se vejdou; spárovka 300 × 1200)


def Fpt(x, dist, h=0):
    return add(add(add(AX, sc(uF, dist)), sc(nF, h)), X(x))


def Ept(x, dist, h=0):   # dist měřeno od horní hrany E
    return add(add(add(AX, sc(uE, dist)), sc(nE, 18 + h)), X(x))


def base(m='wood'):
    fm = {1: 'wood'} if m != 'wood' else {}
    return box(0, 300, 0, 220, 0, 18, m, face_mat=fm)


def rims(m='wood'):
    return [box(30, 270, 0, 20, 18, 38, m), box(30, 270, 200, 220, 18, 38, m),
            box(0, 20, 30, 190, 18, 38, m), box(280, 300, 30, 190, 18, 38, m)]


def gable(x0, m='wood'):
    prof = [(45, 18), (175, 18), (175, 158), (110, 223), (45, 158)]
    return prism([(x0, y, z) for y, z in prof], (18, 0, 0), m)


def gables(m='wood'):
    return [gable(x, m) for x in GABLE_X]


def plexi():
    return [box(30, 270, 175, 178, 38, 148, 'plexi'), box(30, 270, 42, 45, 38, 148, 'plexi')]


def roofE(m='wood'):
    return para(AX, (300, 0, 0), sc(uE, E_W), sc(nE, 18), m)


def roofF(m='wood'):
    return para(P0, (300, 0, 0), sc(uF, F_W), sc(nF, 18), m)


HINGE_X = [75, 185]          # pant 25 × 40 mm, 75 mm od konců
HINGE_L, HINGE_LEAF, HINGE_T = 40, 12.5, 1.0


def hinges(off=0, heads='FE'):
    """Panty; heads = na kterých listech už jsou zašroubované vruty (F víko, E střecha)."""
    out = []
    for x in HINGE_X:
        o = add(AX, sc(nF, off))
        for xo in (8, 32):
            if 'F' in heads:
                out.append(cyl(add(add(add(o, X(x + xo)), sc(uF, 6)), sc(nF, HINGE_T + 0.15)), nF, 2.6, 0.8, 'metal', n=14))
            if 'E' in heads:
                out.append(cyl(add(add(add(o, X(x + xo)), sc(nE, 6)), sc(nF, HINGE_T + 0.15)), nF, 2.6, 0.8, 'metal', n=14))
        out.append(para(add(o, X(x)), (HINGE_L, 0, 0), sc(uF, HINGE_LEAF), sc(nF, HINGE_T), 'metal'))
        out.append(para(add(o, X(x)), (HINGE_L, 0, 0), sc(nE, HINGE_LEAF), sc(nF, HINGE_T), 'metal'))
        # kloub leží NAD listy pantu (nedotýká se jich), jinak by malířův algoritmus schoval šroubky pod list
        out.append(cyl(add(add(o, X(x)), sc(nF, 3.05)), (1, 0, 0), 2.0, HINGE_L, 'metal', n=12))
    return out


def studs(m='wood', which='FE'):
    out = []
    for x in STUD_X:
        for d in STUD_D:
            if 'F' in which and (x, d) != PIN_P:
                out.append(cyl(Fpt(x, d), nF, 10, 10, m))
            if 'E' in which:
                out.append(cyl(Ept(x, d + 18), nE, 10, 10, m))
    for q in out: q.post = True
    return out


PIN_P = (261, 40)      # kolík = jeden z výstupků víka (nad pravým štítem)
E_SCREW_D = [58, 95]   # vruty E leží pod výstupky (od horní hrany E; 95 mm = 14,9 mm před koncem šikminy štítu)
DRAIN = [(x, y) for x in (70, 110, 150, 190, 230) for y in (31, 189)]   # 10 odtoků ø4 v římse mezi lištou a plexi (slunečnice ø4 neprojde)


PIN_LIFT = 0           # kolík kolmo k víku: hlavička ø20 leží celou plochou na víku
PIN_LEN = 60           # kolík ø8 × 60: v hlavičce plným průměrem jen ~5,5 mm (páska 8 mm minus špička vrtáku)
PIN_TAPE = 58          # páska na vrtáku ø8 v kroku 60 (měřeno od špičky, kolmo k víku)


def slope_hole(p, r=4, out=0.05, m='dark', n=16):
    """Ústí svislé díry ø2r na šikmé ploše 45° (víko F / hrana štítu): elipsa r × r·√2 ve sklonu."""
    pts = [add(p, (r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), -r * math.sin(2 * math.pi * i / n))) for i in range(n)]
    pts = [add(q, sc(nF, out)) for q in pts]
    s = prism(pts, sc(nF, 0.3 if out > 0 else -0.3), m)
    s.smooth = set(range(2, 2 + n))
    return s


def pin(off=0, m='wood', shaft=False):
    """Kolík H kolmo k víku F: hlavička ø20 × 10 leží na víku, dřívko ø8 jde kolmo přes víko do štítu."""
    p = Fpt(PIN_P[0], PIN_P[1], off)
    out = [cyl(p, nF, 10, 10, m)]
    out[0].post = off == 0
    if shaft == 'stub':
        pass   # zasunutý kolík: dřívko je celé ve dřevě
    elif shaft:
        out.insert(0, cyl(add(p, sc(nF, 8 - PIN_LEN)), nF, 4, PIN_LEN, 'wood2'))
    return out


def pin_hole(top=True, out=0.05):
    """Ústí díry ø8 kolmo k víku: nahoře na víku (top) nebo na spodku víka / na šikmé hraně štítu."""
    p = Fpt(PIN_P[0], PIN_P[1], 0 if top else -18)
    return cyl(add(p, sc(nF, out if top else -out)), nF if top else sc(nF, -1), 4, 0.35, 'dark', n=16)


RIDGE_TOP = 223 + 25.5
EYE_D = 12   # očka: kolmo do boku střechy E, 12 mm od její horní hrany – skoro nad těžištěm, krmítko visí rovně (při 25 mm vychází předek asi o 2 cm níž)
SCR_LIST, SCR_STIT = 30, 40   # délka vrutů 3,5 mm: dno → lišty 30 (40 by z lišty vylezl), dno → štíty a střecha E → štíty 40 (22 mm ve štítu)


def seeds():
    return [box(48, 252, 45, 175, 18, 92, 'seed'),
            box(70, 230, 178, 194, 18, 22, 'seed'), box(70, 230, 26, 42, 18, 22, 'seed')]


def screw(tip, w, L, head=4, m='metal'):
    """Vrut: špička, dřík, zápustná hlava s křížkem. tip = špička, w = směr k hlavě."""
    w = nrm(w)
    t = (1, 0, 0) if abs(w[0]) < 0.9 else (0, 1, 0)
    u = nrm(cross(w, t)); v = cross(w, u)
    hh = head * 0.6
    out = [frustum(tip, w, 0.25, 1.8, 3.5, m, n=10),
           cyl(add(tip, sc(w, 3.5)), w, 1.8, L - 3.5 - hh, m, n=10),
           frustum(add(tip, sc(w, L - hh)), w, 1.8, head, hh, m, n=18)]
    top = add(tip, sc(w, L))
    for a, b in ((u, v), (v, u)):
        out.append(para(add(add(top, sc(a, -head * 0.62)), sc(b, -0.35)), sc(a, head * 1.24), sc(b, 0.7), sc(w, 0.25), 'dark'))
    return out


def full(painted=False, with_seeds=False, lid_open=0.0, with_pin=True, with_hinges=True):
    """with_hinges=False jen pro pohled zezadu (na střechu E) – panty leží zvenku na víku F u hřebene."""
    g = 'yellow' if painted else 'wood'
    gr = 'green' if painted else 'wood'
    rd = 'red' if painted else 'wood'
    s = [base(gr)] + rims(gr) + gables(g) + plexi() + [roofE(rd)] + (hinges() if with_hinges else [])
    lid = [roofF(rd)] + studs(rd, 'F')
    if with_pin:
        lid += pin(m='red' if painted else 'wood', shaft='stub')
    lid.append(pin_hole())
    if lid_open:
        lid = [q.rotx(AX[1], AX[2], lid_open) for q in lid]
    s += lid + studs(rd, 'E')
    s += drainsA() + plexi_screws()
    if with_seeds:
        s += seeds()
    return s


def drainsA(z=18):
    """10 odtokových děr ø4 v horní ploše dna (tenký tmavý kotouček na ploše)."""
    return [cyl((x, y, z), (0, 0, 1), 2, 0.35, 'dark', n=16) for x, y in DRAIN]


def plexi_screws():
    """Půlkulaté hlavy vrutů 3 × 16 na obou plexi (4 + 4)."""
    out = []
    for y, sg in ((178, 1), (42, -1)):
        out += [cyl((x, y, z), (0, sg, 0), 3, 1.2, 'metal', n=16) for x in (39, 261) for z in (53, 133)]
    return out


EYE_R = 8.5   # očko: vnější poloměr kroužku (kreslené o něco větší, ať je v obrázku čitelné)


def eye_base(xs, sgn):
    """Bod v čele střechy E, kde je očko zašroubované (osa závitu = ±x)."""
    return add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (xs, 0, 0))


def eye(xs, sgn, off=0):
    """Očko – 3D krček z čela střechy E; kroužek se kreslí jako overlay eye_ov() (hladká kružnice ve svislé rovině x–z)."""
    p = add(eye_base(xs, sgn), (sgn * off, 0, 0))
    return [cyl(p, (sgn, 0, 0), 1.4, 4, 'metal', n=10)]


def eye_ov(xs, sgn, off=0):
    c = add(eye_base(xs, sgn), (sgn * (off + 4 + EYE_R - 1.3), 0, 0))
    return {'t': 'ring3d', 'pts': [c], 'u': (sgn, 0, 0), 'v': (0, 0, 1), 'R': EYE_R - 1.3, 'w': 2.6, 'hide_if_occluded': True}


def eye_top(xs, sgn):
    """Horní bod kroužku očka – tam se váže šňůra."""
    return add(eye_base(xs, sgn), (sgn * (4 + EYE_R - 1.3), 0, EYE_R - 1.3))

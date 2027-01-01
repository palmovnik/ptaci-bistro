#!/usr/bin/env python3
"""Knihovna předgenerovaných 3D pohledů na Ptačí bistro pro Pomocníka.

Vyrenderuje hotové krmítko ze všech stran, s popisky dílů, otevřené víko, stavy stavby,
rozložený pohled, „rentgen“ schovaných vrutů a přiblížené detaily.

Výstup (Pomocník je používá – po změně spusť tools/pomocnik.py a nasaď Worker):
  pomocnik/pohledy/<id>.webp     obrázek 900 × 600
  pomocnik/pohledy/pohledy.json  seznam {id, nazev, popis} → kontext Pomocníka
  pomocnik/pohledy/index.html    galerie ke kontrole

Spuštění: python3 tools/pohledy.py [id …]   (bez argumentu vše)
"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'generator'))
from model import *          # noqa: E402,F403
import math                  # noqa: E402
from PIL import Image        # noqa: E402

OUT = os.path.join(ROOT, 'pomocnik', 'pohledy')
CHROME = os.environ.get('CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
W, H = 900, 600
INKC = '#1d2430'

HB = [(x, y) for x in (70, 150, 230) for y in (10, 210)]      # vruty dna → dlouhé lišty B
HC = [(x, y) for x in (10, 290) for y in (70, 150)]           # vruty dna → krátké lišty C
HD = [(x, y) for x in (39, 261) for y in (80, 140)]           # vruty dna → štíty D
PZ = [(x, z) for x in (39, 261) for z in (53, 133)]           # vruty plexi → štíty


def BOX(c, a, b=None):   # přiblížení: všech 8 rohů kvádru kolem bodu c (± a)
    b = b or a
    return [add(c, (sx * (a[0] if sx < 0 else b[0]), sy * (a[1] if sy < 0 else b[1]), sz * (a[2] if sz < 0 else b[2]))) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]


def T(p, t, col=INKC): return {'t': 'tag', 'pts': [p], 'text': t, 'col': col}
def TX(p, t, dx=0, dy=0, size=1.5): return {'t': 'text', 'pts': [p], 'text': t, 'dx': dx, 'dy': dy, 'size': size}
def RING(p, r=2.2): return {'t': 'ring', 'pts': [p], 'r': r, 'col': '#C8102E'}


EYES = eye(300, 1) + eye(0, -1)
EYES_OV = [eye_ov(300, 1), eye_ov(0, -1)]


LID = math.pi   # víko opřené dozadu jako v kroku 66 (A66)


def hotove(seeds=True, lid=0.0, pin_shaft=False):
    s = full(painted=True, with_seeds=seeds, lid_open=lid) + EYES
    if pin_shaft and lid:
        s += [q.rotx(AX[1], AX[2], lid) for q in pin(m='red', shaft=True)[:1]] + [pin_hole(top=False, out=0.0)]
    return s


def e_vruty():   # 4 vruty 3,5 × 40 ze střechy E do horní hrany štítů (pod výstupky)
    return [q for x in (39, 261) for dd in E_SCREW_D for q in screw(Ept(x, dd, -SCR_STIT), nE, SCR_STIT, 4)]


def dno_vruty():  # vruty zespodu dnem: 3,5 × 30 do lišt, 3,5 × 40 do štítů
    return [q for L, pts in ((SCR_LIST, HB + HC), (SCR_STIT, HD)) for x, y in pts for q in screw((x, y, L), (0, 0, -1), L, 4)]


def plexi_vruty():  # vruty 3 × 16 přes plexi do svislých hran štítů
    out = []
    for y, sg in ((178, 1), (42, -1)):
        out += [q for x, z in PZ for q in screw((x, y - sg * 16, z), (0, sg, 0), 16, 3)]
    return out


# popisky dílů (štítky jako v návodu)
TAGS_F = [T((265, 222, 9), 'A'), T((150, 220, 28), 'B'), T((10, 160, 40), 'C'), T((150, 178, 60), 'P'),
          T(Fpt(130, 85, 2), 'F'), T(Fpt(224, 77, 12), 'G'), T(Fpt(261, 40, 14), 'H')]
TAGS_E = [T((35, -2, 9), 'A'), T((150, 0, 28), 'B'), T((290, 60, 40), 'C'), T((150, 42, 60), 'P'),
          T(Ept(130, 120, 2), 'E'), T(Ept(224, 95, 12), 'G')]
TAGS_D = [T((39, 110, 120), 'D'), T((261, 110, 120), 'D')]

V = []   # (id, název, popis, solids, kwargs)


def add_view(i, nazev, popis, sol, **kw):
    if len(sys.argv) > 1 and i not in sys.argv[1:]:
        return
    V.append((i, nazev, popis, sol, kw))


# ---------- 1. hotové krmítko dokola ----------
STRANY = {0: 'zepředu, víko F s panty a kolíkem H', 45: 'zepředu a z boku', 90: 'z boku na štít D', 135: 'zezadu a z boku',
          180: 'zezadu, pevná střecha E', 225: 'zezadu a z druhého boku', 270: 'z druhého boku na štít D', 315: 'zepředu a z druhého boku'}
for az, txt in STRANY.items():
    add_view('hotovo-%03d' % az, 'Hotové krmítko – %s' % txt,
             'Hotové natřené krmítko se slunečnicí a očky, pohled %s, mírně shora.' % txt,
             hotove(), az=az, el=24, overlays=EYES_OV)
add_view('hotovo-shora', 'Hotové krmítko – shora', 'Pohled shora na střechu: víko F, střecha E, výstupky G, kolík H a panty u hřebene.',
         hotove(), az=0, el=70, overlays=EYES_OV)
add_view('hotovo-zespodu', 'Hotové krmítko – zespodu', 'Pohled zespodu na dno A: hlavy vrutů, kterými drží lišty B, C a štíty D.',
         hotove() + [cyl((x, y, -0.05), (0, 0, -1), 3.4, 0.4, 'metal', n=16) for x, y in HB + HC + HD], az=30, el=-40, overlays=EYES_OV)

# ---------- 2. popisky dílů ----------
add_view('popisky-predni', 'Díly – popisky zepředu', 'Hotové krmítko zepředu s písmeny dílů: A dno, B dlouhá lišta, C krátká lišta, P plexi, D štít, F víko, G výstupky, H kolík.',
         hotove(), az=20, el=28, overlays=EYES_OV + TAGS_F + [TAGS_D[1]])
add_view('popisky-zadni', 'Díly – popisky zezadu', 'Hotové krmítko zezadu s písmeny dílů: A dno, B lišta, C lišta, P plexi, E pevná střecha, G výstupky, D štít.',
         hotove(), az=200, el=28, overlays=EYES_OV + TAGS_E + [TAGS_D[0]])

# ---------- 3. otevřené víko ----------
for az in (15, 330):
    add_view('otevreno-%03d' % az, 'Otevřené víko – plnění slunečnicí', 'Víko F odklopené na pantech dozadu, vidět zásobník mezi plexi a štíty, slunečnici a dírku pro kolík H v horní hraně štítu.',
             hotove(lid=LID, pin_shaft=True), az=az, el=40, overlays=EYES_OV)
add_view('otevreno-prazdne', 'Otevřené víko – prázdný zásobník', 'Víko F odklopené, zásobník bez slunečnice: plexi P zepředu i zezadu, štíty D po stranách, dno A.',
         hotove(seeds=False, lid=LID, pin_shaft=True), az=20, el=55, overlays=EYES_OV)

# ---------- 4. stavy stavby ----------
G_ = 'green'
st_dno = [base(G_)] + rims(G_) + drainsA()
add_view('stav-dno', 'Po fázi 4 – dno s lištami', 'Dno A po fázi 4: spodek a hrany zelené, horní plocha bez barvy (je na ní zrní). Lišty B a C jsou přišroubované, u lišt je 10 odtokových dírek ø4.',
         st_dno, az=25, el=35, overlays=[T((265, 222, 9), 'A'), T((150, 220, 28), 'B'), T((10, 160, 40), 'C')])
st_zas = st_dno + gables('yellow') + plexi() + plexi_screws()
add_view('stav-zasobnik', 'Po fázi 5 – zásobník', 'Na dně stojí dva žluté štíty D, na jejich svislé hrany jsou zepředu i zezadu přišroubované dvě plexi P (4 + 4 vruty 3 × 16).',
         st_zas, az=25, el=30, overlays=TAGS_D + [T((150, 178, 120), 'P'), T((265, 222, 9), 'A')])
st_E = st_zas + [roofE('red')] + studs('red', 'E')
add_view('stav-strecha-e', 'Po kroku 54 – pevná střecha E', 'Pevná střecha E přišroubovaná do štítů, víko F ještě chybí – vidět horní šikmé hrany štítů.',
         st_E, az=25, el=35, overlays=[T(Ept(130, 120, 2), 'E')] + TAGS_D)
add_view('bez-strechy', 'Zásobník bez střechy, se slunečnicí', 'Krmítko bez střechy: slunečnice v zásobníku mezi plexi sjíždí dolů na dno, kde ptáci zobou.',
         st_zas + seeds(), az=20, el=50)

# ---------- 5. rozložený pohled ----------
ex = [base(G_)] + drainsA()
ex += [q.moved((0, 0, 50)) for q in rims(G_)]
GX = {30: -120, 252: 120}
ex += [gable(x, 'yellow').moved((GX[x], 0, 130)) for x in GABLE_X]
ex += [plexi()[0].moved((0, 130, 130)), plexi()[1].moved((0, -130, 130))]
mE = add(sc(nE, 120), (0, 0, 220)); mF = add(sc(nF, 210), (0, 0, 130))
ex += [q.moved(mE) for q in [roofE('red')] + studs('red', 'E')]
ex += [q.moved(mF) for q in [roofF('red')] + studs('red', 'F') + [pin_hole()]]
mH = add(mF, sc(nF, 90))
ex += [q.moved(mH) for q in pin(m='red', shaft=True)]
add_view('rozlozene', 'Rozložené krmítko', 'Všechny dřevěné díly a plexi od sebe (bez vrutů, pantů a oček): dno A, lišty B a C, štíty D, plexi P, střecha E, víko F s výstupky G a kolík H.',
         ex, az=30, el=24, overlays=[T((150, 225, 9), 'A'), T((150, 220, 78), 'B'), T((10, 160, 78), 'C'),
                                       T((-81, 110, 230), 'D'), T((391, 110, 230), 'D'), T((150, 308, 240), 'P'), T((150, -88, 240), 'P'),
                                       T(add(Ept(150, 130, 2), mE), 'E'), T(add(Fpt(120, 120, 2), mF), 'F'), T(add(Fpt(150, 40, 12), mF), 'G'),
                                       T(add(Fpt(261, 40, 24), mH), 'H')])

# ---------- 6. rentgen – schované vruty ----------
add_view('rentgen-strecha-e', 'Rentgen – vruty ve střeše E', 'Střecha E a štíty D průhledné: 4 vruty 3,5 × 40 vedou kolmo střechou do horní šikmé hrany štítů D. Na hotovém krmítku jsou hlavy schované pod krajními výstupky G.',
         [base(G_)] + rims(G_) + [gable(x, 'plexi') for x in GABLE_X] + plexi() + [roofE('plexi')] + e_vruty(),
         az=200, el=30, overlays=[T(Ept(150, 120, 2), 'E'), T((39, 110, 60), 'D'), T((261, 110, 60), 'D')])
add_view('rentgen-dno', 'Rentgen – vruty ve dně', 'Dno A průhledné, pohled zespodu: 14 vrutů – 6 do dlouhých lišt B a 4 do krátkých lišt C (3,5 × 30), 4 do štítů D (3,5 × 40).',
         [base('plexi')] + rims(G_) + gables('yellow') + plexi() + dno_vruty(), az=30, el=-35)
add_view('rentgen-plexi', 'Rentgen – vruty v plexi', 'Štíty D průhledné: vruty 3 × 16 vedou přes plexi P do svislých hran štítů, 2 v každém rohu.',
         [base(G_)] + rims(G_) + [gable(x, 'plexi') for x in GABLE_X] + plexi() + plexi_vruty(), az=30, el=25)

# ---------- 7. detaily (přiblížení) ----------
hp = add(AX, X(75 + 20))
add_view('detail-pant', 'Detail – pant', 'Pant 25 × 40 mm na hřebeni: jeden list je přišroubovaný na víku F, druhý na horní hraně střechy E, každý 2 vruty 3 × 16. Na pantech se víko odklápí dozadu.',
         hotove(), az=330, el=50, focus=BOX(hp, (80, 60, 45), (80, 60, 45)))
pp = Fpt(PIN_P[0], PIN_P[1], 0)
add_view('detail-kolik', 'Detail – kolík H', 'Kolík H na víku F – když stojíš před víkem, je vlevo nahoře u pantů. Jeho hlavička je jako výstupek, dřívko ø8 jde víkem do štítu a drží víko zavřené.',
         hotove(), az=20, el=35, focus=BOX(pp, (90, 70, 70), (50, 60, 60)), overlays=[T(add(pp, sc(nF, 16)), 'H')])
add_view('detail-kolik-otevreno', 'Detail – dírka pro kolík', 'Otevřené víko: ze spodku víka trčí dřívko kolíku H, dírka ø8 je v horní šikmé hraně štítu D – vlevo, když stojíš před víkem.',
         hotove(lid=LID, pin_shaft=True), az=15, el=35, focus=BOX((250, 140, 230), (80, 110, 110)))
ep = eye_base(300, 1)
add_view('detail-ocko', 'Detail – očko', 'Očko zašroubované do boku (čela) střechy E, 12 mm od její horní hrany; do něj se váže šňůra.',
         hotove(), az=160, el=15, overlays=EYES_OV, focus=BOX(ep, (60, 60, 60), (40, 60, 50)))
add_view('detail-plexi', 'Detail – vrut v plexi', 'Roh zásobníku: plexi P přišroubované vrutem 3 × 16 s půlkulatou hlavou do hrany štítu D.',
         hotove(), az=20, el=15, focus=BOX((250, 210, 85), (60, 50, 85)))
add_view('detail-odtoky', 'Detail – odtokové dírky', 'Dno mezi lištou B a plexi: odtokové dírky ø4, kudy odteče voda (slunečnice jimi nepropadne).',
         [base(G_)] + rims(G_) + gables('yellow') + plexi() + drainsA(), az=10, el=80, focus=BOX((150, 190, 30), (110, 40, 30)))
add_view('detail-vystupky', 'Detail – výstupky G', 'Výstupky G – kotoučky ø20 × 10 mm na víku F v mřížce 2 × 7: 13 přilepených, na 14. místě (vlevo nahoře) je hlavička kolíku H, ta se nelepí a dá se vytáhnout. Stejná mřížka je i na střeše E.',
         hotove(), az=10, el=50, focus=[Fpt(0, 0, 0), Fpt(300, 0, 0), Fpt(0, 120, 12), Fpt(300, 120, 12)], overlays=[T(Fpt(150, 40, 12), 'G'), T(Fpt(261, 40, 14), 'H')])
add_view('detail-hreben', 'Detail – hřeben', 'Hřeben střechy: víko F a střecha E se potkávají, panty leží zvenku přes hranu – na nich se víko odklápí.',
         hotove(), az=300, el=30, focus=BOX(AX, (20, 80, 80), (200, 80, 30)))


# ---------- body pro kroužky Pomocníka: kde v obrázku (v % šířky a výšky) leží důležité věci ----------
def _rot(q, a):
    yy, zz = q[1] - AX[1], q[2] - AX[2]
    return (q[0], AX[1] + yy * math.cos(a) - zz * math.sin(a), AX[2] + yy * math.sin(a) + zz * math.cos(a))


def features(i):
    lid = LID if ('otevren' in i) else 0.0
    L = lambda q: _rot(q, lid) if lid else q
    F = {
        'kolík H': [L(add(Fpt(PIN_P[0], PIN_P[1], 0), sc(nF, 8 - PIN_LEN + 0.5 if lid else 10.6)))],
        'pant': [add(add(AX, X(x + 20)), sc(nF, 5.2)) for x in HINGE_X],
        'očko': [eye_top(300, 1), eye_top(0, -1)],
        'vrut v plexi': [(x, 179.4, z) for x, z in PZ] + [(x, 40.6, z) for x, z in PZ],
        'odtoková dírka': [(x, y, 18.5) for x, y in DRAIN],
        'hřeben': [add(AX, X(150))],
        'slunečnice': [(150, 110, 92.6)],
        'vrut ve střeše E': [Ept(x, dd, 0.6) for x in (39, 261) for dd in E_SCREW_D],
        'vrut ve dně': [(x, y, -0.8) for x, y in HB + HC + HD],
        'dírka pro kolík ve štítu': [add(Fpt(PIN_P[0], PIN_P[1], -18), sc(nF, -0.6))],
    }
    if i.startswith('rentgen-strecha'): keys = ['vrut ve střeše E']
    elif i in ('rentgen-dno', 'hotovo-zespodu'): keys = ['vrut ve dně']
    elif i == 'rentgen-plexi': keys = ['vrut v plexi']
    elif i == 'stav-dno': keys = ['odtoková dírka']
    elif i == 'stav-zasobnik': keys = ['vrut v plexi', 'odtoková dírka']
    elif i == 'detail-odtoky': keys = ['odtoková dírka']
    elif i == 'detail-pant': keys = ['pant', 'hřeben']
    elif i == 'detail-vystupky': keys = ['kolík H', 'pant']
    elif i == 'detail-ocko': keys = ['očko']
    elif i == 'detail-kolik': keys = ['kolík H', 'pant']
    elif i == 'bez-strechy': keys = ['vrut v plexi', 'odtoková dírka', 'slunečnice']
    elif i == 'stav-strecha-e': keys = ['vrut v plexi']
    elif i == 'rozlozene': keys = []
    elif lid: keys = ['kolík H', 'pant', 'očko', 'vrut v plexi', 'dírka pro kolík ve štítu'] + (['slunečnice'] if 'prazdne' not in i else [])
    else:
        keys = ['kolík H', 'pant', 'očko', 'vrut v plexi', 'odtoková dírka', 'hřeben', 'slunečnice']
        if i in ('hotovo-135', 'hotovo-225', 'popisky-zadni'): keys.remove('pant')
        if i in ('hotovo-090', 'hotovo-270'): keys.remove('odtoková dírka')
    return {k: F[k] for k in keys}


def body(i, sol, kw, svg):
    import re as _re
    from render3d import View, _occluded
    vb = [float(v) for v in _re.search(r'viewBox="([-\d. ]+)"', svg).group(1).split()]
    cw, ch = W - 48, H - 48
    k = min(cw / vb[2], ch / vb[3])
    ox, oy = 24 + (cw - vb[2] * k) / 2, 24 + (ch - vb[3] * k) / 2
    Vw = View(kw.get('az', 35), kw.get('el', 30))
    def pct(q):
        px, py = Vw.p(q)
        return round((ox + (px - vb[0]) * k) / W * 100), round((oy + (py - vb[1]) * k) / H * 100)
    out = {}
    names = {o['text']: [] for o in kw.get('overlays', []) if o.get('t') == 'tag'}
    for o in kw.get('overlays', []):
        if o.get('t') == 'tag':
            names[o['text']].append(pct(o['pts'][0]))
    for t, ps in names.items():
        out['štítek ' + t] = ps
    for name, pts in features(i).items():
        ok = [pct(q) for q in pts if not _occluded(q, Vw, sol, eps=1.5)]
        ok = [p for p in ok if 2 <= p[0] <= 98 and 2 <= p[1] <= 98]
        if ok:
            out[name] = ok
    return out


# ---------- render ----------
def png(svg, path):
    svg = svg.replace('class="r3"', 'class="r3" preserveAspectRatio="xMidYMid meet"').replace('style="width:', 'data-w="')
    html = ('<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;700;800&display=swap">'
            '<style>html,body{margin:0;background:#fff}div{width:%dpx;height:%dpx;padding:24px;box-sizing:border-box;container-type:size}'
            'svg{width:100%%;height:100%%;display:block}</style></head><body><div>%s</div></body></html>') % (W, H, svg)
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False) as f:
        f.write(html)
    p = path + '.png'
    subprocess.run([CHROME, '--headless', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=3000', '--force-device-scale-factor=1',
                    '--screenshot=' + p, '--window-size=%d,%d' % (W, H), 'file://' + f.name], check=True, capture_output=True)
    os.unlink(f.name)
    Image.open(p).convert('RGB').save(path + '.webp', 'WEBP', quality=82, method=6)
    os.unlink(p)


def main():
    os.makedirs(OUT, exist_ok=True)
    man_p = os.path.join(OUT, 'pohledy.json')
    man = {m['id']: m for m in json.load(open(man_p))} if os.path.exists(man_p) and len(sys.argv) > 1 else {}
    for i, nazev, popis, sol, kw in V:
        kw = dict(kw)
        foc = kw.pop('focus', None)
        svg = render(sol, max_w=42, max_h=28, pad=4 if foc else 8, focus=foc, **kw)
        png(svg, os.path.join(OUT, i))
        man[i] = {'id': i, 'nazev': nazev, 'popis': popis, 'body': body(i, sol, kw, svg)}
        print('·', i)
    json.dump(list(man.values()), open(man_p, 'w'), ensure_ascii=False, indent=1)
    karty = ''.join('<figure><img src="%s.webp" loading="lazy"><figcaption><b>%s</b> <code>%s</code><br>%s</figcaption></figure>' % (m['id'], m['nazev'], m['id'], m['popis']) for m in man.values())
    open(os.path.join(OUT, 'index.html'), 'w').write(
        '<!doctype html><meta charset="utf-8"><title>Pohledy pro Pomocníka – návrh</title><style>body{font-family:system-ui;margin:24px;color:#1d2430}'
        'main{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:20px}figure{margin:0}img{width:100%%;border:1px solid #e3e7ec;border-radius:8px}'
        'figcaption{font-size:13px;line-height:1.4;margin-top:6px}code{color:#8a94a0}</style><h1>Pohledy pro Pomocníka – návrh ke kontrole (%d)</h1><main>%s</main>' % (len(man), karty))
    print('%d pohledů → %s' % (len(man), OUT))


if __name__ == '__main__':
    main()

"""Vizuální kontrola po krocích: z PNG stránek (pg/NN.png) vyřízne každý krok zvlášť
a poskládá dvojice „předchozí krok | tento krok“, aby šlo porovnat stav stavby.
Použití: python3 tools/krokove_vyrezy.py <složka s pg/*.png> <výstupní složka>"""
import re, sys, os
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
html = open(os.path.join(os.path.dirname(__file__), '..', 'vystup', 'ptaci-bistro-tisk.html'), encoding='utf-8').read()
pages = re.split(r'<section class="page', html)[1:]
crops = {}
for i, pg in enumerate(pages, 1):
    steps = [int(n) for n in re.findall(r'<div class="sn">(\d+)</div>', pg)]
    if not steps: continue
    im = Image.open(os.path.join(src, '%02d.png' % i)).convert('RGB'); w, h = im.size
    top, bot = int(h * 0.13), int(h * 0.97)        # bez hlavičky fáze
    if len(steps) == 2:
        boxes = [(0, top, w // 2, bot), (w // 2, top, w, bot)]
    else:
        boxes = [(0, top, w, bot)]
    for n, b in zip(steps, boxes):
        crops[n] = im.crop(b)
        crops[n].save(os.path.join(out, 'krok%02d.png' % n))
for n in sorted(crops):
    if n - 1 not in crops: continue
    a, b = crops[n - 1], crops[n]
    H = 900
    a = a.resize((int(a.width * H / a.height), H)); b = b.resize((int(b.width * H / b.height), H))
    P = Image.new('RGB', (a.width + b.width + 20, H + 40), 'white')
    P.paste(a, (0, 40)); P.paste(b, (a.width + 20, 40))
    d = ImageDraw.Draw(P); d.text((10, 10), 'PŘEDCHOZÍ: krok %d' % (n - 1), fill='black'); d.text((a.width + 30, 10), 'TENTO: krok %d' % n, fill='red')
    P.save(os.path.join(out, 'par%02d.png' % n))
print(len(crops), 'kroků')

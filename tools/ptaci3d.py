#!/usr/bin/env python3
"""Ptáci pro 3D krmítko (pověšené krmítko): z ptaci/web/<druh>-md.webp odřízne větvičku pod nohama a uloží menší obrázek do pomocnik/3d/ptaci/<druh>.webp. Potřebuje Pillow."""
import colorsys, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRUHY = ['konadra-bez-vetve', 'modrinka', 'brhlik', 'vrabec', 'zvonek', 'hyl']
for d in DRUHY:
    im = Image.open(os.path.join(ROOT, 'ptaci', 'web', d + '-md.webp')).convert('RGBA')
    w, h = im.size
    if 'bez-vetve' not in d:   # oříznout po horní hraně větvičky (řádky s hodně hnědými pixely); nohy pak stojí na hraně lišty
        px = im.load()
        def hneda(y):
            n = 0
            for x in range(0, w, 2):
                r, g, b, a = px[x, y]
                hh, sat, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                n += a > 200 and 0.03 < hh < 0.11 and sat > 0.4 and 0.3 < v < 0.75
            return n * 2
        y = h - 1
        while y > h * 0.6 and hneda(y) < w * 0.12: y -= 1    # dno větvičky
        while y > h * 0.6 and hneda(y) >= w * 0.12: y -= 1   # horní hrana hnědé části
        im = im.crop((0, 0, w, y - 2))
        px = im.load(); hc = im.height   # zbytek větvičky (šikmý výhonek) v dolních 14 %
        for yy in range(int(hc * 0.86), hc):
            for x in range(w):
                r, g, b, al = px[x, yy]
                hh, sat, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                if al and ((0.02 < hh < 0.12 and sat > 0.35) or (v < 0.38 and r >= g >= b and r - b > 10)):
                    px[x, yy] = (0, 0, 0, 0)
    bb = im.getbbox()
    im = im.crop(bb)
    k = 320 / im.height
    im = im.resize((round(im.width * k), 320), Image.LANCZOS)
    im.save(os.path.join(ROOT, 'pomocnik', '3d', 'ptaci', d.replace('-bez-vetve', '') + '.webp'), quality=82)
    print(d, im.size)

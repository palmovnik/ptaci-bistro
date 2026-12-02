"""Připraví kresby ptáků od Gemini (ptaci/*.png, 1600 px) pro návod: ořez na obsah, 3 velikosti, menší paleta.
Spouští se jen po změně obrázků (potřebuje Pillow); build.py pak čte hotové ptaci/web/*.png bez externích knihoven."""
import json, os
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ptaci')
SIZES = {'sm': 220, 'md': 640, 'lg': 1200}
meta = {}
for f in sorted(os.listdir(D)):
    if not f.endswith('.png'):
        continue
    sp = f[:-4]
    im = Image.open(os.path.join(D, f)).convert('RGBA')
    im = im.crop(im.getbbox())
    meta[sp] = [im.width, im.height]
    for k, px in SIZES.items():
        r = im.copy()
        r.thumbnail((px, px), Image.LANCZOS)
        r = r.quantize(colors=192, method=Image.FASTOCTREE)
        r.save(os.path.join(D, 'web', '%s-%s.png' % (sp, k)), optimize=True)
json.dump(meta, open(os.path.join(D, 'web', 'meta.json'), 'w'))
print(meta)

"""Připraví kresby ptáků od Gemini (ptaci/*.png, 1600 px) pro návod: ořez na obsah + průhledný okraj, 3 velikosti, bezztrátové WebP.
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
    # průhledný okraj 6 px: při zvětšení v PDF se krajní řádek obrázku „natahuje“ (výstupek na temeni / pod nohama)
    pad = Image.new('RGBA', (im.width + 12, im.height + 12), (0, 0, 0, 0)); pad.paste(im, (6, 6)); im = pad
    meta[sp] = [im.width, im.height]
    for k, px in SIZES.items():
        r = im.copy()
        r.thumbnail((px, px), Image.LANCZOS)
        r.save(os.path.join(D, 'web', '%s-%s.webp' % (sp, k)), 'WEBP', lossless=True, method=6)
json.dump(meta, open(os.path.join(D, 'web', 'meta.json'), 'w'))
print(meta)

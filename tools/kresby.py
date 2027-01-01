"""Kresby kroků pro Pomocníka: z ptaci-bistro-tisk.html vytáhne u každého kroku jen vizualizaci
(.fig bez rámečku „Všimni si“) – bez čísla, dílů, nářadí a textu. Text kroku má Pomocník v podkladech
a píše ho sám. Výstup: pomocnik/kroky/NN.webp (šířka do 900 px, bílý okraj).
Potřebuje: pip3 install --user playwright (bere systémový Google Chrome)."""
import os, io
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DST = os.path.join(ROOT, 'pomocnik', 'kroky')
CHROME = os.environ.get('CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')


def orizni(im, pad=28):
    bg = Image.new('RGB', im.size, 'white')
    box = ImageChops.difference(im, bg).convert('L').point(lambda v: 255 if v > 12 else 0).getbbox()
    if box:
        im = im.crop(box)
    k = min(1, (900 - 2 * pad) / im.width, (900 - 2 * pad) / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    out = Image.new('RGB', (im.width + 2 * pad, im.height + 2 * pad), 'white')
    out.paste(im, (pad, pad))
    return out


def main():
    os.makedirs(DST, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 1600, 'height': 1132}, device_scale_factor=2)
        pg.goto('file://' + os.path.abspath(os.path.join(ROOT, 'vystup', 'ptaci-bistro-tisk.html')))
        pg.wait_for_load_state('networkidle')
        pg.add_style_tag(content='html,body{background:#fff!important} .notice{display:none!important} body *{visibility:hidden!important} .kresba, .kresba *{visibility:visible!important}')
        steps = pg.query_selector_all('.step')
        n = 0
        for st in steps:
            num = int(st.query_selector('.sn').text_content().strip())
            fig = st.query_selector('.fig')
            fig.scroll_into_view_if_needed()
            fig.evaluate("e => { document.querySelectorAll('.kresba').forEach(x => x.classList.remove('kresba')); e.classList.add('kresba'); }")
            im = Image.open(io.BytesIO(fig.screenshot())).convert('RGB')
            orizni(im).save(os.path.join(DST, '%02d.webp' % num), 'WEBP', quality=82, method=6)
            n += 1
        b.close()
    print('kresby: %d kroků → pomocnik/kroky/' % n)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Kódy sad pro Pomocníka a kartička „Nevíš si rady?“ s QR kódem.

Kódy jsou TAJNÉ – repozitář je veřejný. Všechno se ukládá do soukrome/ (v .gitignore):
  soukrome/pomocnik-kody.json   kódy sad (vznikne jednou, pak se jen čte)
  soukrome/kody-secret.json     {sha256(kód): sada} → npx wrangler secret put KODY < soukrome/kody-secret.json
  soukrome/karticka-pomocnik.html / .pdf   8 kartiček A6 na 2 listech A4 (7 sad + 1 rezerva)
  soukrome/tisk/karticka-pomocnik.pdf      rastrová verze k tisku

Spuštění (potřebuje segno):  python3 tools/pomocnik_kody.py
Kód lze zablokovat odebráním z kody-secret.json a novým `wrangler secret put KODY`.
"""
import base64, hashlib, json, os, secrets, subprocess

import segno

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'soukrome')
URL = 'https://palmovnik.github.io/ptaci-bistro/pomocnik/#k='
SADY = ['Sada 1', 'Sada 2', 'Sada 3', 'Sada 4', 'Sada 5', 'Sada 6', 'Sada PLUS', 'Rezerva']
ABC = 'ACDEFHJKMNPRTUVWXY3479'   # bez 0/O, 1/I/L, 2/Z, 5/S, 8/B, 6/G – nedají se splést


def norm(k):
    return ''.join(c for c in k.upper() if c.isalnum())


def kody():
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'pomocnik-kody.json')
    k = json.load(open(p)) if os.path.exists(p) else {}
    for s in SADY:
        if s not in k:
            k[s] = ''.join(secrets.choice(ABC) for _ in range(10))
    json.dump(k, open(p, 'w'), ensure_ascii=False, indent=1)
    sec = {hashlib.sha256(norm(v).encode()).hexdigest(): s for s, v in k.items()}
    json.dump(sec, open(os.path.join(OUT, 'kody-secret.json'), 'w'), ensure_ascii=False)
    return k


def qr_svg(data):
    q = segno.make(data, error='m', boost_error=False)
    s = q.svg_inline(scale=1, border=0, dark='#1d2430', omitsize=True)
    return s


def bird():
    b = open(os.path.join(ROOT, 'ptaci', 'web', 'konadra-md.webp'), 'rb').read()
    return 'data:image/webp;base64,' + base64.b64encode(b).decode()


CSS = '''
@page { size: A4 portrait; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; font-family: Rubik, system-ui, sans-serif; color: #1d2430; }
.list { width: 210mm; height: 297mm; display: grid; grid-template-columns: 105mm 105mm; grid-template-rows: 148.5mm 148.5mm; page-break-after: always; position: relative; }
.list::before, .list::after { content: ''; position: absolute; border: 0 dashed #b8c0c9; }
.list::before { left: 105mm; top: 0; bottom: 0; border-left-width: .3mm; }
.list::after { top: 148.5mm; left: 0; right: 0; border-top-width: .3mm; }
.k { padding: 11mm 10mm 8mm; display: flex; flex-direction: column; position: relative; overflow: hidden; }
.pas { position: absolute; left: 10mm; right: 10mm; top: 5.5mm; height: 3mm; border-radius: 1.5mm; background: #0B5CAD; }   /* odsazené od řezu i od kraje papíru */
.hl { font-weight: 900; font-size: 11mm; line-height: 1.02; margin: 2mm 0 7mm; letter-spacing: -.2mm; }
.r { display: flex; gap: 3.5mm; align-items: flex-start; margin-bottom: 5mm; }
.n { flex: none; width: 9.5mm; height: 9.5mm; border-radius: 50%; background: #F7D117; font-weight: 900; font-size: 5.6mm; display: grid; place-items: center; }
.n.b { background: #0B5CAD; color: #fff; }
.t { font-size: 5.4mm; line-height: 1.25; padding-top: 1mm; }
.t b { font-weight: 800; }
.qrbox { margin-top: auto; display: flex; align-items: flex-end; gap: 4mm; }
.qr { width: 46mm; height: 46mm; padding: 3mm; border: .5mm solid #1d2430; border-radius: 3mm; background: #fff; flex: none; }
.qr svg { width: 100%; height: 100%; display: block; }
.side { flex: 1; display: flex; flex-direction: column; gap: 2mm; }
.side img { width: 30mm; align-self: flex-end; margin-bottom: -1mm; }
.tip { font-size: 3.6mm; line-height: 1.3; color: #5d6877; }
.box { margin-top: 3mm; background: #DCEBF8; border: .4mm solid #b7d3ee; border-radius: 3mm; padding: 3.5mm 4mm; font-size: 4.2mm; line-height: 1.3; }
.box b { font-weight: 800; }
.sada { position: absolute; right: 10mm; bottom: 6mm; font-size: 2.6mm; color: #9aa3ad; font-weight: 600; }
'''


def karta(sada, kod, img):
    return '''<div class="k"><div class="pas"></div>
<div class="hl">Nevíš si rady?</div>
<div class="r"><div class="n">1</div><div class="t"><b>Zeptej se táty.</b></div></div>
<div class="r"><div class="n b">2</div><div class="t">Neví si rady ani táta? <b>Zeptej se Pomocníka!</b></div></div>
<div class="box">Pomocník ti ukáže správný obrázek z&nbsp;návodu a&nbsp;vysvětlí, <b>proč</b> se to dělá právě tak.</div>
<div class="qrbox"><div class="qr">%s</div><div class="side"><img src="%s" alt=""><div class="tip">Naskenuj mobilem, vyfoť, na čem stavíš, a&nbsp;zeptej se.</div></div></div>
<div class="sada">%s</div></div>''' % (qr_svg(URL + kod), img, sada)


def kartička(k):
    img = bird()
    karty = [karta(s, k[s], img) for s in SADY]
    listy = ''.join('<div class="list">%s</div>' % ''.join(karty[i:i + 4]) for i in range(0, len(karty), 4))
    h = ('<!doctype html><html lang="cs"><head><meta charset="utf-8"><title>Pomocník – kartičky</title>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;600;800;900&display=swap">'
         '<style>%s</style></head><body>%s</body></html>') % (CSS, listy)
    p = os.path.join(OUT, 'karticka-pomocnik.html')
    open(p, 'w').write(h)
    pdf = os.path.join(OUT, 'karticka-pomocnik.pdf')
    subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless', '--disable-gpu',
                    '--no-pdf-header-footer', '--virtual-time-budget=8000', '--print-to-pdf=' + pdf, 'file://' + p],
                   check=True, capture_output=True)
    os.makedirs(os.path.join(OUT, 'tisk'), exist_ok=True)
    subprocess.run(['swift', os.path.join(ROOT, 'tools', 'tisk_raster.swift'), pdf,
                    os.path.join(OUT, 'tisk', 'karticka-pomocnik.pdf'), '450'], check=True, capture_output=True)
    print('kartičky: soukrome/karticka-pomocnik.pdf (+ soukrome/tisk/)')


if __name__ == '__main__':
    k = kody()
    kartička(k)
    print('kódy: soukrome/pomocnik-kody.json, secret: soukrome/kody-secret.json (%d sad)' % len(k))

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


CSS = """
@page { size: A4 portrait; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; font-family: Rubik, system-ui, sans-serif; color: #1d2430; }
.list { width: 210mm; height: 297mm; display: grid; grid-template-columns: 105mm 105mm; grid-template-rows: 148.5mm 148.5mm; page-break-after: always; position: relative; }
.list::before, .list::after { content: ''; position: absolute; border: 0 dashed #c9d0d8; }
.list::before { left: 105mm; top: 0; bottom: 0; border-left-width: .25mm; }
.list::after { top: 148.5mm; left: 0; right: 0; border-top-width: .25mm; }
.k { padding: 12mm 12mm 10mm; display: flex; flex-direction: column; align-items: center; text-align: center; position: relative; }
.ik { width: 15mm; height: 15mm; color: #0B5CAD; }
.hl { font-weight: 900; font-size: 9.5mm; line-height: 1.05; margin: 3mm 0 2.5mm; letter-spacing: -.15mm; }
.po { font-size: 4.3mm; line-height: 1.3; color: #5d6877; max-width: 72mm; }
.po b { color: #1d2430; font-weight: 700; }
.qr { width: 48mm; height: 48mm; margin: 7mm 0 6mm; padding: 3.5mm; border: .35mm solid #d5dbe2; border-radius: 4mm; flex: none; }
.qr svg { width: 100%; height: 100%; display: block; }
.kr { display: flex; flex-direction: column; gap: 2.6mm; align-items: flex-start; }
.kr div { display: flex; align-items: center; gap: 2.6mm; font-size: 4.3mm; font-weight: 600; }
.kr svg { width: 6mm; height: 6mm; color: #0B5CAD; flex: none; }
.sada { position: absolute; right: 9mm; bottom: 7mm; font-size: 2.5mm; color: #a7afb8; font-weight: 600; }
"""

# Ikony ve stylu SF Symbols: tenká zaoblená linka, currentColor
I_OTAZKA = ('<svg class="ik" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M12 3.2c-5 0-8.8 3.4-8.8 7.8 0 2.4 1.1 4.5 2.9 6l-.8 3.6 3.9-1.9c.9.3 1.8.4 2.8.4 5 0 8.8-3.4 8.8-7.9S17 3.2 12 3.2z"/>'
            '<path d="M9.7 9.1a2.4 2.4 0 1 1 3.3 2.2c-.6.3-1 .8-1 1.4v.6"/><circle cx="12" cy="15.9" r=".45" fill="currentColor"/></svg>')
I_SKEN = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
          '<path d="M3.5 8V5.5a2 2 0 0 1 2-2H8M16 3.5h2.5a2 2 0 0 1 2 2V8M20.5 16v2.5a2 2 0 0 1-2 2H16M8 20.5H5.5a2 2 0 0 1-2-2V16"/>'
          '<rect x="8" y="8" width="8" height="8" rx="1.2"/></svg>')
I_FOTO = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
          '<path d="M3.5 8.5a2 2 0 0 1 2-2h2.2l1.4-2h5.8l1.4 2h2.2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/>'
          '<circle cx="12" cy="12.8" r="3.4"/></svg>')


def karta(sada, kod, img=None):
    return ('<div class="k">%s<div class="hl">Nevíš si rady?</div>'
            '<div class="po"><b>Pomocník</b> ví všechno o&nbsp;Ptačím&nbsp;bistru a&nbsp;jeho výrobě.</div>'
            '<div class="qr">%s</div>'
            '<div class="kr"><div>%sNaskenuj mobilem.</div><div>%sPtej se, nebo pošli fotku.</div></div>'
            '<div class="sada">%s</div></div>') % (I_OTAZKA, qr_svg(URL + kod), I_SKEN, I_FOTO, sada)


def kartička(k):
    karty = [karta(s, k[s]) for s in SADY]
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

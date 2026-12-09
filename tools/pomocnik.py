#!/usr/bin/env python3
"""Připraví podklady pro Pomocníka (chatbot ke stavebnici).

1. pomocnik-worker/src/kontext.js – celý text návodu, listu Pro tátu, sady PLUS
   a obsahu sáčků (z vygenerovaných HTML a NAKUPNI-SEZNAM.md). Pomocník z něj odpovídá.
2. pomocnik/kroky/NN.webp – obrázek každého kroku (z PNG kontroly), které Pomocník
   ukazuje dětem a sám si je prohlíží, když porovnává fotku.

Spouštěj po změně návodu (po build.py a tools/vyrenderuj_kontrolu.sh):
    python3 tools/pomocnik.py [/cesta/ke/krmitko-kontrola]
Obrázky potřebují Pillow.
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KONTROLA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(ROOT), 'krmitko-kontrola')


def popisky(m):
    """Z výkresu (SVG) nech jen popisky – míry a názvy, které jsou jen na obrázku."""
    t = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<text[^>]*>.*?</text>', m.group(0), flags=re.S)]
    t = list(dict.fromkeys(x for x in t if x and not x.isdigit()))
    return '\n[na obrázku: %s]\n' % ' · '.join(t) if t else ' '


def text(path, steps=False):
    s = open(os.path.join(ROOT, path)).read()
    s = re.sub(r'<style.*?</style>|<script.*?</script>', '', s, flags=re.S)
    if steps:
        s = re.sub(r'<div class="sn">(\d+)</div>', r'\n\n### KROK \1\n', s)
    s = re.sub(r'<header', '\n\n---\n<header', s)
    s = re.sub(r'<svg.*?</svg>', popisky, s, flags=re.S)
    s = re.sub(r'<(br|/p|/li|/div|/h\d|/tr)[^>]*>', '\n', s)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s).replace('\xa0', ' ')
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\n[ \t]*', '\n', s)
    s = re.sub(r'\n\d{1,2}\n', '\n', s)          # čísla stran
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()


def section(md, start, end):
    s = open(os.path.join(ROOT, md)).read()
    i = s.index(start)
    j = s.index(end, i) if end else len(s)
    return s[i:j].strip()


def bez_opakovani(t):
    """Štítky jsou na listu 7× za sebou – nech každý odstavec jen jednou."""
    return '\n\n'.join(dict.fromkeys(x.strip() for x in t.split('\n\n') if x.strip()))


def zvuky():
    d = json.load(open(os.path.join(ROOT, 'z', 'zdroje.json')))
    return '\n'.join('- %s: %s, autor %s, licence %s' % (k, v.get('title', ''), v.get('artist', ''), v.get('license', '')) for k, v in d.items())


ROZMERY = """- Dno A 300 × 220 × 18, kolem něj 4 lišty 20 × 20 (vysoké 20 nad dnem) – ptáci na nich sedí.
- Štíty D 2×: 130 široké, špička 205 nad dnem; stojí 30 mm od konců dna.
- Dvě plexi okna 240 × 110 × 3 mezi štíty, zásobník zrní je mezi nimi.
- Střecha ze dvou desek pod 45°: pevná zadní E 300 × 185 (přišroubovaná 4 vruty do štítů), přední víko F 300 × 170 na 2 pantech 25 × 40 (75 mm od konců), zavírá se kolíkem H.
- Okapy přesahují dno, ať voda kape mimo, a jsou asi 65 mm nad lištami, ať se pták pod ně vejde.
- Výstupky = červené kotoučky G na střeše v mřížce 37 × 37 mm (jako kostka stavebnice).
- Očka na zavěšení jsou v bocích střechy E, 25 mm od horní hrany. Celek je asi 300 dlouhý, 280 hluboký (se střechou) a asi 250 vysoký (bez kotoučků).
- Spárovka smrk 18 mm, vruty nerez A2 3,5 × 30 zápustné a 3 × 16 půlkulaté, každý vrut se předvrtává ø2. Barvy vrtáků: ø2 zelená, ø4 červená, ø8 modrá."""


POHLEDY = json.load(open(os.path.join(ROOT, 'pomocnik', 'pohledy', 'pohledy.json')))


def kontext():
    parts = [
        '# NÁVOD PTAČÍ BISTRO (celý text, kroky jsou označené ### KROK N)\n\n' + text('ptaci-bistro-tisk.html', steps=True),
        '# LIST „PRO TÁTU – PŘEČTI PRVNÍ“\n\n' + text('pro-tatu.html'),
        '# SADA PLUS (jen jedna sada, jde do Anglie, pro pětileté dítě) – jiné strany Než začneš a Díly\n\n' + text('plus.html'),
        '# DOPIS K DÁRKU (leží v krabici navrchu)\n\n' + text('dopis.html'),
        '# KARTIČKA NA PARAPET „Kdo k nám chodí na oběd“ (sáček 7, dvě stejné kartičky)\n\n' + text('karticka.html').split('Ptačí bistro · krmítko postavil')[0],
        '# ŘEZY NA PILE (jen pro tátu/výrobce – díly už jsou v krabici uřezané)\n\n' + text('rezy.html'),
        '# HOTOVÉ KRMÍTKO – ROZMĚRY (z 3D modelu, mm)\n\n' + ROZMERY,
        '# ŠABLONY 1 : 1 (texty a popisky na šablonách)\n\n' + text('sablony-A4.html') + '\n\n' + text('sablony-A3.html'),
        '# ŠTÍTKY NA SÁČKY A DÓZY S BARVOU\n\n' + bez_opakovani(text('stitky.html')),
        '# POLEP KRABICE\n\n' + text('krabice.html'),
        '# ZÁKLADNÍ PARAMETRY (README)\n\n' + section('README.md', '## Základní parametry', '## Jak projekt funguje'),
        '# KONSTRUKČNÍ PRAVIDLA A PROČ JE TO TAK (z dokumentace projektu)\n\n' + section('CLAUDE.md', '## Konstrukční pravidla', '## ⚠️ QR'),
        '# VÝSLEDKY 3D SIMULACE (ověřené míry, kolize, vruty, okraje – podle kroků)\n\n' + open(os.path.join(ROOT, 'simulace-vysledek.txt')).read().strip(),
        '# ZVUKY PTÁKŮ (QR kódy v návodu vedou na palmovnik.github.io/ptaci-bistro/z/<druh>)\n\n' + zvuky(),
        '# 3D POHLEDY NA KRMÍTKO (předgenerované obrázky mimo návod: ze všech stran, popisky dílů, otevřené víko, stavy, rozložené, rentgen vrutů, detaily) – id: název – co ukazuje\n\n' + '\n'.join('%s: %s – %s%s' % (m['id'], m['nazev'], m['popis'], (' | body X,Y v %: ' + '; '.join('%s %s' % (k, ' a '.join('%d,%d' % tuple(p) for p in v)) for k, v in m.get('body', {}).items())) if m.get('body') else '') for m in POHLEDY),
        '# NÁKUPNÍ SEZNAM A BALENÍ (pro dárce: obchody, ceny, barvy, náhradní díly, obsah sáčků, sada PLUS) – ceny a obchody dětem neříkej\n\n' + open(os.path.join(ROOT, 'NAKUPNI-SEZNAM.md')).read().strip(),
    ]
    out = '\n\n'.join(parts)
    dst = os.path.join(ROOT, 'pomocnik-worker', 'src', 'kontext.js')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, 'w') as f:
        f.write('// Vygenerováno tools/pomocnik.py – neupravovat ručně.\nexport const KONTEXT = %s;\nexport const POHLEDY = %s;\n' % (json.dumps(out, ensure_ascii=False), json.dumps([m['id'] for m in POHLEDY])))
    n = len(re.findall(r'### KROK \d+', out))
    print('kontext.js: %d znaků, %d kroků' % (len(out), n))
    return n


def obrazky(n):
    from PIL import Image
    dst = os.path.join(ROOT, 'pomocnik', 'kroky')
    os.makedirs(dst, exist_ok=True)
    for k in range(1, n + 1):
        src = os.path.join(KONTROLA, 'kroky', 'krok%02d.png' % k)
        im = Image.open(src).convert('RGB')
        w = 900
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(os.path.join(dst, '%02d.webp' % k), 'WEBP', quality=80, method=6)
    print('obrázky: %d kroků → pomocnik/kroky/' % n)


if __name__ == '__main__':
    obrazky(kontext())

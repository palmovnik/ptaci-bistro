#!/usr/bin/env python3
"""Připraví podklady pro Pomocníka (chatbot ke stavebnici).

1. pomocnik-worker/src/kontext.js – celý text návodu, listu Pro tátu, sady PLUS
   a obsahu sáčků (z vygenerovaných HTML a docs/NAKUP-7-SAD.md). Pomocník z něj odpovídá.
2. pomocnik/kroky/NN.webp – kresba každého kroku (tools/kresby.py, bez čísla a textu), kterou Pomocník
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
- Sražená (zaoblená) hrana štítu D: každý přířez D 130 × 205 má jednu dlouhou hranu původní ze spárovky – rohy má lehce sražené, zaoblené – a druhou dlouhou hranu řezanou, ostrou. To je v pořádku, ne vada. Dlouhé hrany jsou svislé boky štítu (na oba se šroubuje plexi), krátké hrany jsou dole (na dno) a nahoře (tam se řeže špička). Kam sražená hrana přijde, NEZÁLEŽÍ: oba boky nesou plexi stejně, vrut jde doprostřed hrany a sražení 1–2 mm mu nevadí, štít je souměrný, takže šablona D ani natírání (nenatřená strana dovnitř) se tím nemění. Hezčí je dát oba štíty sraženou hranou na stejnou stranu krmítka – stačí je tak přiložit už v kroku 11. Sraženou hranu nezabrušovat do ostra a ostrou hranu v kroku 11 jen lehce zabrousit jako ostatní hrany.
- Dvě plexi okna 240 × 110 × 3 mezi štíty, zásobník zrní je mezi nimi.
- Střecha ze dvou desek pod 45°: pevná zadní E 300 × 185 (přišroubovaná 4 vruty do štítů), přední víko F 300 × 170 na 2 pantech 25 × 40 (75 mm od konců), zavírá se kolíkem H.
- Okapy přesahují dno, ať voda kape mimo, a jsou asi 65 mm nad lištami, ať se pták pod ně vejde.
- Výstupky = červené kotoučky G na střeše v mřížce 37 × 37 mm (jako kostka stavebnice).
- Očka na zavěšení jsou v bocích střechy E, 12 mm od horní hrany – skoro nad těžištěm, aby krmítko viselo rovně. Celek je asi 300 dlouhý, 280 hluboký (se střechou) a asi 250 vysoký (bez kotoučků).
- Spárovka smrk 18 mm, vruty nerez A2 3,5 × 30 (do lišt) a 3,5 × 40 (do štítů) zápustné a 3 × 16 půlkulaté, každý vrut se předvrtává ø2. Barvy vrtáků: ø2 zelená, ø4 červená, ø8 modrá."""


POHLEDY = json.load(open(os.path.join(ROOT, 'pomocnik', 'pohledy', 'pohledy.json')))


def kontext():
    parts = [
        '# NÁVOD PTAČÍ BISTRO (celý text, kroky jsou označené ### KROK N)\n\n' + text('vystup/ptaci-bistro-tisk.html', steps=True),
        '# LIST „PRO TÁTU – PŘEČTI PRVNÍ“\n\n' + text('vystup/pro-tatu.html'),
        '# DOPIS K DÁRKU (leží v krabici navrchu)\n\n' + text('vystup/dopis.html'),
        '# KARTIČKA NA PARAPET „Kdo k nám chodí na oběd“ (sáček 7, dvě stejné kartičky)\n\n' + text('vystup/karticka.html').split('Ptačí bistro · krmítko postavil')[0],
        '# ŘEZY NA PILE (jen pro tátu/výrobce – díly už jsou v krabici uřezané)\n\n' + text('vystup/rezy.html'),
        '# HOTOVÉ KRMÍTKO – ROZMĚRY (z 3D modelu, mm)\n\n' + ROZMERY,
        '# ŠABLONY 1 : 1 (texty a popisky na šablonách)\n\n' + text('vystup/sablony-A4.html') + '\n\n' + text('vystup/sablony-A3.html'),
        '# ŠTÍTKY NA SÁČKY A DÓZY S BARVOU\n\n' + bez_opakovani(text('vystup/stitky.html')),
        '# POLEP KRABICE\n\n' + text('vystup/krabice.html'),
        '# ZÁKLADNÍ PARAMETRY (README)\n\n' + section('README.md', '## Základní parametry', '## Pro vývojáře'),
        '# KONSTRUKČNÍ PRAVIDLA A PROČ JE TO TAK (z dokumentace projektu)\n\n' + section('CLAUDE.md', '## Konstrukční pravidla', '## ⚠️ QR'),
        '# VÝSLEDKY 3D SIMULACE (ověřené míry, kolize, vruty, okraje – podle kroků)\n\n' + open(os.path.join(ROOT, 'generator', 'simulace-vysledek.txt')).read().strip(),
        '# ZVUKY PTÁKŮ (QR kódy v návodu vedou na palmovnik.github.io/ptaci-bistro/z/<druh>)\n\n' + zvuky(),
        '# 3D POHLEDY NA KRMÍTKO (předgenerované obrázky mimo návod: ze všech stran, popisky dílů, otevřené víko, stavy, rozložené, rentgen vrutů, detaily) – id: název – co ukazuje\n\n' + '\n'.join('%s: %s – %s%s' % (m['id'], m['nazev'], m['popis'], (' | body X,Y v %: ' + '; '.join('%s %s' % (k, ' a '.join('%d,%d' % tuple(p) for p in v)) for k, v in m.get('body', {}).items())) if m.get('body') else '') for m in POHLEDY),
        # jednoduchý seznam na 1 sadu (ne celý záznam nákupu 7 sad – ten je 3× delší a dražší v každé první otázce po pauze)
        '# NÁKUPNÍ SEZNAM A BALENÍ (na jednu sadu: dřevo, kování, nářadí, barvy, obsah sáčků) – ceny a obchody dětem neříkej\n\n' + open(os.path.join(ROOT, 'NAKUPNI-SEZNAM.md')).read().strip(),
    ]
    out = '\n\n'.join(parts)
    # Sada PLUS dostane tyhle podklady navíc (Worker je přidá jen jí – ostatní sady za ně neplatí)
    plus = '\n\n'.join([
        '# SADA PLUS (jen jedna sada, jde do Anglie, pro pětileté dítě) – jiné strany Než začneš a Díly\n\n' + text('vystup/plus.html'),
        '# SADA PLUS – NÁKUP A ODESLÁNÍ DO ANGLIE\n\n' + section('docs/NAKUP-7-SAD.md', '## G. Sada PLUS', None),
    ])
    dst = os.path.join(ROOT, 'pomocnik-worker', 'src', 'kontext.js')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, 'w') as f:
        f.write('// Vygenerováno tools/pomocnik.py – neupravovat ručně.\nexport const KONTEXT = %s;\nexport const KONTEXT_PLUS = %s;\nexport const POHLEDY = %s;\n' % (json.dumps(out, ensure_ascii=False), json.dumps(plus, ensure_ascii=False), json.dumps([m['id'] for m in POHLEDY])))
    n = len(re.findall(r'### KROK \d+', out))
    print('kontext.js: %d znaků (+ %d jen pro Sadu PLUS), %d kroků' % (len(out), len(plus), n))
    return n


if __name__ == '__main__':
    kontext()
    import kresby   # obrázky kroků = jen kresby vytažené z návodu (tools/kresby.py)
    kresby.main()

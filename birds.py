"""Ptáci pro nauku o ptácích: každý druh má vlastní tvar těla, postoj, ocas a zobák,
poznávací znaky v barvě a velikost podle skutečné délky (kos 25 cm = 100 %).

birdsp(sp, w) – w je šířka obrázku v cqw pro 25cm ptáka; menší druhy se úměrně zmenší
(rel=False vypne zmenšení, např. pro velký obrázek na ptačí přestávce)."""
import math

INK = '#1d2430'
LEN = {'konadra': 14, 'modrinka': 11.5, 'brhlik': 14, 'strakapoud': 23, 'hyl': 16, 'kos': 25, 'zvonek': 15, 'vrabec': 14}


def _ell(cx, cy, rx, ry, rot, fill, sw=1.5, extra=''):
    return '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" transform="rotate(%.1f %.1f %.1f)" fill="%s" stroke="%s" stroke-width="%.1f"%s/>' % (cx, cy, rx, ry, rot, cx, cy, fill, INK, sw, extra)


def _legs(x, y, col='#6b5b4b'):
    return ('<path d="M%.1f %.1f l-1 7 M%.1f %.1f l0 7 M%.1f %.1f h6 M%.1f %.1f h6" stroke="%s" stroke-width="1.6" stroke-linecap="round" fill="none"/>'
            % (x, y, x + 6, y, x - 4, y + 7, x + 3, y + 7, col))


def _bird(sp):
    """SVG obsah (viewBox 0 0 100 70), pták hledí doleva."""
    I = INK
    if sp == 'konadra':      # štíhlá sýkora, černá hlava s bílou tváří, černá „kravata“ na žlutém bříšku
        return (
            '<path d="M60 36 L86 46 L84 51 L58 42 Z" fill="#4E6476" stroke="%s" stroke-width="1.5" stroke-linejoin="round"/>' % I +
            _ell(46, 38, 17, 12, -12, '#F7D117') +
            '<path d="M34 30 Q31 40 37 50 L41 49 Q37 40 39 31 Z" fill="%s"/>' % I +                 # kravata
            '<path d="M38 28 Q52 20 64 32 Q56 44 44 40 Z" fill="#7E9F3B" stroke="%s" stroke-width="1.3"/>' % I +   # olivový hřbet
            '<path d="M44 33 Q57 29 65 38 Q56 45 46 41 Z" fill="#5C7F9E" stroke="%s" stroke-width="1.3"/>' % I +   # modrošedé křídlo
            '<path d="M47 37 L58 39" stroke="#fff" stroke-width="1.6"/>' +                              # bílá páska
            '<circle cx="31" cy="23" r="10" fill="%s" stroke="%s" stroke-width="1.5"/>' % (I, I) +
            '<ellipse cx="32.5" cy="26" rx="6" ry="4.2" fill="#fff"/>' +
            '<ellipse cx="39.3" cy="19.5" rx="1.6" ry="2.4" fill="#fff"/>' +                           # bílá skvrnka v týlu
            '<circle cx="27.5" cy="20.5" r="1.4" fill="#fff"/>' +
            '<path d="M21.5 21.5 L15.5 23 L21.5 24.8 Z" fill="%s"/>' % I + _legs(42, 50))
    if sp == 'modrinka':     # menší a kulatější, modrá čepička, bílý obličej, černý proužek přes oko
        return (
            '<path d="M60 38 L80 45 L78 50 L58 43 Z" fill="#3F7CC0" stroke="%s" stroke-width="1.5" stroke-linejoin="round"/>' % I +
            _ell(47, 40, 14.5, 11.5, -8, '#F7D117') +
            '<path d="M40 31 Q53 24 62 35 Q55 45 45 42 Z" fill="#9DB846" stroke="%s" stroke-width="1.3"/>' % I +
            '<path d="M45 35 Q56 32 63 40 Q55 46 47 43 Z" fill="#3F7CC0" stroke="%s" stroke-width="1.3"/>' % I +
            '<path d="M48 39 L57 40.5" stroke="#fff" stroke-width="1.6"/>' +
            '<clipPath id="mh"><circle cx="35" cy="27" r="9"/></clipPath>'
            '<circle cx="35" cy="27" r="9" fill="#fff"/>' +
            '<rect x="29.5" y="17" width="16" height="6.3" fill="#3F7CC0" clip-path="url(#mh)"/>' +      # modrá čepička, bílé čelo
            '<path d="M26 26.5 L44 25" stroke="%s" stroke-width="2" clip-path="url(#mh)"/>' % I +       # proužek přes oko
            '<path d="M28 33 Q36 37.5 44 31" fill="none" stroke="#1F3F73" stroke-width="2" clip-path="url(#mh)"/>' +   # tmavý obojek
            '<circle cx="35" cy="27" r="9" fill="none" stroke="%s" stroke-width="1.5"/>' % I +
            '<circle cx="31.5" cy="25.6" r="1.2" fill="#fff"/>' +
            '<path d="M26.3 25.5 L21.5 27 L26.3 28.6 Z" fill="%s"/>' % I + _legs(43, 50))
    if sp == 'brhlik':       # vodorovný, krátký ocas, dlouhý rovný zobák, černý pruh přes oko, oranžové bříško
        return (
            '<path d="M66 37 L80 39 L79 44 L65 42 Z" fill="#5F7A93" stroke="%s" stroke-width="1.5" stroke-linejoin="round"/>' % I +
            _ell(50, 39, 19, 11, -2, '#E8A15B') +
            '<path d="M52 45 Q60 47 66 42 Q60 41 54 42 Z" fill="#B5532A"/>' +                             # rezavé boky
            '<path d="M34 31 Q50 24 68 35 Q60 42 46 40 Z" fill="#6F8BA6" stroke="%s" stroke-width="1.3"/>' % I +   # modrošedý hřbet
            '<path d="M48 34 Q60 31 68 38 Q60 43 50 41 Z" fill="#5F7A93" stroke="%s" stroke-width="1.3"/>' % I +
            '<clipPath id="bh"><circle cx="31" cy="31" r="9.5"/></clipPath>'
            '<circle cx="31" cy="31" r="9.5" fill="#fff"/>' +
            '<rect x="20" y="20" width="22" height="9" fill="#6F8BA6" clip-path="url(#bh)"/>' +
            '<path d="M21 30.5 L41 29" stroke="%s" stroke-width="2.4" clip-path="url(#bh)"/>' % I +      # černý pruh přes oko
            '<circle cx="31" cy="31" r="9.5" fill="none" stroke="%s" stroke-width="1.5"/>' % I +
            '<circle cx="27" cy="29.8" r="1.3" fill="#fff"/>' +
            '<path d="M22 29.5 L9 31 L22 32.6 Z" fill="#3a3f47"/>' + _legs(46, 49))
    if sp == 'strakapoud':   # visí na kmeni, ocas opřený, černobílý, bílá ramena, červené podocasí a týl
        return (
            '<rect x="10" y="0" width="16" height="70" rx="3" fill="#8B6A48" stroke="%s" stroke-width="1.5"/>' % I +
            '<path d="M14 10 l4 6 M20 30 l-3 7 M13 48 l5 5" stroke="#6b5139" stroke-width="1.4"/>' +
            '<path d="M36 50 L30 68 L35 68 L42 52 Z" fill="%s" stroke="%s" stroke-width="1.3"/>' % (I, I) +   # tuhý ocas dolů
            _ell(40, 36, 9.5, 17, 8, '#F4F1EA') +
            '<path d="M36 54 Q44 54 46 47 Q40 46 35 49 Z" fill="#D0312D"/>' +                          # červené podocasí
            '<path d="M44 22 Q55 30 51 50 Q44 52 40 46 Q44 34 40 24 Z" fill="%s" stroke="%s" stroke-width="1.3"/>' % (I, I) +   # černý hřbet a křídlo
            '<ellipse cx="47.5" cy="31" rx="3" ry="6.5" fill="#fff"/>' +                               # bílé rameno
            '<path d="M45 41 h3 M46 44.5 h3 M45.5 48 h3" stroke="#fff" stroke-width="1.4" stroke-linecap="round"/>' +
            '<clipPath id="sh"><circle cx="38" cy="16" r="8.5"/></clipPath>'
            '<circle cx="38" cy="16" r="8.5" fill="#fff"/>' +
            '<rect x="28" y="6" width="20" height="5.5" fill="%s" clip-path="url(#sh)"/>' % I +
            '<path d="M43 9 Q48 13 46 18 L42 13 Z" fill="#D0312D" clip-path="url(#sh)"/>' +            # červený týl (sameček)
            '<path d="M30.5 19 Q37 22.5 44 19.5 L46.5 13.5" fill="none" stroke="%s" stroke-width="2.4" stroke-linejoin="round" clip-path="url(#sh)"/>' % I +   # vousek spojený s černým zátylkem
            '<rect x="44" y="13" width="5" height="12" fill="%s" clip-path="url(#sh)"/>' % I +
            '<circle cx="38" cy="16" r="8.5" fill="none" stroke="%s" stroke-width="1.5"/>' % I +
            '<circle cx="34.5" cy="14.5" r="1.3" fill="%s"/>' % I +
            '<path d="M30 14 L19 15.5 L30 17 Z" fill="#3a3f47"/>' +
            '<path d="M32 30 l-5 -2 M32 42 l-5 2" stroke="#6b5b4b" stroke-width="1.8" stroke-linecap="round"/>')   # prsty na kůře
    if sp == 'hyl':          # zavalitý a kulatý, krátký tlustý zobák, černá čepička, červená hruď, šedý hřbet
        return (
            '<path d="M60 38 L80 44 L78 50 L58 44 Z" fill="%s" stroke="%s" stroke-width="1.5" stroke-linejoin="round"/>' % (I, I) +
            '<path d="M58 37 Q62 41 59 45" fill="none" stroke="#fff" stroke-width="2.4"/>' +           # bílý kostřec
            _ell(46, 39, 16.5, 14, -6, '#E0574A') +
            '<path d="M38 28 Q52 22 63 34 Q56 46 45 42 Z" fill="#8C96A3" stroke="%s" stroke-width="1.3"/>' % I +   # šedý hřbet
            '<path d="M45 34 Q57 31 64 40 Q56 47 47 44 Z" fill="%s" stroke="%s" stroke-width="1.3"/>' % (I, I) +   # černé křídlo
            '<path d="M47 37 Q55 35 61 39" fill="none" stroke="#fff" stroke-width="2"/>' +            # bílá páska
            '<clipPath id="hh"><circle cx="32" cy="26" r="9.5"/></clipPath>'
            '<circle cx="32" cy="26" r="9.5" fill="#E0574A"/>' +
            '<rect x="21" y="15" width="22" height="9.8" fill="%s" clip-path="url(#hh)"/>' % I +        # černá čepička až k oku
            '<circle cx="23.5" cy="27" r="3.6" fill="%s" clip-path="url(#hh)"/>' % I +                   # černá brada u zobáku
            '<circle cx="32" cy="26" r="9.5" fill="none" stroke="%s" stroke-width="1.5"/>' % I +
            '<circle cx="28" cy="23.5" r="1.5" fill="#fff"/>' +
            '<path d="M23.5 23 Q18 25.5 23.5 29 Z" fill="%s"/>' % I + _legs(42, 52))
    if sp == 'kos':          # velký a štíhlý, dlouhý ocas, celý černý, žlutý zobák a kroužek kolem oka
        return (
            '<path d="M62 34 L94 44 L92 50 L60 41 Z" fill="%s" stroke="%s" stroke-width="1.5" stroke-linejoin="round"/>' % (I, I) +
            _ell(46, 37, 20, 12, -14, '#262b33') +
            '<path d="M40 30 Q56 24 66 34 Q58 44 46 40 Z" fill="#30363f" stroke="%s" stroke-width="1.3"/>' % I +
            '<circle cx="27" cy="21" r="9.5" fill="%s" stroke="%s" stroke-width="1.5"/>' % (I, I) +
            '<circle cx="24" cy="19" r="2.3" fill="#F2A516"/><circle cx="24" cy="19" r="1.2" fill="%s"/>' % I +
            '<path d="M18.5 19 L8.5 21 L18.5 23.5 Z" fill="#F2A516"/>' + _legs(42, 48))
    if sp == 'vrabec':       # vrabec polní: hnědá čepička, bílá tvář s černou skvrnou, malá černá brada, pruhovaný hnědý hřbet
        return (
            '<path d="M60 37 L80 44 L78 49 L58 43 Z" fill="#7A5A3C" stroke="%s" stroke-width="1.5" stroke-linejoin="round"/>' % I +
            _ell(46, 39, 16, 12, -10, '#D9D2C3') +
            '<path d="M38 28 Q52 21 64 33 Q56 45 44 41 Z" fill="#9C6B3E" stroke="%s" stroke-width="1.3"/>' % I +   # hnědý hřbet
            '<path d="M44 29 l5 3 M50 27 l5 4 M56 30 l4 4" stroke="#2b2118" stroke-width="1.5" stroke-linecap="round"/>' +   # tmavé pruhy
            '<path d="M44 33 Q57 30 65 39 Q56 45 46 42 Z" fill="#7A5A3C" stroke="%s" stroke-width="1.3"/>' % I +
            '<path d="M47 36 L59 37.5 M49 39 L60 40.5" stroke="#fff" stroke-width="1.4"/>' +           # dvě bílé pásky
            '<clipPath id="vh"><circle cx="32" cy="26" r="9.5"/></clipPath>'
            '<circle cx="32" cy="26" r="9.5" fill="#fff"/>' +
            '<rect x="21" y="15" width="23" height="7.5" fill="#8B4A23" clip-path="url(#vh)"/>' +      # kaštanová čepička
            '<path d="M38 22 Q43 24 41.5 30 L36 27 Z" fill="#8B4A23" clip-path="url(#vh)"/>' +
            '<circle cx="34.5" cy="28" r="2.4" fill="%s"/>' % I +                                       # černá skvrna na tváři
            '<ellipse cx="26.5" cy="31.5" rx="3.6" ry="2.6" fill="%s" clip-path="url(#vh)"/>' % I +   # malá černá brada
            '<circle cx="32" cy="26" r="9.5" fill="none" stroke="%s" stroke-width="1.5"/>' % I +
            '<circle cx="27.5" cy="23.5" r="1.4" fill="%s"/>' % I +
            '<path d="M23.2 22.5 Q17 25 23.2 28.2 Z" fill="%s"/>' % I + _legs(42, 50))
    if sp == 'zvonek':       # zavalitá pěnkava, rozeklaný ocas se žlutými boky, silný světlý zobák, žluté na křídle
        return (
            '<path d="M60 37 L84 41 L79 45 L84 49 L58 44 Z" fill="#5E7F2E" stroke="%s" stroke-width="1.5" stroke-linejoin="round"/>' % I +
            '<path d="M63 39 L76 41.5 M63 43 L76 46.5" stroke="#F7D117" stroke-width="2"/>' +          # žluté boky ocasu
            _ell(46, 39, 16.5, 12.5, -8, '#B5C24A') +
            '<path d="M38 29 Q52 22 63 34 Q56 45 45 41 Z" fill="#6F8F35" stroke="%s" stroke-width="1.3"/>' % I +
            '<path d="M45 34 Q57 31 64 40 Q56 46 47 43 Z" fill="#4F6E28" stroke="%s" stroke-width="1.3"/>' % I +
            '<path d="M46 37 L60 39" stroke="#F7D117" stroke-width="2.6"/>' +                         # žlutý pruh na křídle
            '<circle cx="32" cy="27" r="9.5" fill="#7C9A3A" stroke="%s" stroke-width="1.5"/>' % I +
            '<ellipse cx="33.5" cy="28.5" rx="4.6" ry="3.4" fill="#A4AD9A"/>' +                         # šedavá tvář
            '<circle cx="28" cy="25" r="1.4" fill="%s"/>' % I +
            '<path d="M23.5 23.5 Q16 26.5 23.5 30.5 Z" fill="#E8B4A0" stroke="%s" stroke-width="0.8"/>' % I + _legs(42, 51))
    raise KeyError(sp)


def birdsp(sp, w=5.0, rel=True):
    k = (LEN[sp] / 25.0) if rel else 1.0
    return ('<svg class="ico" viewBox="4 0 94 70" style="width:%.2fcqw" xmlns="http://www.w3.org/2000/svg">%s</svg>'
            % (w * k, _bird(sp).replace('id="', 'id="%s_' % sp).replace('url(#', 'url(#%s_' % sp)))


FOOT = {'konadra': 57, 'modrinka': 57, 'brhlik': 56, 'hyl': 59, 'kos': 55, 'zvonek': 58, 'vrabec': 57}


def birdscene(sp, w=34.0):
    """Velký pták na zimní větvi (strakapoud na kmeni) pro ptačí přestávku."""
    inner = _bird(sp).replace('id="', 'id="L%s_' % sp).replace('url(#', 'url(#L%s_' % sp)
    if sp == 'strakapoud':
        return '<svg viewBox="4 -2 94 74" style="width:%.2fcqw" xmlns="http://www.w3.org/2000/svg">%s</svg>' % (w * 0.82, inner)
    y = FOOT[sp] + 1.2
    branch = ('<path d="M-6 %.1f Q30 %.1f 70 %.1f T112 %.1f" stroke="#7A5A3C" stroke-width="4.2" stroke-linecap="round" fill="none"/>'
              '<path d="M84 %.1f Q90 %.1f 97 %.1f" stroke="#7A5A3C" stroke-width="2.2" stroke-linecap="round" fill="none"/>'
              '<path d="M8 %.1f Q4 %.1f 1 %.1f" stroke="#7A5A3C" stroke-width="2" stroke-linecap="round" fill="none"/>'
              '<circle cx="97.5" cy="%.1f" r="1.4" fill="#5c4330"/>'
              % (y + 1, y - 2.5, y + 0.5, y + 3, y + 1.2, y - 6, y - 10, y + 0.5, y + 6, y + 9, y - 10.3))
    return '<svg viewBox="-8 -2 122 76" style="width:%.2fcqw" xmlns="http://www.w3.org/2000/svg">%s%s</svg>' % (w, branch, inner)

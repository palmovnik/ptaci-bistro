"""Ptáci pro nauku o ptácích: každý druh má vlastní tvar těla, postoj, ocas a zobák,
poznávací znaky v barvě a velikost podle skutečné délky (kos 25 cm = 100 %).

birdsp(sp, w) – w je šířka obrázku v cqw pro 25cm ptáka; menší druhy se úměrně zmenší
(rel=False vypne zmenšení, např. pro velký obrázek na ptačí přestávce)."""
import base64, json, math, os

INK = '#1d2430'
LEN = {'konadra': 14, 'modrinka': 11.5, 'brhlik': 14, 'strakapoud': 23, 'hyl': 16, 'kos': 25, 'zvonek': 15, 'vrabec': 14}


def _ell(cx, cy, rx, ry, rot, fill, sw=1.5, extra=''):
    return '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" transform="rotate(%.1f %.1f %.1f)" fill="%s" stroke="%s" stroke-width="%.1f"%s/>' % (cx, cy, rx, ry, rot, cx, cy, fill, INK, sw, extra)


def _legs(x, y, col='#4a3c30'):
    """Nohy začínají uvnitř těla (kreslí se PŘED tělem, takže horní konec schová tělo), prsty sedí na větvi v y + 7."""
    f = y + 7
    return ('<path d="M%.1f %.1f L%.1f %.1f M%.1f %.1f L%.1f %.1f" stroke="%s" stroke-width="1.7" stroke-linecap="round" fill="none"/>'
            '<path d="M%.1f %.1f q-1.6 -0.9 -3 0.2 M%.1f %.1f q0.9 -0.6 1.8 0.2 M%.1f %.1f q-1.6 -0.9 -3 0.2 M%.1f %.1f q0.9 -0.6 1.8 0.2" stroke="%s" stroke-width="1.4" stroke-linecap="round" fill="none"/>'
            % (x + 0.5, y - 4, x - 0.5, f, x + 6, y - 4, x + 6, f, col,
               x - 0.5, f, x - 0.5, f, x + 6, f, x + 6, f, col))


def _part(kind, geo, fill, cid, inner='', sw=1.4):
    """Díl ptáka: výplň, uvnitř oříznuté znaky (jen v obrysu dílu), nakonec obrys navrch – nic nepřetéká."""
    if kind == 'ell':
        cx, cy, rx, ry, rot = geo
        shape = '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" transform="rotate(%.1f %.1f %.1f)"' % (cx, cy, rx, ry, rot, cx, cy)
    elif kind == 'circ':
        cx, cy, r = geo
        shape = '<circle cx="%.1f" cy="%.1f" r="%.1f"' % (cx, cy, r)
    else:
        shape = '<path d="%s"' % geo
    return ('<clipPath id="%s">%s/></clipPath>' % (cid, shape) + shape + ' fill="%s"/>' % fill +
            ('<g clip-path="url(#%s)">%s</g>' % (cid, inner) if inner else '') +
            shape + ' fill="none" stroke="%s" stroke-width="%.1f" stroke-linejoin="round"/>' % (INK, sw))


def _tail(d, fill, inner='', cid=None):
    if inner:
        return _part('path', d, fill, cid, inner)
    return '<path d="%s" fill="%s" stroke="%s" stroke-width="1.4" stroke-linejoin="round"/>' % (d, fill, INK)


def _eye(x, y, r=1.5, ring=False):
    """Oko: tmavá zornice s bílým odleskem; na černé hlavě (ring) bílý kroužek, ať je oko vidět."""
    if ring:
        return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y, r, x, y, r * 0.55, INK)
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff"/>' % (x, y, r, INK, x - r * 0.35, y - r * 0.35, r * 0.38)


def _bar(x1, y1, x2, y2, col='#fff', w=1.8):
    return '<path d="M%.1f %.1f L%.1f %.1f" stroke="%s" stroke-width="%.1f" stroke-linecap="round"/>' % (x1, y1, x2, y2, col, w)


WING = 'M43 34 Q56 28.5 66 38.5 Q57 45.5 46 42.5 Q42.5 39 43 34 Z'


def _bird(sp):
    """SVG obsah (viewBox 0 0 100 70), pták hledí doleva. Pořadí: nohy, ocas, tělo (+ znaky oříznuté obrysem),
    křídlo (+ pásky oříznuté), zobák, hlava (+ znaky oříznuté), oko."""
    I = INK
    if sp == 'konadra':      # černá hlava s bílou tváří, olivový hřbet, černá „kravata“ na žlutém bříšku
        return (_legs(42, 50) +
                _tail('M58 40 L86 47 L84 52 L57 45.5 Z', '#4E6476') +
                _part('ell', (46, 39, 17, 12, -12), '#F7D117', 'b',
                      '<ellipse cx="52" cy="27.5" rx="22" ry="9" transform="rotate(-12 52 27.5)" fill="#7E9F3B"/>'
                      '<path d="M31.5 24 Q29.5 39 36.5 53 L42.5 53 Q36.5 39 40.5 24 Z" fill="%s"/>' % I) +
                _part('path', WING, '#5C7F9E', 'w', _bar(47, 37.2, 59, 39)) +
                '<path d="M23.5 21.2 L15.5 23.1 L23.5 25.2 Z" fill="%s"/>' % I +
                _part('circ', (31, 23, 10), I, 'h',
                      '<ellipse cx="32.5" cy="26.5" rx="6.2" ry="4.3" fill="#fff"/>'
                      '<ellipse cx="37.8" cy="18.6" rx="1.6" ry="2.3" fill="#fff"/>') +
                _eye(27.3, 20.6, 1.5, ring=True))
    if sp == 'modrinka':     # menší a kulatější, modrá čepička, bílý obličej, černý proužek přes oko, tmavý obojek
        return (_legs(43, 50) +
                _tail('M58 41 L80 45.5 L78.5 50.5 L57 46 Z', '#3F7CC0') +
                _part('ell', (47, 40, 14.5, 11.5, -8), '#F7D117', 'b',
                      '<ellipse cx="51" cy="30" rx="18" ry="8.5" transform="rotate(-8 51 30)" fill="#9DB846"/>') +
                _part('path', 'M44 35 Q56 29.5 64 39.5 Q56 45.5 47.5 43 Q44 39.5 44 35 Z', '#3F7CC0', 'w', _bar(48, 38.4, 57, 40)) +
                '<path d="M27.2 25.6 L21.8 27.3 L27.2 29 Z" fill="%s"/>' % I +
                _part('circ', (35, 27, 9), '#fff', 'h',
                      '<path d="M25 16 H46 V21.4 Q35 19.4 25 21.4 Z" fill="#3F7CC0"/>'
                      + _bar(25.5, 27.3, 44.5, 25.4, I, 2) +
                      '<path d="M27.5 33 Q35.5 38 43.5 31.5" fill="none" stroke="#1F3F73" stroke-width="2.2"/>') +
                _eye(31.3, 26.4, 1.5, ring=True))
    if sp == 'brhlik':       # vodorovný, krátký ocas, dlouhý rovný zobák, černý pruh přes oko, oranžové bříško
        return (_legs(46, 49) +
                _tail('M65 37 L80 39 L79 44 L64 42 Z', '#5F7A93') +
                _part('ell', (50, 39, 19, 11, -2), '#E8A15B', 'b',
                      '<ellipse cx="51" cy="30.5" rx="23" ry="8.2" transform="rotate(-2 51 30.5)" fill="#6F8BA6"/>'
                      '<ellipse cx="61" cy="46.5" rx="8" ry="3.4" transform="rotate(-12 61 46.5)" fill="#B5532A"/>') +
                _part('path', 'M47 34 Q60 29.5 68 37.5 Q60 43.5 50.5 41.5 Q46.5 38.5 47 34 Z', '#5F7A93', 'w') +
                '<path d="M23.5 29.6 L9 31.1 L23.5 32.7 Z" fill="#3a3f47"/>' +
                _part('circ', (31, 31, 9.5), '#fff', 'h',
                      '<rect x="20" y="20" width="22" height="8.6" fill="#6F8BA6"/>' + _bar(20, 30.6, 42, 29, I, 2.4)) +
                _eye(27, 29.9, 1.5, ring=True))
    if sp == 'strakapoud':   # na kmeni, ocas opřený, černobílý, bílá ramena, červené podocasí a týl (sameček)
        return ('<rect x="10" y="0" width="16" height="70" rx="3" fill="#8B6A48" stroke="%s" stroke-width="1.4"/>' % I +
                '<path d="M14 10 l4 6 M20 30 l-3 7 M13 48 l5 5" stroke="#6b5139" stroke-width="1.4" stroke-linecap="round"/>' +
                '<path d="M32.5 30 L27 28.2 M32.5 42 L27 43.8" stroke="#4a3c30" stroke-width="1.8" stroke-linecap="round"/>' +   # prsty na kůře
                _tail('M37 49 L30.5 68 L35.5 68 L43 51 Z', I) +
                _part('ell', (40, 36, 9.5, 17, 8), '#F4F1EA', 'b',
                      '<ellipse cx="40.5" cy="53" rx="7" ry="4.5" fill="#D0312D"/>') +
                _part('path', 'M41.5 19.5 Q56 29 51.5 50 Q44 52.5 40.5 46 Q44.5 34 38.5 23 Z', I, 'w',
                      '<ellipse cx="47.6" cy="31" rx="2.6" ry="6" fill="#fff"/>'
                      + _bar(45.3, 41, 48.3, 41, '#fff', 1.4) + _bar(45.6, 44.5, 48.6, 44.5, '#fff', 1.4) + _bar(45.2, 48, 48, 48, '#fff', 1.4)) +
                '<path d="M30.4 14.1 L19 15.6 L30.4 17.1 Z" fill="#3a3f47"/>' +
                _part('circ', (38, 16, 8.5), '#fff', 'h',
                      '<rect x="28" y="6" width="20" height="5.6" fill="%s"/>' % I +
                      '<rect x="44.2" y="13" width="6" height="13" fill="%s"/>' % I +
                      '<path d="M30.3 19.4 Q37 23 44.6 19.6 L46.4 13.6" fill="none" stroke="%s" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>' % I +
                      '<circle cx="44.6" cy="12" r="2.7" fill="#D0312D"/>') +
                _eye(34.5, 14.6, 1.3))
    if sp == 'hyl':          # zavalitý, krátký tlustý zobák, černá čepička, červená hruď, šedý hřbet
        return (_legs(42, 52) +
                _tail('M58 39 L80 44 L78 50 L57 45 Z', I) +
                _part('ell', (46, 39, 16.5, 14, -6), '#E0574A', 'b',
                      '<ellipse cx="51" cy="28" rx="19" ry="9.5" transform="rotate(-6 51 28)" fill="#8C96A3"/>') +
                _part('path', 'M44 35 Q57 30 64.5 40 Q56 47 47.5 44.5 Q43.5 40 44 35 Z', I, 'w',
                      '<path d="M47 38.6 Q55 35.8 62 39.8" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>') +
                '<path d="M24.8 23.4 L18.6 26.2 L24.8 29.1 Z" fill="%s"/>' % I +
                _part('circ', (32, 26, 9.5), '#E0574A', 'h',
                      '<rect x="21" y="15" width="22" height="9.6" fill="%s"/>' % I +
                      '<circle cx="23.5" cy="26.8" r="3.4" fill="%s"/>' % I) +
                _eye(28, 23.3, 1.5, ring=True))
    if sp == 'kos':          # velký a štíhlý, dlouhý ocas, celý černý, žlutý zobák a kroužek kolem oka
        return (_legs(42, 48) +
                _tail('M60 34.5 L93 44 L91 50 L58.5 41 Z', I) +
                _part('ell', (46, 37, 20, 12, -14), '#262b33', 'b') +
                _part('path', 'M41 31 Q56 24.5 67 34.5 Q58 43.5 46 40.5 Q40.5 36 41 31 Z', '#353c47', 'w') +
                '<path d="M19.5 19.1 L8.5 21.1 L19.5 23.5 Z" fill="#F2A516"/>' +
                _part('circ', (27, 21, 9.5), I, 'h') +
                '<circle cx="24" cy="19" r="2.3" fill="#F2A516"/><circle cx="24" cy="19" r="1.2" fill="%s"/>' % I)
    if sp == 'vrabec':       # vrabec polní: kaštanová čepička, bílá tvář s černou skvrnou, malá černá brada, pruhovaný hřbet
        return (_legs(42, 50) +
                _tail('M58 38 L80 43.5 L78 48.5 L57 43.5 Z', '#7A5A3C') +
                _part('ell', (46, 39, 16, 12, -10), '#D9D2C3', 'b',
                      '<ellipse cx="50" cy="29" rx="19" ry="9.5" transform="rotate(-10 50 29)" fill="#9C6B3E"/>'
                      '<path d="M41 28.5 l5 3 M47.5 26.5 l5 3.5 M54 28 l4.5 3.5" stroke="#2b2118" stroke-width="1.5" stroke-linecap="round"/>') +
                _part('path', 'M44 34 Q57 29.5 65 39 Q56 45 46.5 42.5 Q43.5 38.5 44 34 Z', '#7A5A3C', 'w',
                      _bar(47.5, 37, 59, 38.4) + _bar(49, 40, 60, 41.3)) +
                '<path d="M24.6 22.6 L18.2 25.4 L24.6 28.3 Z" fill="%s"/>' % I +
                _part('circ', (32, 26, 9.5), '#fff', 'h',
                      '<rect x="21" y="15" width="23" height="7.4" fill="#8B4A23"/>'
                      '<path d="M38 22 Q43.5 24 42 31 L36.5 27.5 Z" fill="#8B4A23"/>'
                      '<circle cx="34.8" cy="28.2" r="2.3" fill="%s"/>' % I +
                      '<ellipse cx="26" cy="32" rx="3.8" ry="2.8" fill="%s"/>' % I) +
                _eye(27.6, 23.6, 1.4))
    if sp == 'zvonek':       # zavalitá pěnkava, rozeklaný ocas se žlutými boky, silný světlý zobák, žluté na křídle
        return (_legs(42, 51) +
                _tail('M58 37.5 L84 41 L79 45 L84 49 L57 44 Z', '#5E7F2E',
                      _bar(62, 39.6, 76, 41.6, '#F7D117', 2.2) + _bar(62, 43.2, 76, 46.6, '#F7D117', 2.2), 't') +
                _part('ell', (46, 39, 16.5, 12.5, -8), '#B5C24A', 'b',
                      '<ellipse cx="50" cy="29.5" rx="19" ry="9" transform="rotate(-8 50 29.5)" fill="#6F8F35"/>') +
                _part('path', 'M44 34.5 Q57 29.5 64.5 40 Q56 46 47.5 43.5 Q43.5 39.5 44 34.5 Z', '#4F6E28', 'w',
                      _bar(46.5, 37.6, 60, 39.6, '#F7D117', 2.6)) +
                '<path d="M24.8 24 L17.4 27 L24.8 30.4 Z" fill="#E8B4A0" stroke="%s" stroke-width="0.8" stroke-linejoin="round"/>' % I +
                _part('circ', (32, 27, 9.5), '#7C9A3A', 'h',
                      '<ellipse cx="34" cy="29.5" rx="4.8" ry="3.4" fill="#A4AD9A"/>') +
                _eye(28, 25, 1.4))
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
              % (y + 1, y - 2.5, y + 0.5, y + 3, y + 1.2, y - 6, y - 10, y + 0.5, y + 6, y + 9))
    return '<svg viewBox="-8 -2 122 76" style="width:%.2fcqw" xmlns="http://www.w3.org/2000/svg">%s%s</svg>' % (w, branch, inner)


# ------------------------------------------------------------------ kresby od Gemini (ptaci/*.png → ptaci/web/, tools/ptaci_priprav.py)
_WEB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ptaci', 'web')
try:
    META = json.load(open(os.path.join(_WEB, 'meta.json')))
except OSError:
    META = {}
BIRD_CSS = '.bi{display:inline-block;vertical-align:bottom;background:center bottom/contain no-repeat;flex:none}' + ''.join(
    '.bi-%s-%s{background-image:url(data:image/webp;base64,%s)}' % (sp, k, base64.b64encode(open(os.path.join(_WEB, '%s-%s.webp' % (sp, k)), 'rb').read()).decode())
    for sp in META for k in ('sm', 'md', 'lg') if os.path.exists(os.path.join(_WEB, '%s-%s.webp' % (sp, k))))


def bimg(sp, w, flip=False):
    """Kresba ptáka jako blok šířky w cqw (velikost souboru podle šířky)."""
    k = 'sm' if w <= 4 else ('md' if w <= 14 else 'lg')
    W, H = META[sp]
    return '<span class="bi bi-%s-%s" style="width:%.2fcqw;aspect-ratio:%d/%d%s"></span>' % (
        sp, k, w, W, H, ';transform:scaleX(-1)' if flip else '')


_svg_birdsp, _svg_birdscene = birdsp, birdscene
IMGK = 0.9   # obrázek obsahuje i ocas a větvičku – mírně menší, aby pták vyšel stejně velký jako dřív


def birdsp(sp, w=5.0, rel=True):
    if sp not in META:
        return _svg_birdsp(sp, w, rel)
    k = (LEN[sp] / 25.0) if rel else 1.0
    return bimg(sp, w * k * IMGK * (0.62 if sp == 'strakapoud' else 1.0))   # strakapoud je na výšku i s kmenem


def birdscene(sp, w=34.0):
    if sp not in META:
        return _svg_birdscene(sp, w)
    return bimg(sp, w * (0.55 if sp == 'strakapoud' else 0.85))

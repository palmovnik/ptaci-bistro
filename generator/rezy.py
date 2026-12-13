# Nářezový plán pro pilu (pro tchána) → rezy.html → Ptaci-bistro-rezy.pdf (A4 na šířku, 1 list)
# Rozměry bere z model.py, aby seděly s návodem. Prořez 3 mm.
import os
from model import E_W, F_W

K = 3                      # prořez pily, mm
L, W = 1200, 300           # spárovka
A, D_L, D_W, ODR, N_ODR = 220, 205, 130, 75, 5
seq = [('A', A, 'dno'), ('E', E_W, 'střecha'), ('F', F_W, 'víko'), ('D', D_L, 'pás na 2 štíty D')]
used = sum(s[1] for s in seq) + len(seq) * K + N_ODR * ODR + (N_ODR - 1) * K
assert used <= L, used
rest = L - used
assert 2 * D_W + K <= W
pas = W - 2 * D_W - 2 * K

# hranolek 2000 na 4 díly, kulatina ø20 1000 na 2, kulatina ø8 1000 na 14 × 60
hr = (2000 - 3 * K) // 4
ku = (1000 - K) // 2
assert hr >= 2 * 240 + 2 * K and ku >= 30 * 10 + 30 * 2
kol_used = 14 * 60 + 13 * K
assert kol_used <= 1000

S = 0.64                   # mm → px v SVG
X0, Y0 = 6, 30
def r(x, y, w, h, fill, lab='', sub='', big=True):
    o = '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#222" stroke-width="1.2"/>' % (X0 + x * S, Y0 + y * S, w * S, h * S, fill)
    cx, cy = X0 + (x + w / 2) * S, Y0 + (y + h / 2) * S
    if lab: o += '<text x="%.1f" y="%.1f" text-anchor="middle" font-size="%d" font-weight="800">%s</text>' % (cx, cy + (-4 if sub else 8), 30 if big else 18, lab)
    if sub: o += '<text x="%.1f" y="%.1f" text-anchor="middle" font-size="15">%s</text>' % (cx, cy + 22, sub)
    return o

def dim(x1, x2, y, t):
    a, b = X0 + x1 * S, X0 + x2 * S
    yy = Y0 + y * S
    return ('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222" stroke-width="1"/>' % (a, yy, b, yy) +
            '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222"/><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222"/>' % (a, yy - 6, a, yy + 6, b, yy - 6, b, yy + 6) +
            '<text x="%.1f" y="%.1f" text-anchor="middle" font-size="17" font-weight="700">%s</text>' % ((a + b) / 2, yy + (22 if y > 0 else -10), t))

svg = []
x = 0
cuts = []
for ltr, w, nm in seq:
    if ltr == 'D':
        svg.append(r(x, 0, w, D_W, '#f6c9b8', 'D', '%d × %d' % (D_W, D_L)))
        svg.append(r(x, D_W + K, w, D_W, '#f6c9b8', 'D', '%d × %d' % (D_W, D_L)))
        svg.append(r(x, 2 * D_W + 2 * K, w, pas, '#ddd'))
    else:
        svg.append(r(x, 0, w, W, '#bfe5d6', ltr, nm))
    svg.append(dim(x, x + w, W + 22, '%d' % w))
    x += w + K
    cuts.append(x)
for i in range(N_ODR):
    svg.append(r(x, 0, ODR, W, '#e4e4e4', 'o', '', big=False))
    x += ODR + (K if i < N_ODR - 1 else 0)
svg.append(dim(cuts[-1], x, W + 22, '5 × %d' % ODR))
svg.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#999" stroke-dasharray="4 3"/>' % (X0 + x * S, Y0, (L - x) * S, W * S))
svg.append(dim(0, L, -8, 'spárovka 1200 × 300 × 18 mm'))
SVG_W, SVG_H = X0 * 2 + L * S, Y0 + (W + 52) * S + 22

def bar(total, parts, lab, fill, note):
    s, pos, out = 600 / total, 0, ''
    for i, p in enumerate(parts):
        out += '<rect x="%.1f" y="8" width="%.1f" height="26" fill="%s" stroke="#222" stroke-width="1"/>' % (pos * s, p * s, fill)
        pos += p + K
    return ('<div class="bar"><b>%s</b><svg width="604" height="42" style="flex:none">%s</svg><span>%s</span></div>' % (lab, out, note))

html = '''<!doctype html><html lang="cs"><head><meta charset="utf-8"><title>Ptačí bistro – řezy</title>
<style>
@page { size: A4 landscape; margin: 9mm 11mm; }
body { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; color: #111; margin: 0; }
h1 { font-size: 24px; margin: 0 0 2px; } .sub { font-size: 15px; margin: 0 0 6px; }
.sub b { background: #ffe08a; padding: 0 5px; }
.wrap { display: block; } .wrap ol { columns: 2; column-gap: 28px; }
ol { font-size: 15.5px; line-height: 1.35; margin: 4px 0 0; padding-left: 22px; }
ol li { margin-bottom: 3px; }
h2 { font-size: 18px; margin: 6px 0 2px; }
.bar { display: flex; align-items: center; gap: 10px; font-size: 14.5px; margin: 2px 0; }
.bar b { width: 210px; flex: none; } .bar span { font-size: 13.5px; }
.note { font-size: 13.5px; margin-top: 6px; }
</style></head><body>
<h1>Ptačí bistro – řezy na pile</h1>
<p class="sub"><b>Všechno 7×</b> (7 spárovek, 4 hranolky, 4 kulatiny ø20, 1 kulatina ø8). Rozměry v mm, prořez počítám 3 mm. Řezat jen <b>napříč</b> – jediný podélný řez je pás D.</p>
<div class="wrap">
<svg width="%d" height="%d" font-family="-apple-system, Helvetica, Arial, sans-serif">%s</svg>
<div><b style="font-size:16px">Pořadí řezů na 1 spárovce</b><ol>
<li>Odměř a uřízni <b>A 220</b> (dno).</li>
<li>Od nového konce <b>E %d</b> (střecha).</li>
<li><b>F %d</b> (víko).</li>
<li><b>Pás 205</b> – a ten podélně na <b>2× D 130 × 205</b> (štíty). Úzký zbytek nech, je to podložka.</li>
<li>Ze zbytku (asi %d mm) <b>5 odřezků po 75</b> (<b>o</b> na obrázku). Jsou potřeba – podložky při vrtání a natírání, jeden dlouhý (300) i v kroku 52. Nevyhazuj je.</li>
<li>Díly z jedné spárovky dej k sobě. <b>Nic na ně nepiš</b> – písmena si děti napíšou samy podle návodu.</li>
</ol>
<p class="note">Měř vždy od čerstvého řezu. Díly A, E, F, D musí mít přesně svůj rozměr (±1 mm), odřezky jsou jen podložky.</p></div>
</div>
<h2>Hranolky a kulatiny</h2>
%s%s%s
<p class="note">Lišty, kotoučky a štíty do špičky si děti řežou samy podle návodu – tady se neřežou.</p>
</body></html>''' % (SVG_W, SVG_H, ''.join(svg), E_W, F_W, L - cuts[-1],
       bar(2000, [hr] * 4, 'Hranolek 20 × 20 × 2000', '#e8d3a8', '<b>na čtvrtiny ≈ %d</b> · 4 hranolky → 16 kusů: 2 do každé sady, 2 zbydou' % hr),
       bar(1000, [ku] * 2, 'Kulatina ø20 × 1000', '#e8d3a8', '<b>napůl ≈ %d</b> · 4 kulatiny → 8 kusů: 1 do každé sady, 1 zbyde' % ku),
       bar(1000, [60] * 14, 'Kulatina ø8 × 1000', '#e8d3a8', '<b>14 kolíčků po 60</b> · 2 do každé sady'))
open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vystup', 'rezy.html'), 'w').write(html)
print('rezy.html', 'spárovka využito %d mm, zbytek %d mm' % (used, rest))

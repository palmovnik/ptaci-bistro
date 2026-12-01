import math, os
from model import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ptaci-bistro.html')
F = 'Rubik, system-ui, sans-serif'
RED, BLUE, INKC = '#C8102E', '#0B5CAD', '#1d2430'

# ------------------------------------------------------------------ 2D helpers
class D2:
    """2D drawing in mm, y dolů. k = jednotek na 1 cqw."""
    def __init__(self, x0, y0, w, h, disp_w):
        self.x0, self.y0, self.w, self.h, self.disp = x0, y0, w, h, disp_w
        self.k = w / disp_w
        self.e = []

    def add(self, s): self.e.append(s)

    def rect(self, x, y, w, h, fill='#F4D7A6', stroke=INKC, sw=0.15, rx=0, dash=None, op=1):
        self.add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%.2f" fill="%s" fill-opacity="%.2f" stroke="%s" stroke-width="%.3f"%s/>'
                 % (x, y, w, h, rx, fill, op, stroke, sw * self.k, (' stroke-dasharray="%.2f %.2f"' % (0.6 * self.k, 0.4 * self.k)) if dash else ''))

    def poly(self, pts, fill='#F4D7A6', stroke=INKC, sw=0.15, dash=False, op=1):
        self.add('<path d="M%sZ" fill="%s" fill-opacity="%.2f" stroke="%s" stroke-width="%.3f" stroke-linejoin="round"%s/>'
                 % (' L'.join('%.2f %.2f' % p for p in pts), fill, op, stroke, sw * self.k,
                    (' stroke-dasharray="%.2f %.2f"' % (0.6 * self.k, 0.4 * self.k)) if dash else ''))

    def line(self, x1, y1, x2, y2, col=INKC, sw=0.12, dash=None, cap='round'):
        da = ''
        if dash: da = ' stroke-dasharray="%.2f %.2f"' % (dash[0] * self.k, dash[1] * self.k)
        self.add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.3f" stroke-linecap="%s"%s/>' % (x1, y1, x2, y2, col, sw * self.k, cap, da))

    def text(self, x, y, s, size=1.4, col=INKC, w=700, anchor='middle', halo=True, rot=0):
        tr = ' transform="rotate(%.1f %.2f %.2f)"' % (rot, x, y) if rot else ''
        halo_s = ' paint-order="stroke" stroke="#fff" stroke-width="%.2f"' % (0.4 * self.k) if halo else ''
        self.add('<text x="%.2f" y="%.2f" font-size="%.2f" font-family="%s" font-weight="%s" fill="%s" text-anchor="%s" dominant-baseline="central"%s%s>%s</text>'
                 % (x, y, size * self.k, F, w, col, anchor, halo_s, tr, s))

    def circle(self, x, y, r, fill=RED, stroke='#fff', sw=0.1):
        self.add('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s" stroke="%s" stroke-width="%.3f"/>' % (x, y, r, fill, stroke, sw * self.k))

    def hole(self, x, y):
        k = self.k
        self.add('<g><circle cx="%.2f" cy="%.2f" r="%.2f" fill="#fff" stroke="%s" stroke-width="%.3f"/>'
                 '<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.3f"/>'
                 '<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.3f"/></g>'
                 % (x, y, 0.55 * k, RED, 0.16 * k, x - 0.85 * k, y, x + 0.85 * k, y, RED, 0.1 * k, x, y - 0.85 * k, x, y + 0.85 * k, RED, 0.1 * k))

    def badge(self, x, y, n, col=RED):
        k = self.k
        self.circle(x, y, 1.05 * k, col, '#fff', 0.15)
        self.text(x, y + 0.05 * k, str(n), 1.2, '#fff', 800, halo=False)

    def dim(self, x1, y1, x2, y2, label, off=0, col=BLUE, size=1.25, tside=1):
        """kótovací čára; off = posun kolmo (mm)."""
        k = self.k
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        a = (x1 + nx * off, y1 + ny * off); b = (x2 + nx * off, y2 + ny * off)
        if off:
            self.line(x1, y1, a[0] + nx * 0.4 * k * (1 if off > 0 else -1), a[1] + ny * 0.4 * k * (1 if off > 0 else -1), col, 0.06)
            self.line(x2, y2, b[0] + nx * 0.4 * k * (1 if off > 0 else -1), b[1] + ny * 0.4 * k * (1 if off > 0 else -1), col, 0.06)
        self.line(a[0], a[1], b[0], b[1], col, 0.1)
        for p, s in ((a, 1), (b, -1)):
            hx, hy = ux * s, uy * s
            t = 0.55 * k
            self.poly([p, (p[0] + hx * t + nx * t * 0.4, p[1] + hy * t + ny * t * 0.4), (p[0] + hx * t - nx * t * 0.4, p[1] + hy * t - ny * t * 0.4)], col, col, 0.02)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        rot = math.degrees(math.atan2(dy, dx))
        if rot > 90 or rot < -90: rot += 180
        if abs(dx) < 1e-6:   # svislá kóta: text vodorovně, ať se čte normálně
            self.text(mx + nx * 1.9 * k * tside, my, label, size, col, 800)
        else:
            self.text(mx + nx * 1.0 * k * tside, my + ny * 1.0 * k * tside, label, size, col, 800, rot=rot)

    def chain(self, axis, pos, line, ext, col=BLUE, outside=-1):
        """Klasický řetězec kót vně dílu. axis 'x': kóty na y=line mezi pozicemi pos;
        ext = souřadnice, odkud vede pomocná čára (střed díry). outside = strana textu (-1 nahoru/vlevo)."""
        k = self.k
        for p in pos[1:-1]:
            if axis == 'x': self.line(p, ext, p, line + (1.2 * k if line > ext else -1.2 * k), '#9aa3ad', 0.06, (0.4, 0.3))
            else: self.line(ext, p, line + (1.2 * k if line > ext else -1.2 * k), p, '#9aa3ad', 0.06, (0.4, 0.3))
        for p in (pos[0], pos[-1]):
            pass
        for i in range(len(pos) - 1):
            a_, b_ = pos[i], pos[i + 1]
            L = b_ - a_
            small = L < 2.6 * k
            if axis == 'x':
                self.dim(a_, line, b_, line, '' if small else str(int(round(L))), col=col, tside=outside)
                if small:
                    tx = a_ - 1.4 * k if i == 0 else b_ + 1.4 * k
                    self.text(tx, line + outside * 1.0 * k, str(int(round(L))), 1.25, col, 800)
            else:
                self.dim(a_ if False else line, a_, line, b_, '' if small else str(int(round(L))), col=col, tside=-outside)
                if small:
                    ty = a_ - 1.2 * k if i == 0 else b_ + 1.2 * k
                    self.text(line + outside * 1.9 * k, ty, str(int(round(L))), 1.25, col, 800)

    def grain(self, x, y, w, h, step=14, col='#E2B97C'):
        i = y + step / 2
        while i < y + h:
            self.line(x + 4, i, x + w - 4, i, col, 0.05)
            i += step

    def svg(self, cls='d2'):
        return ('<svg class="%s" viewBox="%.1f %.1f %.1f %.1f" style="width:%.2fcqw" xmlns="http://www.w3.org/2000/svg">%s</svg>'
                % (cls, self.x0, self.y0, self.w, self.h, self.disp, ''.join(self.e)))


def hatch_defs():
    return ''


# ------------------------------------------------------------------ icons (1 unit = 1 mm where it matters)
def screw_svg(L, d=4, scale=1.0, head='flat'):
    """Vrut z boku, hlava vlevo, vše souměrně kolem osy. scale=1 -> 1:1 na A4.
    Normová délka L: u zápustné hlavy (flat) včetně hlavy, u půlkulaté (pan) pod hlavou."""
    r = d / 2
    hr = d                       # poloměr hlavy (průměr 2d)
    hl = d * 0.9 if head == 'flat' else d * 0.75   # délka hlavy
    total_L = L if head == 'flat' else (L + hl)
    W, H = total_L + 2, 2 * hr + 2
    cy = H / 2
    x0 = 1
    tip = x0 + total_L
    tp = d * 1.1                 # délka špičky
    s = []
    if head == 'flat':
        s.append('<path d="M%.2f %.2f L%.2f %.2f L%.2f %.2f L%.2f %.2f Z" fill="#C3C8CF" stroke="%s" stroke-width="0.35" stroke-linejoin="round"/>'
                 % (x0, cy - hr, x0 + hl, cy - r, x0 + hl, cy + r, x0, cy + hr, INKC))
    else:  # půlkulatá hlava
        s.append('<path d="M%.2f %.2f A%.2f %.2f 0 0 0 %.2f %.2f Z" fill="#C3C8CF" stroke="%s" stroke-width="0.35" stroke-linejoin="round"/>'
                 % (x0 + hl, cy - hr, hl, hr, x0 + hl, cy + hr, INKC))
    # dřík + špička, souměrně
    s.append('<path d="M%.2f %.2f L%.2f %.2f L%.2f %.2f L%.2f %.2f L%.2f %.2f Z" fill="#D5D9DF" stroke="%s" stroke-width="0.35" stroke-linejoin="round"/>'
             % (x0 + hl, cy - r, tip - tp, cy - r, tip, cy, tip - tp, cy + r, x0 + hl, cy + r, INKC))
    # závit: souměrné šikmé čárky uvnitř dříku
    pitch = 1.8 if d >= 4 else 1.35
    x = x0 + hl + pitch * 1.2
    while x + 0.6 < tip - tp:
        s.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#7d8590" stroke-width="0.3"/>' % (x - 0.45, cy - r + 0.25, x + 0.45, cy + r - 0.25))
        x += pitch
    w_cqw = W * scale * 100 / 297
    return '<svg class="ico" viewBox="0 0 %.2f %.2f" style="width:%.3fcqw" xmlns="http://www.w3.org/2000/svg">%s</svg>' % (W, H, w_cqw, ''.join(s))


def icon(name, w=5):
    """Jednoduché ikony 40×40."""
    I = INKC
    p = {
        'washer': '<circle cx="20" cy="20" r="13" fill="#D5D9DF" stroke="%s" stroke-width="2"/><circle cx="20" cy="20" r="5" fill="#fff" stroke="%s" stroke-width="2"/>' % (I, I),
        'hinge': '<rect x="4" y="9" width="15" height="22" rx="2" fill="#D5D9DF" stroke="%s" stroke-width="2"/><rect x="21" y="9" width="15" height="22" rx="2" fill="#D5D9DF" stroke="%s" stroke-width="2"/><rect x="17.5" y="6" width="5" height="28" rx="2.5" fill="#B9BFC7" stroke="%s" stroke-width="2"/><circle cx="11" cy="15" r="1.8" fill="%s"/><circle cx="11" cy="25" r="1.8" fill="%s"/><circle cx="29" cy="15" r="1.8" fill="%s"/><circle cx="29" cy="25" r="1.8" fill="%s"/>' % ((I,) * 7),
        'eye': '<circle cx="20" cy="11" r="7.5" fill="none" stroke="%s" stroke-width="5"/><circle cx="20" cy="11" r="7.5" fill="none" stroke="#D5D9DF" stroke-width="2.4"/><path d="M17.5 18 L22.5 18 L21.5 36 L20 39 L18.5 36 Z" fill="#D5D9DF" stroke="%s" stroke-width="1.6" stroke-linejoin="round"/><path d="M18 23 L22 25 M18 27 L22 29 M18 31 L22 33" stroke="%s" stroke-width="1.2"/>' % (I, I, I),
        'eyesmall': '<circle cx="20" cy="15" r="5" fill="none" stroke="%s" stroke-width="4"/><circle cx="20" cy="15" r="5" fill="none" stroke="#D5D9DF" stroke-width="1.8"/><path d="M18.3 20 L21.7 20 L21 32 L20 34 L19 32 Z" fill="#D5D9DF" stroke="%s" stroke-width="1.4"/>' % (I, I),
        'glue': '<path d="M14 14 h12 v22 a3 3 0 0 1 -3 3 h-6 a3 3 0 0 1 -3 -3 Z" fill="#fff" stroke="%s" stroke-width="2"/><rect x="14" y="20" width="12" height="10" fill="%s"/><path d="M17 14 L20 3 L23 14 Z" fill="#F7D117" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (I, BLUE, I),
        'paper': '<rect x="6" y="8" width="28" height="24" rx="2" fill="#E8C98E" stroke="%s" stroke-width="2"/><g fill="#B48A4A"><circle cx="12" cy="14" r="1.4"/><circle cx="19" cy="17" r="1.4"/><circle cx="27" cy="13" r="1.4"/><circle cx="14" cy="24" r="1.4"/><circle cx="24" cy="23" r="1.4"/><circle cx="29" cy="28" r="1.4"/><circle cx="10" cy="29" r="1.4"/></g>' % I,
        'sponge': '<path d="M6 15 L28 9 L35 14 L13 20 Z" fill="#F4A43A" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M6 15 L13 20 L13 33 L6 28 Z" fill="#D9862A" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M13 20 L35 14 L35 27 L13 33 Z" fill="#E8952F" stroke="%s" stroke-width="2" stroke-linejoin="round"/><g fill="#9a5a14"><circle cx="18" cy="24" r="1"/><circle cx="24" cy="22" r="1"/><circle cx="30" cy="21" r="1"/><circle cx="21" cy="28" r="1"/><circle cx="28" cy="26" r="1"/></g>' % (I, I, I),
        'mitre': '<path d="M4 16 h32 v16 h-32 z" fill="#F4D7A6" stroke="%s" stroke-width="2"/><path d="M4 16 v-6 h5 v6 M31 16 v-6 h5 v6" fill="#3b8a3e" stroke="%s" stroke-width="2"/><path d="M4 10 h5 M31 10 h5" stroke="%s"/><path d="M10 16 h20 v10 h-20 z" fill="#E2BF85" stroke="%s" stroke-width="1.4"/><path d="M20 3 v28" stroke="#C8102E" stroke-width="2" stroke-dasharray="3 2"/><path d="M7 10 v-2 M33 10 v-2" stroke="%s" stroke-width="2"/>' % (I, I, I, I, I),
        'scissors': '<circle cx="11" cy="29" r="5" fill="none" stroke="#DA291C" stroke-width="3"/><circle cx="25" cy="31" r="5" fill="none" stroke="#DA291C" stroke-width="3"/><path d="M14 25 L30 5 M22 27 L16 6" stroke="%s" stroke-width="2.6" stroke-linecap="round"/>' % I,
        'mask': '<circle cx="20" cy="20" r="14" fill="#F2E3B3" stroke="%s" stroke-width="2"/><circle cx="20" cy="20" r="7" fill="#fff" stroke="%s" stroke-width="2"/><path d="M33 22 h5 v8 h-9" fill="#F2E3B3" stroke="%s" stroke-width="2"/>' % (I, I, I),
        'marker': '<path d="M9 33 L13 25 L30 8 L34 12 L17 29 Z" fill="#1d2430" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M9 33 L13 25 L17 29 Z" fill="#555"/><path d="M27 11 L31 15" stroke="#fff" stroke-width="2"/>' % I,
        'nail': '<path d="M12 5 h16 v3.5 h-16 z" fill="#C3C8CF" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M17.5 8.5 h5 l-0.6 22.5 l-1.9 5.5 l-1.9 -5.5 z" fill="#D5D9DF" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (I, I),
        'nail_old': '<path d="M10 6 h20 v4 h-20 z" fill="#C3C8CF" stroke="%s" stroke-width="2"/><path d="M17 10 h6 l-1 20 l-2 6 l-2 -6 z" fill="#D5D9DF" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (I, I),
        'string': '<path d="M5 30 C 12 5, 20 38, 26 16 S 35 10, 36 8" fill="none" stroke="#B07A3B" stroke-width="3.2" stroke-linecap="round"/><path d="M5 30 C 12 5, 20 38, 26 16 S 35 10, 36 8" fill="none" stroke="%s" stroke-width="0.8" stroke-dasharray="2 2"/>' % I,
        'paint': '<path d="M8 14 h24 v18 a4 4 0 0 1 -4 4 h-16 a4 4 0 0 1 -4 -4 Z" fill="#fff" stroke="%s" stroke-width="2"/><path d="M8 14 h24 v7 h-24 Z" fill="#DA291C"/><path d="M8 14 h24" stroke="%s" stroke-width="2"/><path d="M10 14 a10 8 0 0 1 20 0" fill="none" stroke="%s" stroke-width="2"/>' % (I, I, I),
        'brush': '<rect x="17" y="3" width="6" height="18" rx="3" fill="#C88B4A" stroke="%s" stroke-width="2"/><rect x="15" y="20" width="10" height="6" fill="#C3C8CF" stroke="%s" stroke-width="2"/><path d="M15 26 h10 l1 10 h-12 Z" fill="#F7D117" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (I, I, I),
        'seeds': '<path d="M8 12 Q20 4 32 12 L34 34 Q20 39 6 34 Z" fill="#E9DFC9" stroke="%s" stroke-width="2" stroke-linejoin="round"/><g fill="#3b342e"><ellipse cx="15" cy="22" rx="2" ry="3.4" transform="rotate(-20 15 22)"/><ellipse cx="22" cy="26" rx="2" ry="3.4" transform="rotate(15 22 26)"/><ellipse cx="27" cy="20" rx="2" ry="3.4" transform="rotate(30 27 20)"/><ellipse cx="18" cy="31" rx="2" ry="3.4" transform="rotate(-40 18 31)"/></g>' % I,
        'plexi': '<rect x="5" y="9" width="30" height="22" rx="1.5" fill="#CFEFFA" stroke="%s" stroke-width="2"/><path d="M10 26 L18 14 M16 27 L24 15" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>' % I,
        'saw': ('<g transform="rotate(-22 20 20)"><polygon points="4,13 28,13 28,22 26.5,25.5 25,22 23.5,25.5 22,22 20.5,25.5 19,22 17.5,25.5 16,22 14.5,25.5 13,22 11.5,25.5 10,22 8.5,25.5 7,22 5.5,25.5 4,22 4,22" fill="#D5D9DF" stroke="%s" stroke-width="1.4" stroke-linejoin="round"/>'
                '<rect x="27" y="11" width="10" height="13" rx="3" fill="#DA291C" stroke="%s" stroke-width="2"/><rect x="30.5" y="15" width="3.5" height="5" rx="1.5" fill="#fff" stroke="%s" stroke-width="1.2"/></g>') % (I, I, I),
        'square': '<path d="M7 6 h7 v21 h20 v7 h-27 Z" fill="#F7D117" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M10 10 h2 M10 14 h3 M10 18 h2 M10 22 h3 M18 30 v-2 M22 30 v-3 M26 30 v-2 M30 30 v-3" stroke="%s" stroke-width="1.2"/>' % (I, I),
        'tape': '<rect x="5" y="9" width="22" height="22" rx="5" fill="#F7D117" stroke="%s" stroke-width="2"/><circle cx="16" cy="20" r="5" fill="#fff" stroke="%s" stroke-width="2"/><path d="M27 26 h9 v5 h-9" fill="#fff" stroke="%s" stroke-width="2"/>' % (I, I, I),
        'pencil': '<path d="M8 32 L10 25 L28 7 L33 12 L15 30 Z" fill="#F7D117" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M8 32 L10 25 L15 30 Z" fill="#F4D7A6" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M28 7 L33 12" stroke="#DA291C" stroke-width="3"/>' % (I, I),
        'clamp': '<path d="M9 6 h22 v6 h-16 v16 h16 v6 h-22 Z" fill="#0A6CC4" stroke="%s" stroke-width="2" stroke-linejoin="round"/><rect x="24" y="12" width="4" height="12" fill="#C3C8CF" stroke="%s" stroke-width="1.6"/><rect x="21" y="24" width="10" height="4" fill="#C3C8CF" stroke="%s" stroke-width="1.6"/>' % (I, I, I),
        'drill': '<path d="M6 12 h20 a4 4 0 0 1 4 4 v2 a4 4 0 0 1 -4 4 h-20 Z" fill="#58AB41" stroke="%s" stroke-width="2"/><path d="M12 22 h7 l2 10 h-9 Z" fill="#3b4250" stroke="%s" stroke-width="2" stroke-linejoin="round"/><rect x="10" y="32" width="13" height="5" rx="1.5" fill="#3b4250" stroke="%s" stroke-width="2"/><path d="M30 17 h8" stroke="%s" stroke-width="2.4"/>' % (I, I, I, I),
        'driver': '<rect x="4" y="15" width="15" height="10" rx="4" fill="#DA291C" stroke="%s" stroke-width="2"/><rect x="19" y="18.5" width="15" height="3" fill="#C3C8CF" stroke="%s" stroke-width="1.4"/><path d="M34 18.5 l3 1.5 l-3 1.5" fill="#C3C8CF" stroke="%s" stroke-width="1.4"/>' % (I, I, I),
        'bits': ('<g stroke="%s" stroke-width="1.3" stroke-linejoin="round">'
                 '<path d="M9 5 L10.6 9 V35 H7.4 V9 Z" fill="#D5D9DF"/><path d="M7.6 13 L10.4 16 M7.6 18 L10.4 21 M7.6 23 L10.4 26" stroke="#5d6877" stroke-width="1"/>'
                 '<path d="M18.5 4 L20.8 9 V35 H16.2 V9 Z" fill="#D5D9DF"/><path d="M16.5 12 L20.5 16 M16.5 17 L20.5 21 M16.5 22 L20.5 26" stroke="#5d6877" stroke-width="1.1"/>'
                 '<path d="M30 4 L33.2 9.5 V35 H26.8 V9.5 Z" fill="#D5D9DF"/><path d="M27.2 12 L32.8 16.5 M27.2 17.5 L32.8 22 M27.2 23 L32.8 27.5" stroke="#5d6877" stroke-width="1.2"/>'
                 '</g>') % I,
        'bits28': ('<g stroke="%s" stroke-width="1.1" stroke-linejoin="round">'   # šířky v měřítku 1,1 jedn./mm: ø2 = 2,2 · ø8 = 8,8
                   '<path d="M12 6 L13.1 9.5 V35 H10.9 V9.5 Z" fill="#D5D9DF"/><rect x="10.9" y="27" width="2.2" height="5" fill="#1E8A3A" stroke="none"/>'
                   '<path d="M27 3 L31.4 10 V35 H22.6 V10 Z" fill="#D5D9DF"/><rect x="22.6" y="27" width="8.8" height="5" fill="#0B5CAD" stroke="none"/><path d="M23 12.5 L31 17.5 M23 18 L31 23 M23 23.5 L31 27" stroke="#5d6877" stroke-width="1.2"/>'
                   '</g>') % I,
        'bits4': ('<g stroke="%s" stroke-width="1.2" stroke-linejoin="round">'   # ø4 = 4,4 (stejné měřítko jako bits28)
                  '<path d="M20 5 L22.2 9.5 V35 H17.8 V9.5 Z" fill="#9ea6b2"/><rect x="17.8" y="26" width="4.4" height="6" fill="#C8102E" stroke="none"/>'
                  '<path d="M18 12.5 L22 15.5 M18 18 L22 21 M18 23 L22 25.5" stroke="#3b4250" stroke-width="1.1"/>'
                  '</g>') % I,
        'clock': '<circle cx="20" cy="20" r="14" fill="#fff" stroke="%s" stroke-width="2.4"/><path d="M20 11 V20 L26 24" fill="none" stroke="%s" stroke-width="2.4" stroke-linecap="round"/>' % (I, I),
        'dad': '<circle cx="20" cy="12" r="6.5" fill="#F7D117" stroke="%s" stroke-width="2"/><path d="M8 36 a12 12 0 0 1 24 0 Z" fill="#0A6CC4" stroke="%s" stroke-width="2"/><path d="M16.5 14.5 q3.5 2.4 7 0" fill="none" stroke="%s" stroke-width="1.6"/>' % (I, I, I),
        'twice': '<path d="M6 28 h28" stroke="%s" stroke-width="2"/><path d="M8 28 v-6 M14 28 v-4 M20 28 v-6 M26 28 v-4 M32 28 v-6" stroke="%s" stroke-width="1.6"/><text x="20" y="15" font-size="11" font-weight="800" text-anchor="middle" font-family="Rubik,sans-serif" fill="%s">2×</text>' % (I, I, I),
        'predrill': '<rect x="5" y="22" width="30" height="13" fill="#F4D7A6" stroke="%s" stroke-width="2"/><rect x="18" y="22" width="4" height="9" fill="#fff" stroke="%s" stroke-width="1.6"/><path d="M20 4 v15" stroke="%s" stroke-width="3"/><path d="M17 19 h6 l-3 3 Z" fill="%s"/>' % (I, I, I, I),
        'gluescrew': '<rect x="5" y="24" width="30" height="11" fill="#F4D7A6" stroke="%s" stroke-width="2"/><rect x="11" y="13" width="18" height="11" fill="#F4D7A6" stroke="%s" stroke-width="2"/><path d="M11 24 h18" stroke="%s" stroke-width="2.4"/><path d="M20 8 v24" stroke="%s" stroke-width="2.2"/><path d="M15 6 h10" stroke="%s" stroke-width="3"/>' % (I, I, BLUE, I, I),
    }[name]
    return '<svg class="ico" viewBox="0 0 40 40" style="width:%.2fcqw" xmlns="http://www.w3.org/2000/svg">%s</svg>' % (w, p)


def bag(n, w=4.2, col=BLUE):
    return ('<svg class="ico bag" viewBox="0 0 40 46" style="width:%.2fcqw" xmlns="http://www.w3.org/2000/svg">'
            '<path d="M6 9 h28 l3 31 a4 4 0 0 1 -4 4 h-26 a4 4 0 0 1 -4 -4 Z" fill="%s" stroke="%s" stroke-width="2" stroke-linejoin="round"/>'
            '<path d="M6 9 h28 v-4 a2 2 0 0 0 -2 -2 h-24 a2 2 0 0 0 -2 2 Z" fill="#fff" stroke="%s" stroke-width="2"/>'
            '<path d="M8 6 h24" stroke="%s" stroke-width="1" stroke-dasharray="2 1.5"/>'
            '<text x="20" y="29" font-size="19" font-weight="800" text-anchor="middle" dominant-baseline="central" font-family="Rubik,sans-serif" fill="#fff">%s</text></svg>'
            % (w, col, INKC, INKC, INKC, n))


def bird(scale=1.0, flip=False):
    """Stylizovaná sýkora koňadra (z boku), 60×50."""
    t = ' transform="translate(60 0) scale(-1 1)"' if flip else ''
    I = INKC
    return ('<svg class="ico" viewBox="0 0 60 50" style="width:%.2fcqw" xmlns="http://www.w3.org/2000/svg"><g%s>'
            '<path d="M38 30 L58 38 L56 42 L36 36 Z" fill="#4E6476" stroke="%s" stroke-width="1.6" stroke-linejoin="round"/>'
            '<ellipse cx="28" cy="30" rx="15" ry="11.5" fill="#F7D117" stroke="%s" stroke-width="1.6"/>'
            '<path d="M18 22 Q30 15 42 26 Q36 36 24 32 Z" fill="#7E9F3B" stroke="%s" stroke-width="1.4" stroke-linejoin="round"/>'
            '<path d="M24 25 Q36 22 43 31 Q35 37 26 33 Z" fill="#5C7F9E" stroke="%s" stroke-width="1.4" stroke-linejoin="round"/>'
            '<path d="M27 32 L35 33" stroke="#fff" stroke-width="1.4"/>'
            '<path d="M16 26 Q20 33 22 41" fill="none" stroke="%s" stroke-width="3" stroke-linecap="round"/>'
            '<circle cx="15" cy="15" r="9" fill="#1d2430" stroke="%s" stroke-width="1.6"/>'
            '<ellipse cx="16.5" cy="17" rx="5" ry="3.8" fill="#fff"/>'
            '<circle cx="12" cy="12.5" r="1.4" fill="#fff"/>'
            '<path d="M6.5 14 L1.5 15.3 L6.5 16.8 Z" fill="%s"/>'
            '<path d="M25 41 L24 47 M31 41 L31 47 M21 47 h6 M28 47 h6" stroke="#6b5b4b" stroke-width="1.5" stroke-linecap="round"/>'
            '</g></svg>' % (scale * 6, t, I, I, I, I, I, I, I))


# ------------------------------------------------------------------ page scaffolding
pages = []


SEEN_PHASE = set()


def page(body, phase=None, title=None, bagn=None, time=None, cls=''):
    n = len(pages) + 1
    head = ''
    if phase is not None:
        first = phase not in SEEN_PHASE
        SEEN_PHASE.add(phase)
        openbag = ('<span class="openbag">%s Otevři sáček %s!</span>' % (bag(bagn, 2.4), bagn)) if (first and bagn) else ''
        head = ('<header class="ph">%s<div class="pht"><span class="phase">Fáze %s</span><span class="ptitle">%s</span>%s</div>'
                '<div class="phr">%s<span>%s</span></div></header>'
                % (bag(bagn, 3.6) if bagn else '', phase, title, openbag, icon('clock', 2.2) if time else '', time or ''))
    # ukazatel postupu: modrá čára a sýkorka, která putuje stránku po stránce
    foot = ('<footer class="pf"><div class="prog"><i style="width:__P%d__%%"></i><span class="walker" style="left:__P%d__%%">%s</span></div>'
            '<span class="pn">%d</span></footer>' % (n, n, bird(0.42, flip=True), n))
    pages.append('<section class="page %s" id="p%d"><div class="in">%s<div class="body">%s</div>%s</div></section>' % (cls, n, head, body, foot))


def callout(items):
    """items: list of (svg, count, label)"""
    out = []
    for svg, cnt, lab in items:
        out.append('<div class="part">%s<div class="pc"><b>%s</b>%s</div></div>' % (svg, cnt, (' <i>%s</i>' % lab) if lab else ''))
    return '<div class="callout">%s</div>' % ''.join(out)


TPL_SHEET = {'D': 1, 'A': 2, 'E': 2, 'F': 2, 'P': 5, 'S': 5}   # v kterém sáčku šablona je
TPL_FMT = {'D': 'A4', 'A': 'A3', 'P': 'A4', 'E': 'A3', 'F': 'A3', 'S': 'A4'}


def tplchip(names):
    sheet = TPL_SHEET[names[0]]
    lab = ' + '.join(('Šablona ' + n) if n != 'měrky' else 'Měrky' for n in names)
    return ('<div class="tpl"><svg viewBox="0 0 30 36" style="width:2.4cqw"><path d="M3 2h17l7 7v25H3z" fill="#fff" stroke="#1d2430" stroke-width="2" stroke-dasharray="3 2"/>'
            '<text x="15" y="25" font-size="13" font-weight="800" text-anchor="middle" font-family="Rubik,sans-serif" fill="#1d2430">%s</text></svg>'
            '<div><b>%s</b><span>v sáčku %d</span></div></div>') % (names[0][0].upper() if names[0] != 'měrky' else 'M', lab, sheet)


def step(n, cal='', fig='', cap='', dad=False, cls='', extra='', tpl=None):
    return ('<div class="step %s"><div class="sh"><div class="sn">%d</div>%s%s</div>'
            '<div class="fig">%s</div>%s<p class="cap">%s%s</p></div>'
            % (cls, n, cal, tplchip(tpl) if tpl else '', fig, extra, ('<span class="dad">%s S TÁTOU</span>' % icon('dad', 1.6)) if dad else '', cap))


def tag3(p, t, col=INKC): return {'t': 'tag', 'pts': [p], 'text': t, 'col': col}
def arrow(a, b, col=BLUE): return {'t': 'arrow', 'pts': [a, b], 'col': col}


# thumbnails of parts
def thumb(solids, w=5, h=4, az=35, el=30):
    return render(solids, az=az, el=el, max_w=w, max_h=h, pad=4)


T_A = lambda w=6, h=4, m='wood': thumb([box(0, 300, 0, 220, 0, 18, m)], w, h)
T_B = lambda w=6, h=3, m='wood': thumb([box(0, 240, 0, 20, 0, 20, m)], w, h)
T_C = lambda w=4.5, h=3, m='wood': thumb([box(0, 160, 0, 20, 0, 20, m)], w, h)
T_D = lambda w=4, h=5, m='wood': thumb([gable(0, m)], w, h)
T_E = lambda w=6, h=4, m='wood': thumb([box(0, 300, 0, 158, 0, 18, m)], w, h)
T_F = lambda w=6, h=4, m='wood': thumb([box(0, 300, 0, 140, 0, 18, m)], w, h)
T_G = lambda w=2.2, h=2.2, m='wood': thumb([cyl((0, 0, 0), (0, 0, 1), 10, 8, m)], w, h)
T_H = lambda w=2.6, h=4, m='wood': thumb([cyl((0, 0, -33), (0, 0, 1), 4, 39, 'wood2'), cyl((0, 0, 0), (0, 0, 1), 10, 8, m)], w, h)
T_P = lambda w=6, h=4: thumb([box(0, 240, 0, 3, 0, 116, 'plexi')], w, h, az=20)

# ================================================================== PAGE 1 — COVER
cover_overlays = []

def _eyes_final():
    sol, ov = [], []
    for xs, sg in ((300, 1), (0, -1)):
        p = add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (xs, 0, 0))
        sol.append(cyl(p, (sg, 0, 0), 1.4, 5, 'metal', n=10))
        ov.append({'t': 'ring', 'pts': [add(p, (sg * 10, 0, 0))], 'r': 0.85})
    return sol, ov
_EYS, _EYO = _eyes_final()
cover = render(full(painted=True, with_seeds=True) + _EYS, az=35, el=27, max_w=50, max_h=52, pad=8, overlays=_EYO)
parts_total = 1 + 4 + 2 + 1 + 1 + 30 + 1 + 2 + (21 + 17 + 2 + 2)
page('''
<div class="cover">
  <div class="cv-l">
    <div class="eyebrow">Stavebnice ze dřeva</div>
    <h1>Ptačí<br>bistro</h1>
    <p class="sub">Krmítko se zásobníkem,<br>otevírací střechou a&nbsp;výstupky.</p>
    <div class="cv-badges">
      <div class="cvb"><b>%d</b><span>dílů</span></div>
      <div class="cvb"><b>7</b><span>sáčků</span></div>
      <div class="cvb"><b>52</b><span>kroků</span></div>
    </div>
  </div>
  <div class="cv-r">
    <div class="cv-sky"></div>
    <div class="cv-art">%s</div>
    <div class="cv-bird">%s</div>
    <div class="cv-bird2">%s</div>
  </div>
</div>''' % (parts_total, cover, bird(1.25), bird(0.8, flip=True)), cls='p-cover')

# ================================================================== PAGE 2 — NEŽ ZAČNETE
# Nářadí, které dostane v balení. Přidej sem klíče z tools.
TOOLS_INCLUDED = {'nail', 'pencil', 'mitre', 'brush', 'mask', 'sponge', 'glue', 'paint'}
tools = [('mitre', 'Pokosnice'), ('nail', 'Hřebík (důlčík)'), ('mask', 'Maskovací páska'), ('tape', 'Metr'), ('pencil', 'Tužka'), ('brush', 'Štětce'), ('sponge', 'Brusné houbičky'), ('paint', '3 barvy'), ('glue', 'Lepidlo'),
         ('saw', 'Pila'), ('drill', 'Vrtačka'), ('bits28', 'Vrtáky do dřeva ø2, ø8'), ('bits4', 'Vrták ø4 (do kovu – na dřevo i plexi)'), ('driver', 'Křížový šroubovák PH2'), ('scissors', 'Nůžky')]
_ti = lambda i, t: '<div class="tool">%s<span>%s</span></div>' % (icon(i, 4), t)
tools_html = ('<div class="tgrp"><h4>V balení</h4><div class="tools t8" style="grid-template-columns:repeat(8,1fr)">%s</div></div>'
              '<div class="tgrp borrow"><h4>Půjč si od táty</h4><div class="tools t8">%s</div></div>') % (
    ''.join(_ti(i, t) for i, t in tools if i in TOOLS_INCLUDED), ''.join(_ti(i, t) for i, t in tools if i not in TOOLS_INCLUDED))
TOOLS_H = 'Nářadí'
rules = [('dad', 'Pila a vrtačka', 'jen s tátou'), ('twice', 'Měř dvakrát', 'řež jednou'),
         ('predrill', 'Do úzké hrany předvrtej', 'jinak dřevo praskne – návod řekne kde'), ('nail', 'Kde je šablona, neměř', 'přilož, propíchni, vrtej')]
rules_html = ''.join('<div class="rule">%s<div><b>%s</b><span>%s</span></div></div>' % (icon(i, 4.6), a, b) for i, a, b in rules)
bags = [(1, 'Řezání', '2,5 h'), (2, 'Šablony a vrtání', '1 h'), (3, 'Barvy a výstupky', '2 dny + 2 dny schnutí'), (4, 'Dno', '20 min'), (5, 'Zásobník', '1–1,5 h'), (6, 'Střecha', '1,5–2 h'), (7, 'Ptačí menu', '15 min')]
_arr = '<svg class="ico" viewBox="0 0 40 40" style="width:3.4cqw"><line x1="20" y1="4" x2="20" y2="26" stroke="#0B5CAD" stroke-width="4.4" stroke-linecap="round"/><path d="M11 25 L29 25 L20 37 Z" fill="#0B5CAD"/></svg>'
HOWTO = ''.join('<div class="hti"><div class="htv">%s</div><span>%s</span></div>' % x for x in [
    ('<div class="sn" style="font-size:4cqw">7</div>', 'Číslo kroku'),
    ('<div class="callout" style="padding:.5cqw .8cqw">' + '<div class="part">%s<div class="pc"><b>2×</b> <i>D</i></div></div>' % T_D(2, 2.6) + '</div>', 'Co v kroku potřebuješ'),
    ('<span class="ltrb">D</span>', 'Písmeno dílu'),
    ('<svg class="ico" viewBox="0 0 60 30" style="width:5cqw"><rect x="4" y="6" width="52" height="18" rx="2" fill="#2F86E8" fill-opacity=".55" stroke="#0B5CAD" stroke-width="2.4" stroke-dasharray="5 3"/></svg>', 'Modré místo – sem díl přijde'),
    ('<span class="dad">%s S TÁTOU</span>' % icon('dad', 1.6), 'S tátou: pila, vrtačka nebo podržet'),
    (tplchip(['A']), 'Šablona 1 : 1 – přilož a propíchni hřebíkem'),
    ('<span class="rep" style="position:static;font-size:2cqw">2×</span>', 'Celý krok udělej 2×'),
    ('<svg class="ico" viewBox="0 0 60 40" style="width:5cqw"><line x1="12" y1="4" x2="12" y2="26" stroke="#C8102E" stroke-width="4.4" stroke-linecap="round"/><path d="M3 25 L21 25 L12 37 Z" fill="#C8102E"/><line x1="46" y1="4" x2="46" y2="26" stroke="#0B5CAD" stroke-width="4.4" stroke-linecap="round"/><path d="M37 25 L55 25 L46 37 Z" fill="#0B5CAD"/></svg>', 'Červená šipka = vrtej, modrá = polož nebo šroubuj')])
bags_html = ''.join('<div class="bagc">%s<b>%s</b><span>%s</span></div>' % (bag(n, 4.4), t, tm) for n, t, tm in bags)
page('''
<div class="intro">
  <div class="intro-top">
    <div><h2>Než začnete</h2><p class="lead">Krmítko postavíte asi za 9 hodin práce. Počítejte se třemi víkendovými dny: barvení jde po vrstvách a&nbsp;barva musí schnout. Všechno je v&nbsp;krabici – každá fáze má svůj sáček.</p></div>
  </div>
  <div class="intro-grid">
    <div class="blk"><h3>%s</h3>%s</div>
    <div class="blk"><h3>Pravidla stavitele</h3><div class="rules">%s</div></div>
  </div>
  <div class="blk"><h3>Sáčky</h3><div class="bags">%s</div></div>
  <div class="blk"><h3>Jak číst návod</h3><div class="howto">%s</div></div>
</div>''' % (TOOLS_H, tools_html, rules_html, bags_html, HOWTO))

# ================================================================== PAGE 3 — DÍLY
wood = [('A', T_A(12, 7), 1, 'Dno', '300 × 220 mm', False), ('B', T_B(11, 4), 2, 'Dlouhá lišta', '240 × 20 × 20 mm', True),
        ('C', T_C(8, 4), 2, 'Krátká lišta', '160 × 20 × 20 mm', True), ('D', T_D(6, 8), 2, 'Štít', '130 × 205 mm', True),
        ('E', T_E(12, 7), 1, 'Střecha', '300 × 158 mm', False), ('F', T_F(12, 7), 1, 'Víko', '300 × 140 mm', False),
        ('G', T_G(4, 4), 30, 'Kotouček (výstupek)', 'ø 20 × 10 mm', True), ('H', T_H(4, 7), 1, 'Kolík H', 'ø 8 × 40 mm + kotouček', True),
        ('P', T_P(11, 7), 2, 'Plexi 3 mm', '240 × 110 mm', False)]
wood_html = ''.join('<div class="pcard"><span class="ltr">%s</span>%s<div class="pimg">%s</div><div class="pinfo"><b>%d×</b> %s<small>%s</small></div></div>' % (ltr, '<span class="pmake">vyrobíš</span>' if mk else '', img, cnt, nm, dim) for ltr, img, cnt, nm, dim, mk in wood)
hw = [(screw_svg(35, 3.5), '21×', 'Vrut 3,5 × 35 (+3 náhradní)', 'lišty, štíty a střecha'),
      (screw_svg(16, 3, 1.0, 'pan'), '17×', 'Vrut 3 × 16 (+1 náhradní)', 'plexi a panty'),
      (icon('hinge', 3), '2×', 'Pant 25 × 40 mm', 'víko'),
      (icon('eye', 3), '2×', 'Očko se závitem', 'zavěšení')]
hw_html = ''.join('<div class="hw"><div class="hwimg">%s</div><div class="hwt"><b>%s</b> %s<small>%s</small></div></div>' % h for h in hw)
mat = [(thumb([box(0, 140, 0, 20, 0, 20, 'wood2')], 5, 2), '1×', 'Hranolek 20 × 20, 1 m', 'z něj uřežeš lišty B a C'),
       (thumb([cyl((0, 0, 0), (1, 0, 0), 10, 120, 'wood2')], 5, 2), '1×', 'Kulatina ø20, 50 cm', 'z ní uřežeš kotoučky G'),
       (thumb([cyl((0, 0, 0), (1, 0, 0), 4, 40, 'wood2')], 3, 1.4), '1×', 'Kolík 8 × 40', 'na kolík H'),
       (thumb([box(0, 80, 0, 60, 0, 18, 'wood2')], 3, 2), '3×', 'Odřezky desky', 'podložka při vrtání'),
       (icon('string', 3), '1×', 'Šňůra 2 m', 'zavěšení'),
       (icon('seeds', 3), '1×', 'Slunečnice 3 kg', 'ptačí menu')]
mat_html = ''.join('<div class="hw"><div class="hwimg">%s</div><div class="hwt"><b>%s</b> %s<small>%s</small></div></div>' % m for m in mat)
page('''
<div class="parts">
  <div><h2>Díly</h2><p class="lead">Rozměry jsou v milimetrech. Písmeno dílu uvidíš v každém kroku. Díly se štítkem „vyrobíš“ si v&nbsp;1. fázi vyřežeš s&nbsp;tátou.</p>
    <div class="pgrid">%s</div></div>
  <div class="hwcol"><h3>Kování – nerez <span class="ruler-note">vruty jsou ve skutečné velikosti – polož je na obrázek</span></h3>
    <div class="hwgrid">%s</div>
    <h3 style="margin-top:1.6cqw">Materiál v krabici</h3>
    <div class="hwgrid">%s</div></div>
</div>''' % (wood_html, hw_html, mat_html))

_real_page = page
page = lambda *a, **k: None   # staré skládání stránek 4–13 se jen počítá (obrázky), stránky skládá sekce NOVÉ KROKY
# ================================================================== PAGE 4 — STEP 1 cutting plan
d = D2(-30, -30, 1020, 415, 76)
k = d.k
blanks = [('A', 0, 0, 300, 220), ('E', 330, 0, 300, 158), ('F', 330, 210, 300, 140), ('D', 660, 0, 130, 205), ('D', 820, 0, 130, 205)]
for L, x, y, w, h in blanks:
    d.rect(x, y, w, h, '#F4D7A6', INKC, 0.18)
    d.circle(x + w / 2, y + h / 2, 1.8 * k, INKC, '#fff', 0.2)
    d.text(x + w / 2, y + h / 2 + 1, L, 2.2, '#fff', 800, halo=False)
    d.dim(x, y + h, x + w, y + h, str(w), off=16)
    d.dim(x + w, y, x + w, y + h, str(h), off=-22, tside=1)
fig1 = d.svg()
chk = ''.join('<li><i></i><b>%s</b> %s</li>' % (a, b) for a, b in
              [('A', '300 × 220'), ('E', '300 × 158'), ('F', '300 × 140'), ('D', '130 × 205'), ('D', '130 × 205')])
page('<div class="s-one">' + step(1, callout([(icon('pencil', 3), '', 'tužka')]),
     fig1 + '<ul class="check">' + chk + '</ul>',
     'Vybal desky z&nbsp;balíku 1. Přilož k&nbsp;nim šablony A, E, F a&nbsp;D – podle té, která sedí, napiš na desku tužkou písmeno.') + '</div>',
     1, 'Řezání', 1, '3 h')

# ================================================================== PAGE 5 — STEPS 2,3
d = D2(-50, -40, 250, 290, 30)
k = d.k
g = [(0, 205), (130, 205), (130, 65), (65, 0), (0, 65)]
d.rect(0, 0, 130, 205, '#fff', '#9aa3ad', 0.1, dash=True)
d.poly([(0, 0), (65, 0), (0, 65)], '#F6C9C4', RED, 0.1, op=1)
d.poly([(130, 0), (65, 0), (130, 65)], '#F6C9C4', RED, 0.1, op=1)
d.poly(g, '#F4D7A6', INKC, 0.18)
d.grain(0, 70, 130, 130, 14, '#E6C08A')
d.line(0, 65, 65, 0, RED, 0.24, (1.0, 0.55)); d.line(130, 65, 65, 0, RED, 0.24, (1.0, 0.55))
d.circle(65, 0, 0.5 * k, RED)
d.dim(0, 205, 130, 205, '130', off=16)
d.dim(130, 65, 130, 0, '65', off=18)   # kótujeme uřezávaný roh (Jan: ne výsledných 140)
d.dim(0, 205, 0, 0, '205', off=-18, tside=-1)
d.dim(0, 0, 65, 0, '65', off=-16, tside=-1)
d.text(65, 140, 'D', 2.4, INKC, 800, halo=False)
d.text(65, 160, '2×', 1.6, INKC, 800, halo=False)
fig2 = d.svg()

d = D2(-20, -70, 540, 330, 40)
k = d.k
segs = [('B', 240, 0, 0), ('B', 240, 260, 0), ('C', 160, 0, 120), ('C', 160, 180, 120)]
d.text(0, -48, 'hranolek 20 × 20 × 2000', 1.3, '#56606e', 600, anchor='start', halo=False)
for L, w, x, y in segs:
    d.rect(x, y, w, 40, '#F4D7A6', INKC, 0.18)
    d.grain(x, y, w, 40, 10, '#E6C08A')
    d.circle(x + w / 2, y + 20, 1.2 * k, INKC, '#fff', 0.15)
    d.text(x + w / 2, y + 20.5, L, 1.3, '#fff', 800, halo=False)
    d.dim(x, y + 40, x + w, y + 40, str(w), off=18)
d.text(0, 250, 'Pokosnice drží pilu kolmo – řez bude rovný.', 1.2, '#56606e', 500, anchor='start', halo=False)
fig3 = d.svg()
page('<div class="s-two">' +
     step(2, callout([(T_D(3, 4), '2×', 'D')]), fig2,
          'Šablonu D vystřihni, přilož na desku D a&nbsp;obkresli. Červené rohy uřízni. Totéž s&nbsp;druhou deskou D. <b>Tip:</b> přilož štíty k sobě – musí být stejné.', dad=True, tpl=['D']) +
     step(3, callout([(T_B(4, 2), '2×', 'B'), (T_C(3, 2), '2×', 'C')]), fig3,
          'Metrem odměř na hranolku 240 a&nbsp;160 mm a&nbsp;udělej čárku. V&nbsp;pokosnici uřízni dvě dlouhé a&nbsp;dvě krátké lišty.', dad=True, cls='s3') +
     '</div>', 1, 'Řezání', 1, '3 h')

# ================================================================== PAGE 6 — STEPS 4,5
d = D2(-16, -38, 280, 146, 32)
k = d.k
d.rect(0, 0, 232, 24, '#F4D7A6', INKC, 0.18)
for i in range(1, 8):
    x = 232 - i * 18
    d.line(x, -5, x, 29, RED, 0.18, (0.8, 0.45))
# velká jasná kóta 1 cm (10 mm) na prvním kotoučku
d.line(214, 26, 214, 44, BLUE, 0.1)
d.line(232, 26, 232, 44, BLUE, 0.1)
d.line(202, 38, 244, 38, BLUE, 0.14)
d.poly([(214, 38), (208, 35.5), (208, 40.5)], BLUE, BLUE, 0.02)
d.poly([(232, 38), (238, 35.5), (238, 40.5)], BLUE, BLUE, 0.02)
d.text(223, 55, '1 cm', 1.65, BLUE, 800)
d.text(244, 12, '…', 1.7, INKC, 800, halo=False)
d.text(0, -22, 'kulatina ø 20', 1.35, '#56606e', 600, anchor='start', halo=False)
# kotoučky
for i in range(5):
    cx = 22 + i * 28
    d.add('<ellipse cx="%.1f" cy="86" rx="11" ry="11" fill="#F4D7A6" stroke="%s" stroke-width="%.2f"/>' % (cx, INKC, 0.15 * k))
    d.add('<path d="M%.1f 86 m-7.5 0 a7.5 7.5 0 0 1 15 0" fill="none" stroke="#E6C08A" stroke-width="%.2f"/>' % (cx, 0.06 * k))
d.text(168, 86, '30×', 1.6, INKC, 800, anchor='start', halo=False)
d.add('<circle cx="22" cy="86" r="3.6" fill="#3b4250"/>')
d.circle(22, 66, 0.9 * k, INKC, '#fff', 0.12); d.text(22, 66.6, 'H', 1.0, '#fff', 800, halo=False)
d.add('<rect x="224" y="7" width="8" height="10" fill="#3b4250"/>')
fig4a = d.svg()
pinfig = render([cyl((0, 0, -33), (0, 0, 1), 4, 39, 'wood2').moved((0, 0, -20)), cyl((0, 0, 0), (0, 0, 1), 10, 8)],
                az=30, el=22, max_w=9, max_h=17, pad=6,
                overlays=[arrow((0, 0, -12), (0, 0, -3))])

d = D2(-10, -10, 200, 100, 30)
k = d.k
d.poly([(0, 20), (60, 20), (60, 80), (0, 80)], '#F4D7A6', INKC, 0.15)
d.poly([(110, 20), (162, 20), (170, 28), (170, 80), (110, 80)], '#F4D7A6', INKC, 0.15)
d.add('<path d="M162 20 Q170 20 170 28" fill="none" stroke="%s" stroke-width="%.2f"/>' % (BLUE, 0.4 * k))
d.line(70, 50, 98, 50, BLUE, 0.3)
d.poly([(100, 50), (95, 46), (95, 54)], BLUE, BLUE, 0.05)
fig5b = d.svg()
sand = '<div class="sandrow">%s<b>hrubá</b><span class="arr">→</span>%s<b>jemná</b></div>' % (icon('sponge', 5.5), icon('sponge', 5.5))
page('<div class="s-two">' +
     step(4, callout([(thumb([cyl((0, 0, 0), (1, 0, 0), 10, 260, 'wood2')], 6, 2.4), '1×', 'tyč ø20'), (thumb([cyl((0, 0, 0), (0, 0, 1), 4, 40, 'wood2')], 1.4, 3.2), '1×', 'kolík 8 × 40'), (icon('glue', 2.2), '', 'lepidlo')]),
          '<div class="row2">' + fig4a + '<div class="subasm"><span class="subn">H</span>' + pinfig + '<small>díra ø8, hloubka 6 mm<br>+ kolík 8 × 40 na lepidlo</small></div></div>',
          'V pokosnici nařež 30 kotoučků po 8 mm: 27 výstupků na střechu, 1 na kolík a&nbsp;2 navíc. Jeden dostane díru a&nbsp;kolík: vznikne <b>pojistný kolík H</b>.', dad=True) +
     step(5, callout([(icon('sponge', 3), '2×', 'houbička')]), sand + fig5b,
          'Obrus všechny díly, nejdřív hrubou houbičkou, pak jemnou. Všechny hrany zaobli – barva na nich pak lépe drží.') +
     '</div>', 1, 'Řezání', 1, '3 h')

# ================================================================== PAGE 7 — STEP 6 rims
EXP = 70
sol = [base()] + [r.moved((0, 0, EXP)) for r in rims()]
ov = [arrow((150, 10, 38 + EXP - 4), (150, 10, 44)), arrow((150, 210, 38 + EXP - 4), (150, 210, 44)),
      arrow((10, 110, 38 + EXP - 4), (10, 110, 44)), arrow((290, 110, 38 + EXP - 4), (290, 110, 44)),
      tag3((60, 210, 38 + EXP + 16), 'B'), tag3((290, 60, 38 + EXP + 16), 'C')]
ov += [{'t': 'dot', 'pts': [(x, y, 18.5)], 'col': BLUE, 'r': 0.42} for x, y in DRAIN]
fig6 = render(sol, az=35, el=32, overlays=ov, max_w=46, max_h=44, pad=8)
d = D2(-72, -50, 444, 312, 34)
k = d.k
d.rect(0, 0, 300, 220, '#F4D7A6', INKC, 0.18)
RH = [(60, 10), (150, 10), (240, 10), (60, 210), (150, 210), (240, 210), (10, 70), (10, 150), (290, 70), (290, 150)]
for x, y in RH + [(39, 80), (39, 140), (261, 80), (261, 140)]: d.hole(x, y)
for x, y in DRAIN: d.circle(x, y, 0.55 * k, BLUE, '#fff', 0.1)
d.chain('x', [0, 60, 150, 240, 300], -16, 10, RED, -1)
d.chain('y', [0, 70, 150, 220], -16, 10, RED, -1)
d.chain('x', [0, 100, 150, 200, 300], 236, 189, BLUE, 1)
d.chain('y', [0, 31, 189, 220], 316, 200, BLUE, 1)
d.text(150, 110, 'A', 2.0, INKC, 800, halo=False)
d.text(150, 132, 'červené ø3 · modré ø8', 1.1, RED, 700, halo=False)
fig6b = d.svg()
page('<div class="s-one s-split">' +
     step(6, callout([(T_A(4, 2.6), '1×', 'A'), (T_B(4, 2), '2×', 'B'), (T_C(3, 2), '2×', 'C'), (screw_svg(30, 3, 0.55, 'pan'), '10×', '3 × 30')]),
          fig6, 'Šablonu A přilep páskou na dno a&nbsp;hřebíkem propíchni všechny značky. Červené díry vyvrtej ø3, modré ø8 – tudy odteče voda. Lištu polož k&nbsp;okraji mezi dva trojúhelníčky, přidrž svěrkou, otoč a&nbsp;zespodu přišroubuj.', dad=True, tpl=['A'],
          extra='<div class="inset"><div class="inset-h">Kontrolní míry · máš šablonu A</div>' + fig6b + '</div>') +
     '</div>', 2, 'Dno', 2, '45 min')

# ================================================================== PAGE 8 — STEP 7 gables
EXP = 110
sol = [base()] + rims() + [gg.moved((0, 0, EXP)) for gg in gables()]
ov = [arrow((39, 110, 18 + EXP - 6), (39, 110, 26)), arrow((261, 110, 18 + EXP - 6), (261, 110, 26)),
      tag3((270, 175, 18 + EXP + 150), 'D')]
fig7 = render(sol, az=35, el=30, overlays=ov, max_w=44, max_h=46, pad=8)
d = D2(-72, -40, 418, 300, 33)
k = d.k
d.rect(0, 0, 300, 220, '#F4D7A6', INKC, 0.18)
for x in (39, 261):
    for y in (80, 140): d.hole(x, y)
d.chain('x', [0, 39, 261, 300], 236, 140, BLUE, 1)
d.chain('y', [0, 80, 140, 220], -16, 39, BLUE, -1)
d.text(150, 110, 'A', 2.0, INKC, 800, halo=False)
fig7b = d.svg()
page('<div class="s-one s-split">' +
     step(7, callout([(T_D(2.6, 3.4), '2×', 'D'), (screw_svg(40, 4.5, 0.55), '4×', '4,5 × 40')]),
          fig7, 'Štít postav mezi 4 trojúhelníčky ze šablony A a&nbsp;přidrž svěrkou. Zespodu vrtej ø3 na zelených křížcích skrz dno až do štítu a&nbsp;zašroubuj.', dad=True, tpl=['A'],
          extra='<div class="inset"><div class="inset-h">Kontrolní míry · máš šablonu A</div>' + fig7b + '</div>') +
     '</div>', 3, 'Zásobník', 3, '1 h')

# ================================================================== PAGE 9 — STEP 8 plexi
EXP, SEXP = 70, 120
pf = box(30, 270, 175, 178, 34, 150, 'plexi')
sol = [base()] + rims() + gables() + [box(30, 270, 42, 45, 34, 150, 'plexi'), pf.moved((0, EXP, 0))]
for x in (39, 261):
    for z in (49, 135):
        sol += [s.moved((0, SEXP - 16, 0)) for s in screw((x, 178, z), (0, 1, 0), 16, 3.6)]
for x in (90, 210):
    sol += [cyl((x, 189, 18), (0, 0, 1), 10, 8, 'wood2'), cyl((x, 189, 26), (0, 0, 1), 10, 8, 'wood2')]
ov = [arrow((150, 178 + EXP + 6, 94), (150, 186, 94)), tag3((40, 178 + EXP, 170), 'P', BLUE), tag3((210, 189, 52), 'G')]
fig8 = render(sol, az=35, el=24, overlays=ov, max_w=44, max_h=46, pad=8)
# pohled zepředu: plexi y 0..120, mezera 16, dno 136..154
d = D2(-62, -44, 360, 220, 30)
k = d.k
d.rect(-20, 132, 280, 18, '#F4D7A6', INKC, 0.15)
for x in (60, 180):
    d.rect(x - 10, 124, 20, 8, '#EDC98F', INKC, 0.1); d.rect(x - 10, 116, 20, 8, '#EDC98F', INKC, 0.1)
d.rect(0, 0, 240, 116, '#CFEFFA', INKC, 0.15, op=0.8)
for x in (9, 231):
    for y in (15, 101): d.hole(x, y)
d.chain('x', [0, 9, 231, 240], -16, 15, BLUE, -1)
d.chain('y', [0, 15, 101, 116], -16, 9, BLUE, -1)
d.chain('y', [116, 132], 262, 240, RED, 1)
d.text(120, 58, 'P', 2.2, BLUE, 800, halo=False)
d.text(120, 162, 'dno · podložka 2 kotoučky G', 1.1, '#56606e', 600, halo=False)
fig8b = d.svg()
page('<div class="s-one s-split">' +
     step(8, callout([(T_P(4, 2.6), '2×', 'P'), (screw_svg(16, 3, 0.9, 'pan'), '8×', '3 × 16'), (T_G(1.8, 1.8), '4×', 'G')]),
          fig8, 'Šablonu P přilož na plexi a&nbsp;fixou označ 4 díry. Vrtej ø4 pomalu, s&nbsp;prkénkem pod plexi. Plexi postav na 2 sloupky ze 2 kotoučků G a&nbsp;lehce přišroubuj ke štítům.', dad=True, tpl=['P'],
          extra='<div class="inset"><div class="inset-h">Kontrolní míry · máš šablonu P</div>' + fig8b + '</div>') +
     '</div>', 3, 'Zásobník', 3, '1 h')

# ================================================================== PAGE 10 — STEPS 9,10
EXP = 75
E = roofE()
sol = [base()] + rims() + gables() + plexi() + [E.moved(sc(nE, EXP))]
for x in (39, 261):
    for dd in E_SCREW_D:
        sol += [s.moved(sc(nE, EXP + 40)) for s in screw(Ept(x, dd, -40), nE, 40, 4)]
ov = [arrow(add(Ept(150, 70), sc(nE, EXP - 6)), add(Ept(150, 70), sc(nE, 6))), tag3(add(Ept(20, 120), sc(nE, EXP + 10)), 'E')]
fig9 = render(sol, az=145, el=28, overlays=ov, max_w=19, max_h=32, pad=8)
d = D2(-40, -30, 410, 230, 26)
k = d.k
d.rect(0, 0, 300, 138, '#F08A80', INKC, 0.18)
for x in (39, 261):
    for y in E_SCREW_D: d.hole(x, y)
d.chain('x', [0, 39, 261, 300], 156, 108, BLUE, 1)
d.chain('y', [0, 63, 108], 316, 261, BLUE, 1)
d.text(150, -10, 'horní hrana', 1.1, '#56606e', 600, halo=False)
d.text(150, 69, 'E', 1.8, INKC, 800, halo=False)
fig9b = d.svg()

sol = [base()] + rims() + gables() + plexi() + [roofE(), roofF()] + hinges(off=34)
ov = [arrow(add(Fpt(95, 0), sc(nF, 30)), add(Fpt(95, 0), sc(nF, 6))), arrow(add(Fpt(205, 0), sc(nF, 30)), add(Fpt(205, 0), sc(nF, 6))),
      tag3(add(Fpt(150, 60), sc(nF, 6)), 'F')]
fig10 = render(sol, az=35, el=28, overlays=ov, max_w=29, max_h=36, pad=8)
openlid = render([base()] + rims() + gables() + plexi() + [roofE()] + hinges() + [roofF().rotx(AX[1], AX[2], 1.75)],
                 az=35, el=28, max_w=13, max_h=15, pad=8,
                 overlays=[{'t': 'curvearrow', 'pts': [add(Fpt(150, 115), sc(nF, 20)), add(Fpt(150, 40), sc(nF, 150)), add(AX, add((150, 0, 0), sc(nF, 120)))], 'col': RED}])
page('<div class="s-two">' +
     step(9, callout([(T_E(4, 2.6), '1×', 'E'), (screw_svg(40, 4.5, 0.55), '4×', '4,5 × 40')]),
          '<div class="row2">' + fig9 + '<div class="pinbox">' + fig9b + '<small>Kontrolní míry · máš šablonu E</small></div></div>',
          'Šablonou E propíchni křížky a&nbsp;tečky. Střechu E polož dozadu: na koncích stejně přes štíty, nahoře o&nbsp;tloušťku desky přes špičky – přilož odřezek. Na křížcích vrtej ø3 až do štítu a&nbsp;zašroubuj – hlavy vrutů pak zakryjí výstupky.', dad=True, tpl=['E']) +
     step(10, callout([(T_F(4, 2.6), '1×', 'F'), (icon('hinge', 2.4), '2×', 'pant'), (screw_svg(16, 3, 0.9, 'pan'), '8×', '3 × 16')]),
          '<div class="row2 r10">' + fig10 + '<div class="try"><div class="try-h">Vyzkoušej!</div>' + openlid + '</div></div>',
          'Šablonou F propíchni rohy pantů, tečky a&nbsp;fialový křížek. Víko F přilož zepředu pod hranu E. Panty polož na značky – půlka na víko, půlka na hranu E – a&nbsp;přišroubuj.', tpl=['F']) +
     '</div>', 4, 'Střecha', 4, '1,5 h')

# ================================================================== PAGE 11 — STEPS 11,12
# krok 11 jako dvě přiblížení (jako zoom v návodech stavebnic)
PINPT = Fpt(PIN_P[0], PIN_P[1])
base11 = [base()] + rims() + gables() + plexi() + [roofE(), roofF()] + hinges()
# 1: kde vrtat – celé krmítko, fialová značka + šipka (vrtačka je ikona v rohu)
ov1 = [arrow(add(PINPT, sc(nF, 80)), add(PINPT, sc(nF, 6))), {'t': 'dot', 'pts': [PINPT], 'col': '#7B3FB5', 'r': 0.9}]
fig11a = render(base11, az=40, el=28, overlays=ov1, max_w=21, max_h=34, pad=10, extra_pts=[add(PINPT, sc(nF, 90))])
# 2: kolík H do díry + provázek k očku na čele štítu
EXP = 45
eyep = (276, 110, 186)
pinneck = add(PINPT, sc(nF, EXP + 3))
ov2 = [arrow(add(PINPT, sc(nF, EXP - 8)), add(PINPT, sc(nF, 3))),
       {'t': 'path', 'pts': [pinneck, sub(sc(add(pinneck, eyep), 0.5), (0, 0, 25)), eyep], 'curve': True, 'col': '#8B5A2B', 'w': 0.3},
       {'t': 'ring', 'pts': [eyep], 'r': 0.75}, tag3(add(PINPT, sc(nF, EXP + 26)), 'H')]
fig11b = render(base11 + [q.moved(sc(nF, EXP)) for q in pin(shaft=True)], az=78, el=14, overlays=ov2, max_w=21, max_h=34, pad=10)
fig11 = ('<div class="zooms"><div class="zoomp"><span class="subn">1</span>' + fig11a + '<span class="zdrill">' + icon('drill', 5.5) + '<b>ø8</b></span></div>'
         '<div class="zoomp"><span class="subn">2</span>' + fig11b + '</div></div>')

EXP = 50
sol = [base()] + rims() + gables() + plexi() + [roofE(), roofF()] + hinges() + pin()
ov = []
for x in (39, 261):
    top = (x, 110, RIDGE_TOP)
    ov += [arrow((x, 110, RIDGE_TOP + EXP - 10), (x, 110, RIDGE_TOP + 4)),
           {'t': 'path', 'pts': [(x, 110, RIDGE_TOP + EXP), (x, 110, RIDGE_TOP + EXP - 26)], 'col': '#8f969f', 'w': 0.35},
           {'t': 'ring', 'pts': [(x, 110, RIDGE_TOP + EXP + 9)], 'r': 0.85}]
fig12 = render(sol, az=35, el=30, overlays=ov, max_w=42, max_h=40, pad=8, extra_pts=[(39, 110, RIDGE_TOP + EXP + 20)])
page('<div class="s-two">' +
     step(11, callout([(T_H(2, 3), '1×', 'H'), (icon('eyesmall', 2.2), '1×', 'očko'), (icon('string', 2.2), '', 'provázek 40 cm')]),
          fig11,
          'Zavři víko. Na fialovém křížku vrtej ø8 skrz víko až do štítu (asi 15 mm). Kolík obrus, ať jde lehce. Do čela štítu pod víkem zašroubuj očko a&nbsp;kolík k&nbsp;němu přivaž.', dad=True, tpl=['F']) +
     step(12, callout([(icon('eye', 2.6), '2×', 'očko')]), fig12,
          'Nad každým štítem udělej do hřebene hřebíkem důlek a&nbsp;zašroubuj do něj očko. Na dvou očkách krmítko visí rovně.', dad=True) +
     '</div>', 4, 'Střecha', 4, '1,5 h')

# ================================================================== PAGE 12 — STEPS 13,14
d = D2(-46, -44, 392, 210, 38)
k = d.k
d.rect(0, 0, 300, 120, '#F08A80', INKC, 0.18)
d.grain(0, 0, 300, 120, 14, '#E8766B')
for hx in HINGE_X: d.rect(hx, 0, HINGE_L, 12.5, '#C3C8CF', INKC, 0.08)
for x in STUD_X:
    for y in STUD_D:
        fill = '#E2463A' if (x, y) != PIN_P else '#cfe2f6'
        xx = 300 - x   # pohled zepředu: kolík vlevo, stejně jako na 3D obrázcích
        d.add('<circle cx="%d" cy="%d" r="10" fill="%s" stroke="%s" stroke-width="%.2f"/>' % (xx, y, fill, INKC, 0.14 * k))
        d.circle(xx, y, 0.35 * k, INKC if (x, y) != PIN_P else BLUE, INKC, 0)
d.chain('x', [0, 39, 76, 113, 150, 187, 224, 261, 300], 136, 90, BLUE, 1)
d.chain('y', [0, 45, 90, 120], 316, 261, BLUE, 1)
d.text(150, -14, 'víko F · horní hrana u pantů', 1.15, '#56606e', 600, halo=False)
d.text(39, 45, 'H', 1.3, BLUE, 800, halo=False)
fig13 = d.svg()
studs_exp = [s.moved(sc(nF, 26)) for s in studs('wood', 'F')]
fig13b = render([roofF()] + studs_exp, az=25, el=38, max_w=26, max_h=15, pad=6)
fig14 = render(full(painted=True), az=35, el=27, max_w=27, max_h=38, pad=8)
sw = [('#4E6E58', 'šalvějová zelená', 'dno A + lišty B, C'), ('#E6C27A', 'písková', 'štíty D'), ('#B84A39', 'cihlová', 'střecha E, F, výstupky G + kolík H')]
legend = '<div class="legend">%s<div class="sw no"><i></i><span><b>Nebarvi</b> plochu se zrním a&nbsp;vnitřek zásobníku</span></div></div>' % ''.join(
    '<div class="sw"><i style="background:%s"></i><span><b>%s</b> %s</span></div>' % s for s in sw)
page('<div class="s-two">' +
     step(13, callout([(T_G(2, 2), '27×', 'G'), (icon('glue', 2.2), '', 'lepidlo')]),
          fig13,
          'Na každou oranžovou tečku ze šablon E a&nbsp;F dej kapku lepidla a&nbsp;výstupek – i na hlavy vrutů. Chvilku přidrž. Kolík H je 28. výstupek.', tpl=['E', 'F']) +
     step(14, callout([(icon('paint', 2.6), '3×', 'barva'), (icon('brush', 2.4), '', 'štětec')]),
          '<div class="row2 r14">' + fig14 + legend + '</div>',
          'Plexi přelep páskou. Natři 2 tenké vrstvy, nejpečlivěji střechu a&nbsp;hrany. Mezi vrstvami nech 2 hodiny schnout.') +
     '</div>', 5, 'Výstupky a barvy', 5, '2 h + sušení')

# ================================================================== PAGE 13 — STEP 15 fill & hang
sol = full(painted=True, with_seeds=True)
rope = []
for x in (39, 261):
    xs = 300 + 12 if x > 150 else -12
    rope.append({'t': 'ring', 'pts': [add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (xs, 0, 0))], 'r': 0.7})
eyeL = add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (-12, 0, 6)); eyeR = add(add(add(AX, sc(uE, EYE_D)), sc(nE, 9)), (312, 0, 6))
apex = (150, 110, RIDGE_TOP + 150)
ov = rope + [{'t': 'path', 'pts': [eyeL, apex], 'col': '#8B5A2B', 'w': 0.28},
             {'t': 'path', 'pts': [eyeR, apex], 'col': '#8B5A2B', 'w': 0.28},
             {'t': 'path', 'pts': [apex, (150, 110, RIDGE_TOP + 205)], 'col': '#8B5A2B', 'w': 0.28}]
branch_l, branch_r = (-120, 110, RIDGE_TOP + 205), (420, 110, RIDGE_TOP + 222)
ov.insert(0, {'t': 'path', 'pts': [branch_l, (150, 110, RIDGE_TOP + 212), branch_r], 'curve': True, 'col': '#6B4A2B', 'w': 1.4})
fig15 = render(sol, az=35, el=24, overlays=ov, max_w=46, max_h=48, pad=6)
tips = [('seeds', 'Jen semínka', 'Žádný chleba, nic soleného ani kořeněného.'),
        ('square', '1,5–2 m vysoko', 'Blízko keře, kam ptáci uletí. Daleko od kočky a&nbsp;velkých oken.'),
        ('clock', 'Doplňuj a čisti', 'Jednou za měsíc vymeť slupky. Každé jaro zkontroluj barvu a&nbsp;oprav, co se olouplo.')]
tips_html = ''.join('<div class="tip">%s<div><b>%s</b><span>%s</span></div></div>' % (icon(i, 3.6), a, b) for i, a, b in tips)
page('<div class="s-one s-final">' +
     step(15, callout([(icon('seeds', 3), '', 'zrní'), (icon('string', 2.4), '', 'šňůra')]),
          '<div class="finalwrap">' + fig15 + '<div class="fbird">' + bird(1.0) + '</div></div>',
          'Vytáhni kolík, otevři víko a&nbsp;nasyp zrní. Zavři, zastrč kolík. Šňůru provleč oběma očky a&nbsp;pověs.',
          extra='<div class="tips">' + tips_html + '</div>') +
     '</div>', 6, 'Ptačí menu', 6, '10 min')

page = _real_page
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kroky.py'), encoding='utf-8').read())

# ================================================================== PAGE 14 — HOTOVO
birds = ['Sýkora koňadra', 'Sýkora modřinka', 'Brhlík lesní', 'Strakapoud velký', 'Zvonek zelený', 'Pěnkava obecná',
         'Vrabec polní', 'Dlask tlustozobý', 'Červenka obecná', 'Kos černý', 'Hýl obecný', 'Čížek lesní']
blist = ''.join('<li><i></i>%s<span class="ln"></span></li>' % b for b in birds)
mini = render(full(painted=True, with_seeds=True) + _EYS, az=35, el=27, max_w=30, max_h=30, pad=6, overlays=_EYO)
page('''
<div class="done">
  <div class="done-l">
    <div class="eyebrow">Stavba dokončena</div>
    <h2 class="big">Hotovo!</h2>
    <div class="mini">%s</div>
    <div class="sign">
      <div><span>Postavili</span><i></i><i></i></div>
      <div><span>Hotovo dne</span><i></i></div>
      <div><span>První host přiletěl</span><i></i></div>
    </div>
  </div>
  <div class="done-r">
    <h3>Kdo k nám chodí na oběd</h3>
    <p class="lead">Zaškrtni a napiš datum, kdy jsi ho viděl poprvé.</p>
    <ul class="birds">%s</ul>
  </div>
</div>''' % (mini, blist))

# ================================================================== PAGE 15 — ŠTÍTKY (pro dárce)
labels = [(0, 'Volně v krabici', ['Desky A, E, F, 2× D (nařezané)', 'Hranolek 20 × 20 (1 m stačí)', 'Kulatina ø20 (50 cm stačí)', 'Pokosnice', '3 odřezky desky']),
          (1, 'Řezání', ['2 brusné houbičky (hrubá + jemná)', 'Šablona D (A4)', '3 tesařské tužky', 'Hřebík (důlčík na šablony, nech na stole)', 'Maskovací páska (schovej, bude i dál)']),
          (2, 'Šablony a vrtání', ['Šablona A (A3)', 'Šablona E (A3)', 'Šablona F (A3)', 'Hřebík a páska (ze sáčku 1), odřezky (z krabice)']),
          (3, 'Barvy a výstupky', ['Barva šalvějová, písková, cihlová', 'Sada 3 štětců', 'Lepidlo Mamut, 1 tuba', 'Kolík 8 × 40', 'Páska (ze sáčku 1)']),
          (4, 'Dno', ['Vrut 3,5 × 35, nerez (11×)']),
          (5, 'Zásobník', ['Vrut 3,5 × 35, nerez (5×)', 'Plexi 240 × 110 (2×)', 'Vrut 3 × 16, nerez (8×)', 'Šablona P (A4)', 'Šablona S (A4)']),
          (6, 'Střecha', ['Vrut 3,5 × 35, nerez (5×)', 'Pant 25 × 40 (2×) + vrut 3 × 16 (9×)', 'Očko se závitem (2×)', 'Lepidlo (ze sáčku 3)']),
          (7, 'Ptačí menu', ['Černá slunečnice 3 kg', 'Šňůra PP 3 mm (2 m)'])]
lab_html = ''.join('<div class="label">%s<div><b>%s</b><ul>%s</ul></div></div>' % (bag(n, 5.4) if n else thumb([box(0, 120, 0, 90, 0, 60, 'wood2')], 5.4, 5), ('Sáček %d · %s' % (n, t)) if n else t, ''.join('<li>%s</li>' % i for i in items)) for n, t, items in labels)
page('''
<div class="labels-pg">
  <div class="lab-h"><h2>Štítky na sáčky</h2><p class="lead">Pro dárce. Vystřihni a nalep na sáčky.</p></div>
  <div class="labels">%s</div>
</div>''' % lab_html, cls='p-labels')

# ================================================================== SHOPPING (screen only)
shop = [
    ('Dřevo (Hornbach / Bauhaus / OBI s přířezem)', [('Spárovka smrková Premium 18 × 400 × 800 mm', '325 Kč', 'Nařezat na A 300 × 220 · E 300 × 158 · F 300 × 140 · 2× D 205 × 130. Premium má méně suků než Standard.'),
               ('Hranolek napojovaný 20 × 20 × 2000 mm, smrk', '125 Kč', 'Lišty; zbyde 1 m.'),
               ('Tyč kulatá 20 × 1000 mm, buk', '75 Kč', '30 kotoučků.'),
               ('Kolíky dřevěné ø8 × 40 mm (20–40 ks)', '45 Kč', 'Potřeba je 1 ks na zajišťovací kolík víka.')]),
    ('Plexi (Hornbach / Bauhaus / e-shop)', [('Plexisklo akrylátové (PMMA) 500 × 250 × 3 mm', '199 Kč', 'Čiré nebo kouřově šedé. Akrylát venku nežloutne. Nařízni nožem podle pravítka na 2× 240 × 110 a zlom (z 1 tabule vyjdou 2 krmítka).')]),
    ('Kování – nerez A2 (jen 2 druhy vrutů!)', [('Vrut 3,5 × 35 zápustná, nerez A2, 21 ks', '≈ 40 Kč', 'Na všechno dřevo: lišty dna (10×), štíty (4×) i střecha (4×) + 3 náhradní.'),
                ('Vrut 3 × 16 půlkulatá, nerez A2, 17 ks', '≈ 22 Kč', 'Plexi (8×) i panty (8×) + 1 náhradní. Delší vrut by u pantu prošel víkem skrz.'),
                ('Kloubový závěs (pant) 25 × 40 mm, nerez A2, 2 ks', '≈ 78 Kč', 'Nerez A2 venku na hřebeni nerezaví a nedělá rezavé čmouhy na střeše.'),
                ('Očko se závitem zavřené 30, mosazné nebo nerez, 2 ks', '≈ 20 Kč', 'Kusově na váhu v železářství / hobbymarketu.')]),
    ('Lepení, barvy a pomůcky', [('Lepidlo Mamut Glue High Tack 25 ml (MS polymer), 1 tuba', '68 Kč', 'Na 27 výstupků a kolík stačí jedna malá tuba s rezervou. Drží i na natřeném dřevě a venku.'),
                 ('Houba brusná hrubá + jemná, 2 ks', '2× 22 Kč', ''),
                 ('Pokosnice', '≈ 90 Kč', 'Na přesné řezy 90° – lišty i kotoučky. Pilu si půjčí od táty.'),
                 ('Tesařská tužka, 3 ks', '17 Kč', 'Jedna pro stavitele, jedna pro tátu, jedna náhradní.'),
                 ('Maskovací páska 48 mm', '69 Kč', 'Na přilepení šablon a držení kotoučků při barvení.'),
                 ('Hřebík 3 × 80 mm (důlčík), 1 ks', '≈ 2 Kč', 'Na důlky skrz šablony (drží se líp než špendlík a důlek je vidět i po 2 vrstvách barvy).'),
                 ('Balakryl UNI mat 0,35 kg (nebo tónovaná venkovní barva), 3 odstíny', '≈ 3× 135 Kč', 'Šalvějová zelená (RAL 6011), písková (RAL 1002), cihlová (RAL 8004). Atest EN 71-3 na hračky a styk s potravinami; spotřeba pod 0,1 l na barvu.'),
                 ('Set štětců 25 / 35 / 50 mm', '69 Kč', '')]),
    ('Ptačí menu', [('Slunečnice černá 3 kg', '139 Kč', 'Vystačí na cca 2 plnění zásobníku.'),
                    ('Šňůra PP 3 mm, 2 m (v metráži)', '≈ 15 Kč', 'Koupíš na metry v hobbymarketu nebo galanterii; syntetická venku neshnije.')]),
    ('Nářadí od táty (není v balení)', [
        ('Ruční pila do pokosnice', '—', ''),
        ('Svinovací metr', '—', ''),
        ('Vrtáky do dřeva ø2, ø8 a vrták do kovu ø4', '≈ 150–250 Kč', 'ø4 do kovu se použije na dřevo (průchozí díry) i na plexi – vrták do dřeva by plexi mohl prasknout.'),
        ('Šroubovák PH2, nůžky', '—', ''),
        ('Akuvrtačka', '—', 'Bez ní to jde ruční vrtačkou, ale díry ø8 a vruty 3,5 × 35 budou dřina.')]),
]
shop_html = ''
for grp, rows in shop:
    shop_html += '<h3>%s</h3><table><tbody>%s</tbody></table>' % (grp, ''.join('<tr><td><b>%s</b>%s</td><td class="q">%s</td></tr>' % (a, ('<small>%s</small>' % c) if c else '', b) for a, b, c in rows))

SHOP = '''
<section class="shop no-print" id="nakup">
  <div class="shop-in">
    <div class="eyebrow">Jen pro tebe · netiskne se</div>
    <h2>Nákupní seznam a&nbsp;balení</h2>
    <p class="lead">Všechno seženeš v hobbymarketu (Hornbach, Bauhaus, OBI) a železářství. Materiál rozděl do 7 sáčků podle štítků na poslední stránce, desky můžou být ve sáčku 1 nebo zvlášť vedle něj. Vrutů je vždy o jeden víc – jako náhradní díl u stavebnice.</p>
    <div class="total"><b>≈ 1 900 Kč</b><span>orientační cena při nákupu sypaných nerez vrutů, 0,35kg barev a metrážové šňůry (s celými krabičkami a 0,75l barvami cca 2 200 Kč)</span></div>
    <p>Desky mu nařežeš na obdélníky (nebo v prodejně). Řezat budou štíty do špičky, lišty a 30 kotoučků – to je ruční práce akorát pro pokosnici a tátovu pilku. Vrtání, broušení, sestavení, výstupky a barvy jsou celé jejich.</p>
    <p>S nerezovými vruty a dvěma vrstvami venkovní barvy vydrží krmítko venku roky. Jednou za 2–3 roky přetři střechu.</p>
    %s
    <h3>Tisk</h3>
    <p>Tiskni na A4 na šířku, měřítko <b>100 %%</b> (ne „přizpůsobit stránce“) – jinak nebudou sedět vruty 1 : 1 na straně Díly. Šablony (soubor Ptaci-bistro-sablony.pdf) tiskni taky na 100 %%: D, P a S na A4, A, E a F na A3 (v copy centru pár korun). Každý list vlož do svého sáčku – číslo sáčku je v jeho rohu. Na každém listu je kontrolní pruh 100 mm, přeměř ho. Hezky vypadá na matném papíře 160 g, sešité u hřbetu.</p>
  </div>
</section>''' % shop_html

# ================================================================== CSS / HTML
CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'style.css')).read()
# postup končí na stránce „Hotovo!“ (100 %); štítky pro dárce už ukazatel nemají
DONE = next(i for i, pg in enumerate(pages) if 'class="done"' in pg)
LAST = DONE - 1   # poslední stavební krok = krmítko hotové
FIRST = next(i for i, pg in enumerate(pages) if 'class="ph"' in pg)   # první stránka s fází = krok 1 = start
import re as _re
def _prog(i, pg):
    if i == DONE:
        return pg.replace('__P%d__' % (i + 1), '100')
    if i > DONE or i < FIRST:   # příprava (úvod, díly) a štítky se do postupu nepočítají
        return _re.sub(r'<div class="prog">.*?</div>', '<div class="prog prog-off"></div>', pg, flags=_re.S)
    return pg.replace('__P%d__' % (i + 1), '%.1f' % (100 * (i - FIRST) / (LAST - FIRST)))
pages = [_prog(i, pg) for i, pg in enumerate(pages)]
html = '''<title>Ptačí bistro</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700;800;900&display=swap">
<style>%s</style>
<main class="book">%s</main>
%s
<script>
(function(){var h=location.hash;if(/^#p\\d+$/.test(h)){var el=document.querySelector(h);if(el){document.documentElement.classList.add('solo');el.classList.add('on');}}})();
</script>
''' % (CSS, ''.join(pages), SHOP)
open(OUT, 'w').write(html)
# standalone (pro tisk/PDF) — s hlavičkou dokumentu
_tisk = '<!doctype html><html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + html + '</body></html>'
open(OUT.replace('.html', '-tisk.html'), 'w').write(_tisk)
print('pages', len(pages), 'parts', parts_total)

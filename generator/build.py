import math, os, re
from model import *

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ptaci-bistro.html')   # výstupy webu leží v kořeni repa (živé adresy na Pages)
VYST = os.path.join(os.path.dirname(OUT), 'vystup')   # tiskové HTML (a PDF z nich) jsou ve vystup/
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
        size = max(size, 1.15)   # nejmenší popisek ve 2D obrázcích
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
        'scissors': '<path d="M17 23.5 Q24 12 31.5 3 Q28 15 23.5 21.5 Z" fill="#C9D1DB" stroke="%s" stroke-width="1.4" stroke-linejoin="round"/><path d="M23 23.5 Q16 12 8.5 3 Q12 15 16.5 21.5 Z" fill="#E3E8EE" stroke="%s" stroke-width="1.4" stroke-linejoin="round"/><path d="M18.5 22.5 L14 27.5 M21.5 22.5 L26 27.5" stroke="#DA291C" stroke-width="3.2" stroke-linecap="round"/><circle cx="11.5" cy="31" r="4.6" fill="none" stroke="#DA291C" stroke-width="3"/><circle cx="28.5" cy="31" r="4.6" fill="none" stroke="#DA291C" stroke-width="3"/><circle cx="20" cy="21.5" r="1.5" fill="%s"/>' % (I, I, I),
        'mask': '<circle cx="20" cy="20" r="14" fill="#F2E3B3" stroke="%s" stroke-width="2"/><circle cx="20" cy="20" r="7" fill="#fff" stroke="%s" stroke-width="2"/><path d="M33 22 h5 v8 h-9" fill="#F2E3B3" stroke="%s" stroke-width="2"/>' % (I, I, I),
        'marker': '<path d="M9 33 L13 25 L30 8 L34 12 L17 29 Z" fill="#1d2430" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M9 33 L13 25 L17 29 Z" fill="#555"/><path d="M27 11 L31 15" stroke="#fff" stroke-width="2"/>' % I,
        'nail': '<path d="M12 5 h16 v3.5 h-16 z" fill="#C3C8CF" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M17.5 8.5 h5 l-0.6 22.5 l-1.9 5.5 l-1.9 -5.5 z" fill="#D5D9DF" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (I, I),
        'nail_old': '<path d="M10 6 h20 v4 h-20 z" fill="#C3C8CF" stroke="%s" stroke-width="2"/><path d="M17 10 h6 l-1 20 l-2 6 l-2 -6 z" fill="#D5D9DF" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (I, I),
        'string': '<path d="M5 30 C 12 5, 20 38, 26 16 S 35 10, 36 8" fill="none" stroke="#B07A3B" stroke-width="3.2" stroke-linecap="round"/><path d="M5 30 C 12 5, 20 38, 26 16 S 35 10, 36 8" fill="none" stroke="%s" stroke-width="0.8" stroke-dasharray="2 2"/>' % I,
        'paint': '<path d="M8 14 h24 v18 a4 4 0 0 1 -4 4 h-16 a4 4 0 0 1 -4 -4 Z" fill="#fff" stroke="%s" stroke-width="2"/><path d="M8 14 h8 v7 h-8 Z" fill="#758264"/><path d="M16 14 h8 v7 h-8 Z" fill="#E0B33E"/><path d="M24 14 h8 v7 h-8 Z" fill="#925948"/><path d="M8 14 h24" stroke="%s" stroke-width="2"/><path d="M10 14 a10 8 0 0 1 20 0" fill="none" stroke="%s" stroke-width="2"/>' % (I, I, I),
        'brush': '<rect x="17" y="3" width="6" height="18" rx="3" fill="#C88B4A" stroke="%s" stroke-width="2"/><rect x="15" y="20" width="10" height="6" fill="#C3C8CF" stroke="%s" stroke-width="2"/><path d="M15 26 h10 l1 10 h-12 Z" fill="#F7D117" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (I, I, I),
        'seeds': '<path d="M8 12 Q20 4 32 12 L34 34 Q20 39 6 34 Z" fill="#E9DFC9" stroke="%s" stroke-width="2" stroke-linejoin="round"/><g fill="#3b342e"><ellipse cx="15" cy="22" rx="2" ry="3.4" transform="rotate(-20 15 22)"/><ellipse cx="22" cy="26" rx="2" ry="3.4" transform="rotate(15 22 26)"/><ellipse cx="27" cy="20" rx="2" ry="3.4" transform="rotate(30 27 20)"/><ellipse cx="18" cy="31" rx="2" ry="3.4" transform="rotate(-40 18 31)"/></g>' % I,
        'plexi': '<rect x="5" y="9" width="30" height="22" rx="1.5" fill="#CFEFFA" stroke="%s" stroke-width="2"/><path d="M10 26 L18 14 M16 27 L24 15" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>' % I,
        'saw': ('<g transform="rotate(-22 20 20)"><polygon points="4,13 28,13 28,22 26.5,25.5 25,22 23.5,25.5 22,22 20.5,25.5 19,22 17.5,25.5 16,22 14.5,25.5 13,22 11.5,25.5 10,22 8.5,25.5 7,22 5.5,25.5 4,22 4,22" fill="#D5D9DF" stroke="%s" stroke-width="1.4" stroke-linejoin="round"/>'
                '<rect x="27" y="11" width="10" height="13" rx="3" fill="#DA291C" stroke="%s" stroke-width="2"/><rect x="30.5" y="15" width="3.5" height="5" rx="1.5" fill="#fff" stroke="%s" stroke-width="1.2"/></g>') % (I, I, I),
        'square': '<path d="M7 6 h7 v21 h20 v7 h-27 Z" fill="#F7D117" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M10 10 h2 M10 14 h3 M10 18 h2 M10 22 h3 M18 30 v-2 M22 30 v-3 M26 30 v-2 M30 30 v-3" stroke="%s" stroke-width="1.2"/>' % (I, I),
        'tape': '<rect x="5" y="9" width="22" height="22" rx="5" fill="#F7D117" stroke="%s" stroke-width="2"/><circle cx="16" cy="20" r="5" fill="#fff" stroke="%s" stroke-width="2"/><path d="M27 26 h9 v5 h-9" fill="#fff" stroke="%s" stroke-width="2"/>' % (I, I, I),
        'pencil': '<path d="M8 32 L10 25 L28 7 L33 12 L15 30 Z" fill="#F7D117" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M8 32 L10 25 L15 30 Z" fill="#F4D7A6" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M28 7 L33 12" stroke="#DA291C" stroke-width="3"/>' % (I, I),
        'clamp': '<path d="M9 6 h22 v6 h-16 v16 h16 v6 h-22 Z" fill="#0A6CC4" stroke="%s" stroke-width="2" stroke-linejoin="round"/><rect x="24" y="12" width="4" height="12" fill="#C3C8CF" stroke="%s" stroke-width="1.6"/><rect x="21" y="24" width="10" height="4" fill="#C3C8CF" stroke="%s" stroke-width="1.6"/>' % (I, I, I),
        'drill': '<path d="M6 12 h20 a4 4 0 0 1 4 4 v2 a4 4 0 0 1 -4 4 h-20 Z" fill="#F28C28" stroke="%s" stroke-width="2"/><path d="M12 22 h7 l2 10 h-9 Z" fill="#3b4250" stroke="%s" stroke-width="2" stroke-linejoin="round"/><rect x="10" y="32" width="13" height="5" rx="1.5" fill="#3b4250" stroke="%s" stroke-width="2"/><path d="M30 17 h8" stroke="%s" stroke-width="2.4"/>' % (I, I, I, I),
        'driver': '<rect x="4" y="15" width="15" height="10" rx="4" fill="#DA291C" stroke="%s" stroke-width="2"/><rect x="19" y="18.5" width="15" height="3" fill="#C3C8CF" stroke="%s" stroke-width="1.4"/><path d="M34 18.5 l3 1.5 l-3 1.5" fill="#C3C8CF" stroke="%s" stroke-width="1.4"/>' % (I, I, I),
        'bits': ('<g stroke="%s" stroke-width="1.3" stroke-linejoin="round">'
                 '<path d="M9 5 L10.6 9 V35 H7.4 V9 Z" fill="#D5D9DF"/><path d="M7.6 13 L10.4 16 M7.6 18 L10.4 21 M7.6 23 L10.4 26" stroke="#5d6877" stroke-width="1"/>'
                 '<path d="M18.5 4 L20.8 9 V35 H16.2 V9 Z" fill="#D5D9DF"/><path d="M16.5 12 L20.5 16 M16.5 17 L20.5 21 M16.5 22 L20.5 26" stroke="#5d6877" stroke-width="1.1"/>'
                 '<path d="M30 4 L33.2 9.5 V35 H26.8 V9.5 Z" fill="#D5D9DF"/><path d="M27.2 12 L32.8 16.5 M27.2 17.5 L32.8 22 M27.2 23 L32.8 27.5" stroke="#5d6877" stroke-width="1.2"/>'
                 '</g>') % I,
        'bits28': ('<g stroke="%s" stroke-width="1.1" stroke-linejoin="round">'   # šířky v měřítku 1,1 jedn./mm: ø2 = 2,2 · ø8 = 8,8
                   '<path d="M7 6 L8.1 9.5 V35 H5.9 V9.5 Z" fill="#D5D9DF"/><rect x="5.9" y="27" width="2.2" height="5" fill="#1E8A3A" stroke="none"/>'
                   '<path d="M30 3 L34.4 10 V35 H25.6 V10 Z" fill="#D5D9DF"/><rect x="25.6" y="27" width="8.8" height="5" fill="#0B5CAD" stroke="none"/><path d="M26 12.5 L34 17.5 M26 18 L34 23 M26 23.5 L34 27" stroke="#5d6877" stroke-width="1.2"/>'
                   '</g>') % I,
        'bits4': ('<g stroke="%s" stroke-width="1.2" stroke-linejoin="round">'   # ø4 = 4,4 (stejné měřítko jako bits28)
                  '<path d="M20 5 L22.2 9.5 V35 H17.8 V9.5 Z" fill="#9ea6b2"/><rect x="17.8" y="26" width="4.4" height="6" fill="#C8102E" stroke="none"/>'
                  '<path d="M18 12.5 L22 15.5 M18 18 L22 21 M18 23 L22 25.5" stroke="#3b4250" stroke-width="1.1"/>'
                  '</g>') % I,
        'bit2': ('<g stroke="%s" stroke-width="1.2" stroke-linejoin="round" transform="rotate(35 20 20)"><path d="M20 3 L21.5 7 V37 H18.5 V7 Z" fill="#D5D9DF"/><rect x="18.5" y="27" width="3" height="7" fill="#1E8A3A" stroke="none"/></g>') % I,
        'bit4': ('<g stroke="%s" stroke-width="1.2" stroke-linejoin="round" transform="rotate(35 20 20)"><path d="M20 3 L22.2 8 V37 H17.8 V8 Z" fill="#9ea6b2"/><rect x="17.8" y="27" width="4.4" height="7" fill="#C8102E" stroke="none"/></g>') % I,
        'bit8': ('<g stroke="%s" stroke-width="1.2" stroke-linejoin="round" transform="rotate(35 20 20)"><path d="M20 2 L24 9 V37 H16 V9 Z" fill="#D5D9DF"/><rect x="16" y="27" width="8" height="7" fill="#0B5CAD" stroke="none"/></g>') % I,
        'hammer': '<path d="M19 14 L28.4 36" stroke="#A0522D" stroke-width="4.5" stroke-linecap="round"/><path d="M8 9 L22 3 L26 11 L12 17 Z" fill="#8A94A3" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % I,
        'oil': '<path d="M16 4 h8 v6 l4 5 v19 a3 3 0 0 1 -3 3 h-10 a3 3 0 0 1 -3 -3 v-19 l4 -5 Z" fill="#E7C873" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M13 22 h14" stroke="%s" stroke-width="1.4"/>' % (I, I),
        'clock': '<circle cx="20" cy="20" r="14" fill="#fff" stroke="%s" stroke-width="2.4"/><path d="M20 11 V20 L26 24" fill="none" stroke="%s" stroke-width="2.4" stroke-linecap="round"/>' % (I, I),
        'dad': '<circle cx="20" cy="12" r="6.5" fill="#F7D117" stroke="%s" stroke-width="2"/><path d="M8 36 a12 12 0 0 1 24 0 Z" fill="#0A6CC4" stroke="%s" stroke-width="2"/><path d="M16.5 14.5 q3.5 2.4 7 0" fill="none" stroke="%s" stroke-width="1.6"/>' % (I, I, I),
        'twice': '<path d="M6 28 h28" stroke="%s" stroke-width="2"/><path d="M8 28 v-6 M14 28 v-4 M20 28 v-6 M26 28 v-4 M32 28 v-6" stroke="%s" stroke-width="1.6"/><path d="M8 14 h24 M8 19 h24" stroke="%s" stroke-width="1.6"/>' % (I, I, I),
        'predrill': '<rect x="5" y="22" width="30" height="13" fill="#F4D7A6" stroke="%s" stroke-width="2"/><rect x="18" y="22" width="4" height="9" fill="#fff" stroke="%s" stroke-width="1.6"/><path d="M20 4 v15" stroke="%s" stroke-width="3"/><path d="M17 19 h6 l-3 3 Z" fill="%s"/>' % (I, I, I, I),
        'gluescrew': '<rect x="5" y="24" width="30" height="11" fill="#F4D7A6" stroke="%s" stroke-width="2"/><rect x="11" y="13" width="18" height="11" fill="#F4D7A6" stroke="%s" stroke-width="2"/><path d="M11 24 h18" stroke="%s" stroke-width="2.4"/><path d="M20 8 v24" stroke="%s" stroke-width="2.2"/><path d="M15 6 h10" stroke="%s" stroke-width="3"/>' % (I, I, BLUE, I, I),
    }[name]
    return '<svg class="ico" viewBox="0 0 40 40" style="width:%.2fcqw" xmlns="http://www.w3.org/2000/svg">%s</svg>' % (w, p)


PHASE_COL = {1: '#E07B00', 2: '#0B5CAD', 3: '#B83280', 4: '#2E8B57', 5: '#0E8C8C', 6: '#C8402E', 7: '#7A55C2'}   # barva fáze = barva sáčku


def bag(n, w=4.2, col=None):
    col = col or PHASE_COL.get(n, BLUE)
    return ('<svg class="ico bag" viewBox="0 0 40 46" style="width:%.2fcqw" xmlns="http://www.w3.org/2000/svg">'
            '<path d="M6 9 h28 l3 31 a4 4 0 0 1 -4 4 h-26 a4 4 0 0 1 -4 -4 Z" fill="%s" stroke="%s" stroke-width="2" stroke-linejoin="round"/>'
            '<path d="M6 9 h28 v-4 a2 2 0 0 0 -2 -2 h-24 a2 2 0 0 0 -2 2 Z" fill="#fff" stroke="%s" stroke-width="2"/>'
            '<path d="M8 6 h24" stroke="%s" stroke-width="1" stroke-dasharray="2 1.5"/>'
            '<text x="20" y="29" font-size="19" font-weight="800" text-anchor="middle" dominant-baseline="central" font-family="Rubik,sans-serif" fill="#fff">%s</text></svg>'
            % (w, col, INKC, INKC, INKC, n)).replace('</text></svg>', '</text>%s</svg>' % (
            '<g fill="#fff" transform="rotate(-35 20 27)"><rect x="11" y="15" width="18" height="7" rx="2"/><rect x="18" y="20" width="4" height="17" rx="1.6"/></g>' if n == '' else ''))   # šedý sáček Nářadí: kladívko místo čísla


def bird(scale=1.0, flip=False):
    """Sýkora koňadra z boku (kresba z ptaci/, stejná jako v nauce o ptácích)."""
    from birds import bimg
    return bimg('konadra-bez-vetve', scale * 5.4, flip)


# ------------------------------------------------------------------ ptáci (nauka o ptácích)
# jeden stylizovaný tvar ptáčka z boku, barvy podle druhu (zjednodušeně, aby se dal poznat)
from birds import birdsp, birdscene, LEN as BIRD_LEN   # ptáci: vlastní tvar, znaky a velikost podle skutečnosti


# ptačí kartička na první stránce každé fáze (jedna zajímavost, nic víc)
CARDS = {   # druh, jméno, krátké jméno, (jak ho poznáš, zajímavost, u krmítka)
    1: ('konadra', 'Sýkora koňadra', 'koňadra', ('Černá hlava, bílé tváře a černá „kravata“ na žlutém bříšku. Sameček ji má širší.',
        'Uvidíš ji skoro u každého krmítka v Česku.',
        'Vezme jedno semínko, odletí na větev, přidrží ho nožkou a rozklove.')),
    2: ('strakapoud', 'Strakapoud velký', 'strakapoud', ('Černobílý, pod ocasem červený. Sameček má červenou skvrnu i vzadu na hlavě.',
        'Na jaře bubnuje zobákem do suché větve – tak dává ostatním vědět, že tu bydlí.',
        'Chodí hlavně na zahrady u lesa nebo parku. V mrazu ho naláká lojová koule.')),
    3: ('hyl', 'Hýl obecný', 'hýl', ('Sameček má červenou hruď a černou čepičku, samička šedohnědou hruď.',
        'V zimě chodí často v páru. Volá tichým, trochu smutným hvízdnutím „pjü“.',
        'Semínka loupe v klidu jedno po druhém.')),
    4: ('vrabec', 'Vrabec polní', 'vrabec', ('Hnědá čepička a bílé tváře s černou skvrnou. Sameček i samička vypadají stejně. Vrabec domácí má čepičku šedou a skvrnu nemá.',
        'Vrabci rádi drží spolu – na krmítko často přiletí celé hejnko a pořád si štěbetají.',
        'Bývá jeden z prvních hostů. Semínka sbírá na krmítku i pod ním.')),
    5: ('brhlik', 'Brhlík lesní', 'brhlík', ('Modrošedý hřbet, černý pruh přes oko, bílé hrdlo a rezavě oranžové bříško.',
        'Jako jediný náš pták leze po kmeni i hlavou dolů.',
        'Semínka si odnáší a schovává do škvír v kůře – má svůj vlastní zásobník.')),
    6: ('modrinka', 'Sýkora modřinka', 'modřinka', ('Modrá čepička a křídla, žluté bříško. Je menší než koňadra.',
        'Váží asi 11 gramů a umí viset hlavou dolů na tenké větvičce.',
        'Je hbitá: přiletí, chňapne semínko a už je pryč.')),
    7: ('zvonek', 'Zvonek zelený', 'zvonek', ('Zelenožlutý, se žlutými proužky na křídlech a silným světlým zobákem.',
        'Silným zobákem rozlouskne i tvrdou slupku – černou slunečnici má nejradši.',
        'Chodí často ve skupince a u krmítka se rád zdrží dlouho.')),
}


BIRD_SIZE = {'konadra': '14 cm – velká jako vrabec.', 'strakapoud': '23 cm – největší z naší sedmičky, skoro jako kos.', 'vrabec': '14 cm – podle něj tady měříme ostatní.', 'hyl': '16 cm – o kousek větší než vrabec a hodně kulatý.', 'brhlik': '14 cm – jako vrabec, ale s krátkým ocasem a dlouhým zobákem.', 'modrinka': '11,5 cm – menší než vrabec, nejmenší z naší sedmičky.', 'zvonek': '15 cm – jako vrabec, jen zavalitější.'}


def _qr(sp):
    t = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'qr', sp + '.svg')).read()
    m = re.search(r'width="(\d+)" height="(\d+)"', t)
    return t.replace(m.group(0), 'viewBox="0 0 %s %s" style="width:6.4cqw;height:6.4cqw" shape-rendering="crispEdges"' % (m.group(1), m.group(2)), 1)


def cardpage(phase):
    sp, name, short, (look, fact, feeder) = CARDS[phase]
    rows = ''.join('<div class="bc-li"><b>%s</b><p>%s</p></div>' % (h, nbsp(t)) for h, t in
                   (('Velikost', BIRD_SIZE[sp]), ('Jak ji poznáš' if name.startswith('Sýkora') else 'Jak ho poznáš', look), ('Zajímavost', fact), ('U krmítka', feeder)))
    return ('<div class="bcard"><div class="bc-art">%s</div>'
            '<div class="bc-txt"><span class="bc-kick">Ptačí přestávka %d / 7</span><h2>%s</h2><div class="bc-list">%s</div>'
            '<div class="bc-foot"><div class="bc-qr">%s</div><p class="bc-tip"><b>Poslechni si mě</b> – naskenuj mobilem.</p></div></div></div>'
            % (birdscene(sp, 48), phase, name, rows, _qr(sp)))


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
        if openbag and bagn == 1:   # sáček Nářadí se otevírá hned na začátku (tužka v kroku 1)
            openbag = '<span class="openbag">%s %s Otevři sáček 1 a&nbsp;Nářadí!</span>' % (bag('', 2.4, TOOLBAG), bag(1, 2.4))
        if first and phase in CARDS:   # ptačí přestávka: samostatná stránka před začátkem fáze
            page(cardpage(phase), cls='p-bird')
            n = len(pages) + 1
        pc = PHASE_COL.get(bagn or phase, BLUE)
        tab = ''   # záložka fáze na okraji zrušena – fázi ukazuje podbarvené záhlaví
        head = (tab + '<header class="ph" style="border-bottom-color:%s;--pc:%s">%s<div class="pht"><span class="phase" style="color:%s">Fáze %s</span><span class="ptitle">%s</span>%s</div>'
                '<div class="phr">%s<span>%s</span></div></header>'
                % (pc, pc, bag(bagn, 3.6) if bagn else '', pc, phase, title, openbag, icon('clock', 2.2) if time else '', time or ''))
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


import re as _re_nb
def nbsp(t):
    """Česká typografie: jednopísmenné předložky/spojky nesmí zůstat na konci řádku."""
    t = _re_nb.sub(r'(?<![\w&;])([vkszouaiVKSZOUAI]) (?=\S)', r'\1&nbsp;', t)
    t = t.replace(' – ', '&nbsp;– ')
    t = _re_nb.sub(r'(?<![\w.,])(\d+(?:,\d+)?×?) (?=[a-zA-ZáčďéěíňóřšťúůýžÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ])', r'\1&nbsp;', t)
    t = _re_nb.sub(r'(?<![\w.,])(\d+(?:,\d+)?–\d+(?:,\d+)?)', r'<span style="white-space:nowrap">\1</span>', t)   # rozsah „2–4“ se nezalomí
    t = _re_nb.sub(r'(\d) \+ (\d)', r'\1&nbsp;+&nbsp;\2', t)
    t = _re_nb.sub(r'\((ze|co|na|do) ', r'(\1&nbsp;', t)
    t = _re_nb.sub(r'\b(kroku|krok|krocích|kroky|straně|strana|str\.) (\d)', r'\1&nbsp;\2', t)
    return _re_nb.sub(r' ([^\s<>&]{1,9}[.!?]?(?:</b>)?[.!?]?)$', r'&nbsp;\1', t)   # poslední slovo nezůstane samo na řádku


NOTICE = {   # „Všimni si“: proč je to tak vymyšlené (jen tam, kde to dává smysl)
    1: 'Tesařská tužka je plochá – z desky se nekutálí.',
    16: 'Vrták ø2 je tenký jako sirka a&nbsp;občas se zlomí. Proto máš v&nbsp;sáčku Nářadí ještě 2 náhradní. Vrtej rovně, pomalu a&nbsp;netlač.',
    13: 'Deset dírek ve dvou vnitřních řadách slouží jako odtoky – voda proteče, slunečnice ne.',
    47: 'Plexi je průhledné – z okna uvidíš, kolik zrní ještě zbývá.',
    52: 'Střecha přečnívá přes dno – déšť kape vedle a zrní zůstane suché.',
    63: 'Kolík drží víko zavřené – neotevře ho veverka, straka ani vítr.',
}
_EYE = ('<svg viewBox="0 0 24 24" style="width:1.6cqw;flex:none"><circle cx="10" cy="10" r="6.5" fill="#fff" stroke="#0B5CAD" stroke-width="2.4"/>'
        '<path d="M15 15 L21 21" stroke="#0B5CAD" stroke-width="3" stroke-linecap="round"/></svg>')


def step(n, cal='', fig='', cap='', dad=False, cls='', extra='', tpl=None):
    cap = nbsp(cap)
    if n in NOTICE:
        fig = '<div class="notice">%s<span><b>Všimni si:</b> %s</span></div>' % (_EYE, nbsp(NOTICE[n])) + fig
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
T_E = lambda w=6, h=4, m='wood': thumb([box(0, 300, 0, E_W, 0, 18, m)], w, h)
T_F = lambda w=6, h=4, m='wood': thumb([box(0, 300, 0, F_W, 0, 18, m)], w, h)
T_G = lambda w=2.2, h=2.2, m='wood': thumb([cyl((0, 0, 0), (0, 0, 1), 10, 10, m)], w, h)
T_H = lambda w=2.6, h=4, m='wood': thumb([cyl((0, 0, -52), (0, 0, 1), 4, 58, 'wood2'), cyl((0, 0, 0), (0, 0, 1), 10, 10, m)], w, h)
T_P = lambda w=6, h=4: thumb([box(0, 240, 0, 3, 0, 110, 'plexi')], w, h, az=20)

# ================================================================== PAGE 1 — COVER
cover_overlays = []

def _eyes_final():
    return eye(300, 1) + eye(0, -1), [eye_ov(300, 1), eye_ov(0, -1)]
_EYS, _EYO = _eyes_final()
# obálka a Hotovo: zadní očko by z tohoto pohledu z větší části schovala střecha (useknutý kroužek) → jen přední
_EYS1, _EYO1 = eye(300, 1), [eye_ov(300, 1)]
cover = render(full(painted=True, with_seeds=True, with_hinges=True) + _EYS1, az=35, el=27, max_w=50, max_h=52, pad=8, overlays=_EYO1)
parts_total = 1 + 4 + 2 + 1 + 1 + 30 + 2 + 2 + (27 + 22 + 2 + 2)   # kolík 2× (1 náhradní)
page('''
<div class="cover">
  <div class="cv-l">
    <div class="eyebrow">Stavebnice ze dřeva</div>
    <h1>Ptačí<br>bistro</h1>
    <p class="sub">Krmítko se zásobníkem,<br>otevírací střechou a&nbsp;výstupky.</p>
    <div class="cv-badges">
      <div class="cvb"><b>%d</b><span>dílů</span></div>
      <div class="cvb"><b>8</b><span>sáčků</span></div>
      <div class="cvb"><b>67</b><span>kroků</span></div>
    </div>
  </div>
  <div class="cv-r">
    <div class="cv-sky"></div>
    <div class="cv-art">%s</div>
    <div class="cv-bird">%s</div>
    <div class="cv-bird2">%s</div>
  </div>
</div>''' % (parts_total, cover, bird(1.25), bird(0.8, flip=True)), cls='p-cover')

# ================================================================== PAGE 2 — PROČ STAVÍME (nauka o ptácích, krátce)
_mon = 'LÚBDKČČSZŘLP'
_feed = {0, 1, 2, 10, 11}   # listopad–březen
_ms = ''.join('<g><rect x="%d" y="0" width="22" height="22" rx="4" fill="%s" stroke="#1d2430" stroke-width="1.2"/>'
              '<text x="%d" y="15.5" text-anchor="middle" font-size="11" font-weight="800" fill="%s">%s</text></g>'
              % (i * 25, '#0B5CAD' if i in _feed else '#fff', i * 25 + 11, '#fff' if i in _feed else '#64748b', m) for i, m in enumerate(_mon))
months = '<svg viewBox="-1 -1 302 24" style="width:24cqw" xmlns="http://www.w3.org/2000/svg">%s</svg>' % _ms
_row = ''.join('<div class="ib-b">%s<small>%s</small><i>%s cm</i></div>' % (birdsp(sp, 17), nm.replace(' ', '<br>', 1), str(BIRD_LEN[sp]).replace('.', ',')) for sp, nm, short, _ in CARDS.values())
_intro = """
<div class="intro">
  <h2>Proč stavíme Ptačí bistro</h2>
  <div class="ib ib-why"><div class="ib-h"><h3>Neměli by si ptáci poradit sami?</h3></div>
    <p>Poradili by si líp, kdyby lidé tolik nezměnili krajinu. Kolem domů a polí ubylo keřů, plevelů se semínky i starých stromů – a v zimě je proto jídla málo. Krmítko vrací kousek toho, co ptákům chybí. Přírodu nenahradí, jen pomůže, když je mráz a sníh.</p></div>
  <div class="ib-grid">
    <div class="ib"><div class="ib-h">%s<h3>Zima je těžká</h3></div>
      <p>Sýkora koňadra váží asi 18 gramů – jako čtyři pětikoruny. Za mrazivou noc může zhubnout až o desetinu. Ráno musí rychle najít jídlo.</p></div>
    <div class="ib"><div class="ib-h">%s<h3>Kdy krmit</h3></div>
      <p>Od listopadu do března, hlavně v mrazu a sněhu. Sypej pravidelně – ptáci si zvyknou. Na jaře přestaň pomalu.</p>%s</div>
    <div class="ib"><div class="ib-h">%s<h3>Čím krmit</h3></div>
      <p>Do zásobníku černou slunečnici nebo kvalitní směs semínek, klidně i sušené červíky. Lojovou kouli pověs zvlášť – jen když mrzne a bez síťky. Chleba ani nic soleného nedávej.</p></div>
  </div>
  <div class="ib ib-who"><div class="ib-h"><h3>Kdo přiletí</h3><p>Mezi fázemi stavby poznáš na ptačí přestávce vždy jednoho z nich. Pod krmítkem uvidíš i větší ptáky – kosa, hrdličku nebo holuba. Sbírají, co ostatní shodí.</p></div>
    <div class="ib-row">%s</div></div>
</div>"""
page(nbsp(_intro) % (birdsp('konadra', 4.6, rel=False), icon('clock', 3.2), months, icon('seeds', 3.2), _row), cls='p-intro')


# ================================================================== PAGE 2 — NEŽ ZAČNETE
# Nářadí, které dostane v balení. Přidej sem klíče z tools.
TOOLS_INCLUDED = {'nail', 'pencil', 'mitre', 'brush', 'mask', 'sponge', 'glue', 'paint', 'bit2', 'saw'}
tools = [('mitre', 'Pokosnice'), ('saw', 'Japonská pilka'), ('nail', 'Hřebík (důlčík)'), ('mask', 'Maskovací páska'), ('tape', 'Metr'), ('pencil', 'Tesařská tužka'), ('brush', 'Štětce'), ('sponge', 'Brusné houbičky'), ('paint', '3&nbsp;barvy'), ('glue', 'Lepidlo'), ('bit2', 'Vrták&nbsp;ø2 (3&nbsp;ks)'),
         ('drill', 'Vrtačka'), ('bit8', 'Vrták do dřeva&nbsp;ø8'), ('hammer', 'Kladívko'), ('bit4', 'Vrták do kovu&nbsp;ø4'), ('driver', 'Křížový šroubovák PH2 a&nbsp;malý PH1'), ('scissors', 'Nůžky')]
_ti = lambda i, t: '<div class="tool">%s<span>%s</span></div>' % (icon(i, 4), t)
def _tools_html(inc, borrow_h):
    return ('<div class="tgrp"><h4>V balení</h4><div class="tools t8 inc">%s</div></div>'
            '<div class="tgrp borrow"><h4>%s</h4><div class="tools t8">%s</div></div>') % (
        ''.join(_ti(i, t) for i, t in tools if i in inc), borrow_h, ''.join(_ti(i, t) for i, t in tools if i not in inc))
tools_html = _tools_html(TOOLS_INCLUDED, 'Půjč si od táty')
# Sada PLUS (jedna sada pro rodinu bez dílny): metr a vrtáky ø4, ø8 jsou v balení, půjčuje se vrtačka, kladívko, šroubovák a nůžky
TOOLS_PLUS = TOOLS_INCLUDED | {'tape', 'bit8', 'bit4'}
tools_html_plus = ('<div class="tgrp"><h4>V balení – jen 4 věci si půjč</h4><div class="tools t8 tplus">%s%s</div></div>' % (
    ''.join(_ti(i, t) for i, t in tools if i in TOOLS_PLUS),
    ''.join('<div class="tool">%s<span>%s</span><em class="pj">půjč si</em></div>' % (icon(i, 4), t) for i, t in tools if i not in TOOLS_PLUS)))
TOOLS_H = 'Nářadí'
rules = [('dad', 'Pila a vrtačka', 'jen s&nbsp;tátou'), ('twice', 'Měř dvakrát,', 'řež jednou'),
         ('predrill', 'Předvrtej, kde to návod ukáže,', 'jinak to praskne'), ('nail', 'Kde ukazuje šablona, neměř,', 'přilož, ťukni, vrtej')]
rules_html = ''.join('<div class="rule">%s<div><b>%s</b><span>%s</span></div></div>' % (icon(i, 4.6), a, b) for i, a, b in rules)
bags = [(1, 'Řezání', '2,5–3,5 h'), (2, 'Šablony a vrtání', '1–1,5 h'), (3, 'Barvy a výstupky', '2,5 h + noc schnutí'), (4, 'Dno', '30–40 min'), (5, 'Zásobník', '1,5–2 h'), (6, 'Střecha', '1,5–2 h + noc schnutí'), (7, 'Ptačí menu', '15 min')]
_arr = '<svg class="ico" viewBox="0 0 40 40" style="width:3.4cqw"><line x1="20" y1="4" x2="20" y2="26" stroke="#0B5CAD" stroke-width="4.4" stroke-linecap="round"/><path d="M11 25 L29 25 L20 37 Z" fill="#0B5CAD"/></svg>'
HOWTO = ''.join('<div class="hti"><div class="htv">%s</div><span>%s</span></div>' % x for x in [
    ('<div class="sn" style="font-size:4cqw">7</div>', 'Číslo kroku'),
    ('<div class="callout" style="padding:.5cqw .8cqw">' + '<div class="part">%s<div class="pc"><b>2×</b> <i>D</i></div></div>' % T_D(2, 2.6) + '</div>', 'Co v kroku potřebuješ'),
    ('<span class="ltrb">D</span>', 'Písmeno dílu'),
    ('<svg class="ico" viewBox="0 0 60 30" style="width:5cqw"><rect x="4" y="6" width="52" height="18" rx="2" fill="#2F86E8" fill-opacity=".55" stroke="#0B5CAD" stroke-width="2.4" stroke-dasharray="5 3"/></svg>', 'Modré místo – sem díl přijde'),
    ('<span class="dad">%s S TÁTOU</span>' % icon('dad', 1.6), 'S tátou: pila, vrtačka, šroubování nebo držení'),
    (tplchip(['A']), 'Šablona 1 : 1 – přilož a&nbsp;ťukni hřebíkem'),
    ('<span class="rep" style="position:static;font-size:2cqw">2×</span>', 'Opakuj tolikrát'),
    ('<svg class="ico" viewBox="0 0 94 40" style="width:6.5cqw"><line x1="12" y1="4" x2="12" y2="26" stroke="#C8102E" stroke-width="4.4" stroke-linecap="round"/><path d="M3 25 L21 25 L12 37 Z" fill="#C8102E"/><line x1="46" y1="4" x2="46" y2="26" stroke="#0B5CAD" stroke-width="4.4" stroke-linecap="round"/><path d="M37 25 L55 25 L46 37 Z" fill="#0B5CAD"/><line x1="80" y1="4" x2="80" y2="26" stroke="#5d6877" stroke-width="4.4" stroke-linecap="round"/><path d="M71 25 L89 25 L80 37 Z" fill="#5d6877"/></svg>', 'Červená = vrtej, modrá = polož nebo šroubuj, šedá = ukazuje')])
TOOLBAG = '#5d6877'   # šedý sáček Nářadí – věci na víc fází
bags_html = '<div class="bagc">%s<b>Nářadí</b><span>vždy vrať</span></div>' % bag('', 4.4, TOOLBAG) + ''.join('<div class="bagc">%s<b>%s</b><span>%s</span></div>' % (bag(n, 4.4), t, tm) for n, t, tm in bags)
page('''
<div class="intro">
  <div class="intro-top">
    <div><h2>Než začneš</h2><p class="lead">Krmítko postavíš asi za 10–12 hodin práce, rozložených do 4 dnů – barva a lepidlo musí přes noc schnout. Všechny díly jsou v&nbsp;krabici – každá fáze má svůj sáček.</p></div>
  </div>
  <div class="intro-grid">
    <div class="blk"><h3>%s</h3>%s</div>
    <div class="blk"><h3>Pravidla stavitele</h3><div class="rules">%s</div></div>
  </div>
  <div class="blk"><h3>Sáčky</h3><div class="bags">%s</div></div>
  <div class="blk"><h3>Jak číst návod</h3><div class="howto">%s</div></div>
</div>''' % (TOOLS_H, tools_html, rules_html, bags_html, HOWTO))
PLUS_PAGE = pages[-1].replace(tools_html, tools_html_plus)

# ================================================================== PAGE 3 — DÍLY
wood = [('A', T_A(11, 9), 1, 'Dno', '300 × 220 mm', False), ('B', T_B(11, 4), 2, 'Dlouhá lišta', '240 × 20 × 20 mm', True),
        ('C', T_C(5.9, 4), 2, 'Krátká lišta', '160 × 20 × 20 mm', True), ('D', T_D(6, 8), 2, 'Štít', '130 × 205 mm', True),
        ('E', T_E(10.35, 9), 1, 'Střecha', '300 × %d mm' % E_W, False), ('F', T_F(10.14, 9), 1, 'Víko', '300 × %d mm' % F_W, False),
        ('G', T_G(4, 4), 30, 'Kotouček (výstupek)', 'ø20 × 10 mm (2 navíc)', True), ('H', T_H(4, 7), 1, 'Kolík H', 'ø8 × 60 mm + 1 z kotoučků', True),
        ('P', T_P(11, 7), 2, 'Plexi 3 mm', '240 × 110 mm', False)]
wood_html = ''.join('<div class="pcard"><span class="ltr">%s</span>%s<div class="pimg">%s</div><div class="pinfo"><b>%d×</b> %s<small>%s</small></div></div>' % (ltr, '<span class="pmake">vyrobíš</span>' if mk else '', img, cnt, nm, dim) for ltr, img, cnt, nm, dim, mk in wood)
hw = [(screw_svg(30, 3.5), '13×', 'Vrut 3,5 × 30 (3 náhradní)', 'lišty dna · nerez'),
      (screw_svg(40, 3.5), '14×', 'Vrut 3,5 × 40 (6 náhradních)', 'štíty a střecha · nerez'),
      (screw_svg(16, 3, 1.0, 'pan'), '22×', 'Vrut 3 × 16 (6 náhradních)', 'plexi a panty · nerez'),
      (icon('hinge', 3), '2×', 'Pant 25 × 40 mm', 'víko'),
      (icon('eye', 3), '2×', 'Očko se závitem', 'zavěšení')]
hw_html = ''.join('<div class="hw"><div class="hwimg">%s</div><div class="hwt"><b>%s</b> %s<small>%s</small></div></div>' % tuple(nbsp(x) if isinstance(x, str) and not x.startswith('<') else x for x in h) for h in hw)
mat = [(thumb([box(0, 140, 0, 20, 0, 20, 'wood2')], 5, 2), '2×', 'Hranolek 20 × 20, 50 cm', 'z jednoho uřežeš lišty B, z druhého C'),
       (thumb([cyl((0, 0, 0), (1, 0, 0), 10, 120, 'wood2')], 5, 2), '1×', 'Kulatina ø20, 50 cm', 'z ní uřežeš kotoučky G'),
       (thumb([cyl((0, 0, 0), (1, 0, 0), 4, 60, 'wood2')], 3, 1.4), '2×', 'Dřívko ø8 × 60', 'na kolík H, 1 náhradní (sáček 3)'),
       (icon('bit2', 3), '3×', 'Vrták ø2', '1 + 2 náhradní, je tenký a&nbsp;občas se zlomí (sáček Nářadí)'),
       (thumb([box(0, 300, 0, 75, 0, 18, 'wood2')], 3, 2), '6×', 'Odřezky desky', 'v krabici – podložky při vrtání a natírání'),
       (icon('string', 3), '2×', 'Šňůra 1 m', 'zavěšení – do každého očka jedna'),
              (icon('seeds', 3), '1×', 'Slunečnice 3 kg', 'ptačí menu (sáček 7 je na pytli)')]
mat_html = ''.join('<div class="hw"><div class="hwimg">%s</div><div class="hwt"><b>%s</b> %s<small>%s</small></div></div>' % tuple(nbsp(x) if isinstance(x, str) and not x.startswith('<') else x for x in m) for m in mat)
page('''
<div class="parts">
  <div><h2>Díly</h2><p class="lead">Rozměry dílů jsou v&nbsp;milimetrech. Písmeno dílu uvidíš v každém kroku. Díly se štítkem „vyrobíš“ uděláš s&nbsp;tátou podle návodu.</p>
    <div class="pgrid">%s</div></div>
  <div class="hwcol"><h3>Kování <span class="ruler-note">vruty jsou ve skutečné velikosti – polož je na obrázek</span></h3>
    <div class="hwgrid">%s</div>
    <h3 style="margin-top:1.6cqw">Materiál v krabici</h3>
    <div class="hwgrid">%s</div></div>
</div>''' % (wood_html, hw_html, mat_html))
import re as _re0
PLUS_DILY = _re0.sub(r'<div class="hw"><div class="hwimg">(?:(?!<div class="hw">).)*?Slunečnice 3&nbsp;kg.*?</small></div></div>', '', pages[-1], count=1, flags=_re0.S)   # sada PLUS jde do Anglie bez slunečnice
if PLUS_DILY == pages[-1]: raise SystemExit('PLUS: slunečnice na straně Díly nenalezena')

_real_page = page
# ================================================================== PAGE 4 — STEP 1 cutting plan
d = D2(-30, -30, 1280, 480, 76)
k = d.k
blanks = [('A', 0, 0, 300, 220), ('E', 390, 0, 300, E_W), ('F', 390, 250, 300, F_W), ('D', 780, 0, 130, 205), ('D', 1010, 0, 130, 205)]   # desky s odstupem (Jan: ať to dýchá)
for L, x, y, w, h in blanks:
    d.rect(x, y, w, h, '#F4D7A6', INKC, 0.18)
    d.circle(x + w / 2, y + h / 2, 1.8 * k, INKC, '#fff', 0.2)
    d.text(x + w / 2, y + h / 2 + 1, L, 2.2, '#fff', 800, halo=False)
    d.dim(x, y + h, x + w, y + h, str(w), off=16)
    d.dim(x + w, y, x + w, y + h, str(h), off=-22, tside=-1)   # číslo vpravo od kótovací čáry, ne přes desku
fig1 = d.svg()
chk = ''.join('<li><i></i><b>%s</b> %s</li>' % (a, b) for a, b in
              [('A', '300 × 220'), ('E', '300 × %d' % E_W), ('F', '300 × %d' % F_W), ('D', '130 × 205'), ('D', '130 × 205')])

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
fig2 = d.svg()


# ================================================================== PAGE 6 — STEPS 4,5
d = D2(-16, -38, 280, 146, 32)
k = d.k
d.rect(0, 0, 232, 24, '#F4D7A6', INKC, 0.18)
for i in range(1, 8):
    x = 232 - i * 12   # měřítko 1,2 jednotky/mm: kulatina ø20 = 24, kotouček 10 mm = 12
    d.line(x, -5, x, 29, RED, 0.18, (0.8, 0.45))
# velká jasná kóta 1 cm (10 mm) na prvním kotoučku
d.line(220, 26, 220, 44, BLUE, 0.1)
d.line(232, 26, 232, 44, BLUE, 0.1)
d.line(208, 38, 244, 38, BLUE, 0.14)
d.poly([(220, 38), (214, 35.5), (214, 40.5)], BLUE, BLUE, 0.02)
d.poly([(232, 38), (238, 35.5), (238, 40.5)], BLUE, BLUE, 0.02)
d.text(226, 55, '1 cm', 1.65, BLUE, 800)
d.text(0, -22, 'kulatina ø20', 1.35, '#56606e', 600, anchor='start', halo=False)
# kotoučky
for i in range(5):
    cx = 22 + i * 28
    d.add('<ellipse cx="%.1f" cy="86" rx="11" ry="11" fill="#F4D7A6" stroke="%s" stroke-width="%.2f"/>' % (cx, INKC, 0.15 * k))
    d.add('<path d="M%.1f 86 m-7.5 0 a7.5 7.5 0 0 1 15 0" fill="none" stroke="#E6C08A" stroke-width="%.2f"/>' % (cx, 0.06 * k))
d.add('<circle cx="22" cy="86" r="3.6" fill="#3b4250"/>')
d.circle(22, 66, 0.9 * k, INKC, '#fff', 0.12); d.text(22, 66.6, 'H', 1.0, '#fff', 800, halo=False)
d.add('<rect x="222.4" y="7.2" width="9.6" height="9.6" fill="#3b4250"/>')
fig4a = d.svg()

d = D2(-10, -10, 200, 100, 30)
k = d.k
d.poly([(0, 20), (60, 20), (60, 80), (0, 80)], '#F4D7A6', INKC, 0.15)
d.add('<path d="M110 20 H160 Q170 20 170 30 V80 H110 Z" fill="#F4D7A6" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"/>' % (INKC, 0.15 * k))
d.add('<path d="M160 20 Q170 20 170 30" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round"/>' % (BLUE, 0.45 * k))
d.line(70, 50, 98, 50, '#5d6877', 0.3)
d.poly([(100, 50), (95, 46), (95, 54)], '#5d6877', '#5d6877', 0.05)
fig5b = d.svg()
sand = '<div class="sandrow">%s<b>hrubá</b><span class="arr">→</span>%s<b>jemná</b></div>' % (icon('sponge', 5.5), icon('sponge', 5.5))

# ================================================================== PAGE 7 — STEP 6 rims

# ================================================================== PAGE 8 — STEP 7 gables

# ================================================================== PAGE 9 — STEP 8 plexi
# pohled zepředu: plexi y 0..120, mezera 16, dno 136..154

# ================================================================== PAGE 10 — STEPS 9,10


# ================================================================== PAGE 11 — STEPS 11,12
# krok 13 jako dvě přiblížení (jako zoom v návodech stavebnic)
# 1: kde vrtat – celé krmítko, fialová značka + šipka (vrtačka je ikona v rohu)
# 2: kolík H do díry + provázek k očku na čele štítu


# ================================================================== PAGE 12 — STEPS 13,14

# ================================================================== PAGE 13 — STEP 15 fill & hang
sol = full(painted=True, with_seeds=True, with_hinges=True)
sol = sol + _EYS
rope = []
eyeL, eyeR = eye_top(0, -1), eye_top(300, 1)
apex = (150, 110, RIDGE_TOP + 150)
ov = rope + _EYO + [{'t': 'path', 'pts': [eyeL, (eyeL[0], eyeL[1], RIDGE_TOP + 205)], 'col': '#8B5A2B', 'w': 0.28},   # šňůra visí svisle – víko jde otevřít mezi ní
             {'t': 'path', 'pts': [eyeR, (eyeR[0], eyeR[1], RIDGE_TOP + 205)], 'col': '#8B5A2B', 'w': 0.28}]
_br = [(eyeL[0] - 90, eyeL[1], RIDGE_TOP + 212), (150, eyeL[1], RIDGE_TOP + 208), (eyeR[0] + 90, eyeR[1], RIDGE_TOP + 212)]
ov.insert(0, {'t': 'path', 'pts': _br, 'curve': True, 'col': '#6B4A2B', 'w': 1.4})
ov.insert(0, {'t': 'path', 'pts': _br, 'curve': True, 'col': INKC, 'w': 1.75})   # obrys větve
def _brz(x):   # výška osy větve (kvadratická Bézierova křivka _br) v místě x
    t = (x - _br[0][0]) / (_br[2][0] - _br[0][0])
    return (1 - t) ** 2 * _br[0][2] + 2 * t * (1 - t) * _br[1][2] + t ** 2 * _br[2][2]
for _e in (eyeL, eyeR):
    _zb = _brz(_e[0])
    for _dx in (-3.5, 2.5):   # šňůra 2× omotaná kolem větve: dva šikmé závity přes větev
        ov.append({'t': 'path', 'pts': [(_e[0] + _dx - 3, _e[1], _zb - 9), (_e[0] + _dx + 3, _e[1], _zb + 9)], 'col': INKC, 'w': 0.5})
        ov.append({'t': 'path', 'pts': [(_e[0] + _dx - 3, _e[1], _zb - 9), (_e[0] + _dx + 3, _e[1], _zb + 9)], 'col': '#B07A45', 'w': 0.3})
    if _e is eyeL: continue   # očko x=0 (v obrázku vpravo) schovává roh střechy – uzel by se kreslil přes roh; šňůra za roh jen zajde
    for _dz in (1.5, 6):   # dvojitý uzel těsně nad kroužkem očka (menší, ať je očko vidět)
        ov.append({'t': 'path', 'pts': [(_e[0] - 3, _e[1], _e[2] + _dz - 1), (_e[0] + 3, _e[1], _e[2] + _dz + 1)], 'col': INKC, 'w': 0.55})
        ov.append({'t': 'path', 'pts': [(_e[0] - 3, _e[1], _e[2] + _dz - 1), (_e[0] + 3, _e[1], _e[2] + _dz + 1)], 'col': '#B07A45', 'w': 0.32})
    ov.append({'t': 'path', 'pts': [(_e[0] + 2.5, _e[1], _e[2] + 3), (_e[0] + 7, _e[1], _e[2] + 8)], 'col': INKC, 'w': 0.4})
    ov.append({'t': 'path', 'pts': [(_e[0] + 2.5, _e[1], _e[2] + 3), (_e[0] + 7, _e[1], _e[2] + 8)], 'col': '#B07A45', 'w': 0.22})   # krátký konec uzlu nahoru (nezakrývá očko)
fig15 = render(sol, az=35, el=24, overlays=ov, max_w=42, max_h=41, pad=6, extra_pts=[(_br[0][0] - 12, _br[0][1], _br[0][2] + 8), (_br[2][0] + 12, _br[2][1], _br[2][2] + 8)])
tips = [('seeds', 'Co do bistra', 'Černá slunečnice nebo kvalitní směs semínek, sušení červíci. Lojovou kouli pověs zvlášť – jen když mrzne a&nbsp;bez síťky. Žádný chleba ani nic soleného.'),
        ('square', 'Kam pověsit', '1,5–2 m vysoko a&nbsp;2–3 m od keře – ptáci uletí, ale kočka se nemá kde schovat. Blízké okno přelep proužky nebo puntíky.'),
        ('clock', 'Doplňuj a čisti', 'Dosypej na větvi: vytáhni kolík a&nbsp;odklop víko. Každý týden vymeť slupky a&nbsp;mokré zrní, jednou za měsíc vydrhni horkou vodou. Nemocný, načepýřený pták? Na 2 týdny přestaň krmit a&nbsp;krmítko vyčisti. Po čištění si umyj ruce.')]
tips_html = ''.join('<div class="tip">%s<div><b>%s</b><span>%s</span></div></div>' % (icon(i, 3.6), a, b) for i, a, b in tips)

page = _real_page
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kroky.py'), encoding='utf-8').read())

# ================================================================== PAGE 14 — HOTOVO (fotka, kdo přiletěl, Ptačí hodinka)
_seven = [(sp, nm) for sp, nm, short, _ in CARDS.values()]
mini = render(full(painted=True, with_seeds=True, with_hinges=True) + _EYS1, az=35, el=27, max_w=34, max_h=30, pad=6, overlays=_EYO1)
_bonus = ['Vrabec domácí', 'Pěnkava obecná', 'Stehlík obecný', 'Dlask tlustozobý', 'Sýkora uhelníček']
page('''
<div class="done2">
  <div class="d2-l">
    <div class="eyebrow">Stavba dokončena</div>
    <h2 class="big">Hotovo!</h2>
    <div class="mini2">%s</div>
    <div class="sign2">
      <div><span>Postavili</span><i></i></div>
      <div><span>Hotovo dne</span><i></i></div>
      <div><span>První host přiletěl</span><i></i></div>
    </div>
  </div>
  <div class="d2-r">
    <div class="d2box"><div class="d2ic">%s</div><div><b>Podepiš své dílo</b><span>Otevři víko a&nbsp;na štít uvnitř, nahoru pod střechu, napiš tužkou své jméno a&nbsp;rok. Kdykoli víko otevřeš, uvidíš, kdo krmítko postavil.</span></div></div>
    <div class="d2box"><div class="d2ic">%s</div><div><b>Kartička na parapet</b><span>V&nbsp;sáčku 7 máš kartičku s&nbsp;ptáky. Dej si ji k&nbsp;oknu, zaškrtávej, kdo přiletěl, a&nbsp;napiš datum první návštěvy.</span></div></div>
    <div class="d2box"><div class="d2ic">%s</div><div><b>Ptačí deník</b><span>Na další straně je deník. Několikrát týdně se podívej z&nbsp;okna a&nbsp;zapiš, kdo přiletěl a&nbsp;jaké bylo počasí.</span></div></div>
  </div>
</div>''' % (mini, icon('pencil', 4.6), birdsp('konadra', 4.6, rel=False), icon('paper', 4.6)), cls='p-done')




# ================================================================== PTAČÍ DENÍK
_wx = {'sun': '<svg viewBox="0 0 20 20" style="width:1.8cqw"><circle cx="10" cy="10" r="4.5" fill="#F7D117" stroke="#1d2430" stroke-width="1.2"/><path d="M10 1.5v3M10 15.5v3M1.5 10h3M15.5 10h3M4 4l2 2M14 14l2 2M4 16l2-2M14 6l2-2" stroke="#1d2430" stroke-width="1.2" stroke-linecap="round"/></svg>',
       'snow': '<svg viewBox="0 0 20 20" style="width:1.8cqw"><path d="M10 2v16M3 6l14 8M3 14l14-8" stroke="#0B5CAD" stroke-width="1.6" stroke-linecap="round"/></svg>',
       'cloud': '<svg viewBox="0 0 20 20" style="width:1.8cqw"><path d="M5 15h10a3.5 3.5 0 0 0 0-7 5 5 0 0 0-9.5 1.5A3 3 0 0 0 5 15z" fill="#fff" stroke="#1d2430" stroke-width="1.2"/></svg>'}
_rows = ''.join('<tr><td></td><td>%s%s%s</td><td></td><td></td><td></td></tr>' % (_wx['sun'], _wx['cloud'], _wx['snow']) for _ in range(11))
page(nbsp('''
<div class="diary">
  <h2>Ptačí deník</h2>
  <p class="lead">Několikrát týdně se podívej z okna na krmítko. Zakroužkuj počasí a zapiš, kdo přiletěl.</p>
  <table class="dtab"><thead><tr><th>Datum</th><th>Počasí</th><th>Mráz? ano/ne</th><th>Kolik ptáků najednou</th><th>Kdo přiletěl</th></tr></thead><tbody>%s</tbody></table>
  <div class="dq">
    <div><b>Otázka:</b> Kdy přiletělo nejvíc ptáků? Byl ten den mráz nebo sníh?</div>
    <div><b>Pokus:</b> Kdo je šéf bistra? Pozoruj, kdo koho od krmítka odhání.</div>
    <div><b>Na jaře:</b> V dubnu krmítko vyčisti a ulož do sucha. Koňadra a&nbsp;modřinka teď potřebují budku na hnízdění.</div>
  </div>
</div>''') % _rows, cls='p-diary')

# ================================================================== DIPLOM
page('''
<div class="diploma">
  <div class="dp-in">
    <div class="dp-birds">%s</div>
    <div class="eyebrow">Diplom</div>
    <h2>Mistr stavitel<br>Ptačího bistra</h2>
    <p>Postavil(a) vlastníma rukama krmítko pro ptáky a&nbsp;pomáhá jim přečkat zimu.</p>
    <div class="dp-sign"><div><i></i><span>Stavitel (jméno)</span></div><div><i></i><span>Datum</span></div><div><i></i><span>Pomocník – táta (podpis)</span></div></div>
  </div>
</div>''' % ''.join(birdsp(sp, 14) for sp, _ in _seven), cls='p-diploma')

# ================================================================== KARTIČKA NA PARAPET (samostatně, 2× A5 na A4)
KTRAIT = {'konadra': 'černá „kravata“ na žlutém bříšku', 'strakapoud': 'černobílý, pod ocasem červený',
          'hyl': 'sameček: červená hruď, černá čepička', 'vrabec': 'hnědá čepička, černá skvrna na tváři',
          'brhlik': 'černý proužek přes oko, leze i&nbsp;hlavou dolů', 'modrinka': 'modrá čepička, žluté bříško',
          'zvonek': 'zelenožlutý, žlutý proužek na křídle'}
_kli = ''.join('<li><i></i>%s<div><b>%s</b><span>%s</span></div><em>poprvé:</em></li>' % (birdsp(sp, 5.2, rel=False), nm, KTRAIT[sp]) for sp, nm in _seven)
_kb = ''.join('<span><i></i>%s</span>' % nbsp(nm) for nm in _bonus)
_kc = ('<div class="kc"><div class="kc-h"><b>Kdo k nám chodí na oběd</b><span>Zaškrtni a&nbsp;napiš, kdy přiletěl poprvé.</span></div>'
       '<ul>%s</ul><div class="kc-b"><b>Chodí taky:</b>%s</div><div class="kc-f">Ptačí bistro · krmítko postavil(a): <i></i></div></div>') % (_kli, _kb)
page('<div class="kcards">%s%s</div>' % (_kc, _kc), cls='p-card')

# ================================================================== PAGE 15 — ŠTÍTKY (pro dárce)
# Štítky jen s číslem a názvem fáze – obsah je překvapení. Co do kterého sáčku patří, je v NAKUPNI-SEZNAM.md („Co patří do kterého sáčku“).
labels = [(0, 'Nářadí', 'vracej sem po každé fázi')] + [(n, t, tm) for n, t, tm in bags]
lab_html = ''.join('<div class="label lab1">%s<div><b>%s</b><span>%s</span></div></div>' % (bag(n, 9) if n else bag('', 9, TOOLBAG), ('Sáček&nbsp;%d' % n) if n else 'Sáček', t) for n, t, _ in labels)
page('''
<div class="labels-pg">
  <div class="lab-h"><h2>Štítky na sáčky</h2><p class="lead">Pro dárce, 1 list na sadu. Vystřihni a nalep na sáčky – obsah je překvapení, co kam patří, je v nákupním seznamu.</p></div>
  <div class="labels">%s</div>
</div>''' % lab_html, cls='p-labels')

# ================================================================== SHOPPING (screen only)
shop = [
    ('Dřevo (Hornbach / Bauhaus / OBI s přířezem)', [('Spárovka smrková Premium 18 × 300 × 1200 mm', '365 Kč', 'Jen příčné řezy: A 300 × 220 · E 300 × 185 · F 300 × 170 · pás 205 mm na 2× D 130 × 205. Zbytek (asi 40 cm) nech napříč rozříznout na 5 odřezků 75 × 300 – s úzkým pásem od D je to 6 podložek při vrtání a natírání. Premium má méně suků než Standard.'),
               ('Hranolek napojovaný 20 × 20 × 2000 mm, smrk', '125 Kč', 'Nařež na 4× 50 cm – do krabice patří 2 kusy (z jednoho lišty B, z druhého C), hranolek tedy stačí na 2 sady. Celý hranolek by se do krabice nevešel.'),
               ('Tyč kulatá ø20 × 1000 mm, buk', '75 Kč', '30 kotoučků.'),
               ('Tyč kulatá ø8 × 1000 mm, buk', '21 Kč', 'Uřízni 2× 60 mm: zajišťovací kolík víka a 1 náhradní (z 1 m je asi 15 kolíků).')]),
    ('Plexi (e-shop s řezáním na míru)', [('Plexisklo akrylátové (PMMA) lité, čiré 3 mm, 2× 240 × 110', '≈ 100 Kč', 'Musí být čiré, ať je vidět, kolik zbývá zrní (Hornbach má 3mm akrylát jen kouřový a opálový). Celou desku 1020 × 1010 nech v e-shopu (Dencop) rovnou nařezat na 16 kusů – vystačí na 7 sad i se 2 náhradními. Akrylát venku nežloutne.')]),
    ('Kování (3 druhy vrutů – nerez A2)', [('Vrut 3,5 × 30, zápustná hlava, nerez A2, 13 ks (balení 100 ks)', '100 Kč', 'Všechny vruty se předvrtávají ø2, takže stačí obyčejný nerezový vrut do dřeva. Jen na lišty dna (10×) + 3 náhradní. Delší vrut by z lišty vylezl.'),
                ('Vrut 3,5 × 40, zápustná hlava, nerez A2, 14 ks', '', 'Štíty ke dnu (4×) a střecha ke štítům (4×) – drží celé krmítko + do sáčku 5 i 6 po 3 náhradních (7 + 7).'),
                ('Vrut 3 × 16, půlkulatá hlava, nerez A2, 22 ks (balení 40 ks)', '44 Kč', 'Plexi (8×) i panty (8×) + do sáčku 5 i 6 po 3 náhradních (11 + 11). Delší vrut by u pantu prošel víkem skrz.'),
                ('Kloubový závěs (pant) 25 × 40 mm, pozinkovaný, 2 ks', '2× 13 Kč', 'Užší pant se vejde na 18mm hranu střechy; v nerezu je až 35 × 50.'),
                ('Očko se závitem zavřené 30, pomosazené, 2 ks (Mekr\'s, balení 10 ks)', '27 Kč', 'Díra je předvrtaná 27 mm hluboko – delší závit by se nedotáhl. Krmítko na očkách visí.')]),
    ('Lepení, barvy a pomůcky', [                                 ('Lepidlo Mamut Glue High Tack 25 ml (MS polymer), 1 tuba', '68 Kč', 'Na 27 výstupků a kolík stačí jedna malá tuba s rezervou. Drží i na natřeném dřevě a venku.'),
                 ('Houba brusná hrubá + jemná, 2 ks', '2× 22 Kč', 'Hrubá (zrnitost 80) na dřevo, jemná (120) na hrany plexi a kolík.'),
                 ('Pokosnice plastová 285 × 60 mm', '55 Kč', 'Na přesné řezy 90° – lišty i kotoučky.'),
                 ('Japonská pilka oboustranná, list 150 mm (BAT nářadí)', '179 Kč', 'Dětská pilka, řeže tahem – stačí málo síly a nevzpříčí se. Hrana se dvěma řadami zubů řeže napříč vlákny (všechny řezy v návodu), hrana s jednou řadou podél vláken. Nemá hřbet, takže v pokosnici dořízne až na dno.'),
                 ('Tesařská tužka, 1 ks', '17 Kč / 3 ks', ''),
                 ('Maskovací páska 48 mm', '69 Kč', 'Na přilepení šablon a držení kotoučků při barvení.'),
                 ('Hřebík 3 × 80 mm (důlčík), 2 ks', '≈ 4 Kč', 'Na důlky skrz šablony (důlek je vidět i po 2 vrstvách barvy); druhý je náhradní.'),
                 ('Krycí barva na dřevo, míchaná, 0,75 l, 3 odstíny', '≈ 3× 335 Kč', 'Tlumené odstíny namíchané v Hornbachu (Krycí barva na dřevo Plus HORNBACH MIX, vodou ředitelná, hedvábně matná): rezedová (šalvějová) zelená (RAL 6011), citronově žlutá (RAL 1012, v návodu „žlutá“), měděně hnědá (RAL 8004, v návodu „červená“). Barva nesmí zmrznout. Na jedno krmítko i s rezervou asi 140 ml červené, 120 ml zelené a 70 ml žluté – rozlij do dóz 150 ml se šroubovacím víčkem.'),
                 ('Sada štětců univerzálních, 3 ks', '90 Kč', ''),
                 ('Vrták HSS ø2, 3 ks (Alpen DIN 338 RN, balení 10 ks)', '113 Kč / 10 ks', 'Předvrtává se jím 36 dírek do dřeva; tenký vrták se občas zlomí – 1 hlavní + 2 náhradní.'),
                 ('Balení a tisk: 8 papírových sáčků se zipem, 5 malých zip sáčků na vruty, krabice, papír', '≈ 160 Kč + tisk', 'Sáčky: neprůhledný kraft doypack 3000 ml (250 × 340 + dno 130), na 7 fází a nářadí stejný. Krabice: pětivrstvá klopová 600 × 400 × 300 mm. Polep krabice na celoplošnou samolepku A4 (Ptaci-bistro-krabice.pdf), štítky sáčků a dóz taky na samolepku. Návod 54× A4 matný 120–160 g, šablony 3× A3 + 3× A4, kartička na tvrdší A4.')]),
    ('Ptačí menu', [('Slunečnice černá 3 kg', '139 Kč', 'Vystačí na cca 2 plnění zásobníku.'),
                    ('Šňůra na prádlo 3 mm, 2 m', '85 Kč / 20 m', 'Rozstřihni na 2× 1 m. Na slunci po pár letech zkřehne – pak ji vyměň.')]),
    ('Nářadí od táty (není v balení)', [
        ('Svinovací metr', '—', ''),
        ('Vrták do dřeva ø8 a vrták do kovu ø4', '≈ 150–250 Kč', 'ø4 do kovu se použije na dřevo (průchozí díry) i na plexi – vrták do dřeva by plexi mohl prasknout.'),
        ('Šroubovák PH2 a malý PH1 (na vruty 3 × 16), nůžky, kladívko', '—', ''),
        ('Noviny nebo igelit pod natírání, staré oblečení', '—', ''),
        ('Akuvrtačka', '—', 'Bez ní to jde ruční vrtačkou, ale díry ø8 budou dřina.')]),
]
shop_html = ''
for grp, rows in shop:
    shop_html += '<h3>%s</h3><table><tbody>%s</tbody></table>' % (grp, ''.join('<tr><td><b>%s</b>%s</td><td class="q">%s</td></tr>' % (a, ('<small>%s</small>' % c) if c else '', b) for a, b, c in rows))

SHOP = '''
<section class="shop no-print" id="nakup">
  <div class="shop-in">
    <div class="eyebrow">Jen pro tebe · netiskne se</div>
    <h2>Nákupní seznam a&nbsp;balení</h2>
    <p class="lead">Všechno seženeš v hobbymarketu (Hornbach, Bauhaus, OBI) a v železářství. Materiál rozděl do 7 sáčků fází a šedého sáčku Nářadí podle seznamu „Co patří do sáčků“ níže; štítky (Ptaci-bistro-stitky.pdf) mají jen číslo a název, obsah je překvapení. Desky, 2 hranolky, kulatina, odřezky a pokosnice jsou volně v krabici, sáčky na nich. Pár vrutů je navíc – jako náhradní díl u stavebnice.</p>
    <div class="total"><b>≈ 2 200 Kč</b><span>na jedno krmítko při výrobě 7 sad naráz (barvy, vruty a vrtáky se dělí); jedno samotné vyjde kvůli celým balením asi na 3 000 Kč</span></div>
    <p>Desky nech nařezat na obdélníky v prodejně. Doma se řežou štíty do špičky, lišty a 30 kotoučků – to je ruční práce akorát pro pokosnici a japonskou pilku z balení. Vrtání, broušení, sestavení, výstupky a barvy jsou celé na staviteli.</p>
    <p>S nerezovými vruty a dvěma vrstvami venkovní barvy vydrží krmítko venku roky. Jednou za 2–3 roky přetři střechu.</p>
    %s
    <h3>Co patří do sáčků</h3>
    <ul>__PACK__</ul>
    <h3>Tisk</h3>
    <p>Tiskni na A4 na šířku, měřítko <b>100&nbsp;%%</b> / „skutečná velikost“ (ne „přizpůsobit stránce“ ani „tisknutelná oblast“ – bílý proužek na kraji stránek je v pořádku) – jinak nebudou sedět vruty 1 : 1 na straně Díly ani měrky na vrták v&nbsp;krocích 7, 16 a&nbsp;60. Šablony tiskni taky na 100 %%: soubor Ptaci-bistro-sablony-A4.pdf (D, P, S) na A4, Ptaci-bistro-sablony-A3.pdf (A, E, F) na A3 (v copy centru pár korun). Šablony se neořezávají – děti je vystřihnou po tlusté čáře až v daném kroku. Každý list vlož do svého sáčku – číslo sáčku je v jeho rohu. Na každém listu je kontrolní pruh 100 mm, přeměř ho. Hezky vypadá na matném papíře 120–160 g v kroužkové vazbě na horní dlouhé straně, tiskni jednostranně (54 listů). Štítky na sáčky jsou v samostatném souboru Ptaci-bistro-stitky.pdf, kartička s&nbsp;ptáky v&nbsp;Ptaci-bistro-karticka.pdf (na tvrdší papír, 2 kartičky na A4, rozstřihni). Polep krabice je v&nbsp;Ptaci-bistro-krabice.pdf: tiskni na celoplošnou samolepku A4, ořízni po čárkované čáře (280 × 190 mm) a nalep na jednu horní klopu krabice.</p>
  </div>
</section>''' % shop_html
PACK = [('Volně v krabici', 'desky A, E, F, 2× D, 2 hranolky 20 × 20 × 50 cm, kulatina ø20 × 50 cm, 6 odřezků desky, pokosnice a japonská pilka'),
        ('Sáček Nářadí (šedý štítek)', 'maskovací páska, tesařská tužka, 2 brusné houbičky (hrubá + jemná), 2 hřebíky 3 × 80 (důlčík, 1 náhradní), 3 vrtáky ø2 (2 náhradní), lepidlo Mamut; sada PLUS navíc metr, vrták do dřeva ø8 a vrták do kovu ø4'),
        ('Sáček 1 · Řezání', 'šablona D (A4)'),
        ('Sáček 2 · Šablony a vrtání', 'šablony A, E, F (A3)'),
        ('Sáček 3 · Barvy a výstupky', '3 dózy barvy, sada 3 štětců, 2 kolíky ø8 × 60'),
        ('Sáček 4 · Dno', 'vruty 3,5 × 30 (13×, z toho 3 náhradní)'),
        ('Sáček 5 · Zásobník', '2× plexi 240 × 110, šablony P a S (A4), vruty 3,5 × 40 (7×) a 3 × 16 (11×), v obou po 3 náhradních'),
        ('Sáček 6 · Střecha', '2 panty 25 × 40, 2 očka se závitem, vruty 3,5 × 40 (7×) a 3 × 16 (11×), v obou po 3 náhradních'),
        ('Sáček 7 · Ptačí menu', '2 šňůry po 1 m a kartička s ptáky; sáček přilep na pytel slunečnice 3 kg (sada PLUS bez slunečnice)')]
SHOP = SHOP.replace('__PACK__', ''.join('<li><b>%s:</b> %s</li>' % (h, nbsp(t)) for h, t in PACK))

# ================================================================== ŠTÍTKY NA DÓZY (barvy) – 7 sad
_jars = [('#758264', 'Zelená', 'dno A a lišty B, C'), ('#E0B33E', 'Žlutá', 'štíty D'), ('#925948', 'Červená', 'střechu E, víko F, kotoučky G (i hlavičku kolíku H)')]
_jl = ''
for _ in range(7):
    for col, nm, use in _jars:
        _jl += ('<div class="jar"><i style="background:%s"></i><div><b>%s barva</b><span>na %s</span>'
                '<small>Neřeď, jen zamíchej. Štětec hned umyj vodou a&nbsp;mýdlem. Chraň před mrazem.</small></div></div>' % (col, nm, nbsp(use)))
page('''
<div class="labels-pg">
  <div class="lab-h"><h2>Štítky na dózy</h2><p class="lead">Pro dárce. 7 sad po 3 barvách. Vystřihni a nalep na dózy.</p></div>
  <div class="jars">%s</div>
</div>''' % _jl, cls='p-labels p-jars')

# ================================================================== PRO TÁTU – PŘEČTI PRVNÍ (samostatný list)
page(nbsp('''
<div class="tata">
  <div class="tt-h"><h2>Pro tátu – přečti první</h2><p class="lead">„Táta“ v návodu je kdokoli dospělý, kdo staví s dítětem. Dítě čte návod a dělá, ty pomáháš: držíš díly a hlídáš pilu i vrtačku. Kde je štítek S TÁTOU, dělejte krok spolu. S dítětem, které ještě nečte, viz druhá strana.</p></div>
  <div class="tt-grid">
    <div class="tt"><h3>Nachystej z domova</h3><ul>
      <li>Akuvrtačka (bez příklepu), vrták do dřeva ø8 dlouhý aspoň 11&nbsp;cm, vrták do kovu ø4 (vrtáky ø2 jsou v&nbsp;sáčku Nářadí)</li>
      <li>Křížový šroubovák PH2 a&nbsp;malý PH1 (na vruty 3 × 16), metr, kladívko, nůžky (pokosnice a&nbsp;japonská pilka jsou v&nbsp;krabici)</li>
      <li>Noviny nebo igelit pod natírání a staré oblečení na barvení</li>
      <li>Šablony jsou vytištěné v sáčcích 1, 2 a 5 – kontrolní pruh na nich má mít přesně 100 mm</li>
      <li>Měrky na vrták v krocích 7, 16 a 60 jsou 1 : 1 jen při tisku návodu na 100&nbsp;%. Kontrola: vrut na straně 4 musí sednout na obrázek. Jinak pásku odměř metrem (8 / 27 / 58 mm).</li></ul></div>
    <div class="tt"><h3>Plán na 4 dny (třeba přes svátky)</h3><ul>
      <li><b>Den 1:</b> fáze 1–2 – řezání, šablony a vrtání</li>
      <li><b>Den 2:</b> fáze 3 do kroku 29 – natírání (začni dopoledne, 2 vrstvy), přes noc schne</li>
      <li><b>Den 3:</b> ráno kroky 30–32 – nalep kotoučky (2 hodiny schnou), pak fáze&nbsp;4–6 – dno, zásobník, střecha; poslední kotoučky přes noc</li>
      <li><b>Den 4:</b> fáze 7 – nasypat a pověsit. Ptáci krmítko objeví za pár dní, proto ho pověs aspoň týden před Ptačí hodinkou (8.–10.&nbsp;ledna 2027).</li>
      <li>Barva je do druhého dne suchá. Kotoučky natři 2. den, 3. den ráno je nalep – lepidlo drží za 2 hodiny.</li></ul></div>
    <div class="tt"><h3>Kde se nejčastěji chybuje</h3><ul>
      <li>Plexi vrtej jen vrtákem do kovu ø4, pomalu, s odřezkem pod ním. Hřebíkem do plexi neťukej – praskne.</li>
      <li>Velké vruty 3,5 × 30 (lišty) a 3,5 × 40 (štíty, střecha) šroubuj, až se hlava schová do dřeva (jinak v&nbsp;kroku 65 nedosedne kotouček). Malé 3 × 16 (plexi, panty) jen dokud hlava nedosedne – jinak plexi praskne nebo se vrut protočí.</li>
      <li>Páska na vrtáku hlídá hloubku – vrtej, dokud se nedotkne dřeva.</li>
      <li>Natírej a lep v teple (nad 10 °C), ne v zimní garáži – jinak barva ani lepidlo nezaschnou včas.</li>
      <li>Vrták ø2 je tenký: nízké otáčky, rovně, netlač (v&nbsp;sáčku Nářadí jsou 3).</li>
      <li>Japonská pilka řeže tahem – netlač, jen táhni.</li>
      <li>Než vyvrtáš díru pro kolík, vyzkoušej, že se víko lehce otevře a samo zavře.</li></ul></div>
    <div class="tt"><h3>Rychlé záchrany</h3><ul>
      <li><b>Protočený vrut:</b> do díry dej třísku nebo sirku s lepidlem a zašroubuj znovu.</li>
      <li><b>Kolík drhne:</b> obrus dřívko jemnou houbičkou a přejeď tužkou.</li>
      <li><b>Kolík se zlomí:</b> do konce zbytku kulatiny vyvrtej díru ø8 jako v krocích 7–9, uřízni z něj nový kotouček (krok 10) a nalep do něj náhradní dřívko ze&nbsp;sáčku&nbsp;3.</li>
      <li><b>Víko drhne:</b> povol vruty pantů o čtvrt otáčky, posuň víko a dotáhni.</li>
      <li><b>Barva:</b> chraň dózy před mrazem – zmrzlá barva se už nedá použít.</li></ul></div>
  </div>
</div>'''), cls='p-tata')

# 2. strana listu Pro tátu: s malým dítětem (4–6 let) – návod je psaný pro 6–12 let
page(nbsp('''
<div class="tata">
  <div class="tt-h"><h2>S malým dítětem (4–6 let)</h2><p class="lead">Návod je psaný pro děti od 6 do 12 let, které si ho samy čtou. S menším dítětem stavte podle stejného návodu – čteš ho ty a nudnější část si můžeš udělat sám předem.</p></div>
  <div class="tt-grid">
    <div class="tt"><h3>Předem sám (jestli chceš)</h3><ul>
      <li><b>Fáze 1 a 2, kroky 1–20:</b> řezání lišt a kotoučků, šablony a vrtání. Asi 4 hodiny, klidně večer.</li>
      <li>Jen ťukání hřebíkem do značek na šablonách (kroky 12, 14, 19 a 20) mu nech – malé to baví.</li>
      <li>Hotové díly polož na stůl podle písmen – malý je pak pozná podle obrázků.</li></ul></div>
    <div class="tt"><h3>Spolu od kroku 21</h3><ul>
      <li><b>Malý:</b> natírá štětcem, lepí kotoučky, brousí houbičkou, ťuká hřebíkem, dotahuje poslední otáčky vrutů, sype zrní a podepíše se na štít.</li>
      <li><b>Ty:</b> vrtáš, držíš díly a šroubuješ – štítek S&nbsp;TÁTOU platí dvojnásob.</li>
      <li>Malý ještě nečte – návod čteš ty. Ukaž mu obrázek kroku a řekni, co teď spolu uděláte. Obrázky jsou kreslené tak, aby se daly pochopit i bez čtení.</li></ul></div>
    <div class="tt"><h3>Krátce a s radostí</h3><ul>
      <li>Sezení po 20–30 minutách. Natírání a lepení stejně schne přes noc, takže si stavbu klidně rozložte do týdne.</li>
      <li>Co malého nebaví, udělej sám a ukaž mu výsledek – hlavní je, že krmítko staví „on“.</li>
      <li>Nejlepší na konec: nasypat zrní, pověsit a z okna čekat na první ptáky s kartičkou v ruce.</li></ul></div>
    <div class="tt"><h3>Bezpečnost</h3><ul>
      <li>Vruty, očka, kotoučky a kolík jsou malé díly – ukládej je zpátky do sáčku, ať nejdou do pusy.</li>
      <li>Pila, vrtačka, nůžky na šablony a lepidlo zůstávají u tebe. Lepidlo nanášej ty, malý kotouček jen přitiskne.</li>
      <li>Barvy jsou na vodní bázi – staré tričko, pod stůl noviny a po práci umýt ruce.</li></ul></div>
  </div>
</div>'''), cls='p-tata p-tata2')


# ================================================================== CSS / HTML
CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'style.css')).read()
from birds import BIRD_CSS
CSS += BIRD_CSS
# postup končí na stránce „Hotovo!“ (100 %); štítky pro dárce už ukazatel nemají
DONE = next(i for i, pg in enumerate(pages) if 'class="done2"' in pg)
LAST = DONE - 1   # poslední stavební krok = krmítko hotové
FIRST = next(i for i, pg in enumerate(pages) if 'class="ph"' in pg or 'p-bird' in pg)   # první stránka s fází = krok 1 = start
import re as _re
def _prog(i, pg):
    if i >= DONE or i < FIRST:   # příprava (úvod, díly), Hotovo a štítky se do postupu nepočítají
        return _re.sub(r'<div class="prog">.*?</div>', '<div class="prog prog-off"></div>', pg, flags=_re.S)
    v = 100 * (i - FIRST) / (LAST - FIRST)
    pg = pg.replace('width:__P%d__%%' % (i + 1), 'width:%.1f%%' % v)
    return pg.replace('left:__P%d__%%' % (i + 1), 'left:%.1f%%' % min(max(v, 1.2), 98.5))   # sýkorka na konci nesmí vypadnout z lišty (98,5 = prsty na konci pruhu)
pages = [_prog(i, pg) for i, pg in enumerate(pages)]
# ================================================================== DOPIS K DÁRKU (samostatný list navrch krabice; Ptačí hodinka je tady, ne na konci)
page(nbsp('''
<div class="dopis">
  <div class="dp-l">%s<div class="dp-b">%s</div></div>
  <div class="dp-r">
    <div class="eyebrow">Gratulujeme!</div>
    <h2>Tohle krmítko si<br>postavíte sami</h2>
    <p>V&nbsp;krabici je Ptačí bistro – krmítko pro ptáky. Zatím je to hromádka prkének, vrutů a&nbsp;barev. Postavíš ho s&nbsp;tátou podle návodu, krok za krokem: budeš řezat, vrtat, natírat a&nbsp;šroubovat.</p>
    <p>Nespěchejte. Stavba zabere pár odpolední – barva a&nbsp;lepidlo musí přes noc schnout. Dělejte to po kouscích, kdy vás to baví. Táta si nejdřív přečte list Pro tátu.</p>
    <div class="hodinka"><b>Zkuste to stihnout do Ptačí hodinky 8.–10. ledna 2027</b><span>Celé Česko tehdy hodinu pozoruje ptáky na krmítkách a&nbsp;posílá ornitologům, kdo přiletěl (ptacihodinka.birdlife.cz). Pověste krmítko aspoň týden předem, ať ho ptáci stihnou objevit. A&nbsp;když to nestihnete? Nic se neděje – ptáci chodí na krmítko celou zimu.</span></div>
    <p class="dp-end">Užijte si to spolu – a&nbsp;ať k&nbsp;vám chodí spousta ptáků!</p>
  </div>
</div>''') % (mini, ''.join(birdsp(sp, 6, rel=False) for sp in ('konadra', 'modrinka', 'brhlik', 'hyl'))), cls='p-dopis')
pages.insert(0, pages.pop())   # na webu úplně nahoře, před obálkou (v krabici leží navrchu)
# ================================================================== POLEP KRABICE (celoplošná samolepka A4, ořez 280 × 190 mm – vejde se na klopu krabice 600 × 400)
page('''
<div class="bx">
<div class="cover">
  <div class="cv-l">
    <div class="eyebrow">Stavebnice ze dřeva</div>
    <h1>Ptačí<br>bistro</h1>
    <p class="sub">Krmítko, které si postavíš<br>s&nbsp;tátou, krok za krokem.</p>
    <p class="bx-keep">Krabici si nech. Schovávej v&nbsp;ní všechno, dokud krmítko nedostavíš.</p>
    <div class="cv-badges">
      <div class="cvb"><b>%d</b><span>dílů</span></div>
      <div class="cvb"><b>8</b><span>sáčků</span></div>
      <div class="cvb"><b>67</b><span>kroků</span></div>
    </div>
  </div>
  <div class="cv-r">
    <div class="cv-sky"></div>
    <div class="cv-art">%s</div>
    <div class="cv-bird">%s</div>
    <div class="cv-bird2">%s</div>
  </div>
</div>
</div>''' % (parts_total, cover, bird(1.25), bird(0.8, flip=True)), cls='p-cover p-box')
pages.insert(0, pages.pop())   # na webu úplně nahoře: nejdřív krabice, pak dopis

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
_lab = [pg for pg in pages if 'p-labels' in pg]
_book = [pg for pg in pages if 'p-labels' not in pg and 'p-tata' not in pg and 'p-card' not in pg and 'p-dopis' not in pg and 'p-box' not in pg]
_box = [pg for pg in pages if 'p-box' in pg]
_dopis = [pg for pg in pages if 'p-dopis' in pg]
_card = [pg for pg in pages if 'p-card' in pg]
_tata = [pg for pg in pages if 'p-tata' in pg]   # štítky pro dárce nejsou v tištěném návodu – tisknou se zvlášť
_L1 = 'Akuvrtačka (bez příklepu), vrták do dřeva ø8 dlouhý aspoň 11&nbsp;cm, vrták do kovu ø4 (vrtáky ø2 jsou v&nbsp;sáčku Nářadí)'
_L2 = 'Křížový šroubovák PH2 a&nbsp;malý PH1 (na vruty 3 × 16), metr, kladívko, nůžky (pokosnice a&nbsp;japonská pilka jsou v&nbsp;krabici)'
_tata_plus = [re.sub(r'<li>Akuvrtačka.*?</li>', '<li>' + nbsp('Akuvrtačka (bez příklepu) – vrtáky ø2, ø4 i&nbsp;ø8 jsou v&nbsp;balení') + '</li>', pg, count=1).replace(nbsp(_L2), nbsp('Křížový šroubovák PH2, malý PH1 (na vruty 3 × 16), kladívko a&nbsp;nůžky. Metr, pokosnice a&nbsp;japonská pilka jsou v&nbsp;krabici.')) for pg in _tata]
_SEED_UK = '<li>' + nbsp('Slunečnice v krabici není (do Anglie se nesmí posílat). Kup 2–3 kg „black sunflower seeds“, dítě je nasype v kroku 66. Kdyby barva cestou zmrzla (má hrudky), kup 3 malé barvy na dřevo.') + '</li>'
_tata_plus = [re.sub(r'(<li>Noviny nebo igelit.*?</li>)', lambda m: m.group(1) + _SEED_UK, pg, count=1) for pg in _tata_plus]
if sum(_SEED_UK in pg for pg in _tata_plus) != 1: raise SystemExit('PLUS: chybí věta o slunečnici')
_tata_plus = [pg.replace('proto ho pověs aspoň týden před Ptačí hodinkou (8.–10.&nbsp;ledna 2027).', nbsp('proto ho pověs aspoň týden předtím, než začnete ptáky pozorovat a počítat.')) for pg in _tata_plus]
if any('hodinkou' in pg for pg in _tata_plus): raise SystemExit('PLUS: zůstala Ptačí hodinka')
_tata_plus = [re.sub(r'<li>Měrky na vrták.*?</li>', '<li>' + nbsp('Měrky na vrták (kroky 7, 16, 60) sedí jen při tisku na 100&nbsp;%. Jinak pásku odměř metrem (8 / 27 / 58 mm).') + '</li>', pg, count=1) for pg in _tata_plus]
_tata_plus = [re.sub(r'<li>Šablony jsou vytištěné.*?</li>', '<li>' + nbsp('Šablony (sáčky 1, 2 a 5): kontrolní pruh má přesně 100 mm') + '</li>', pg, count=1) for pg in _tata_plus]
if sum(a != b for a, b in zip(_tata, _tata_plus)) < 1 or any('vrták do dřeva ø8' in re.sub('&nbsp;|\u00a0', ' ', pg) for pg in _tata_plus): raise SystemExit('PLUS: Pro tátu se nezměnil')
def _doc(pp, extra=''):
    return ('<!doctype html><html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'
            + html.replace(''.join(pages), ''.join(pp)).replace(SHOP, extra) + '</body></html>')
os.makedirs(VYST, exist_ok=True)
open(os.path.join(VYST, 'ptaci-bistro-tisk.html'), 'w').write(_doc(_book))
open(os.path.join(VYST, 'stitky.html'), 'w').write(_doc(_lab))
open(os.path.join(VYST, 'pro-tatu.html'), 'w').write(_doc(_tata))
open(os.path.join(VYST, 'karticka.html'), 'w').write(_doc(_card))
open(os.path.join(VYST, 'dopis.html'), 'w').write(_doc(_dopis))
open(os.path.join(VYST, 'krabice.html'), 'w').write(_doc(_box))
# sada PLUS: náhrada strany „Než začneš“ v návodu + Pro tátu s nářadím v balení; štítky sáčků zvlášť
_off = lambda pg: _re.sub(r'<div class="prog">.*?</div>', '<div class="prog prog-off"></div>', pg, flags=_re.S)
_HOD = re.search(r'<div class="hodinka">.*?</div>', _dopis[0], flags=re.S).group(0)
_dopis_plus = [_dopis[0].replace(_HOD, '<div class="hodinka">' + nbsp('<b>Pověste ho co nejdřív</b><span>Ptáci krmítko objeví za pár dní a&nbsp;chodí na něj celou zimu. Kartička s&nbsp;ptáky vám pomůže poznat, kdo přiletěl – v&nbsp;Anglii uvidíte i&nbsp;ptáky, kteří na kartičce nejsou.</span>') + '</div>')]
if 'Česko' in _dopis_plus[0] or 'birdlife' in _dopis_plus[0]: raise SystemExit('PLUS: dopis')
open(os.path.join(VYST, 'plus.html'), 'w').write(_doc([_off(PLUS_PAGE), _off(PLUS_DILY)] + _tata_plus + _dopis_plus))
print('pages', len(pages), 'parts', parts_total)

"""Mini orthographic renderer: convex solids -> flat-shaded SVG (building-kit manual look)."""
import math, heapq

S2 = math.sqrt(2)


def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def sc(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def nrm(a):
    l = math.sqrt(dot(a, a))
    return sc(a, 1 / l)


MATS = {
    'wood':   ('#F4D7A6', 1.0),
    'wood2':  ('#EDC98F', 1.0),
    'plexi':  ('#BFE4F7', 0.28),
    'metal':  ('#C3C8CF', 1.0),
    'seed':   ('#4A4038', 1.0),
    'rubber': ('#474c55', 1.0),
    'dark':   ('#3b4250', 1.0),
    'green':  ('#758264', 1.0),   # zelená (RAL 6011)
    'yellow': ('#E0B33E', 1.0),   # žlutá (RAL 1012) – odstíny podle náhledu Hornbach MIX
    'red':    ('#925948', 1.0),   # červená (RAL 8004)
    'blue':   ('#0A6CC4', 1.0),
    'ghost':  ('#E9EEF3', 1.0),
    'hi':     ('#FFE27A', 1.0),
    'tape':   ('#EFE3C4', 1.0),
    'paper':  ('#FFF8EC', 1.0),   # papírová šablona na desce
    'waste':  ('#F4B9B2', 1.0),   # odpad – uříznout
    'orange': ('#E07B00', 1.0),   # značka kotoučku na šabloně
    'paper':  ('#FFF8EC', 1.0),
    'mark':   ('#2F86E8', 0.55),   # místo přistání dílu
}
LIGHT = nrm((0.25, 0.55, 1.0))


def shade(hexc, n, L=LIGHT):
    r, g, b = int(hexc[1:3], 16), int(hexc[3:5], 16), int(hexc[5:7], 16)
    i = 0.70 + 0.32 * max(0.0, dot(n, L))
    i = min(i, 1.02)
    f = lambda c: max(0, min(255, int(c * i)))
    return '#%02x%02x%02x' % (f(r), f(g), f(b))


def newell(pts):
    nx = ny = nz = 0.0
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return nrm((nx, ny, nz))


class Solid:
    def __init__(self, verts, faces, mat='wood', face_mat=None, smooth=None, outline=True):
        self.verts = list(verts)
        self.faces = faces
        self.mat = mat
        self.face_mat = face_mat or {}
        self.smooth = smooth or set()
        self.outline = outline
        self.post = False
        c = (sum(v[0] for v in self.verts) / len(self.verts),
             sum(v[1] for v in self.verts) / len(self.verts),
             sum(v[2] for v in self.verts) / len(self.verts))
        self.c = c
        self.normals = []
        for f in faces:
            pts = [self.verts[i] for i in f]
            n = newell(pts)
            fc = sc(tuple(map(sum, zip(*pts))), 1 / len(pts))
            if dot(n, sub(fc, c)) < 0:
                n = sc(n, -1)
            self.normals.append(n)

    def moved(self, t):
        s = Solid([add(v, t) for v in self.verts], self.faces, self.mat, self.face_mat, self.smooth, self.outline)
        s.post = self.post
        return s

    def recolor(self, mat, face_mat=None):
        s = Solid(self.verts, self.faces, mat, face_mat if face_mat is not None else {}, self.smooth, self.outline)
        s.post = self.post
        return s

    def rotx(self, cy, cz, ang):
        ca, sa = math.cos(ang), math.sin(ang)
        vs = []
        for (x, y, z) in self.verts:
            yy, zz = y - cy, z - cz
            vs.append((x, cy + yy * ca - zz * sa, cz + yy * sa + zz * ca))
        s = Solid(vs, self.faces, self.mat, self.face_mat, self.smooth, self.outline)
        s.post = self.post
        return s


def para(o, a, b, c, mat='wood', **kw):
    vs = []
    for i in range(8):
        p = o
        if i & 1: p = add(p, a)
        if i & 2: p = add(p, b)
        if i & 4: p = add(p, c)
        vs.append(p)
    faces = [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
    return Solid(vs, faces, mat, **kw)


def box(x0, x1, y0, y1, z0, z1, mat='wood', **kw):
    return para((x0, y0, z0), (x1 - x0, 0, 0), (0, y1 - y0, 0), (0, 0, z1 - z0), mat, **kw)


def prism(base, e, mat='wood', **kw):
    n = len(base)
    vs = list(base) + [add(p, e) for p in base]
    faces = [list(range(n)), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j, n + i])
    return Solid(vs, faces, mat, **kw)


def cyl(c, w, r, h, mat='wood', n=28, **kw):
    w = nrm(w)
    t = (1, 0, 0) if abs(w[0]) < 0.9 else (0, 1, 0)
    u = nrm(cross(w, t))
    v = cross(w, u)
    base = [add(c, add(sc(u, r * math.cos(2 * math.pi * i / n)), sc(v, r * math.sin(2 * math.pi * i / n)))) for i in range(n)]
    s = prism(base, sc(w, h), mat, **kw)
    s.smooth = set(range(2, 2 + n))
    return s


def frustum(c, w, r1, r2, h, mat='metal', n=16, **kw):
    w = nrm(w)
    t = (1, 0, 0) if abs(w[0]) < 0.9 else (0, 1, 0)
    u = nrm(cross(w, t)); v = cross(w, u)
    ring = lambda cc, rr: [add(cc, add(sc(u, rr * math.cos(2 * math.pi * i / n)), sc(v, rr * math.sin(2 * math.pi * i / n)))) for i in range(n)]
    vs = ring(c, r1) + ring(add(c, sc(w, h)), r2)
    faces = [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    s = Solid(vs, faces, mat, **kw)
    s.smooth = set(range(2, 2 + n))
    return s


def hull(pts):
    pts = sorted(set((round(p[0], 4), round(p[1], 4)) for p in pts))
    if len(pts) < 3:
        return pts
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


class View:
    def __init__(self, az=35, el=30):
        a, e = math.radians(az), math.radians(el)
        self.d = (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))
        f = sc(self.d, -1)
        self.r = nrm((f[1], -f[0], 0))
        self.u = cross(self.r, f)

    def p(self, q):
        return (dot(q, self.r), -dot(q, self.u))


def _sep(A, B, d):
    for n, p in A.planes:
        if all(dot(n, sub(v, p)) >= -0.05 for v in B.verts):
            return -1 if dot(n, d) > 0 else 1
    for n, p in B.planes:
        if all(dot(n, sub(v, p)) >= -0.05 for v in A.verts):
            return 1 if dot(n, d) > 0 else -1
    return 0


def order(solids, V):
    for s in solids:
        s.planes = [(n, s.verts[f[0]]) for n, f in zip(s.normals, s.faces)]
        s.pv = [V.p(v) for v in s.verts]
        xs = [p[0] for p in s.pv]; ys = [p[1] for p in s.pv]
        s.bb = (min(xs), min(ys), max(xs), max(ys))
        s.depth = dot(s.c, V.d)
    N = len(solids)
    succ = [[] for _ in range(N)]
    indeg = [0] * N
    for i in range(N):
        for j in range(i + 1, N):
            a, b = solids[i].bb, solids[j].bb
            if a[2] < b[0] - 0.01 or b[2] < a[0] - 0.01 or a[3] < b[1] - 0.01 or b[3] < a[1] - 0.01:
                continue
            r = _sep(solids[i], solids[j], V.d)
            if r == 0:
                r = -1 if solids[i].depth < solids[j].depth else 1
            if r == -1:
                succ[i].append(j); indeg[j] += 1
            else:
                succ[j].append(i); indeg[i] += 1
    heap = [(solids[i].depth, i) for i in range(N) if indeg[i] == 0]
    heapq.heapify(heap)
    out, done = [], set()
    while len(out) < N:
        if not heap:
            rest = [i for i in range(N) if i not in done]
            i = min(rest, key=lambda k: solids[k].depth)
            indeg[i] = 0
            heapq.heappush(heap, (solids[i].depth, i))
        _, i = heapq.heappop(heap)
        if i in done:
            continue
        done.add(i); out.append(solids[i])
        for j in succ[i]:
            indeg[j] -= 1
            if indeg[j] <= 0 and j not in done:
                heapq.heappush(heap, (solids[j].depth, j))
    return out


INK = '#1d2430'
_SEEDN = 0


def render(solids, az=35, el=30, overlays=(), max_w=40, max_h=40, pad=6, extra_pts=(), focus=None):
    """Return (svg_string). Sizes in cqw (container width %)."""
    V = View(az, el)
    Lv = nrm(add(add(sc(V.d, 0.55), (0, 0, 0.9)), sc(V.r, -0.35)))
    # drobnosti nalepené na plochu (výstupky, hlavička kolíku) se kreslí až nakonec,
    # a jen když jejich horní plocha míří k divákovi – jinak by je mohl překrýt díl, na kterém sedí
    post = [s for s in solids if s.post and dot(s.normals[1], V.d) > 0]
    sol = order([s for s in solids if not s.post], V)
    for s in sorted(post, key=lambda q: dot(q.c, V.d)):
        s.pv = [V.p(v) for v in s.verts]
        sol.append(s)
    pts = [p for s in sol for p in s.pv]
    for o in overlays:
        pts += [V.p(q) for q in o.get('pts', [])]
    pts += [V.p(q) for q in extra_pts]
    if focus:   # přiblížení: výřez jen kolem zadaných bodů
        pts = [V.p(q) for q in focus]
    minx = min(p[0] for p in pts) - pad; maxx = max(p[0] for p in pts) + pad
    miny = min(p[1] for p in pts) - pad; maxy = max(p[1] for p in pts) + pad
    vw, vh = maxx - minx, maxy - miny
    disp = min(max_w, max_h * vw / vh)
    k = vw / disp           # viewBox units per 1cqw
    # štítky a kroužky mají poloměr v cqw – ať je okraj obrázku neusekne (2 průchody, k závisí na rozměru)
    if not focus:
        for _ in range(2):
            rad = [(V.p(o['pts'][0]), (1.6 if o['t'] == 'tag' else 1.2 * o.get('r', 0.8)) * k) for o in overlays if o['t'] in ('tag', 'ring')]
            if not rad: break
            minx = min([minx] + [p[0] - m for p, m in rad]); maxx = max([maxx] + [p[0] + m for p, m in rad])
            miny = min([miny] + [p[1] - m for p, m in rad]); maxy = max([maxy] + [p[1] + m for p, m in rad])
            vw, vh = maxx - minx, maxy - miny
            disp = min(max_w, max_h * vw / vh)
            k = vw / disp
    sw_edge, sw_out = 0.075 * k, 0.15 * k
    out = []
    global _SEEDN
    for s in sol:
        col, op = MATS[s.mat]
        vis = [(i, f) for i, f in enumerate(s.faces) if dot(s.normals[i], V.d) > 1e-6]
        vis.sort(key=lambda t: dot(sc(tuple(map(sum, zip(*[s.verts[j] for j in t[1]]))), 1 / len(t[1])), V.d))
        g = []
        for i, f in vis:
            m = s.face_mat.get(i, s.mat)
            c = shade(MATS[m][0], s.normals[i], Lv)
            if m == 'seed':
                c = shade("#5c4b3d", s.normals[i], Lv)
            d = 'M' + ' L'.join('%.2f %.2f' % s.pv[j] for j in f) + 'Z'
            if i in s.smooth:
                g.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%.3f"/>' % (d, c, c if not c.startswith('url') else 'none', 0.02 * k))
            else:
                if s.mat == 'mark':   # místo přistání: modrý čárkovaný okraj
                    g.append('<path d="%s" fill="%s" stroke="#0B5CAD" stroke-width="%.3f" stroke-dasharray="%.2f %.2f" stroke-linejoin="round"/>' % (d, c, sw_out, 0.5 * k, 0.3 * k))
                else:
                    g.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%.3f" stroke-linejoin="round"/>' % (d, c, INK, sw_edge))
        if s.mat == 'seed':
            import random
            for fi, f in vis:
                _SEEDN += 1
                cid = 'sc%d' % _SEEDN
                poly = [s.pv[j] for j in f]
                xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
                step = 11.0
                dots = []
                # mřížka ukotvená v souřadnicích obrázku (ne v rohu plochy) a náhoda podle buňky mřížky:
                # sousední plochy zrní na sebe navazují bez švu (stejné semínko na stejném místě)
                row = math.floor((min(ys) - step) / 16.0)
                y = row * 16.0
                while y < max(ys) + step:
                    ci = math.floor((min(xs) - step) / step)
                    x = ci * step + (step / 2 if row % 2 else 0)
                    while x < max(xs) + step:
                        rnd = random.Random(row * 100003 + ci); ci += 1
                        px, py = x + rnd.uniform(-.06, .06) * step, y + rnd.uniform(-.06, .06) * step
                        ang = rnd.uniform(-12, 12) + (10 if row % 2 else -10)
                        rx, ry = 4.4, 8.2
                        col = rnd.choice(['#2b2521', '#35302a', '#241f1c'])
                        a = math.radians(ang)
                        ca, sa = math.cos(a), math.sin(a)
                        # semínko = kapka (ellipse) + 2 světlé proužky po délce
                        dots.append('<g transform="rotate(%.0f %.2f %.2f)"><path d="M%.2f %.2f C%.2f %.2f %.2f %.2f %.2f %.2f C%.2f %.2f %.2f %.2f %.2f %.2f Z" fill="%s" stroke="#14110f" stroke-width="%.3f"/>'
                                    '<path d="M%.2f %.2f L%.2f %.2f M%.2f %.2f L%.2f %.2f" stroke="#bdb4a5" stroke-width="%.3f" stroke-opacity=".8" stroke-linecap="round"/></g>'
                                    % (ang, px, py,
                                       px, py - ry, px + rx * 1.25, py - ry * .4, px + rx * .8, py + ry, px, py + ry,
                                       px - rx * .8, py + ry, px - rx * 1.25, py - ry * .4, px, py - ry,
                                       col, .04 * k,
                                       px - rx * .35, py - ry * .55, px - rx * .45, py + ry * .7, px + rx * .35, py - ry * .55, px + rx * .45, py + ry * .7, .45))
                        x += step
                    y += 16.0
                    row += 1
                g.append('<clipPath id="%s"><path d="M%sZ"/></clipPath><g clip-path="url(#%s)">%s</g>' % (cid, ' L'.join('%.2f %.2f' % p for p in poly), cid, ''.join(dots)))
        h = hull(s.pv)
        if s.outline and len(h) > 2 and s.mat != 'mark':
            g.append('<path d="M%sZ" fill="none" stroke="%s" stroke-width="%.3f" stroke-linejoin="round"/>' % (' L'.join('%.2f %.2f' % p for p in h), INK, sw_out))
        if op < 1:
            out.append('<g fill-opacity="%.2f">%s</g>' % (op, ''.join(g)))
        else:
            out.append('<g>%s</g>' % ''.join(g))
    for o in overlays:
        if o['t'] == 'ring3d' and o.get('hide_if_occluded'):   # kroužek: skrýt každý zakrytý bod obvodu zvlášť
            c, u, v, R = o['pts'][0], o['u'], o['v'], o['R']
            P3 = [add(c, add(sc(u, R * math.cos(2 * math.pi * i / 48)), sc(v, R * math.sin(2 * math.pi * i / 48)))) for i in range(48)]
            vis = [not _occluded(p3, V, solids, eps=1.0) for p3 in P3]
            if not any(vis): continue
            o = dict(o, vis=vis)
        elif o.get('hide_if_occluded') and o.get('pts') and _occluded(o['pts'][0], V, solids):
            continue
        out.append(_overlay(o, V, k))
    svg = ('<svg class="r3" viewBox="%.1f %.1f %.1f %.1f" style="width:%.2fcqw" xmlns="http://www.w3.org/2000/svg">%s</svg>'
           % (minx, miny, vw, vh, disp, ''.join(out)))
    return svg


def _occluded(pt, V, solids, eps=2.0):
    """True, pokud paprsek od bodu pt ke kameře V.d protne neprůhlednou plochu (> eps mm před bodem)."""
    d = V.d
    for s in solids:
        if s.mat in ('plexi', 'ghost', 'mark'):
            continue
        vs = s.verts
        for f in s.faces:
            if len(f) < 3:
                continue
            v0 = vs[f[0]]
            for i in range(1, len(f) - 1):
                v1, v2 = vs[f[i]], vs[f[i + 1]]
                e1 = sub(v1, v0); e2 = sub(v2, v0)
                h = cross(d, e2)
                a = dot(e1, h)
                if abs(a) < 1e-9:
                    continue
                inv = 1.0 / a
                tvec = sub(pt, v0)
                u = inv * dot(tvec, h)
                if u < -1e-5 or u > 1.0 + 1e-5:
                    continue
                q = cross(tvec, e1)
                v = inv * dot(d, q)
                if v < -1e-5 or u + v > 1.0 + 1e-5:
                    continue
                if inv * dot(e2, q) > eps:
                    return True
    return False


def _overlay(o, V, k):
    t = o['t']
    if t == 'arrow':
        a, b = V.p(o['pts'][0]), V.p(o['pts'][1])
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        hl, hw = 1.3 * k, 0.75 * k
        # mezera jako u Lega: díra – mezera – šipka – mezera – vrut (Jan: ~3 mm na obou koncích)
        gt, ga = (g * k for g in o.get('gap', (1.1, 1.1)))
        if L - gt - ga < hl + 1.6 * k:   # krátká šipka: mezera u hrotu zůstává vždy, zkrátí se jen ta u konce
            ga = max(0.0, L - gt - hl - 1.6 * k)
        a = (a[0] + ux * ga, a[1] + uy * ga); b = (b[0] - ux * gt, b[1] - uy * gt)
        bx, by = b[0] - ux * hl, b[1] - uy * hl
        col = o.get('col', '#0B5CAD')
        return ('<g><line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#fff" stroke-width="%.3f" stroke-linecap="round"/>'
                '<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.3f" stroke-linecap="round"/>'
                '<path d="M%.2f %.2f L%.2f %.2f L%.2f %.2f Z" fill="%s" stroke="#fff" stroke-width="%.3f" stroke-linejoin="round"/></g>'
                % (a[0], a[1], bx, by, 0.62 * k,
                   a[0], a[1], bx, by, col, 0.34 * k,
                   b[0], b[1], bx - uy * hw, by + ux * hw, bx + uy * hw, by - ux * hw, col, 0.12 * k))
    if t == 'tag':
        p = V.p(o['pts'][0])
        r = 1.25 * k
        return ('<g><circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s" stroke="#fff" stroke-width="%.3f"/>'
                '<text x="%.2f" y="%.2f" font-size="%.2f" text-anchor="middle" dominant-baseline="central" fill="#fff" font-weight="800" font-family="Rubik, sans-serif">%s</text></g>'
                % (p[0], p[1], r, o.get('col', INK), 0.18 * k, p[0], p[1] + 0.05 * k, 1.35 * k, o['text']))
    if t == 'text':
        p = V.p(o['pts'][0])
        return ('<text x="%.2f" y="%.2f" font-size="%.2f" text-anchor="%s" dominant-baseline="central" fill="%s" font-weight="%s" font-family="Rubik, sans-serif" paint-order="stroke" stroke="#fff" stroke-width="%.2f">%s</text>'
                % (p[0] + o.get('dx', 0) * k, p[1] + o.get('dy', 0) * k, max(o.get('size', 1.5), 1.3) * k, o.get('anchor', 'middle'), o.get('col', INK), o.get('w', 700), 0.35 * k, o['text']))   # popisek v obrázku min. 1,3 (čitelné pro dítě)
    if t == 'dim':
        a, b = V.p(o['pts'][0]), V.p(o['pts'][1])
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        col = o.get('col', '#C8102E')
        return ('<g><line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.3f" stroke-dasharray="%.2f %.2f"/>'
                '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/><circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/>'
                '<text x="%.2f" y="%.2f" font-size="%.2f" text-anchor="middle" dominant-baseline="central" fill="%s" font-weight="800" font-family="Rubik, sans-serif" paint-order="stroke" stroke="#fff" stroke-width="%.2f">%s</text></g>'
                % (a[0], a[1], b[0], b[1], col, 0.14 * k, 0.5 * k, 0.35 * k,
                   a[0], a[1], 0.3 * k, col, b[0], b[1], 0.3 * k, col,
                   mx + o.get('dx', 0) * k, my + o.get('dy', 0) * k, 1.35 * k, col, 0.45 * k, o['text']))
    if t == 'ring3d':   # kroužek očka: skutečná kružnice v 3D (rovina u–v), drát o průměru w mm
        c, u, v, R, w = o['pts'][0], o['u'], o['v'], o['R'], o.get('w', 2.4)
        P3 = [add(c, add(sc(u, R * math.cos(2 * math.pi * i / 48)), sc(v, R * math.sin(2 * math.pi * i / 48)))) for i in range(48)]
        q = [V.p(p3) for p3 in P3]
        if o.get('front') or o.get('vis'):   # jen viditelná část kružnice
            vis = o.get('vis') or [dot(sub(p3, c), V.d) >= -1e-6 for p3 in P3]
            if all(vis):
                d = 'M' + ' L'.join('%.2f %.2f' % (x, y) for x, y in q) + ' Z'
                return ('<g fill="none"><path d="%s" stroke="%s" stroke-width="%.3f"/><path d="%s" stroke="%s" stroke-width="%.3f"/></g>' % (d, INK, w + 0.3 * k, d, o.get('col', '#C3C8CF'), w)) if not o.get('plain') else '<path d="%s" fill="none" stroke="%s" stroke-width="%.3f" stroke-dasharray="%.2f %.2f"/>' % (d, o.get('col', INK), w, 3 * w, 2 * w)
            k0 = next((i for i in range(48) if vis[i] and not vis[i - 1]), 0)
            d, pen = '', False
            for j in range(49):
                i = (k0 + j) % 48
                if vis[i]:
                    d += ('L' if pen else 'M') + '%.2f %.2f ' % q[i]; pen = True
                else:
                    pen = False
        else:
            d = 'M' + ' L'.join('%.2f %.2f' % (x, y) for x, y in q) + ' Z'
        if o.get('plain'):   # tenký čárkovaný obrys (značka na šabloně)
            return '<path d="%s" fill="none" stroke="%s" stroke-width="%.3f" stroke-dasharray="%.2f %.2f"/>' % (d, o.get('col', INK), w, 3 * w, 2 * w)
        return ('<g fill="none"><path d="%s" stroke="%s" stroke-width="%.3f"/><path d="%s" stroke="%s" stroke-width="%.3f"/></g>'
                % (d, INK, w + 0.3 * k, d, o.get('col', '#C3C8CF'), w))
    if t == 'ring':
        p = V.p(o['pts'][0])
        return ('<g><ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f" fill="none" stroke="%s" stroke-width="%.3f"/>'
                '<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f" fill="none" stroke="#9aa1ab" stroke-width="%.3f"/></g>'
                % (p[0], p[1], o.get('r', 0.8) * k * 0.7, o.get('r', 0.8) * k, INK, 0.5 * k,
                   p[0], p[1], o.get('r', 0.8) * k * 0.7, o.get('r', 0.8) * k, 0.28 * k))
    if t == 'path':
        ps = [V.p(q) for q in o['pts']]
        d = 'M%.2f %.2f ' % ps[0]
        if o.get('curve') and len(ps) == 3:
            d += 'Q%.2f %.2f %.2f %.2f' % (ps[1][0], ps[1][1], ps[2][0], ps[2][1])
        else:
            d += ' '.join('L%.2f %.2f' % p for p in ps[1:])
        return '<path d="%s" fill="none" stroke="%s" stroke-width="%.3f" stroke-linecap="round" stroke-dasharray="%s"/>' % (
            d, o.get('col', '#8B5A2B'), o.get('w', 0.3) * k, o.get('dash', 'none'))
    if t == 'dot':
        p = V.p(o['pts'][0])
        return '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s" stroke="#fff" stroke-width="%.3f"/>' % (p[0], p[1], o.get('r', 0.45) * k, o.get('col', '#C8102E'), 0.12 * k)
    if t == 'curvearrow':
        ps = [V.p(q) for q in o['pts']]
        a, c, b = ps
        col = o.get('col', '#0B5CAD')
        dx, dy = b[0] - c[0], b[1] - c[1]
        L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
        hl, hw = 1.3 * k, 0.75 * k
        bx, by = b[0] - ux * hl, b[1] - uy * hl
        return ('<g><path d="M%.2f %.2f Q%.2f %.2f %.2f %.2f" fill="none" stroke="#fff" stroke-width="%.3f" stroke-linecap="round"/>'
                '<path d="M%.2f %.2f Q%.2f %.2f %.2f %.2f" fill="none" stroke="%s" stroke-width="%.3f" stroke-linecap="round"/>'
                '<path d="M%.2f %.2f L%.2f %.2f L%.2f %.2f Z" fill="%s"/></g>'
                % (a[0], a[1], c[0], c[1], bx, by, 0.62 * k, a[0], a[1], c[0], c[1], bx, by, col, 0.34 * k,
                   b[0], b[1], bx - uy * hw, by + ux * hw, bx + uy * hw, by - ux * hw, col))
    return ''

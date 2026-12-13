// Filmová 3D ukázka stavby (testovací stránka /film/). Kamera prolétá nad stolem a každý krok ukáže zblízka:
// šablona, řezání pilkou a v pokosnici, vrtání, důlky, natírání štětcem, lepení kotoučků, šroubování, zavěšení.
// Geometrie a etapy: pomocnik/3d/krmitko.json (tools/model3d.py z model.py) – stejná data jako Pomocník, nic se v nich nemění.
// Build: cd viewer3d && npm install && npm run build:film  →  film/viewer.js
// Ptáci a větev na konci jsou zkopírovaní z viewer.js (blok PTÁCI 3D) – Pomocníkův prohlížeč se tím nemění.
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, LineSegments, InstancedMesh,
  BufferGeometry, Float32BufferAttribute, SphereGeometry, BoxGeometry, TorusGeometry, PlaneGeometry, CylinderGeometry,
  MeshStandardMaterial, LineBasicMaterial, ShadowMaterial, HemisphereLight, DirectionalLight, MeshBasicMaterial,
  Matrix4, Vector3, Quaternion, Euler, Color, Raycaster, PCFShadowMap, DoubleSide, MathUtils, Box3, Plane, CatmullRomCurve3,
  LatheGeometry, CapsuleGeometry, Vector2, CanvasTexture, RepeatWrapping, Shape, ExtrudeGeometry,
} from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

const INK = '#1d2430';
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const ease = (t) => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const easeS = (t) => 0.5 - 0.5 * Math.cos(Math.PI * t);
const clamp01 = (t) => Math.max(0, Math.min(1, t));
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
const NE = 99;
const ABORT = { abort: true };

function material(mat, def) {
  const m = new MeshStandardMaterial({
    color: new Color(def.c), roughness: 0.78, metalness: 0,
    polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1,
  });
  if (mat === 'metal') { m.metalness = 0.35; m.roughness = 0.38; m.color.offsetHSL(0, 0, 0.08); }
  if (mat === 'plexi') Object.assign(m, { transparent: true, opacity: 0.22, roughness: 0.08, depthWrite: false, side: DoubleSide });
  if (mat === 'dark') { m.roughness = 0.9; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -2; }
  return m;
}

// tělesa z modelu → trojúhelníky (stejně jako viewer.js)
function triangulate(s, buckets, key) {
  const V = []; for (let i = 0; i < s.v.length; i += 3) V.push([s.v[i], s.v[i + 1], s.v[i + 2]]);
  const c = V.reduce((a, p) => [a[0] + p[0], a[1] + p[1], a[2] + p[2]], [0, 0, 0]).map((x) => x / V.length);
  const smooth = new Set(s.s || []);
  const N = s.f.map((f) => {
    let n = [0, 0, 0];
    f.forEach((i, k) => { const a = V[i], b = V[f[(k + 1) % f.length]]; n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1]); });
    n = norm(n);
    const fc = f.reduce((a, i) => [a[0] + V[i][0], a[1] + V[i][1], a[2] + V[i][2]], [0, 0, 0]).map((x) => x / f.length);
    return dot(n, sub(fc, c)) < 0 ? n.map((x) => -x) : n;
  });
  const vn = new Map();
  s.f.forEach((f, fi) => { if (!smooth.has(fi)) return; f.forEach((i) => { const a = vn.get(i) || [0, 0, 0]; vn.set(i, [a[0] + N[fi][0], a[1] + N[fi][1], a[2] + N[fi][2]]); }); });
  s.f.forEach((f, fi) => {
    const mat = (s.fm && s.fm[fi]) || s.m;
    const b = buckets(key + '|' + mat, mat);
    const nn = (i) => smooth.has(fi) ? norm(vn.get(i)) : N[fi];
    for (let k = 1; k < f.length - 1; k++) {
      let t = [f[0], f[k], f[k + 1]];
      if (dot(cross(sub(V[t[1]], V[t[0]]), sub(V[t[2]], V[t[0]])), N[fi]) < 0) t = [t[0], t[2], t[1]];
      t.forEach((i) => { b.p.push(...V[i]); b.n.push(...nn(i)); });
    }
  });
  const E = new Map();
  s.f.forEach((f, fi) => f.forEach((i, k) => { const j = f[(k + 1) % f.length]; const kk = i < j ? i + ',' + j : j + ',' + i; (E.get(kk) || E.set(kk, []).get(kk)).push(fi); }));
  const ed = buckets(key + '|edges', null).p;
  for (const [kk, fs] of E) {
    if (fs.length === 2 && ((smooth.has(fs[0]) && smooth.has(fs[1])) || dot(N[fs[0]], N[fs[1]]) > 0.9)) continue;
    const [i, j] = kk.split(',').map(Number);
    ed.push(...V[i], ...V[j]);
  }
}

export async function start(el, url, ui) {
  const canvas = document.createElement('canvas');
  let renderer;
  try { renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true }); } catch (e) { el.classList.add('bez3d'); return; }
  const data = await (await fetch(url)).json();
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = PCFShadowMap;
  renderer.localClippingEnabled = true;   // natírání: barva „přibývá“ za štětcem
  el.prepend(canvas);

  const scene = new Scene();
  const camera = new PerspectiveCamera(34, 1, 10, 20000);
  scene.add(new HemisphereLight(0xffffff, 0xd8c7aa, 2.1));
  const sun = new DirectionalLight(0xffffff, 2.3);
  sun.position.set(-500, 1100, 900); sun.castShadow = true;
  sun.target.position.set(0, 0, 250); scene.add(sun.target);
  sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 4; sun.shadow.bias = -0.0004;
  Object.assign(sun.shadow.camera, { left: -1200, right: 1100, top: 1100, bottom: -1100, near: 100, far: 4500 });
  scene.add(sun);
  const fill = new DirectionalLight(0xfff4e6, 0.7); fill.position.set(600, 300, -500); scene.add(fill);
  const ground = new Mesh(new PlaneGeometry(6000, 6000), new ShadowMaterial({ opacity: 0.16 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

  // model (mm: x délka, y hloubka, z výška) → three (Y nahoru)
  const root = new Group();
  root.matrixAutoUpdate = false;
  root.matrix.set(-1, 0, 0, 150, 0, 0, 1, 0, 0, 1, 0, -110, 0, 0, 0, 1);
  scene.add(root);
  root.updateMatrixWorld(true);

  const G = {};   // skupina → {outer, content, pivot}
  const grp = (g) => {
    if (G[g]) return G[g];
    const outer = new Group();
    if (data.screws[g]) grp(data.screws[g].in).content.add(outer);
    else root.add(outer);
    let content = outer;
    if (g === 'F') {
      const pivot = new Group(); pivot.position.set(0, data.lid.y, data.lid.z); outer.add(pivot);
      content = new Group(); content.position.set(0, -data.lid.y, -data.lid.z); pivot.add(content);
      G[g] = { outer, content, pivot };
    } else G[g] = { outer, content };
    return G[g];
  };

  // ---- každé těleso modelu = jedna „položka“ (díra, vrut, kotouček … se dají animovat zvlášť) ----
  const items = [], pickable = [];
  const v3 = (a) => new Vector3(a[0], a[1], a[2]);
  data.solids.forEach((s, idx) => {
    const bk = {};
    triangulate(s, (k, mat) => bk[k] || (bk[k] = { p: [], n: [], mat, edge: k.endsWith('|edges') }), 's');
    const it = new Group();
    for (const b of Object.values(bk)) {
      if (!b.p.length) continue;
      const geo = new BufferGeometry();
      geo.setAttribute('position', new Float32BufferAttribute(b.p, 3));
      if (b.edge) {
        const lm = new LineBasicMaterial({ color: INK, transparent: true, opacity: s.d === 'P' ? 0.35 : 0.5 });
        lm.userData.op0 = lm.opacity;
        it.add(new LineSegments(geo, lm));
      } else {
        geo.setAttribute('normal', new Float32BufferAttribute(b.n, 3));
        const m = material(b.mat, data.mats[b.mat]);
        m.userData = { mat: b.mat, c0: m.color.clone(), op0: m.opacity, tr0: m.transparent, dw0: m.depthWrite };
        const o = new Mesh(geo, m);
        o.castShadow = b.mat !== 'plexi'; o.receiveShadow = b.mat !== 'plexi';
        it.add(o); pickable.push(o);
      }
    }
    const V = []; for (let i = 0; i < s.v.length; i += 3) V.push([s.v[i], s.v[i + 1], s.v[i + 2]]);
    const c = V.reduce((a, p) => [a[0] + p[0], a[1] + p[1], a[2] + p[2]], [0, 0, 0]).map((x) => x / V.length);
    // osa válce (díra, vrut, kotouček): prism(base, w) má nejdřív spodní a pak horní kruh vrcholů
    const h = V.length / 2, m0 = [0, 0, 0], m1 = [0, 0, 0];
    V.forEach((p, i) => { const t = i < h ? m0 : m1; t[0] += p[0] / h; t[1] += p[1] / h; t[2] += p[2] / h; });
    it.userData = { g: s.g, d: s.d, st: s.st, isX: s.x === 1, hideX: s.x === 2, idx, c: v3(c), axis: v3(norm(sub(m1, m0))), V };
    grp(s.g).content.add(it);
    items.push(it);
  });
  // očka: kroužek ve svislé rovině x–z
  for (const e of data.eyes) {
    const it = new Group();
    const m = material('metal', data.mats.metal); m.userData = { mat: 'metal', c0: m.color.clone(), op0: 1, tr0: false, dw0: true };
    const t = new Mesh(new TorusGeometry(e.R, e.w, 10, 32), m);
    t.position.set(...e.c); t.rotation.x = Math.PI / 2; t.castShadow = true; it.add(t);
    it.userData = { g: 'O', d: 'ocko', st: data.eye_st, c: v3(e.c), axis: new Vector3(1, 0, 0), V: [] };
    grp('O').content.add(it); items.push(it);
  }
  const meshesOf = (it) => it.children.filter((o) => o.isMesh);
  const allMeshes = (list) => list.flatMap(meshesOf);

  // slunečnice (jako viewer.js)
  const S = new Group(); root.add(S);
  const seedFill = new MeshStandardMaterial({ color: 0x2e2925, roughness: 0.9 });
  const seedPts = [];
  data.seeds.forEach(([x0, x1, y0, y1, z0, z1], bi) => {
    const box = new Mesh(new BoxGeometry(x1 - x0 - 3, y1 - y0 - 3, z1 - z0 - 2), seedFill);
    box.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2 - 1); box.receiveShadow = true;
    S.add(box);
    const st = 6.2;
    for (let x = x0 + 4; x < x1 - 3; x += st) {
      for (let y = y0 + 4; y < y1 - 3; y += st) seedPts.push([x + rnd() * 3, y + rnd() * 3, z1 - 1 + rnd()]);
      if (bi === 0) for (let z = z0 + 4; z < z1 - 3; z += st) { seedPts.push([x + rnd() * 3, y1 - 2, z + rnd() * 3]); seedPts.push([x + rnd() * 3, y0 + 2, z + rnd() * 3]); }
      else seedPts.push([x + rnd() * 3, bi === 1 ? y1 - 2 : y0 + 2, z0 + 2 + rnd() * 2]);
    }
  });
  {
    const seeds = new InstancedMesh(new SphereGeometry(1, 8, 6), new MeshStandardMaterial({ roughness: 0.55, metalness: 0 }), seedPts.length);
    const M = new Matrix4(), q = new Quaternion(), e3 = new Euler();
    const dark = new Color(0x221e1b), grey = new Color(0x6e665e), col = new Color();
    seedPts.forEach((p, i) => {
      q.setFromEuler(e3.set(rnd() * Math.PI, rnd() * Math.PI, rnd() * Math.PI));
      M.compose(new Vector3(...p), q, new Vector3(5.2, 2.6, 1.6));
      seeds.setMatrixAt(i, M);
      seeds.setColorAt(i, col.copy(dark).lerp(grey, rnd() < 0.25 ? 0.6 : rnd() * 0.25));
    });
    seeds.receiveShadow = true; S.add(seeds);
  }
  S.visible = false;
  const ZRNI_DNO = Math.min(...data.seeds.map((s) => s[4]));
  function worldVisible(o) { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; }

  // ---- poslední krok Průběhu stavby: krmítko na větvi a ptáci (jinde se neukazuje) ----
  const STROM = new Group(); STROM.visible = false; root.add(STROM);
  const Y_ = new Vector3(0, 1, 0);
  const mm = (c, r = 0.62, extra = {}) => new MeshStandardMaterial({ color: new Color(c), roughness: r, metalness: 0, ...extra });
  function valec(a, b, r, mat, r2 = r, seg = 20) {
    const A = new Vector3(...a), Bv = new Vector3(...b), d = Bv.clone().sub(A);
    const o = new Mesh(new CylinderGeometry(r2, r, d.length(), seg), mat);
    o.position.copy(A).addScaledVector(d, 0.5); o.quaternion.setFromUnitVectors(Y_, d.normalize());
    o.castShadow = true; o.receiveShadow = true; return o;
  }
  const VZ = (x) => 560 + (x + 260) * 0.035;   // výška osy větve
  const kura = mm('#6e4b33', 0.95), snih = mm('#ffffff', 0.85), provaz = mm('#d8c39a', 0.9);
  STROM.add(valec([-170, 104, VZ(-170)], [530, 130, VZ(530)], 17, kura, 12));
  STROM.add(valec([480, 128, VZ(480)], [570, 60, 670], 6.5, kura, 2.5));
  STROM.add(valec([-110, 106, VZ(-110)], [-180, 170, 650], 6, kura, 2.2));
  STROM.add(valec([150, 118, VZ(150)], [210, 175, 650], 5, kura, 2));
  for (let i = 0; i < 8; i++) {   // sníh na větvi
    const x = -140 + i * 88 + (i % 2) * 18, s = new Mesh(new SphereGeometry(1, 24, 12), snih);
    s.scale.set(34 + (i % 3) * 8, 13, 8 + (i % 2) * 2); s.position.set(x, 104 + (x + 300) * 0.03, VZ(x) + 15); s.receiveShadow = true; STROM.add(s);
  }
  for (const e of data.eyes) STROM.add(valec([e.c[0], e.c[1], e.c[2] + e.R], [e.c[0], e.c[1], VZ(e.c[0]) - 12], 1.4, provaz, 1.4, 8));
  // ==== PTÁCI 3D – ZAČÁTEK (vzhled ptáků: PTACI a ptak(); viz docs/KOLABORACE.md) ====
  // Stylizovaní roztomilí 3D ptáci (podle ilustrací v ptaci/*.png):
  // jednolitý kapkovitý tvar těla, sametově matné peří, vrstvená přiléhavá křídla s proužkem,
  // vějířovitý vykrojený ocas, dvoudílný zahnutý zobák, živé oči s odlesky a opeřená stehýnka.
  const PTACI = {
    konadra: {
      zada: '#7E9648', bricho: '#F5CE3B', brichoStin: '#DFA822', hlava: '#1E222A',
      kridlo: '#5D7994', kridloTm: '#3E546B', pruhKridlo: '#F7F8FA',
      ocas: '#4C647D', podocas: '#ECEEE8', zobakH: '#2B303A', zobakD: '#454C58', nohy: '#5B6773',
      tvar: [1.04, 0.84, 0.86], hlavaR: 0.65, hlavaPos: [0.56, 0, 0.56],
      zobak: [0.115, 0.32, 0.035],
      tvarBila: true, zatyBily: true, pruhBricho: '#1E222A',
    },
    modrinka: {
      zada: '#89A854', bricho: '#F7DC4A', brichoStin: '#DFBB2C', hlava: '#FAFAFA',
      kridlo: '#3A7EC6', kridloTm: '#275994', pruhKridlo: '#F7F8FA',
      ocas: '#316BAA', podocas: '#F2D95C', zobakH: '#2B303A', zobakD: '#48505E', nohy: '#5F6E7C',
      tvar: [1.0, 0.82, 0.84], hlavaR: 0.64, hlavaPos: [0.54, 0, 0.55],
      zobak: [0.105, 0.28, 0.03],
      cepice: '#428AD8', okoPruh: '#1B2A48', limec: '#1B2A48',
    },
    hyl: {
      zada: '#8E969F', bricho: '#EE6252', brichoStin: '#D44B3C', hlava: '#EE6252',
      kridlo: '#1D2027', kridloTm: '#14161B', pruhKridlo: '#F7F8FA',
      ocas: '#1B1D24', podocas: '#F8F9FA', zobakH: '#242830', zobakD: '#3B404A', nohy: '#555860',
      tvar: [1.04, 0.9, 0.9], hlavaR: 0.66, hlavaPos: [0.55, 0, 0.56],
      zobak: [0.175, 0.27, 0.065],
      hylCepice: '#1B1E24', bilyKostrc: true,
    },
    brhlik: {
      zada: '#6B859E', bricho: '#F0AE6F', brichoStin: '#DA904E', hlava: '#FAFAFA',
      kridlo: '#627B94', kridloTm: '#485F75', pruhKridlo: null,
      ocas: '#5B748C', podocas: '#9E4B28', zobakH: '#36404B', zobakD: '#667380', nohy: '#6D6F70',
      tvar: [1.08, 0.79, 0.8], hlavaR: 0.62, hlavaPos: [0.58, 0, 0.52],
      zobak: [0.1, 0.54, 0.008],
      brhlikCepice: '#6B859E', okoPruh: '#1B1F27', rezaveBoky: '#A24B26',
    },
  };
  const koule = new SphereGeometry(1, 24, 18);
  const ZZ = new Vector3(0, 0, 1), XX = new Vector3(1, 0, 0);

  // pomocná funkce: sestaví hladký BufferGeometry z mřížky (nu × nv) s volitelným stínováním vrcholů
  function mrizka(nu, nv, fn, closeV = false, flip = false) {
    const pos = [], col = [], idx = [];
    let hasCol = false;
    const cols = nv + (closeV ? 0 : 1);
    for (let i = 0; i <= nu; i++) {
      const u = i / nu;
      for (let j = 0; j < cols; j++) {
        const v = closeV ? (j / nv) * Math.PI * 2 : j / nv;
        const r = fn(u, v);
        pos.push(r[0], r[1], r[2]);
        if (r.length >= 6) { hasCol = true; col.push(r[3], r[4], r[5]); }
      }
    }
    for (let i = 0; i < nu; i++) {
      for (let j = 0; j < nv; j++) {
        const j1 = closeV ? (j + 1) % nv : j + 1;
        const a = i * cols + j, b = (i + 1) * cols + j, c = (i + 1) * cols + j1, d = i * cols + j1;
        if (flip) idx.push(a, d, b, b, d, c);
        else idx.push(a, b, d, b, c, d);
      }
    }
    const g = new BufferGeometry();
    g.setAttribute('position', new Float32BufferAttribute(pos, 3));
    if (hasCol) g.setAttribute('color', new Float32BufferAttribute(col, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    return g;
  }

  function ptak(druh) {
    const P = PTACI[druh], g = new Group(), telo = new Group(); g.add(telo); g.rotation.order = 'ZYX';
    const [rx, ry, rz] = P.tvar, R = P.hlavaR;
    const peri = (c, r = 0.86, extra = {}) => mm(c, r, extra);
    const periVC = (r = 0.86) => new MeshStandardMaterial({ vertexColors: true, roughness: r, metalness: 0 });
    const addM = (geo, mat, par = telo, sh = true) => { const m = new Mesh(geo, mat); m.castShadow = sh; m.receiveShadow = true; par.add(m); return m; };

    // kapkovitý povrch těla z jednotkového směru (dx dopředu, dy do strany, dz nahoru) + odsazení lift
    const bodyPt = (dx, dy, dz, lift = 0) => {
      const l = Math.hypot(dx, dy, dz) || 1;
      const nx = dx / l, ny = dy / l, nz = dz / l;
      const rear = Math.max(0, -nx), fwd = Math.max(0, nx);
      const taper = 1 - 0.54 * Math.pow(rear, 1.55);
      const chest = 1 + 0.14 * fwd * Math.max(0, -nz);
      const x = nx * rx * chest + lift * nx;
      const y = ny * ry * taper + lift * ny;
      const z = nz * rz * taper - 0.24 * Math.pow(rear, 1.5) + 0.22 * fwd * Math.max(0, nz) - 0.05 * (1 - nx * nx) + lift * nz;
      return [x, y, z];
    };

    // jemně tvarovaný povrch hlavy (lehce oválná, plnější tváře, hladký přechod k čelu)
    const headPt = (dx, dy, dz, lift = 0) => {
      const l = Math.hypot(dx, dy, dz) || 1;
      const nx = dx / l, ny = dy / l, nz = dz / l;
      const cheek = 1 + 0.05 * Math.max(0, -nz) * Math.abs(ny);
      const x = nx * (R * 1.05 + lift);
      const y = ny * (R * 0.98 * cheek + lift);
      const z = nz * (R * 0.95 + lift);
      return [x, y, z];
    };

    // povrchová záplata na libovolném tělese (surfFn) podle směru, tvaru poloměru rad(ang) a odsazení lift
    const zaplata = (par, surfFn, col, dir, radFn, lift, sym = false, nu = 10, nv = 36) => {
      const mat = peri(col, 0.86);
      for (const s of (sym ? [1, -1] : [1])) {
        const y = new Vector3(dir[0], s * dir[1], dir[2]).normalize();
        const ref = Math.abs(y.z) > 0.85 ? XX : ZZ;
        const x = new Vector3().crossVectors(y, ref).normalize();
        const z = new Vector3().crossVectors(x, y).normalize();
        const geo = mrizka(nu, nv, (u, ang) => {
          const r = u * radFn(ang, s);
          const sr = Math.sin(r), cr = Math.cos(r);
          const ca = Math.cos(ang), sa = Math.sin(ang);
          const dx = y.x * cr + (x.x * ca + z.x * sa) * sr;
          const dy = y.y * cr + (x.y * ca + z.y * sa) * sr;
          const dz = y.z * cr + (x.z * ca + z.z * sa) * sr;
          return surfFn(dx, dy, dz, lift);
        }, true, true);
        addM(geo, mat, par, false);
      }
    };

    // geodetický proužek po povrchu podél zadané 3D křivky bodů směru
    const prouzek = (par, surfFn, col, pts, sirkaFn, lift, sym = false, seg = 24) => {
      const mat = peri(col, 0.86);
      for (const s of (sym ? [1, -1] : [1])) {
        const curve = new CatmullRomCurve3(pts.map((p) => new Vector3(p[0], s * p[1], p[2]).normalize()));
        const geo = mrizka(seg, 6, (u, v) => {
          const c = curve.getPoint(u).normalize();
          const tg = curve.getTangent(u).normalize();
          const side = new Vector3().crossVectors(c, tg).normalize();
          const w = (v - 0.5) * 2 * sirkaFn(u);
          const d = c.clone().multiplyScalar(Math.cos(w)).addScaledVector(side, Math.sin(w)).normalize();
          return surfFn(d.x, d.y, d.z, lift);
        }, false, false);
        addM(geo, mat, par, false);
      }
    };

    // ---- 1. TĚLO (bříško s jemným přechodem stínu + plášť zad) ----
    const cTop = new Color(P.bricho), cBot = new Color(P.brichoStin), tmp = new Color();
    const teloGeo = mrizka(28, 36, (u, v) => {
      const th = u * Math.PI, ph = v;
      const dx = Math.cos(th), dy = Math.sin(th) * Math.sin(ph), dz = Math.sin(th) * Math.cos(ph);
      const p = bodyPt(dx, dy, dz, 0);
      const shade = clamp01((dz + 0.85) / 1.45);
      tmp.copy(cBot).lerp(cTop, shade);
      return [p[0], p[1], p[2], tmp.r, tmp.g, tmp.b];
    }, true, true);
    addM(teloGeo, periVC(0.86), telo, true);

    // plášť zad (olivová / šedá / modrošedá) – přiléhá těsně k horní části těla
    const zadaC = new Color(P.zada), zadaS = new Color(P.zada).multiplyScalar(0.86);
    const zadaGeo = mrizka(22, 24, (u, v) => {
      // u: od ocasu (0) k šíji (1), v: přes hřbet zleva doprava
      const th = (1 - u * 0.74) * Math.PI; // zezadu až na šíji
      const maxPhi = (0.34 + 0.24 * Math.sin(u * Math.PI)) * Math.PI;
      const ph = (v - 0.5) * 2 * maxPhi;
      const dx = Math.cos(th), dy = Math.sin(th) * Math.sin(ph), dz = Math.sin(th) * Math.cos(ph);
      const p = bodyPt(dx, dy, dz, 0.014);
      tmp.copy(zadaS).lerp(zadaC, clamp01(0.4 + dz * 0.65));
      return [p[0], p[1], p[2], tmp.r, tmp.g, tmp.b];
    }, false);
    addM(zadaGeo, periVC(0.86), telo, false);

    // znaky na těle podle druhu
    if (P.pruhBricho) {
      // koňadra: černá náprsenka a zužující se pruh dolů po žlutém bříšku
      prouzek(telo, bodyPt, P.pruhBricho, [
        [0.85, 0, 0.55], [0.98, 0, 0.15], [0.82, 0, -0.45], [0.35, 0, -0.92], [-0.2, 0, -0.96],
      ], (u) => (u < 0.28 ? 0.34 - u * 0.55 : 0.19 - (u - 0.28) * 0.12), 0.02, false, 26);
    }
    if (P.bilyKostrc) {
      // hýl: bílý kostřec a bílé spodní bříško
      zaplata(telo, bodyPt, '#F8F9FA', [-0.62, 0, -0.78], (a) => 0.42 + 0.1 * Math.cos(2 * a), 0.019, false, 8, 28);
      zaplata(telo, bodyPt, '#F8F9FA', [-0.88, 0, 0.46], (a) => 0.3 + 0.08 * Math.cos(2 * a), 0.019, false, 8, 24);
    }
    if (P.rezaveBoky) {
      // brhlík: kaštanově rezavé boky a podocasí
      zaplata(telo, bodyPt, P.rezaveBoky, [-0.45, 0.56, -0.68], (a) => 0.34 + 0.1 * Math.cos(2 * a), 0.019, true, 8, 26);
    }

    // ---- 2. OCAS (vějíř z 5 zaoblených per s jemným vykrojením uprostřed + podocasí) ----
    const ocas = new Group(); ocas.position.set(-0.96, 0, -0.22); ocas.rotation.y = -0.38; telo.add(ocas);
    const ocasMat = peri(P.ocas, 0.84), podocasMat = peri(P.podocas, 0.88);
    // podocasní pírka (hladký přechod z těla do ocasu)
    const pod = new Mesh(koule, podocasMat); pod.position.set(-0.08, 0, -0.08); pod.scale.set(0.32, 0.22, 0.13); ocas.add(pod);
    for (let i = -2; i <= 2; i++) {
      const t = i / 2;
      const len = 0.92 + Math.abs(t) * 0.1; // vnější pera delší → roztomilé vykrojení
      const ang = t * 0.16;
      const pero = mrizka(10, 10, (u, a) => {
        const w = Math.sin(u * Math.PI) * 0.095 + (1 - u) * 0.035;
        const thk = (1 - u * 0.5) * 0.022;
        const x = -u * len;
        const y = Math.cos(a) * w;
        const z = Math.sin(a) * thk + Math.abs(i) * 0.008;
        return [x, y, z];
      }, true, false);
      const fm = addM(pero, ocasMat, ocas, true);
      fm.rotation.z = ang;
      fm.position.set(0, t * 0.055, -Math.abs(t) * 0.012);
    }

    // ---- 3. KŘÍDLA (přiléhavé vrstvené křídlo s letkami a bílým proužkem) ----
    const kr = [1, -1].map((s) => {
      const w = new Group(); w.position.set(0.04, s * (ry * 0.78), 0.14); telo.add(w);
      // hlavní klenutý štít křídla (těsně objímá bok těla a elegantně se zužuje k ocasu)
      const kridloGeo = mrizka(16, 16, (u, a) => {
        const len = 1.26;
        const h = (0.36 * Math.sin(Math.pow(u, 0.74) * Math.PI) + 0.03 * (1 - u));
        const thk = 0.072 * Math.sin(Math.pow(u, 0.65) * Math.PI) + 0.014;
        const x = 0.16 - u * len;
        const z = Math.cos(a) * h - u * 0.42;
        const arch = Math.sin(u * Math.PI) * 0.055 - u * 0.08;
        const y = s * (Math.sin(a) * thk + arch);
        return [x, y, z];
      }, true, s > 0);
      addM(kridloGeo, peri(P.kridlo, 0.84), w, true);

      // 3 vrstvené letky vzadu (tmavší špičky peří)
      const tmMat = peri(P.kridloTm, 0.84);
      for (let f = 0; f < 3; f++) {
        const letka = mrizka(10, 10, (u, a) => {
          const x = -0.2 - f * 0.12 - u * (0.76 - f * 0.05);
          const h = (0.125 - f * 0.016) * Math.sin(Math.pow(u, 0.72) * Math.PI);
          const thk = 0.024 * Math.sin(u * Math.PI) + 0.008;
          const z = -0.09 - f * 0.08 - u * 0.32 + Math.cos(a) * h;
          const y = s * (0.045 - f * 0.014 + Math.sin(a) * thk - u * 0.07);
          return [x, y, z];
        }, true, s > 0);
        addM(letka, tmMat, w, false);
      }

      // výrazný bílý proužek přes vnější povrch křídla (koňadra, modřinka, hýl)
      if (P.pruhKridlo) {
        const pruhGeo = mrizka(12, 10, (u, a) => {
          const wU = 0.28 + u * 0.24; // běží přes střed křídla
          const x = 0.16 - wU * 1.26;
          const z = (0.28 - u * 0.56) - wU * 0.42 + Math.cos(a) * 0.036;
          const baseY = Math.sin(wU * Math.PI) * 0.055 - wU * 0.08 + 0.072 * Math.sin(Math.pow(wU, 0.65) * Math.PI) + 0.018;
          const y = s * (baseY + Math.sin(a) * 0.016);
          return [x, y, z];
        }, true, s > 0);
        addM(pruhGeo, peri(P.pruhKridlo, 0.82), w, false);
      }
      return w;
    });

    // ---- 4. HLAVA (hladká oválná + přesná druhová kresba přilepená k povrchu) ----
    const hl = new Group(); hl.position.set(...P.hlavaPos); telo.add(hl);
    const hlavaGeo = mrizka(24, 32, (u, v) => {
      const th = u * Math.PI, ph = v;
      return headPt(Math.sin(th) * Math.cos(ph), Math.sin(th) * Math.sin(ph), Math.cos(th), 0);
    }, true);
    addM(hlavaGeo, peri(P.hlava, 0.84), hl, true);

    if (P.tvarBila) {
      // koňadra: velké zakulacené bílé tváře + malá bílá skvrnka v týle
      zaplata(hl, headPt, '#FAFAFA', [0.22, 0.91, -0.24], (a) => {
        const c = Math.cos(a), sn = Math.sin(a);
        return 0.45 + 0.08 * c - 0.06 * sn;
      }, 0.015, true, 10, 32);
      if (P.zatyBily) zaplata(hl, headPt, '#F4F5EE', [-0.88, 0, -0.18], (a) => 0.18 + 0.04 * Math.cos(2 * a), 0.014, false, 6, 20);
    }
    if (P.cepice) {
      // modřinka: blankytná čepička nahoře (symetrická vlevo/vpravo, nechává čisté bílé čelo a obočí)
      zaplata(hl, headPt, P.cepice, [0.04, 0, 0.999], (a) => 0.85 - 0.03 * Math.sin(a), 0.014, false, 12, 40);
    }
    if (P.limec) {
      // modřinka: tmavě modrý límeček a šíje obepínající bílé tváře
      prouzek(hl, headPt, P.limec, [
        [0.48, 0, -0.82], [0.24, 0.76, -0.54], [-0.24, 0.9, -0.26], [-0.74, 0.54, -0.1], [-0.96, 0, 0.06],
      ], (u) => 0.16 + 0.07 * Math.sin(u * Math.PI), 0.013, true, 24);
    }
    if (P.brhlikCepice) {
      // brhlík: modrošedé temeno až ke kořeni zobáku a horní hraně proužku oka (žádné bílé čelo, jen bílé tváře a hrdlo)
      zaplata(hl, headPt, P.brhlikCepice, [0.08, 0, 0.997], (a) => 1.52 + 0.07 * Math.sin(a), 0.013, false, 14, 44);
    }
    if (P.okoPruh) {
      // modřinka a brhlík: plynulý, přirozeně vodorovný tmavý proužek od zobáku přes oko k šíji
      prouzek(hl, headPt, P.okoPruh, [
        [0.93, 0.24, -0.03], [0.8, 0.52, 0.04], [0.56, 0.81, 0.09], [0.04, 0.96, 0.04], [-0.52, 0.78, -0.14], [-0.9, 0.3, -0.22],
      ], (u) => {
        if (druh === 'brhlik') {
          return u < 0.15 ? 0.055 + 0.03 * (u / 0.15) : (u > 0.85 ? 0.095 * ((1 - u) / 0.15 + 0.15) : 0.085 + 0.04 * Math.sin((u - 0.15) * Math.PI));
        }
        return u < 0.18 ? 0.042 + 0.016 * (u / 0.18) : (u > 0.82 ? 0.075 * ((1 - u) / 0.18 + 0.15) : 0.058 + 0.028 * Math.sin((u - 0.18) * Math.PI));
      }, 0.018, true, 28);
    }
    if (P.hylCepice) {
      // hýl: sytě černá kápě pokrývající temeno, čelo i oči + černá maska kolem zobáku (symetrická, jako v hyl.png)
      zaplata(hl, headPt, P.hylCepice, [0.22, 0, 0.975], (a) => 1.32 + 0.16 * Math.sin(a) + 0.08 * Math.cos(a) * Math.cos(a), 0.015, false, 14, 44);
      zaplata(hl, headPt, P.hylCepice, [0.97, 0, -0.14], (a) => 0.48 + 0.06 * Math.cos(2 * a), 0.015, false, 10, 32);
    }

    // ---- 5. OČI (usazené přirozeně v hlavě, tmavě hnědá duhovka + přesně orientovaný dvojitý odlesk) ----
    const okoMat = new MeshStandardMaterial({ color: new Color('#141112'), roughness: 0.06, metalness: 0.06 });
    const duhovkaMat = new MeshStandardMaterial({ color: new Color('#3B271D'), roughness: 0.2, metalness: 0 });
    const leskMat = new MeshBasicMaterial({ color: 0xffffff });
    const eyeZ = (druh === 'modrinka' || druh === 'brhlik') ? 0.09 : 0.14;
    for (const s of [1, -1]) {
      const ed = new Vector3(0.56, s * 0.81, eyeZ).normalize();
      const ep = headPt(ed.x, ed.y, ed.z, -0.045);
      const eyeG = new Group(); eyeG.position.set(...ep);
      // explicitní báze: eyeX = dopředu podél oka, eyeY = vždy světově nahoru, eyeZ = ven z hlavy
      const eyeX = new Vector3().crossVectors(ZZ, ed).normalize().multiplyScalar(s);
      const eyeY = new Vector3().crossVectors(ed, eyeX).normalize();
      eyeG.quaternion.setFromRotationMatrix(new Matrix4().makeBasis(eyeX, eyeY, ed));
      hl.add(eyeG);
      const ir = new Mesh(koule, duhovkaMat); ir.scale.set(0.14, 0.14, 0.078); eyeG.add(ir);
      const pu = new Mesh(koule, okoMat); pu.position.set(0, 0, 0.024); pu.scale.set(0.12, 0.12, 0.084); eyeG.add(pu);
      // hlavní ostrý odlesk nahoře vpředu + malý sekundární odlesk dole vzadu
      const l1 = new Mesh(koule, leskMat); l1.position.set(0.036, 0.042, 0.094); l1.scale.set(0.036, 0.036, 0.016); eyeG.add(l1);
      const l2 = new Mesh(koule, leskMat); l2.position.set(-0.038, -0.036, 0.091); l2.scale.set(0.016, 0.016, 0.01); eyeG.add(l2);
    }

    // ---- 6. DVOU-DÍLNÝ ZAHNUTÝ ZOBÁK (horní a dolní čelist) ----
    const [zr, zd, zCurve] = P.zobak;
    const zobG = new Group(); zobG.position.set(R * 0.96, 0, -0.035); hl.add(zobG);
    const zobH = mrizka(12, 14, (u, a) => {
      const t = Math.pow(1 - u, 0.82);
      const x = u * zd;
      const y = Math.cos(a) * zr * t;
      const rawZ = Math.sin(a) * zr * 0.78 * t;
      const z = (rawZ > 0 ? rawZ : rawZ * 0.25) - zCurve * u * u + 0.01 * t;
      return [x, y, z];
    }, true, true);
    addM(zobH, peri(P.zobakH, 0.36), zobG, true);
    const zobD = mrizka(10, 12, (u, a) => {
      const t = Math.pow(1 - u, 0.88);
      const x = u * (zd * 0.86);
      const y = Math.cos(a) * (zr * 0.76) * t;
      const rawZ = Math.sin(a) * (zr * 0.56) * t;
      const z = (rawZ < 0 ? rawZ : rawZ * 0.2) - zCurve * 0.55 * u * u - 0.012 * t;
      return [x, y, z];
    }, true, true);
    addM(zobD, peri(P.zobakD, 0.44), zobG, false);

    // ---- 7. NOŽKY (opeřená stehýnka + šikmé běháky + klenuté prsty na z = -1.18) ----
    const nohy = new Group(); telo.add(nohy);
    const nm = peri(P.nohy, 0.68);
    const stehnoMat = peri(P.bilyKostrc ? '#F8F9FA' : P.brichoStin, 0.88);
    for (const s of [1, -1]) {
      const sy = s * 0.26;
      // nadýchané opeřené stehýnko pod bříškem
      const st = new Mesh(koule, stehnoMat); st.position.set(0.02, sy, -0.78); st.scale.set(0.15, 0.13, 0.14); nohy.add(st);
      // šikmý běhák (od paty vzadu dolů-dopředu k prstům)
      const kotnik = [-0.04, sy, -0.82], pata = [0.14, sy, -1.14];
      nohy.add(valec(kotnik, pata, 0.042, nm, 0.036, 8));
      // 3 přední klenuté prsty (dva články pro přirozený oblouk na bidýlku)
      for (const u of [-0.42, 0, 0.42]) {
        const mid = [pata[0] + Math.cos(u) * 0.15, sy + Math.sin(u) * 0.12, -1.135];
        const tip = [pata[0] + Math.cos(u) * 0.27, sy + Math.sin(u) * 0.2, -1.18];
        const p1 = valec(pata, mid, 0.032, nm, 0.028, 6); p1.castShadow = false; nohy.add(p1);
        const p2 = valec(mid, tip, 0.028, nm, 0.018, 6); p2.castShadow = false; nohy.add(p2);
      }
      // zadní prst (palec)
      const back = valec(pata, [pata[0] - 0.17, sy, -1.18], 0.03, nm, 0.018, 6); back.castShadow = false; nohy.add(back);
    }

    g.scale.setScalar(25);
    return { g, telo, hl, kr, nohy };
  }
  // ==== PTÁCI 3D – KONEC ====
  // kam si sednou: [druh, místo (mm), natočení, dráha letu (body mimo střechu), zpoždění s]
  // dráhy začínají vysoko po stranách a za krmítkem (kamera je vpředu vpravo, +x +y) – ptáci nesmí letět těsně kolem kamery
  const SEDI = [
    ['konadra', [92, 212, 38], 0.5, [[820, -260, 660], [540, 300, 330], [170, 340, 110], [108, 262, 76]], 0.4],
    ['modrinka', [290, 130, 38], 1.25, [[950, -150, 700], [640, 120, 380], [430, 150, 120], [345, 135, 80]], 1.5],
    ['hyl', [430, 122, VZ(430) + 17], 1.9, [[1000, -200, 800], [760, -60, 700], [540, 60, 650]], 2.6],
    ['brhlik', [70, 118, 250], 1.35, [[-700, 600, 750], [-420, 400, 560], [-150, 220, 380], [10, 140, 300]], 3.6],
  ];
  // na úvodním 3D (bez větve): sedí na krmítku, při otevření/rozložení odletí a pak se vrátí
  const DOMA = [
    ['konadra', [92, 212, 38], 0.5, [[820, -260, 660], [540, 300, 330], [170, 340, 110], [108, 262, 76]], 0.3],
    ['modrinka', [290, 130, 38], 1.25, [[950, -150, 700], [640, 120, 380], [430, 150, 120], [345, 135, 80]], 1.2],
    ['hyl', [205, 10, 38], -1.45, [[300, -900, 600], [260, -450, 300], [220, -140, 90], [208, -42, 70]], 2.0],
    ['brhlik', [70, 118, 250], 1.35, [[-700, 600, 750], [-420, 400, 560], [-150, 220, 380], [10, 140, 300]], 2.9],
  ];
  const LET = 2.8, ODLET = 2.0;
  const JMENA = { konadra: 'Sýkora koňadra', modrinka: 'Sýkora modřinka', hyl: 'Hýl obecný', brhlik: 'Brhlík lesní' };
  function hejno(defs, parent) {
    const ptaci = defs.map(([d, p, h, cesta, t0]) => {
      const b = ptak(d); parent.add(b.g); b.g.visible = false; b.g.userData.druh = d;
      const cil = new Vector3(...p); cil.z += 25 * 1.18;
      const stin = []; b.g.traverse((o) => { if (o.isMesh && o.castShadow) stin.push(o); });
      return { ...b, cil, body: cesta.map((c) => new Vector3(...c)), h, t0, f: Math.random() * 6, faze: 'pryc', ts: 0, draha: null, stin, stinOn: true, stinOk: false };
    });
    // stín jen u sedícího ptáka, a jen když pod ním (ve směru slunce) je blízko plocha – letící pták by kreslil šedou skvrnu daleko na zemi
    const setStin = (b, on) => { if (b.stinOn !== on) { b.stinOn = on; b.stin.forEach((o) => { o.castShadow = on; }); } };
    ptaci.forEach((b) => setStin(b, false));
    const sRay = new Raycaster(), sP = new Vector3(), sD = new Vector3();
    function stinBlizko(b) {
      root.updateMatrixWorld(true);
      b.g.getWorldPosition(sP); sD.copy(sun.position).normalize().negate();
      sRay.set(sP, sD); sRay.far = 160;
      const cile = [ground, ...pickable.filter((o) => !o.isInstancedMesh && worldVisible(o)), ...(STROM.visible ? STROM.children : [])];
      return sRay.intersectObjects(cile, false).length > 0;
    }
    let chce = false;
    const prilet = (b, kdy) => { b.faze = 'prilet'; b.ts = kdy; b.draha = new CatmullRomCurve3([...b.body, b.cil], false, 'centripetal'); };
    function nastav(want, now) {
      if (want === chce) return; chce = want;
      for (const b of ptaci) {
        if (want && b.faze === 'pryc') prilet(b, now + b.t0 * 1000);
        else if (!want && b.faze === 'prilet' && now < b.ts) b.faze = 'pryc';
        else if (!want && (b.faze === 'sedi' || b.faze === 'prilet')) {
          const cur = b.g.position.clone();
          b.draha = new CatmullRomCurve3(b.faze === 'sedi' ? [cur, ...b.body.slice().reverse()] : [cur, b.body[0]], false, 'centripetal');
          b.faze = 'odlet'; b.ts = now + Math.random() * 250;
        }
      }
    }
    function reset() { chce = false; for (const b of ptaci) { b.faze = 'pryc'; b.g.visible = false; } }
    function snimek(now) {
      let aktivni = 0;
      for (const b of ptaci) {
        setStin(b, b.faze === 'sedi' && b.stinOk);
        if (b.faze === 'pryc') { b.g.visible = false; continue; }
        aktivni = Math.max(aktivni, b.faze === 'sedi' ? 1 : 2);
        const t = (now - b.ts) / 1000;
        if (b.faze !== 'sedi') {
          if (t < 0) { b.g.visible = false; continue; }
          b.g.visible = true;
          const pri = b.faze === 'prilet', k = clamp01(t / (pri ? LET : ODLET)), e = pri ? 1 - Math.pow(1 - k, 2.2) : k * k;
          const pos = b.draha.getPointAt(e), tg = b.draha.getTangentAt(Math.min(Math.max(e, 0.001), 0.999));
          b.g.position.copy(pos);
          b.g.rotation.set(0, -Math.asin(Math.max(-1, Math.min(1, tg.z))) * 0.5 * (pri ? 1 - k * k : 1), Math.atan2(tg.y, tg.x));
          const m = Math.sin(now / 1000 * 26 + b.f) * 0.95;
          b.kr[0].rotation.x = -m; b.kr[1].rotation.x = m; b.nohy.visible = pri ? k > 0.85 : k < 0.12;
          b.telo.rotation.y = -0.15; b.telo.position.z = 0; b.hl.rotation.set(0, 0, 0);
          if (k >= 1) {
            if (pri) { b.faze = 'sedi'; b.ts = now; b.stinOk = stinBlizko(b); }
            else if (chce) prilet(b, now + 400 + b.t0 * 500);
            else { b.faze = 'pryc'; b.g.visible = false; }
          }
        } else {
          b.g.visible = true;
          b.g.rotation.y = 0; b.g.rotation.z += (b.h - b.g.rotation.z) * 0.15;
          b.kr[0].rotation.x = b.kr[1].rotation.x = 0; b.nohy.visible = true; b.telo.rotation.y = 0;
          const zob = Math.pow(Math.max(0, Math.sin(t * 2.1 + b.f)), 6);   // zobání a rozhlížení
          b.hl.rotation.set(0, zob * 0.7, Math.sin(t * 0.9 + b.f) * 0.35 * (1 - zob));
          b.telo.position.z = Math.abs(Math.sin(t * 3 + b.f)) * 0.04;
          if (Math.sin(t * 0.7 + b.f) > 0.985) { const m = Math.sin(t * 40) * 0.6; b.kr[0].rotation.x = -m; b.kr[1].rotation.x = m; }   // občas zamává
        }
      }
      return aktivni;
    }
    return { nastav, reset, snimek };
  }
  const strom = hejno(SEDI, STROM);

  // ================= STAV STAVBY PO ETAPÁCH (stejná pravidla jako Průběh stavby v Pomocníkovi) =================
  const N = data.etapy.length;
  const WOOD = new Color(data.mats.wood.c);
  const appear = (u) => { const [p, m] = u.st || [0, 0]; return p < NE ? p : m; };
  const gone = (u) => (u.st && u.st.length > 2 ? u.st[2] : NE);
  const paintSt = (u) => (u.st && u.st.length > 3 ? u.st[3] : -1);
  const paintable = (m) => ['green', 'yellow', 'red'].includes(m.material.userData.mat);
  function visAt(u, s) {
    const a = s >= appear(u), base = a && s < gone(u), now = u.st && u.st[1] === s;
    if (u.isX) {
      if (data.screws[u.g]) return a && (now || u.d === 'vrut35' || u.d === 'vrut3');   // hlavy malých vrutů v pantech a plexi zůstávají vidět
      return base && /^(dira4|dira8|odtok)$/.test(u.d);
    }
    if (u.hideX) return base && !now;
    return base;
  }
  const montaz = (g) => { const sc = data.screws[g]; return sc ? sc.st : (data.grp_st[g] || [0, 0])[1]; };
  const grpE = (g, s) => (s >= montaz(g) ? 0 : 1);

  let cur = 0, lidAng = 0;
  const pend = new Set(), pendG = new Set(), animG = {}, offG = {}, flipG = {};
  const qI = new Quaternion(), qT = new Quaternion(), vC = new Vector3(), vT = new Vector3();
  // otočení budky (víko a kolík jsou vzadu): 0 = čelem ke kameře, 1 = otočená o 180° kolem svislé osy
  let tocit = 0;
  const STRED = new Vector3(150, 110, 0), OSA_Z = new Vector3(0, 0, 1);
  const qTurn = () => new Quaternion().setFromAxisAngle(OSA_Z, Math.PI * tocit);
  function poseGroup(g, e) {
    const o = G[g], ck = data.cek[g], sc = data.screws[g];
    if (ck) {
      const qR = qTurn();
      qT.set(...ck.q); o.outer.quaternion.slerpQuaternions(qR, qT, e);
      vC.set(...ck.c); vT.set(...ck.t);
      const c0 = vC.clone().sub(STRED).applyQuaternion(qR).add(STRED);
      const p = c0.lerp(vT, e); p.z += Math.sin(Math.PI * e) * 110;   // obloukem nad ostatními díly
      o.outer.position.copy(p.sub(vC.clone().applyQuaternion(o.outer.quaternion)));
    } else if (sc) { o.outer.quaternion.identity(); o.outer.position.set(sc.w[0] * sc.pull * e, sc.w[1] * sc.pull * e, sc.w[2] * sc.pull * e); }
    else if (g !== 'T') { const qR = qTurn(); o.outer.quaternion.copy(qR); o.outer.position.copy(STRED).sub(STRED.clone().applyQuaternion(qR)); }
    else { o.outer.quaternion.identity(); o.outer.position.set(0, 0, 0); }
    if (offG[g]) o.outer.position.add(offG[g]);
    if (flipG[g] && ck) {   // obrácení desky kolem její podélné osy (nadzvedne se, ať nezajede do stolu)
      const f = flipG[g], Qf = new Quaternion().setFromAxisAngle(new Vector3(1, 0, 0), Math.PI * f);
      const pc = vT.set(...ck.t).add(offG[g] || new Vector3()); pc.z += 0;
      o.outer.quaternion.premultiply(Qf);
      o.outer.position.sub(pc).applyQuaternion(Qf).add(pc); o.outer.position.z += Math.sin(Math.PI * f) * 130;
    }
  }
  function applyState() {
    const s = cur;
    for (const g of Object.keys(G)) poseGroup(g, animG[g] ?? grpE(g, pendG.has(g) ? s - 1 : s));
    G.F.pivot.rotation.x = lidAng;
    for (const it of items) {
      const u = it.userData, ss = pend.has(it) ? s - 1 : s;
      it.visible = u.force ?? visAt(u, ss);
      for (const m of meshesOf(it)) if (paintable(m)) m.material.color.copy(ss < paintSt(u) ? WOOD : m.material.userData.c0);
    }
    root.updateMatrixWorld(true);
  }
  function setStage(s, withPend) {
    cur = s; pend.clear(); pendG.clear();
    if (withPend && s > 0) {
      for (const it of items) { const u = it.userData; if (visAt(u, s) !== visAt(u, s - 1) || (paintSt(u) === s && meshesOf(it).some(paintable))) pend.add(it); }
      for (const g of Object.keys(G)) if (grpE(g, s) !== grpE(g, s - 1)) pendG.add(g);
    }
    S.visible = s > N - 2 || (s === N - 2 && !withPend); S.scale.z = 1; S.position.z = 0;
    STROM.visible = s === N - 1; ground.position.y = STROM.visible ? -320 : 0;
    if (!STROM.visible) strom.reset();
    applyState();
  }
  const resolve = (list) => { for (const it of list) pend.delete(it); applyState(); };
  const P = (f) => [...pend].filter((it) => f(it.userData, it));

  // ================= HODINY FILMU: tweeny jdou podle filmového času (pauza, rychlost) =================
  let ft = 0, speed = 1, paused = false, run = 0;
  let K = 1;   // tempo etapy: příprava dílů svižněji, montáž o něco pomaleji (Jan: začátek ~3×, montáž ~2×)
  const tempo = (s) => (s <= 18 ? 0.18 : 0.26);
  const tws = [];
  function tween(ms, fn) {
    const my = run;
    return new Promise((res, rej) => { tws.push({ t0: ft, ms: Math.max(1, ms * K), fn, res, rej, my }); });
  }
  const sleep = (ms) => tween(ms, null);
  function tickTweens() {
    for (const tw of tws.slice()) {
      if (tw.my !== run) { tws.splice(tws.indexOf(tw), 1); tw.rej(ABORT); continue; }
      const k = clamp01((ft - tw.t0) / tw.ms);
      if (tw.fn) tw.fn(k);
      if (k >= 1) { tws.splice(tws.indexOf(tw), 1); tw.res(); }
    }
  }

  // ================= KAMERA: střed, azimut, výška, vzdálenost; let obloukem nad stolem =================
  const Y = new Vector3(0, 1, 0);
  const cam = { t: new Vector3(0, 60, 250), az: 2.6, el: 0.7, d: 2400 };
  // skutečná kamera (vis) plynule dobíhá požadovaný záběr (cam): žádné zastavení a cuknutí mezi přelety
  const vis = { t: cam.t.clone(), az: cam.az, el: cam.el, d: cam.d };
  const snapVis = () => { vis.t.copy(cam.t); vis.az = cam.az; vis.el = cam.el; vis.d = cam.d; };
  function tickVis(dt) {
    const k = 1 - Math.exp(-dt * 3);
    vis.t.lerp(cam.t, k);
    vis.az += Math.atan2(Math.sin(cam.az - vis.az), Math.cos(cam.az - vis.az)) * k;
    vis.el += (cam.el - vis.el) * k;
    vis.d = Math.exp(Math.log(vis.d) + (Math.log(cam.d) - Math.log(vis.d)) * k);
  }
  let camFree = false;   // pauza / konec: kamerou otáčí divák
  const dirOf = (az, el) => new Vector3(Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az));
  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true; controls.dampingFactor = 0.08; controls.enabled = true;
  // střed otáčení = místo, kde se právě pracuje: hrot viditelného nářadí, jinak díl přímo uprostřed obrazu
  let stredCil = null;
  const rayS = new Raycaster();
  function stredDeni() {
    const t = Object.values(tools).find((x) => x.visible && x !== tools.pokos);
    if (t) return t.getWorldPosition(new Vector3());
    rayS.set(camera.position, controls.target.clone().sub(camera.position).normalize());
    const hit = rayS.intersectObjects(items.filter((it) => it.visible), true)[0];
    return hit ? hit.point.clone() : null;
  }
  function priStartu() {   // v pauze a na konci: volná kamera, otáčí se kolem místa, kde se pracuje
    if (!(paused || konec)) return;
    const f = stredDeni(); if (f) stredCil = { z: controls.target.clone(), f, t0: performance.now() };
  }
  controls.addEventListener('start', priStartu);
  // za běhu filmu: jeden prst jen nakloní / natočí pohled, kamera dál sleduje film; po puštění se náklon sám vrátí
  let natAz = 0, natEl = 0, prst = null, natPustil = 0, natZ = null;
  canvas.addEventListener('pointerdown', (e) => {
    if (paused || konec || prst) return;
    prst = { id: e.pointerId, x: e.clientX, y: e.clientY }; natZ = null;
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener('pointermove', (e) => {
    if (!prst || e.pointerId !== prst.id) return;
    const sc = 5.5 / Math.max(300, canvas.clientWidth);
    natAz -= (e.clientX - prst.x) * sc; natEl += (e.clientY - prst.y) * sc * 0.8;
    natAz = Math.max(-1.6, Math.min(1.6, natAz)); natEl = Math.max(-0.9 - cam.el * 0, Math.min(0.9, natEl));
    prst.x = e.clientX; prst.y = e.clientY;
  });
  const pustPrst = (e) => { if (prst && e.pointerId === prst.id) { prst = null; natPustil = performance.now(); } };
  canvas.addEventListener('pointerup', pustPrst); canvas.addEventListener('pointercancel', pustPrst);
  function tickNaklon(now) {   // po puštění chvilku drží, pak se svižně vrátí do záběru filmu
    if (prst || (!natAz && !natEl)) return;
    if (now - natPustil < VRAT_PO) return;
    if (!natZ) natZ = { az: natAz, el: natEl, t0: now };
    const k = easeS(Math.min(1, (now - natZ.t0) / VRAT_MS));
    natAz = natZ.az * (1 - k); natEl = natZ.el * (1 - k);
    if (k >= 1) { natAz = natEl = 0; natZ = null; }
  }
  controls.maxPolarAngle = Math.PI * 0.95; controls.minDistance = 150; controls.maxDistance = 5000; controls.screenSpacePanning = true;
  let panelH = 0;
  function viewOffset() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    panelH = ui && ui.panelH ? Math.min(h * 0.45, ui.panelH()) : 0;
    if (w && h && panelH) camera.setViewOffset(w, h, 0, panelH / 2, w, h); else camera.clearViewOffset();
  }
  function fitD(pts, t, dir, pad) {
    const h = canvas.clientHeight || 1, w = canvas.clientWidth || 1;
    const fwd = dir.clone().negate(), right = new Vector3().crossVectors(fwd, Y).normalize(), up = new Vector3().crossVectors(right, fwd);
    const tv = Math.tan(MathUtils.degToRad(camera.fov) / 2), tanV = tv * (h - panelH) / h / pad, tanH = tv * w / h / pad;
    let d = 0;
    for (const p of pts) {
      const r = p.clone().sub(t), z = r.dot(dir);
      d = Math.max(d, z + Math.abs(r.dot(right)) / tanH, z + Math.abs(r.dot(up)) / tanV);
    }
    return Math.max(d, 260);
  }
  const corners = (b) => { const o = []; for (let i = 0; i < 8; i++) o.push(new Vector3(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z)); return o; };
  function wbox(list) {
    root.updateMatrixWorld(true);
    const b = new Box3();
    for (const x of list) {
      if (x.isBox3) b.union(x);
      else if (x.isVector3) b.expandByPoint(x);
      else if (x.userData && x.userData.V) for (const m of meshesOf(x)) b.expandByObject(m);
      else b.expandByObject(x);
    }
    return b;
  }
  // Kamera stojí vždy před pracovním místem (díly leží za ním) a skoro se nehýbe:
  // požadovaný úhel se jen jemně natočí kolem jednoho směru.
  const AZ0 = Math.PI - 0.3;
  const zezadu = () => cur >= 24;   // od pantů do konce zezadu (strana víka) – kamera se otočí jen jednou   // panty, víko, kolík a slunečnice (víko se otvírá dozadu): kamera obletí dozadu
  const klidAz = (az) => AZ0 + 0.12 * (az + 0.4) + (zezadu() ? Math.PI : 0);
  const klidEl = (el) => (el < 0 ? Math.max(el, -0.3) : 0.66 + 0.18 * (Math.min(el, 1.1) - 0.5));   // malé výkyvy výšky, pod stůl jen mírně
  function shot(list, { az = null, el = null, pad = 1.2, grow = 0, bok = 0, elAbs = null } = {}) {
    az = az == null ? cam.az : klidAz(az) + bok; el = elAbs ?? (el == null ? cam.el : klidEl(el)); pad *= 1.12;
    const b = wbox(list); if (grow) b.expandByScalar(grow);
    const t = b.getCenter(new Vector3());
    return { t, az, el, d: fitD(corners(b), t, dirOf(az, el), pad) };
  }
  let drift0 = 0;
  // divák může kamerou otáčet i během filmu; po chvilce bez dotyku se plynule vrátí do záběru filmu
  let navrat = null, drzi = false, pustil = 0;
  const VRAT_PO = 1000, VRAT_MS = 700;   // návrat kamery: brzy a svižně
  function startNavrat() { navrat = { t0: performance.now(), pos: camera.position.clone(), tgt: controls.target.clone() }; camFree = false; drzi = false; }
  function camApply() {
    if (camFree) return;
    const el = Math.max(-1.35, Math.min(1.5, vis.el + natEl));
    const pos = dirOf(vis.az + natAz, el).multiplyScalar(vis.d).add(vis.t);
    if (navrat) {
      const k = easeS(Math.min(1, (performance.now() - navrat.t0) / VRAT_MS));
      camera.position.lerpVectors(navrat.pos, pos, k);
      controls.target.lerpVectors(navrat.tgt, vis.t, k);
      camera.lookAt(controls.target);
      if (k >= 1) navrat = null;
      return;
    }
    camera.position.copy(pos);
    camera.lookAt(vis.t); controls.target.copy(vis.t);
  }
  function camFromView() {   // po pauze, kdy divák otáčel: film pokračuje odtud
    const r = camera.position.clone().sub(controls.target);
    cam.t.copy(controls.target); cam.d = r.length(); cam.el = Math.asin(Math.max(-1, Math.min(1, r.y / cam.d))); cam.az = Math.atan2(r.x, r.z);
    snapVis();
  }
  let flyN = 0;
  function fly(to, ms = 1800, { long = false } = {}) {
    const my = ++flyN;
    const f = { t: cam.t.clone(), az: cam.az, el: cam.el, d: cam.d };
    let daz = to.az - f.az;
    if (!long) daz = Math.atan2(Math.sin(daz), Math.cos(daz));
    // kamera se hýbe, jen když musí: nový záběr se vejde do současného a není v něm moc malý → zůstane stát
    const tv = Math.tan(MathUtils.degToRad(camera.fov) / 2);
    if (Math.abs(daz) < 0.3 && Math.abs(to.el - f.el) < 0.3 && to.d > 0.5 * f.d
        && f.t.distanceTo(to.t) / tv * 0.8 + to.d < 0.98 * f.d) { flyN++; return Promise.resolve(); }
    const lift = Math.min(0.1, f.t.distanceTo(to.t) / 4000);   // dlouhý přelet: kamera se cestou zvedne nad stůl
    const D = Math.max(ms * Math.max(K, 0.55), 650) / K;
    // film nečeká na dolet kamery: akce začne, zatímco kamera ještě plynule dojíždí
    return Promise.race([sleep(D * 0.5), tween(D, (k) => {   // plynulost dodá dobíhání kamery (vis)
      if (my !== flyN) return;
      const e = easeS(k);
      cam.t.lerpVectors(f.t, to.t, e); cam.az = f.az + daz * e;
      cam.el = f.el + (to.el - f.el) * e + lift * Math.sin(Math.PI * e);
      cam.d = Math.exp(Math.log(f.d) + (Math.log(to.d) - Math.log(f.d)) * e);
    })]);
  }
  const zaber = (list, o = {}) => fly(shot(list, o), o.ms ?? 1800, o);

  // ================= NÁŘADÍ (jednoduché tvary, mm) =================
  const mat = (c, o = {}) => new MeshStandardMaterial({ color: new Color(c), roughness: 0.6, metalness: 0, ...o });
  const box = (sx, sy, sz, m, x = 0, y = 0, z = 0) => { const o = new Mesh(new BoxGeometry(sx, sy, sz), m); o.position.set(x, y, z); o.castShadow = true; return o; };
  const valecY = (r, h, m, y0 = 0, seg = 20, r2 = r) => { const o = new Mesh(new CylinderGeometry(r2, r, h, seg), m); o.position.y = y0 + h / 2; o.castShadow = true; return o; };
  const OCEL = mat('#c9ced6', { metalness: 0.65, roughness: 0.32, side: DoubleSide }), TMAVA = mat('#2b2f36', { roughness: 0.5 });
  const DREVO_R = mat('#b07a4a'), DIA_COL = { 2: '#1E8A3A', 4: '#C8102E', 8: '#0B5CAD' };
  const tools = {};
  const toolRoot = new Group(); scene.add(toolRoot);
  // japonská pilka: list podél +X (0…250), zuby na y = 0, rukojeť za x < 0
  {
    const g = new Group();
    // podle skutečné pilky v balení (nákupní seznam): list bez hřbetu, zuby na obou hranách, modrožlutá plastová rukojeť
    const zub = mat('#8d939c', { metalness: 0.6, roughness: 0.4 });
    g.add(box(230, 50, 0.8, OCEL, 115, 25, 0));
    g.add(box(230, 3, 1.1, zub, 115, 1.5, 0)); g.add(box(230, 3, 1.1, zub, 115, 48.5, 0));
    const krk = new Mesh(new CylinderGeometry(5, 5, 40, 10), OCEL); krk.rotation.z = Math.PI / 2; krk.position.set(-18, 25, 0); g.add(krk);
    const modra = mat('#1565C0', { roughness: 0.45 }), zluta = mat('#F7C600', { roughness: 0.45 });
    const ruk = new Mesh(new CylinderGeometry(13, 15, 170, 18), modra); ruk.rotation.z = Math.PI / 2; ruk.position.set(-125, 25, 0); ruk.castShadow = true; g.add(ruk);
    for (const x of [-48, -205]) { const p = new Mesh(new CylinderGeometry(15.5, 15.5, 14, 18), zluta); p.rotation.z = Math.PI / 2; p.position.set(x, 25, 0); g.add(p); }
    tools.pila = g;
  }
  // pokosnice: dvě stěny se zářezem uprostřed, podél +X
  {
    const g = new Group(), m = mat('#23272e', { roughness: 0.5 }), L = 285, W = 26, H = 40, T = 8, slot = 3;   // černá plastová, jako v balení
    for (const sz of [-1, 1]) for (const sx of [-1, 1]) g.add(box((L - slot) / 2, H, T, m, sx * (L + slot) / 4, H / 2, sz * (W / 2 + T / 2)));
    g.add(box(L, 5, W + 2 * T, m, 0, -2.5, 0));
    tools.pokos = g;
  }
  // vrtačka (aku, pistolová): špička vrtáku v počátku, osa vrtáku +Y; sklíčidlo, oranžové tělo, gumová rukojeť do strany, baterie
  const soustruh = (prof, m, seg = 32) => { const o = new Mesh(new LatheGeometry(prof.map(([r, y]) => new Vector2(r, y)), seg), m); o.castShadow = true; return o; };
  {
    const g = new Group(), spin = new Group(); g.add(spin);
    const ORANZ = mat('#F28C28', { roughness: 0.42 }), GUMA = mat('#2a2e35', { roughness: 0.8 }), CHROM = mat('#d9dde3', { metalness: 0.85, roughness: 0.25 });
    const bit = valecY(1, 62, OCEL, 0, 12); spin.add(bit);
    const pruh = valecY(1.2, 8, mat('#C8102E'), 44, 12); spin.add(pruh);
    const paskaV = valecY(1.8, 7, mat('#EFE6C8', { roughness: 0.9 }), 0, 16); paskaV.visible = false; spin.add(paskaV);   // páska = hloubkový doraz
    // sklíčidlo: kuželové, černé s drážkami a chromovým kroužkem
    spin.add(soustruh([[0, 60], [5, 60], [9, 64], [13, 72], [15, 82], [15.5, 96], [14, 100], [0, 100]], GUMA));
    for (let i = 0; i < 8; i++) { const r = box(1.6, 22, 2.4, mat('#3a3f47'), 0, 85, 0); r.position.set(Math.cos(i * Math.PI / 4) * 15.3, 85, Math.sin(i * Math.PI / 4) * 15.3); r.rotation.y = -i * Math.PI / 4; spin.add(r); }
    g.add(soustruh([[0, 100], [16, 100], [17, 104], [16, 108], [0, 108]], CHROM));
    // tělo s motorem: oblé, oranžové, vzadu tmavé víčko s větracími štěrbinami
    g.add(soustruh([[0, 106], [19, 106], [24, 116], [27, 140], [28.5, 175], [28, 205], [26, 222], [0, 222]], ORANZ));
    g.add(soustruh([[0, 222], [26, 222], [24, 232], [18, 240], [8, 244], [0, 245]], GUMA));
    for (let i = 0; i < 3; i++) g.add(soustruh([[28.6, 186 + i * 7], [29.2, 187 + i * 7], [29.2, 190 + i * 7], [28.6, 191 + i * 7]], GUMA));
    // rukojeť: gumová kapsle šikmo do strany, přechod v oranžové
    const ruk = new Mesh(new CapsuleGeometry(15, 52, 8, 20), GUMA); ruk.castShadow = true;
    ruk.position.set(68, 208, 0); ruk.rotation.z = -1.32; ruk.scale.set(1.05, 1, 1.3); g.add(ruk);
    const krk = new Mesh(new CapsuleGeometry(17, 20, 8, 20), ORANZ); krk.position.set(30, 200, 0); krk.rotation.z = -1.32; krk.scale.set(1, 1, 1.2); g.add(krk);
    const spoust = box(14, 10, 12, mat('#C8102E', { roughness: 0.4 }), 40, 182, 0); spoust.rotation.z = -0.25; g.add(spoust);
    // baterie na konci rukojeti
    const bat = new Group(); bat.position.set(118, 222, 0); bat.rotation.z = -1.32 - Math.PI / 2; g.add(bat);
    const batT = new Mesh(new CapsuleGeometry(14, 40, 6, 16), GUMA); batT.rotation.z = Math.PI / 2; batT.scale.set(1, 1, 1.8); batT.castShadow = true; bat.add(batT);
    const batP = new Mesh(new CapsuleGeometry(5, 50, 4, 12), ORANZ); batP.rotation.z = Math.PI / 2; batP.position.y = 12; batP.scale.set(1, 1, 4.6); bat.add(batP);
    g.userData = { spin, bit, pruh, setBit(d) { bit.scale.set(d / 2, bit.scale.y, d / 2); pruh.scale.set(d / 2, 1, d / 2); pruh.material.color.set(DIA_COL[d] || '#888'); paskaV.scale.set(d / 2, 1, d / 2); },
      paska(mm) { paskaV.visible = mm != null; if (mm != null) paskaV.position.y = mm; } };
    tools.vrtacka = g;
  }
  // štětec: konec štětin v počátku, násada nahoru
  {
    const g = new Group(), stet = mat('#E9C46A', { roughness: 0.9 });
    g.add(box(38, 28, 11, stet, 0, 14, 0)); g.add(box(40, 16, 12, OCEL, 0, 33, 0));
    g.add(valecY(6.5, 140, mat('#c58b52'), 41, 14, 5));
    g.userData = { stet };
    tools.stetec = g;
  }
  // šroubovák: hrot v počátku, násada nahoru
  const CHROM_S = mat('#d9dde3', { metalness: 0.85, roughness: 0.25 });
  {
    const g = new Group(), spin = new Group(); g.add(spin);
    spin.add(valecY(2.6, 95, CHROM_S, 4, 12, 2.6)); spin.add(soustruh([[0, 0], [1.2, 0.5], [2.6, 4], [0, 4]], CHROM_S, 12));   // dřík a hrot PH
    spin.add(soustruh([[0, 95], [7, 95], [9, 100], [12, 112], [13.5, 135], [15, 170], [14, 185], [10, 192], [0, 194]], mat('#C8102E', { roughness: 0.35 }), 24));
    for (let i = 0; i < 6; i++) { const r = box(4, 60, 3, mat('#22262c', { roughness: 0.8 }), 0, 0, 0); const a = i * Math.PI / 3; r.position.set(Math.cos(a) * 14, 150, Math.sin(a) * 14); r.rotation.y = -a; spin.add(r); }
    g.userData = { spin };
    tools.srob = g;
  }
  // kladívko: úder v počátku směrem −Y, otáčí se kolem konce násady (pivot), + hřebík (důlčík)
  {
    const g = new Group(), inner = new Group(); g.add(inner);
    inner.position.set(-230, -40, 0);
    inner.add(valecY(11, 64, mat('#5b6370', { metalness: 0.5, roughness: 0.35 }), 0, 18));
    const n = box(232, 14, 11, DREVO_R, 0, 0, 0); n.position.set(118, 40, 0); inner.add(n);
    tools.kladivo = g;
    const s = new Group(); s.add(valecY(1.5, 78, OCEL, 0, 10, 1.5)); s.add(valecY(3.6, 2, OCEL, 78, 14));   // hřebík 3 × 80 jako důlčík
    tools.spendlik = s;
  }
  // lepidlo (bílá lahvička s modrou etiketou a žlutou špičkou, jako ikona v návodu): špička v počátku, lahvička nahoru
  {
    const g = new Group(), bila = mat('#f4f5f7', { roughness: 0.35 });
    g.add(soustruh([[0, 0], [1.2, 0], [2.5, 4], [6, 22], [7, 24], [0, 24]], mat('#F7D117', { roughness: 0.4 }), 20));
    g.add(soustruh([[0, 22], [8, 22], [12, 28], [16, 36], [16.5, 96], [15, 100], [0, 101]], bila, 28));
    g.add(soustruh([[16.8, 50], [16.9, 50], [16.9, 80], [16.8, 80]], mat('#0A6CC4', { roughness: 0.4 }), 28));
    tools.lepidlo = g;
  }
  const rbox = (sx, sy, sz, r, m, x = 0, y = 0, z = 0) => { const o = new Mesh(new RoundedBoxGeometry(sx, sy, sz, 3, r), m); o.position.set(x, y, z); o.castShadow = true; return o; };
  // brusná houbička: černá (jako v balení), spodek v počátku, delší strana podél +X
  {
    const g = new Group(), cv = document.createElement('canvas'); cv.width = cv.height = 64;
    const cx = cv.getContext('2d'); cx.fillStyle = '#16171a'; cx.fillRect(0, 0, 64, 64);
    for (let i = 0; i < 700; i++) { const v = 22 + Math.floor(rnd() * 26); cx.fillStyle = `rgb(${v},${v},${v + 3})`; cx.fillRect(rnd() * 64, rnd() * 64, 1, 1); }
    const tx = new CanvasTexture(cv); tx.wrapS = tx.wrapT = RepeatWrapping; tx.repeat.set(2, 2);
    g.add(rbox(100, 26, 68, 7, new MeshStandardMaterial({ map: tx, roughness: 1 }), 0, 13, 0));
    tools.houba = g;
  }
  // svinovací metr: žluté oblé pouzdro s černým gumovým pásem, pásek podél +X (háček v počátku), délka se mění
  {
    const g = new Group(), cv = document.createElement('canvas'); cv.width = 512; cv.height = 32;
    const cx = cv.getContext('2d'); cx.fillStyle = '#F7D117'; cx.fillRect(0, 0, 512, 32); cx.fillStyle = '#1b1b1b';
    for (let i = 0; i < 100; i++) cx.fillRect(i * 5.12, 0, 1.2, i % 10 === 0 ? 14 : i % 5 === 0 ? 10 : 6);
    cx.fillStyle = '#C8102E'; cx.font = 'bold 13px sans-serif'; cx.fillText('10', 3, 28);
    const tx = new CanvasTexture(cv); tx.wrapS = RepeatWrapping;
    const pasek = new Mesh(new BoxGeometry(1, 0.6, 19), [mat('#d9b90f'), mat('#d9b90f'), new MeshStandardMaterial({ map: tx, roughness: 0.45, metalness: 0.15 }), mat('#d9b90f'), mat('#d9b90f'), mat('#d9b90f')]);
    pasek.position.y = 0.3; pasek.receiveShadow = true; g.add(pasek);
    const MOSAZ = mat('#C9A227', { metalness: 0.7, roughness: 0.3 });
    g.add(box(1.4, 9, 19, MOSAZ, -0.7, -3.5, 0)); g.add(box(4, 0.8, 19, MOSAZ, 1.3, 0.9, 0));   // háček přes konec
    const tvar = (w, h, r, r0) => { const sh = new Shape(); sh.moveTo(r0, 0); sh.lineTo(w - r, 0); sh.quadraticCurveTo(w, 0, w, r); sh.lineTo(w, h - r); sh.quadraticCurveTo(w, h, w - r, h); sh.lineTo(r, h); sh.quadraticCurveTo(0, h, 0, h - r); sh.lineTo(0, r0); sh.quadraticCurveTo(0, 0, r0, 0); return sh; };
    const pouzdro = new Group(); g.add(pouzdro);
    const ext = (sh, d, bev, m) => { const geo = new ExtrudeGeometry(sh, { depth: d, bevelEnabled: true, bevelThickness: bev, bevelSize: bev, bevelSegments: 4, curveSegments: 16 }); geo.translate(0, 0, -d / 2); const o = new Mesh(geo, m); o.castShadow = true; return o; };
    pouzdro.add(ext(tvar(66, 66, 20, 5), 26, 3, mat('#F7C600', { roughness: 0.4 })));
    const pas = ext(tvar(66, 66, 20, 5), 12, 4.2, mat('#2a2e35', { roughness: 0.85 })); pouzdro.add(pas);   // gumový pás po obvodu
    for (const sz of [-1, 1]) { const k = new Mesh(new CylinderGeometry(17, 17, 2, 32), mat('#c9ced6', { metalness: 0.7, roughness: 0.3 })); k.rotation.x = Math.PI / 2; k.position.set(36, 36, sz * 15.5); pouzdro.add(k); }
    pouzdro.add(rbox(16, 8, 10, 3, mat('#C8102E', { roughness: 0.4 }), 18, 69, 0));   // aretace
    g.userData = { delka(L) { pasek.scale.x = Math.max(1, L); pasek.position.x = L / 2; tx.repeat.x = L / 100; pouzdro.position.x = L; } };
    g.userData.delka(1);
    tools.metr = g;
  }
  // tužka: šestiboká žlutá, hrot v počátku, osa +Y
  {
    const g = new Group();
    g.add(valecY(0.2, 4, mat('#333'), 0, 12, 1.0));
    g.add(valecY(1.0, 14, mat('#E2B07a'), 3.5, 16, 3.7));
    g.add(valecY(3.8, 140, mat('#F7C600', { roughness: 0.5 }), 17, 6));
    g.add(valecY(3.9, 9, mat('#c9ced6', { metalness: 0.7, roughness: 0.3 }), 157, 16));
    g.add(valecY(3.7, 9, mat('#F28FA0', { roughness: 0.8 }), 166, 16));
    tools.tuzka = g;
  }
  for (const t of Object.values(tools)) { t.visible = false; toolRoot.add(t); }
  const temps = new Set();   // dočasné kusy (šablona, zbytek hranolku, barva za štětcem)
  function temp(o, parent = scene) { parent.add(o); temps.add(o); return o; }
  function untemp(o) { o.parent && o.parent.remove(o); temps.delete(o); }
  // piliny a třísky
  const chipsG = new Group(); scene.add(chipsG);
  const chipGeo = new BoxGeometry(2.2, 1.2, 2.2), chipMat = mat('#e8cf9e', { roughness: 0.9 });
  const chipsL = [];
  function piliny(p, n = 2, sp = 1) {
    for (let i = 0; i < n; i++) {
      let c = chipsL.find((x) => !x.o.visible);
      if (!c) { if (chipsL.length > 160) return; c = { o: new Mesh(chipGeo, chipMat), v: new Vector3() }; chipsG.add(c.o); chipsL.push(c); }
      c.o.visible = true; c.o.position.copy(p); c.o.rotation.set(rnd() * 3, rnd() * 3, rnd() * 3);
      c.v.set((rnd() - 0.5) * 220 * sp, (60 + rnd() * 140) * sp, (rnd() - 0.5) * 220 * sp); c.life = 0.5 + rnd() * 0.3;
    }
  }
  const smetPiliny = () => { for (const c of chipsL) c.o.visible = false; };   // při šroubování žádné piliny
  function tickChips(dt) {
    for (const c of chipsL) {
      if (!c.o.visible) continue;
      c.v.y -= 900 * dt; c.o.position.addScaledVector(c.v, dt);
      if (c.o.position.y < ground.position.y + 0.6) { c.o.position.y = ground.position.y + 0.6; c.v.multiplyScalar(0.3); c.v.y = 0; }
      c.life -= dt; if (c.life <= 0) c.o.visible = false;
    }
  }
  const qBasis = (u, h) => new Quaternion().setFromRotationMatrix(new Matrix4().makeBasis(u, h, new Vector3().crossVectors(u, h)));
  const qUp = (dir) => new Quaternion().setFromUnitVectors(Y, dir.clone().normalize());

  // zvýraznění: krátce se rozsvítí
  function glow(list, ms = 700, col = 0xffc23a) {
    const ms_ = allMeshes(list).map((m) => m.material).filter((m) => m.emissive);
    tween(ms, (k) => { const i = Math.sin(Math.PI * k) * 0.5; ms_.forEach((m) => { m.emissive.setHex(col); m.emissiveIntensity = i; }); if (k >= 1) ms_.forEach((m) => m.emissive.setHex(0)); }).catch(() => {});
  }
  function fade(list, a) {   // průhlednost položek (1 = normální)
    for (const m of allMeshes(list)) {
      const u = m.material.userData, tr = u.tr0 || a < 0.999;
      if (tr !== m.material.transparent) { m.material.transparent = tr; m.material.needsUpdate = true; }
      m.material.opacity = (u.op0 ?? 1) * a; m.material.depthWrite = (u.dw0 ?? true) && a > 0.999;
    }
    for (const it of list) for (const l of it.children) if (l.isLineSegments) l.material.opacity = l.material.userData.op0 * a;
  }
  // položka se dá posunout ve světových souřadnicích (rodič může být natočený)
  function shiftWorld(it, from, to) {
    const p = it.parent; it.position.copy(p.worldToLocal(to.clone())).sub(p.worldToLocal(from.clone()));
  }
  const wc = (it) => { root.updateMatrixWorld(true); return it.localToWorld(it.userData.c.clone()); };   // i s vlastním posunem položky

  // ---- díra: kde je, odkud se vrtá ----
  const DIRY = new Set(['dira2', 'dira4', 'dira8', 'odtok', 'dirka', 'dulek']);
  function host(it) {
    const c = wc(it); let best = null, bv = Infinity;
    for (const o of items) {
      if (o === it || o.userData.g !== it.userData.g || DIRY.has(o.userData.d) || o.userData.isX || !o.visible) continue;
      const b = wbox([o]); if (!b.clone().expandByScalar(3).containsPoint(c)) continue;
      const s = b.getSize(new Vector3()), v = s.x * s.y * s.z; if (v < bv) { bv = v; best = b; }
    }
    return best;
  }
  function diraInfo(it) {
    root.updateMatrixWorld(true);
    const u = it.userData, c = wc(it), ax = u.axis.clone().transformDirection(it.parent.matrixWorld);
    let hl = 0; const cc = [u.c.x, u.c.y, u.c.z], aa = [u.axis.x, u.axis.y, u.axis.z];
    for (const p of u.V) hl = Math.max(hl, Math.abs(dot(sub(p, cc), aa)));
    let out;
    if (Math.abs(ax.y) > 0.3) out = ax.clone().multiplyScalar(Math.sign(ax.y));
    else { const hb = host(it); const s = hb ? Math.sign(ax.dot(c.clone().sub(hb.getCenter(new Vector3())))) || 1 : 1; out = ax.clone().multiplyScalar(s); }
    return { c, out, entry: c.clone().addScaledVector(out, hl), len: 2 * hl };
  }
  // díry blízko u sebe (ústí + válec díry) = jedna díra
  function shluky(list, r = 4) {
    const out = [];
    for (const it of list) { const c = wc(it); const s = out.find((x) => x.c.distanceTo(c) < r); if (s) s.items.push(it); else out.push({ c, items: [it] }); }
    return out;
  }
  function had(list) {   // pořadí jako had: řádky podle z, v nich střídavě podle x
    const rows = [];
    for (const s of list.slice().sort((a, b) => a.c.z - b.c.z)) { const r = rows.find((x) => Math.abs(x.z - s.c.z) < 25); if (r) r.l.push(s); else rows.push({ z: s.c.z, l: [s] }); }
    return rows.flatMap((r, i) => r.l.sort((a, b) => (i % 2 ? b.c.x - a.c.x : a.c.x - b.c.x)));
  }

  // ================= AKCE =================
  async function presun(tool, pos, q, ms) {
    const p0 = tool.position.clone(), q0 = tool.quaternion.clone();
    if (!tool.visible) { tool.visible = true; tool.position.copy(pos).add(new Vector3(0, 160, 0)); tool.quaternion.copy(q); p0.copy(tool.position); q0.copy(q); }
    await tween(ms, (k) => { const e = easeS(k); tool.position.lerpVectors(p0, pos, e); tool.quaternion.slerpQuaternions(q0, q, e); });
  }
  // vrtání jedné díry
  async function vrtej(sh, dia, t = 1, hloubka = null) {
    const D = tools.vrtacka, h = diraInfo(sh.items.find((x) => x.userData.isX) || sh.items[0]);
    if (D.visible && D.userData.dia !== dia) {   // výměna vrtáku
      const b = D.userData.bit;
      await tween(250, (k) => b.scale.y = 1 - k);
      D.userData.setBit(dia);
      await tween(250, (k) => b.scale.y = k);
    } else D.userData.setBit(dia);
    D.userData.dia = dia;
    D.userData.paska(hloubka != null && dia !== 4 ? hloubka : null);   // vrtá se na hloubku: páska na vrtáku jako doraz
    const q = qUp(h.out), above = h.entry.clone().addScaledVector(h.out, 30), deep = h.entry.clone().addScaledVector(h.out, -(hloubka ?? Math.min(h.len + 1, 20)));
    await presun(D, above, q, 550 * t);
    D.userData.spinning = true;
    await tween(1000 * t, (k) => { D.position.lerpVectors(above, deep, easeS(k)); if (k > 0.15 && t > 0.2) piliny(h.entry, 1, 0.6); });
    resolve(sh.items); if (t > 0.2) glow(sh.items, 500);
    await tween(380 * t, (k) => D.position.lerpVectors(deep, above, easeS(k)));
    D.userData.spinning = false;
  }
  // důlek: hřebík a kladívko
  async function dulek(sh, t = 1) {
    const K = tools.kladivo, Sp = tools.spendlik, h = diraInfo(sh.items[0]);
    const q = qUp(h.out), strike = h.entry.clone().addScaledVector(h.out, 80.5);
    const piv = strike.clone().add(new Vector3(230, 40, 0).applyQuaternion(q));
    const rot = (a) => q.clone().multiply(new Quaternion().setFromAxisAngle(new Vector3(0, 0, 1), a));
    Sp.visible = true; Sp.position.copy(h.entry); Sp.quaternion.copy(q);
    await presun(K, piv, rot(-0.75), 450 * t);
    for (const [a, b, ms] of [[-0.75, 0, 130], [0, -0.45, 160], [-0.45, 0, 110]]) {
      await tween(ms * Math.max(0.6, t), (k) => { K.quaternion.copy(rot(a + (b - a) * k)); });
      if (b === 0) Sp.position.addScaledVector(h.out, -1);
    }
    Sp.visible = false; resolve(sh.items); if (t > 0.2) glow(sh.items, 400);
    await tween(160 * t, (k) => K.quaternion.copy(rot(-0.75 * k)));
  }
  // šablona: bílý papír na desku (ležící desky A, D)
  function sablona(it) {
    const b = wbox([it]), s = b.getSize(new Vector3());
    const m = new Mesh(new PlaneGeometry(s.x + 8, s.z + 8), new MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0, roughness: 1, depthWrite: false, side: DoubleSide }));
    m.rotation.x = -Math.PI / 2; m.position.set((b.min.x + b.max.x) / 2, b.max.y + 0.7, (b.min.z + b.max.z) / 2);
    return temp(m);
  }
  async function sablonyNa(list, op = 0.55) {
    const sh = list.map(sablona);
    await tween(700, (k) => sh.forEach((m) => { m.material.opacity = op * k; }));
    return { pryc: () => tween(600, (k) => sh.forEach((m) => { m.material.opacity = op * (1 - k); m.position.y += 0.6; })).then(() => sh.forEach(untemp)) };
  }
  // řez pilkou podél čáry a–b na desce s normálou n (roh štítu)
  async function rezPilou(a, b, n, ms, rychle = false) {
    const Pl = tools.pila, L = b.clone().sub(a).normalize(), A = 0.25;
    const u = L.clone().multiplyScalar(Math.cos(A)).addScaledVector(n, -Math.sin(A)).normalize(), hh = L.clone().multiplyScalar(Math.sin(A)).addScaledVector(n, Math.cos(A)).normalize();
    const q = qBasis(u, hh);
    const at = (front, stroke) => front.clone().addScaledVector(n, -9).sub(new Vector3(190 + stroke, 0, 0).applyQuaternion(q));
    await presun(Pl, at(a, 0), q, rychle ? 200 : 600);
    const tahy = rychle ? 1 : Math.max(2, Math.round(ms / 650));
    await tween(ms, (k) => { const f = a.clone().lerp(b, easeS(k)); Pl.position.copy(at(f, Math.sin(k * Math.PI * 2 * tahy) * 38)); if (rnd() < 0.5) piliny(f, 1, 0.5); });
  }
  // řez v pokosnici: hranolek / kulatina podél světové osy X, řez v místě x
  async function rezPokos(x, z, vyska, ms, rychle = false) {
    const Pk = tools.pokos, Pl = tools.pila;
    const qk = new Quaternion();
    if (!Pk.visible) { Pk.visible = true; Pk.position.set(x, 0, z); Pk.quaternion.copy(qk); }
    else { const p0 = Pk.position.clone(); await tween(rychle ? 120 : 500, (k) => Pk.position.lerpVectors(p0, new Vector3(x, 0, z), easeS(k))); }
    const u = new Vector3(0, 0, 1), q = qBasis(u, Y.clone());
    const at = (y, stroke) => new Vector3(x, y, z).sub(new Vector3(125 + stroke, 0, 0).applyQuaternion(q));
    await presun(Pl, at(vyska + 4, 0), q, rychle ? 120 : 500);
    const tahy = rychle ? 1 : Math.max(2, Math.round(ms / 600));
    await tween(ms, (k) => { Pl.position.copy(at(vyska + 4 - (vyska + 3.5) * k, Math.sin(k * Math.PI * 2 * tahy) * (rychle ? 70 : 50))); if (rnd() < (rychle ? 0.9 : 0.6)) piliny(new Vector3(x, vyska * (1 - k) + 1, z), 1, 0.6); });
    await tween(rychle ? 90 : 300, (k) => Pl.position.copy(at(0.5 + 40 * k, 0)));
  }
  // díl přeletí ze stolu na své místo
  async function priletG(gs, ms = 1900, rozestup = 0) {
    await Promise.all(gs.map((g, i) => sleep(i * rozestup).then(() => tween(ms, (k) => { animG[g] = 1 - ease(k); applyState(); })).then(() => { delete animG[g]; pendG.delete(g); applyState(); })));
  }
  // vrut: šroubovák ho zašroubuje
  const vrutDelka = {};
  function vrutHlava(sg) {
    const sc = data.screws[sg];
    if (vrutDelka[sg] == null) { let L = 0; for (const it of items) if (it.userData.g === sg) for (const p of it.userData.V) L = Math.max(L, dot(sub(p, sc.a), sc.w)); vrutDelka[sg] = L; }
    return [sc.a[0] + sc.w[0] * vrutDelka[sg], sc.a[1] + sc.w[1] * vrutDelka[sg], sc.a[2] + sc.w[2] * vrutDelka[sg]];
  }
  async function srob(sg, t = 1, maly = false) {
    smetPiliny();
    const sc = data.screws[sg], Sr = tools.srob, its = items.filter((it) => it.userData.g === sg);
    Sr.scale.setScalar(maly ? 0.75 : 1);
    animG[sg] = 1; resolve(its);
    const headW = () => { root.updateMatrixWorld(true); return G[sg].outer.localToWorld(v3(vrutHlava(sg))); };
    const wW = v3(sc.w).transformDirection(G[sc.in].content.matrixWorld);
    const q = qUp(wW);
    await presun(Sr, headW().addScaledVector(wW, 1.5), q, 450 * t);
    Sr.userData.spinning = true;
    await tween(1100 * t, (k) => { animG[sg] = 1 - k; applyState(); Sr.position.copy(headW().addScaledVector(wW, 1.5)); });
    Sr.userData.spinning = false;
    delete animG[sg]; pendG.delete(sg); applyState();
    const b = G[sg].outer.localToWorld(v3(sc.b));   // díra ø4 se zaplní vrutem
    resolve(P((u, it) => u.d === 'dira4' && wc(it).distanceTo(b) < 12));
    await tween(220 * t, (k) => Sr.position.copy(headW().addScaledVector(wW, 1.5 + 50 * k)));
  }
  async function predvrt(sg, t = 0.8) {   // předvrtání ø2 v místě vrutu (zelený vrták)
    const sc = data.screws[sg], D = tools.vrtacka;
    root.updateMatrixWorld(true);
    const wW = v3(sc.w).transformDirection(G[sc.in].content.matrixWorld);
    const tip = G[sc.in].content.localToWorld(v3(vrutHlava(sg)));   // hlava vrutu v cíli = ústí díry
    if (D.visible && D.userData.dia !== 2) { const b = D.userData.bit; await tween(200, (k) => b.scale.y = 1 - k); D.userData.setBit(2); await tween(200, (k) => b.scale.y = k); }
    else D.userData.setBit(2);
    D.userData.dia = 2; D.userData.paska(null);
    const q = qUp(wW), above = tip.clone().addScaledVector(wW, 30), deep = tip.clone().addScaledVector(wW, -18);
    await presun(D, above, q, 500 * t);
    D.userData.spinning = true;
    await tween(800 * t, (k) => { D.position.lerpVectors(above, deep, easeS(k)); if (k > 0.3 && rnd() < 0.4) piliny(tip, 1, 0.4); });
    await tween(300 * t, (k) => D.position.lerpVectors(deep, above.clone().addScaledVector(wW, 60), easeS(k)));
    D.userData.spinning = false; D.visible = false;
  }
  async function srobVse(sgs, { pomalu = 2, maly = false } = {}) {
    root.updateMatrixWorld(true);
    sgs = had(sgs.map((g) => ({ g, c: G[g].outer.localToWorld(v3(data.screws[g].b)) }))).map((x) => x.g);
    if (sgs.length) await predvrt(sgs[0]);
    for (let i = 0; i < Math.min(pomalu, sgs.length); i++) await srob(sgs[i], 1, maly);
    tools.srob.visible = false;
    const zb = sgs.slice(pomalu); if (!zb.length) return;
    akce('Další vruty', true);
    for (const g of zb) { animG[g] = 1; resolve(items.filter((it) => it.userData.g === g)); }
    await tween(800, (k) => { zb.forEach((g, j) => { animG[g] = 1 - ease(clamp01(k * 2 - j / zb.length)); }); applyState(); });
    for (const g of zb) { delete animG[g]; pendG.delete(g); }
    applyState();
    for (const g of zb) { const b = G[g].outer.localToWorld(v3(data.screws[g].b)); resolve(P((u, it) => u.d === 'dira4' && wc(it).distanceTo(b) < 12)); }
  }
  // natírání štětcem: barva přibývá za štětcem (ořezová rovina)
  async function natri(list, ms) {
    root.updateMatrixWorld(true);
    const ms_ = allMeshes(list).filter(paintable); if (!ms_.length) { resolve(list); return; }
    const b = wbox(ms_.map((m) => m.parent)), s = b.getSize(new Vector3());
    const ax = s.x >= s.z ? 'x' : 'z', bx = ax === 'x' ? 'z' : 'x';
    const aV = ax === 'x' ? new Vector3(1, 0, 0) : new Vector3(0, 0, 1);
    const plane = new Plane(aV.clone().negate(), b.min[ax] - 6);
    const col = ms_[0].material.userData.c0;
    const kopie = ms_.map((m) => {
      const cm = m.material.clone(); cm.color.copy(m.material.userData.c0); cm.clippingPlanes = [plane];
      cm.polygonOffset = true; cm.polygonOffsetFactor = -1; cm.polygonOffsetUnits = -4;
      const o = new Mesh(m.geometry, cm); o.position.copy(m.position); o.quaternion.copy(m.quaternion);
      return temp(o, m.parent);
    });
    const St = tools.stetec; St.userData.stet.color.copy(col);
    const vse = allMeshes(list);
    const ray = new Raycaster(), tahy = Math.max(2, Math.round(s[ax] / 55)), half = Math.max(4, s[bx] / 2 - 8), cb = (b.min[bx] + b.max[bx]) / 2;
    const hd = new Vector3(0, Math.cos(0.45), 0).addScaledVector(aV, -Math.sin(0.45)).normalize(), q = qUp(hd);
    const bod = (front, side) => {
      const p = new Vector3(); p[ax] = front; p[bx] = side; p.y = b.max.y + 300;
      ray.set(p, new Vector3(0, -1, 0));
      const hit = ray.intersectObjects(vse, false)[0];
      p.y = hit ? hit.point.y : b.max.y; return p;
    };
    await presun(St, bod(b.min[ax] + 4, cb + half), q, 600);
    await tween(ms, (k) => {
      const front = b.min[ax] - 6 + (s[ax] + 12) * k;
      plane.constant = front;
      St.position.copy(bod(Math.max(b.min[ax] + 2, Math.min(b.max[ax] - 2, front - 4)), cb + Math.cos(k * Math.PI * 2 * tahy) * half));
    });
    resolve(list); kopie.forEach((o) => { o.material.dispose(); untemp(o); });
  }
  // kotoučky přeletí ze stolu na desku (lepení)
  // kapky lepidla: první dvě nanese lahvička, ostatní naskočí; kapka zmizí pod kotoučkem
  const kapkaGeo = new SphereGeometry(4.2, 14, 10), kapkaMat = mat('#fbfbf7', { roughness: 0.2 });
  async function lepidlo(body) {
    const L = tools.lepidlo, q = qUp(Y), kapky = new Map();
    const kapka = (c) => { const k = temp(new Mesh(kapkaGeo, kapkaMat)); k.position.copy(c).add(new Vector3(0, -3.5, 0)); k.scale.set(1, 0.01, 1); kapky.set(c, k); return k; };
    for (const c of body.slice(0, 2)) {
      await presun(L, c.clone().add(new Vector3(0, 14, 0)), q, 450);
      const k = kapka(c);
      await tween(450, (t) => { const e = easeS(t); L.position.y = c.y + 14 - 8 * Math.sin(Math.PI * e); L.scale.set(1 + 0.06 * Math.sin(Math.PI * e), 1, 1 + 0.06 * Math.sin(Math.PI * e)); k.scale.set(e, 0.45 * e + 0.01, e); });
    }
    const p0 = L.position.clone();
    await tween(250, (t) => L.position.copy(p0).add(new Vector3(0, 200 * t, 0))); L.visible = false; L.scale.set(1, 1, 1);
    const zb = body.slice(2).map(kapka); let n = 0;
    await tween(350, (t) => { const m = Math.ceil(t * zb.length); for (; n < m; n++) zb[n].scale.set(1, 0.45, 1); });
    return kapky;
  }
  async function prilep(src, tgt, duly = [], { ms = 900, rozestup = 260 } = {}) {
    const zbyle = src.slice();
    const tg = had(tgt.map((it) => ({ it, c: wc(it) })));
    const kapky = await lepidlo(tg.map((x) => x.c));
    const prace = tg.map(({ it, c }, i) => {
      let bi = 0; zbyle.forEach((s, j) => { if (wc(s).distanceTo(c) < wc(zbyle[bi]).distanceTo(c)) bi = j; });
      const s = zbyle.splice(bi, 1)[0];
      return sleep(i * rozestup).then(async () => {
        const from = wc(s);
        resolve([s]); it.userData.force = true; applyState();
        await tween(ms, (k) => { const e = ease(k); const p = from.clone().lerp(c, e); p.y += Math.sin(Math.PI * e) * 90; shiftWorld(it, c, p); });
        it.position.set(0, 0, 0); delete it.userData.force;
        const kp = kapky.get(c); if (kp) untemp(kp);
        const d = duly.filter((x) => pend.has(x)).sort((a, b) => wc(a).distanceTo(c) - wc(b).distanceTo(c))[0];
        resolve(d && wc(d).distanceTo(c) < 15 ? [it, d] : [it]); glow([it], 400);
      });
    });
    await Promise.all(prace);
  }

  // čára řezu rohu štítu: přepona trojúhelníku na horní ploše desky
  function rezCara(r) {
    const V = r.userData.V, tri = V.slice(0, 3), off = sub(V[3], V[0]), E3 = [[0, 1], [1, 2], [2, 0]];
    let bi = 0, bl = 0; E3.forEach(([x, y], j) => { const l = Math.hypot(...sub(tri[x], tri[y])); if (l > bl) { bl = l; bi = j; } });
    const [ia, ib] = E3[bi];
    root.updateMatrixWorld(true);
    const W = (p) => r.localToWorld(v3(p)), P2 = (p) => [p[0] + off[0], p[1] + off[1], p[2] + off[2]];
    const a0 = W(tri[ia]), a1 = W(P2(tri[ia])), top = a1.y > a0.y;
    const pick = (p) => (top ? W(P2(p)) : W(p));
    return { A: pick(tri[ia]), B: pick(tri[ib]), n: (top ? a1.clone().sub(a0) : a0.clone().sub(a1)).normalize() };
  }
  // ---- díl, na kterém se pracuje, se přesune stranou na volné místo (nářadí pak nezasahuje do ostatních dílů) ----
  let kulNs = null;
  const MISTO = () => (cur < 19 ? new Vector3(0, 0, -60) : new Vector3(0, 0, -340));   // pracovní místo vpředu, před kamerou
  async function vyjmi(list, cam = null, ms = 900) {
    const gs = new Set(), its = [];
    for (const it of list) { const g = it.userData.g; if (data.cek[g]) gs.add(g); else its.push(it); }
    const b = wbox(list), c = b.getCenter(new Vector3()), w = MISTO();
    const dw = new Vector3(w.x - c.x, 0, w.z - c.z), dm = new Vector3(-dw.x, dw.z, 0);   // svět → souřadnice modelu
    const pose = (e) => {
      const lift = Math.sin(Math.PI * e) * 80;
      for (const g of gs) offG[g] = dm.clone().multiplyScalar(e).setZ(lift);
      for (const it of its) it.position.copy(dm).multiplyScalar(e).setZ(lift);
      applyState();
    };
    const pohyb = tween(ms, (k) => pose(ease(k)));
    // záběr drží pracovní místo i místo, odkud díl přijel (a kam se vrátí)
    const oba = () => shot([b, b.clone().translate(dw)], { ...cam, pad: (cam.pad ?? 1.2) * 0.92 });
    if (cam) await Promise.all([pohyb, fly(oba(), ms * 1.1)]); else await pohyb;
    return {
      dm,
      vrat: async (t = ms) => { await Promise.all([tween(t, (k) => pose(1 - ease(k))), cam ? fly(oba(), t) : null]); for (const g of gs) delete offG[g]; for (const it of its) it.position.set(0, 0, 0); applyState(); },
    };
  }

  // ================= SCÉNÁŘ: co se v které etapě děje =================
  const akce = (t, ff = false) => ui && ui.akce && ui.akce(t, ff);
  const RYCHLE = 0.07;   // opakované kroky: první dva ukázat, zbytek „přetočit“
  // opakované kroky: první dva ukázat celé, zbytek naskáče naráz (jako kotoučky na střechu)
  async function opakuj(list, fn, text, dalsi, nastroj) {
    if (text) akce(text);
    for (let i = 0; i < Math.min(2, list.length); i++) await fn(list[i], 1, i);
    const zb = list.slice(2); if (!zb.length) return;
    if (dalsi) akce(dalsi, true);
    if (nastroj) { const t = nastroj, p0 = t.position.clone(); await tween(250, (k) => t.position.copy(p0).add(new Vector3(0, 220 * k, 0))); t.visible = false; t.userData.spinning = false; }
    await naskakej(zb.map((x) => x.items));
  }
  async function naskakej(skupiny, ms = 700) {
    let n = 0;
    await tween(ms, (k) => { const m = Math.ceil(k * skupiny.length); if (m > n) { resolve(skupiny.slice(n, m).flat()); n = m; } });
  }
  async function otoc(cil, ms = 1300) {   // budka se na stole otočí (díly, které ještě leží na stole, zůstanou)
    const z = tocit; if (z === cil) return;
    await tween(ms, (k) => { tocit = z + (cil - z) * easeS(k); applyState(); });
  }
  const drz = (ms) => tween(ms / K, null);   // chvilka na přečtení (nezrychluje se tempem etapy)
  const vidim = () => items.filter((it) => it.visible && meshesOf(it).length);
  const mojeG = (g, f = () => true) => items.filter((it) => it.userData.g === g && f(it.userData));
  const desky = (...gs) => items.filter((it) => gs.includes(it.userData.g) && /^[A-HP]$/.test(it.userData.d) && it.visible);
  const KROKY = {
    async krabice() {
      await fly(shot(vidim(), { az: -0.5, el: 0.95, pad: 1.05 }), 300);   // jen krátký přehled, bez popisků
      await drz(500);
    },
    async sabD() {
      // obdélník → tvar štítu + rohy hned, rohy zatím v barvě dřeva (bez přetahování ploch a blikání)
      const rohy = P((u) => u.d === 'odpad');
      const rm = allMeshes(rohy); rm.forEach((m) => m.material.color.copy(WOOD));
      resolve([...P((u) => u.d === 'D'), ...rohy]);
      const D = desky('D1', 'D2');
      akce('Čára podle šablony');   // kamera stojí: štíty jsou vidět už z přehledu
      const s = await sablonyNa(D);
      const cary = rohy.map((r) => { const c = rezCara(r); c.m = temp(new Mesh(new BoxGeometry(1, 1, 1), new MeshBasicMaterial({ color: 0xC8102E }))); c.m.visible = false; return c; });
      await tween(800, (k) => cary.forEach((c) => {
        const B = c.A.clone().lerp(c.B, easeS(k)), L = B.distanceTo(c.A);
        c.m.visible = L > 0.5; c.m.position.copy(c.A).lerp(B, 0.5).addScaledVector(c.n, 1.2);
        c.m.scale.set(Math.max(0.5, L), 1.8, 1.8); c.m.quaternion.setFromUnitVectors(new Vector3(1, 0, 0), c.B.clone().sub(c.A).normalize());
      }));
      await s.pryc();
      await tween(400, (k) => rm.forEach((m) => m.material.color.copy(WOOD).lerp(m.material.userData.c0, k)));   // rohy za čarou zčervenají
      await sleep(900);
      cary.forEach((c) => untemp(c.m));
    },
    async rezD() {
      const rohy = P((u) => u.d === 'odpad');
      const po = ['D1', 'D2'].map((g) => rohy.filter((r) => r.userData.g === g)).filter((l) => l.length);
      let n = 0;
      for (const [j, l] of po.entries()) {
        const ns = await vyjmi(desky(l[0].userData.g), { az: -0.3, el: 0.95, pad: 1.45 });
        for (const r of l) {
          const c = rezCara(r), pomalu = n < 2;
          if (n === 0) akce('Řežeme roh');
          if (n === 2) akce('Další rohy', true);
          await rezPilou(c.A, c.B, c.n, pomalu ? 1600 : 350, !pomalu);
          const c0 = wc(r), b = wbox(desky(r.userData.g)), ven = c0.clone().sub(b.getCenter(new Vector3())).setY(0).normalize();
          r.userData.force = true;
          await tween(pomalu ? 550 : 200, (k) => { shiftWorld(r, c0, c0.clone().addScaledVector(ven, 45 * k).add(new Vector3(0, 25 * Math.sin(Math.PI * k), 0))); fade([r], 1 - k); });
          fade([r], 1); r.position.set(0, 0, 0); delete r.userData.force; resolve([r]);
          n++;
        }
        tools.pila.visible = false;
        await ns.vrat(j === po.length - 1 ? 900 : 600);
      }
      akce('');
      await sleep(600);
    },
    rezB: () => hranolek('B', 'Řežeme lišty B'),
    rezC: () => hranolek('C', 'Řežeme lišty C'),
    async kulatina() {
      const d = P((u) => u.d === 'dirka')[0], tyc = items.find((it) => it.userData.d === 'kulatina');
      const disky = items.filter((it) => it.userData.g === 'T' && it.userData.d === 'G');
      const dd = items.filter((it) => it.userData.g === 'T' && it.userData.d === 'dirka' && it !== d);
      const ns = await vyjmi([tyc, d, ...disky, ...dd], { az: 0.2, el: 0.5, pad: 1.3 });
      kulNs = ns;   // tyč se nevrací: hned se z ní řežou kotoučky
      const h = diraInfo(d);
      await zaber([tyc, h.entry.clone().addScaledVector(h.out, 300), h.entry.clone().add(new Vector3(0, 120, 0))], { az: 0.2, el: 0.5, pad: 1.1, ms: 900 });
      akce('Díra ø8');
      await dulek({ items: [d] }, 0.8);
      tools.kladivo.visible = false;
      await vrtej({ items: [d] }, 8, 1.4, 14);
      tools.vrtacka.visible = false;
    },
    async kotoucky() {
      const tyc = items.find((it) => it.userData.d === 'kulatina'), dirTyc = P((u) => u.d === 'dirka' && gone(u) === cur)[0];
      const disky = P((u) => u.g === 'T' && u.d === 'G'), dirDisk = P((u) => u.g === 'T' && u.d === 'dirka' && appear(u) === cur)[0];
      const prvni = disky.slice().sort((a, b) => wc(a).distanceTo(wc(dirDisk)) - wc(b).distanceTo(wc(dirDisk)))[0];
      const ost = had(disky.filter((x) => x !== prvni).map((it) => ({ it, c: wc(it) }))).map((x) => x.it);
      const poradi = [prvni, ...ost];
      // tyč v souřadnicích modelu (osa x, navrtaný konec x1) – zjištěno z tělesa
      const xs = tyc.userData.V.map((p) => p[0]), x0 = Math.min(...xs), x1 = Math.max(...xs), L0 = x1 - x0;
      const ty = tyc.userData.c.y, tz = tyc.userData.c.z, R = Math.max(...tyc.userData.V.map((p) => p[2])) - tz;
      tyc.userData.force = true; applyState();
      // stranou jde tyč i místo pro kotoučky (kotoučky pak doskáčou kousek vedle, ne přes celý stůl)
      const ns = kulNs || await vyjmi([tyc, dirTyc, ...disky, dirDisk], { az: -0.4, el: 0.85, pad: 1.1 }), dm = ns.dm;
      kulNs = null;
      await zaber([tyc, ...disky], { az: -0.4, el: 0.85, pad: 1.1, ms: 900 });
      const W = (x) => root.localToWorld(new Vector3(x, ty, tz).add(dm));
      akce('Kotouček 1 cm');
      const q90 = new Quaternion().setFromAxisAngle(new Vector3(0, 1, 0), Math.PI / 2);
      const skok = async (it, extra, xk, ms) => {
        const c = it.userData.c, cT = c.clone().add(dm), start = new Vector3(xk - 5, ty, tz).add(dm);
        it.userData.force = true; for (const e of extra) e.userData.force = true; applyState();
        await tween(ms, (k) => {
          const e = ease(k), qq = q90.clone().slerp(qI, e), p = start.clone().lerp(cT, e); p.z += Math.sin(Math.PI * e) * 50;
          for (const o of [it, ...extra]) { o.quaternion.copy(qq); o.position.copy(p).sub(c.clone().applyQuaternion(qq)); }
        });
        for (const o of [it, ...extra]) { o.position.copy(dm); o.quaternion.identity(); delete o.userData.force; }
        resolve([it, ...extra]);
      };
      const delka = (n) => { const s = (x1 - n * 11 - x0) / L0; tyc.scale.x = s; tyc.position.x = x0 * (1 - s) + dm.x; };
      for (let i = 0; i < 2; i++) {
        const xk = x1 - i * 11, xr = xk - 10.5;
        await rezPokos(W(xr).x, W(0).z, tz + R, 1500);
        if (i === 0) resolve([dirTyc]);
        delka(i + 1);
        await skok(poradi[i], i === 0 ? [dirDisk] : [], xk, 700);
      }
      tools.pila.visible = false; tools.pokos.visible = false;
      akce('Dalších 28', true);
      const zb = poradi.slice(2);
      let n = 0;
      await tween(800, (k) => { const m = Math.ceil(k * zb.length); if (m > n) { resolve(zb.slice(n, m)); n = m; delka(2 + m); } });
      await tween(400, (k) => fade([tyc], 1 - k));
      tyc.userData.force = false; applyState(); fade([tyc], 1); tyc.scale.x = 1; tyc.position.copy(dm);
      await ns.vrat();
      delete tyc.userData.force; resolve([tyc]);
      await brus();
    },
    async vrtA() {
      const A = desky('A');
      const ns = await vyjmi(A, { az: -0.3, el: 1.1, pad: 1.35 });
      akce('Šablona A');
      const s = await sablonyNa(A, 0.5);
      const d = had(shluky(P((u) => u.g === 'A' && /^(dira4|odtok)$/.test(u.d))));
      akce('Důlek hřebíkem');
      await dulek(d[0], 0.8); tools.kladivo.visible = false;
      await opakuj(d, (x, t) => vrtej(x, 4, t), 'Díry ø4', 'Ostatní díry', tools.vrtacka);
      tools.vrtacka.visible = false;
      await s.pryc();
      await ns.vrat();
    },
    async vrtE() {
      const ns = await vyjmi(desky('E'), { az: -0.4, el: 1.1, pad: 1.4 });
      const du = had(shluky(P((u) => u.d === 'dulek')));
      await opakuj(du, (x, t) => dulek(x, t), 'Důlky na kotoučky', 'Ostatní důlky', tools.kladivo);
      tools.kladivo.visible = false;
      const d = had(shluky(P((u) => u.d === 'dira4')));
      await opakuj(d, (x, t) => vrtej(x, 4, t), 'Díry ø4', 'Ostatní díry', tools.vrtacka);
      tools.vrtacka.visible = false;
      await ns.vrat();
    },
    async ockaE() {
      const ns = await vyjmi(desky('E'), { az: 0.15, el: 0.6, pad: 1.4 });
      const d = shluky(P((u) => u.d === 'dira2'), 40);
      const E = desky('E');
      akce('Dírky ø2 na očka');
      for (let i = 0; i < d.length; i++) {
        const h = diraInfo(d[i].items[0]);
        await zaber([E[0], h.entry.clone().addScaledVector(h.out, 280)], { az: 0.15, el: 0.4, pad: 1.05 });
        await vrtej(d[i], 2, 1, 14);
      }
      tools.vrtacka.visible = false;
      await ns.vrat();
    },
    async dulkyF() {
      const ns = await vyjmi(desky('F'), { az: -0.3, el: 1.1, pad: 1.4 });
      const du = had(shluky(P((u) => u.d === 'dulek')));
      await opakuj(du, (x, t) => dulek(x, t), 'Důlky na víku', 'Ostatní důlky', tools.kladivo);
      tools.kladivo.visible = false;
      await ns.vrat();
    },
    barvaA: () => barvy('Dno zeleně', ['A'], 3600),
    barvaBC: () => barvy('Lišty B a C zeleně', ['B1', 'B2', 'C1', 'C2'], 1700),
    barvaD: () => barvy('Štíty žlutě', ['D1', 'D2'], 2600),
    barvaEF: () => barvy('Střecha a víko červeně', ['E', 'F'], 3000),
    async barvaG() {
      const g = P((u) => u.g === 'T' && u.d === 'G');
      const ns = await vyjmi(g, { az: -0.2, el: 1.1, pad: 1.8 });
      akce('Kotoučky červeně');
      await natri(g, 3600);
      tools.stetec.visible = false;
      await ns.vrat();
    },
    async lepF() {
      const tg = P((u) => u.g === 'F' && u.d === 'G'), src = P((u) => u.g === 'T' && u.d === 'G');
      await zaber([...desky('F'), ...src], { az: -0.2, el: 1.0, pad: 1.15 });
      akce('Kotoučky na víko');
      await prilep(src, tg, P((u) => u.d === 'dulek'));
    },
    async lepE() {
      const tg = P((u) => u.g === 'E' && u.d === 'G'), src = P((u) => u.g === 'T' && u.d === 'G');
      await zaber([...desky('E'), ...src], { az: -0.2, el: 1.0, pad: 1.15 });
      akce('Kotoučky na střechu');
      await prilep(src, tg, P((u) => u.d === 'dulek'));
    },
    async kolik() {
      const H = P((u) => u.g === 'H'), src = P((u) => u.g === 'T');
      await zaber([...H, ...src], { az: -0.6, el: 0.7, pad: 2.2 });
      akce('Kolík H');
      const c = wbox(H).getCenter(new Vector3()), from = wbox(src).getCenter(new Vector3());
      for (const it of src) it.userData.force = true;
      await tween(900, (k) => { const e = ease(k), p = from.clone().lerp(c, e); p.y += Math.sin(Math.PI * e) * 60; for (const it of src) shiftWorld(it, from, p); });
      for (const it of src) { it.position.set(0, 0, 0); delete it.userData.force; }
      resolve([...src, ...H]); glow(H, 700);
      await sleep(700);
    },
    async dno() {
      const gs = ['A', 'B1', 'B2', 'C1', 'C2'];
      await zaber([...desky(...gs), new Vector3(-150, 0, -110), new Vector3(150, 60, 110)], { az: -0.55, el: 0.62, pad: 1.1 });
      akce('Dno a lišty');
      await priletG(['A'], 1900);
      await priletG(['B1', 'B2', 'C1', 'C2'], 1500, 450);
      akce('Vruty zespodu');
      await zaber(desky(...gs), { az: -0.5, el: -0.42, pad: 1.25 });
      await srobVse([...pendG].filter((g) => data.screws[g]));
      resolve(P(() => true));
      await zaber(desky(...gs), { az: -0.4, el: 0.55, pad: 1.4 });
    },
    async stity() {
      await zaber([...desky('A', 'D1', 'D2')], { az: -0.6, el: 0.6, pad: 1.1 });
      akce('Štíty na dno');
      await priletG(['D1', 'D2'], 1900, 600);
      akce('Vruty zespodu');
      await zaber(desky('A', 'D1', 'D2'), { az: -0.45, el: -0.4, pad: 1.2 });
      await srobVse([...pendG].filter((g) => data.screws[g]));
      await zaber(desky('A', 'D1', 'D2'), { az: -0.5, el: 0.5, pad: 1.3 });
    },
    async vrtP() {
      const Pp = P((u) => u.d === 'P');
      const ns = await vyjmi(Pp);   // plexi se objeví rovnou vpředu u rozestavěné budky
      await zaber([...Pp, ...desky('A', 'D1', 'D2')], { az: -0.3, el: 1.05, pad: 1.1 });
      akce('Díry do plexi');
      for (const it of Pp) it.userData.force = true; applyState();
      await tween(700, (k) => fade(Pp, Math.max(0.05, k)));
      for (const it of Pp) delete it.userData.force; resolve(Pp); fade(Pp, 1);
      // ochranná fólie (modravá) zůstává při vrtání, pak se strhne (krok 46)
      const folie = Pp.map((it) => {
        const b = wbox([it]), sz = b.getSize(new Vector3()), piv = temp(new Group());
        piv.position.set(b.min.x, b.max.y + 0.5, (b.min.z + b.max.z) / 2);
        const m = new Mesh(new PlaneGeometry(sz.x, sz.z), new MeshStandardMaterial({ color: '#7fbfff', transparent: true, opacity: 0.5, roughness: 0.3, side: DoubleSide, depthWrite: false }));
        m.rotation.x = -Math.PI / 2; m.position.x = sz.x / 2; piv.add(m);
        return { piv, m };
      });
      const d = had(shluky(P((u) => u.d === 'dira4')));
      await opakuj(d, (x, t) => vrtej(x, 4, t), null, 'Ostatní díry', tools.vrtacka);
      tools.vrtacka.visible = false;
      akce('Fólii pryč');
      await tween(1100, (k) => folie.forEach((f, i) => { const e = easeS(clamp01(k * 1.4 - i * 0.4)); f.piv.rotation.z = e * 2.3; f.m.material.opacity = 0.5 * (1 - e); }));
      folie.forEach((f) => untemp(f.piv));
      await ns.vrat();
    },
    async plexi() {
      await zaber([...desky('A', 'D1', 'D2', 'P1', 'P2')], { az: -0.5, el: 0.55, pad: 1.1 });
      // plexi stojí na sloupcích ze 2 kotoučků (mezera na zrní), po přišroubování se kotoučky vyndají (kroky 47–51)
      akce('Kotoučky pod plexi');
      const pod = items.filter((it) => it.userData.g === 'T' && it.userData.d === 'G' && it.visible).slice(0, 4);
      root.updateMatrixWorld(true);
      const kam = [[60, 23], [60, 33], [240, 23], [240, 33]].map(([x, z]) => root.localToWorld(new Vector3(x, 43.5, z)));
      const odkud = pod.map(wc), cesta = (i, e) => odkud[i].clone().lerp(kam[i], e).add(new Vector3(0, Math.sin(Math.PI * e) * 90, 0));
      for (const it of pod) it.userData.force = true;
      await tween(1300, (k) => pod.forEach((it, i) => shiftWorld(it, odkud[i], cesta(i, ease(clamp01(k * 1.3 - i * 0.1))))));
      akce('Plexi');
      await priletG(['P1', 'P2'], 1800, 500);
      akce('Malé vruty');
      await zaber(desky('A', 'D1', 'D2'), { az: -0.25, el: 0.35, pad: 1.25 });
      await srobVse([...pendG].filter((g) => data.screws[g]), { maly: true });
      akce('Kotoučky ven');
      const dovnitr = root.localToWorld(new Vector3(0, 100, 0)).sub(root.localToWorld(new Vector3(0, 43.5, 0)));
      await tween(700, (k) => pod.forEach((it, i) => shiftWorld(it, odkud[i], kam[i].clone().addScaledVector(dovnitr, easeS(k)))));
      const ven = kam.map((p) => p.clone().add(dovnitr));
      await tween(1100, (k) => pod.forEach((it, i) => { const e = ease(k); shiftWorld(it, odkud[i], ven[i].clone().lerp(odkud[i], e).add(new Vector3(0, Math.sin(Math.PI * e) * 160, 0))); }));
      for (const it of pod) { it.position.set(0, 0, 0); delete it.userData.force; }
      applyState();
    },
    async strecha() {
      await zaber([...desky('A', 'D1', 'D2', 'E')], { az: -0.6, el: 0.6, pad: 1.1 });
      akce('Střecha');
      await priletG(['E'], 2100);
      akce('Vruty do štítů');
      await zaber(desky('E', 'D1', 'D2'), { az: -0.9, el: 0.5, pad: 1.3, bok: -0.9 });   // z boku: vrtačka ani šroubovák nemíří do kamery
      await srobVse([...pendG].filter((g) => data.screws[g]));
    },
    async pantyF() {
      const pa = P((u) => u.d === 'pant');
      await zaber([...desky('F'), ...pa], { az: -0.3, el: 1.0, pad: 1.6 });
      akce('Panty');
      for (const it of pa) it.userData.force = true; applyState();
      const c = pa.map(wc);
      await tween(800, (k) => pa.forEach((it, i) => shiftWorld(it, c[i], c[i].clone().add(new Vector3(0, 70 * (1 - ease(k)), 0)))));
      for (const it of pa) { it.position.set(0, 0, 0); delete it.userData.force; }
      resolve(pa);
      await srobVse([...pendG].filter((g) => data.screws[g]), { maly: true });
    },
    async viko() {
      await zaber([...desky('A', 'D1', 'D2', 'E', 'F')], { az: -0.55, el: 0.6, pad: 1.1 });
      akce('Víko');
      await priletG(['F', 'PE'], 2100);
      await zaber(desky('E', 'F'), { az: 0.2, el: 0.5, pad: 1.3, bok: 0.9 });   // z boku: vrtačka nemíří do kamery
      await srobVse([...pendG].filter((g) => data.screws[g]), { maly: true });
    },
    async vrt8() {
      const d = P((u) => /^(dira8|dirka)$/.test(u.d)), f = d.find((it) => it.userData.g === 'F' && it.userData.d === 'dira8') || d[0];
      const h = diraInfo(f);
      await zaber([...desky('F'), h.entry.clone().addScaledVector(h.out, 320)], { az: 0.1, el: 0.3, pad: 1.25, bok: 0.9 });
      akce('Díra ø8 na kolík');
      await vrtej({ items: [f, ...d.filter((x) => x !== f)] }, 8, 1.8, h.len + 34);
      tools.vrtacka.visible = false;
    },
    async kolikH() {
      const h8 = diraInfo(mojeG('F').find((it) => it.userData.d === 'dira8') || mojeG('H')[0]);
      await zaber([h8.entry.clone().addScaledVector(h8.out, 60)], { az: 0.1, el: 0.3, pad: 1.0, grow: 80, bok: 0.9 });
      akce('Kolík');
      const dirK = v3(data.pin.dir), zvedK = 140;
      offG.H = new Vector3();
      await tween(3000, (k) => { animG.H = 1 - ease(k); offG.H.copy(dirK).multiplyScalar(zvedK * ease(k)); applyState(); });
      await tween(2500, (k) => { offG.H.copy(dirK).multiplyScalar(zvedK * (1 - easeS(k))); applyState(); });   // zasunout do díry
      delete animG.H; delete offG.H; pendG.delete('H'); applyState();
      glow(mojeG('H'), 600);
      await sleep(500);
      await zaber([...desky('F', 'E')], { az: 0.1, el: 0.6, pad: 1.3, ms: 1000 });
    },
    async ocka() {
      const o = P((u) => u.g === 'O');
      await zaber(desky('E', 'F', 'D1', 'D2'), { az: -1.0, el: 0.4, pad: 1.25 });
      akce('Očka');
      const strany = [o.filter((it) => it.userData.c.x > 150), o.filter((it) => it.userData.c.x <= 150)];
      await Promise.all(strany.map(async (s, j) => {
        const nit = s.find((it) => it.userData.isX) || s[0], ax = nit.userData.axis.clone(), pc = nit.userData.c.clone();
        const sg = Math.sign(pc.x - 150) || 1;
        for (const it of s) it.userData.force = true; applyState();
        await sleep(j * 500);
        await tween(2200, (k) => {
          const e = ease(k), q = new Quaternion().setFromAxisAngle(ax, -(1 - e) * Math.PI * 6);   // očko se zašroubovává po směru hodinových ručiček
          for (const it of s) { it.quaternion.copy(q); it.position.copy(pc).sub(pc.clone().applyQuaternion(q)).add(new Vector3(sg * 16 * (1 - e), 0, 0)); }
        });
        for (const it of s) { it.position.set(0, 0, 0); it.quaternion.identity(); delete it.userData.force; }
        resolve(s);
      }));
    },
    async G4() {
      const tg = P((u) => u.g === 'E4'), src = P((u) => u.g === 'T' && u.d === 'G');
      await zaber([...desky('E'), ...src], { az: -0.4, elAbs: 1.25, pad: 1.1 });   // zezadu, ale vysoko: přes hřeben je vidět i přední střecha
      akce('Poslední kotoučky');
      const pouzite = src.slice().sort((a, b) => wc(a).z - wc(b).z).slice(0, tg.length);
      await prilep(pouzite, tg);
      const zbyle = src.filter((x) => !pouzite.includes(x));
      for (const it of zbyle) it.userData.force = true;
      await tween(500, (k) => fade(zbyle, 1 - k));
      for (const it of zbyle) delete it.userData.force; fade(zbyle, 1); resolve(zbyle);
      await zaber(desky('A', 'E', 'F', 'D1', 'D2'), { az: -0.5, el: 0.45, pad: 1.3 });
    },
    async slunecnice() {
      await zaber(desky('A', 'E', 'F', 'D1', 'D2'), { az: 0.35, el: 1.05, pad: 1.45 });   // zezadu a shora: je vidět do otevřené budky
      akce('Slunečnice');
      const H = mojeG('H');
      offG.H = new Vector3();
      const dirM = v3(data.pin.dir);
      await tween(900, (k) => { offG.H.copy(dirM).multiplyScalar(data.pin.lift * ease(k)); fade(H, 1 - clamp01((k - 0.6) / 0.4)); applyState(); });
      for (const it of H) it.userData.force = false; applyState();
      await tween(1500, (k) => { lidAng = ease(k) * data.lid.open; applyState(); });
      S.visible = true;
      await tween(2600, (k) => { const e = Math.max(0.02, ease(k)); S.scale.z = e; S.position.z = ZRNI_DNO * (1 - e); });
      await sleep(500);
      await tween(1500, (k) => { lidAng = (1 - ease(k)) * data.lid.open; applyState(); });
      for (const it of H) delete it.userData.force; applyState();
      await tween(800, (k) => { offG.H.copy(dirM).multiplyScalar(data.pin.lift * (1 - ease(k))); fade(H, k); applyState(); });
      delete offG.H; fade(H, 1); applyState();
    },
    async strom() {
      akce('Ptáci přiletí!');
      strom.reset(); strom.nastav(true, performance.now());
      const pts = [new Vector3(-420, -200, -220), new Vector3(330, 720, 220)];
      await zaber(pts, { az: -0.5, el: 0.18, pad: 1.0, ms: 2600 });
      await sleep(5200);
    },
  };
  async function hranolek(d, text) {
    const stock = items.find((it) => it.userData.d === 'hranolek' && gone(it.userData) === cur);
    const kusy = P((u) => u.d === d);
    const ns = await vyjmi([stock, ...kusy], { az: -0.45, el: 0.85, pad: 1.15 });
    const sb = wbox([stock]), hz = (sb.min.z + sb.max.z) / 2, H = sb.max.y - sb.min.y;
    const kb = kusy.map((it) => ({ it, b: wbox([it]) }));
    const odMax = kb.some((k) => Math.abs(k.b.max.x - sb.max.x) < 2) && !kb.some((k) => Math.abs(k.b.min.x - sb.min.x) < 2);
    kb.sort((a, b) => (odMax ? b.b.max.x - a.b.max.x : a.b.min.x - b.b.min.x));
    akce(text);
    let zbytek = null;
    const zbytekBox = (x0, x1) => {
      if (zbytek) untemp(zbytek);
      const m0 = meshesOf(stock)[0].material, g = new BoxGeometry(Math.abs(x1 - x0), H, sb.max.z - sb.min.z);
      zbytek = temp(new Mesh(g, m0)); zbytek.castShadow = true; zbytek.position.set((x0 + x1) / 2, sb.min.y + H / 2, hz);
      return zbytek;
    };
    for (let i = 0; i < kb.length; i++) {
      const k = kb[i], konec = odMax ? k.b.min.x : k.b.max.x, dal = kb[i + 1] ? (odMax ? kb[i + 1].b.max.x : kb[i + 1].b.min.x) : konec + (odMax ? -1.5 : 1.5);
      const xr = (konec + dal) / 2;
      if (i === 1) akce('Druhý řez', true);
      let cara = null;
      if (i === 0 && d === 'B') { akce('Odměř a označ'); cara = await odmer(sb, odMax ? sb.max.x : sb.min.x, xr, hz); akce(text); }
      await rezPokos(xr, hz, H, i === 0 ? 1600 : 450, i > 0);
      if (cara) untemp(cara);
      stock.userData.force = false; resolve([k.it]);
      const zx0 = dal, zx1 = odMax ? sb.min.x : sb.max.x;
      if (Math.abs(zx1 - zx0) > 1) zbytekBox(zx0, zx1); else if (zbytek) { untemp(zbytek); zbytek = null; }
      applyState();
    }
    tools.pila.visible = false; tools.pokos.visible = false;
    if (zbytek) {
      
      const p0 = zbytek.position.clone();
      zbytek.material = zbytek.material.clone(); zbytek.material.transparent = true;
      await tween(600, (k) => { zbytek.position.copy(p0).add(new Vector3(0, 30 * Math.sin(Math.PI * k), 40 * k)); zbytek.material.opacity = 1 - k; });
      untemp(zbytek);
    }
    delete stock.userData.force; resolve([stock]);
    await ns.vrat();
  }
  // broušení (krok 11): černá houbička objede hrany dna (zabrousí rohy), ostatní díly naráz
  async function brus() {
    const A = desky('A');
    await zaber(desky('A', 'D1', 'D2', 'E', 'F'), { az: -0.4, el: 0.95, pad: 1.1 });
    akce('Brousíme hrany');
    const Hb = tools.houba, b = wbox(A), y = b.max.y, m = 2;
    const C = [new Vector3(b.min.x + m, y, b.min.z + m), new Vector3(b.max.x - m, y, b.min.z + m), new Vector3(b.max.x - m, y, b.max.z - m), new Vector3(b.min.x + m, y, b.max.z - m)];
    const out = [new Vector3(0, 0, -1), new Vector3(1, 0, 0), new Vector3(0, 0, 1), new Vector3(-1, 0, 0)];
    const qE = (i) => { const u = C[(i + 1) % 4].clone().sub(C[i]).normalize(); return qBasis(u, out[i].clone().add(Y).normalize()); };   // houbička šikmo na hraně
    await presun(Hb, C[0], qE(0), 450);
    for (let i = 0; i < 4; i++) {
      const a = C[i], e = C[(i + 1) % 4], u = e.clone().sub(a).normalize();
      if (i) await tween(160, (k) => Hb.quaternion.slerpQuaternions(qE(i - 1), qE(i), easeS(k)));
      await tween(900, (k) => {
        const p = a.clone().lerp(e, easeS(k)).addScaledVector(u, Math.sin(k * Math.PI * 6) * 14);
        Hb.position.copy(p); if (rnd() < 0.45) piliny(p.clone().addScaledVector(out[i], 4), 1, 0.25);
      });
    }
    akce('Všechno stejně', true);
    const q0 = new Quaternion();
    for (const g of ['D1', 'D2', 'E', 'F', 'B1', 'C1']) {
      const l = desky(g); if (!l.length) continue;
      const bb = wbox(l), cc = bb.getCenter(new Vector3()), t = new Vector3(cc.x, bb.max.y, cc.z);
      await presun(Hb, t, q0, 170);
      await tween(200, (k) => { Hb.position.copy(t).add(new Vector3(Math.sin(k * Math.PI * 2) * 22, 0, 0)); if (rnd() < 0.3) piliny(t, 1, 0.25); });
    }
    Hb.visible = false;
  }
  // metr a tužka: odměřit od konce hranolku a udělat čáru, kde se řízne (kroky 5, 6)
  async function odmer(sb, x0, xr, hz) {
    const M = tools.metr, T = tools.tuzka, dir = Math.sign(xr - x0), L = Math.abs(xr - x0), yT = sb.max.y;
    const qm = new Quaternion().setFromAxisAngle(Y, dir > 0 ? 0 : Math.PI);
    M.userData.delka(1);
    await presun(M, new Vector3(x0, yT, hz), qm, 450);
    await tween(1100, (k) => M.userData.delka(1 + (L - 1) * easeS(k)));
    const W = sb.max.z - sb.min.z, z0 = sb.min.z - 1, xl = xr + dir * 2;
    const qT = qUp(new Vector3(dir * 0.35, 1, -0.3)), cara = temp(new Mesh(new BoxGeometry(1, 1, 1), new MeshBasicMaterial({ color: 0x333333 })));
    cara.visible = false;
    await presun(T, new Vector3(xl, yT, z0), qT, 450);
    await tween(700, (k) => {
      const e = easeS(k); T.position.set(xl, yT, z0 + (W + 2) * e);
      cara.visible = e > 0.02; cara.scale.set(1.4, 0.4, Math.max(0.3, (W + 2) * e)); cara.position.set(xl, yT + 0.3, z0 + (W + 2) * e / 2);
    });
    T.visible = false;
    await tween(500, (k) => M.userData.delka(1 + (L - 1) * (1 - easeS(k))));
    M.visible = false;
    return cara;
  }
  async function barvy(text, gs, ms) {
    const list = P((u, it) => gs.includes(u.g) && meshesOf(it).some(paintable));
    await zaber(list, { az: -0.35, el: 0.95, pad: 1.4 });
    akce(text);
    const po = gs.map((g) => list.filter((it) => it.userData.g === g));
    const kusy = po.filter((l) => l.length);
    for (const [i, l] of kusy.entries()) {
      if (i === 0) {
        const g0 = l[0].userData.g, ns = await vyjmi(desky(g0), { pad: 1.6 }, 700);
        const obrat = g0 === 'A';   // dno má vrch bez barvy: obrátí se a natře se spodek
        if (obrat) await tween(3500, (k) => { flipG[g0] = easeS(k); applyState(); });
        await natri(l, ms);
        if (obrat) { tools.stetec.visible = false; await tween(3500, (k) => { flipG[g0] = 1 - easeS(k); applyState(); }); delete flipG[g0]; }
        await ns.vrat(700);
      }
      else { if (i === 1) { tools.stetec.visible = false; akce('Ostatní stejně', true); } await sleep(150); resolve(l); }
    }
    tools.stetec.visible = false;
  }
  async function obecne() {   // pro jistotu: co nemá vlastní scénu, se jen ukáže
    const l = [...pend];
    if (l.length) { await zaber(l, { pad: 1.6 }); resolve(l); glow(l); }
    if (pendG.size) await priletG([...pendG]);
    await sleep(1200);
  }

  // ================= PŘEHRÁVÁNÍ =================
  const KROK_JMENA = ['krabice', 'sabD', 'rezD', 'rezB', 'rezC', 'kulatina', 'kotoucky', 'vrtA', 'vrtE', 'ockaE', 'dulkyF',
    'barvaA', 'barvaBC', 'barvaD', 'barvaEF', 'barvaG', 'lepF', 'lepE', 'kolik', 'dno', 'stity', 'vrtP',
    'plexi', 'strecha', 'pantyF', 'viko', 'vrt8', 'kolikH', 'ocka', 'G4', 'slunecnice', 'strom'];
  const sedi = KROK_JMENA.length === N;
  let konec = false;
  function uklid() {   // po přeskočení: nářadí pryč, dočasné kusy pryč, položky na svá místa
    smetPiliny();
    for (const t of Object.values(tools)) { t.visible = false; t.userData.spinning = false; }
    for (const o of [...temps]) untemp(o);
    for (const it of items) { it.position.set(0, 0, 0); it.quaternion.identity(); it.scale.set(1, 1, 1); delete it.userData.force; }
    fade(items, 1);
    for (const m of allMeshes(items)) { if (m.material.emissive) m.material.emissive.setHex(0); if (m.material.userData.mat === 'cut') m.material.color.copy(m.material.userData.c0); }
    for (const k in animG) delete animG[k];
    for (const k in offG) delete offG[k];
    kulNs = null; for (const k in flipG) delete flipG[k];
    lidAng = 0; tagsOn(false);
  }
  async function hraj(od) {
    const my = run;
    konec = false; camFree = false; drzi = false; controls.enabled = true; controls.autoRotate = false;
    if (ui && ui.hraje) ui.hraje(true);
    try {
      for (let s = od; s < N; s++) {
        K = tempo(s);
        setStage(s, true);
        if (ui && ui.etapa) ui.etapa(s, data.etapy[s], data.barvy_faze[data.etapy[s].faze]);
        akce('');
        if (s > 0) await drz(450);   // chvilka na přečtení nového kroku
        const f = sedi && KROKY[KROK_JMENA[s]];
        await (f ? f() : obecne());
        pend.clear(); pendG.clear(); applyState();
        await sleep(s === N - 1 ? 0 : 500);
      }
    } catch (e) { if (e !== ABORT) console.error(e); return; }
    if (my !== run) return;
    konec = true;
    akce('Hotovo!');
    controls.target.copy(vis.t); camFree = true; controls.enabled = true; controls.autoRotate = false;   // na konci bez otáčení: zůstává pohled ze strany víka, kde sedí ptáci
    if (ui && ui.konec) ui.konec();
  }
  async function skoc(s) {
    run++;
    for (const tw of tws.splice(0)) tw.rej(ABORT);
    await new Promise((r) => setTimeout(r, 0));   // staré akce doběhnou (zahodí se) dřív, než začne nová
    uklid();
    if (camFree) startNavrat();
    paused = false; if (ui && ui.pauza) ui.pauza(false);
    s = Math.max(0, Math.min(N - 1, s));
    if (s > 0) setStage(s - 1, false);
    hraj(s);
  }
  function pauza(on = !paused) {
    if (konec) return;
    paused = on;
    if (on) { camFree = true; controls.enabled = true; navrat = null; }
    else startNavrat();   // po pauze se kamera plynule vrátí do filmu
    if (ui && ui.pauza) ui.pauza(on);
  }
  el.film = { skoc, pauza, rychlost: (x) => { speed = x; }, dalsi: () => skoc(cur + 1), zpet: () => skoc(cur - 1), znovu: () => skoc(0), etapy: data.etapy, barvy: data.barvy_faze, get cur() { return cur; }, get ft() { return ft; }, get konec() { return konec; } };

  // ---- popisky v úvodním přehledu ----
  const tagBox = document.createElement('div'); tagBox.className = 'f3d-tags'; el.appendChild(tagBox);
  let tags = [], tagsVis = false;
  function tagsOn(on) {
    tagsVis = on; tagBox.classList.toggle('on', on);
    if (on && !tags.length) {
      const L = { A: 'A · dno', E: 'E · střecha', F: 'F · víko', D1: 'D · štít', D2: 'D · štít' };
      for (const it of items) {
        const u = it.userData; if (!it.visible) continue;
        const t = L[u.g] && /^[ADEF]$/.test(u.d) ? L[u.g] : u.d === 'hranolek' ? 'hranolek' : u.d === 'kulatina' ? 'kulatina' : null;
        if (!t) continue;
        const s = document.createElement('span'); s.textContent = t; tagBox.appendChild(s);
        tags.push({ it, s });
      }
    }
  }
  const pw = new Vector3();
  function placeTags() {
    if (!tagsVis) return;
    const w = canvas.clientWidth, h = canvas.clientHeight;
    for (const t of tags) {
      const b = wbox([t.it]); pw.set((b.min.x + b.max.x) / 2, b.max.y + 8, (b.min.z + b.max.z) / 2).project(camera);
      t.s.style.transform = `translate(${(pw.x * 0.5 + 0.5) * w}px, ${(-pw.y * 0.5 + 0.5) * h}px) translate(-50%, -120%)`;
    }
  }

  // ================= SMYČKA =================
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h; camera.updateProjectionMatrix(); viewOffset();
  }
  new ResizeObserver(resize).observe(el);
  let last = performance.now();
  const spinQ = new Quaternion();
  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    viewOffset();
    if (!paused) { ft += dt * 1000 * speed; tickTweens(); tickChips(dt * speed); tickVis(dt * Math.min(speed, 3)); }
    for (const t of [tools.vrtacka, tools.srob]) if (t.visible && t.userData.spinning && !paused) t.userData.spin.quaternion.multiply(spinQ.setFromAxisAngle(Y, -dt * speed * (t === tools.srob ? 9 : 40)));   // po směru hodinových ručiček při pohledu od rukojeti = utahování
    if (STROM.visible) strom.snimek(now);
    controls.enabled = paused || konec;
    tickNaklon(now);
    if (stredCil && camFree) { const k = easeS(Math.min(1, (now - stredCil.t0) / 450)); controls.target.lerpVectors(stredCil.z, stredCil.f, k); if (k >= 1) stredCil = null; }
    if (camFree) controls.update(); else camApply();
    renderer.render(scene, camera);
    placeTags();
  }
  // start: vysoký přehled zezadu přes celý stůl
  resize();
  setStage(0, false);
  Object.assign(cam, shot(vidim(), { az: -0.5, el: 0.95, pad: 1.05 }));
  snapVis();
  camApply();
  renderer.setAnimationLoop(frame);
  requestAnimationFrame(() => el.classList.add('hotovo'));
  if (ui && ui.pripraveno) ui.pripraveno(el.film);
}

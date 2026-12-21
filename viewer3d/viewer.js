// 3D prohlížeč hotového krmítka pro Pomocníka. Geometrie: pomocnik/3d/krmitko.json (tools/model3d.py z model.py).
// Build: cd viewer3d && npm install && npm run build  →  pomocnik/3d/viewer.js
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Object3D, Mesh, LineSegments, InstancedMesh,
  BufferGeometry, Float32BufferAttribute, SphereGeometry, BoxGeometry, TorusGeometry, PlaneGeometry, CylinderGeometry, ConeGeometry,
  MeshStandardMaterial, LineBasicMaterial, ShadowMaterial, HemisphereLight, DirectionalLight,
  Matrix4, Vector3, LineDashedMaterial, Vector2, Quaternion, Euler, Color, Raycaster, PCFShadowMap, DoubleSide, MathUtils,
  Box3, MeshBasicMaterial, CatmullRomCurve3,
} from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

const INK = '#1d2430';
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const ease = (t) => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const clamp01 = (t) => Math.max(0, Math.min(1, t));

// pseudonáhoda se stálým semínkem (slunečnice vypadá pokaždé stejně)
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;

function material(mat, def) {
  const m = new MeshStandardMaterial({
    color: new Color(def.c), roughness: 0.78, metalness: 0,
    polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1,
  });
  if (mat === 'metal') { m.metalness = 0.35; m.roughness = 0.38; m.color.offsetHSL(0, 0, 0.08); }
  if (mat === 'plexi') Object.assign(m, { transparent: true, opacity: 0.22, roughness: 0.08, depthWrite: false, side: DoubleSide });
  if (mat === 'dark') { m.roughness = 0.9; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -2; }   // ústí děr vždy navrch plochy
  return m;
}

// tělesa z modelu → trojúhelníky (normály jako v render3d: ven od těžiště; válce hladce) a obrysové hrany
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

export async function start(el, url) {
  const canvas = document.createElement('canvas');
  let renderer;
  try { renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true }); } catch (e) { el.classList.add('bez3d'); return; }
  const data = await (await fetch(url)).json();
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = PCFShadowMap;
  el.prepend(canvas);

  const scene = new Scene();
  const camera = new PerspectiveCamera(30, 1, 10, 20000);
  scene.add(new HemisphereLight(0xffffff, 0xd8c7aa, 2.1));
  const sun = new DirectionalLight(0xffffff, 2.3);
  sun.position.set(-500, 900, 700); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 4; sun.shadow.bias = -0.0004;
  Object.assign(sun.shadow.camera, { left: -500, right: 500, top: 500, bottom: -500, near: 100, far: 3000 });
  scene.add(sun);
  const fill = new DirectionalLight(0xfff4e6, 0.7); fill.position.set(600, 300, -500); scene.add(fill);
  const ground = new Mesh(new PlaneGeometry(4000, 4000), new ShadowMaterial({ opacity: 0.16 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

  // model (mm: x délka, y hloubka, z výška) → three (Y nahoru), víko F čelem ke kameře
  const root = new Group();
  root.matrixAutoUpdate = false;
  root.matrix.set(-1, 0, 0, 150, 0, 0, 1, 0, 0, 1, 0, -110, 0, 0, 0, 1);
  scene.add(root);

  const G = {};   // skupina → {outer, content}
  const grp = (g) => {
    if (G[g]) return G[g];
    const outer = new Group();
    if (data.screws[g]) grp(data.screws[g].in).content.add(outer);   // vrut jede s dílem, ze kterého se šroubuje
    else root.add(outer);
    let content = outer;
    if (g === 'F') {   // víko se otáčí kolem osy pantů
      const pivot = new Group(); pivot.position.set(0, data.lid.y, data.lid.z); outer.add(pivot);
      content = new Group(); content.position.set(0, -data.lid.y, -data.lid.z); pivot.add(content);
      G[g] = { outer, content, pivot };
    } else G[g] = { outer, content };
    return G[g];
  };

  const buckets = {};
  const bucket = (k, mat) => buckets[k] || (buckets[k] = { p: [], n: [], mat });
  for (const s of data.solids) triangulate(s, bucket, s.g + '|' + s.d + '|' + (s.x || 0) + '|' + (s.st || [0, 0]).join(','));

  const pickable = [], parts = {}, pinMats = [], xrayObjs = [], shell = [], plainObjs = [], edgeObjs = [], meshes = [], allObjs = [], setMats = {};
  for (const [k, b] of Object.entries(buckets)) {
    const [g, d, xs, sts, mat] = k.split('|'); const isX = xs === '1', hideX = xs === '2';
    const stg = sts.split(',').map(Number);
    const geo = new BufferGeometry();
    geo.setAttribute('position', new Float32BufferAttribute(b.p, 3));
    let obj;
    if (mat === 'edges') {
      const lm = new LineBasicMaterial({ color: INK, transparent: true, opacity: d === 'P' ? 0.35 : 0.5 });
      lm.userData.op0 = lm.opacity;
      obj = new LineSegments(geo, lm);
      if (g === 'H') pinMats.push(lm);
      else if (!isX) shell.push(lm);
      edgeObjs.push(obj);
    } else {
      geo.setAttribute('normal', new Float32BufferAttribute(b.n, 3));
      const m = material(mat, data.mats[mat]); m.userData.mat = mat;
      obj = new Mesh(geo, m);
      obj.castShadow = mat !== 'plexi'; obj.receiveShadow = mat !== 'plexi';
      obj.userData.part = d; m.userData.c0 = m.color.clone(); m.userData.op0 = m.opacity; m.userData.tr0 = m.transparent; m.userData.dw0 = m.depthWrite;
      meshes.push(obj);
      if (data.screws[g]) (setMats[data.screws[g].set] || (setMats[data.screws[g].set] = [])).push(m);
      pickable.push(obj);
      (parts[d] || (parts[d] = [])).push(m);
      if (g === 'H') { m.transparent = true; pinMats.push(m); }
      else if (!isX && mat !== 'plexi' && mat !== 'metal' && mat !== 'dark') shell.push(m);
    }
    Object.assign(obj.userData, { g, part: d, st: stg, isX, hideX, key: g + '|' + d + '|' + xs + '|' + sts });
    allObjs.push(obj);
    if (isX) { obj.visible = false; obj.renderOrder = 2; xrayObjs.push(obj); }
    if (hideX) plainObjs.push(obj);
    grp(g).content.add(obj);
  }

  // očka: kroužek ve svislé rovině x–z
  for (const e of data.eyes) {
    const m = material('metal', data.mats.metal);
    const t = new Mesh(new TorusGeometry(e.R, e.w, 10, 32), m);
    t.position.set(...e.c); t.rotation.x = Math.PI / 2; t.castShadow = true;
    t.userData.part = 'ocko'; pickable.push(t); parts.ocko.push(m); m.userData.c0 = m.color.clone();
    Object.assign(t.userData, { g: 'O', st: data.eye_st }); allObjs.push(t); meshes.push(t);
    grp('O').content.add(t);
  }

  // slunečnice: plná výplň + jednotlivá semínka na viditelných plochách
  const S = new Group(); root.add(S);
  const seedFill = new MeshStandardMaterial({ color: 0x2e2925, roughness: 0.9 });
  parts.seed = [seedFill];
  const seedPts = [];
  data.seeds.forEach(([x0, x1, y0, y1, z0, z1], bi) => {
    const box = new Mesh(new BoxGeometry(x1 - x0 - 3, y1 - y0 - 3, z1 - z0 - 2), seedFill);
    box.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2 - 1); box.userData.part = 'seed'; box.receiveShadow = true;
    S.add(box); pickable.push(box);
    const st = 6.2;
    for (let x = x0 + 4; x < x1 - 3; x += st) {
      for (let y = y0 + 4; y < y1 - 3; y += st) seedPts.push([x + rnd() * 3, y + rnd() * 3, z1 - 1 + rnd()]);           // nahoře
      if (bi === 0) for (let z = z0 + 4; z < z1 - 3; z += st) { seedPts.push([x + rnd() * 3, y1 - 2, z + rnd() * 3]); seedPts.push([x + rnd() * 3, y0 + 2, z + rnd() * 3]); }
      else seedPts.push([x + rnd() * 3, bi === 1 ? y1 - 2 : y0 + 2, z0 + 2 + rnd() * 2]);
    }
  });
  const seedGeo = new SphereGeometry(1, 8, 6);
  const seeds = new InstancedMesh(seedGeo, new MeshStandardMaterial({ roughness: 0.55, metalness: 0 }), seedPts.length);
  const M = new Matrix4(), q = new Quaternion(), e3 = new Euler();
  const dark = new Color(0x221e1b), grey = new Color(0x6e665e), col = new Color();
  seedPts.forEach((p, i) => {
    q.setFromEuler(e3.set(rnd() * Math.PI, rnd() * Math.PI, rnd() * Math.PI));
    M.compose(new Vector3(...p), q, new Vector3(5.2, 2.6, 1.6));
    seeds.setMatrixAt(i, M);
    seeds.setColorAt(i, col.copy(dark).lerp(grey, rnd() < 0.25 ? 0.6 : rnd() * 0.25));
  });
  seeds.castShadow = false; seeds.receiveShadow = true; seeds.userData.part = 'seed';
  S.add(seeds); pickable.push(seeds);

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
  const DOMOV = new Group(); root.add(DOMOV);
  const doma = hejno(DOMA, DOMOV);
  const KLID = matchMedia('(prefers-reduced-motion: reduce)').matches;   // omezení pohybu v systému: bez úvodního stavění
  const FILM = el.dataset.film != null;   // ukázka pro tátu (/ukazka/): stavba po etapách se přehraje sama, bez úvodního stavění
  let domaSmi = KLID;   // ptáci na úvodním 3D: až se krmítko po otevření stránky samo složí
  // ---- úvod: krmítko se po otevření stránky samo postaví (asi 5 s) v pořadí montáže z návodu ----
  const SLOZ_LET = 1.3, SLOZ_ROZPETI = 4.8;   // let jednoho dílu, rozestup mezi první a poslední montáží (s)
  const montaz = (g) => { const sc = data.screws[g]; return sc ? sc.st : (data.grp_st[g] || [0, 0])[1]; };
  const sloz = (() => {
    const m = [...new Set(Object.keys(G).map(montaz))].sort((a, b) => a - b);
    const zpozd = {}; for (const g of Object.keys(G)) zpozd[g] = m.length > 1 ? m.indexOf(montaz(g)) / (m.length - 1) * SLOZ_ROZPETI : 0;
    return { t0: performance.now() + 250, zpozd };
  })();
  let slozeni = KLID || FILM ? null : sloz, vratKameru = true;   // vratKameru: po nasypání vrátit kameru (ne, když dítě mezitím samo otáčí)
  // po složení se nasype slunečnice: hladina za plexi stoupá od dna (2 s), pak přiletí ptáci
  const ZRNI_DNO = Math.min(...data.seeds.map((s) => s[4])), ZRNI_MS = 2600;
  let zrniT = null;
  // Přehrát: ptáci odletí a krmítko se znovu postaví a nasype
  function prehrat() {
    if (B.s != null) return;
    zavriVic(); resetPokusy(); if (xray) setXray(false); tagBox.hidden = true; if (cap) cap.hidden = true;
    st.lidT = 0; st.exT = 0; st.lid = 0; st.ex = 0; controls.autoRotate = false;
    const pockat = domaSmi; touched = true;
    domaSmi = false; zrniT = null; vratKameru = true; el.classList.remove('posunuto');
    slozeni = { t0: performance.now() + (pockat ? 1800 : 300), zpozd: sloz.zpozd, stoji: true };   // ptáci nejdřív odletí, krmítko zatím stojí
    flyTo(home(), TARGET); sync(); kick();
  }
  function dosloz(hned = true) {
    if (!slozeni) { if (hned && zrniT != null) { zrniT = -1e9; kick(); } return; }
    slozeni = null; zrniT = hned ? -1e9 : performance.now() + 1000; if (hned) { domaSmi = true; fly = null; } kick();
    if (!hned && vratKameru) {   // kamera se sníží a podívá z boku přes plexi, jak se sype (zpět po nasypání)
      const tt = new Vector3(0, 80, 0);
      flyTo(new Vector3(-0.22, 0.12, 0.97).normalize().multiplyScalar(home().sub(TARGET).length() * 0.98).add(tt), tt);
    }
  }
  // k: 1 = díl ještě nepřiletěl (schovaný), mezi = letí, 0 = na místě
  function slozK(g, now) {
    if (now < slozeni.t0) return slozeni.stoji ? 0 : slozeni.zpozd[g] === 0 ? 1 : null;   // Přehrát: krmítko stojí, než ptáci odletí; po otevření stránky hned prázdno
    const t = (now - slozeni.t0) / 1000 - slozeni.zpozd[g];
    if (t <= 0) return slozeni.zpozd[g] === 0 ? 1 : null;   // první díly (dno) leží připravené hned
    return 1 - ease(clamp01(t / SLOZ_LET));
  }

  // popisky dílů
  const tagBox = document.createElement('div'); tagBox.className = 'm3d-tags'; tagBox.hidden = true; el.appendChild(tagBox);
  const tags = data.tags.map(([t, p, g]) => {
    const o = new Object3D(); o.position.set(...p); grp(g).content.add(o);
    const s = document.createElement('span'); s.textContent = t; tagBox.appendChild(s);
    return { o, s, g, t, vis: 1 };
  });

  // ovládání
  const FIT = 880, TARGET = new Vector3(0, 105, 0), TARGET_EX = new Vector3(0, 190, 0), TARGET_LID = new Vector3(0, 150, 0), DIR = new Vector3(-0.42, 0.36, 0.83).normalize();
  // ---- záběr: vše, co má být vidět, se vejde do volné plochy plátna mezi tlačítka ----
  // volná plocha (px plátna): vpravo sloupec Celá/Přehrát/Zpět, dole panel Průběhu stavby; levý sloupec je vedle plátna
  function volno() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    let R = 0, colB = 0;   // šířka pravého sloupce a jeho spodek (pod ním je plátno zase volné)
    if (w) {
      const cr = canvas.getBoundingClientRect();
      for (const b of el.querySelectorAll(':scope > .naplno, :scope > .prehrat')) {   // tlačítka v pravém sloupci (v Pomocníkovi je Celá dole v liště a Zpět jen po otočení – záběr je neřeší)
        if (!b.offsetParent) continue;   // i dočasně schované (Přehrát při stavění, Zpět) – můžou se kdykoli ukázat
        const br = b.getBoundingClientRect();
        R = Math.max(R, Math.min(w * 0.3, cr.right - br.left + 4)); colB = Math.max(colB, br.bottom - cr.top + 4);
      }
    }
    let ph = B.s != null && !panel.hidden && h ? Math.max(0, Math.min(h * 0.5, h - panel.offsetTop)) : 0;
    const dole = el.querySelector('.m3d-dole');   // Pomocník: tlačítka Rozložit a 3D stavba dole uprostřed – krmítko nad ně, ať nezakrývají dno
    if (dole && dole.offsetParent && h && w) { const cr = canvas.getBoundingClientRect(); ph = Math.max(ph, Math.min(h * 0.35, cr.bottom - dole.getBoundingClientRect().top + 4)); }
    return { w, h, R, ph, colB };
  }
  // střed obrazu (kam míří kamera) posunutý doleva od pravého sloupce (o offX × jeho šířka) a nad panel stavby
  let offX = 0.5;
  function viewOffset() {
    const { w, h, R, ph } = volno();
    if (!w || !h || (!R && !ph)) { camera.clearViewOffset(); return 1; }
    camera.setViewOffset(w, h, R * offX, ph / 2, w, h);
    return (h - ph) / h;
  }
  // posun vybrat tak, aby bylo krmítko co největší (vysoké plátno: sloupec je jen nahoře, pod ním se smí doprava)
  function vyberOffX() {
    let best = 0.5, bd = Infinity;
    for (const k of [0.5, 0.25, 0]) { offX = k; viewOffset(); const d = homeD(DIR, true); if (d < bd * 0.99) { bd = d; best = k; } }
    offX = best; viewOffset();
  }
  const cam2 = new PerspectiveCamera(), pq = new Vector3();
  // promítnout body z kamery ve směru dir od tt ve vzdálenosti d → {m: kolikrát se nevejde, bx: rámeček v px, rect}
  function promitni(pts, dir, tt, d, top) {
    const { w, h, R, ph, colB } = volno();
    const ok = Math.max(8, Math.min(16, w * 0.03));
    const x0 = ok, x1 = w - R - ok, y0 = ok + top, y1 = h - ph - ok;
    const cx = w / 2 - R * offX, cy = (h - ph) / 2;   // sem se promítne tt (viewOffset)
    cam2.position.copy(dir).multiplyScalar(d).add(tt); cam2.lookAt(tt); cam2.updateMatrixWorld();
    let m = 0, bx0 = Infinity, bx1 = -Infinity, by0 = Infinity, by1 = -Infinity;
    for (const p of pts) {
      pq.copy(p).project(cam2);
      if (pq.z > 1 || pq.z < -1) { m = Math.max(m, 3); continue; }   // bod za kamerou
      const px = (pq.x * 0.5 + 0.5) * w, py = (-pq.y * 0.5 + 0.5) * h;
      bx0 = Math.min(bx0, px); bx1 = Math.max(bx1, px); by0 = Math.min(by0, py); by1 = Math.max(by1, py);
      const xr = py < colB ? x1 : w - ok;   // pod pravým sloupcem tlačítek smí obraz až k okraji
      m = Math.max(m, px < cx ? (cx - px) / Math.max(1, cx - x0) : (px - cx) / Math.max(1, xr - cx), py < cy ? (cy - py) / Math.max(1, cy - y0) : (py - cy) / Math.max(1, y1 - cy));
    }
    return { m, bx: [bx0, bx1, by0, by1], rc: [x0, x1, y0, y1], w, h };
  }
  function fitDist(pts, dir, tt, top = 0) {
    cam2.copy(camera); cam2.updateProjectionMatrix();
    let d = 1200;
    for (let it = 0; it < 14; it++) {
      const { m } = promitni(pts, dir, tt, d, top);
      if (!isFinite(m) || m <= 0) break;
      d *= Math.max(0.4, Math.min(2.5, m));
      if (Math.abs(m - 1) < 0.004) break;
    }
    return Math.min(4000, Math.max(200, d));
  }
  // záběr: vzdálenost + (stred) posun cíle, aby obrázek ležel uprostřed volné plochy
  function zaber(pts, dir, tt, { stred = false, top = 0 } = {}) {
    dir = dir.clone().normalize(); tt = tt.clone();
    let d = fitDist(pts, dir, tt, top);
    for (let k = 0; stred && k < 3; k++) {
      const { bx, rc, h } = promitni(pts, dir, tt, d, top);
      if (!isFinite(bx[0])) break;
      const sx = (bx[0] + bx[1]) / 2 - (rc[0] + rc[1]) / 2, sy = (bx[2] + bx[3]) / 2 - (rc[2] + rc[3]) / 2;
      const wpp = 2 * d * Math.tan(MathUtils.degToRad(cam2.fov) / 2) / h;   // mm na px v hloubce cíle
      const right = new Vector3().setFromMatrixColumn(cam2.matrixWorld, 0), up = new Vector3().setFromMatrixColumn(cam2.matrixWorld, 1);
      tt.addScaledVector(right, sx * wpp).addScaledVector(up, -sy * wpp);
      d = fitDist(pts, dir, tt, top);
    }
    return { pos: dir.multiplyScalar(d).add(tt), tt };
  }
  // rohy obalových krabic těles (těsnější než jedna krabice kolem všeho)
  function rohy(objs, out = []) {
    const b = new Box3();
    for (const o of objs) {
      b.setFromObject(o); if (b.isEmpty()) continue;
      for (let i = 0; i < 8; i++) out.push(new Vector3(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z));
    }
    return out;
  }
  // tělesa hotového krmítka (bez dílů jen pro Průběh stavby a bez rentgenu)
  const domaObj = (o) => !o.userData.isX && !(o.userData.st && o.userData.st.length > 2 && o.userData.st[2] < 99);
  // dočasně nastavit pózu (víko, rozložení), změřit fn() a vrátit zpět
  function vPoze(lid, ex, fn) {
    const sv = Object.values(G).map((o) => [o, o.outer.position.clone(), o.outer.quaternion.clone()]), rx = G.F.pivot.rotation.x;
    G.F.pivot.rotation.x = lid * data.lid.open;
    for (const [g, o] of Object.entries(G)) {
      const sc = data.screws[g], x = sc ? sc.w.map((c) => c * sc.pull) : data.explode[g] || [0, 0, 0];
      o.outer.position.set(x[0] * ex, x[1] * ex, x[2] * ex); o.outer.quaternion.identity();
    }
    root.updateMatrixWorld(true);
    const r = fn();
    for (const [o, p, q] of sv) { o.outer.position.copy(p); o.outer.quaternion.copy(q); }
    G.F.pivot.rotation.x = rx; root.updateMatrixWorld(true);
    return r;
  }
  // otevírané víko je cestou výš než úplně otevřené: změřit i mezipolohy
  const ptsPoza = (lid, ex) => (lid ? [0.45, 0.7, 1] : [0]).flatMap((l) => vPoze(l, ex, () => rohy(meshes.filter((o) => domaObj(o) && !data.screws[o.userData.g] && !(lid && o.userData.g === 'H')))));
  let homePts = null, homeKruh = null;
  // domů: celé krmítko i s ptáky na něm; když se samo otáčí, musí se vejít ze všech stran
  function homeD(dir = DIR, kruh = controls.autoRotate) {
    if (!homePts) {
      homePts = ptsPoza(0, 0);
      for (const d of DOMA) { const p = new Vector3(...d[1]).applyMatrix4(root.matrix); p.y += 30; homePts.push(p.clone().add(new Vector3(30, 40, 30)), p.clone().add(new Vector3(-30, 0, -30))); }
      homeKruh = [];
      for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2, c = Math.cos(a), sn = Math.sin(a); for (const p of homePts) { const x = p.x - TARGET.x, z = p.z - TARGET.z; homeKruh.push(new Vector3(TARGET.x + x * c - z * sn, p.y, TARGET.z + x * sn + z * c)); } }
    }
    return fitDist(kruh ? homeKruh : homePts, dir, TARGET);
  }
  const home = () => DIR.clone().multiplyScalar(homeD()).add(TARGET);
  const controls = new OrbitControls(camera, canvas);
  controls.target.copy(TARGET);
  controls.enableDamping = true; controls.dampingFactor = 0.08;
  controls.minDistance = 260; controls.maxDistance = 4200;
  controls.maxPolarAngle = Math.PI * 0.62;
  controls.autoRotate = true; controls.autoRotateSpeed = -0.9;
  controls.screenSpacePanning = true;
  camera.position.copy(DIR).multiplyScalar(FIT).add(TARGET);   // přesně se zaměří při prvním resize()
  controls.update();

  const ui = el.querySelector('.m3d-ui');
  const tip = el.querySelector('.m3d-tip');
  const cap = el.querySelector('.m3d-co');
  let touched = false;
  controls.addEventListener('start', () => { vratKameru = false; focus = null; if (slozeni || zrniT != null) fly = null;   // stavění běží dál, dítě jen otáčí kamerou
    controls.autoRotate = false; el.classList.add('posunuto'); if (!touched) { touched = true; tip && tip.classList.add('pryc'); } kick(); });
  // nápověda až po úvodním stavění (a nasypání), jen na chvíli
  function ukazTip() { if (!tip || touched) return; tip.classList.remove('pryc'); setTimeout(() => tip.classList.add('pryc'), 6000); }

  // stav: víko (0–1), rozložení (0–1); cíle animují
  const st = { lid: 0, ex: 0, lidT: 0, exT: 0 };
  const btn = (n) => el.querySelector(`[data-a="${n}"]`);
  function sync() {
    const b1 = btn('vika'), b2 = btn('rozloz'), b3 = btn('pismena');
    if (b1) { const o = st.lidT >= 1, n = o ? 'Zavřít víko' : 'Otevřít víko'; b1.setAttribute('aria-label', n); b1.title = n; b1.querySelector('span').textContent = o ? 'Zavřít' : 'Víko'; b1.setAttribute('aria-pressed', o); }
    if (b2) { const n = st.exT ? 'Složit' : 'Rozložit'; b2.setAttribute('aria-label', n); b2.title = n; b2.querySelector('span').textContent = n; b2.setAttribute('aria-pressed', !!st.exT); }
    if (b3) b3.setAttribute('aria-pressed', !tagBox.hidden);
  }
  function zavriVic() { ui.classList.remove('vic'); btn('vic')?.setAttribute('aria-expanded', false); }
  el.addEventListener('click', (ev) => {
    const a = ev.target.closest('[data-a]')?.dataset.a; if (!a) return;
    if (a === 'prehrat') { if (B.s == null) { if (FILM) film(); else prehrat(); } return; }   // Pomocník: zopakuje krátké úvodní stavění (celá stavba je pod tlačítkem Stavba)
    if (filmJede || filmT) zastavFilm();   // jiné tlačítko během přehrávání: konec přehrávání
    focus = null;   // jiné tlačítko: záběr na cíl z „Ukázat ve 3D“ už neplatí
    dosloz();   // ťuknutí na tlačítko během úvodního stavění → hned hotovo
    if (a === 'vic') { const on = ui.classList.toggle('vic'), b = btn('vic'); b.setAttribute('aria-expanded', on); return; }
    zavriVic();   // po výběru (i čehokoli jiného) se nabídka Víc zavře – zapnutou volbu ukazuje modré Víc
    if (a === 'domu' && B.s != null) { fitStage(true); return; }   // ve stavbě: jen srovnat kameru na etapu
    el.classList.toggle('posunuto', a !== 'domu' && a !== 'stavba');   // „zpět na začátek“ jen když je kam se vracet
    if (a === 'meric') { controls.autoRotate = false; tip && tip.classList.add('pryc'); setMeric(!B.meric); return; }
    if (a === 'stavba') { prepniStavbu(); return; }
    if (a === 'vika' || a === 'rozloz') {   // otevřené víko / rozložené díly zaberou víc místa: kamera je celé zabere do volné plochy
      if (a === 'vika') { st.lidT = st.lidT >= 1 ? 0 : 1; if (st.lidT) st.exT = 0; }   // během úvodního „mrknutí“ (0,45) ťuknutí víko otevře
      else { st.exT = st.exT ? 0 : 1; if (st.exT) st.lidT = 0; }
      const dir = camera.position.clone().sub(controls.target).normalize();
      if (st.exT && dir.y < 0.3) { dir.y = 0.3; dir.normalize(); }   // rozložené: trochu shora, ať se díly nekryjí
      if (!st.lidT && !st.exT) flyTo(dir.multiplyScalar(homeD(dir, false)).add(TARGET), TARGET);
      else { const z = zaber(ptsPoza(st.lidT, st.exT), dir, st.exT ? TARGET_EX : TARGET_LID, { stred: true }); flyTo(z.pos, z.tt); }
    }
    if (a === 'pismena') tagBox.hidden = !tagBox.hidden;
    if (a === 'vruty') setXray(!xray);
    if (a === 'domu') { resetPokusy(); if (xray) setXray(false); tagBox.hidden = true; st.lidT = 0; st.exT = 0; flyTo(home(), TARGET); }
    controls.autoRotate = false; if (!touched) { touched = true; tip && tip.classList.add('pryc'); }
    sync(); kick();
  });
  sync();
  let fly = null, xray = false;
  // čárkované čáry: od špičky vysunutého vrutu do díry, kam patří
  const vkG = Object.keys(data.screws);
  const vk = Object.entries(data.screws).map(([g, sc]) => {
    const a = new Object3D(); a.position.set(...sc.a); grp(g).content.add(a);
    const b = new Object3D(); b.position.set(...sc.b); grp(sc.to).content.add(b);
    return [a, b];
  });
  const vGeo = new BufferGeometry(); vGeo.setAttribute('position', new Float32BufferAttribute(new Float32Array(vk.length * 6), 3));
  const vod = new LineSegments(vGeo, new LineDashedMaterial({ color: 0x0B5CAD, dashSize: 4, gapSize: 3, transparent: true, opacity: 0.9, depthTest: false }));
  vod.visible = false; vod.renderOrder = 5; vod.frustumCulled = false; scene.add(vod);
  const pa = new Vector3(), pb = new Vector3();
  function vodítka(ex) {
    vod.visible = ex > 0.05;
    if (!vod.visible) return;
    root.updateMatrixWorld(true);
    const P = vGeo.attributes.position;
    vk.forEach(([a, b], i) => { a.getWorldPosition(pa); b.getWorldPosition(pb); if (B.ghostG && !B.ghostG.has(vkG[i])) pb.copy(pa); P.setXYZ(2 * i, pa.x, pa.y, pa.z); P.setXYZ(2 * i + 1, pb.x, pb.y, pb.z); });
    P.needsUpdate = true; vod.computeLineDistances(); vod.material.opacity = 0.9 * ex;
  }
  // rentgen: dřevo zprůhlední, ukážou se vruty a díry
  function setXray(on) {
    xray = on;
    xrayObjs.forEach((o) => { o.visible = on; });
    if (!on) vod.visible = false;
    plainObjs.forEach((o) => { o.visible = !on; });
    applyVis(); restyle();
    const b = btn('vruty'); if (b) b.setAttribute('aria-pressed', on);
  }
  function flyTo(to, tt) { fly = { from: camera.position.clone(), tf: controls.target.clone(), to, tt, t0: performance.now() }; }

  // ťuknutí na díl → název
  const ray = new Raycaster(), pt = new Vector2();
  let down = null, hiT = null, capT = null, lit = null;
  canvas.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; zavriVic(); });
  canvas.addEventListener('pointerup', (e) => {
    if (!down || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 6 || performance.now() - down.t > 500) return;
    const r = canvas.getBoundingClientRect();
    pt.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(pt, camera);
    const hit = ray.intersectObjects(pickable.filter((o) => o.visible && worldVisible(o)), false)[0];
    if (cap && !B.meric) {   // ptáček blíž než díl → jeho jméno
      const ph = ray.intersectObjects([DOMOV, STROM].filter((g) => g.visible), true).find((h) => worldVisible(h.object));
      if (ph && (!hit || ph.distance < hit.distance)) {
        let o = ph.object; while (o && !o.userData.druh) o = o.parent;
        if (o) { cap.textContent = JMENA[o.userData.druh] || o.userData.druh; cap.hidden = false; clearTimeout(capT); capT = setTimeout(() => { cap.hidden = true; }, 3200); kick(); return; }
      }
    }
    if (!hit || !cap) return;
    const d = hit.object.userData.part;
    if (B.meric) { zmer(hit); return; }
    if ((d === 'F' || hit.object.userData.g === 'F') && B.s == null && !filmJede && btn('vika')) { btn('vika').click(); cap.textContent = st.lidT ? 'Víko se otevře' : 'Víko se zavře'; cap.hidden = false; clearTimeout(capT); capT = setTimeout(() => { cap.hidden = true; }, 2000); kick(); return; }   // ťuknutí na víko ho otevře / zavře
    cap.textContent = data.names[d] || d; cap.hidden = false;
    clearTimeout(capT); capT = setTimeout(() => { cap.hidden = true; }, 3200);
    const zhasni = () => { if (lit) lit.forEach((m) => m.emissive.setHex(0)); lit = null; if (hl) hlFrame(performance.now()); };   // trvalé zvýraznění z „Ukázat ve 3D“ (hl) vrátit
    zhasni();
    lit = parts[d] || []; lit.forEach((m) => { m.emissive.setHex(0xffd65a); m.emissiveIntensity = 0.42; });
    clearTimeout(hiT); hiT = setTimeout(() => { zhasni(); kick(); }, 1400);
    kick();
  });
  function worldVisible(o) { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; }

  // ================= POKUSY: stavba po etapách, měření, ukázání z Pomocníka =================
  const NE = 99;
  const B = { s: null, meric: false, ghost: null };
  let filmRychl = 1, filmJede = false, filmT = null;   // filmJede: běží přehrávání stavby kus po kusu (ukázka i Přehrát v Pomocníkovi)
  let filmRychlX = 0;   // ukázka: rychlejší skládání dílů   // stav pokusů: etapa stavby, měření, potlačené díly
  const exG = {};
  let hl = null;   // zvýraznění {mats, t0, dur, steady}
  const WOOD = new Color(data.mats.wood.c);
  const appear = (o) => { const [p, m] = o.userData.st || [0, 0]; return p < NE ? p : m; };
  const gone = (o) => { const x = o.userData.st; return x && x.length > 2 ? x[2] : NE; };
  const paintSt = (o) => { const x = o.userData.st; return x && x.length > 3 ? x[3] : -1; };
  function grpTarget(g, plain) {
    const sc = data.screws[g];
    const m = sc ? sc.st : (data.grp_st[g] || [0, 0])[1];
    const S = !plain && B.pendG && B.pendG.has(g) ? B.s - 1 : B.s;
    return S >= m ? 0 : 1;
  }
  // ukázka: díly čekající v etapě na svou chvilku (díra po díře, natírání kus po kusu) se kreslí jako v etapě předtím
  const sO = (o) => (B.pend && B.pend.has(o) ? B.s - 1 : B.s);
  const natiratelny = (o) => o.material && o.material.userData && o.material.userData.c0 && ['green', 'yellow', 'red'].includes(o.material.userData.mat);
  function visAt(o, S) {
    const u = o.userData;
    const a = S >= appear(o), base = a && S < gone(o), cur = u.st && u.st[1] === S;
    if (u.isX) {
      if (xray) return a;
      if (data.screws[u.g]) return a && (cur || u.part === 'vrut35');   // vrut 3,5 × 30 nemá zvlášť hlavičku
      return base && /^(dira4|dira8|odtok)$/.test(u.part);              // vyvrtané díry jsou vidět i bez rentgenu
    }
    if (u.hideX) return base && !xray && !cur;
    return base;
  }
  // viditelnost dílů podle etapy a rentgenu
  function applyVis() {
    for (const o of allObjs) {
      const u = o.userData;
      if (B.s == null) { o.visible = u.isX ? xray && (!B.ghost || B.ghost.has(o)) && (gone(o) >= NE || u.part === 'dira4') : u.hideX ? !xray : gone(o) >= NE; continue; }
      o.visible = visAt(o, sO(o));
    }
  }
  // průhlednost: rentgen, čekající díly (stavba), potlačené díly (ukázání z Pomocníka)
  function restyle() {
    B.ghostG = B.ghost ? new Set([...B.ghost].map((o) => o.userData.g)) : null;
    for (const o of allObjs) {
      const u = o.userData, m = o.material;
      let f = 1;
      const isShell = shell.includes(m);
      if (xray && isShell) f *= m.isLineBasicMaterial ? 0.44 : 0.3;
      if (B.ghost && !B.ghost.has(o)) f *= m.isLineBasicMaterial ? 0.25 : 0.12;
      m.userData.f = f;
      if (u.g === 'H') continue;   // kolík řídí smyčka (vytahování)
      if (m.isLineBasicMaterial) { m.opacity = m.userData.op0 * f; continue; }
      const tr = m.userData.tr0 || f < 0.999;
      if (tr !== m.transparent) m.needsUpdate = true;
      m.transparent = tr; m.opacity = (m.userData.op0 ?? 1) * f; m.depthWrite = (m.userData.dw0 ?? true) && f > 0.999;
      // stavba: dřevo, které ještě není natřené
      if (m.userData.c0 && ['green', 'yellow', 'red'].includes(m.userData.mat)) m.color.copy(B.s != null && sO(o) < paintSt(o) ? WOOD : m.userData.c0);
    }
    kick();
  }
  function pulse(mats, steady, dur = 2600) {
    if (hl) hl.mats.forEach((m) => m.emissive && m.emissive.setHex(0));
    hl = mats.length ? { mats, t0: performance.now(), dur, steady } : null;
    kick();
  }
  function hlFrame(now) {
    if (!hl) return false;
    const k = (now - hl.t0) / hl.dur;
    if (k >= 1 && !hl.steady) { hl.mats.forEach((m) => m.emissive.setHex(0)); hl = null; return true; }
    const i = k >= 1 ? (hl.steady ? 0.55 : 0.3) : 0.18 + 0.32 * (0.5 + 0.5 * Math.sin(k * Math.PI * 6 - Math.PI / 2));
    hl.mats.forEach((m) => { if (m.emissive) { m.emissive.setHex(hl.steady ? 0xff9f1a : 0xffc23a); m.emissiveIntensity = i; } });
    return k < 1;
  }

  // ---- UI pokusů (jen když prohlížeč dostane data-exp) ----
  const exp = el.dataset.exp === '1';
  const panel = document.createElement('div'); panel.className = 'm3d-panel'; panel.hidden = true;
  if (exp) {
    el.append(panel);
    el.classList.add('pokusy');
  }
  // Průběh stavby jen na celé obrazovce: po zmenšení se vypne
  new MutationObserver(() => { if (!filmJede && !filmT && !FILM && !el.classList.contains('full') && B.s != null) prepniStavbu(); }).observe(el, { attributes: true, attributeFilter: ['class'] });
  let stavbaFull = false;   // celou obrazovku zapnul Průběh stavby → po jeho konci ji zase vypne
  function prepniStavbu() {
    controls.autoRotate = false; tip && tip.classList.add('pryc');
    const was = B.s != null;
    st.lidT = 0; st.exT = 0;
    resetPokusy();
    if (was) {
      flyTo(home(), TARGET); sync(); kick();
      if (stavbaFull && el.classList.contains('full')) { stavbaFull = false; el.querySelector('.naplno')?.click(); }
      stavbaFull = false; return;
    }
    if (!el.classList.contains('full')) { stavbaFull = true; el.querySelector('.naplno')?.click(); }   // panel by malé okno zakryl
    setStage(0);
  }
  function syncPok() {
    const sb = el.querySelector('[data-a="stavba"]'); if (sb) sb.setAttribute('aria-pressed', B.s != null);
    const mb = el.querySelector('[data-a="meric"]'); if (mb) mb.setAttribute('aria-pressed', B.meric);
    for (const a of ['vika', 'rozloz']) { const b = el.querySelector(`[data-a="${a}"]`); if (b) b.disabled = B.s != null; }   // ve stavbě by potichu stavbu ukončily
  }
  function resetPokusy() {
    const had = B.s != null || B.ghost;
    focus = null;   // nedojetý „Ukázat ve 3D“ nesmí po chvíli přebít Zpět nebo stavbu
    B.s = null; B.ghost = null; panel.hidden = true; fitPrev = null; viewOffset(); STROM.visible = false; ground.position.y = 0;
    for (const o of Object.values(G)) o.outer.quaternion.identity();
    for (const k in exG) delete exG[k];
    setMeric(false);
    pulse([]);
    controls.maxPolarAngle = Math.PI * 0.62;
    if (had) { if (xray) setXray(false); applyVis(); restyle(); }
    syncPok();
  }

  // ---- stavba po etapách: díly čekají rozložené a skládají se v pořadí návodu ----
  function setStage(s) {
    s = Math.max(0, Math.min(data.etapy.length - 1, s));
    const prev = B.s; B.s = s; st.lidT = 0; st.exT = 0; st.ex = 0; st.lid = 0;
    B.pend = null; B.pendG = null;
    if (filmJede && prev != null && s === prev + 1) {
      B.pend = new Set(allObjs.filter((o) => visAt(o, s) !== visAt(o, s - 1) || (natiratelny(o) && paintSt(o) === s)));
      B.pendG = new Set(Object.keys(G).filter((g) => grpTarget(g, true) !== (() => { B.s = s - 1; const t = grpTarget(g, true); B.s = s; return t; })()));
    }
    if (prev == null) { if (xray) setXray(false); tagBox.hidden = true; if (cap) cap.hidden = true; sync(); for (const g in G) exG[g] = grpTarget(g); }
    applyVis(); restyle();
    // zvýraznit, co v této etapě přibylo nebo se změnilo
    const zmena = (o) => { const x = o.userData.st || []; return x[0] === s || x[1] === s || x[3] === s; };
    const ubyl = new Set(allObjs.filter((o) => gone(o) === s && o.userData.g !== 'T').map((o) => o.userData.g + '|' + o.userData.part));
    const nove = allObjs.filter((o) => o.visible && o.material && o.material.emissive && (zmena(o) || ubyl.has(o.userData.g + '|' + o.userData.part))).map((o) => o.material);
    if (!filmJede) pulse(nove, false, 2400);
    const E = data.etapy[s], col = data.barvy_faze[E.faze];
    panel.hidden = false;
    if (!panel.firstChild) {   // panel se staví jen jednou – posuvník pak jde táhnout plynule přes všechny kroky
      panel.innerHTML = `<div class="m3d-st"><button type="button" data-s="-1" aria-label="Předchozí">‹</button><input type="range" min="0" max="${data.etapy.length - 1}" step="1" value="0" aria-label="Krok stavby"><button type="button" data-s="1" aria-label="Další">›</button></div><div class="m3d-st-t"></div>`;
      panel.querySelector('input').addEventListener('input', (e) => { if (+e.target.value !== B.s) setStage(+e.target.value); });
      panel.querySelectorAll('[data-s]').forEach((b) => { b.onclick = () => setStage(B.s + +b.dataset.s); });
    }
    const inp = panel.querySelector('input'); if (+inp.value !== s) inp.value = s;
    panel.querySelector('.m3d-st-t').innerHTML = filmJede ? `<b style="background:${col}">Fáze ${E.faze} · ${E.nazev}</b>` : `<b style="background:${col}">Fáze ${E.faze} · ${E.nazev}</b> <span>${E.kroky.includes('–') ? 'kroky' : 'krok'} ${E.kroky} v návodu</span><br>${E.text}`;
    viewOffset();   // text má různý počet řádků – posun obrazu nad panel podle nové výšky
    const naStrome = s === data.etapy.length - 1;
    if (naStrome && !STROM.visible) { strom.reset(); strom.nastav(true, performance.now()); }
    if (!naStrome) strom.reset();
    STROM.visible = naStrome; ground.position.y = naStrome ? -320 : 0;
    if (prev == null) setTimeout(() => fitStage(true), 150);   // po přepnutí na celou obrazovku
    else fitStage(false);
    syncPok(); sync(); kick();
  }
  // poloha skupiny ve stavbě: e = 1 čeká na stole, 0 je na svém místě
  const qI = new Quaternion(), qT = new Quaternion(), vC = new Vector3(), vT = new Vector3();
  function poseStavba(g, o, e) {
    const ck = data.cek[g];
    if (!ck) { o.outer.quaternion.identity(); return false; }
    qT.set(...ck.q); o.outer.quaternion.slerpQuaternions(qI, qT, e);
    vC.set(...ck.c); vT.set(...ck.t);
    const p = vC.clone().lerp(vT, e); p.z += Math.sin(Math.PI * e) * 90;   // obloukem nad ostatními díly
    o.outer.position.copy(p.sub(vC.applyQuaternion(o.outer.quaternion)));
    return true;
  }
  // stavba: obraz se posune nad panel s posuvníkem (viewOffset výše – jinak by panel zakryl spodek)
  // kamera: vejde se všechno, co je v etapě vidět (díly už na svém místě)
  let fitPrev = null;
  function fitStage(force) {
    const saved = Object.entries(G).map(([g, o]) => [o, o.outer.position.clone(), o.outer.quaternion.clone()]);
    for (const [g, o] of Object.entries(G)) {
      const sc = data.screws[g], e = grpTarget(g, true);
      if (!poseStavba(g, o, e)) { const x = sc ? sc.w.map((c) => c * sc.pull) : [0, 0, 0]; o.outer.position.set(x[0] * e, x[1] * e, x[2] * e); }
    }
    root.updateMatrixWorld(true);
    const box = new Box3();
    for (const o of allObjs) if (o.isMesh && worldVisible(o) && !data.screws[o.userData.g]) box.expandByObject(o);
    if (STROM.visible) STROM.children.forEach((o) => { if (o.isMesh) box.expandByObject(o); });
    for (const [o, p, q] of saved) { o.outer.position.copy(p); o.outer.quaternion.copy(q); }
    root.updateMatrixWorld(true);
    if (box.isEmpty()) return;
    const c = box.getCenter(new Vector3()), r = box.getSize(new Vector3()).length() / 2;
    if (!force && fitPrev && c.distanceTo(fitPrev.c) < 0.12 * r && Math.abs(r / fitPrev.r - 1) < 0.12) return;
    fitPrev = { c, r };
    viewOffset();   // obraz nad panelem a vlevo od tlačítek
    const dir = camera.position.clone().sub(controls.target).normalize();
    if (dir.y < 0.42) { dir.y = 0.42; dir.normalize(); }
    // rohy krabice: vše uvnitř volné plochy nad panelem s malým okrajem
    const pts = [];
    for (let i = 0; i < 8; i++) pts.push(new Vector3(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y, i & 4 ? box.max.z : box.min.z));
    const d = Math.max(fitDist(pts, dir, c), 520);
    flyTo(dir.multiplyScalar(d).add(c), c);
  }

  function cilObjs(c) {
    const ps = new Set(c.parts || []), ss = new Set(c.sets || []);
    return allObjs.filter((o) => {
      const u = o.userData, sc = data.screws[u.g];
      if (sc) return ss.has(sc.set);
      return ps.has(u.part);
    }).concat(ps.has('seed') ? S.children : []);
  }

  // ---- ukázání z Pomocníka: [[3d:cíl:stav…]] ----
  let focus = null;   // {objs, zesp} – záběr na cíl (při změně velikosti plátna se přepočítá, dokud dítě neotočí kamerou)
  function ukaz(cil, stavy = []) {
    const c = data.cile[cil]; if (!c) return false;
    dosloz();
    if (filmJede || filmT) { clearTimeout(filmT); filmT = null; filmJede = false; filmRychl = 1; B.pend = null; B.pendG = null; el.classList.remove('filmuje'); }   // Ukázat ve 3D přeruší přehrávání
    resetPokusy();
    const objs = cilObjs(c);
    const needX = (c.sets && c.sets.length) || (c.parts || []).some((p) => /^(dira|odtok)/.test(p)) || stavy.includes('rentgen');
    if (!!needX !== xray) setXray(!!needX);
    st.lidT = stavy.includes('otevrit') ? 1 : 0;
    st.exT = stavy.includes('rozlozit') ? 1 : 0;
    B.ghost = objs.length ? new Set(objs.filter((o) => o.isMesh || o.isInstancedMesh || o.isLineSegments)) : null;
    if (c.parts && c.parts.includes('seed')) B.ghost = null;
    applyVis(); restyle();
    pulse(objs.map((o) => o.material).filter((m) => m && m.emissive), true, 3000);
    controls.autoRotate = false; tip && tip.classList.add('pryc'); el.classList.add('posunuto');
    if (cap) { cap.textContent = c.t; cap.hidden = false; clearTimeout(capT); capT = setTimeout(() => { cap.hidden = true; }, 4000); }
    focus = { objs, zesp: stavy.includes('zespodu') || (c.sets || []).some((x) => x.startsWith('vruty-dno')) };
    zaberCil();   // kamera letí hned – záběr se spočítá pro cílovou pózu (otevřené víko / rozložené díly)
    sync(); kick();
    return true;
  }
  // ukázka pro tátu: celá stavba po etapách sama za sebou (asi 30 s), na konci krmítko na stromě k prohlížení
  const FILM_MS = 20000;   // celé přehrání asi 20 s
  function udalosti() {   // co se v etapě mění, rozdělené na malé kousky v pořadí: díly přiletí, díry/vruty/kotoučky po jednom, natírání kus po kusu
    const skup = [...B.pendG].sort((a, b) => (data.screws[a] ? 1 : 0) - (data.screws[b] ? 1 : 0)).map((g) => ({ g, objs: [...B.pend].filter((o) => o.userData.g === g) }));
    const vSkup = new Set(B.pendG);
    const zbyle = [...B.pend].filter((o) => !vSkup.has(o.userData.g));
    const barva = new Map(), kusy = [];
    const pos = (o) => { const v = new Vector3(); o.getWorldPosition(v); return v; };
    for (const o of zbyle) {
      if (visAt(o, B.s) === visAt(o, B.s - 1)) {   // jen natření: celý díl naráz
        const k = o.userData.g + '|' + o.userData.part;
        if (!barva.has(k)) barva.set(k, { objs: [] }); barva.get(k).objs.push(o);
      } else kusy.push({ objs: [o], p: pos(o) });
    }
    kusy.sort((a, b) => a.p.x - b.p.x || a.p.y - b.p.y || a.p.z - b.p.z);
    return [...skup, ...kusy, ...barva.values()];
  }
  function zastavFilm() {
    clearTimeout(filmT); filmT = null; filmJede = false; filmRychl = 1; B.pend = null; B.pendG = null; el.classList.remove('filmuje');
    resetPokusy(); if (!FILM) { el.classList.remove('posunuto'); domaSmi = true; flyTo(home(), TARGET); sync(); kick(); }
  }
  function film() {
    clearTimeout(filmT); resetPokusy(); controls.autoRotate = false; tip && tip.classList.add('pryc');
    zavriVic(); if (xray) setXray(false); tagBox.hidden = true; if (cap) cap.hidden = true; st.lidT = 0; st.exT = 0;
    slozeni = null; zrniT = null; domaSmi = false; touched = true; el.classList.toggle('posunuto', !FILM);   // Pomocník: Zpět přehrávání zastaví
    filmJede = true; el.classList.add('filmuje');
    filmRychl = 3;   // díly letí rychle, ať stihnou doletět
    // odhad počtu kousků pro rozpočet času (díry, vruty, natírání)
    let n = 0;
    for (let s = 1; s < data.etapy.length; s++) n += allObjs.filter((o) => visAt(o, s) !== visAt(o, s - 1) || (natiratelny(o) && paintSt(o) === s)).length;
    const PAUZA = 220, krok = Math.max(12, Math.min(140, (FILM_MS - PAUZA * data.etapy.length) / Math.max(1, n)));
    let s = 0;
    const etapa = () => {
      setStage(s);
      const ev = s === 0 ? [] : udalosti();
      let i = 0;
      const dalsi = () => {
        if (i < ev.length) {
          const e = ev[i++];
          for (const o of e.objs) B.pend.delete(o);
          if (e.g) B.pendG.delete(e.g);
          applyVis(); restyle();
          pulse(e.objs.filter((o) => o.material && o.material.emissive).map((o) => o.material), false, 450);
          filmT = setTimeout(dalsi, krok * Math.max(1, e.objs.length > 1 && !e.g ? 3 : 1) / (e.g ? 0.5 : 1));
          return;
        }
        if (++s < data.etapy.length) filmT = setTimeout(etapa, s === 1 ? 900 : PAUZA);
        else {
          filmRychl = 1; B.pend = null; B.pendG = null; filmJede = false; el.classList.remove('filmuje');
          if (FILM) { filmT = null; ukazTip(); }
          else filmT = setTimeout(zastavFilm, 2600);   // Pomocník: chvíli na stromě, pak zpátky ke krmítku s ptáky
        }
      };
      filmT = setTimeout(dalsi, s === 0 ? 0 : 60);
    };
    etapa();
  }
  el.m3d = { ukaz, cile: data.cile, film };
  function focus_male(objs, celek, ref) {
    // kusy blízko u sebe (kroužek očka + jeho závit) spojit do jedné skupiny
    const kusy = [];
    for (const o of objs) {
      if (!o.isMesh || o.isInstancedMesh) continue;
      const bx = new Box3().setFromObject(o); if (bx.isEmpty() || bx.getSize(new Vector3()).length() > 120) continue;   // jen malé kusy
      const k = kusy.find((x) => x.distanceToPoint(bx.getCenter(new Vector3())) < 40);
      if (k) k.union(bx); else kusy.push(bx);
    }
    if (kusy.length < 2 || kusy.length > 3) return null;
    const max = Math.max(...kusy.map((b) => b.getSize(new Vector3()).length()));
    if (max > 150 || celek.getSize(new Vector3()).length() < max * 2.5) return null;
    return kusy.reduce((a, b) => (b.getCenter(new Vector3()).distanceTo(ref) < a.getCenter(new Vector3()).distanceTo(ref) ? b : a));
  }
  // záběr na cíl: cíl celý ve volné ploše (mezi tlačítky, pod popiskem nahoře) a kolem něj kus krmítka, ať je vidět, kde je
  function zaberCil() {
    if (!focus) return;
    const { objs, zesp } = focus;
    let dir = DIR.clone();
    if (zesp) { controls.maxPolarAngle = Math.PI * 0.92; dir.y = 0; dir.normalize().multiplyScalar(0.72); dir.y = -0.7; dir.normalize(); }
    else if (dir.y < 0.25) { dir.y = 0.35; dir.normalize(); }
    const top = cap && !cap.hidden ? cap.offsetTop + cap.offsetHeight + 4 : 0;
    const z = vPoze(st.lidT, st.exT, () => {
      const vis = objs.filter((o) => (o.isMesh || o.isInstancedMesh) && o.visible);
      let box = new Box3(); vis.forEach((o) => box.expandByObject(o));
      if (box.isEmpty()) return null;
      // malé samostatné díly daleko od sebe (2 očka na koncích střechy, 2 panty): přiblížit na ten blíž ke kameře
      const male = focus_male(vis, box, box.getCenter(new Vector3()).addScaledVector(dir, 900));
      if (male) box = male;
      const pts = male ? [] : rohy(vis);
      // okolí: v každém směru aspoň ~16 cm krmítka kolem cíle (malý pant by jinak vyplnil celý obraz a nebylo by vidět, kde je)
      const okoli = box.clone(), cc = box.getCenter(new Vector3()), sz = box.getSize(new Vector3());
      for (const k of ['x', 'y', 'z']) { const half = Math.max(sz[k] / 2 + 12, 45); okoli.min[k] = cc[k] - half; okoli.max[k] = cc[k] + half; }
      for (let i = 0; i < 8; i++) pts.push(new Vector3(i & 1 ? okoli.max.x : okoli.min.x, i & 2 ? okoli.max.y : okoli.min.y, i & 4 ? okoli.max.z : okoli.min.z));
      return zaber(pts, dir, box.getCenter(new Vector3()), { stred: true, top });
    });
    if (z) flyTo(z.pos, z.tt);
  }
  // ---- měření hrany ťuknutím ----
  const mGeo = new BufferGeometry(); mGeo.setAttribute('position', new Float32BufferAttribute(new Float32Array(6), 3));
  const mLine = new LineSegments(mGeo, new LineBasicMaterial({ color: 0xd62828, depthTest: false, transparent: true }));
  mLine.renderOrder = 9; mLine.visible = false; mLine.frustumCulled = false; scene.add(mLine);
  const mDots = [0, 1].map(() => { const d = new Mesh(new SphereGeometry(2.4, 10, 8), new MeshBasicMaterial({ color: 0xd62828, depthTest: false })); d.renderOrder = 9; d.visible = false; scene.add(d); return d; });
  const mLab = document.createElement('span'); mLab.className = 'm3d-mm'; mLab.hidden = true; el.appendChild(mLab);
  let mSeg = null;   // {obj, a, b} v lokálních souřadnicích čar
  const KULATE = new Set(['G', 'H', 'ocko', 'seed', 'vrut', 'vrut3', 'vrut35', 'dira2', 'dira4', 'dira8', 'odtok', 'dirka']);
  function setMeric(on) {
    B.meric = on;
    if (!on) { mSeg = null; mLine.visible = false; mDots.forEach((d) => { d.visible = false; }); mLab.hidden = true; }
    else if (cap) { cap.textContent = 'Ťukni na hranu dílu'; cap.hidden = false; clearTimeout(capT); capT = setTimeout(() => { cap.hidden = true; }, 2500); }
    syncPok(); kick();
  }
  const la = new Vector3(), lb = new Vector3(), lp = new Vector3(), tmp = new Vector3();
  function zmer(hit) {
    const o = hit.object, d = o.userData.part;
    const rozm = data.rozmery[d] ? `\n${data.rozmery[d]}` : '';   // rozměry na druhý řádek
    const name = (data.names[d] || d).replace(/\s*\([^)]*\)/g, '');
    const ed = edgeObjs.find((e) => e.userData.key === o.userData.key);
    if (!ed || KULATE.has(d)) {
      mSeg = null; mLine.visible = false; mDots.forEach((x) => { x.visible = false; }); mLab.hidden = true;
      cap.textContent = name + rozm; cap.hidden = false; clearTimeout(capT); capT = setTimeout(() => { cap.hidden = true; }, 3500); kick(); return;
    }
    ed.worldToLocal(lp.copy(hit.point));
    const P = ed.geometry.attributes.position;
    let best = null, bd = Infinity;
    for (let i = 0; i < P.count; i += 2) {
      la.fromBufferAttribute(P, i); lb.fromBufferAttribute(P, i + 1);
      const ab = tmp.copy(lb).sub(la), L2 = ab.lengthSq(); if (L2 < 4) continue;
      const t = clamp01(lp.clone().sub(la).dot(ab) / L2);
      const dd = la.clone().addScaledVector(ab, t).distanceTo(lp);
      if (dd < bd) { bd = dd; best = [la.clone(), lb.clone()]; }
    }
    if (!best) return;
    mSeg = { obj: ed, a: best[0], b: best[1] };
    const L = best[0].distanceTo(best[1]);
    mLab.textContent = (Math.abs(L - Math.round(L)) < 0.15 ? Math.round(L) : L.toFixed(1).replace('.', ',')) + ' mm';
    mLab.hidden = false; mLine.visible = true; mDots.forEach((x) => { x.visible = true; });
    cap.textContent = name + rozm; cap.hidden = false; clearTimeout(capT); capT = setTimeout(() => { cap.hidden = true; }, 3500);
    kick();
  }
  const w1 = new Vector3(), w2 = new Vector3(), mPos = { x: 0, y: 0 };
  function placeMeasure() {
    if (!mSeg) return;
    mSeg.obj.localToWorld(w1.copy(mSeg.a)); mSeg.obj.localToWorld(w2.copy(mSeg.b));
    const P = mGeo.attributes.position; P.setXYZ(0, w1.x, w1.y, w1.z); P.setXYZ(1, w2.x, w2.y, w2.z); P.needsUpdate = true;
    mDots[0].position.copy(w1); mDots[1].position.copy(w2);
    const m = w1.clone().lerp(w2, 0.5).project(camera);
    mPos.x = (m.x * 0.5 + 0.5) * canvas.clientWidth; mPos.y = (-m.y * 0.5 + 0.5) * canvas.clientHeight;
    mLab.style.transform = `translate(${mPos.x}px, ${mPos.y}px) translate(-50%, -130%)`;
  }

  function pokusFrame(now) {
    return hlFrame(now);
  }

  // velikost
  let refitT = null, homeD0 = 0;
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    vyberOffX();
    // nový poměr stran (třeba celá obrazovka): kamera se oddálí/přiblíží tak, aby krmítko vypadalo stejně
    const hd = homeD(DIR, true);
    if (!homeD0) { camera.position.copy(home()); controls.update(); }   // první zaměření
    const k = homeD0 ? hd / homeD0 : 1; homeD0 = hd;
    if (Math.abs(k - 1) > 0.01) {
      camera.position.sub(controls.target).multiplyScalar(k).add(controls.target);
      if (fly) { fly.to.sub(fly.tt).multiplyScalar(k).add(fly.tt); fly.from.sub(fly.tf).multiplyScalar(k).add(fly.tf); }   // i začátek letu, jinak kamera skočí
    }
    renderer.render(scene, camera);   // setSize smaže obraz – hned nakreslit, ať to necukne
    if (B.s != null) { clearTimeout(refitT); refitT = setTimeout(() => fitStage(true), 120); }   // ve stavbě (třeba přechod na celou obrazovku na šířku) znovu zaměřit etapu
    else if (focus) { clearTimeout(refitT); refitT = setTimeout(zaberCil, 120); }   // „Ukázat ve 3D“: znovu zabrat cíl
    kick();
  }
  new ResizeObserver(resize).observe(el);

  // smyčka – běží jen když je prohlížeč vidět a něco se hýbe
  let visible = true, idle = 0;
  const v3 = new Vector3();
  function kick() { idle = 0; if (visible && !document.hidden) renderer.setAnimationLoop(frame); }
  let last = performance.now(), frameN = 0;
  const uvodSkryte = new Set();
  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000); last = now; frameN++;
    let moving = controls.autoRotate;
    const step = (k, tk, speed) => { const d = st[tk] - st[k]; if (Math.abs(d) > 1e-4) { st[k] += Math.sign(d) * Math.min(Math.abs(d), dt * speed); moving = true; } else st[k] = st[tk]; };
    step('lid', 'lidT', 0.62); step('ex', 'exT', 0.8);
    if (fly) {
      const t = clamp01((now - fly.t0) / 1100), k = ease(t);
      camera.position.lerpVectors(fly.from, fly.to, k); controls.target.lerpVectors(fly.tf, fly.tt, k);
      moving = true; if (t >= 1) fly = null;
    }
    // kolík nahoru ven z víka, pak se víko odklopí dozadu
    const L = st.lid, ex = ease(st.ex);
    const lift = ease(clamp01(L / 0.32)) * data.pin.lift;
    const pinA = 1 - clamp01((L - 0.3) / 0.15);
    const ang = ease(clamp01((L - 0.36) / 0.64)) * data.lid.open;
    G.F.pivot.rotation.x = ang;
    for (const [g, o] of Object.entries(G)) {
      const sc = data.screws[g];
      let x = sc ? sc.w.map((c) => c * sc.pull) : data.explode[g] || [0, 0, 0];   // vrut se při rozložení vysune ze své díry
      let e = ex;
      if (B.s != null) {   // stavba: každá skupina se složí v etapě, kdy se montuje
        const tg = grpTarget(g), cur = exG[g] ?? tg, d = tg - cur;
        exG[g] = Math.abs(d) < 1e-3 ? tg : cur + Math.sign(d) * Math.min(Math.abs(d), dt * filmRychl * (sc ? 1.1 : 0.8));
        if (exG[g] !== tg) moving = true;
        e = ease(exG[g]);
        if (!sc) o.outer.visible = true;   // díl schovaný úvodním stavěním (stavba zapnutá dřív, než přiletěl)
        if (poseStavba(g, o, e)) continue;
        if (!sc) e = 0;   // bez místa na stole se díl objeví rovnou na svém místě
      }
      let skryt = false;
      if (B.s == null && slozeni) {   // úvodní stavění: díl přiletí z rozložené polohy (o kus dál, ať je pohyb vidět)
        const k = slozK(g, now);
        if (k == null) skryt = true; else if (k > e) { e = k; x = [x[0], x[1] * 0.5, x[2] * 0.35]; }   // nahoru a dozadu jen kousek: štíty a střecha nevyletí z rámečku
        if (sc && !skryt) skryt = k > 0.02;   // vrut se objeví až na svém místě
        moving = true;
      }
      o.outer.position.set(x[0] * e, x[1] * e, x[2] * e);
      if (sc) o.outer.visible = !skryt && !(B.s == null && !xray && ex > 0.01);
      else o.outer.visible = !skryt;
      if (skryt) uvodSkryte.add(g);   // rozložené bez Vrutů: vruty schovat (bez rentgenu by visely ve vzduchu)
    }
    const stavi = !!slozeni || zrniT != null;   // během stavění a sypání je Přehrát schované (nezakrývá letící díly)
    if (stavi !== el.classList.contains('stavi')) el.classList.toggle('stavi', stavi);
    if (slozeni && now > slozeni.t0 && Object.keys(G).every((g) => slozK(g, now) === 0)) dosloz(false);
    if (zrniT != null) {
      const k = B.s != null ? 1 : ease(clamp01((now - zrniT) / ZRNI_MS));
      S.scale.z = Math.max(0.02, k); S.position.z = ZRNI_DNO * (1 - S.scale.z);
      if (k < 1) moving = true; else { if (zrniT > 0 && vratKameru) { flyTo(home(), TARGET); ukazTip(); } zrniT = null; domaSmi = true; }
    }
    if (pokusFrame(now)) moving = true;
    // ptáci: let = plné snímky; jen sedí = stačí každý 3. snímek (šetří baterii)
    if (B.s != null) doma.reset(); else doma.nastav(domaSmi && !st.lidT && !st.exT && !xray && !B.meric && !B.ghost && tagBox.hidden, now);
    const ptaci = Math.max(STROM.visible ? strom.snimek(now) : 0, doma.snimek(now));
    if (ptaci === 2) moving = true;
    if (xray) vodítka(ex);
    G.H.outer.position.add(v3.set(...data.pin.dir).multiplyScalar(lift));
    G.H.outer.visible = pinA > 0.01 && !uvodSkryte.has('H');
    uvodSkryte.clear();
    pinMats.forEach((m) => { const f = m.userData.f ?? 1; m.opacity = (m.isLineBasicMaterial ? 0.5 : 1) * pinA * f; const tr = pinA * f < 0.999; if (tr !== m.transparent) { m.transparent = tr; m.needsUpdate = true; } m.depthWrite = pinA * f > 0.5; });
    S.visible = B.s != null ? B.s >= data.etapy.length - 2 : st.ex < 0.03 && !xray && !B.ghost && !(slozeni && !(slozeni.stoji && now < slozeni.t0)) && !(zrniT > 0 && now < zrniT);   // zrní se nasype až do hotového krmítka (zrniT)
    if (controls.update()) moving = true;
    if (moving || ptaci !== 1 || frameN % 3 === 0 || lit) renderer.render(scene, camera);
    if (B.meric || hl) placeMeasure();   // nejdřív měření: písmena se jeho štítku vyhnou
    if (!tagBox.hidden) placeTags(frameN % 6 === 0);
    if (!moving && !ptaci && ++idle > 30 && !lit) renderer.setAnimationLoop(null);
  }
  const w3 = new Vector3();
  // posuny písmena, když by se překrylo s jiným (nejdřív na místě, pak kousek vedle; jinak se schová)
  const POSUN = [[0, 0]];
  for (const r of [16, 26]) for (let i = 0; i < 8; i++) POSUN.push([Math.round(Math.cos(i * Math.PI / 4) * r), Math.round(Math.sin(i * Math.PI / 4) * r)]);
  function placeTags(occl) {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    const occ = occl ? pickable.filter((o) => o.userData.part !== 'seed' && worldVisible(o) && !(o.material && o.material.transparent)) : null;   // slunečnice nezakrývá (a semínek je moc)
    for (const t of tags) {
      t.o.getWorldPosition(w3);
      t.dist = w3.distanceTo(camera.position);
      if (occ) {
        ray.set(camera.position, w3.clone().sub(camera.position).normalize());
        const hit = ray.intersectObjects(occ, false)[0];
        t.vis = hit && hit.distance < t.dist - 10 ? 0.28 : 1;
      }
      w3.project(camera);
      const ts = data.tag_st[t.g];
      t.hide = w3.z > 1 || (t.g === 'H' && !G.H.outer.visible) || (B.s != null && ts && B.s < (ts[0] < 99 ? ts[0] : ts[1])) || (B.s != null && t.t === 'G' && B.s < 16);   // kotoučky G jsou na F až od etapy 16
      t.x = (w3.x * 0.5 + 0.5) * w; t.y = (-w3.y * 0.5 + 0.5) * h;
    }
    // překryvy: přednost mají viditelná (nezakrytá) a bližší písmena; štítek měření je překážka
    const lab = !mLab.hidden && mLab.offsetWidth ? { x0: mPos.x - mLab.offsetWidth / 2 - 14, x1: mPos.x + mLab.offsetWidth / 2 + 14, y0: mPos.y - mLab.offsetHeight * 1.3 - 14, y1: mPos.y - mLab.offsetHeight * 0.3 + 14 } : null;
    const placed = [], D2 = 29 * 29;
    for (const t of tags.slice().sort((a, b) => (b.vis - a.vis) || (a.dist - b.dist))) {
      let pos = null;
      if (!t.hide) {
        for (const [dx, dy] of POSUN) {
          const x = t.x + dx, y = t.y + dy;
          if (lab && x > lab.x0 && x < lab.x1 && y > lab.y0 && y < lab.y1) continue;
          if (placed.some((p) => (p[0] - x) ** 2 + (p[1] - y) ** 2 < D2)) continue;
          pos = [x, y]; break;
        }
      }
      if (pos) { placed.push(pos); t.s.style.transform = `translate(${pos[0]}px, ${pos[1]}px) translate(-50%, -50%)`; }
      t.s.style.opacity = pos ? t.vis : 0;
    }
  }

  new IntersectionObserver((en) => { visible = en[0].isIntersecting; if (visible) kick(); else renderer.setAnimationLoop(null); }).observe(el);
  document.addEventListener('visibilitychange', () => { if (document.hidden) renderer.setAnimationLoop(null); else kick(); });
  applyVis(); restyle();   // hned po načtení: tělesa jen pro Průběh stavby schovat
  resize();
  kick();
  requestAnimationFrame(() => el.classList.add('hotovo'));
}

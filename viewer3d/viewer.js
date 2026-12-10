// 3D prohlížeč hotového krmítka pro Pomocníka. Geometrie: pomocnik/3d/krmitko.json (tools/model3d.py z model.py).
// Build: cd viewer3d && npm install && npm run build  →  pomocnik/3d/viewer.js
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Object3D, Mesh, LineSegments, InstancedMesh,
  BufferGeometry, Float32BufferAttribute, SphereGeometry, BoxGeometry, TorusGeometry, PlaneGeometry, CylinderGeometry, ConeGeometry,
  MeshStandardMaterial, LineBasicMaterial, ShadowMaterial, HemisphereLight, DirectionalLight,
  Matrix4, Vector3, LineDashedMaterial, Vector2, Quaternion, Euler, Color, Raycaster, PCFSoftShadowMap, DoubleSide, MathUtils,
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
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = PCFSoftShadowMap;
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
      if (mat !== 'plexi' || true) pickable.push(obj);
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
  // ==== PTÁCI 3D – ZAČÁTEK (vzhled ptáků: PTACI a ptak(); viz KOLABORACE.md) ====
  // ptáci: hezcí než skuteční – kulatí, velké oči, jasné barvy; kresba hlavy = nášivky přilepené k povrchu
  const PTACI = {
    konadra: { zada: '#8FA85A', bricho: '#F5D03C', hlava: '#1F2027', kridla: '#6F8CA8', ocas: '#5C7690', zobak: '#2A2522', nohy: '#7C8790',
      flek: [['#FFFFFF', [0.3, 0.92, -0.25], 0.5, 0.36]], pruh: '#1F2027' },
    modrinka: { zada: '#8DB27E', bricho: '#F7DA4F', hlava: '#FFFFFF', kridla: '#3D85D6', ocas: '#3D85D6', zobak: '#2A2522', nohy: '#7C8790',
      flek: [['#3D90DA', [0.05, 0, 1], 0.72, 0.72], ['#1E2A4A', [0.45, 0.85, 0.12], 0.6, 0.1], ['#1E2A4A', [-0.05, 0.62, -0.78], 0.62, 0.12]] },
    hyl: { zada: '#8E949E', bricho: '#EE6670', hlava: '#EE6670', kridla: '#2B2B33', ocas: '#22222A', zobak: '#22222A', nohy: '#6B625A',
      flek: [['#22222A', [0.3, 0, 1], 0.9, 0.9], ['#22222A', [1, 0, -0.08], 0.28, 0.26]], pruhKridlo: '#E9E9EE' },
    brhlik: { zada: '#7592B2', bricho: '#F3B47E', hlava: '#7592B2', kridla: '#5D7896', ocas: '#56708C', zobak: '#33302C', nohy: '#9A8A70', dlouhy: true,
      flek: [['#FFFFFF', [0.6, 0.5, -0.62], 0.55, 0.38], ['#1F2027', [0.42, 0.88, 0.14], 0.75, 0.1]] },
  };
  const koule = new SphereGeometry(1, 36, 26);
  const ZZ = new Vector3(0, 0, 1), XX = new Vector3(1, 0, 0);
  function ptak(druh) {
    const P = PTACI[druh], g = new Group(), telo = new Group(); g.add(telo); g.rotation.order = 'ZYX';
    const k = (m, pos, scl, par = telo, rot) => { const o = new Mesh(koule, m); o.position.set(...pos); o.scale.set(...scl); if (rot) o.rotation.set(...rot); o.castShadow = true; par.add(o); return o; };
    const R = 0.7;
    // nášivka: kousek koule těsně nad povrchem (kopíruje ho), elipsa s úhlovými poloosami a (vodorovně) × b (svisle)
    const nasivka = (par, col, dir, a, b, rr = R) => {
      for (const s of (Math.abs(dir[1]) > 0.05 ? [1, -1] : [1])) {
        const y = new Vector3(dir[0], s * dir[1], dir[2]).normalize();
        const x = new Vector3().crossVectors(y, Math.abs(y.z) > 0.8 ? XX : ZZ).normalize(), z = new Vector3().crossVectors(x, y);
        const geo = new SphereGeometry(1, 40, 14, 0, Math.PI * 2, 0, 1), P3 = geo.attributes.position;
        for (let i = 0; i < P3.count; i++) {
          const vx = P3.getX(i), vy = P3.getY(i), vz = P3.getZ(i), th = Math.acos(Math.min(1, vy)), sn = Math.hypot(vx, vz) || 1;
          const u = th * (vx / sn) * a, w = th * (vz / sn) * b, r = Math.hypot(u, w) || 1e-9, sr = Math.sin(r) / r;
          P3.setXYZ(i, u * sr * rr * 1.012, Math.cos(r) * rr * 1.012, w * sr * rr * 1.012);
        }
        geo.computeVertexNormals();
        const o = new Mesh(geo, mm(col, 0.5)); o.quaternion.setFromRotationMatrix(new Matrix4().makeBasis(x, y, z)); par.add(o);
      }
    };
    k(mm(P.zada, 0.55), [0, 0, 0], [1.1, 0.92, 0.95], telo, [0, -0.22, 0]);
    const br = new Group(); br.position.set(0.34, 0, -0.18); br.scale.set(0.86, 0.82, 0.78); telo.add(br);
    k(mm(P.bricho, 0.6), [0, 0, 0], [1, 1, 1], br);
    if (P.pruh) nasivka(br, P.pruh, [1, 0, -0.15], 0.17, 0.75, 1);
    const ocas = new Group(); ocas.position.set(-0.9, 0, 0.12); ocas.rotation.y = -0.42; telo.add(ocas);
    k(mm(P.ocas, 0.5), [-0.55, 0, 0], [0.78, 0.3, 0.09], ocas);
    const kr = [1, -1].map((s) => {
      const w = new Group(); w.position.set(0.02, s * 0.74, 0.3); telo.add(w);
      k(mm(P.kridla, 0.5), [-0.42, s * 0.04, -0.08], [0.82, 0.13, 0.48], w, [s * 0.22, -0.22, 0]);
      if (P.pruhKridlo) k(mm(P.pruhKridlo, 0.5), [-0.18, s * 0.11, -0.12], [0.36, 0.05, 0.12], w, [s * 0.22, -0.22, 0]);
      return w;
    });
    const hl = new Group(); hl.position.set(0.8, 0, 0.74); telo.add(hl);
    k(mm(P.hlava, 0.45), [0, 0, 0], [R, R, R], hl);
    for (const [c, d, a, b] of P.flek) nasivka(hl, c, d, a, b);
    const oko = mm('#121214', 0.12), lesk = new MeshBasicMaterial({ color: 0xffffff });
    for (const s of [1, -1]) {
      const d = new Vector3(0.5, s * 0.82, 0.16).normalize();
      k(oko, d.clone().multiplyScalar(R - 0.04).toArray(), [0.135, 0.135, 0.15], hl);
      k(lesk, d.clone().multiplyScalar(R + 0.07).add(new Vector3(0.05, 0, 0.06)).toArray(), [0.04, 0.04, 0.04], hl);
    }
    const [zr, zd] = P.dlouhy ? [0.12, 0.5] : druh === 'hyl' ? [0.2, 0.3] : [0.13, 0.32];
    const zob = new Mesh(new ConeGeometry(zr, zd, 20), mm(P.zobak, 0.4)); zob.rotation.z = -Math.PI / 2; zob.position.set(R + zd / 2 - 0.06, 0, -0.06); hl.add(zob);
    const nohy = new Group(); telo.add(nohy);
    const nm = mm(P.nohy, 0.7);
    for (const s of [1, -1]) {
      const n = new Mesh(new CylinderGeometry(0.055, 0.055, 0.36, 8), nm); n.rotation.x = Math.PI / 2; n.position.set(0.2, s * 0.26, -1.0); nohy.add(n);
      for (const u of [-0.45, 0, 0.45]) { const p = valec([0.2, s * 0.26, -1.16], [0.2 + Math.cos(u) * 0.26, s * 0.26 + Math.sin(u) * 0.2, -1.18], 0.04, nm, 0.03, 6); p.castShadow = false; nohy.add(p); }
      const p = valec([0.2, s * 0.26, -1.16], [0.02, s * 0.26, -1.18], 0.04, nm, 0.03, 6); p.castShadow = false; nohy.add(p);
    }
    g.scale.setScalar(25);
    return { g, telo, hl, kr, nohy };
  }
  // ==== PTÁCI 3D – KONEC ====
  // kam si sednou: [druh, místo (mm), natočení, dráha letu (body mimo střechu), zpoždění s]
  const SEDI = [
    ['konadra', [92, 212, 38], 0.5, [[700, 900, 520], [380, 560, 300], [170, 340, 110], [108, 262, 76]], 0.4],
    ['modrinka', [290, 130, 38], 1.25, [[900, 250, 700], [620, 200, 380], [430, 150, 120], [345, 135, 80]], 1.5],
    ['hyl', [430, 122, VZ(430) + 17], 1.9, [[1000, -200, 800], [760, -60, 700], [540, 60, 650]], 2.6],
    ['brhlik', [70, 118, 250], 1.35, [[-700, 600, 750], [-420, 400, 560], [-150, 220, 380], [10, 140, 300]], 3.6],
  ];
  const LET = 2.8;
  const ptaci = SEDI.map(([d, p, h, cesta, t0]) => {
    const b = ptak(d); STROM.add(b.g);
    const cil = new Vector3(...p); cil.z += 25 * 1.18;
    const draha = new CatmullRomCurve3([...cesta.map((c) => new Vector3(...c)), cil], false, 'centripetal');
    return { ...b, draha, h, t0, f: Math.random() * 6 };
  });
  let stromT = 0;
  function stromFrame(now) {
    const t = (now - stromT) / 1000;
    for (const b of ptaci) {
      const k = clamp01((t - b.t0) / LET), e = 1 - Math.pow(1 - k, 2.2);
      const pos = b.draha.getPointAt(e), tg = b.draha.getTangentAt(Math.min(e, 0.999));
      b.g.position.copy(pos);
      b.g.visible = t > b.t0 - 0.05;
      const letí = k < 1;
      if (letí) {
        b.g.rotation.set(0, -Math.asin(Math.max(-1, Math.min(1, tg.z))) * 0.5 * (1 - k * k), Math.atan2(tg.y, tg.x));
        const m = Math.sin(t * 26 + b.f) * 0.95;
        b.kr[0].rotation.x = -m; b.kr[1].rotation.x = m; b.nohy.visible = k > 0.85;
        b.telo.rotation.y = -0.15; b.hl.rotation.set(0, 0, 0);
      } else {
        const s = t - b.t0 - LET;
        b.g.rotation.y = 0; b.g.rotation.z += (b.h - b.g.rotation.z) * 0.15;
        b.kr[0].rotation.x = b.kr[1].rotation.x = 0; b.nohy.visible = true; b.telo.rotation.y = 0;
        const zob = Math.pow(Math.max(0, Math.sin(s * 2.1 + b.f)), 6);   // zobání a rozhlížení
        b.hl.rotation.set(0, zob * 0.7, Math.sin(s * 0.9 + b.f) * 0.35 * (1 - zob));
        b.telo.position.z = Math.abs(Math.sin(s * 3 + b.f)) * 0.04;
        if (Math.sin(s * 0.7 + b.f) > 0.985) { const m = Math.sin(s * 40) * 0.6; b.kr[0].rotation.x = -m; b.kr[1].rotation.x = m; }   // občas zamává
      }
    }
    return true;
  }

  // popisky dílů
  const tagBox = document.createElement('div'); tagBox.className = 'm3d-tags'; tagBox.hidden = true; el.appendChild(tagBox);
  const tags = data.tags.map(([t, p, g]) => {
    const o = new Object3D(); o.position.set(...p); grp(g).content.add(o);
    const s = document.createElement('span'); s.textContent = t; tagBox.appendChild(s);
    return { o, s, g, vis: 1 };
  });

  // ovládání
  const FIT = 880, TARGET = new Vector3(0, 105, 0), TARGET_EX = new Vector3(0, 190, 0), TARGET_LID = new Vector3(0, 150, 0), DIR = new Vector3(-0.42, 0.36, 0.83).normalize();
  // vzdálenost kamery tak, aby krmítko vyplnilo rámeček na šířku i na výšku
  const home = () => DIR.clone().multiplyScalar(FIT / Math.min(1, camera.aspect || 1)).add(TARGET);
  const controls = new OrbitControls(camera, canvas);
  controls.target.copy(TARGET);
  controls.enableDamping = true; controls.dampingFactor = 0.08;
  controls.minDistance = 260; controls.maxDistance = 4200;
  controls.maxPolarAngle = Math.PI * 0.62;
  controls.autoRotate = true; controls.autoRotateSpeed = -0.9;
  controls.screenSpacePanning = true;
  camera.position.copy(home());
  controls.update();

  const ui = el.querySelector('.m3d-ui');
  const tip = el.querySelector('.m3d-tip');
  const cap = el.querySelector('.m3d-co');
  let touched = false;
  controls.addEventListener('start', () => { controls.autoRotate = false; if (!touched) { touched = true; tip && tip.classList.add('pryc'); } kick(); });

  // stav: víko (0–1), rozložení (0–1); cíle animují
  const st = { lid: 0, ex: 0, lidT: 0, exT: 0 };
  const btn = (n) => el.querySelector(`[data-a="${n}"]`);
  function sync() {
    const b1 = btn('vika'), b2 = btn('rozloz'), b3 = btn('pismena');
    if (b1) { const n = st.lidT ? 'Zavřít víko' : 'Otevřít víko'; b1.setAttribute('aria-label', n); b1.title = n; b1.querySelector('span').textContent = st.lidT ? 'Zavřít' : 'Víko'; b1.setAttribute('aria-pressed', !!st.lidT); }
    if (b2) { const n = st.exT ? 'Složit' : 'Rozložit'; b2.setAttribute('aria-label', n); b2.title = n; b2.querySelector('span').textContent = n; b2.setAttribute('aria-pressed', !!st.exT); }
    if (b3) b3.setAttribute('aria-pressed', !tagBox.hidden);
  }
  el.addEventListener('click', (ev) => {
    const a = ev.target.closest('[data-a]')?.dataset.a; if (!a) return;
    if (a === 'meric') { controls.autoRotate = false; tip && tip.classList.add('pryc'); setMeric(!B.meric); return; }
    if (a === 'stavba') { prepniStavbu(); return; }
    if (a === 'vika') {   // otevřené víko je vyšší: kamera trochu couvne
      st.lidT = st.lidT ? 0 : 1; if (st.lidT) st.exT = 0;
      const tt = st.lidT ? TARGET_LID : TARGET, d = home().sub(TARGET).length() * (st.lidT ? 1.2 : 1);
      flyTo(camera.position.clone().sub(controls.target).normalize().multiplyScalar(d).add(tt), tt);
    }
    if (a === 'rozloz') {   // rozložené díly zaberou víc místa: kamera couvne a zvedne se
      st.exT = st.exT ? 0 : 1; if (st.exT) st.lidT = 0;
      const tt = st.exT ? TARGET_EX : TARGET, d = home().sub(TARGET).length() * (st.exT ? 1.8 : 1);
      const dir = camera.position.clone().sub(controls.target).normalize();
      flyTo(dir.multiplyScalar(d).add(tt), tt);
    }
    if (a === 'pismena') tagBox.hidden = !tagBox.hidden;
    if (a === 'vruty') setXray(!xray);
    if (a === 'domu') { resetPokusy(); st.lidT = 0; st.exT = 0; flyTo(home(), TARGET); }
    if ((a === 'vika' || a === 'rozloz') && B.s != null) { const l = st.lidT, x = st.exT; resetPokusy(); st.lidT = l; st.exT = x; }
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
  canvas.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; });
  canvas.addEventListener('pointerup', (e) => {
    if (!down || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 6 || performance.now() - down.t > 500) return;
    const r = canvas.getBoundingClientRect();
    pt.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(pt, camera);
    const hit = ray.intersectObjects(pickable.filter((o) => o.visible && worldVisible(o)), false)[0];
    if (!hit || !cap) return;
    const d = hit.object.userData.part;
    if (B.meric) { zmer(hit); return; }
    cap.textContent = data.names[d] || d; cap.hidden = false;
    clearTimeout(capT); capT = setTimeout(() => { cap.hidden = true; }, 3200);
    if (lit) lit.forEach((m) => m.emissive.setHex(0));
    lit = parts[d] || []; lit.forEach((m) => { m.emissive.setHex(0xffd65a); m.emissiveIntensity = 0.42; });
    clearTimeout(hiT); hiT = setTimeout(() => { lit.forEach((m) => m.emissive.setHex(0)); lit = null; kick(); }, 1400);
    kick();
  });
  function worldVisible(o) { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; }

  // ================= POKUSY: stavba po etapách, měření, ukázání z Pomocníka =================
  const NE = 99;
  const B = { s: null, meric: false, ghost: null };   // stav pokusů: etapa stavby, měření, potlačené díly
  const exG = {};
  let hl = null;   // zvýraznění {mats, t0, dur, steady}
  const WOOD = new Color(data.mats.wood.c);
  const appear = (o) => { const [p, m] = o.userData.st || [0, 0]; return p < NE ? p : m; };
  const gone = (o) => { const x = o.userData.st; return x && x.length > 2 ? x[2] : NE; };
  const paintSt = (o) => { const x = o.userData.st; return x && x.length > 3 ? x[3] : -1; };
  function grpTarget(g) {
    const sc = data.screws[g];
    const m = sc ? sc.st : (data.grp_st[g] || [0, 0])[1];
    return B.s >= m ? 0 : 1;
  }
  // viditelnost dílů podle etapy a rentgenu
  function applyVis() {
    for (const o of allObjs) {
      const u = o.userData;
      if (B.s == null) { o.visible = u.isX ? xray && (!B.ghost || B.ghost.has(o)) && (gone(o) >= NE || u.part === 'dira4') : u.hideX ? !xray : gone(o) >= NE; continue; }
      const a = B.s >= appear(o), base = a && B.s < gone(o), cur = u.st && u.st[1] === B.s;
      if (u.isX) {
        if (xray) o.visible = a;
        else if (data.screws[u.g]) o.visible = a && (cur || u.part === 'vrut35');   // vrut 3,5 × 30 nemá zvlášť hlavičku
        else o.visible = base && /^(dira4|dira8|odtok)$/.test(u.part);            // vyvrtané díry jsou vidět i bez rentgenu
      } else if (u.hideX) o.visible = base && !xray && !cur;
      else o.visible = base;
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
      if (B.ghost && !B.ghost.has(o)) f *= m.isLineBasicMaterial ? 0.3 : 0.14;
      m.userData.f = f;
      if (u.g === 'H') continue;   // kolík řídí smyčka (vytahování)
      if (m.isLineBasicMaterial) { m.opacity = m.userData.op0 * f; continue; }
      const tr = m.userData.tr0 || f < 0.999;
      if (tr !== m.transparent) m.needsUpdate = true;
      m.transparent = tr; m.opacity = (m.userData.op0 ?? 1) * f; m.depthWrite = (m.userData.dw0 ?? true) && f > 0.999;
      // stavba: dřevo, které ještě není natřené
      if (m.userData.c0 && ['green', 'yellow', 'red'].includes(m.userData.mat)) m.color.copy(B.s != null && B.s < paintSt(o) ? WOOD : m.userData.c0);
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
    const i = k >= 1 ? 0.3 : 0.18 + 0.32 * (0.5 + 0.5 * Math.sin(k * Math.PI * 6 - Math.PI / 2));
    hl.mats.forEach((m) => { if (m.emissive) { m.emissive.setHex(0xffc23a); m.emissiveIntensity = i; } });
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
  new MutationObserver(() => { if (!el.classList.contains('full') && B.s != null) prepniStavbu(); }).observe(el, { attributes: true, attributeFilter: ['class'] });
  function prepniStavbu() {
    controls.autoRotate = false; tip && tip.classList.add('pryc');
    const was = B.s != null;
    st.lidT = 0; st.exT = 0;
    resetPokusy();
    if (was) { flyTo(home(), TARGET); sync(); kick(); return; }
    if (!el.classList.contains('full')) el.querySelector('.naplno')?.click();   // panel by malé okno zakryl
    setStage(0);
  }
  function syncPok() {
    const sb = el.querySelector('[data-a="stavba"]'); if (sb) sb.setAttribute('aria-pressed', B.s != null);
    const mb = el.querySelector('[data-a="meric"]'); if (mb) mb.setAttribute('aria-pressed', B.meric);
  }
  function resetPokusy() {
    const had = B.s != null || B.ghost;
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
    if (prev == null) { if (xray) setXray(false); for (const g in G) exG[g] = grpTarget(g); }
    applyVis(); restyle();
    // zvýraznit, co v této etapě přibylo nebo se změnilo
    const zmena = (o) => { const x = o.userData.st || []; return x[0] === s || x[1] === s || x[3] === s; };
    const ubyl = new Set(allObjs.filter((o) => gone(o) === s && o.userData.g !== 'T').map((o) => o.userData.g + '|' + o.userData.part));
    const nove = allObjs.filter((o) => o.visible && o.material && o.material.emissive && (zmena(o) || ubyl.has(o.userData.g + '|' + o.userData.part))).map((o) => o.material);
    pulse(nove, false, 2400);
    const E = data.etapy[s], col = data.barvy_faze[E.faze];
    panel.hidden = false;
    if (!panel.firstChild) {   // panel se staví jen jednou – posuvník pak jde táhnout plynule přes všechny kroky
      panel.innerHTML = `<div class="m3d-st"><button type="button" data-s="-1" aria-label="Předchozí">‹</button><input type="range" min="0" max="${data.etapy.length - 1}" step="1" value="0" aria-label="Krok stavby"><button type="button" data-s="1" aria-label="Další">›</button></div><div class="m3d-st-t"></div>`;
      panel.querySelector('input').addEventListener('input', (e) => { if (+e.target.value !== B.s) setStage(+e.target.value); });
      panel.querySelectorAll('[data-s]').forEach((b) => { b.onclick = () => setStage(B.s + +b.dataset.s); });
    }
    const inp = panel.querySelector('input'); if (+inp.value !== s) inp.value = s;
    panel.querySelector('.m3d-st-t').innerHTML = `<b style="background:${col}">${E.faze} · ${E.nazev}</b> <span>${E.kroky.includes('–') ? 'kroky' : 'krok'} ${E.kroky}</span><br>${E.text}`;
    const naStrome = s === data.etapy.length - 1;
    if (naStrome && !STROM.visible) stromT = performance.now();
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
  // stavba: obraz se posune nad panel s posuvníkem (jinak by panel zakryl spodek)
  function viewOffset() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (B.s == null || panel.hidden || !w || !h) { camera.clearViewOffset(); return 1; }
    const ph = Math.max(0, Math.min(h * 0.5, h - panel.offsetTop));
    camera.setViewOffset(w, h, 0, ph / 2, w, h);
    return (h - ph) / h;
  }
  // kamera: vejde se všechno, co je v etapě vidět (díly už na svém místě)
  let fitPrev = null;
  function fitStage(force) {
    const saved = Object.entries(G).map(([g, o]) => [o, o.outer.position.clone(), o.outer.quaternion.clone()]);
    for (const [g, o] of Object.entries(G)) {
      const sc = data.screws[g], e = grpTarget(g);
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
    const k = viewOffset();   // část výšky nad panelem
    const vf = Math.atan(Math.tan(MathUtils.degToRad(camera.fov) / 2) * k), hf = Math.atan(Math.tan(MathUtils.degToRad(camera.fov) / 2) * camera.aspect);
    let d = Math.max(r / Math.sin(Math.min(vf, hf)) * 0.8, 520);
    const dir = camera.position.clone().sub(controls.target).normalize();
    if (dir.y < 0.42) { dir.y = 0.42; dir.normalize(); }
    // doladit podle rohů krabice: vše uvnitř obrazu nad panelem s malým okrajem
    const cam = camera.clone(), rohy = [];
    for (let i = 0; i < 8; i++) rohy.push(new Vector3(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y, i & 4 ? box.max.z : box.min.z));
    for (let it = 0; it < 4; it++) {
      cam.position.copy(dir).multiplyScalar(d).add(c); cam.lookAt(c); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
      let m = 0;
      for (const p of rohy) { const q = p.clone().project(cam); m = Math.max(m, Math.abs(q.x) / 0.9, Math.abs(q.y - (1 - k)) / (k * 0.9)); }
      d *= 0.35 + 0.65 * m;
    }
    d = Math.max(d, 520);
    flyTo(dir.multiplyScalar(d).add(c), c);
  }
  function worldVisibleCheck(o) { let v = false; o.traverse((c) => { if ((c.isMesh || c.isLineSegments) && c.visible) v = true; }); return v; }

  function cilObjs(c) {
    const ps = new Set(c.parts || []), ss = new Set(c.sets || []);
    return allObjs.filter((o) => {
      const u = o.userData, sc = data.screws[u.g];
      if (sc) return ss.has(sc.set);
      return ps.has(u.part);
    }).concat(ps.has('seed') ? S.children : []);
  }

  // ---- ukázání z Pomocníka: [[3d:cíl:stav…]] ----
  let focus = null;
  function ukaz(cil, stavy = []) {
    const c = data.cile[cil]; if (!c) return false;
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
    focus = { objs, zespodu: stavy.includes('zespodu') || (c.sets || []).some((x) => x.startsWith('vruty-dno')) };
    controls.autoRotate = false; tip && tip.classList.add('pryc');
    if (cap) { cap.textContent = c.t; cap.hidden = false; clearTimeout(capT); capT = setTimeout(() => { cap.hidden = true; }, 4000); }
    sync(); kick();
    return true;
  }
  // ukázka při první návštěvě: víko se otevře a zavře, nápověda i otáčení zůstanou
  function ukazka() {
    if (B.s != null || touched) return false;
    const krok = (on) => { st.lidT = on; const tt = on ? TARGET_LID : TARGET, d = home().sub(TARGET).length() * (on ? 1.2 : 1); flyTo(camera.position.clone().sub(controls.target).normalize().multiplyScalar(d).add(tt), tt); sync(); kick(); };
    krok(1); setTimeout(() => { if (!touched && B.s == null) krok(0); }, 2600);
    return true;
  }
  el.m3d = { ukaz, ukazka, cile: data.cile, dbg: { camera, controls, root, kick: () => kick(), fly: (to, tt) => flyTo(new Vector3(...to), new Vector3(...tt)) } };
  let focusObjs = [];
  function focus_male(celek) {
    // kusy blízko u sebe (kroužek očka + jeho závit) spojit do jedné skupiny
    const kusy = [];
    for (const o of focusObjs) {
      if (!o.isMesh || o.isInstancedMesh) continue;
      const bx = new Box3().setFromObject(o); if (bx.isEmpty() || bx.getSize(new Vector3()).length() > 120) continue;   // jen malé kusy
      const k = kusy.find((x) => x.distanceToPoint(bx.getCenter(new Vector3())) < 40);
      if (k) k.union(bx); else kusy.push(bx);
    }
    if (kusy.length < 2 || kusy.length > 3) return null;
    const max = Math.max(...kusy.map((b) => b.getSize(new Vector3()).length()));
    if (max > 150 || celek.getSize(new Vector3()).length() < max * 2.5) return null;
    const cam = camera.position;
    return kusy.reduce((a, b) => (b.getCenter(new Vector3()).distanceTo(cam) < a.getCenter(new Vector3()).distanceTo(cam) ? b : a));
  }
  function focusFrame() {
    if (!focus || Math.abs(st.ex - st.exT) > 1e-3 || Math.abs(st.lid - st.lidT) > 1e-3) return;
    root.updateMatrixWorld(true);
    focusObjs = focus.objs;
    let box = new Box3();
    focus.objs.forEach((o) => box.expandByObject(o));
    const zesp = focus.zespodu; focus = null;
    if (box.isEmpty()) return;
    // malé samostatné díly daleko od sebe (2 očka na koncích střechy, 2 panty): přiblížit na ten blíž ke kameře
    const male = focus_male(box);
    if (male) box = male;
    const c = box.getCenter(new Vector3()), r = Math.max(45, box.getSize(new Vector3()).length() / 2);
    const fov = MathUtils.degToRad(camera.fov) / 2, d = Math.max(home().sub(TARGET).length() * (male || r < 120 ? 0.58 : 0.8), (r / Math.sin(fov)) * 1.6 / Math.min(1, camera.aspect));
    let dir = DIR.clone();
    if (zesp) { controls.maxPolarAngle = Math.PI * 0.92; dir.y = 0; dir.normalize().multiplyScalar(0.72); dir.y = -0.7; dir.normalize(); }
    else if (dir.y < 0.25) { dir.y = 0.35; dir.normalize(); }
    flyTo(dir.multiplyScalar(d).add(c), c);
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
    const rozm = data.rozmery[d] ? ` (${data.rozmery[d]})` : '';
    const name = data.names[d] || d;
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
  const w1 = new Vector3(), w2 = new Vector3();
  function placeMeasure() {
    if (!mSeg) return;
    mSeg.obj.localToWorld(w1.copy(mSeg.a)); mSeg.obj.localToWorld(w2.copy(mSeg.b));
    const P = mGeo.attributes.position; P.setXYZ(0, w1.x, w1.y, w1.z); P.setXYZ(1, w2.x, w2.y, w2.z); P.needsUpdate = true;
    mDots[0].position.copy(w1); mDots[1].position.copy(w2);
    const m = w1.clone().lerp(w2, 0.5).project(camera);
    mLab.style.transform = `translate(${(m.x * 0.5 + 0.5) * canvas.clientWidth}px, ${(-m.y * 0.5 + 0.5) * canvas.clientHeight}px) translate(-50%, -130%)`;
  }

  function pokusFrame(now) {
    focusFrame();
    return hlFrame(now);
  }

  // velikost
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    const fit0 = FIT / Math.min(1, camera.aspect || 1);
    camera.aspect = w / h;
    viewOffset();
    camera.updateProjectionMatrix();
    // nový poměr stran (třeba celá obrazovka): kamera se oddálí/přiblíží tak, aby krmítko vypadalo stejně
    const k = (FIT / Math.min(1, camera.aspect)) / fit0;
    if (Math.abs(k - 1) > 0.01) {
      camera.position.sub(controls.target).multiplyScalar(k).add(controls.target);
      if (fly) fly.to.sub(fly.tt).multiplyScalar(k).add(fly.tt);
    }
    kick();
  }
  new ResizeObserver(resize).observe(el);

  // smyčka – běží jen když je prohlížeč vidět a něco se hýbe
  let visible = true, idle = 0;
  const v3 = new Vector3();
  function kick() { idle = 0; if (visible && !document.hidden) renderer.setAnimationLoop(frame); }
  let last = performance.now(), frameN = 0;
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
      const x = sc ? sc.w.map((c) => c * sc.pull) : data.explode[g] || [0, 0, 0];   // vrut se při rozložení vysune ze své díry
      let e = ex;
      if (B.s != null) {   // stavba: každá skupina se složí v etapě, kdy se montuje
        const tg = grpTarget(g), cur = exG[g] ?? tg, d = tg - cur;
        exG[g] = Math.abs(d) < 1e-3 ? tg : cur + Math.sign(d) * Math.min(Math.abs(d), dt * (sc ? 1.1 : 0.8));
        if (exG[g] !== tg) moving = true;
        e = ease(exG[g]);
        if (poseStavba(g, o, e)) continue;
        if (!sc) e = 0;   // bez místa na stole se díl objeví rovnou na svém místě
      }
      o.outer.position.set(x[0] * e, x[1] * e, x[2] * e);
      if (sc) o.outer.visible = !(B.s == null && !xray && ex > 0.01);   // rozložené bez Vrutů: vruty schovat (bez rentgenu by visely ve vzduchu)
    }
    if (pokusFrame(now)) moving = true;
    if (STROM.visible && stromFrame(now)) moving = true;
    if (xray) vodítka(ex);
    G.H.outer.position.add(v3.set(...data.pin.dir).multiplyScalar(lift));
    G.H.outer.visible = pinA > 0.01;
    pinMats.forEach((m) => { const f = m.userData.f ?? 1; m.opacity = (m.isLineBasicMaterial ? 0.5 : 1) * pinA * f; const tr = pinA * f < 0.999; if (tr !== m.transparent) { m.transparent = tr; m.needsUpdate = true; } m.depthWrite = pinA * f > 0.5; });
    S.visible = B.s != null ? B.s >= data.etapy.length - 2 : st.ex < 0.03 && !xray && !B.ghost;
    if (controls.update()) moving = true;
    renderer.render(scene, camera);
    if (!tagBox.hidden) placeTags(frameN % 6 === 0);
    if (B.meric || hl) placeMeasure();
    if (!moving && ++idle > 30 && !lit && !hl) renderer.setAnimationLoop(null);
  }
  const w3 = new Vector3();
  function placeTags(occl) {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    for (const t of tags) {
      t.o.getWorldPosition(w3);
      const dist = w3.distanceTo(camera.position);
      if (occl) {
        ray.set(camera.position, w3.clone().sub(camera.position).normalize());
        const hit = ray.intersectObjects(pickable.filter((o) => worldVisible(o) && !(o.material && o.material.transparent)), false)[0];
        t.vis = hit && hit.distance < dist - 10 ? 0.28 : 1;
      }
      w3.project(camera);
      const ts = data.tag_st[t.g], hide = (t.g === 'H' && !G.H.outer.visible) || (B.s != null && ts && B.s < (ts[0] < 99 ? ts[0] : ts[1]));
      t.s.style.transform = `translate(${(w3.x * 0.5 + 0.5) * w}px, ${(-w3.y * 0.5 + 0.5) * h}px) translate(-50%, -50%)`;
      t.s.style.opacity = hide ? 0 : t.vis;
    }
  }

  new IntersectionObserver((en) => { visible = en[0].isIntersecting; if (visible) kick(); else renderer.setAnimationLoop(null); }).observe(el);
  document.addEventListener('visibilitychange', () => { if (document.hidden) renderer.setAnimationLoop(null); else kick(); });
  applyVis(); restyle();   // hned po načtení: tělesa jen pro Průběh stavby schovat
  resize();
  kick();
  requestAnimationFrame(() => el.classList.add('hotovo'));
}

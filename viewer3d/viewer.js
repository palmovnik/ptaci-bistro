// 3D prohlížeč hotového krmítka pro Pomocníka. Geometrie: pomocnik/3d/krmitko.json (tools/model3d.py z model.py).
// Build: cd viewer3d && npm install && npm run build  →  pomocnik/3d/viewer.js
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Object3D, Mesh, LineSegments, InstancedMesh,
  BufferGeometry, Float32BufferAttribute, SphereGeometry, BoxGeometry, TorusGeometry, PlaneGeometry,
  MeshStandardMaterial, LineBasicMaterial, ShadowMaterial, HemisphereLight, DirectionalLight,
  Matrix4, Vector3, LineDashedMaterial, Vector2, Quaternion, Euler, Color, Raycaster, PCFSoftShadowMap, DoubleSide, MathUtils,
  Box3, CylinderGeometry, TextureLoader, SRGBColorSpace, MeshBasicMaterial, CatmullRomCurve3, TubeGeometry,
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

export async function start(el, url, opts = {}) {   // opts.ptaci: {druh: adresa obrázku} (samostatné HTML)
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
    Object.assign(t.userData, { g: 'O', st: [99, 9] }); allObjs.push(t); meshes.push(t);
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
  controls.minDistance = 260; controls.maxDistance = 2600;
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
  const btn = (n) => ui && ui.querySelector(`[data-a="${n}"]`);
  function sync() {
    const b1 = btn('vika'), b2 = btn('rozloz'), b3 = btn('pismena');
    if (b1) { b1.textContent = st.lidT ? 'Zavřít víko' : 'Otevřít víko'; b1.setAttribute('aria-pressed', !!st.lidT); }
    if (b2) { b2.textContent = st.exT ? 'Složit' : 'Rozložit'; b2.setAttribute('aria-pressed', !!st.exT); }
    if (b3) b3.setAttribute('aria-pressed', !tagBox.hidden);
  }
  if (ui) ui.addEventListener('click', (ev) => {
    const a = ev.target.closest('button')?.dataset.a; if (!a) return;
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
    if ((a === 'vika' || a === 'rozloz') && (B.s != null || B.bag || B.strom)) { const l = st.lidT, x = st.exT; resetPokusy(true); st.lidT = l; st.exT = x; }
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

  // ================= POKUSY: stavba po etapách, sáčky, pověšení s ptáky, měření, ukázání z Pomocníka =================
  const NE = 99;
  const B = { s: null, bag: 0, strom: false, meric: false, ghost: null };   // stav pokusů
  const exG = {};
  let hl = null;   // zvýraznění {mats, t0, dur, steady}
  const WOOD = new Color(data.mats.wood.c);
  const appear = (o) => { const [p, m] = o.userData.st || [0, 0]; return p < NE ? p : m; };
  function grpTarget(g) {
    const sc = data.screws[g];
    const m = sc ? sc.st : (data.grp_st[g] || [0, 0])[1];
    return B.s >= m ? 0 : 1;
  }
  // viditelnost dílů podle etapy a rentgenu
  function applyVis() {
    for (const o of allObjs) {
      const u = o.userData;
      if (B.s == null) { o.visible = u.isX ? xray && (!B.ghost || B.ghost.has(o)) : u.hideX ? !xray : true; continue; }
      const base = B.s >= appear(o), cur = u.st && u.st[1] === B.s;
      if (u.isX) o.visible = base && (xray || (!!data.screws[u.g] && cur));
      else if (u.hideX) o.visible = base && !xray && !cur;
      else o.visible = base;
    }
  }
  // průhlednost: rentgen, čekající díly (stavba), potlačené díly (sáčky, ukázání)
  function restyle() {
    B.ghostG = B.ghost ? new Set([...B.ghost].map((o) => o.userData.g)) : null;
    for (const o of allObjs) {
      const u = o.userData, m = o.material;
      let f = 1;
      const isShell = shell.includes(m);
      if (xray && isShell) f *= m.isLineBasicMaterial ? 0.44 : 0.3;
      if (B.s != null && B.s >= 3 && u.st && u.st[1] > B.s) f *= 0.4;
      if (B.ghost && !B.ghost.has(o)) f *= m.isLineBasicMaterial ? 0.3 : 0.14;
      m.userData.f = f;
      if (u.g === 'H') continue;   // kolík řídí smyčka (vytahování)
      if (m.isLineBasicMaterial) { m.opacity = m.userData.op0 * f; continue; }
      const tr = m.userData.tr0 || f < 0.999;
      if (tr !== m.transparent) m.needsUpdate = true;
      m.transparent = tr; m.opacity = (m.userData.op0 ?? 1) * f; m.depthWrite = (m.userData.dw0 ?? true) && f > 0.999;
      // fáze 1–2: dřevo ještě není natřené
      if (m.userData.c0 && ['green', 'yellow', 'red'].includes(m.userData.mat)) m.color.copy(B.s != null && B.s < 2 ? WOOD : m.userData.c0);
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
  const pok = document.createElement('div'); pok.className = 'm3d-pok';
  const panel = document.createElement('div'); panel.className = 'm3d-panel'; panel.hidden = true;
  if (exp) {
    pok.innerHTML = '<button type="button" data-p="stavba">Stavba</button><button type="button" data-p="sacky">Sáčky</button><button type="button" data-p="strom">Na strom</button><button type="button" data-p="meric">Měřit</button>';
    el.append(pok, panel);
    el.classList.add('pokusy');
    pok.addEventListener('click', (ev) => {
      const p = ev.target.closest('button')?.dataset.p; if (!p) return;
      controls.autoRotate = false; tip && tip.classList.add('pryc');
      if (p === 'meric') { setMeric(!B.meric); return; }
      const was = p === 'stavba' ? B.s != null : p === 'sacky' ? !!B.bag || panel.dataset.m === 'sacky' : B.strom;
      resetPokusy(true);
      if (was) { flyTo(home(), TARGET); return; }
      if ((p === 'stavba' || p === 'sacky') && !el.classList.contains('full')) el.querySelector('.naplno')?.click();   // panel by malé okno zakryl
      if (p === 'stavba') setStage(0);
      if (p === 'sacky') showBagPanel();
      if (p === 'strom') setStrom(true);
    });
  }
  function syncPok() {
    pok.querySelectorAll('button').forEach((b) => {
      const p = b.dataset.p;
      b.setAttribute('aria-pressed', p === 'stavba' ? B.s != null : p === 'sacky' ? panel.dataset.m === 'sacky' : p === 'strom' ? B.strom : B.meric);
    });
  }
  function resetPokusy(keepCam) {
    const had = B.s != null || B.bag || B.ghost;
    B.s = null; B.bag = 0; B.ghost = null; panel.hidden = true; panel.dataset.m = '';
    for (const k in exG) delete exG[k];
    if (B.strom) setStrom(false, true);
    setMeric(false);
    pulse([]);
    controls.maxPolarAngle = Math.PI * 0.62;
    if (had) { if (xray) setXray(false); applyVis(); restyle(); }
    syncPok();
    if (!keepCam) return;
  }

  // ---- 1 + 9: stavba po etapách (díly se skládají v pořadí návodu) ----
  function setStage(s) {
    s = Math.max(0, Math.min(data.etapy.length - 1, s));
    const prev = B.s; B.s = s; st.lidT = 0; st.exT = 0; st.ex = 0;
    if (prev == null) for (const g in G) exG[g] = grpTarget(g);
    applyVis(); restyle();
    const nove = allObjs.filter((o) => o.visible && o.userData.st && (o.userData.st[1] === s || o.userData.st[0] === s) && o.material && o.material.emissive).map((o) => o.material);
    pulse(nove, false, 2400);
    const E = data.etapy[s], col = data.barvy_faze[E.faze];
    panel.dataset.m = 'stavba'; panel.hidden = false;
    panel.innerHTML = `<div class="m3d-st"><button type="button" data-s="-1" aria-label="Předchozí">‹</button><input type="range" min="0" max="${data.etapy.length - 1}" step="1" value="${s}" aria-label="Etapa stavby"><button type="button" data-s="1" aria-label="Další">›</button></div>
      <div class="m3d-st-t"><b style="background:${col}">${E.faze} · ${E.nazev}</b> <span>kroky ${E.kroky}</span><br>${E.text}</div>`;
    panel.querySelector('input').oninput = (e) => setStage(+e.target.value);
    panel.querySelectorAll('[data-s]').forEach((b) => { b.onclick = () => setStage(B.s + +b.dataset.s); });
    const rozl = Object.keys(G).some((g) => grpTarget(g) === 1 && G[g].outer.children.some((c) => worldVisibleCheck(c)));
    const tt = rozl ? TARGET_EX : TARGET, d = home().sub(TARGET).length() * (rozl ? 1.8 : 1.3);
    if (prev == null || (prev !== null && rozlPrev !== rozl)) flyTo(camera.position.clone().sub(controls.target).normalize().multiplyScalar(d).add(tt), tt);
    rozlPrev = rozl;
    syncPok(); sync(); kick();
  }
  let rozlPrev = null;
  function worldVisibleCheck(o) { let v = false; o.traverse((c) => { if ((c.isMesh || c.isLineSegments) && c.visible) v = true; }); return v; }

  // ---- 3: co je ve kterém sáčku ----
  function showBagPanel() {
    panel.dataset.m = 'sacky'; panel.hidden = false;
    panel.innerHTML = '<div class="m3d-bags">' + Object.keys(data.sacky).map((n) => `<button type="button" data-b="${n}" style="--c:${data.barvy_faze[n]}">${n}</button>`).join('') + '</div><div class="m3d-st-t">Ťukni na číslo sáčku.</div>';
    panel.querySelectorAll('[data-b]').forEach((b) => { b.onclick = () => setBag(+b.dataset.b); });
    syncPok();
  }
  function setBag(n) {
    const sk = data.sacky[n]; if (!sk) return;
    if (B.strom && n !== 7) setStrom(false, true);
    B.bag = n;
    panel.querySelectorAll('[data-b]').forEach((b) => b.setAttribute('aria-pressed', +b.dataset.b === n));
    panel.querySelector('.m3d-st-t').innerHTML = `<b style="background:${data.barvy_faze[n]}">Sáček ${n} · ${data.etapy[data.faze_etapa[n]].nazev}</b><br>${sk.text}`;
    if (n === 7) { B.ghost = null; if (xray) setXray(false); applyVis(); restyle(); setStrom(true, false, true); pulse(strom ? strom.mats : [], false, 3000); return; }
    const objs = cilObjs(sk);
    if (sk.sets && !xray) setXray(true); else if (!sk.sets && xray) setXray(false);
    st.lidT = 0; st.exT = 1;
    B.ghost = new Set(objs); applyVis(); restyle();
    pulse(objs.map((o) => o.material).filter((m) => m.emissive), true);
    const tt = TARGET_EX, d = home().sub(TARGET).length() * 1.8;
    flyTo(camera.position.clone().sub(controls.target).normalize().multiplyScalar(d).add(tt), tt);
    sync(); kick();
  }
  function cilObjs(c) {
    const ps = new Set(c.parts || []), ss = new Set(c.sets || []);
    return allObjs.filter((o) => {
      const u = o.userData, sc = data.screws[u.g];
      if (sc) return ss.has(sc.set);
      return ps.has(u.part);
    }).concat(ps.has('seed') ? S.children : []);
  }

  // ---- 2: ukázání z Pomocníka: [[3d:cíl:stav…]] ----
  let focus = null;
  function ukaz(cil, stavy = []) {
    const c = data.cile[cil]; if (!c) return false;
    resetPokusy(true);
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
  el.m3d = { ukaz, cile: data.cile };
  function focusFrame() {
    if (!focus || Math.abs(st.ex - st.exT) > 1e-3 || Math.abs(st.lid - st.lidT) > 1e-3) return;
    root.updateMatrixWorld(true);
    const box = new Box3();
    focus.objs.forEach((o) => box.expandByObject(o));
    const zesp = focus.zespodu; focus = null;
    if (box.isEmpty()) return;
    const c = box.getCenter(new Vector3()), r = Math.max(60, box.getSize(new Vector3()).length() / 2);
    const fov = MathUtils.degToRad(camera.fov) / 2, d = Math.max(home().sub(TARGET).length() * 0.8, (r / Math.sin(fov)) * 1.6 / Math.min(1, camera.aspect));
    let dir = DIR.clone();
    if (zesp) { controls.maxPolarAngle = Math.PI * 0.92; dir.y = 0; dir.normalize().multiplyScalar(0.72); dir.y = -0.7; dir.normalize(); }
    else if (dir.y < 0.25) { dir.y = 0.35; dir.normalize(); }
    flyTo(dir.multiplyScalar(d).add(c), c);
  }

  // ---- 4: pověšené krmítko se šňůrami a ptáky ----
  let strom = null;
  const M0 = root.matrix.clone();
  const hang = { k: 0, kt: 0, t: 0 };
  const knot = new Vector3(...data.hang.knot);
  function buildStrom() {
    const H = data.hang;
    const mats = [];
    const bark = new MeshStandardMaterial({ color: 0x7a5534, roughness: 0.95 }); mats.push(bark);
    const branch = new Group(); branch.matrixAutoUpdate = false; scene.add(branch);
    const br = new Mesh(new CylinderGeometry(15, 19, 1100, 16), bark);
    br.rotation.z = Math.PI / 2; br.position.set(knot.x - 60, knot.y, knot.z + 15); br.castShadow = true; branch.add(br);
    const tw = new Mesh(new CylinderGeometry(5, 9, 320, 10), bark);
    tw.position.set(knot.x + 240, knot.y + 60, knot.z + 95); tw.rotation.set(0.5, 0, -0.9); tw.castShadow = true; branch.add(tw);
    const leafM = new MeshStandardMaterial({ color: 0x5d8a3c, roughness: 0.8, side: DoubleSide });
    for (let i = 0; i < 9; i++) {
      const lf = new Mesh(new SphereGeometry(1, 8, 6), leafM);
      lf.scale.set(26, 5, 12); lf.position.set(knot.x - 480 + i * 115 + rnd() * 40, knot.y + (rnd() - 0.5) * 60, knot.z + 30 + rnd() * 25);
      lf.rotation.set(rnd(), rnd() * 3, rnd()); lf.castShadow = true; branch.add(lf);
    }
    // šňůry z oček k uzlu na větvi
    const twine = new MeshStandardMaterial({ color: 0xe8dcc0, roughness: 0.9 }); mats.push(twine);
    const strings = new Group(); root.add(strings);
    for (const e of H.eyes) {
      const a = new Vector3(...e), mid = a.clone().lerp(knot, 0.5);
      const t = new Mesh(new TubeGeometry(new CatmullRomCurve3([a, mid, knot.clone()]), 8, 1.1, 6), twine);
      t.castShadow = true; t.userData.part = 'snura'; strings.add(t); pickable.push(t);
    }
    parts.snura = [twine];
    // ptáci (kresby; plocha se natáčí ke kameře, zobák míří ke krmítku)
    const tl = new TextureLoader();
    const birds = [];
    const geo = new PlaneGeometry(1, 1); geo.translate(0, 0.5, 0);
    const druhy = [...new Set(data.ptaci.map((p) => p[0]))];
    const tex = {};
    for (const d of druhy) {
      tex[d] = tl.load((opts.ptaci && opts.ptaci[d]) || new URL('ptaci/' + d + '.webp', new URL(url, location.href)).href, (t) => { t.userData.ok = true; kick(); });
      tex[d].colorSpace = SRGBColorSpace;
    }
    const BIRD_N = 3;
    for (let i = 0; i < BIRD_N; i++) {
      const m = new MeshBasicMaterial({ transparent: true, alphaTest: 0.4, side: DoubleSide });
      const b = new Mesh(geo, m); b.rotation.order = 'YXZ'; b.visible = false; scene.add(b);
      birds.push({ mesh: b, phase: 'away', t: -i * 2.2 - 0.6, spot: -1, sp: null, peck: 0, hop: 0, next: 0 });
    }
    return { branch, strings, birds, tex, mats };
  }
  function setStrom(on, quiet, fromBag) {
    if (on && !strom) strom = buildStrom();
    if (!strom) return;
    B.strom = on; hang.kt = on ? 1 : 0;
    if (on) { st.lidT = 0; st.exT = 0; if (B.s != null && !fromBag) { B.s = null; applyVis(); restyle(); } }
    strom.branch.visible = on; strom.strings.visible = on;
    if (!on) strom.birds.forEach((b) => { b.mesh.visible = false; b.phase = 'away'; b.t = -0.5; });
    if (!quiet) {
      const lift = data.hang.lift, tt = new Vector3(0, lift * hang.kt + (on ? 260 : 105), 0);
      const d = home().sub(TARGET).length() * (on ? 1.55 : 1);
      flyTo(camera.position.clone().sub(controls.target).normalize().multiplyScalar(d).add(tt), tt);
    }
    syncPok(); sync(); kick();
  }
  const mT = new Matrix4(), mR = new Matrix4(), mK = new Matrix4(), mKi = new Matrix4();
  const bp = new Vector3(), cp = new Vector3(), cc = new Vector3();
  function stromFrame(now, dt) {
    if (!strom) return false;
    const d = hang.kt - hang.k;
    if (Math.abs(d) > 1e-3) hang.k += Math.sign(d) * Math.min(Math.abs(d), dt * 0.9); else hang.k = hang.kt;
    if (hang.k === 0 && !B.strom) { root.matrix.copy(M0); root.matrixWorldNeedsUpdate = true; return Math.abs(d) > 1e-3; }
    hang.t += dt;
    const k = ease(hang.k), lift = data.hang.lift * k;
    const th = 0.03 * Math.sin(hang.t * 1.25) * k + 0.012 * Math.sin(hang.t * 0.53) * k;
    mT.makeTranslation(0, lift, 0);
    mK.makeTranslation(knot.x, knot.y, knot.z); mKi.makeTranslation(-knot.x, -knot.y, -knot.z); mR.makeRotationX(th);
    root.matrix.copy(mT).multiply(M0).multiply(mK).multiply(mR).multiply(mKi); root.matrixWorldNeedsUpdate = true;
    strom.branch.matrix.copy(mT).multiply(M0); strom.branch.matrixWorldNeedsUpdate = true;
    // ptáci
    root.updateMatrixWorld(true);
    root.localToWorld(cc.set(150, 110, 40));
    const used = new Set(strom.birds.map((b) => b.spot));
    for (const b of strom.birds) {
      b.t += dt;
      const m = b.mesh;
      if (b.phase === 'away') {
        m.visible = false;
        if (b.t < 0 || hang.k < 0.98 || !B.strom) continue;
        const free = data.ptaci.map((_, i) => i).filter((i) => !used.has(i));
        if (!free.length) continue;
        b.spot = free[Math.floor(rnd() * free.length)]; used.add(b.spot);
        b.sp = data.ptaci[b.spot]; b.phase = 'in'; b.t = 0; b.eat = 4 + rnd() * 4; b.next = 0.5 + rnd() * 0.5;
        b.from = new Vector3((rnd() - 0.5) * 900, 380 + rnd() * 200, (rnd() < 0.5 ? -1 : 1) * (250 + rnd() * 250));
        const tx = strom.tex[b.sp[0]];
        m.material.map = tx; m.material.needsUpdate = true;
        const img = tx.image, asp = img && img.width ? img.width / img.height : 1.2;
        b.w = b.sp[1]; b.h = b.w / asp;
      }
      if (b.phase === 'in' && b.t > 1.1) { b.phase = 'eat'; b.t = 0; }
      if (b.phase === 'eat' && b.t > b.eat) { b.phase = 'out'; b.t = 0; b.from = new Vector3((rnd() - 0.5) * 900, 420 + rnd() * 200, (rnd() < 0.5 ? -1 : 1) * (300 + rnd() * 250)); }
      if (b.phase === 'out' && b.t > 0.9) { b.phase = 'away'; b.t = -(1 + rnd() * 2.5); b.spot = -1; m.visible = false; continue; }
      if (!strom.tex[b.sp[0]].userData.ok) { m.visible = false; continue; }
      root.localToWorld(bp.set(...b.sp[2]));
      let roll = 0, hop = 0;
      if (b.phase === 'in' || b.phase === 'out') {
        const u = b.phase === 'in' ? ease(clamp01(b.t / 1.1)) : 1 - ease(clamp01(b.t / 0.9));
        const off = b.from.clone().multiplyScalar(1 - u);
        bp.add(off); bp.y += Math.sin(u * Math.PI) * 60;
        hop = 0; roll = (1 - u) * -0.25;
      } else {
        b.next -= dt;
        if (b.next <= 0) { b.peck = 0.32; b.next = 0.5 + rnd() * 1.1; if (rnd() < 0.15) b.hop = 0.3; }
        if (b.peck > 0) { b.peck -= dt; roll = Math.sin(clamp01(1 - b.peck / 0.32) * Math.PI) * 0.55; }
        if (b.hop > 0) { b.hop -= dt; hop = Math.sin(clamp01(1 - b.hop / 0.3) * Math.PI) * 14; }
      }
      m.visible = true;
      m.position.copy(bp); m.position.y += hop;
      // zobák (vlevo na kresbě) ke krmítku: podle polohy na obrazovce
      cp.copy(bp).project(camera); const c2 = cc.clone().project(camera);
      const mir = cp.x < c2.x;   // pták vlevo od středu → otočit, ať kouká doprava
      m.rotation.y = Math.atan2(camera.position.x - bp.x, camera.position.z - bp.z);
      m.rotation.x = 0;
      m.rotation.z = mir ? -roll : roll;
      m.scale.set(mir ? -b.w : b.w, b.h, 1);
    }
    return true;
  }

  // ---- 6: měření hrany ťuknutím ----
  const mGeo = new BufferGeometry(); mGeo.setAttribute('position', new Float32BufferAttribute(new Float32Array(6), 3));
  const mLine = new LineSegments(mGeo, new LineBasicMaterial({ color: 0xd62828, depthTest: false, transparent: true }));
  mLine.renderOrder = 9; mLine.visible = false; mLine.frustumCulled = false; scene.add(mLine);
  const mDots = [0, 1].map(() => { const d = new Mesh(new SphereGeometry(2.4, 10, 8), new MeshBasicMaterial({ color: 0xd62828, depthTest: false })); d.renderOrder = 9; d.visible = false; scene.add(d); return d; });
  const mLab = document.createElement('span'); mLab.className = 'm3d-mm'; mLab.hidden = true; el.appendChild(mLab);
  let mSeg = null;   // {obj, a, b} v lokálních souřadnicích čar
  const KULATE = new Set(['G', 'H', 'ocko', 'seed', 'vrut', 'vrut3', 'vrut35', 'dira2', 'dira4', 'dira8', 'odtok', 'dirka', 'snura']);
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

  function pokusFrame(now, dt) {
    let mv = false;
    if (hlFrame(now)) mv = true;
    if (stromFrame(now, dt)) mv = true;
    focusFrame();
    if (mSeg) mv = mv || false;
    return mv;
  }

  // velikost
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    const fit0 = FIT / Math.min(1, camera.aspect || 1);
    camera.aspect = w / h;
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
      }
      o.outer.position.set(x[0] * e, x[1] * e, x[2] * e);
    }
    if (pokusFrame(now, dt)) moving = true;
    if (xray) vodítka(ex);
    G.H.outer.position.add(v3.set(...data.pin.dir).multiplyScalar(lift));
    G.H.outer.visible = pinA > 0.01;
    pinMats.forEach((m) => { const f = m.userData.f ?? 1; m.opacity = (m.isLineBasicMaterial ? 0.5 : 1) * pinA * f; const tr = pinA * f < 0.999; if (tr !== m.transparent) { m.transparent = tr; m.needsUpdate = true; } m.depthWrite = pinA * f > 0.5; });
    S.visible = B.s != null ? B.s >= 10 : st.ex < 0.03 && !xray && !B.bag && !B.ghost;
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
  resize();
  kick();
  requestAnimationFrame(() => el.classList.add('hotovo'));
}

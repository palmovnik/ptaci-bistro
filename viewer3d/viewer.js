// 3D prohlížeč hotového krmítka pro Pomocníka. Geometrie: pomocnik/3d/krmitko.json (tools/model3d.py z model.py).
// Build: cd viewer3d && npm install && npm run build  →  pomocnik/3d/viewer.js
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Object3D, Mesh, LineSegments, InstancedMesh,
  BufferGeometry, Float32BufferAttribute, SphereGeometry, BoxGeometry, TorusGeometry, PlaneGeometry,
  MeshStandardMaterial, LineBasicMaterial, ShadowMaterial, HemisphereLight, DirectionalLight,
  Matrix4, Vector3, LineDashedMaterial, Vector2, Quaternion, Euler, Color, Raycaster, PCFSoftShadowMap, DoubleSide, MathUtils,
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
  for (const s of data.solids) triangulate(s, bucket, s.g + '|' + s.d + '|' + (s.x || 0));

  const pickable = [], parts = {}, pinMats = [], xrayObjs = [], shell = [], plainObjs = [];
  for (const [k, b] of Object.entries(buckets)) {
    const [g, d, xs, mat] = k.split('|'); const isX = xs === '1', hideX = xs === '2';
    const geo = new BufferGeometry();
    geo.setAttribute('position', new Float32BufferAttribute(b.p, 3));
    let obj;
    if (mat === 'edges') {
      const lm = new LineBasicMaterial({ color: INK, transparent: true, opacity: d === 'P' ? 0.35 : 0.5 });
      obj = new LineSegments(geo, lm);
      if (g === 'H') pinMats.push(lm);
      else if (!isX) shell.push(lm);
    } else {
      geo.setAttribute('normal', new Float32BufferAttribute(b.n, 3));
      const m = material(mat, data.mats[mat]);
      obj = new Mesh(geo, m);
      obj.castShadow = mat !== 'plexi'; obj.receiveShadow = mat !== 'plexi';
      obj.userData.part = d;
      if (mat !== 'plexi' || true) pickable.push(obj);
      (parts[d] || (parts[d] = [])).push(m);
      if (g === 'H') { m.transparent = true; pinMats.push(m); }
      else if (!isX && mat !== 'plexi' && mat !== 'metal' && mat !== 'dark') shell.push(m);
    }
    if (isX) { obj.visible = false; obj.renderOrder = 2; xrayObjs.push(obj); }
    if (hideX) plainObjs.push(obj);
    grp(g).content.add(obj);
  }

  // očka: kroužek ve svislé rovině x–z
  for (const e of data.eyes) {
    const m = material('metal', data.mats.metal);
    const t = new Mesh(new TorusGeometry(e.R, e.w, 10, 32), m);
    t.position.set(...e.c); t.rotation.x = Math.PI / 2; t.castShadow = true;
    t.userData.part = 'ocko'; pickable.push(t); parts.ocko.push(m);
    grp('E').content.add(t);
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
    if (a === 'domu') { st.lidT = 0; st.exT = 0; flyTo(home(), TARGET); }
    controls.autoRotate = false; if (!touched) { touched = true; tip && tip.classList.add('pryc'); }
    sync(); kick();
  });
  sync();
  let fly = null, xray = false;
  // čárkované čáry: od špičky vysunutého vrutu do díry, kam patří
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
    vk.forEach(([a, b], i) => { a.getWorldPosition(pa); b.getWorldPosition(pb); P.setXYZ(2 * i, pa.x, pa.y, pa.z); P.setXYZ(2 * i + 1, pb.x, pb.y, pb.z); });
    P.needsUpdate = true; vod.computeLineDistances(); vod.material.opacity = 0.9 * ex;
  }
  // rentgen: dřevo zprůhlední, ukážou se vruty a díry
  function setXray(on) {
    xray = on;
    xrayObjs.forEach((o) => { o.visible = on; });
    if (!on) vod.visible = false;
    plainObjs.forEach((o) => { o.visible = !on; });
    shell.forEach((m) => {
      if (m.isLineBasicMaterial) { m.opacity = on ? 0.22 : 0.5; return; }
      m.transparent = on; m.opacity = on ? 0.3 : 1; m.depthWrite = !on; m.needsUpdate = true;
    });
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
    cap.textContent = data.names[d] || d; cap.hidden = false;
    clearTimeout(capT); capT = setTimeout(() => { cap.hidden = true; }, 3200);
    if (lit) lit.forEach((m) => m.emissive.setHex(0));
    lit = parts[d] || []; lit.forEach((m) => { m.emissive.setHex(0xffd65a); m.emissiveIntensity = 0.42; });
    clearTimeout(hiT); hiT = setTimeout(() => { lit.forEach((m) => m.emissive.setHex(0)); lit = null; kick(); }, 1400);
    kick();
  });
  function worldVisible(o) { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; }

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
      o.outer.position.set(x[0] * ex, x[1] * ex, x[2] * ex);
    }
    if (xray) vodítka(ex);
    G.H.outer.position.add(v3.set(...data.pin.dir).multiplyScalar(lift));
    G.H.outer.visible = pinA > 0.01;
    pinMats.forEach((m) => { m.opacity = m.isLineBasicMaterial ? 0.5 * pinA : pinA; m.transparent = pinA < 0.999; m.depthWrite = pinA > 0.5; });
    S.visible = st.ex < 0.03 && !xray;
    if (controls.update()) moving = true;
    renderer.render(scene, camera);
    if (!tagBox.hidden) placeTags(frameN % 6 === 0);
    if (!moving && ++idle > 30 && !lit) renderer.setAnimationLoop(null);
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
      const hide = t.g === 'H' && !G.H.outer.visible;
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

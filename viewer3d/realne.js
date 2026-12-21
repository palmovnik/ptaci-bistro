// POKUS: realistický vzhled filmu stavby (stránka /pokus-realne/). Film (film.js) zůstává stejný –
// tenhle modul jen vymění vzhled: zaoblené hrany dílů, PBR materiály s texturou smrkové spárovky a krycí
// barvy, fotostudio (plynulé pozadí, měkký stín), osvětlení prostředím (IBL) a tone mapping.
// Kvůli plynulosti na telefonu bez postprocessingu; rozlišení se samo přizpůsobí výkonu.
// Textury dřeva, kůry a sněhu jsou skutečné fotky z Poly Haven (CC0), ve složce tex/ vedle stránky.
import {
  CanvasTexture, RepeatWrapping, SRGBColorSpace, NoColorSpace, Color, Fog, PMREMGenerator,
  NeutralToneMapping, PCFShadowMap, Float32BufferAttribute, Vector3,
  MeshStandardMaterial, TextureLoader, DataTexture, DataUtils, RGBAFormat, HalfFloatType, EquirectangularReflectionMapping,
  LinearSRGBColorSpace, LinearFilter, Shape, ExtrudeGeometry, Matrix4, BufferGeometry,
} from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

// ---------- šum (periodický, aby textury navazovaly) ----------
function hash(x, y, s) { let h = (x * 374761393 + y * 668265263 + s * 2147483647) | 0; h = (h ^ (h >>> 13)) * 1274126177 | 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967295; }

// ---------- UV z polohy: plochy desky dostanou vlákna podél nejdelší osy dílu ----------
function uvBox(geo, V, sid) {
  const p = geo.attributes.position, n = geo.attributes.normal; if (!p || !n) return;
  const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
  for (const v of V) for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], v[k]); mx[k] = Math.max(mx[k], v[k]); }
  const ext = [mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]];
  const g = ext.indexOf(Math.max(...ext));
  const ou = hash(sid, 1, 9) * 400, ov = hash(sid, 2, 9) * 400;
  const uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    const P = [p.getX(i), p.getY(i), p.getZ(i)], N = [Math.abs(n.getX(i)), Math.abs(n.getY(i)), Math.abs(n.getZ(i))];
    const d = N.indexOf(Math.max(...N)), os = [0, 1, 2].filter((k) => k !== d);
    let u, v;
    if (os.includes(g)) { u = P[g]; v = P[os.find((k) => k !== g)]; }
    else { u = P[os[0]] * 0.25; v = P[os[1]]; }   // čelo: zhuštěné letokruhy
    uv[i * 2] = v + ov; uv[i * 2 + 1] = u + ou;
  }
  geo.setAttribute('uv', new Float32BufferAttribute(uv, 2));
}

// ---------- zaoblené hrany: hranol z modelu → ExtrudeGeometry se zkosením (stejné vnější rozměry) ----------
// díl = hranol: stěna f[0] a f[1] jsou podstavy, f[1] = f[0] posunutá o w. Jen konvexní podstavy.
function zaobli(s, R) {
  const V = []; for (let i = 0; i < s.v.length; i += 3) V.push(new Vector3(s.v[i], s.v[i + 1], s.v[i + 2]));
  if (s.f.length < 3) return null;
  const f0 = s.f[0], f1 = s.f[1];
  if (f0.length !== f1.length || f0.length < 3 || s.f.length !== f0.length + 2) return null;
  const c = (f) => f.reduce((a, i) => a.add(V[i]), new Vector3()).multiplyScalar(1 / f.length);
  const w = c(f1).sub(c(f0));
  for (const i of f1) if (!f0.some((j) => V[j].clone().add(w).distanceToSquared(V[i]) < 1e-4)) return null;
  const T = w.length(); if (T < 2) return null;
  const n = w.clone().normalize(), o = c(f0);
  const u = V[f0[1]].clone().sub(V[f0[0]]); u.sub(n.clone().multiplyScalar(u.dot(n))).normalize();
  const v = n.clone().cross(u);
  let P = f0.map((i) => { const d = V[i].clone().sub(o); return [d.dot(u), d.dot(v)]; });
  let A = 0; P.forEach((p, i) => { const q = P[(i + 1) % P.length]; A += p[0] * q[1] - q[0] * p[1]; });
  if (A < 0) P = P.reverse();
  const N = P.length;
  for (let i = 0; i < N; i++) {   // konvexní?
    const a = P[i], b = P[(i + 1) % N], d = P[(i + 2) % N];
    if ((b[0] - a[0]) * (d[1] - b[1]) - (b[1] - a[1]) * (d[0] - b[0]) < -1e-6) return null;
  }
  let minE = 1e9; for (let i = 0; i < N; i++) { const a = P[i], b = P[(i + 1) % N]; minE = Math.min(minE, Math.hypot(b[0] - a[0], b[1] - a[1])); }
  const b = Math.min(R, T * 0.22, minE * 0.3); if (b < 0.25) return null;
  // podstava zmenšená o b (posun hran dovnitř, průsečíky sousedních)
  const L = P.map((p, i) => { const q = P[(i + 1) % N], dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy); const nx = -dy / l, ny = dx / l; return { p: [p[0] + nx * b, p[1] + ny * b], d: [dx, dy] }; });
  const Q = [];
  for (let i = 0; i < N; i++) {
    const l1 = L[(i + N - 1) % N], l2 = L[i], den = l1.d[0] * l2.d[1] - l1.d[1] * l2.d[0];
    if (Math.abs(den) < 1e-9) { Q.push(l2.p); continue; }
    const t = ((l2.p[0] - l1.p[0]) * l2.d[1] - (l2.p[1] - l1.p[1]) * l2.d[0]) / den;
    Q.push([l1.p[0] + l1.d[0] * t, l1.p[1] + l1.d[1] * t]);
  }
  const sh = new Shape(); Q.forEach((q, i) => (i ? sh.lineTo(q[0], q[1]) : sh.moveTo(q[0], q[1])));
  const seg = N > 12 ? 2 : 3;
  let g = new ExtrudeGeometry(sh, { depth: T - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: seg, curveSegments: 1 });
  g.translate(0, 0, b);
  g.applyMatrix4(new Matrix4().makeBasis(u, v, n).setPosition(o));
  g.deleteAttribute('uv'); g.clearGroups();
  g = hladke(g.index ? g.toNonIndexed() : g, N > 12 ? 40 : 35);
  // UV ve vlastní soustavě dílu (díl může být v modelu natočený): vlákna podél delší strany podstavy
  let mn = [1e9, 1e9], mx = [-1e9, -1e9]; P.forEach((p) => { for (let k = 0; k < 2; k++) { mn[k] = Math.min(mn[k], p[k]); mx[k] = Math.max(mx[k], p[k]); } });
  const gU = mx[0] - mn[0] >= mx[1] - mn[1] ? u : v, gV = gU === u ? v : u;
  const pos = g.attributes.position, nor = g.attributes.normal, uv = new Float32Array(pos.count * 2), q = new Vector3(), nn = new Vector3();
  const ou = hash(s.v.length, 1, 9) * 400, ov = hash(Math.round(o.x), 2, 9) * 400;
  for (let i = 0; i < pos.count; i++) {
    q.fromBufferAttribute(pos, i).sub(o); nn.fromBufferAttribute(nor, i);
    const a = q.dot(gU), bb = q.dot(gV), z = q.dot(n), na = Math.abs(nn.dot(gU)), nb = Math.abs(nn.dot(gV)), nz = Math.abs(nn.dot(n));
    let U, W;
    if (nz >= na && nz >= nb) { U = a; W = bb; }          // plocha desky
    else if (nb >= na) { U = a; W = z * 1.0 + 137; }        // bok podél vláken
    else { U = bb * 0.12; W = z + 251; }                    // čelo
    uv[2 * i] = W + ov; uv[2 * i + 1] = U + ou;   // textura má vlákna svisle (osa v)
  }
  g.setAttribute('uv', new Float32BufferAttribute(uv, 2));
  return g;
}
// normály: hladce přes zaoblení, ostře mezi stěnami; váha = plocha (velká stěna zůstane rovná)
function hladke(g, crease) {
  const p = g.attributes.position, nT = p.count / 3, cs = Math.cos(crease * Math.PI / 180);
  const fn = [], fa = [], key = (i) => `${Math.round(p.getX(i) * 100)},${Math.round(p.getY(i) * 100)},${Math.round(p.getZ(i) * 100)}`;
  const a = new Vector3(), b = new Vector3(), c = new Vector3(), map = new Map();
  for (let t = 0; t < nT; t++) {
    a.fromBufferAttribute(p, 3 * t); b.fromBufferAttribute(p, 3 * t + 1); c.fromBufferAttribute(p, 3 * t + 2);
    const nn = b.clone().sub(a).cross(c.clone().sub(a)); const ar = nn.length() / 2; fn.push(nn.normalize()); fa.push(ar);
    for (let k = 0; k < 3; k++) { const kk = key(3 * t + k); (map.get(kk) || map.set(kk, []).get(kk)).push(t); }
  }
  const out = new Float32Array(p.count * 3), s = new Vector3();
  for (let t = 0; t < nT; t++) for (let k = 0; k < 3; k++) {
    s.set(0, 0, 0);
    for (const t2 of map.get(key(3 * t + k))) if (fn[t2].dot(fn[t]) >= cs) s.addScaledVector(fn[t2], fa[t2] + 1e-6);
    s.normalize(); out.set([s.x, s.y, s.z], (3 * t + k) * 3);
  }
  g.setAttribute('normal', new Float32BufferAttribute(out, 3));
  return g;
}

export function realne({ data, renderer, scene, camera, hemi, sun, fill, ground, items, tools, STROM, WOOD, paintable, cil }) {
  // --- renderer: lineární světlo, AgX tone mapping, měkké stíny ---
  renderer.toneMapping = NeutralToneMapping; renderer.toneMappingExposure = 0.95;
  renderer.shadowMap.type = PCFShadowMap;
  // telefon/tablet: menší stínová mapa a nižší výchozí rozlišení (iPhone má devicePixelRatio 3)
  const DOTYK = matchMedia('(pointer: coarse)').matches;
  const SM = DOTYK ? 1024 : 2048;
  sun.shadow.mapSize.set(SM, SM); sun.shadow.radius = DOTYK ? 5 : 9; sun.shadow.blurSamples = DOTYK ? 6 : 12;
  sun.shadow.bias = -0.00025; sun.shadow.normalBias = 0.6;
  if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; }
  sun.color.set('#ffe9cc'); sun.intensity = 4.6; sun.position.set(-600, 1900, 650);
  fill.intensity = 0.2; hemi.intensity = 0.15; hemi.color.set('#f4f0ea'); hemi.groundColor.set('#b9b2a6');

  // --- osvětlení prostředím (studio / dílna) ---
  const pm = new PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;   // než se načte skutečné HDRI
  const ENV = { dilna: 0.45, venku: 0.55 };
  scene.environmentIntensity = ENV.dilna;
  // skutečné HDRI ateliéru s okny (Poly Haven photo_studio_loft_hall, CC0), zmenšené na 256 × 128:
  // PNG = vlevo mantisa RGB, vpravo exponent (R − 128) → lineární světlo
  {
    const img = new Image();
    img.onload = () => {
      const w = img.width / 2, h = img.height, cv = document.createElement('canvas'); cv.width = img.width; cv.height = h;
      const cx = cv.getContext('2d'); cx.drawImage(img, 0, 0); const px = cx.getImageData(0, 0, img.width, h).data;
      const d = new Uint16Array(w * h * 4);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const i = (y * img.width + x) * 4, f = Math.pow(2, px[(y * img.width + w + x) * 4] - 128) / 255, o = ((h - 1 - y) * w + x) * 4;
        d[o] = DataUtils.toHalfFloat(px[i] * f); d[o + 1] = DataUtils.toHalfFloat(px[i + 1] * f); d[o + 2] = DataUtils.toHalfFloat(px[i + 2] * f); d[o + 3] = DataUtils.toHalfFloat(1);
      }
      const t = new DataTexture(d, w, h, RGBAFormat, HalfFloatType); t.mapping = EquirectangularReflectionMapping;
      t.colorSpace = LinearSRGBColorSpace; t.magFilter = t.minFilter = LinearFilter; t.needsUpdate = true;
      const env = pm.fromEquirectangular(t).texture; t.dispose();
      scene.environment = env; ENV.dilna = 0.38; ENV.venku = 0.5; scene.environmentIntensity = STROM.visible ? ENV.venku : ENV.dilna;
      scene.environmentRotation.y = 2.2;   // okna šikmo zezadu zleva, jako slunce
    };
    img.src = new URL('./tex/studio.png', document.baseURI).href;
  }
  // fotostudio: plynulé pozadí bez horizontu, světlejší dole (jako papírový pozadový pás)
  const BG = new Color('#e4e0d9');
  {
    const cv = document.createElement('canvas'); cv.width = 4; cv.height = 256;
    const cx = cv.getContext('2d'), gr = cx.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, '#c9c4bc'); gr.addColorStop(0.6, '#e4e0d9'); gr.addColorStop(1, '#ece9e3');
    cx.fillStyle = gr; cx.fillRect(0, 0, 4, 256);
    const t = new CanvasTexture(cv); t.colorSpace = SRGBColorSpace; scene.background = t;
  }
  const BG_STUDIO = scene.background, BG_ZIMA = new Color('#e6ebf2');
  scene.fog = new Fog(BG, 3000, 8000);

  // --- textury ---
  // skutečné textury z Poly Haven (CC0): japanese_cedar_planks přebarvené na smrkovou spárovku, bark_brown_02, snow_02
  const TL = new TextureLoader(), BASE = new URL('./tex/', document.baseURI).href;
  const nacti = (f, srgb = true) => { const t = TL.load(BASE + f, (tt) => renderer.initTexture(tt));   /* nahrát do GPU hned, ne až při prvním zobrazení */ t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = 8; t.colorSpace = srgb ? SRGBColorSpace : NoColorSpace; return t; };
  const SMRK = { col: nacti('smrk.jpg'), nor: nacti('smrk_nor.jpg', false), rough: nacti('smrk_rough.jpg', false), mm: 560 };
  const BILA = new DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); BILA.needsUpdate = true; BILA.colorSpace = SRGBColorSpace;
  const KRYT = { col: BILA };   // krycí barva: plná barva, vlákna prosvítají jen reliéfem
  const SNIH = { col: nacti('snih.jpg'), mm: 1400 }, KURA = { col: nacti('kura.jpg'), nor: nacti('kura_nor.jpg', false) };
  const rep = (t, mm) => { t.repeat.set(1 / mm, 1 / mm); };   // UV jsou v mm
  [SMRK.col, SMRK.nor, SMRK.rough].forEach((t) => rep(t, SMRK.mm));

  // --- podklad: jen měkký stín na pozadí studia ---
  const stul = ground.material; stul.opacity = 0.24; stul.color = new Color('#3a2e22');
  const travaM = new MeshStandardMaterial({ map: SNIH.col, color: '#f4f7ff', roughness: 0.85, metalness: 0, envMapIntensity: 1.2 });
  SNIH.col.repeat.set(6000 / SNIH.mm, 6000 / SNIH.mm);
  // větev: kůra místo hladké hnědé, sníh na větvi drsný a lehce namodralý
  STROM.traverse((o) => {
    if (!o.isMesh || !o.material.isMeshStandardMaterial) return; const hx = o.material.color.getHexString();
    if (hx === '6e4b33') { Object.assign(o.material, { map: KURA.col, normalMap: KURA.nor, roughness: 0.95 }); o.material.color.set('#ffffff'); KURA.col.repeat.set(3, 2); KURA.nor.repeat.set(3, 2); o.material.needsUpdate = true; o.castShadow = o.receiveShadow = true; }
    if (hx === 'ffffff' && o.geometry.type === 'SphereGeometry') { Object.assign(o.material, { map: SNIH.col, roughness: 0.8 }); o.material.color.set('#f4f7ff'); o.material.needsUpdate = true; o.castShadow = true; }
  });
  ground.receiveShadow = true;

  // --- materiály dílů ---
  WOOD.set('#ffffff');   // barva dřeva je v textuře; nenatřený díl = bílý násobič
  const TMAVY = new Color('#2b1d12');
  const RAD = { A: 1.6, B: 1.4, C: 1.4, D: 1.6, E: 1.6, F: 1.6, G: 1.2, H: 1.2, hranolek: 1.4, odpad: 1.2, P: 0.6 };
  for (const it of items) {
    const u = it.userData, s = data.solids[u.idx];
    const meshe = it.children.filter((o) => o.isMesh);
    if (s && RAD[u.d] && !(s.s && s.s.length && u.d !== 'G' && u.d !== 'H')) {
      const g = zaobli(s, RAD[u.d]);
      if (g) {
        if (meshe.length === 1) { meshe[0].geometry.dispose(); meshe[0].geometry = g; }
        else if (meshe.length === 2 && s.fm) {
          // dno A: spodní podstava nenatřená → rozdělit trojúhelníky podle směru normály
          const fmK = Object.keys(s.fm).map(Number), Vv = u.V, f = s.f[fmK[0]];
          const nF = new Vector3(...Vv[f[1]]).sub(new Vector3(...Vv[f[0]])).cross(new Vector3(...Vv[f[2]]).sub(new Vector3(...Vv[f[0]]))).normalize();
          const cF = new Vector3(...Vv[f[0]]);
          const pos = g.attributes.position, nor = g.attributes.normal, uvA = g.attributes.uv, A1 = [], N1 = [], A2 = [], N2 = [], U1 = [], U2 = [], q = new Vector3(), m = new Vector3();
          for (let t = 0; t < pos.count / 3; t++) {
            m.set(0, 0, 0); for (let k = 0; k < 3; k++) m.add(q.fromBufferAttribute(pos, 3 * t + k)); m.multiplyScalar(1 / 3);
            const naF = Math.abs(m.clone().sub(cF).dot(nF)) < 0.05;
            for (let k = 0; k < 3; k++) { (naF ? A2 : A1).push(pos.getX(3 * t + k), pos.getY(3 * t + k), pos.getZ(3 * t + k)); (naF ? N2 : N1).push(nor.getX(3 * t + k), nor.getY(3 * t + k), nor.getZ(3 * t + k)); (naF ? U2 : U1).push(uvA.getX(3 * t + k), uvA.getY(3 * t + k)); }
          }
          const mk = (P, Nn, Uu) => { const gg = new BufferGeometry(); gg.setAttribute('position', new Float32BufferAttribute(P, 3)); gg.setAttribute('normal', new Float32BufferAttribute(Nn, 3)); gg.setAttribute('uv', new Float32BufferAttribute(Uu, 2)); return gg; };
          const druhy = meshe.find((o) => o.material.userData.mat === s.fm[fmK[0]]), prvni = meshe.find((o) => o !== druhy);
          if (druhy && prvni && A2.length) { prvni.geometry = mk(A1, N1, U1); druhy.geometry = mk(A2, N2, U2); }
        }
      }
    }
    // stín vrhají jen desky, lišty, výstupky a kulatina; drobnosti (vruty, díry, značky) ne → stínový průchod je o ~3/4 lehčí
    const velky = !!RAD[u.d] || u.d === 'kulatina';
    for (const o of it.children) {
      if (o.isMesh) { o.castShadow = velky && o.castShadow; if (!velky) o.receiveShadow = false; }
      if (o.isLineSegments) { o.material.visible = false; continue; }   // obrysové čáry = „hračka“
      if (!o.isMesh) continue;
      const m = o.material, k = m.userData.mat;
      if (['wood', 'wood2', 'green', 'yellow', 'red', 'cut'].includes(k)) {
        if (!o.geometry.attributes.uv) uvBox(o.geometry, u.V, u.idx || 0);
        m.map = SMRK.col; m.normalMap = SMRK.nor; m.normalScale.set(0.7, 0.7); m.roughnessMap = SMRK.rough; m.roughness = 1; m.envMapIntensity = 0.7;
        if (k === 'wood' || k === 'wood2') { m.color.set('#ffffff'); m.userData.c0 = m.color.clone(); }
        else if (k === 'cut') m.userData.c0 = new Color('#e9a08f');
        else { m.userData.c0 = m.userData.c0.clone().offsetHSL(0, 0.04, -0.02); m.userData.barva = true; }   // krycí barva: sytější, ne vybledlá
        m.needsUpdate = true;
      } else if (k === 'metal') { m.color.set('#cdd1d6'); m.metalness = 1; m.roughness = 0.3; m.userData.c0 = m.color.clone(); m.needsUpdate = true; }
      else if (k === 'plexi') { m.color.set('#eef6fb'); m.opacity = 0.14; m.userData.op0 = 0.14; m.roughness = 0.03; m.envMapIntensity = 2.2; m.needsUpdate = true; }
      else if (k === 'dark') { m.color.copy(TMAVY); m.roughness = 0.95; m.userData.c0 = m.color.clone(); }
    }
  }
  // nářadí: kov opravdu kovový, plasty s lehkým leskem
  for (const t of Object.values(tools)) t.traverse((o) => { if (o.isMesh) { o.receiveShadow = true; if (o.material.metalness > 0.3) { o.material.metalness = 1; o.material.roughness = Math.min(o.material.roughness, 0.3); } } });

  // natřené díly: krycí barva (jiná textura), nenatřené: smrk. Přepíná se podle barvy, kterou nastavuje film.
  const natrene = [];
  for (const it of items) for (const o of it.children) if (o.isMesh && o.material.userData.barva) natrene.push(o.material);
  function prepniTextury() {
    for (const m of natrene) {
      const jeBarva = !(m.color.r === 1 && m.color.g === 1 && m.color.b === 1);
      const map = jeBarva ? KRYT.col : SMRK.col;
      if (m.map !== map) { m.map = map; m.roughness = jeBarva ? 0.62 : 1; m.normalScale.setScalar(jeBarva ? 0.3 : 0.7); }   // stejné mapy = bez překompilování shaderu
    }
    // barva „přibývající“ za štětcem je kopie materiálu s ořezovou rovinou → krycí textura hned
    scene.traverse((o) => { const m = o.material; if (m && m.clippingPlanes && m.clippingPlanes.length && m.userData.barva && m.map !== KRYT.col) { m.map = KRYT.col; m.roughness = 0.62; m.normalScale.setScalar(0.3); } });
    const venku = STROM.visible;
    const gm = venku ? travaM : stul;
    if (ground.material !== gm) {
      ground.material = gm; ground.receiveShadow = true;
      // venku: zimní světlo (chladnější slunce, víc oblohy), v dílně teplé světlo od okna
      sun.color.set(venku ? '#f3f5ff' : '#ffe9cc'); sun.intensity = venku ? 3.6 : 4.6;
      scene.environmentIntensity = venku ? ENV.venku : ENV.dilna; hemi.color.set(venku ? '#dfe8ff' : '#f4f0ea');
      scene.fog.color.set(venku ? '#e6ebf2' : '#e4e0d9');
      scene.background = venku ? BG_ZIMA : BG_STUDIO; ground.scale.setScalar(venku ? 4 : 1);
      scene.fog.near = venku ? 2200 : 3000; scene.fog.far = venku ? 6500 : 8000;
    }
  }

  // --- vykreslení přímo (tone mapping v rendereru), rozlišení podle výkonu zařízení ---
  const MAXPR = Math.min(window.devicePixelRatio || 1, DOTYK ? 1.5 : 2);
  let pr = DOTYK ? Math.min(MAXPR, 1.25) : MAXPR, acc = 0, nfr = 0, cekej = 0;
  renderer.setPixelRatio(pr);
  // předkompilovat shadery všech dílů, nářadí i stromu hned na začátku → žádné zaškobrtnutí, když se poprvé objeví
  {
    const skryte = []; scene.traverse((o) => { if (!o.visible) { skryte.push(o); o.visible = true; } });
    try { renderer.compile(scene, camera); } catch (e) { /* jen optimalizace */ }
    for (const o of skryte) o.visible = false;
  }
  return {
    resize() {},
    render(dt) {
      prepniTextury();
      renderer.render(scene, camera);
      // průměr snímků za ~1 s: pomalé → nižší rozlišení, rychlé → zpět výš (krok 0,25, s klidem mezi změnami)
      if (dt > 0 && dt < 0.2) { acc += dt; nfr++; }
      if (acc > 0.5) {
        const ms = acc / nfr * 1000; acc = 0; nfr = 0;
        if (cekej > 0) cekej--;
        else if (ms > 22 && pr > 0.75) { pr = Math.max(0.75, pr - 0.25); renderer.setPixelRatio(pr); cekej = 1; }
        else if (ms < 13 && pr < MAXPR) { pr = Math.min(MAXPR, pr + 0.25); renderer.setPixelRatio(pr); cekej = 2; }
      }
    },
  };
}

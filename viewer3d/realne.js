// POKUS: realistický vzhled filmu stavby (stránka /pokus-realne/). Film (film.js) zůstává stejný –
// tenhle modul jen vymění vzhled: PBR materiály s texturou smrkové spárovky a krycí barvy, pracovní stůl
// z bukového masivu, osvětlení prostředím (IBL), měkké stíny, ambientní okluze (GTAO), hloubka ostrosti
// a filmový tone mapping. Textury se generují v prohlížeči (žádné stahování, nic cizího).
import {
  CanvasTexture, RepeatWrapping, SRGBColorSpace, NoColorSpace, Color, Fog, PMREMGenerator, LinearMipmapLinearFilter,
  NeutralToneMapping, PCFShadowMap, HalfFloatType, WebGLRenderTarget, Vector2, Float32BufferAttribute, Vector3,
  MeshStandardMaterial,
} from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/examples/jsm/postprocessing/GTAOPass.js';
import { BokehPass } from 'three/examples/jsm/postprocessing/BokehPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';

// ---------- šum (periodický, aby textury navazovaly) ----------
function hash(x, y, s) { let h = (x * 374761393 + y * 668265263 + s * 2147483647) | 0; h = (h ^ (h >>> 13)) * 1274126177 | 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967295; }
function noise(x, y, px, py, s = 0) {   // hodnotový šum s periodou px × py mřížkových buněk
  const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi;
  const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const m = (a, p) => ((a % p) + p) % p;
  const a = hash(m(xi, px), m(yi, py), s), b = hash(m(xi + 1, px), m(yi, py), s);
  const c = hash(m(xi, px), m(yi + 1, py), s), d = hash(m(xi + 1, px), m(yi + 1, py), s);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
const fbm = (x, y, px, py, s, o = 4) => { let t = 0, a = 0.5, f = 1; for (let i = 0; i < o; i++) { t += a * noise(x * f, y * f, px * f, py * f, s + i * 17); a *= 0.5; f *= 2; } return t; };
const sstep = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// ---------- dřevo: lamely spárovky, letokruhy, póry, sem tam suk ----------
// osa u (x obrázku) = podél vláken. Vrací barvu (sRGB), výšku (bump) a drsnost.
function drevo({ W = 1024, H = 1024, mm = 500, lamely = 12, sv, tm, kontrast = 1, suky = 3, sid = 1, warp = 1 }) {
  const col = new Uint8ClampedArray(W * H * 4), bump = new Uint8ClampedArray(W * H * 4);
  const pxmm = W / mm, lamH = H / lamely;
  const L = [];
  for (let i = 0; i < lamely; i++) L.push({ ton: 0.86 + hash(i, 3, sid) * 0.2, hue: hash(i, 5, sid) - 0.5, rozteč: (2.2 + hash(i, 7, sid) * 3.2) * pxmm, faze: hash(i, 9, sid) * 50, vlna: 4 + hash(i, 11, sid) * 10 });
  const K = []; for (let k = 0; k < suky; k++) K.push({ x: hash(k, 21, sid) * W, y: hash(k, 23, sid) * H, r: (3 + hash(k, 25, sid) * 6) * pxmm });
  for (let y = 0; y < H; y++) {
    const li = Math.min(lamely - 1, Math.floor(y / lamH)), l = L[li], ly = y - li * lamH;
    for (let x = 0; x < W; x++) {
      const nx = x / W, ny = y / H;
      // průběh letokruhu: pomalé zvlnění + šum, kolem suků se vlákna ohýbají
      let w = ly + l.faze + (Math.sin(nx * Math.PI * 2 * 2 + l.faze) * l.vlna + (fbm(nx * 6, ny * 6, 6, 6, sid + li) - 0.5) * 26) * warp;
      let knot = 0;
      for (const k of K) {
        let dx = x - k.x, dy = y - k.y; dx -= Math.round(dx / W) * W; dy -= Math.round(dy / H) * H;
        const d = Math.hypot(dx / 2.2, dy);
        if (d < k.r * 5) w += (dy >= 0 ? 1 : -1) * k.r * 2.4 * Math.exp(-d / (k.r * 1.6));
        if (d < k.r * 1.25) knot = Math.max(knot, 1 - sstep(k.r * 0.7, k.r * 1.25, d));
      }
      const f = (w / l.rozteč) % 1, fr = f < 0 ? f + 1 : f;
      const late = Math.pow(sstep(0.62, 0.9, fr) * (1 - sstep(0.93, 1, fr)), 0.9) * kontrast;   // letní dřevo: tmavší úzký pruh
      const pory = (noise(x / 24, y / 1.3, W / 24, H / 1.3, sid + 40) - 0.5) * 0.09;   // jemné rýhy podél vláken
      const skvr = (fbm(nx * 3, ny * 3, 3, 3, sid + 80) - 0.5) * 0.12;
      const sp = ly < 1.2 || ly > lamH - 1.2 ? 0.86 : 1;   // lepená spára mezi lamelami
      let r = sv[0] + (tm[0] - sv[0]) * late, g = sv[1] + (tm[1] - sv[1]) * late, b = sv[2] + (tm[2] - sv[2]) * late;
      const k2 = l.ton * (1 + pory + skvr) * sp;
      r *= k2 * (1 + l.hue * 0.05); g *= k2; b *= k2 * (1 - l.hue * 0.08);
      if (knot) { const kd = 0.42 + 0.25 * Math.sin(knot * 30); r = r * (1 - knot) + r * kd * knot; g = g * (1 - knot) + g * (kd - 0.05) * knot; b = b * (1 - knot) + b * (kd - 0.1) * knot; }
      const i = (y * W + x) * 4;
      col[i] = r; col[i + 1] = g; col[i + 2] = b; col[i + 3] = 255;
      const h = 150 + late * 50 * kontrast + pory * 300 - knot * 30;
      bump[i] = bump[i + 1] = bump[i + 2] = h; bump[i + 3] = 255;
    }
  }
  return { col: tex(col, W, H, true), bump: tex(bump, W, H, false), mm };
}
// krycí barva: skoro hladká, jen tahy štětce a lehce prosvítající vlákna
function barva({ W = 512, H = 512, sid = 3 }) {
  const col = new Uint8ClampedArray(W * H * 4), bump = new Uint8ClampedArray(W * H * 4);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const nx = x / W, ny = y / H;
    const tah = (noise(nx * 4, ny * 90, 4, 90, sid) - 0.5) * 0.07 + (noise(nx * 12, ny * 260, 12, 260, sid + 5) - 0.5) * 0.04;
    const vl = (noise(nx * 8, ny * 40, 8, 40, sid + 9) - 0.5) * 0.05;
    const v = 238 * (1 + tah * 0.6 + vl * 0.5 + (fbm(nx * 5, ny * 5, 5, 5, sid + 20) - 0.5) * 0.05);
    const i = (y * W + x) * 4; col[i] = col[i + 1] = col[i + 2] = v; col[i + 3] = 255;
    bump[i] = bump[i + 1] = bump[i + 2] = 128 + tah * 900 + vl * 500; bump[i + 3] = 255;
  }
  return { col: tex(col, W, H, true), bump: tex(bump, W, H, false), mm: 250 };
}
// sníh pod stromem (poslední etapa – na větvi taky leží sníh)
function snih({ W = 512, H = 512, sid = 5 }) {
  const col = new Uint8ClampedArray(W * H * 4), bump = new Uint8ClampedArray(W * H * 4);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const nx = x / W, ny = y / H, n = fbm(nx * 6, ny * 6, 6, 6, sid, 5), s = noise(nx * 160, ny * 160, 160, 160, sid + 3);
    const i = (y * W + x) * 4, v = 214 + n * 34 + s * 8;
    col[i] = v - 12; col[i + 1] = v - 4; col[i + 2] = Math.min(255, v + 8); col[i + 3] = 255;
    bump[i] = bump[i + 1] = bump[i + 2] = n * 200 + s * 50; bump[i + 3] = 255;
  }
  return { col: tex(col, W, H, true), bump: tex(bump, W, H, false), mm: 700 };
}
// kůra: tmavá, s podélnými rýhami
function kura({ W = 256, H = 512, sid = 8 }) {
  const col = new Uint8ClampedArray(W * H * 4), bump = new Uint8ClampedArray(W * H * 4);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const nx = x / W, ny = y / H;
    const ry = fbm(nx * 10 + fbm(nx * 3, ny * 3, 3, 3, sid) * 2, ny * 1.5, 10, 1.5, sid + 4, 4);
    const rz = Math.pow(sstep(0.35, 0.6, ry), 1.5), sk = noise(nx * 60, ny * 30, 60, 30, sid + 9);
    const i = (y * W + x) * 4, k = 0.45 + rz * 0.55 + sk * 0.12;
    col[i] = 92 * k; col[i + 1] = 78 * k; col[i + 2] = 66 * k; col[i + 3] = 255;
    bump[i] = bump[i + 1] = bump[i + 2] = rz * 220 + sk * 30; bump[i + 3] = 255;
  }
  return { col: tex(col, W, H, true), bump: tex(bump, W, H, false) };
}
function tex(px, W, H, srgb) {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  cv.getContext('2d').putImageData(new ImageData(px, W, H), 0, 0);
  const t = new CanvasTexture(cv); t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = 8;
  t.colorSpace = srgb ? SRGBColorSpace : NoColorSpace; t.minFilter = LinearMipmapLinearFilter;
  return t;
}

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
    uv[i * 2] = u + ou; uv[i * 2 + 1] = v + ov;
  }
  geo.setAttribute('uv', new Float32BufferAttribute(uv, 2));
}

export function realne({ renderer, scene, camera, hemi, sun, fill, ground, items, tools, STROM, WOOD, paintable, cil }) {
  // --- renderer: lineární světlo, AgX tone mapping, měkké stíny ---
  renderer.toneMapping = NeutralToneMapping; renderer.toneMappingExposure = 0.95;
  renderer.shadowMap.type = PCFShadowMap;
  sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 7; sun.shadow.blurSamples = 16;
  sun.shadow.bias = -0.00025; sun.shadow.normalBias = 0.6;
  if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; }
  sun.color.set('#ffe9cc'); sun.intensity = 4.6; sun.position.set(-900, 1500, 700);
  fill.intensity = 0.15; hemi.intensity = 0.12; hemi.color.set('#f4f0ea'); hemi.groundColor.set('#8a6c4c');

  // --- osvětlení prostředím (studio / dílna) ---
  const pm = new PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.32;
  const BG = new Color('#cfc6b8');
  {
    const cv = document.createElement('canvas'); cv.width = 4; cv.height = 256;
    const cx = cv.getContext('2d'), gr = cx.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, '#8f8a84'); gr.addColorStop(0.55, '#cfc6b8'); gr.addColorStop(1, '#cfc6b8');
    cx.fillStyle = gr; cx.fillRect(0, 0, 4, 256);
    const t = new CanvasTexture(cv); t.colorSpace = SRGBColorSpace; scene.background = t;
  }
  scene.fog = new Fog(BG, 3200, 9000);

  // --- textury ---
  const SMRK = drevo({ sv: [236, 214, 176], tm: [196, 158, 108], lamely: 12, kontrast: 1, suky: 3, sid: 11 });
  const BUK = drevo({ W: 1024, H: 1024, mm: 1100, sv: [158, 126, 94], tm: [118, 88, 60], lamely: 16, kontrast: 0.7, suky: 0, sid: 31, warp: 0.35 });
  const KRYT = barva({});
  const SNIH = snih({}), KURA = kura({});
  const rep = (t, mm) => { t.repeat.set(1 / mm, 1 / mm); };   // UV jsou v mm
  [SMRK.col, SMRK.bump].forEach((t) => rep(t, SMRK.mm));
  [KRYT.col, KRYT.bump].forEach((t) => rep(t, KRYT.mm));

  // --- pracovní stůl (bukový masiv) místo neviditelné podlahy se stínem ---
  const stul = new MeshStandardMaterial({ map: BUK.col, bumpMap: BUK.bump, bumpScale: 0.6, roughness: 0.62, metalness: 0, envMapIntensity: 0.6 });
  BUK.col.repeat.set(6000 / BUK.mm, 6000 / BUK.mm); BUK.bump.repeat.copy(BUK.col.repeat);
  const travaM = new MeshStandardMaterial({ map: SNIH.col, bumpMap: SNIH.bump, bumpScale: 3, roughness: 0.82, metalness: 0, envMapIntensity: 1.2 });
  SNIH.col.repeat.set(6000 / SNIH.mm, 6000 / SNIH.mm); SNIH.bump.repeat.copy(SNIH.col.repeat);
  // větev: kůra místo hladké hnědé, sníh na větvi drsný a lehce namodralý
  STROM.traverse((o) => {
    if (!o.isMesh || !o.material.isMeshStandardMaterial) return; const hx = o.material.color.getHexString();
    if (hx === '6e4b33') { Object.assign(o.material, { map: KURA.col, bumpMap: KURA.bump, bumpScale: 4, roughness: 0.95 }); o.material.color.set('#ffffff'); KURA.col.repeat.set(3, 2); KURA.bump.repeat.set(3, 2); o.material.needsUpdate = true; o.castShadow = o.receiveShadow = true; }
    if (hx === 'ffffff' && o.geometry.type === 'SphereGeometry') { Object.assign(o.material, { map: SNIH.col, bumpMap: SNIH.bump, bumpScale: 2, roughness: 0.8 }); o.material.needsUpdate = true; o.castShadow = true; }
  });
  ground.material = stul; ground.receiveShadow = true;

  // --- materiály dílů ---
  WOOD.set('#ffffff');   // barva dřeva je v textuře; nenatřený díl = bílý násobič
  const TMAVY = new Color('#2b1d12');
  for (const it of items) {
    const u = it.userData;
    for (const o of it.children) {
      if (o.isLineSegments) { o.material.visible = false; continue; }   // obrysové čáry = „hračka“
      if (!o.isMesh) continue;
      const m = o.material, k = m.userData.mat;
      if (['wood', 'wood2', 'green', 'yellow', 'red', 'cut'].includes(k)) {
        uvBox(o.geometry, u.V, u.idx || 0);
        m.map = SMRK.col; m.bumpMap = SMRK.bump; m.bumpScale = 0.9; m.roughness = 0.74; m.envMapIntensity = 0.7;
        if (k === 'wood' || k === 'wood2') { m.color.set('#ffffff'); m.userData.c0 = m.color.clone(); }
        else if (k === 'cut') m.userData.c0 = new Color('#e9a08f');
        else { m.userData.c0 = m.userData.c0.clone().offsetHSL(0, -0.02, 0.06); m.userData.barva = true; }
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
      if (m.map !== map) { m.map = map; m.bumpMap = jeBarva ? KRYT.bump : SMRK.bump; m.roughness = jeBarva ? 0.5 : 0.74; m.bumpScale = jeBarva ? 0.5 : 0.9; }
    }
    // barva „přibývající“ za štětcem je kopie materiálu s ořezovou rovinou → krycí textura hned
    scene.traverse((o) => { const m = o.material; if (m && m.clippingPlanes && m.clippingPlanes.length && m.userData.barva && m.map !== KRYT.col) { m.map = KRYT.col; m.bumpMap = KRYT.bump; m.roughness = 0.5; } });
    const venku = STROM.visible;
    const gm = venku ? travaM : stul;
    if (ground.material !== gm) {
      ground.material = gm;
      // venku: zimní světlo (chladnější slunce, víc oblohy), v dílně teplé světlo od okna
      sun.color.set(venku ? '#f3f5ff' : '#ffe9cc'); sun.intensity = venku ? 3.6 : 4.6;
      scene.environmentIntensity = venku ? 0.55 : 0.32; hemi.color.set(venku ? '#dfe8ff' : '#f4f0ea');
      scene.fog.color.set(venku ? '#e6ebf2' : '#cfc6b8');
    }
  }

  // --- postprocessing: AO, hloubka ostrosti, tone mapping ---
  const size = renderer.getDrawingBufferSize(new Vector2());
  const rt = new WebGLRenderTarget(size.x || 1, size.y || 1, { type: HalfFloatType, samples: 4 });
  const composer = new EffectComposer(renderer, rt);
  composer.addPass(new RenderPass(scene, camera));
  const ao = new GTAOPass(scene, camera, size.x, size.y);
  ao.updateGtaoMaterial({ radius: 18, distanceExponent: 1.5, thickness: 6, scale: 1.1, samples: 16 });
  ao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 16 });
  ao.blendIntensity = 0.9;
  composer.addPass(ao);
  const dof = new BokehPass(scene, camera, { focus: 1000, aperture: 0, maxblur: 0.01 });
  composer.addPass(dof);
  composer.addPass(new OutputPass());
  const vP = new Vector3();

  return {
    resize(w, h) {
      composer.setPixelRatio(renderer.getPixelRatio());
      composer.setSize(w, h);
    },
    render() {
      prepniTextury();
      // ostření na místo, kam se kamera dívá; rozostření úměrné relativní vzdálenosti (jako skutečný objektiv)
      const f = camera.position.distanceTo(vP.copy(cil()));
      dof.uniforms.focus.value = f;
      dof.uniforms.aperture.value = 0.012 / Math.max(200, f);
      composer.render();
    },
  };
}

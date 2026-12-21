// Přehrávač filmu stavby: 3D + panel (průběh, texty, ovládání). Používá ho stránka /film/ i Pomocník (tlačítko Stavba).
// prehravac(root, jsonUrl, { krokZaKrokem, zavrit, hlava }) → { zastav() }
import { start } from './film.js';
import { realne as realneVzhled } from './realne.js';

const CSS = `
.fp { overflow: hidden; font-family: Rubik, system-ui, -apple-system, 'Segoe UI', sans-serif; color: #1d2430; --c: #7A55C2;
  background: radial-gradient(120% 90% at 50% 20%, #ffffff 0%, #f4f1ea 70%, #ebe5d9 100%); }
.fp * { box-sizing: border-box; }
.fp-3d { position: absolute; inset: 0; }
.fp-3d canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; opacity: 0; transition: opacity .8s; touch-action: none; }
.fp-3d.hotovo canvas { opacity: 1; }
.fp.realne .fp-3d::after { content: ''; position: absolute; inset: 0; pointer-events: none; background: radial-gradient(ellipse 75% 70% at 50% 45%, transparent 55%, rgba(48,38,28,.16) 100%); }   /* jemná vinětace jako u fotky */
.fp-hlava { position: absolute; left: calc(12px + env(safe-area-inset-left)); top: calc(12px + env(safe-area-inset-top)); z-index: 3; display: flex; align-items: center; gap: 8px; background: rgba(255,255,255,.86); -webkit-backdrop-filter: blur(10px); backdrop-filter: blur(10px); padding: 6px 12px 6px 6px; border-radius: 999px; box-shadow: 0 2px 10px rgba(29,36,48,.1); }
.fp-hlava img { width: 30px; height: 30px; }
.fp-hlava b { font-weight: 800; font-size: 15px; }
.fp-hlava span { font-size: 12px; color: #5d6877; }
.fp-zavrit { position: absolute; right: calc(12px + env(safe-area-inset-right)); top: calc(12px + env(safe-area-inset-top)); z-index: 5; width: 44px; height: 44px; border: 0; border-radius: 50%; background: rgba(255,255,255,.92); box-shadow: 0 2px 10px rgba(29,36,48,.14); display: grid; place-items: center; cursor: pointer; -webkit-tap-highlight-color: transparent; }
.fp-zavrit svg { width: 22px; height: 22px; stroke: #1d2430; stroke-width: 2.4; stroke-linecap: round; fill: none; }
.fp .t2.ff::before { content: '▶▶'; display: inline-block; margin-right: 8px; padding: 0 6px; border-radius: 6px; background: #F2B705; color: #1d2430; font-size: 11px; letter-spacing: -2px; vertical-align: 2px; }
.fp-panel { position: absolute; left: 50%; bottom: calc(12px + env(safe-area-inset-bottom)); transform: translateX(-50%); width: min(760px, calc(100% - 20px)); z-index: 3; background: rgba(255,255,255,.94); -webkit-backdrop-filter: blur(12px); backdrop-filter: blur(12px); border-radius: 20px; padding: 10px 12px 12px; box-shadow: 0 4px 24px rgba(29,36,48,.14); }
.fp .prubeh { display: flex; gap: 2px; height: 28px; margin: -7px 0 -7px; align-items: center; cursor: pointer; touch-action: none; user-select: none; -webkit-user-select: none; }
.fp .prubeh i { flex: 1; height: 6px; border-radius: 3px; background: #dfe4ea; transition: height .2s, background .2s; }
.fp .prubeh i.hot { background: var(--b); opacity: .55; }
.fp .prubeh i.ted { background: var(--b); height: 12px; opacity: 1; }
.fp .prubeh i.vyber { background: var(--b); height: 14px; opacity: 1; outline: 2px solid #1d2430; outline-offset: 1px; }
.fp .radek { display: flex; gap: 12px; align-items: center; margin-top: 8px; }
.fp .texty { flex: 1; min-width: 0; }
.fp .t1 { display: flex; gap: 8px; align-items: baseline; flex-wrap: wrap; }
.fp .faze { color: #fff; background: var(--c); padding: 2px 10px; border-radius: 999px; font-weight: 800; font-size: 13px; white-space: nowrap; }
.fp .kroky { color: #5d6877; font-size: 13px; }
.fp .t2 { font-size: 20px; font-weight: 800; margin-top: 4px; line-height: 1.3; }
.fp .ovl { display: flex; gap: 6px; flex: none; }
.fp .ovl button { border: 0; width: 46px; height: 46px; border-radius: 50%; background: #EEF2F6; color: #1d2430; cursor: pointer; display: grid; place-items: center; font: 800 14px Rubik, sans-serif; -webkit-tap-highlight-color: transparent; }
.fp .ovl button:hover { background: #e2e8ef; }
.fp .ovl button.hlavni { background: #1d2430; color: #fff; width: 52px; height: 52px; }
.fp .ovl button.hlavni.dal { background: var(--c); }
.fp .ovl svg { width: 22px; height: 22px; fill: currentColor; }
.fp .f3d-tags { position: absolute; inset: 0; pointer-events: none; opacity: 0; transition: opacity .6s; }
.fp .f3d-tags.on { opacity: 1; }
.fp .f3d-tags span { position: absolute; left: 0; top: 0; background: #1d2430; color: #fff; font: 700 13px Rubik, sans-serif; padding: 3px 9px; border-radius: 999px; white-space: nowrap; box-shadow: 0 0 0 2px #fff; }
.fp-bez3d { display: none; position: absolute; inset: 40% 20px auto; text-align: center; }
.fp-3d.bez3d ~ .fp-bez3d { display: block; }
.fp-tuk { position: absolute; right: calc(12px + env(safe-area-inset-right)); top: calc(12px + env(safe-area-inset-top)); z-index: 4; width: 42px; height: 42px; border-radius: 50%; display: grid; place-items: center; background: rgba(255,255,255,.86); box-shadow: 0 2px 10px rgba(29,36,48,.1); pointer-events: none; opacity: 0; }
.fp.sx .fp-tuk { right: calc(64px + env(safe-area-inset-right)); }
.fp-tuk svg { width: 24px; height: 24px; fill: #1d2430; }
.fp-tuk.hraj { animation: fpTuk 1.8s ease-in-out forwards; }
@keyframes fpTuk { 0% { opacity: 0; transform: scale(.85); } 25% { opacity: 1; transform: scale(1); } 45% { transform: scale(.92); } 65% { opacity: 1; transform: scale(1); } 100% { opacity: 0; transform: scale(1); } }
@media (prefers-reduced-motion: reduce) { .fp-tuk.hraj { animation-duration: .01s; } }
@media (max-width: 520px) {
  .fp .t2 { font-size: 14px; }
  .fp .ovl button { width: 40px; height: 40px; } .fp .ovl button.hlavni { width: 46px; height: 46px; }
  .fp-hlava span { display: none; }
}`;

const IK = {
  pauza: '<svg viewBox="0 0 24 24"><path d="M7 5h3.6v14H7zM13.4 5H17v14h-3.6z"/></svg>',
  hraj: '<svg viewBox="0 0 24 24"><path d="M7 4.5v15L19.5 12z"/></svg>',
  znovu: '<svg viewBox="0 0 24 24"><path d="M12 4.5a7.5 7.5 0 1 1-7.1 5.1l2.2.8A5.2 5.2 0 1 0 12 6.8V9.5L7.5 5.7 12 2z"/></svg>',
  zpet: '<svg viewBox="0 0 24 24"><path d="M6 5h2.4v14H6zM20 5.5v13L9.5 12z"/></svg>',
  dalsi: '<svg viewBox="0 0 24 24"><path d="M15.6 5H18v14h-2.4zM4 5.5v13L14.5 12z"/></svg>',
  tuk: '<svg viewBox="0 0 24 24"><path d="M9 11.24V7.5C9 6.12 10.12 5 11.5 5S14 6.12 14 7.5v3.74c1.21-.81 2-2.18 2-3.74C16 5.01 13.99 3 11.5 3S7 5.01 7 7.5c0 1.56.79 2.93 2 3.74zm9.84 4.63l-4.54-2.26c-.17-.07-.35-.11-.54-.11H13v-6c0-.83-.67-1.5-1.5-1.5S10 6.67 10 7.5v10.74l-3.43-.72c-.08-.01-.15-.03-.24-.03-.31 0-.59.13-.79.33l-.79.8 4.94 4.94c.27.27.65.44 1.06.44h6.79c.75 0 1.33-.55 1.44-1.28l.75-5.27c.01-.07.02-.14.02-.2 0-.62-.38-1.16-.91-1.38z"/></svg>',
};

export function prehravac(root, jsonUrl, { krokZaKrokem = false, zavrit = null, hlava = true, ptak = '../ptaci/web/konadra-sm.webp', realne = true, tex = '../film/tex/' } = {}) {
  // realne: fotorealistický vzhled (viewer3d/realne.js); tex = složka s texturami, relativně ke stránce (../film/tex/ platí pro film/, pomocnik/ i ukazka/)
  const texUrl = new URL(tex, document.baseURI).href;
  if (!document.getElementById('fp-css')) { const st = document.createElement('style'); st.id = 'fp-css'; st.textContent = CSS; document.head.appendChild(st); }
  root.classList.add('fp'); root.classList.toggle('realne', !!realne); if (zavrit) root.classList.add('sx');
  root.innerHTML = `<div class="fp-3d"></div><div class="fp-bez3d">Tenhle prohlížeč neumí 3D (WebGL).</div>
  ${hlava ? `<div class="fp-hlava"><img src="${ptak}" alt=""><div><b>Ptačí bistro</b> <span>${krokZaKrokem ? 'stavba krok za krokem' : 'takhle se postaví'}</span></div></div>` : ''}
  ${zavrit ? '<button type="button" class="fp-zavrit" aria-label="Zavřít stavbu" title="Zavřít"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button>' : ''}
  <div class="fp-tuk" aria-hidden="true">${IK.tuk}</div>
  <div class="fp-panel">
    <div class="prubeh" title="Skoč na krok"></div>
    <div class="radek">
      <div class="texty"><div class="t1"><span class="faze">Načítám…</span><span class="kroky"></span></div><div class="t2"></div></div>
      <div class="ovl">
        <button type="button" data-k="zpet" aria-label="Předchozí krok" title="Předchozí krok">${IK.zpet}</button>
        <button type="button" data-k="hraj" class="hlavni" aria-label="Pauza" title="Pauza">${IK.pauza}</button>
        <button type="button" data-k="dalsi" aria-label="Další krok" title="Další krok">${IK.dalsi}</button>
        ${krokZaKrokem ? '' : '<button type="button" data-k="rychle" aria-label="Rychlost" title="Rychlost">1×</button>'}
      </div>
    </div>
  </div>`;
  const q = (s) => root.querySelector(s), K = (k) => root.querySelector(`[data-k="${k}"]`);
  const el = q('.fp-3d'), panel = q('.fp-panel'), pr = q('.prubeh'), faze = q('.faze'), kroky = q('.kroky'), text = q('.t2');
  let F = null, konec = false, pauzaOn = false, ceka = false, pryc = false;
  const ui = {
    krokZaKrokem, realne: realne ? (a) => realneVzhled({ ...a, tex: texUrl }) : null,
    panelH: () => panel.offsetHeight + 24,
    etapa(i, E, col) {
      konec = false;
      root.style.setProperty('--c', col);
      faze.textContent = E.nazev; kroky.textContent = `krok ${E.kroky}`;
      text.textContent = ' '; text.classList.remove('ff'); text.title = E.text;
      [...pr.children].forEach((b, j) => { b.className = j < i ? 'hot' : j === i ? 'ted' : ''; });
    },
    akce(t, ff) { if (!t) return; text.textContent = t; text.classList.toggle('ff', !!ff); },
    pauza(on) { pauzaOn = on; ui.tlacitko(); },
    ceka(on) { ceka = on; ui.tlacitko(); },
    hraje() { konec = false; ui.tlacitko(); },
    konec() { konec = true; ui.tlacitko(); },
    tlacitko() {
      const b = K('hraj');
      b.classList.toggle('dal', ceka && !konec);
      const [ik, t] = konec ? [IK.znovu, 'Přehrát znovu'] : ceka ? [IK.hraj, 'Další krok'] : pauzaOn ? [IK.hraj, 'Pokračovat'] : [IK.pauza, 'Pauza'];
      b.innerHTML = ik; b.setAttribute('aria-label', t); b.title = t;
    },
    pripraveno(f) {
      F = f;
      pr.innerHTML = f.etapy.map((E, i) => `<i style="--b:${f.barvy[E.faze]}" title="${i + 1}. ${E.nazev} – ${E.text}"></i>`).join('');
      setTimeout(() => { if (!pryc) f.skoc(0); }, 250);
    },
  };
  K('hraj').onclick = () => { if (!F) return; if (konec) F.znovu(); else F.pauza(); };
  K('dalsi').onclick = () => F && F.dalsi();
  K('zpet').onclick = () => F && F.zpet();
  if (K('rychle')) {
    const R = [1, 1.5, 2, 0.6]; let ri = 0;
    K('rychle').onclick = () => { ri = (ri + 1) % R.length; F && F.rychlost(R[ri]); K('rychle').textContent = String(R[ri]).replace('.', ',') + '×'; };
  }
  // pruh: ťuknout na krok, nebo táhnout prstem a pustit (index podle polohy, ne podle trefení úzkého proužku)
  {
    let tah = -1, puvodni = null;
    const idx = (e) => { const r = pr.getBoundingClientRect(), n = pr.children.length; return Math.max(0, Math.min(n - 1, Math.floor((e.clientX - r.left) / r.width * n))); };
    const ukaz = (i) => { [...pr.children].forEach((b, j) => b.classList.toggle('vyber', j === i)); const E = F.etapy[i]; faze.textContent = E.nazev; kroky.textContent = `krok ${E.kroky}`; };
    pr.addEventListener('pointerdown', (e) => { if (!F) return; e.preventDefault(); pr.setPointerCapture(e.pointerId); puvodni = [faze.textContent, kroky.textContent]; tah = idx(e); ukaz(tah); });
    pr.addEventListener('pointermove', (e) => { if (tah < 0) return; const i = idx(e); if (i !== tah) { tah = i; ukaz(i); } });
    const konecTahu = (skoc) => () => {
      if (tah < 0) return; const i = tah; tah = -1;
      [...pr.children].forEach((b) => b.classList.remove('vyber'));
      if (skoc) F.skoc(i); else if (puvodni) { faze.textContent = puvodni[0]; kroky.textContent = puvodni[1]; }
    };
    pr.addEventListener('pointerup', konecTahu(true));
    pr.addEventListener('pointercancel', konecTahu(false));
  }
  const klavesy = (e) => {
    if (!F || pryc) return;
    if (e.key === ' ') { e.preventDefault(); K('hraj').click(); }
    if (e.key === 'ArrowRight') F.dalsi();
    if (e.key === 'ArrowLeft') F.zpet();
  };
  document.addEventListener('keydown', klavesy);
  const zastav = () => { if (pryc) return; pryc = true; document.removeEventListener('keydown', klavesy); if (el.film) el.film.zastav(); root.innerHTML = ''; root.classList.remove('fp', 'sx'); };
  if (zavrit) q('.fp-zavrit').onclick = () => { zastav(); zavrit(); };
  start(el, jsonUrl, ui);
  // nápověda: po rozjetí filmu jednou blikne ikonka dotyku v rohu (kamerou jde otáčet); zmizí, jakmile se divák dotkne
  {
    const t = q('.fp-tuk'); let hotovo = false;
    const pryc2 = () => { hotovo = true; t.remove(); };
    el.addEventListener('pointerdown', pryc2, { once: true });
    setTimeout(() => { if (hotovo || pryc) return; t.classList.add('hraj'); setTimeout(() => { if (!hotovo) pryc2(); }, 2000); }, 2200);
  }
  return { zastav };
}

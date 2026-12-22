// Pomocník Ptačí bistro – Cloudflare Worker („vrátný“ mezi stránkou a Claude API).
// API klíč je jen v šifrovaném úložišti Workeru (secret ANTHROPIC_API_KEY), nikdy na stránce.
// Pustí dál jen platný kód sady (KODY = JSON {sha256(kód): "Sada 1", ...}, secret),
// hlídá denní limity (KV) a velikost požadavku; fotky nikam neukládá.
import Anthropic from '@anthropic-ai/sdk';
import { INSTRUKCE } from './instrukce.js';
import { KONTEXT, KONTEXT_PLUS, POHLEDY } from './kontext.js';
import { ssml } from './hlas.js';

const MODEL = 'claude-opus-5-6';
const MAX_ZPRAV = 16;          // délka konverzace, kterou bereme
const MAX_TEXT = 2000;         // znaků v jedné zprávě
const MAX_FOTEK = 3;           // v jedné zprávě
const MAX_FOTKA_B64 = 2_000_000;
const FOTKY_V_HISTORII = 2;    // jen poslední 2 zprávy s fotkou posíláme i s obrázky
const MAX_KOL = 4;             // kol s nástrojem v jednom dotazu
const MAX_TOKENS = 8000;       // myšlení se počítá do limitu – s 3000 se odpověď u fotek mohla uříznout (platí se jen použité)
const MAX_TELO = 12_000_000;   // bajtů požadavku /chat (fotky)
const MAX_TELO_MALE = 20_000;  // /stav a /hlas

const NASTROJE = [{
  name: 'prohlednout_kroky',
  description: 'Ukáže ti kresby kroků z návodu Ptačí bistro – přesně ty obrázky, které dítě uvidí, když dáš [[krok:N]] (jen kresba bez čísla a textu) – a k nim text kroku z návodu. Použij je na porovnání s fotkou. Nanejvýš 3 kroky najednou.',
  input_schema: {
    type: 'object',
    properties: { kroky: { type: 'array', items: { type: 'integer' }, description: 'Čísla kroků 1–67, nanejvýš 3.' } },   // meze hlídá kód níž (API nebere maxItems)
    required: ['kroky'],
    additionalProperties: false,
  },
  strict: true,
}, {
  name: 'prohlednout_pohledy',
  description: 'Ukáže ti předgenerované 3D pohledy na krmítko (seznam je v podkladech v části 3D POHLEDY): ze všech stran, s popisky dílů, otevřené víko, stavy stavby, rozložené, rentgen vrutů a detaily. Nanejvýš 3 najednou.',
  input_schema: {
    type: 'object',
    properties: { pohledy: { type: 'array', items: { type: 'string', enum: POHLEDY }, description: 'Id pohledů, nanejvýš 3.' } },
    required: ['pohledy'],
    additionalProperties: false,
  },
  strict: true,
}];

const SYSTEM = [
  { type: 'text', text: INSTRUKCE },
  { type: 'text', text: KONTEXT, cache_control: { type: 'ephemeral', ttl: '1h' } },   // velký stálý prefix: 1 h (otázky chodí s pauzami), společný všem sadám
];
// Sada PLUS má navíc své strany a odeslání do Anglie – až za společným prefixem, ať ostatní sady za ně neplatí a cache se nedělí
const SYSTEM_PLUS = [...SYSTEM, { type: 'text', text: KONTEXT_PLUS, cache_control: { type: 'ephemeral', ttl: '1h' } }];
// druhý bod cache (5 min) je na textu poslední zprávy dítěte – delší TTL musí být v požadavku dřív než kratší

const dnesCesky = () => new Intl.DateTimeFormat('cs-CZ', { timeZone: 'Europe/Prague', day: 'numeric', month: 'numeric', year: 'numeric' }).format(new Date());

export default {
  async fetch(req, env, ctx) {
    const cors = corsHeaders(req, env);
    if (req.method === 'OPTIONS') return new Response(null, { status: cors ? 204 : 403, headers: cors || {} });
    if (!cors) return json({ chyba: 'Nepovolený původ.' }, 403);
    const url = new URL(req.url);
    try {
      await brzdaIp(req, env);   // brzda podle IP před ověřením kódu – hádání kódů i zahlcení Workeru
      if (url.pathname === '/stav' && req.method === 'POST') return json(await stav(req, env, ctx), 200, cors);
      if (url.pathname === '/chat' && req.method === 'POST') {
        const d = await chat(req, env, ctx);
        ctx.waitUntil(vyreseno(env, ['kredit', 'klic', 'pretizeni', 'chyba'], 'Pomocník zase odpovídá.'));
        return json(d, 200, cors);
      }
      if (url.pathname === '/hlas' && req.method === 'POST') {
        const r = await hlas(req, env, cors, ctx);
        ctx.waitUntil(vyreseno(env, ['hlas'], 'Předčítání hlasem zase funguje.'));
        return r;
      }
      return json({ chyba: 'Neznámá adresa.' }, 404, cors);
    } catch (e) {
      const a = proJana(e, url.pathname);
      if (a) ctx.waitUntil(upozorni(env, ...a));
      if (e instanceof Chyba) return json({ chyba: e.message, ...(e.azure ? { azure: e.azure } : {}) }, e.status, cors);
      console.error('chyba', e?.status, e?.message);
      return json({ chyba: 'Pomocník teď neodpovídá. Zkus to za chvíli znovu.' }, 502, cors);
    }
  },
};

class Chyba extends Error { constructor(msg, status, typ) { super(msg); this.status = status; this.typ = typ; } }

// ---- upozornění pro Jana (webhook Home Assistantu → notifikace na iPhone) ----
// Jen problémy, na které má reagovat; každý druh nejvýš 1× za hodinu. Když se to spraví, přijde zpráva se stejným tagem.
// Nikdy neposílá texty dětí ani kódy sad – jen druh problému, název sady a technickou hlášku.
function proJana(e, cesta) {
  if (e instanceof Chyba) {
    if (e.typ === 'limit-vse') return ['limit-vse', 'Všechny sady dohromady vyčerpaly dnešní limit otázek – Pomocník do půlnoci (UTC) neodpovídá.'];
    if (e.typ === 'limit-sada') return ['limit-sada', `${e.sada} vyčerpala dnešní limit otázek.`];
    if (e.status === 413 && cesta === '/chat') return ['fotky', 'Požadavek s fotkami byl moc velký (413) – dítě nemohlo poslat otázku.'];
    if (e.status === 502 && cesta === '/hlas') return ['hlas', `Předčítání hlasem (Azure) nejde – chyba ${e.azure ?? '?'} (kvóta nebo klíč).`];
    return null;
  }
  const m = String(e?.message || e).slice(0, 200), s = e?.status;
  if (/spend limit|usage limit|spending limit/i.test(m)) return ['kredit', 'Pomocník vyčerpal měsíční limit útraty workspace v Claude Console – do konce měsíce neodpovídá. Limit jde zvýšit v Console → Workspaces.'];
  if (/credit balance|billing|insufficient/i.test(m)) return ['kredit', 'Došel kredit u Anthropicu – Pomocník neodpovídá. Dobij kredit v Claude Console.'];
  if (s === 401 || s === 403) return ['klic', `API klíč Pomocníka nefunguje (${s}) – Pomocník neodpovídá.`];
  if (s === 429 || s === 529 || /overloaded|rate limit/i.test(m)) return ['pretizeni', `Claude API je přetížené nebo limit (${s}) – Pomocník teď neodpovídá.`];
  return ['chyba', `Pomocník spadl na neočekávané chybě${s ? ` (${s})` : ''}: ${m}`];
}
async function upozorni(env, typ, text) {
  try {
    if (!env.HA_WEBHOOK) return;
    if (await env.POCTY.get(`a:${typ}`)) return;
    await env.POCTY.put(`a:${typ}`, '1', { expirationTtl: 3600 });
    await env.POCTY.put(`a-trva:${typ}`, '1', { expirationTtl: 7 * 86400 });
    await posliJanovi(env, typ, text);
  } catch (e) { console.error('upozorneni', e?.message); }
}
async function vyreseno(env, typy, text) {
  try {
    if (!env.HA_WEBHOOK) return;
    for (const typ of typy) {
      if (!(await env.POCTY.get(`a-trva:${typ}`))) continue;
      await env.POCTY.delete(`a-trva:${typ}`); await env.POCTY.delete(`a:${typ}`);
      await posliJanovi(env, typ, `✅ ${text}`);
    }
  } catch (e) { console.error('vyreseno', e?.message); }
}
function posliJanovi(env, typ, text) {   // nejvýš 5 s – vázne-li Home Assistant, nic dalšího nečeká
  return fetch(env.HA_WEBHOOK, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: 'Ptačí bistro – Pomocník', message: text, tag: `pomocnik-${typ}` }), signal: AbortSignal.timeout(5000) });
}

function corsHeaders(req, env) {
  const origin = req.headers.get('Origin') || '';
  const povolene = (env.POVOLENE_PUVODY || 'https://palmovnik.github.io').split(',').map((s) => s.trim());
  if (!povolene.includes(origin)) return null;
  return {
    'Access-Control-Allow-Origin': origin,
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Max-Age': '86400',
    Vary: 'Origin',
  };
}

function json(data, status = 200, headers = {}) {
  return new Response(JSON.stringify(data), { status, headers: { ...headers, 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } });
}

async function sha256(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
}

async function overKod(kod, env) {
  if (typeof kod !== 'string' || kod.length > 40) throw new Chyba('Neplatný kód.', 401);
  const kody = JSON.parse(env.KODY || '{}');
  const sada = kody[await sha256(kod.trim().toUpperCase().replace(/[^A-Z0-9]/g, ''))];
  if (!sada) throw new Chyba('Tenhle kód neznám. Naskenuj QR kód z kartičky ještě jednou.', 401);
  return sada;
}

// tělo požadavku: rozbitý JSON je chyba klienta (400), ne pád Pomocníka (jinak by šel poplach Janovi).
// Velikost hlídá i při čtení – hlavička Content-Length nemusí přijít (nebo může lhát).
export async function telo(req, max = MAX_TELO_MALE) {
  const prilis = () => new Chyba(max > MAX_TELO_MALE ? 'Fotky jsou moc velké. Pošli méně fotek.' : 'Požadavek je moc velký.', 413);
  if (Number(req.headers.get('Content-Length') || 0) > max) throw prilis();
  const kusy = []; let n = 0;
  if (req.body) {
    const r = req.body.getReader();
    for (;;) {
      const { done, value } = await r.read();
      if (done) break;
      n += value.byteLength;
      if (n > max) { r.cancel().catch(() => {}); throw prilis(); }
      kusy.push(value);
    }
  }
  const b = new Uint8Array(n); let o = 0;
  for (const k of kusy) { b.set(k, o); o += k.byteLength; }
  let d;
  try { d = JSON.parse(new TextDecoder().decode(b)); } catch (e) { throw new Chyba('Chybný požadavek.', 400); }
  if (!d || typeof d !== 'object') throw new Chyba('Chybný požadavek.', 400);
  return d;
}

// brzda podle IP (Workers Rate Limiting, binding BRZDA_IP): nejvýš 30 požadavků za minutu z jedné adresy.
// Dítě se tolik ptát nestihne; kdo hádá kódy, zkusí jich jen pár za minutu.
async function brzdaIp(req, env) {
  if (!env.BRZDA_IP) return;
  const ip = req.headers.get('CF-Connecting-IP') || 'neznama';
  const { success } = await env.BRZDA_IP.limit({ key: ip });
  if (!success) throw new Chyba('Moc požadavků naráz. Počkej chvilku a zkus to znovu.', 429);
}

// přesná brzda proti dávce souběžných dotazů (KV počítadlo je jen hrubé a pomalé): Workers Rate Limiting, na sadu za minutu
async function zavora(env, klic) {
  if (!env.ZAVORA) return;
  const { success } = await env.ZAVORA.limit({ key: klic });
  if (!success) throw new Chyba('Moc otázek naráz. Počkej chvilku a zkus to znovu.', 429);
}

const dnes = () => new Date().toISOString().slice(0, 10);
const limitSada = (env) => Number(env.LIMIT_SADA || 200);
const limitVse = (env) => Number(env.LIMIT_VSE || 1000);

// Přečtení odpovědi přirozeným hlasem (Azure Speech, neurální hlas). Bez klíče vrátí 501 a stránka čte hlasem z telefonu.
// Text se nikam neukládá; tarif F0 je zdarma a po vyčerpání měsíčních znaků jen odmítne (nic nedoplácí).
const MAX_HLAS = 3000;
const limitHlas = (env) => Number(env.LIMIT_HLAS || 40000);   // znaků za den na sadu
async function hlas(req, env, cors, ctx) {
  const { kod, text } = await telo(req);
  const sada = await overKod(kod, env);
  await zavora(env, 'h:' + sada);
  if (!env.AZURE_SPEECH_KEY) throw new Chyba('Hlas není nastavený.', 501);
  if (typeof text !== 'string' || !text.trim()) throw new Chyba('Není co číst.', 400);
  const t = text.slice(0, MAX_HLAS);
  const nH = (await stat(env, sada)).hlas_znaky || 0;   // limit čte ze statistiky dne – žádný zápis navíc
  if (nH + t.length > limitHlas(env)) throw new Chyba('Předčítání má pro dnešek volno. Přečti si to s tátou, zítra to zase půjde.', 429);
  const h = ssml(t, env);   // česky Antonín, celá anglická odpověď anglickým hlasem (src/hlas.js)
  const r = await fetch(`https://${env.AZURE_REGION || 'westeurope'}.tts.speech.microsoft.com/cognitiveservices/v1`, {
    method: 'POST',
    headers: {
      'Ocp-Apim-Subscription-Key': env.AZURE_SPEECH_KEY,
      'Content-Type': 'application/ssml+xml',
      'X-Microsoft-OutputFormat': 'audio-24khz-48kbitrate-mono-mp3',
      'User-Agent': 'ptaci-bistro-pomocnik',
    },
    body: h.ssml,
  });
  if (!r.ok) { console.error('azure', r.status, (await r.text()).slice(0, 200)); throw Object.assign(new Chyba('Hlas teď nejde.', 502), { azure: r.status }); }
  ctx.waitUntil(zapisStat(env, sada, { hlas_znaky: t.length }));
  return new Response(r.body, { status: 200, headers: { ...cors, 'Content-Type': 'audio/mpeg', 'Cache-Control': 'no-store' } });
}

async function stav(req, env, ctx) {
  const { kod } = await telo(req);
  const sada = await overKod(kod, env);
  const n = (await stat(env, sada)).dotazy || 0;
  ctx.waitUntil(zapisStat(env, sada, { otevreni: 1 }));
  return { ok: true, sada, zbyva: Math.max(0, limitSada(env) - n) };
}

// Statistika pro tátu (tools/pomocnik_prehled.py): jen počty a útrata za sadu a den, žádné texty ani fotky.
// Klíč s:<sada>:<den>, drží se ~13 měsíců. KV není transakční – při souběhu se může ztratit jednotka, na přehled stačí.
// Z téhož klíče se čtou i denní limity (dotazy, hlas_znaky): bezplatný Cloudflare dovolí jen 1000 zápisů do KV denně,
// proto má otázka jen 2 zápisy (statistika sady a měsíční útrata) a předčítání 1. Selhaný zápis nikdy nezastaví odpověď.
async function stat(env, sada, den = dnes()) {
  try { return JSON.parse((await env.POCTY.get(`s:${sada}:${den}`)) || '{}'); } catch (e) { console.error('stat cteni', e?.message); return {}; }
}
async function zapisStat(env, sada, pridej) {
  try {
    const k = `s:${sada}:${dnes()}`;
    const st = JSON.parse((await env.POCTY.get(k)) || '{}');
    for (const [a, b] of Object.entries(pridej)) st[a] = Math.round(((st[a] || 0) + b) * 10000) / 10000;
    st.posledni = new Date().toISOString().slice(11, 16);
    await env.POCTY.put(k, JSON.stringify(st), { expirationTtl: 400 * 86400 });
  } catch (e) { console.error('stat', e?.message); }
}

// denní limity ze statistik všech sad (čtení je levné, zápisy ne); otázka se započítá až se statistikou po odpovědi
async function pocitej(sada, env, ctx) {
  const d = dnes();
  const sady = [...new Set(Object.values(JSON.parse(env.KODY || '{}')))];
  const pocty = await Promise.all(sady.map((x) => stat(env, x, d).then((st) => [x, st.dotazy || 0])));
  const nS = Object.fromEntries(pocty)[sada] || 0, nV = pocty.reduce((a, [, n]) => a + n, 0);
  if (nS >= limitSada(env)) throw Object.assign(new Chyba('Pro dnešek už Pomocník odpověděl na hodně otázek. Zkus to zítra, nebo se podívej do návodu s tátou.', 429, 'limit-sada'), { sada });
  if (nV >= limitVse(env)) throw new Chyba('Pomocník má pro dnešek volno. Zkus to zítra.', 429, 'limit-vse');
  // zprávy pro Jana až mimo odpověď dítěti (ctx.waitUntil) – pomalý Home Assistant nesmí zdržet otázku
  ctx.waitUntil((async () => {
    await prvniOtazka(env, sada);
    await desataOtazka(env, sada);
    await pulLimitu(env, `p:${sada}:${d}`, nS + 1, limitSada(env), `${sada} má dnes za sebou polovinu limitu: ${nS + 1} z ${limitSada(env)} otázek.`);
    await pulLimitu(env, `p:vse:${d}`, nV + 1, limitVse(env), `Všechny sady dohromady mají dnes polovinu limitu: ${nV + 1} z ${limitVse(env)} otázek.`);
  })());
  return limitSada(env) - nS - 1;
}
// znamení pro Jana: sada poprvé položila otázku (jednou za celou dobu, klíč bez expirace)
async function prvniOtazka(env, sada) {
  try {
    if (!env.HA_WEBHOOK || (await env.POCTY.get(`prvni:${sada}`))) return;
    await env.POCTY.put(`prvni:${sada}`, new Date().toISOString());
    await posliJanovi(env, 'prvni-otazka', `${sada} položila Pomocníkovi první otázku – někdo staví.`);
  } catch (e) { console.error('prvni otazka', e?.message); }
}
// znamení pro Jana: sada položila celkem 10 otázek (jednou za celou dobu; počítadlo c:<sada> se zapisuje jen do 10, pak už jen čte)
export async function desataOtazka(env, sada) {
  try {
    if (!env.HA_WEBHOOK) return;
    const n = Number((await env.POCTY.get(`c:${sada}`)) || 0);
    if (n >= 10) return;
    await env.POCTY.put(`c:${sada}`, String(n + 1));
    if (n + 1 === 10) await posliJanovi(env, 'desata-otazka', `${sada} položila Pomocníkovi už 10 otázek – staví se naostro.`);
  } catch (e) { console.error('desata otazka', e?.message); }
}
// odhad útraty za měsíc (UTC, jako vyúčtování v Console); při polovině limitu workspace (LIMIT_USD) jednou za měsíc upozornění
const limitUsd = (env) => Number(env.LIMIT_USD || 50);
export async function mesicniUtrata(env, usd) {
  try {
    if (!(usd > 0)) return;
    const mesic = new Date().toISOString().slice(0, 7), k = `u:${mesic}`;
    const celkem = Math.round((Number((await env.POCTY.get(k)) || 0) + usd) * 10000) / 10000;
    await env.POCTY.put(k, String(celkem), { expirationTtl: 400 * 86400 });
    if (!env.HA_WEBHOOK || celkem < limitUsd(env) / 2 || (await env.POCTY.get(`pu:${mesic}`))) return;
    await env.POCTY.put(`pu:${mesic}`, '1', { expirationTtl: 40 * 86400 });
    await posliJanovi(env, 'pul-kreditu', `Pomocník má tento měsíc utracenou asi polovinu limitu: ${celkem.toFixed(2)} $ z ${limitUsd(env)} $ (odhad Workeru, přesně v Claude Console).`);
  } catch (e) { console.error('mesicni utrata', e?.message); }
}
// upozornění pro Jana, když sada (nebo všechny dohromady) dnes vyčerpá polovinu limitu – každé nejvýš 1× za den
async function pulLimitu(env, klic, n, limit, text) {
  try {
    if (!env.HA_WEBHOOK || n < Math.ceil(limit / 2) || (await env.POCTY.get(klic))) return;
    await env.POCTY.put(klic, '1', { expirationTtl: 172800 });
    await posliJanovi(env, 'pul-limitu', text);
  } catch (e) { console.error('pul limitu', e?.message); }
}

function zpravy(vstup, sada) {
  if (!Array.isArray(vstup) || vstup.length === 0) throw new Chyba('Prázdná zpráva.', 400);
  const z = vstup.filter((m) => m && typeof m === 'object').slice(-MAX_ZPRAV);
  while (z.length && z[0].role !== 'user') z.shift();
  if (!z.length || z[z.length - 1].role !== 'user') throw new Chyba('Chybná zpráva.', 400);
  const sFotkou = z.map((m, i) => (m.role === 'user' && Array.isArray(m.fotky) && m.fotky.length ? i : -1)).filter((i) => i >= 0);
  const fotkyOd = sFotkou.length > FOTKY_V_HISTORII ? sFotkou[sFotkou.length - FOTKY_V_HISTORII] : 0;
  return z.map((m, i) => {
    const role = m.role === 'assistant' ? 'assistant' : 'user';
    const text = String(m.text || '').slice(0, role === 'assistant' ? 1200 : MAX_TEXT);   // historii posílá klient – podvrženou odpověď zkrátíme
    if (role === 'assistant') return { role, content: text || '…' };
    const content = [];
    const fotky = Array.isArray(m.fotky) ? m.fotky.slice(0, MAX_FOTEK) : [];
    if (i >= fotkyOd) {
      for (const f of fotky) {
        const mm = /^data:(image\/(?:jpeg|png|webp));base64,([A-Za-z0-9+/=]+)$/.exec(String(f));
        if (!mm || mm[2].length > MAX_FOTKA_B64) throw new Chyba('Fotka je moc velká nebo poškozená. Zkus ji poslat znovu.', 400);
        content.push({ type: 'image', source: { type: 'base64', media_type: mm[1], data: mm[2] } });
      }
    } else if (fotky.length) {
      content.push({ type: 'text', text: `[Tady byla ${fotky.length === 1 ? 'fotka' : 'fotky'}, už ji nevidíš.]` });
    }
    content.push({ type: 'text', text: text || (fotky.length ? 'Podívej se na fotku. Je to správně?' : '…') });
    if (i === z.length - 1) {
      // bod cache na textu zprávy; poznámka (datum, sada) až za ním, ať se předpona v dalším kole nezmění
      content[content.length - 1].cache_control = { type: 'ephemeral' };
      content.push({ type: 'text', text: `[Poznámka: Dnes je ${dnesCesky()}.${sada === 'Sada PLUS' ? ' Sada PLUS – rodina žije v Anglii.' : ''}]` });
    }
    return { role, content };
  });
}

const WEB = 'https://palmovnik.github.io/ptaci-bistro/pomocnik/';

function textKroku(n) {
  const m = new RegExp(`### KROK ${n}\\n([\\s\\S]*?)(?=\\n### KROK |\\n# )`).exec(KONTEXT);
  return m ? m[1].trim().replace(/\n{2,}/g, '\n') : '';
}

async function obrazekKroku(n, env) {
  return obrazek(`${env.OBRAZKY_URL || WEB + 'kroky/'}${String(n).padStart(2, '0')}.webp`, `kroku ${n}`);
}

async function obrazek(url, co) {
  const r = await fetch(url, { cf: { cacheTtl: 86400, cacheEverything: true } });
  if (!r.ok) return { type: 'text', text: `Obrázek ${co} se nepodařilo načíst.` };
  const b = new Uint8Array(await r.arrayBuffer());
  let s = '';
  for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode(...b.subarray(i, i + 0x8000));
  return { type: 'image', source: { type: 'base64', media_type: 'image/webp', data: btoa(s) } };
}

async function chat(req, env, ctx) {
  const vstup = await telo(req, MAX_TELO);
  const sada = await overKod(vstup.kod, env);
  const messages = zpravy(vstup.zpravy, sada);   // vstup.rezim (starší stránky) se ignoruje
  await zavora(env, 'c:' + sada);
  const zbyva = await pocitej(sada, env, ctx);
  const client = new Anthropic({ apiKey: env.ANTHROPIC_API_KEY, maxRetries: 1, ...(env.TEST_BASE_URL ? { baseURL: env.TEST_BASE_URL } : {}) });

  const usage = { in: 0, out: 0, cr: 0, cw: 0, cw1h: 0 };
  let res;
  for (let kolo = 0; kolo < MAX_KOL; kolo++) {
    res = await client.beta.messages.create({
      model: MODEL,
      max_tokens: MAX_TOKENS,
      betas: ['server-side-fallback-2026-07-01'],
      fallbacks: 'default',
      output_config: { effort: 'medium' },
      system: sada === 'Sada PLUS' ? SYSTEM_PLUS : SYSTEM,
      tools: NASTROJE,
      tool_choice: kolo === MAX_KOL - 1 ? { type: 'none' } : { type: 'auto' },
      messages,
    });
    usage.in += res.usage.input_tokens || 0;
    usage.out += res.usage.output_tokens || 0;
    usage.cr += res.usage.cache_read_input_tokens || 0;
    usage.cw += res.usage.cache_creation_input_tokens || 0;
    usage.cw1h += res.usage.cache_creation?.ephemeral_1h_input_tokens || 0;
    // Opus 5.6: volání nástroje, které nesedí na schéma (strict), skončí schema_enforcement_failed – odpověď zahodit, nic nespouštět, zkusit znovu (stojí jedno kolo)
    if (res.stop_reason === 'schema_enforcement_failed' && kolo < MAX_KOL - 1) continue;
    if (res.stop_reason !== 'tool_use') break;
    messages.push({ role: 'assistant', content: res.content });
    const vysledky = [];
    for (const b of res.content) {
      if (b.type !== 'tool_use') continue;
      if (b.name === 'prohlednout_pohledy') {
        const ids = Array.isArray(b.input?.pohledy) ? b.input.pohledy.filter((x) => POHLEDY.includes(x)).slice(0, 3) : [];
        if (!ids.length) { vysledky.push({ type: 'tool_result', tool_use_id: b.id, content: 'Zadej id pohledů ze seznamu.', is_error: true }); continue; }
        const obsah = [];
        for (const id of ids) obsah.push({ type: 'text', text: `Pohled ${id}:` }, await obrazek(`${WEB}pohledy/${id}.webp`, `pohledu ${id}`));
        vysledky.push({ type: 'tool_result', tool_use_id: b.id, content: obsah });
        continue;
      }
      const kroky = Array.isArray(b.input?.kroky) ? b.input.kroky.filter((n) => Number.isInteger(n) && n >= 1 && n <= 67).slice(0, 3) : [];
      if (!kroky.length) { vysledky.push({ type: 'tool_result', tool_use_id: b.id, content: 'Zadej čísla kroků 1–67.', is_error: true }); continue; }
      const obsah = [];
      for (const n of kroky) obsah.push({ type: 'text', text: `Krok ${n} – text v návodu:\n${textKroku(n)}\nKresba:` }, await obrazekKroku(n, env));
      vysledky.push({ type: 'tool_result', tool_use_id: b.id, content: obsah });
    }
    messages.push({ role: 'user', content: vysledky });
  }
  console.log(JSON.stringify({ sada, model: res.model, stop: res.stop_reason, ...usage }));
  // odhad ceny v USD (Opus 5.6: vstup 4, výstup 20, čtení cache 0,2, zápis cache 5 min 5 / 1 h 8 za 1M tokenů)
  const usd = (usage.in * 4 + usage.out * 20 + usage.cr * 0.2 + (usage.cw - usage.cw1h) * 5 + usage.cw1h * 8) / 1e6;
  const sFotkou = (vstup.zpravy.at(-1)?.fotky || []).length ? 1 : 0;
  ctx.waitUntil((async () => {
    await zapisStat(env, sada, { dotazy: 1, fotky: sFotkou, odmitnuto: res.stop_reason === 'refusal' ? 1 : 0, usd });
    await mesicniUtrata(env, usd);
  })());

  if (res.stop_reason === 'refusal') return { text: 'Na tohle ti neodpovím. Zeptej se mě na něco ke stavbě krmítka.', zbyva };
  if (res.stop_reason === 'schema_enforcement_failed') return { text: 'Promiň, něco se mi zamotalo. Zeptej se prosím ještě jednou.', zbyva };
  return { text: textOdpovedi(res), zbyva };
}

// text odpovědi; když došel limit délky (max_tokens), uříznutou poslední větu zahodit a říct to
export function textOdpovedi(res) {
  let text = res.content.filter((b) => b.type === 'text').map((b) => b.text).join('\n').trim();
  if (res.stop_reason === 'max_tokens' && text) {
    const konec = Math.max(text.lastIndexOf('. '), text.lastIndexOf('.\n'), text.lastIndexOf('!'), text.lastIndexOf('?'), text.lastIndexOf(']]'));
    text = (konec > 0 ? text.slice(0, konec + (text[konec] === ']' ? 2 : 1)) : text) + '\n\nDál už jsem to nestihl napsat. Zeptej se na menší kousek.';
  }
  return text || 'Promiň, nevím, co odpovědět. Zkus otázku napsat jinak nebo pošli jinou fotku.';
}

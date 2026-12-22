// Opravy z review 21. 12. 2026: velikost požadavku, brzda podle IP, delší a uříznutá odpověď, Opus 5.6, zprávy pro Jana mimo odpověď.
import test from 'node:test';
import assert from 'node:assert/strict';
import worker, { telo, textOdpovedi } from '../src/index.js';

const KOD = 'TEST123';
const ORIGIN = 'https://palmovnik.github.io';
async function sha256(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
}
function kv() {
  const m = new Map();
  return { m, get: async (k) => m.get(k) ?? null, put: async (k, v) => { m.set(k, v); }, delete: async (k) => { m.delete(k); } };
}
const proud = (s) => new ReadableStream({ start(c) { c.enqueue(new TextEncoder().encode(s)); c.close(); } });

test('telo: velký požadavek bez Content-Length skončí 413, ne pádem', async () => {
  const req = new Request('https://x/chat', { method: 'POST', body: proud(JSON.stringify({ a: 'x'.repeat(30_000) })), duplex: 'half' });
  assert.equal(req.headers.get('Content-Length'), null);
  await assert.rejects(telo(req), (e) => e.status === 413);
});
test('telo: přiměřený požadavek projde, rozbitý JSON je 400', async () => {
  assert.deepEqual(await telo(new Request('https://x', { method: 'POST', body: '{"kod":"A"}' })), { kod: 'A' });
  await assert.rejects(telo(new Request('https://x', { method: 'POST', body: '{rozbite' })), (e) => e.status === 400);
  await assert.rejects(telo(new Request('https://x', { method: 'POST', headers: { 'Content-Length': '99999999' }, body: '{}' }), 1000), (e) => e.status === 413);
});

test('textOdpovedi: uříznutou větu zahodí a řekne to; běžná odpověď beze změny', () => {
  const cela = { stop_reason: 'end_turn', content: [{ type: 'thinking', thinking: '' }, { type: 'text', text: 'Pant dej **kloubem ven**.' }] };
  assert.equal(textOdpovedi(cela), 'Pant dej **kloubem ven**.');
  const uriznuta = { stop_reason: 'max_tokens', content: [{ type: 'text', text: 'První věta je celá. Druhá věta se useknu' }] };
  assert.match(textOdpovedi(uriznuta), /^První věta je celá\.\n\nDál už jsem to nestihl napsat/);
  assert.match(textOdpovedi({ stop_reason: 'max_tokens', content: [{ type: 'thinking', thinking: '' }] }), /Promiň, nevím/);
});

// celý /chat s podvrženým Claude API a webhookem
async function chat(odpovedi, envNavic = {}, haVazne = false) {
  const poslano = [], webhook = [], cekam = [];
  const puvodni = globalThis.fetch;
  globalThis.fetch = async (url, init) => {
    const u = String(url instanceof Request ? url.url : url);
    if (u.startsWith('https://ha.example')) { webhook.push(JSON.parse(init.body)); return haVazne ? new Promise(() => {}) : new Response('ok'); }
    const body = JSON.parse(init?.body ?? await url.text());
    poslano.push(body);
    const o = odpovedi[Math.min(poslano.length - 1, odpovedi.length - 1)];
    return new Response(JSON.stringify({ id: 'msg_' + poslano.length, type: 'message', role: 'assistant', model: body.model, usage: { input_tokens: 10, output_tokens: 5 }, ...o }), { headers: { 'Content-Type': 'application/json' } });
  };
  try {
    const env = { KODY: JSON.stringify({ [await sha256(KOD)]: 'Sada 1', [await sha256('JINY')]: 'Sada 2' }), POCTY: kv(), ANTHROPIC_API_KEY: 'test', TEST_BASE_URL: 'https://api.example', HA_WEBHOOK: 'https://ha.example/hook', ...envNavic };
    const req = new Request('https://pomocnik.example/chat', { method: 'POST', headers: { Origin: ORIGIN, 'Content-Type': 'application/json' }, body: JSON.stringify({ kod: KOD, zpravy: [{ role: 'user', text: 'Kam dát pant?' }] }) });
    const r = await worker.fetch(req, env, { waitUntil: (p) => cekam.push(p) });
    if (!haVazne) await Promise.all(cekam);
    return { r, d: await r.json(), poslano, webhook, env };
  } finally { globalThis.fetch = puvodni; }
}

test('/chat: Opus 5.6, max_tokens 8000 a zpráva Janovi o první otázce', async () => {
  const { r, d, poslano, webhook } = await chat([{ stop_reason: 'end_turn', content: [{ type: 'text', text: 'Kloubem ven.' }] }]);
  assert.equal(r.status, 200);
  assert.equal(d.text, 'Kloubem ven.');
  assert.equal(poslano[0].model, 'claude-opus-5-6');
  assert.equal(poslano[0].max_tokens, 8000);
  assert.match(webhook[0].message, /první otázku/);
});

test('/chat: vázne-li Home Assistant, dítě odpověď dostane i tak', async () => {
  const { r, d } = await chat([{ stop_reason: 'end_turn', content: [{ type: 'text', text: 'Kloubem ven.' }] }], {}, true);
  assert.equal(r.status, 200);
  assert.equal(d.text, 'Kloubem ven.');
});

test('/chat: schema_enforcement_failed se zahodí a zkusí znovu, nástroj se nespustí', async () => {
  const { d, poslano } = await chat([
    { stop_reason: 'schema_enforcement_failed', content: [{ type: 'tool_use', id: 't1', name: 'prohlednout_kroky', input: {} }] },
    { stop_reason: 'end_turn', content: [{ type: 'text', text: 'Hotovo.' }] },
  ]);
  assert.equal(poslano.length, 2);
  assert.equal(poslano[1].messages.length, 1);   // zahozená odpověď se do historie nepřidala
  assert.equal(d.text, 'Hotovo.');
});

test('brzda podle IP: po vyčerpání 429 ještě před ověřením kódu', async () => {
  let n = 0;
  const env = { KODY: '{}', POCTY: kv(), BRZDA_IP: { limit: async ({ key }) => ({ success: key === '1.2.3.4' && ++n <= 2 }) } };
  const zavolej = () => worker.fetch(new Request('https://pomocnik.example/stav', { method: 'POST', headers: { Origin: ORIGIN, 'CF-Connecting-IP': '1.2.3.4' }, body: JSON.stringify({ kod: 'SPATNY' }) }), env, { waitUntil() {} });
  assert.equal((await zavolej()).status, 401);
  assert.equal((await zavolej()).status, 401);
  const r = await zavolej();
  assert.equal(r.status, 429);
  assert.equal(r.headers.get('Access-Control-Allow-Origin'), ORIGIN);
});

// ---- bezplatný Cloudflare: 1000 zápisů do KV denně ----
const dnesUtc = () => new Date().toISOString().slice(0, 10);
const ODP = [{ stop_reason: 'end_turn', content: [{ type: 'text', text: 'Kloubem ven.' }] }];

test('otázka zapíše do KV jen statistiku sady a měsíční útratu (když už proběhla 1. a 10. otázka)', async () => {
  const pocty = kv(); pocty.m.set('prvni:Sada 1', 'x'); pocty.m.set('c:Sada 1', '10');
  const zapisy = []; const put = pocty.put; pocty.put = async (k, v, o) => { zapisy.push(k); return put(k, v, o); };
  const { r } = await chat(ODP, { POCTY: pocty });
  assert.equal(r.status, 200);
  assert.deepEqual(zapisy.sort(), [`s:Sada 1:${dnesUtc()}`, `u:${dnesUtc().slice(0, 7)}`].sort());
  assert.equal(JSON.parse(pocty.m.get(`s:Sada 1:${dnesUtc()}`)).dotazy, 1);
});

test('když KV nebere zápisy (vyčerpaný limit), dítě odpověď dostane', async () => {
  const pocty = kv(); pocty.put = async () => { throw new Error('KV put() limit exceeded for the day.'); };
  const { r, d } = await chat(ODP, { POCTY: pocty });
  assert.equal(r.status, 200);
  assert.equal(d.text, 'Kloubem ven.');
});

test('denní limit sady i všech sad se počítá ze statistik', async () => {
  const pocty = kv();
  pocty.m.set(`s:Sada 1:${dnesUtc()}`, JSON.stringify({ dotazy: 5 }));
  assert.equal((await chat(ODP, { POCTY: pocty, LIMIT_SADA: '5' })).r.status, 429);
  const pocty2 = kv();
  pocty2.m.set(`s:Sada 1:${dnesUtc()}`, JSON.stringify({ dotazy: 2 }));
  pocty2.m.set(`s:Sada 2:${dnesUtc()}`, JSON.stringify({ dotazy: 3 }));
  assert.equal((await chat(ODP, { POCTY: pocty2, LIMIT_VSE: '5' })).r.status, 429);
  assert.equal((await chat(ODP, { POCTY: kv(), LIMIT_VSE: '5' })).r.status, 200);
});

test('podklady Sady PLUS dostane jen Sada PLUS, za společným prefixem', async () => {
  const { KONTEXT, KONTEXT_PLUS } = await import('../src/kontext.js');
  assert.ok(!KONTEXT.includes('# SADA PLUS'));
  assert.ok(KONTEXT_PLUS.includes('# SADA PLUS'));
  const bezPlus = (await chat(ODP)).poslano[0].system;
  assert.equal(bezPlus.length, 2);
  assert.ok(!bezPlus.some((b) => b.text.includes('# SADA PLUS')));
});

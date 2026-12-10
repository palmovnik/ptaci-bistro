// Testy předčítání hlasem: npm test (v pomocnik-worker/). Nic neposílají ven – Azure je podvržený.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { jazykTextu, vyberHlas, ssml, HLAS_CS, HLAS_EN } from '../src/hlas.js';

const CESKY = [
  'Ten vrut zašroubuj až po předvrtání vrtákem ø2. Zelený vrták je ten nejtenčí.',
  'Sýkora modřinka (blue tit) ráda sedí na liště. Slunečnici kupte tam (black sunflower seeds).',
  'Super! Tohle máš správně, pokračuj krokem 12.',
  'Je to dobře.',
  'OK',
  '',
];
const ANGLICKY = [
  'Great job! Now drill the hole with the green 2 mm drill bit, then put in the screw.',
  'The roof E goes on top of the two gables D. Use four screws and check the step 58 picture.',
  'Yes, that is right. The birds will love your feeder!',
];

test('česká odpověď (i s anglickým názvem v závorce) se čte česky', () => {
  for (const t of CESKY) assert.equal(jazykTextu(t), 'cs', t);
});

test('celá anglická odpověď se pozná jako anglická', () => {
  for (const t of ANGLICKY) assert.equal(jazykTextu(t), 'en', t);
});

test('výchozí hlasy: česky Antonín, anglicky Ryan', () => {
  assert.equal(HLAS_CS, 'cs-CZ-AntoninNeural');
  assert.equal(vyberHlas(CESKY[0]).jmeno, HLAS_CS);
  assert.equal(vyberHlas(ANGLICKY[0]).jmeno, HLAS_EN);
});

test('hlas z wrangler.toml je Antonín a anglický hlas je nastavený', () => {
  const toml = readFileSync(new URL('../wrangler.toml', import.meta.url), 'utf8');
  assert.match(toml, /^AZURE_HLAS = "cs-CZ-AntoninNeural"/m);
  const en = /^AZURE_HLAS_EN = "([^"]+)"/m.exec(toml);
  assert.ok(en, 'chybí AZURE_HLAS_EN');
  assert.equal(vyberHlas(ANGLICKY[0], { AZURE_HLAS_EN: en[1] }).jmeno, en[1]);
});

test('xml:lang sedí s hlasem a text je escapovaný', () => {
  const cs = ssml('Díl A < díl E & F', { AZURE_HLAS: 'cs-CZ-VlastaNeural' });
  assert.match(cs.ssml, /xml:lang="cs-CZ"><voice name="cs-CZ-VlastaNeural">/);
  assert.match(cs.ssml, /Díl A &lt; díl E &amp; F/);
  const en = ssml(ANGLICKY[1]);
  assert.match(en.ssml, /xml:lang="en-GB"><voice name="en-GB-RyanNeural">/);
});

test('neplatné jméno hlasu v proměnné se nepoužije (nejde do SSML)', () => {
  assert.equal(vyberHlas('Ahoj, tady Pomocník a krmítko.', { AZURE_HLAS: 'x"><audio src="y' }).jmeno, HLAS_CS);
  assert.equal(vyberHlas('Ahoj, tady Pomocník a krmítko.', { AZURE_HLAS: '' }).jmeno, HLAS_CS);
  assert.equal(vyberHlas(ANGLICKY[0], { AZURE_HLAS_EN: 'nesmysl' }).jmeno, HLAS_EN);
});

test('stránka pomocnik/index.html má stejnou funkci jazykTextu jako Worker', () => {
  const html = readFileSync(new URL('../../pomocnik/index.html', import.meta.url), 'utf8');
  const z = /\/\/ \[jazykTextu\]\n([\s\S]*?)\/\/ \[\/jazykTextu\]/.exec(html);
  assert.ok(z, 'v index.html chybí blok // [jazykTextu]');
  const worker = readFileSync(new URL('../src/hlas.js', import.meta.url), 'utf8');
  const w = /export (function jazykTextu\(t\) \{[\s\S]*?\n\}\n)/.exec(worker)[1];
  assert.equal(z[1], w);
});

// ---- celý požadavek /hlas přes Worker s podvrženým Azure a KV ----
const KOD = 'TEST123';
async function sha256(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
}
function kv() {
  const m = new Map();
  return { get: async (k) => m.get(k) ?? null, put: async (k, v) => { m.set(k, v); }, delete: async (k) => { m.delete(k); } };
}
async function zavolej(text, envNavic = {}, azureStatus = 200) {
  const { default: worker } = await import('../src/index.js');
  const odeslano = [];
  const puvodni = globalThis.fetch;
  globalThis.fetch = async (url, init) => {
    odeslano.push({ url: String(url), init });
    return new Response(azureStatus === 200 ? new Uint8Array([0xff, 0xf3]) : 'chyba', { status: azureStatus });
  };
  try {
    const env = { KODY: JSON.stringify({ [await sha256(KOD)]: 'Sada 1' }), POCTY: kv(), AZURE_SPEECH_KEY: 'testovaci', AZURE_REGION: 'swedencentral', AZURE_HLAS: 'cs-CZ-AntoninNeural', ...envNavic };
    const req = new Request('https://pomocnik.example/hlas', { method: 'POST', headers: { Origin: 'https://palmovnik.github.io', 'Content-Type': 'application/json' }, body: JSON.stringify({ kod: KOD, text }) });
    const r = await worker.fetch(req, env, { waitUntil() {} });
    return { r, odeslano };
  } finally { globalThis.fetch = puvodni; }
}

test('/hlas: česká odpověď jde do Azure s Antonínem', async () => {
  const { r, odeslano } = await zavolej(CESKY[0]);
  assert.equal(r.status, 200);
  assert.equal(r.headers.get('Content-Type'), 'audio/mpeg');
  assert.equal(odeslano.length, 1);
  assert.equal(odeslano[0].url, 'https://swedencentral.tts.speech.microsoft.com/cognitiveservices/v1');
  assert.match(odeslano[0].init.body, /<voice name="cs-CZ-AntoninNeural">/);
});

test('/hlas: anglická odpověď jde do Azure s anglickým hlasem', async () => {
  const { r, odeslano } = await zavolej(ANGLICKY[0], { AZURE_HLAS_EN: 'en-GB-RyanNeural' });
  assert.equal(r.status, 200);
  assert.match(odeslano[0].init.body, /xml:lang="en-GB"><voice name="en-GB-RyanNeural">/);
});

test('/hlas: bez klíče 501 (stránka přepne na hlas z telefonu), chyba Azure 502', async () => {
  assert.equal((await zavolej(CESKY[0], { AZURE_SPEECH_KEY: '' })).r.status, 501);
  assert.equal((await zavolej(CESKY[0], {}, 401)).r.status, 502);
});

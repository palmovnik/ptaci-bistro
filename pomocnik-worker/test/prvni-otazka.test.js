// Znamení Janovi při první otázce sady. Nic neposílá ven – Claude API i webhook jsou podvržené.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import worker from '../src/index.js';

const HOOK = 'https://hook.test/x';
const hash = (k) => createHash('sha256').update(k).digest('hex');

function prostredi() {
  const kv = new Map();
  return {
    kv,
    env: {
      ANTHROPIC_API_KEY: 'test', HA_WEBHOOK: HOOK, POVOLENE_PUVODY: 'https://palmovnik.github.io',
      KODY: JSON.stringify({ [hash('AAA')]: 'Sada 1', [hash('BBB')]: 'Sada 2' }),
      POCTY: { get: async (k) => kv.get(k) ?? null, put: async (k, v) => void kv.set(k, v), delete: async (k) => void kv.delete(k) },
    },
  };
}

async function zavolej(env, cesta, telo) {
  const ceka = [];
  const req = new Request('https://w.test' + cesta, { method: 'POST', headers: { Origin: 'https://palmovnik.github.io', 'Content-Type': 'application/json' }, body: JSON.stringify(telo) });
  const r = await worker.fetch(req, env, { waitUntil: (p) => ceka.push(p) });
  await Promise.all(ceka);
  return r;
}
const otazka = (kod) => ({ kod, zpravy: [{ role: 'user', text: 'Tajná otázka dítěte', fotky: [] }] });

function podvrh(t, stavWebhooku) {
  const zpravy = [];
  t.mock.method(globalThis, 'fetch', async (url, init) => {
    if (String(url?.url ?? url) === HOOK) { zpravy.push(JSON.parse(init.body)); return new Response('', { status: stavWebhooku() }); }
    return Response.json({ id: 'm', type: 'message', role: 'assistant', model: 'test', content: [{ type: 'text', text: 'Ahoj' }], stop_reason: 'end_turn', usage: { input_tokens: 1, output_tokens: 1 } });
  });
  return zpravy;
}

test('první otázka sady pošle jednu zprávu, další už ne, jiná sada má svou', async (t) => {
  const zpravy = podvrh(t, () => 200);
  const { env, kv } = prostredi();
  await zavolej(env, '/stav', { kod: 'AAA' });
  assert.equal(zpravy.length, 0, 'pouhé otevření nic neposílá');
  assert.equal((await zavolej(env, '/chat', otazka('AAA'))).status, 200);
  await zavolej(env, '/chat', otazka('AAA'));
  assert.equal(zpravy.length, 1);
  assert.match(zpravy[0].message, /Sada 1/);
  assert.ok(!JSON.stringify(zpravy).includes('Tajná') && !JSON.stringify(zpravy).includes('AAA'), 'bez textu otázky a bez kódu');
  await zavolej(env, '/chat', otazka('BBB'));
  assert.equal(zpravy.length, 2);
  assert.notEqual(zpravy[0].tag, zpravy[1].tag);
  assert.ok(kv.has('u:Sada 1') && kv.has('u:Sada 2'));
});

test('když webhook selže, dítě dostane odpověď a zpráva se zkusí u další otázky', async (t) => {
  let stav = 500;
  const zpravy = podvrh(t, () => stav);
  const { env } = prostredi();
  assert.equal((await zavolej(env, '/chat', otazka('AAA'))).status, 200);
  stav = 200;
  await zavolej(env, '/chat', otazka('AAA'));
  await zavolej(env, '/chat', otazka('AAA'));
  assert.equal(zpravy.length, 2);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import { desataOtazka, mesicniUtrata } from '../src/index.js';

function kv() {
  const m = new Map();
  return { m, get: async (k) => m.get(k) ?? null, put: async (k, v) => { m.set(k, v); }, delete: async (k) => { m.delete(k); } };
}
async function sOdeslanim(fn) {
  const zpravy = [], puvodni = globalThis.fetch;
  globalThis.fetch = async (url, init) => { zpravy.push(JSON.parse(init.body)); return new Response('ok'); };
  try { await fn(); } finally { globalThis.fetch = puvodni; }
  return zpravy;
}

test('10. otázka sady: jedna zpráva, pak už nic a počítadlo se dál nezapisuje', async () => {
  const env = { HA_WEBHOOK: 'https://ha.example/hook', POCTY: kv() };
  const zpravy = await sOdeslanim(async () => { for (let i = 0; i < 15; i++) await desataOtazka(env, 'Sada 1'); });
  assert.equal(zpravy.length, 1);
  assert.match(zpravy[0].message, /Sada 1.*10 otázek/);
  assert.equal(zpravy[0].tag, 'pomocnik-desata-otazka');
  assert.equal(env.POCTY.m.get('c:Sada 1'), '10');
});

test('polovina měsíčního limitu: jedna zpráva za měsíc, bez textů dětí', async () => {
  const env = { HA_WEBHOOK: 'https://ha.example/hook', POCTY: kv(), LIMIT_USD: '50' };
  const zpravy = await sOdeslanim(async () => { for (let i = 0; i < 40; i++) await mesicniUtrata(env, 1); });
  assert.equal(zpravy.length, 1);
  assert.match(zpravy[0].message, /25\.00 \$ z 50 \$/);
  assert.equal(zpravy[0].tag, 'pomocnik-pul-kreditu');
  assert.equal(env.POCTY.m.get(`u:${new Date().toISOString().slice(0, 7)}`), '40');
});

test('bez webhooku se nic neposílá, útrata se dál počítá', async () => {
  const env = { POCTY: kv() };
  const zpravy = await sOdeslanim(async () => { await mesicniUtrata(env, 30); await desataOtazka(env, 'Sada 2'); });
  assert.equal(zpravy.length, 0);
  assert.equal(env.POCTY.m.get(`u:${new Date().toISOString().slice(0, 7)}`), '30');
});

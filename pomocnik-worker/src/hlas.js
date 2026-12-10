// Výběr hlasu pro předčítání (Azure Speech). Česky čte hlas z AZURE_HLAS (Antonín),
// celou anglickou odpověď (Sada PLUS, když se zeptají anglicky) čte anglický hlas AZURE_HLAS_EN –
// český hlas by angličtinu četl s českou výslovností. České odpovědi s anglickým názvem v závorce zůstávají české.
// Funkce jazykTextu() je stejná i v pomocnik/index.html (záložní hlas z telefonu) – test hlídá, že se shodují.

export const HLAS_CS = 'cs-CZ-AntoninNeural';
export const HLAS_EN = 'en-GB-RyanNeural';

// 'en', když je text zjevně anglicky, jinak 'cs' (při pochybnosti česky)
export function jazykTextu(t) {
  const s = String(t || '').toLowerCase();
  const pismen = (s.match(/\p{L}/gu) || []).length;
  if (pismen < 12) return 'cs';
  const hacky = (s.match(/[áčďéěíňóřšťúůýž]/g) || []).length;
  if (hacky / pismen > 0.01) return 'cs';
  const slova = s.match(/\p{L}+/gu) || [];
  const EN = /^(the|and|you|your|is|are|it|to|of|with|this|that|for|on|in|can|do|what|how|first|then|use|screw|hole|drill|feeder|bird|birds|step|look|good|great|yes|no|be|have|will)$/;
  const anglickych = slova.filter((w) => EN.test(w)).length;
  return anglickych >= 2 && anglickych / slova.length >= 0.15 ? 'en' : 'cs';
}

// jméno hlasu z proměnné, jen v bezpečném tvaru (jde do SSML); jinak výchozí
const platnyHlas = (v, vychozi) => (typeof v === 'string' && /^[a-z]{2,3}-[A-Z]{2}-[A-Za-z]+Neural$/.test(v.trim()) ? v.trim() : vychozi);

export function vyberHlas(text, env = {}) {
  const jazyk = jazykTextu(text);
  const jmeno = jazyk === 'en' ? platnyHlas(env.AZURE_HLAS_EN, HLAS_EN) : platnyHlas(env.AZURE_HLAS, HLAS_CS);
  return { jazyk, jmeno, xmlLang: jmeno.split('-').slice(0, 2).join('-') };   // xml:lang podle hlasu, ať spolu sedí
}

const xml = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

export function ssml(text, env = {}) {
  const h = vyberHlas(text, env);
  return { ...h, ssml: `<speak version="1.0" xml:lang="${h.xmlLang}"><voice name="${h.jmeno}"><prosody rate="-4%">${xml(text)}</prosody></voice></speak>` };
}

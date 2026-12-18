#!/usr/bin/env python3
"""Přehled používání Pomocníka po sadách (čte statistiku z Cloudflare KV přes wrangler).

Spuštění:  python3 tools/pomocnik_prehled.py [počet dní, výchozí 30]
Potřebuje přihlášený wrangler (npx wrangler login). Ukazuje jen počty a odhad útraty,
žádné texty otázek ani fotky (Worker je neukládá).
Podezřelé používání → kód zablokuj: odeber ho z soukrome/kody-secret.json a
`npx wrangler secret put KODY < soukrome/kody-secret.json` (v pomocnik-worker/).
"""
import datetime as dt, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WD = os.path.join(ROOT, 'pomocnik-worker')
NS = '5fe23dbf5d094baa8d9513e71b1dc754'
DNI = int(sys.argv[1]) if len(sys.argv) > 1 else 30


def wr(*a):
    r = subprocess.run(['npx', 'wrangler', *a, '--namespace-id', NS, '--remote'], cwd=WD, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr.strip()[-500:])
    return r.stdout


klice = [k['name'] for k in json.loads(wr('kv', 'key', 'list', '--prefix', 's:'))]
od = (dt.date.today() - dt.timedelta(days=DNI)).isoformat()
data = {}
for k in klice:
    _, sada, den = k.rsplit(':', 2) if k.count(':') > 2 else k.split(':')
    if den < od:
        continue
    data.setdefault(sada, {})[den] = json.loads(wr('kv', 'key', 'get', k) or '{}')

if not data:
    print(f'Za posledních {DNI} dní Pomocníka nikdo nepoužil.')
    sys.exit()
print(f'Pomocník – posledních {DNI} dní\n')
print(f"{'Sada':<11}{'dní':>5}{'otevř.':>8}{'dotazů':>8}{'fotek':>7}{'max/den':>9}{'USD':>8}  naposledy (UTC)")
celkem = 0
for sada in sorted(data):
    d = data[sada]
    q = sum(v.get('dotazy', 0) for v in d.values())
    usd = sum(v.get('usd', 0) for v in d.values()); celkem += usd
    posl = max(d)
    print(f"{sada:<11}{sum(1 for v in d.values() if v.get('dotazy')):>5}{sum(v.get('otevreni', 0) for v in d.values()):>8}{q:>8}"
          f"{sum(v.get('fotky', 0) for v in d.values()):>7}{max(v.get('dotazy', 0) for v in d.values()):>9}{usd:>8.2f}  {posl} {d[posl].get('posledni', '')}")
print(f"\nCelkem asi {celkem:.2f} USD. Limit: 400 dotazů na sadu a den, 2000 celkem (wrangler.toml).")
print('Pozor na sadu, která má mnohem víc dotazů než ostatní nebo naráží na denní limit – kód mohl uniknout.')

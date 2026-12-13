# Vlastní kopie (fork)

Ptačí bistro si může postavit kdokoliv. Když si repozitář forkneš, většina funguje hned: návod, šablony a PDF jsou hotové a stačí je vytisknout. Pár věcí ale ukazuje na původní web `palmovnik.github.io/ptaci-bistro` – tady je, co s nimi.

## Stačí jen tisknout?

Pak nemusíš měnit nic. QR kódy se zvuky ptáků vedou na původní web a ten zůstane zapnutý napořád. Jen **Pomocník** (chat) bez vlastního kódu nefunguje – kartičku „Nevíš si rady?“ do krabice nedávej.

Jediné, co zastará, je datum **Ptačí hodinky** (8.–10. 1. 2027) v dopisu a v listu Pro tátu. Najdeš ho v `generator/build.py` (hledej `2027`).

## Chceš vlastní web a QR kódy

Adresa tvého webu bude `https://<tvůj-účet>.github.io/<název-repa>/`.

1. **GitHub Pages:** v nastavení forku zapni Pages z větve `main`, složka `/` (kořen).
2. **QR kódy se zvuky ptáků** (`qr/*.svg`) vedou na `palmovnik.github.io/ptaci-bistro/z/<druh>`. Vygeneruj je znovu se svou adresou, třeba knihovnou `segno`:
   ```python
   import segno
   for sp in ['konadra', 'strakapoud', 'hyl', 'vrabec', 'brhlik', 'modrinka', 'zvonek']:
       segno.make('https://UCET.github.io/REPO/z/' + sp, error='m').save('qr/%s.svg' % sp, scale=1, border=2, dark='#1d2430', xmldecl=False)
   ```
   Pak přegeneruj návod a PDF (viz [VYVOJ.md](VYVOJ.md)).
3. **Když repo přejmenuješ** (jiné než `ptaci-bistro`), oprav cestu `/ptaci-bistro/` v `404.html`, `tools/zvuky.py` (pak ho spusť) a v ikonách v `pomocnik/index.html`.

## Chceš vlastního Pomocníka

Pomocník potřebuje vlastní Cloudflare Worker a vlastní API klíč Anthropic (platíš za něj ty).

| Kde | Co změnit |
|---|---|
| `pomocnik-worker/wrangler.toml` | `POVOLENE_PUVODY` a `OBRAZKY_URL` na tvůj web, `id` u `kv_namespaces` na svůj KV (`npx wrangler kv namespace create POCTY`) |
| `pomocnik-worker/src/index.js` | `WEB` – adresa tvé stránky Pomocníka |
| `pomocnik/index.html` | `API` – adresa tvého Workeru (`…workers.dev`) |
| `tools/pomocnik_kody.py` | `URL` – adresa pro QR na kartičce |
| Tajné hodnoty Workeru | `npx wrangler secret put ANTHROPIC_API_KEY` a `KODY` (kódy sad z `tools/pomocnik_kody.py`). Volitelně `AZURE_SPEECH_KEY` (předčítání hlasem) a `HA_WEBHOOK` (upozornění, když Pomocník nejde). |

Pak `cd pomocnik-worker && npx wrangler deploy` a vytiskni si vlastní kartičky. Kódy sad drž mimo repozitář (složka `soukrome/` je v `.gitignore`).

## Co nikdy neměň v původním repozitáři

Adresy `palmovnik.github.io/ptaci-bistro/z/…` a `…/pomocnik/` jsou vytištěné v QR kódech. V původním repozitáři je nikdo nesmí měnit (viz [CLAUDE.md](../CLAUDE.md)). Ve svém forku si adresy uprav podle návodu výš.

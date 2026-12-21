# Vývoj – Ptačí bistro

Technický popis projektu. Přehled pro čtenáře je v [README.md](../README.md), pravidla pro AI agenty v [CLAUDE.md](../CLAUDE.md).

## Jak projekt funguje

Celý návod i šablony jsou generované čistým Pythonem 3 **bez externích knihoven** (kromě jednorázové přípravy kreseb ptáků `tools/ptaci_priprav.py`, Pillow) (vlastní 3D vektorový SVG renderer v `generator/render3d.py` a společný geometrický model v `generator/model.py`). Podrobná konstrukční pravidla a postup úprav najdeš v **[CLAUDE.md](../CLAUDE.md)**.

Generátory leží ve složce `generator/`. Webový návod `ptaci-bistro.html` zapisují do kořene, tiskové HTML a vektorová PDF do `vystup/`; rastrové kopie k tisku jsou v `tisk/`.

| Soubor | Účel |
| --- | --- |
| `generator/model.py` | Jediný zdroj pravdy pro všechny rozměry, díry, vruty, panty a výstupky |
| `generator/render3d.py` | 3D SVG renderer s řazením ploch a viditelným řešením průniků |
| `generator/kroky.py` | Definice všech 67 stavebních kroků, 3D i 2D obrázků a piktogramů |
| `generator/build.py` | Sestavení kompletního HTML návodu (`ptaci-bistro.html`, `ptaci-bistro-tisk.html`) a samostatných listů (`stitky.html`, `pro-tatu.html`, `karticka.html`, `dopis.html`) |
| `ptaci/`, `generator/birds.py` | Kresby 7 ptáků od Gemini (`ptaci/*.png`) a jejich zmenšeniny pro návod (`ptaci/web/`, připraví `tools/ptaci_priprav.py`) |
| `generator/sablony.py` | Generování 6 tiskových šablon 1 : 1 (`sablony.html` + k tisku `sablony-A4.html` a `sablony-A3.html`) |
| `generator/simulace.py` | Automatická 3D kontrola kolizí, hloubek vrutů, okrajových vzdáleností a shody šablon (120× OK) |
| `generator/style.css` | Vzhled a tiskové styly návodu |
| `film/`, `viewer3d/film.js`, `viewer3d/film-ui.js` | **Hlavní 3D stavby** – film krok za krokem (kamera přiblíží každý krok: pilka, pokosnice, vrtačka, štětec, šroubovák). `film.js` = scéna a scénář, `film-ui.js` = přehrávač s panelem (`prehravac(root, json, { krokZaKrokem, zavrit, hlava })`). Používá ho `/film/`, Pomocník (tlačítko **Stavba**: po každém kroku stojí, dál po ťuknutí) a ukázka pro kamaráda (`/ukazka/` → `pomocnik/#ukazka`). Čte `pomocnik/3d/krmitko.json`; sestavení `cd viewer3d && npm run build:film` → `film/viewer.js`. Rychlé stavění při otevření Pomocníka a tlačítko Přehrát zůstávají ve `viewer.js`. Ptáci a větev jsou kopie bloku PTÁCI 3D z `viewer.js`. |
| `CLAUDE.md` | Instrukce pro AI agenty (Claude / Gemini): pracovní postup, povinné kontroly a konstrukční pravidla |

## Přegenerování a kontrola

```bash
# 1. Vygenerovat šablony, návod a spustit 3D simulaci (120 kontrol, 0 chyb)
python3 generator/sablony.py
python3 generator/build.py
python3 generator/simulace.py | tee generator/simulace-vysledek.txt

# 2. Export návodu do PDF (macOS / Google Chrome)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="vystup/Ptaci-bistro-navod.pdf" \
  "file://$PWD/vystup/ptaci-bistro-tisk.html"

# 3. Export šablon do PDF
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="vystup/Ptaci-bistro-sablony-A4.pdf" \
  "file://$PWD/vystup/sablony-A4.html"   # a stejně A3 (vystup/sablony-A3.html → vystup/Ptaci-bistro-sablony-A3.pdf)

# 4. Štítky, list Pro tátu a kartička (stejně: stitky.html → Ptaci-bistro-stitky.pdf,
#    pro-tatu.html → Ptaci-bistro-pro-tatu.pdf, karticka.html → Ptaci-bistro-karticka.pdf – vše ve vystup/)
# Všechno najednou i s PNG náhledy pro kontrolu: tools/vyrenderuj_kontrolu.sh <dočasná složka>
```

## ⚠️ QR kódy – zvuky ptáků
QR kódy v tištěném návodu vedou na `https://palmovnik.github.io/ptaci-bistro/z/<druh>` (GitHub Pages z větve `main`, kořen). **Nepřejmenovávat účet ani repozitář, nepřepínat repozitář na soukromý, nevypínat Pages a nepřesouvat ani nepřejmenovávat složku `z/` a soubory v ní** – vytištěné QR kódy by přestaly fungovat. Stránky generuje `tools/zvuky.py`, zdroje a licence nahrávek jsou v `z/zdroje.json`.

## Pomocník (chatbot ke stavebnici)
Kartička „Nevíš si rady? 1. Zeptej se táty. 2. Neví si rady ani táta? Zeptej se Pomocníka!“ má QR kód na `https://palmovnik.github.io/ptaci-bistro/pomocnik/#k=<kód sady>`. Dítě nebo táta tam vyfotí rozdělanou práci a zeptá se; Pomocník (Claude Opus 5.5) zná celý text návodu, sám si prohlíží obrázky kroků a odpovídá s obrázkem kroku z návodu (případně s kroužkem na důležitém místě). Odpovídá srozumitelně pro dítě a vysvětlí i proč se to dělá právě tak.

- `pomocnik/` – stránka chatu (GitHub Pages) a obrázky kroků `kroky/NN.webp`. Písmo Rubik je přímo v `pomocnik/pismo/` (ne z Google Fonts – stránka nevolá žádný cizí server kromě Workeru).
- `pomocnik-worker/` – Cloudflare Worker („vrátný“): API klíč jen v jeho šifrovaném úložišti, pouští jen platné kódy sad (uložené jako hash), denní limit na sadu i celkem, brzda 8 dotazů za minutu na sadu a 30 požadavků za minutu z jedné IP adresy (Workers Rate Limiting, `ZAVORA` a `BRZDA_IP` ve `wrangler.toml`), omezení velikosti požadavku i bez hlavičky Content-Length, CORS jen z GitHub Pages, fotky neukládá. Model `claude-opus-5-6` (vyžaduje 30denní uchovávání dat u Anthropicu), `max_tokens` 8000, protože se do něj počítá i přemýšlení. Denní limity se čtou ze statistik `s:<sada>:<den>` (žádná zvláštní počítadla): otázka zapíše do KV jen statistiku a měsíční útratu, předčítání jen statistiku – bezplatný Cloudflare dovolí 1000 zápisů denně a selhaný zápis odpověď nezastaví. Zprávy pro Jana jdou přes `ctx.waitUntil`, takže pomalý Home Assistant nezdrží odpověď. Stránka má CSP – když přibude skript nebo zdroj z jiné adresy, je potřeba ho do ní doplnit. Útratu navíc jistí limit workspace v Anthropic Console.
- `tools/pomocnik.py` – po změně návodu přegeneruje `kontext.js` a obrázky kroků (potřebuje Pillow a PNG z `tools/vyrenderuj_kontrolu.sh`); pak `npx wrangler deploy` v `pomocnik-worker/`.
- `tools/pomocnik_kody.py` – kódy sad a kartičky do `soukrome/` (**v .gitignore – kódy nesmí do veřejného repozitáře**; potřebuje `segno`). Zablokování kódu: smazat ho z `soukrome/kody-secret.json` a znovu `npx wrangler secret put KODY < ../soukrome/kody-secret.json`.
- Předčítání hlasem: Worker (`/hlas`) čte odpovědi neurálním hlasem Azure – česky `AZURE_HLAS` (Antonín), celou anglickou odpověď (Sada PLUS) `AZURE_HLAS_EN` (en-GB Ryan); jazyk pozná `src/hlas.js`, stejná funkce je ve stránce pro záložní hlas z telefonu. Klíč: `npx wrangler secret put AZURE_SPEECH_KEY`. Testy: `cd pomocnik-worker && npm test`.
- Upozornění pro Jana: když Pomocník neodpovídá (došel kredit, nefunguje klíč, přetížení, neočekávaná chyba, limity, Azure), Worker pošle POST `{title, message, tag}` na webhook Home Assistantu (secret `HA_WEBHOOK`, adresa hooks.nabu.casa). Každý druh nejvýš 1× za hodinu, po opravě přijde „✅ … zase funguje“ se stejným tagem. Bez textů dětí a bez kódů. Když sada (nebo všechny dohromady) dnes vyčerpá polovinu denního limitu, přijde jednou za den upozornění „… má dnes za sebou polovinu limitu“ (tag `pomocnik-pul-limitu`). Když sada položí úplně první otázku, přijde jednou zpráva „… položila Pomocníkovi první otázku“ (tag `pomocnik-prvni-otazka`, klíč `prvni:<sada>` v KV bez expirace – smazáním se znamení obnoví). Po 10. otázce sady přijde jednou „… položila už 10 otázek“ (tag `pomocnik-desata-otazka`, počítadlo `c:<sada>`). Worker sčítá odhad útraty za měsíc (`u:<RRRR-MM>`) a při polovině `LIMIT_USD` (měsíční limit workspace v Console, 50 $) pošle jednou za měsíc „… polovinu limitu“ (tag `pomocnik-pul-kreditu`); vyčerpaný limit workspace hlásí jako druh `kredit`. Limity: 400 otázek na sadu a 2000 celkem za den, předčítání 40 000 znaků na sadu (`wrangler.toml`).

⚠️ Adresa `pomocnik/` je vytištěná v QR kódech – **nepřesouvat ani nepřejmenovávat**.

# Instrukce pro AI agenty (Claude / Gemini) – Ptačí bistro

Tento repozitář generuje kompletní obrázkový návod ve stylu stavebnice, tiskové šablony 1 : 1 a 3D geometrickou kontrolu pro dřevěné ptačí krmítko **Ptačí bistro**.

Vše běží na čistém **Pythonu 3 bez externích knihoven** (vlastní 3D SVG renderer; výjimka: `tools/ptaci_priprav.py` potřebuje Pillow a spouští se jen po změně kreseb ptáků) + Google Chrome pro export do PDF.

---

## Mapa projektu

| Soubor | Role |
| --- | --- |
| Kořen repa, `vystup/`, `tisk/` | V kořeni je jen web (`ptaci-bistro.html`, `404.html`, ikony), README, CLAUDE.md a NAKUPNI-SEZNAM.md – nepřidávej tam další soubory. Tiskové HTML a vektorová PDF (`Ptaci-bistro-*.pdf`) jsou ve `vystup/`, rastrové kopie k tisku v `tisk/`. Generátory (Python, CSS) jsou v `generator/`, spouštěj je z kořene (`python3 generator/build.py`). Webové adresy (`z/`, `pomocnik/`, `film/`, `ukazka/`, `ptaci-bistro.html`, `tisk/`) nepřesouvat. |
| `generator/model.py` | **Jediný zdroj pravdy (Single Source of Truth)** pro všechny rozměry, díry, vruty, panty, očka a střešní výstupky (`A–H`, `P`, `STUD_X`, `STUD_D`, `E_SCREW_D`, `PIN_P`, `EYE_D`). |
| `generator/render3d.py` | Vlastní 3D vektorový SVG renderer se skrytými hranami a řazením ploch (`_sep`). |
| `generator/kroky.py` | Definice všech 67 stavebních kroků, 3D i 2D ilustrací, piktogramů nářadí (`STEP_TOOLS`) a krátkých textů. |
| `generator/build.py` | Generátor celého návodu: vytváří `ptaci-bistro.html` (web + nákupní seznam), `pro-tatu.html` (list pro tátu), `karticka.html` (kartička s ptáky na parapet), `dopis.html` (dopis k dárku – Ptačí hodinka je tam, ne na stránce Hotovo), `krabice.html` (polep krabice, samolepka A4 s ořezem 280 × 190), `stitky.html` (štítky na sáčky – jen číslo a název, obsah sáčků je v `PACK` a NAKUPNI-SEZNAM.md), `plus.html` (sada PLUS: strany „Než začneš“ s `TOOLS_PLUS` a „Díly“ bez slunečnice + Pro tátu – vzniká z běžných stránek náhradou) a `ptaci-bistro-tisk.html` (tisk, 54 stran) – vše kromě `ptaci-bistro.html` do `vystup/`. Obsahuje i `TOOLS_INCLUDED`, štítky na sáčky (`labels`) a nákupní seznam (`shop`). |
| `generator/birds.py` | Ptáci pro nauku o ptácích: kresby od Gemini z `ptaci/web/` (CSS třídy `.bi-<druh>-sm/md/lg`, vložené jednou), velikost podle skutečné délky – `birdsp(sp, w, rel)`, `birdscene`, `bimg`; vektorová kresba v SVG je jen záloha. |
| `ptaci/` | 7 kreseb ptáků od Gemini (zdroj, 1600 px, průhledné PNG); `ptaci/web/` = zmenšené PNG (sm/md/lg) a `meta.json`, které čte `birds.py`. |
| `tools/` | `ptaci_priprav.py` (připraví `ptaci/web/`, Pillow), `vyrenderuj_kontrolu.sh` (vše přegeneruje, exportuje PDF a připraví PNG pro kontrolu), `krokove_vyrezy.py` (výřezy kroků). |
| `generator/sablony.py` | Generátor 6 tiskových šablon 1 : 1 (`sablony.html` + k tisku `sablony-A4.html` a `sablony-A3.html`): **D, P, S** na A4 a **A, E, F** na A3. |
| `generator/simulace.py` | Automatická 3D verifikace: kolize dílů, trajektorie a hloubky všech vrutů, okrajové vzdálenosti, nářezový plán spárovky, počty dílů, shoda šablon s modelem. |
| `generator/style.css` | Kompletní vzhled i tiskové styly (`@page` A4 na šířku). |
| `tools/model3d.py`, `viewer3d/` | 3D prohlížeč nahoře v Pomocníkovi: `tools/model3d.py` vyexportuje díly z `model.py` do `pomocnik/3d/krmitko.json` (spustit po každé změně modelu); `viewer3d/viewer.js` (three.js) se sestaví `cd viewer3d && npm install && npm run build` do `pomocnik/3d/viewer.js`. Po otevření stránky se krmítko za asi 6 s samo postaví (tlačítko Přehrát to zopakuje) v pořadí montáže (`sloz` ve viewer.js), pak přiletí ptáci. V Pomocníkovi jsou vidět jen tři tlačítka v pilulce dole uprostřed – **Rozložit**, **3D stavba** a **Celá** (obrazovka) – a víko se otevře ťuknutím na střechu (levé menu je schované CSS, jeho funkce dál používá `[[3d:…]]`). Umí: víko, rozložení, písmena, Vruty (rentgen), **3D stavba** (otevře film stavby krok za krokem z `film/viewer.js` – zdroj `viewer3d/film.js` + `film-ui.js`, `npm run build:film`; stejný film je na `/film/` a v ukázce `/ukazka/`), původní Průběh stavby ve viewer.js (32 etap po krocích návodu: materiál na stole se řeže, vrtá, natírá a skládá – `ETAPY`, `STUL` v `tools/model3d.py`; poslední etapa „Na stromě“ = větev a přilétající ptáci; ptáci sedí i na úvodním 3D – odletí při otevření víka, rozložení nebo Průběhu stavby a vrátí se), Měřit a značku `[[3d:CÍL:stav]]` z Pomocníka (cíle v `tools/model3d.py`, popis v `pomocnik-worker/src/instrukce.js` – měnit obojí spolu). |
| `README.md`, `docs/` | README = krátký přehled pro čtenáře (co to je, odkazy, co potřebuješ, co dostaneš); bez cen, nákupního seznamu a sady PLUS. Repo je projekt pro kohokoliv, ne Janova dokumentace. Co upravit po forku, je v `docs/FORK.md` – při změně adres, QR nebo Workeru ho aktualizuj. Technický popis je v `docs/VYVOJ.md`, záznamy spolupráce a kontrol v `docs/KOLABORACE.md` a `docs/KONTROLY.md`. |
| `NAKUPNI-SEZNAM.md` | Jednoduchý nákupní seznam na **jednu sadu** pro kohokoliv + co patří do kterého sáčku (udržovat v souladu s `build.py`). Bez sady PLUS a bez Janových objednávek – ty jsou v `docs/NAKUP-7-SAD.md` (záznam nákupu 7 sad, čte ho `tools/pomocnik.py`). |

---

## Povinný postup po každé úpravě

Každou změnu v kódu **vždy** dotáhni až k přegenerovaným výstupům a ověření:

### 1. Přegenerování a 3D simulace
```bash
python3 generator/sablony.py && python3 generator/build.py && python3 generator/simulace.py | tee generator/simulace-vysledek.txt
```
- **Tvrdý požadavek:** `simulace.py` musí projít s **0 chybami a 0 varováními** (nesmí vypsat sekci `== CHYBA` ani `== VAROVÁNÍ`; aktuálně 123× `OK`).
- Pokud měníš jakýkoliv rozměr, díru, vrut, výstupek nebo šablonu, přidej/uprav odpovídající kontrolu i v `simulace.py`.

### 2. Export do PDF (bez záhlaví a zápatí)
```bash
# Návod (54 stran, A4 na šířku)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="vystup/Ptaci-bistro-navod.pdf" \
  "file://$PWD/vystup/ptaci-bistro-tisk.html"

# Štítky na sáčky (samostatně – do návodu nepatří)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="vystup/Ptaci-bistro-stitky.pdf" \
  "file://$PWD/vystup/stitky.html"

# List „Pro tátu – přečti první“ (samostatně)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="vystup/Ptaci-bistro-pro-tatu.pdf" \
  "file://$PWD/vystup/pro-tatu.html"

# Kartička s ptáky na parapet (samostatně, 2× A5 na A4 – na tvrdší papír, do sáčku 7)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="vystup/Ptaci-bistro-karticka.pdf" \
  "file://$PWD/vystup/karticka.html"

# Šablony 1 : 1 (6 listů: D, P, S na A4; A, E, F na A3)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="vystup/Ptaci-bistro-sablony-A4.pdf" \
  "file://$PWD/vystup/sablony-A4.html"   # a stejně A3 (vystup/sablony-A3.html → vystup/Ptaci-bistro-sablony-A3.pdf)
```
*(Na Linuxu použij `google-chrome` nebo `chromium` se stejnými přepínači.)*

### 3. Vizuální kontrola změněných stránek PDF
Nikdy nevěř jen tomu, že skript doběhl bez chyby. Po změně layoutu, CSS, 2D/3D grafiky nebo šablon vyrenderuj dotčené stránky PDF do PNG (do dočasného adresáře mimo repozitář, např. `/tmp/`) a vizuálně je zkontroluj:
- Na macOS (nativní `PDFKit` přes Swift):
  ```bash
  swift -e '
  import PDFKit; import AppKit
  let doc = PDFDocument(url: URL(fileURLWithPath: "vystup/Ptaci-bistro-navod.pdf"))!
  for p in [2, 40] {
      let page = doc.page(at: p - 1)!; let r = page.bounds(for: .mediaBox)
      let sz = NSSize(width: r.width * 1.6, height: r.height * 1.6)
      let img = NSImage(size: sz); img.lockFocus()
      NSColor.white.set(); NSRect(origin: .zero, size: sz).fill()
      let ctx = NSGraphicsContext.current!.cgContext
      ctx.scaleBy(x: 1.6, y: 1.6); page.draw(with: .mediaBox, to: ctx); img.unlockFocus()
      let rep = NSBitmapImageRep(data: img.tiffRepresentation!)!
      try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "/tmp/p\(p).png"))
  }'
  ```
- Na Linuxu: `pdftoppm -png -r 150 -f 2 -l 2 vystup/Ptaci-bistro-navod.pdf /tmp/p`
- Kontroluj: přetékání textu, srážky popisků a šipek, zarovnání seznamů, správné překryvy v 3D renderu a počet stran (návod 54 stran, šablony 6 stran).

---

## Nauka o ptácích
- Úvodní strana „Proč stavíme Ptačí bistro“ + před každou fází samostatná stránka **Ptačí přestávka** (`CARDS`, `BIRD_SIZE`, `cardpage` v `build.py`, kresby v `birds.py`). Jeden pták na fázi, 3 krátké řádky (jak ho poznáš, zajímavost, u krmítka). Fakta držet ověřená a stručná; všech 7 druhů je i na samostatné kartičce na parapet (`karticka.html`, sáček 7), aby děti nemusely trhat návod.
- Měrky na vrták 1 : 1 (`gauge` v `kroky.py`, kroky 7, 16, 60) platí jen při tisku na 100 % – měřítko 1 mm = 100/297 cqw jako u vrutů na straně Díly.

## Konstrukční pravidla a známé pasti

1. **Rozměry měň jen v `model.py`:**
   - Nikdy nepiš rozměry natvrdo jen do textů v `kroky.py` nebo do souřadnic v `sablony.py`. Všechny souřadnice děr, výstupků a šablon musí vycházet z `model.py` (a `simulace.py` ověřuje, že šablony přesně odpovídají 3D modelu).
2. **Nářezový plán na jednu spárovku (`18 × 300 × 1200 mm`):**
   - Všech 5 desek (`A`, `E`, `F`, `2× D`) se musí vejít na jednu desku `300 × 1200 mm` příčnými řezy (pás D pak podélně na 2× 130) včetně prořezu pily. Ověřuje `simulace.py`.
3. **Přesah střechy proti dešti:**
   - `E = 300 × 185 mm`, `F = 300 × 170 mm` — okapové hrany přesahují vně půdorysu dna `A` (`220 mm`), aby voda kapala mimo podestu, a zároveň jsou asi 65 mm nad lištami, aby se ptáci na liště vešli pod okap (delší střecha je moc nízko).
4. **Okrajové vzdálenosti vrutů a oček:**
   - Vruty `3,5 × 40` ze střechy `E` do horní hrany štítů `D` (`E_SCREW_D = [58, 95]`) musí držet bezpečnou vzdálenost od zadní hrany štítu (aktuálně 10,55 mm na osu vrutu), aby dřevo neprasklo.
   - Všechny 4 hlavy vrutů ve střeše `E` musí být schované přesně pod krajními výstupky (`STUD_D` a `E_SCREW_D` jsou provázané).
   - Očka na zavěšení v bocích `E` jsou `EYE_D = 12 mm` od horní hrany, skoro nad těžištěm. **Neposouvat zpět na 25 mm** – první stavitelé hlásili křivé krmítko a výpočet dává předek asi o 2 cm níž. `simulace.py` počítá těžiště z hmotností dílů a hlídá náklon do 2°.
   - Vruty jsou obyčejné nerez A2 (3,5 × 30 zápustné jen do lišt, 3,5 × 40 zápustné dno → štíty a střecha → štíty, 3 × 16 půlkulaté). Čtyřicítka do lišty nesmí, vylezla by ven (`SCR_LIST`, `SCR_STIT` v `model.py`). Prvních 7 sad má všude 3,5 × 30 a tištěný návod s očky 2,5 cm od hrany. **Předvrtává se ø2 každý vrut** (lišty, spodek štítů, střecha → štíty, plexi, panty, očka) – smrk je náchylný k praskání a desky jsou tenčí než 7d. `simulace.py` (tabulka `JOINTS`) porovnává vzdálenosti s EN 1995-1-1 tab. 8.2 a odchylky vypisuje jako INFO s důvodem.
5. **Barevný kód vrtáků a struktura úvodu:**
   - V celém návodu i šablonách platí jednotný barevný kód vrtáků: **`ø2` = zelená (`#1E8A3A`)**, **`ø4` = červená (`#C8102E`, dřevo i plexi)**, **`ø8` = modrá (`#0B5CAD`)**. Platí shodně pro křížky na šablonách (`sablony.py`), popisky u vrtačky (`kroky.py` / `DIA_COL`) i barevné proužky na ikonách vrtáků na str. 3 (`build.py`).
   - Rozdělení úvodních stran: **str. 2 = Proč stavíme** (nauka o ptácích), **str. 3 = nářadí a pomůcky** (v balení + půjč si od táty, pravidla, sáčky, legenda), **str. 4 = díly, kování a materiál v krabici**.
6. **Přesné měřítko 1 : 1:**
   - V `sablony.py` pracuj v milimetrech, zachovej kontrolní pravítko `100 mm` a minimální okraj čar střihu `≥ 5 mm` od okraje papíru na každém listu.
   - Na straně „Díly“ v `build.py` jsou siluety vrutů 1 : 1 — neměň tiskové měřítko ani velikost stránky A4.
7. **3D řazení ploch v `render3d.py`:**
   - **Nepoužívej `post=True`** na prvky, které mají být z některých úhlů zakryté jiným dílem (např. panty a hlavy jejich vrutů — jinak v krocích 66–67 prosvítají skrz střechu `E`).
   - Když dva 3D objekty způsobují chybu řazení, zkontroluj, zda se geometricky neprotínají — oddělení o zlomek milimetru (např. zvednutí kloubu pantu a hlav vrutů nad povrch plechu) problém vyřeší čistě.
8. **Synchronizace obsahu balení a nákupního seznamu:**
   - Když změníš materiál, nářadí nebo počty dílů, aktualizuj všechna 4 místa:
     1. `build.py` (`TOOLS_INCLUDED`, `tools`, `labels`, `shop`),
     2. `kroky.py` (`STEP_TOOLS` a dotčené kroky),
     3. `NAKUPNI-SEZNAM.md`,
     4. `simulace.py` (počty vrutů/dílů v balení).
9. **Styl návodu a čistota repozitáře:**
   - Piš česky, stručně, věcně a srozumitelně (obrázkový styl stavebnice: krátké věty, jasné piktogramy, bez dlouhých odstavců).
   - Negeneruj černobílou verzi návodu — udržujeme pouze barevné PDF a HTML.
   - Do gitu necommituj dočasné PNG náhledy, `__pycache__` ani poznámkové soubory.

## ⛔ VYTIŠTĚNÉ ADRESY SE NESMÍ NIKDY ZMĚNIT
QR kódy jsou už vytištěné v návodech a na kartičkách. **Nikdo a nikdy** nesmí změnit adresy, na které vedou – ani „jen dočasně“, ani kvůli úklidu, refaktoru nebo přejmenování:
- `https://palmovnik.github.io/ptaci-bistro/z/<druh>` (zvuky ptáků) – i názvy souborů `<druh>` ve složce `z/`,
- `https://palmovnik.github.io/ptaci-bistro/pomocnik/#k=<kód>` (Pomocník) – i parametr `#k=`, jeho čtení v `pomocnik/index.html` a samotné **kódy sad** (`soukrome/pomocnik-kody.json` neregenerovat, kódy jen přidávat nebo blokovat).
Tedy: nepřejmenovávat účet `palmovnik` ani repozitář `ptaci-bistro`, nepřepínat ho na soukromý, nevypínat GitHub Pages ani neměnit jejich zdroj (větev `main`, kořen), nepřesouvat `z/` ani `pomocnik/`. Nové stránky přidávat jen vedle, staré adresy musí dál fungovat.

## ⚠️ QR kódy – zvuky ptáků
QR kódy v tištěném návodu vedou na `https://palmovnik.github.io/ptaci-bistro/z/<druh>` (GitHub Pages z větve `main`, kořen). **Nepřejmenovávat účet ani repozitář, nepřepínat repozitář na soukromý, nevypínat Pages a nepřesouvat ani nepřejmenovávat složku `z/` a soubory v ní** – vytištěné QR kódy by přestaly fungovat. Stránky generuje `tools/zvuky.py`, zdroje a licence nahrávek jsou v `z/zdroje.json`.

## ⚠️ Pomocník (chatbot)
QR kódy na kartičkách „Nevíš si rady?“ vedou na `https://palmovnik.github.io/ptaci-bistro/pomocnik/#k=<kód>` – složku `pomocnik/` nepřesouvat ani nepřejmenovávat. **Kódy sad jsou tajné:** leží jen v `soukrome/` (v `.gitignore`), nikdy je necommituj ani nevkládej do souborů v repozitáři. Po změně textů nebo obrázků kroků spusť `tools/pomocnik.py` a nasaď Worker (`pomocnik-worker/`, `npx wrangler deploy`). Popis je v docs/VYVOJ.md.

## Fork
Kdo si repozitář forkne, musí upravit adresy QR kódů, GitHub Pages a Pomocníka (Worker, API, kódy sad). Úplný seznam je v `docs/FORK.md` – když přidáš další místo s adresou `palmovnik.github.io`, doplň ho tam.

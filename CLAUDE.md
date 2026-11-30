# Instrukce pro AI agenty (Claude / Gemini) – Ptačí bistro

Tento repozitář generuje kompletní obrázkový návod ve stylu stavebnice, tiskové šablony 1 : 1 a 3D geometrickou kontrolu pro dřevěné ptačí krmítko **Ptačí bistro** (určené pro 9letého stavitele + tátu).

Vše běží na čistém **Pythonu 3 bez externích knihoven** (vlastní 3D SVG renderer) + Google Chrome pro export do PDF.

---

## Mapa projektu

| Soubor | Role |
| --- | --- |
| `model.py` | **Jediný zdroj pravdy (Single Source of Truth)** pro všechny rozměry, díry, vruty, panty, očka a střešní výstupky (`A–H`, `P`, `STUD_X`, `STUD_D`, `E_SCREW_D`, `PIN_P`, `EYE_D`). |
| `render3d.py` | Vlastní 3D vektorový SVG renderer se skrytými hranami a řazením ploch (`_sep`). |
| `kroky.py` | Definice všech 56 stavebních kroků, 3D i 2D ilustrací, piktogramů nářadí (`STEP_TOOLS`) a krátkých textů. |
| `build.py` | Generátor celého návodu: vytváří `ptaci-bistro.html` (web + nákupní seznam) a `ptaci-bistro-tisk.html` (tisk, 36 stran). Obsahuje i `TOOLS_INCLUDED`, štítky na sáčky (`labels`) a nákupní seznam (`shop`). |
| `sablony.py` | Generátor 6 tiskových šablon 1 : 1 (`sablony.html`): **D, P, S** na A4 a **A, E, F** na A3. |
| `simulace.py` | Automatická 3D verifikace: kolize dílů, trajektorie a hloubky všech vrutů, okrajové vzdálenosti, nářezový plán spárovky, počty dílů, shoda šablon s modelem. |
| `style.css` | Kompletní vzhled i tiskové styly (`@page` A4 na šířku). |
| `NAKUPNI-SEZNAM.md` | Samostatný nákupní seznam a rozdělení do 7 sáčků (udržovat v souladu s `build.py`). |

---

## Povinný postup po každé úpravě

Každou změnu v kódu **vždy** dotáhni až k přegenerovaným výstupům a ověření:

### 1. Přegenerování a 3D simulace
```bash
python3 sablony.py && python3 build.py && python3 simulace.py | tee simulace-vysledek.txt
```
- **Tvrdý požadavek:** `simulace.py` musí projít s **0 chybami a 0 varováními** (nesmí vypsat sekci `== CHYBA` ani `== VAROVÁNÍ`; aktuálně 100× `OK`).
- Pokud měníš jakýkoliv rozměr, díru, vrut, výstupek nebo šablonu, přidej/uprav odpovídající kontrolu i v `simulace.py`.

### 2. Export do PDF (bez záhlaví a zápatí)
```bash
# Návod (36 stran, A4 na šířku)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="Ptaci-bistro-navod.pdf" \
  "file://$PWD/ptaci-bistro-tisk.html"

# Šablony 1 : 1 (6 listů: D, P, S na A4; A, E, F na A3)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="Ptaci-bistro-sablony.pdf" \
  "file://$PWD/sablony.html"
```
*(Na Linuxu použij `google-chrome` nebo `chromium` se stejnými přepínači.)*

### 3. Vizuální kontrola změněných stránek PDF
Nikdy nevěř jen tomu, že skript doběhl bez chyby. Po změně layoutu, CSS, 2D/3D grafiky nebo šablon vyrenderuj dotčené stránky PDF do PNG (do dočasného adresáře mimo repozitář, např. `/tmp/`) a vizuálně je zkontroluj:
- Na macOS (nativní `PDFKit` přes Swift):
  ```bash
  swift -e '
  import PDFKit; import AppKit
  let doc = PDFDocument(url: URL(fileURLWithPath: "Ptaci-bistro-navod.pdf"))!
  for p in [2, 36] {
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
- Na Linuxu: `pdftoppm -png -r 150 -f 2 -l 2 Ptaci-bistro-navod.pdf /tmp/p`
- Kontroluj: přetékání textu, srážky popisků a šipek, zarovnání seznamů, správné překryvy v 3D renderu a počet stran (návod 36 stran, šablony 6 stran).

---

## Konstrukční pravidla a známé pasti

1. **Rozměry měň jen v `model.py`:**
   - Nikdy nepiš rozměry natvrdo jen do textů v `kroky.py` nebo do souřadnic v `sablony.py`. Všechny souřadnice děr, výstupků a šablon musí vycházet z `model.py` (a `simulace.py` ověřuje, že šablony přesně odpovídají 3D modelu).
2. **Nářezový plán na jednu spárovku (`18 × 400 × 800 mm`):**
   - Všech 5 desek (`A`, `E`, `F`, `2× D`) se musí vejít na jednu desku `400 × 800 mm` včetně prořezu pily. Ověřuje `simulace.py`.
3. **Přesah střechy proti dešti:**
   - `E = 300 × 158 mm`, `F = 300 × 140 mm` — okapové hrany musí přesahovat vně půdorysu dna `A` (`220 mm`), aby voda kapala mimo podestu.
4. **Okrajové vzdálenosti vrutů a oček:**
   - Vruty `4,5 × 40` ze střechy `E` do horní hrany štítů `D` (`E_SCREW_D = [58, 95]`) musí držet bezpečnou vzdálenost od zadní hrany štítu (aktuálně 10,55 mm na osu vrutu), aby dřevo neprasklo.
   - Všech 4 hlavy vrutů ve střeše `E` musí být schované přesně pod krajními výstupky (`STUD_D` a `E_SCREW_D` jsou provázané).
   - Očka na zavěšení v bocích `E` jsou `EYE_D = 15 mm` od horní hrany.
5. **Přesné měřítko 1 : 1:**
   - V `sablony.py` pracuj v milimetrech a zachovej kontrolní pravítko `100 mm` na každém listu.
   - Na straně „Díly“ v `build.py` jsou siluety vrutů 1 : 1 — neměň tiskové měřítko ani velikost stránky A4.
6. **3D řazení ploch v `render3d.py`:**
   - **Nepoužívej `post=True`** na prvky, které mají být z některých úhlů zakryté jiným dílem (např. panty a hlavy jejich vrutů — jinak v krocích 51–52 prosvítají skrz střechu `E`).
   - Když dva 3D objekty způsobují chybu řazení, zkontroluj, zda se geometricky neprotínají — oddělení o zlomek milimetru (např. zvednutí kloubu pantu a hlav vrutů nad povrch plechu) problém vyřeší čistě.
7. **Synchronizace obsahu balení a nákupního seznamu:**
   - Když změníš materiál, nářadí nebo počty dílů, aktualizuj všechna 4 místa:
     1. `build.py` (`TOOLS_INCLUDED`, `tools`, `labels`, `shop`),
     2. `kroky.py` (`STEP_TOOLS` a dotčené kroky),
     3. `NAKUPNI-SEZNAM.md`,
     4. `simulace.py` (počty vrutů/dílů v balení).
8. **Styl návodu a čistota repozitáře:**
   - Piš česky, stručně, věcně a srozumitelně pro 9leté dítě (obrázkový styl stavebnice: krátké věty, jasné piktogramy, bez dlouhých odstavců).
   - Negeneruj černobílou verzi návodu — udržujeme pouze barevné PDF a HTML.
   - Do gitu necommituj dočasné PNG náhledy, `__pycache__` ani poznámkové soubory.

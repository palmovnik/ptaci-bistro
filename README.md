# Ptačí bistro

Dřevěné ptačí krmítko se zásobníkem, otevírací střechou na pantech a střešními výstupky ve stylu kostkové stavebnice — připravené jako dárek pro stavitele (8+ a táta) s kompletním obrázkovým návodem krok za krokem, vrtacími šablonami 1 : 1 a 3D geometrickou simulací.

## Hotové soubory k použití

- **[Ptaci-bistro-navod.pdf](Ptaci-bistro-navod.pdf)** — kompletní barevný návod (36 stran, 56 kroků, seznam dílů 1 : 1, štítky na 7 sáčků).
- **[Ptaci-bistro-sablony.pdf](Ptaci-bistro-sablony.pdf)** — 6 tiskových šablon v měřítku 1 : 1 (D, P, S na A4; A, E, F na A3).
- **[NAKUPNI-SEZNAM.md](NAKUPNI-SEZNAM.md)** — nákupní seznam s cenami, rozměry přířezů a rozdělením do 7 sáčků.
- **[ptaci-bistro.html](ptaci-bistro.html)** — interaktivní webová verze návodu včetně nákupního seznamu pro dárce.

## Základní parametry krmítka

- **Rozměry:** základna 300 × 220 mm, střecha 300 × 158 mm (E) + 300 × 140 mm (F) s přesahem mimo podestu, výška cca 210 mm.
- **Materiál:** vše vyjde z jedné smrkové spárovky 18 × 400 × 800 mm, jednoho hranolku 20 × 20 × 2000 mm, kulatiny ø20 × 1000 mm, akrylátového plexi 3 mm a nerezových vrutů A2.
- **Zásobník:** objem cca 3,5 l (~1,5 kg slunečnice), snadné dosypávání otevíracím víkem na pantech zajištěným bukovým kolíkem.
- **Stavba:** rozdělená do 7 očíslovaných sáčků (celkem 56 kroků, 83 dílů, cca 8 hodin práce ideálně přes dva víkendy).

## Tisk

- **Návod (`Ptaci-bistro-navod.pdf`):** tiskni na **A4 na šířku**, měřítko **100 %** (ne „přizpůsobit stránce“, aby seděla měřítka vrutů 1 : 1), oboustranně s přetáčením po **kratší straně**. Pěkně vypadá na matném papíře 160 g.
- **Šablony (`Ptaci-bistro-sablony.pdf`):** tiskni vždy na **100 %** — listy **D, P, S** na **A4** a listy **A, E, F** na **A3**. Na každém listu je kontrolní pravítko 100 mm k přeměření po tisku.

## Jak projekt funguje

Celý návod i šablony jsou generované čistým Pythonem 3 **bez externích knihoven** (vlastní 3D vektorový SVG renderer v `render3d.py` a společný geometrický model v `model.py`).

| Soubor | Účel |
| --- | --- |
| `model.py` | Jediný zdroj pravdy pro všechny rozměry, díry, vruty, panty a výstupky |
| `render3d.py` | 3D SVG renderer s řazením ploch a viditelným řešením průniků |
| `kroky.py` | Definice všech 56 stavebních kroků, 3D i 2D obrázků a piktogramů |
| `build.py` | Sestavení kompletního HTML návodu (`ptaci-bistro.html`, `ptaci-bistro-tisk.html`) |
| `sablony.py` | Generování 6 tiskových šablon 1 : 1 (`sablony.html`) |
| `simulace.py` | Automatická 3D kontrola kolizí, hloubek vrutů, okrajových vzdáleností a shody šablon |
| `style.css` | Vzhled a tiskové styly návodu |
| `CLAUDE.md` | Instrukce pro AI agenty (Claude / Gemini): pracovní postup, povinné kontroly a konstrukční pravidla |

## Přegenerování a kontrola

```bash
# 1. Vygenerovat šablony, návod a spustit 3D simulaci (100 kontrol, 0 chyb)
python3 sablony.py
python3 build.py
python3 simulace.py | tee simulace-vysledek.txt

# 2. Export návodu do PDF (macOS / Google Chrome)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="Ptaci-bistro-navod.pdf" \
  "file://$PWD/ptaci-bistro-tisk.html"

# 3. Export šablon do PDF
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="Ptaci-bistro-sablony.pdf" \
  "file://$PWD/sablony.html"
```

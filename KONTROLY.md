# Přehled kontrol – Ptačí bistro (stav 4. 12. 2026, v187)

Co bylo zkontrolováno, kým a kolikrát. Kontroloři: Claude (sám), nezávislí pomocníci na Opusu (každé kolo 3–5 různých pohledů), Gemini (KOLABORACE.md). Kolo „čisté“ = nikdo nenašel chybu.

## 1. Stavební kroky (1–67)
- Každý krok: obrázek × text × model.py, box dílů, box NÁŘADÍ, „Všimni si“, štítek S TÁTOU, odkazy „krok N“.
- Každá dvojice sousedních kroků (návaznost stavu dílu, poloha na stole, co je přilepené / sundané).
- Pravidla: 1 krok = 1 úkon, rámeček N× (text neopakuje počet ani jednorázový úkon), stop-věta u každého šroubování, barvy vrtáků ø2 / ø4 / ø8.
- Proveditelnost: hloubky předvrtání vs. délka vrtáku ø2, vrtačka vs. stůl (kroky 38–42, 47, 49), kdo co drží, odkud se dívat (krok 60).
- Kola: 1–6 (3 kontroloři), po předvrtání 2 ověřovací kola, v163, kolo B. Poslední stav: kroky 1–33 čisté (2× za sebou), kroky 34–67 čisté až na drobnost v kroku 55 (opraveno).

## 2. Konstrukce a geometrie
- `simulace.py`: 120× OK, 0 chyb, 0 varování – kolize dílů, dráhy a hloubky všech vrutů, okrajové vzdálenosti, nářezový plán spárovky (792 mm + 6 odřezků), šablony 1 : 1 = model, počty dílů v balení.
- Výška okapu nad lištou (ptáci se vejdou): střecha zkrácena na E 185 / F 170 → 65–67 mm, přesah za dno 21–23 mm.
- Štípání dřeva: rešerše EN 1995-1-1 (čl. 8.3.1.2, tab. 8.2, 8.7, 10.4.5), smrk = dřevo náchylné k štípání → předvrtává se ø2 každý vrut (36 dírek). Tabulka `JOINTS` v simulaci porovnává vzdálenosti s normou, odchylky vypisuje s důvodem.
- Očka: 25 mm od horní hrany E (≥ 7d), náklon krmítka ~4°.
- Vruty: SPAX / WIROX / Eurotec / samovrtné do oceli posouzeny a zamítnuty; obyčejné nerez A2 + předvrtání.

## 3. Tisk
- Formáty stran všech PDF (návod 54× A4 na šířku, šablony D A4 na výšku, A/E/F A3, P/S A4 na šířku, štítky 2×, Pro tátu 2×, kartička).
- Měřítko 1 : 1 změřené v PDF: měrky kroky 7 / 16 / 60 (8 / 27 / 58 mm), vruty na str. 4, kontrolní pruhy 100 mm na všech šablonách.
- Okraje šablon ≥ 5 mm, nic se neořízne; pás pro děrování vazby nahoře.
- Pokyny k tisku (jednostranně, kroužková vazba na horní dlouhé straně, 100 %, strany šablon na A4 / A3) – stejné v build.py, README, NAKUPNI-SEZNAM, Pro tátu.

## 4. Soulad výstupů
- Štítky sáčků × NAKUPNI-SEZNAM × strana Díly × STEP_TOOLS × simulace × nákupní seznam na webu.
- Souhrn nákupu pro 5 sad (vruty 105 / 90, materiál, sáčky, dózy, vrtáky, krabice), ceny (~2 000 Kč).
- Balení: v každé fázi je v otevřeném sáčku vše potřebné; „Ze sáčku 1 / Z krabice“ sedí s kroky.
- Nářadí z domova shodně na str. 3, v NAKUPNI, na webu a v Pro tátu.
- Počty stran / kroků / dílů všude (54 / 67 / 86).

## 5. Ostatní strany a listy
- Obálka, Proč stavíme, Než začneš, Díly, 7 ptačích přestávek (fakta, velikosti, QR kódy dekódovány z PDF → vlastní stránka se zvukem správného druhu na palmovnik.github.io/ptaci-bistro/z/…, nahrávky CC BY-SA z Wikimedia Commons, autor uveden), Hotovo, Ptačí deník, Diplom.
- Kartička na parapet (poznávací znaky 7 druhů ověřeny), Pro tátu (plán 4 dnů po krocích, rychlé záchrany; 2. strana S malým dítětem 4–6 let: táta může předem fáze 1–2, spolu od kroku 21), štítky na dózy.
- Ptačí hodinka – termín 8.–10. ledna 2027 (potvrdil Jan).
- Česká typografie (nedělitelné mezery, pomlčky, uvozovky, „ד, jednotky), sazba (přetékání, srážky, prázdná místa, čísla stran bez děr).

## 6. Dokumentace
- README, CLAUDE.md, NAKUPNI-SEZNAM.md – aktuální počty, výstupy, exporty, pravidla.

## 7. Gemini
- v151 (měrky, kartička), v163 („0 blokujících chyb, připraveno k tisku“), návrhy převzaty.

## 8. Kolo B (5 pohledů) a audit pokrytí
- Kroky 1–33 čisté, kroky 34–67 jedna drobnost (krok 55), tisk a soulad čisté, balení a nákup 3 drobnosti, „čerstvé oči“ (táta-nekutil staví v hlavě celý návod) 2 nálezy – vše opraveno.
- Grafika zblízka: ptáci nahrazeni kresbami od Gemini (`ptaci/`, příprava `tools/ptaci_priprav.py`), poznávací znaky všech 7 druhů ověřeny (koňadra překreslena kvůli chybějící kravatě), použité ve všech místech (obálka, lišta postupu, str. 2, ptačí přestávky, Hotovo, diplom, kartička). Plaketka S TÁTOU s větším okrajem, rámečky „Všimni si“ nezakrývají obrázky.
- Audit pokrytí (nezávislý kontrolor): doplněny pokyny k tisku (skutečná velikost, bílý okraj OK), teplota při natírání a lepení, záchrana zlomeného kolíku.
- Nosnost (výpočet, EN 1995 vzorec pro vytažení vrutu): dno visí na 4 vrutech do čela štítů (10 mm závitu) – únosnost řádově stovky N na vrut, zatížení plného krmítka ~35 N celkem → rezerva > 10×.

## 9. Kola D–J: grafika zblízka (9 pomocníků po dlaždicích ~360 dpi) + Gemini přísně
- Každé kolo: všech 54 stran, 6 šablon, štítky, Pro tátu, kartička; sousední kroky po dvojicích; nálezy opraveny a znovu ověřeny na výřezech.
- Kolo D (v171) 50+ nálezů → E/F (v174) 2 vážné (dírky 53/54, vruty přes kotoučky) → G (v175) 1 (krok 26) → H (v176) 1 (zrní 66) → I (v177) 0 v kategorii A → J (v178) 0 v kategorii A, 2 nejasnosti opraveny ve v179.
- v180–v186 (Janovy připomínky 4. 12.): šipky mají mezeru na obou koncích (render3d, díra–mezera–šipka–mezera–vrut), 41/42 svisle zespodu, 50/54 vruty dál, 52 páska z boku štítu, 65 dotáhnout vrut, 66 víko překlopené na střechu, dopis k dárku (samostatný list, Ptačí hodinka přesunuta z Hotovo), diplom „Stavitel / Pomocník – táta“, štítek barvy „Neřeď“. Kolo K (3 Opus pomocníci): krátké šipky 34–36, 42, 53 prodlouženy, číslování po vložení dopisu opraveno. Zbývá C: 57/58 zdvojené šipky, 65 čtvrtá šipka šikmo zprava (záměr – svisle by vedla přes kotouček), 66 krátká šedá šipka kolíku.
- v187 (balení): hranolek předřezaný na 2× 50 cm (kroky 5–6, díly, štítky, simulace), krabice 600 × 400 × 300 s polepem (krabice.html), sáčky = neprůhledné kraft doypacky, štítky dóz na 6 sad.
- Gemini: v176, v177, v178 „0 chyb“ (krok 59 a štítek C v kroku 33 našel navíc – opraveno).
- Plané poplachy ověřené výpočtem: barva štítu v kroku 42, víko na obálce (zepředu je E), spodní vruty E trefí štít (okraj 10,6 mm), šablona S v kroku 38.
- Zbývá jen kosmetika (C) z kola J – nemá vliv na stavbu: velikost ikony vrtačky v kroku 49, poloha pilky v kroku 6, odstín hlav vrutů v kroku 59 vs. 64, šňůra k zadnímu očku v kroku 67 přes roh 1–2 mm, dírka očka na obrysu v kroku 53, odstín dírek pod modrým pruhem v krocích 39/42, páska u odřezku v kroku 44, poloha dírky v kroku 18, mezera nad číslem str. 4, barva pásky na štítech v kroku 26.

## Otevřené – ověří jen skutečná stavba a tisk (testovací kus)
- Testovací tisk: pravítkem pruh 100 mm na šablonách (i svisle obrys A 300 × 220), měrky v krocích 7, 16, 60, vrut na str. 4; že se netisklo zmenšeně; vazba nahoře nezasahuje do textu; QR kódy naskenovat z papíru (iOS i Android); barvy ø2 / ø4 / ø8 rozlišitelné.
- Prototyp: celá stavba podle vytištěného návodu se stopkami (časy fází), kropení plného krmítka (zatékání u hřebene), jestli zrní vytéká pod plexi a nevysype se, 2–3 týdny venku (rez oček a pantů, uzly šňůry, kotoučky).
- Bezpečnostní list lepidla Mamut (oddíl 2, H317?) a atest EN 71-3 u tónované barvy – ověřit na obalu.
- Vyřešeno: pilka s pokosnicí a 3× vrták HSS ø2 jsou v balení.
- Web na mobilu (viewport) – jen pro dárce, ne pro děti.

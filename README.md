# <img src="ikona.svg" width="44" align="top" alt=""> Ptačí bistro

Dřevěné krmítko pro ptáky jako dárková stavebnice. Dítě (6–12 let) ho s tátou postaví podle obrázkového návodu krok za krokem – v krabici je materiál předřezaný a rozdělený do sáčků. Lišty a kotoučky si dítě uřízne samo.

![Návod Ptačí bistro a hotové krmítko](docs/img/hero.jpg)

## Podívej se

<a href="https://palmovnik.github.io/ptaci-bistro/film/"><img src="docs/img/stavba.gif" width="600" alt="3D film: krmítko se postaví krok za krokem – řezání, vrtání, natírání a skládání"></a>

- **[Návod na webu](https://palmovnik.github.io/ptaci-bistro/ptaci-bistro.html)** – celý návod, 67 kroků s obrázky.
- **[3D film stavby](https://palmovnik.github.io/ptaci-bistro/film/)** – krmítko se postaví krok za krokem: řezání, vrtání, natírání i skládání.
- **[Hlas sýkory koňadry](https://palmovnik.github.io/ptaci-bistro/z/konadra)** – sem vedou QR kódy z Ptačích přestávek v návodu.

## Co dostaneš

Všechno je hotové k tisku. Tiskni ze složky [`tisk/`](tisk/), vždy na **100 %**.

| Soubor | Co to je |
| --- | --- |
| [Návod](tisk/Ptaci-bistro-navod.pdf) | 54 stran A4 na šířku: 67 kroků, díly a vruty 1 : 1, Ptačí přestávky, deník a diplom |
| [Šablony A4](Ptaci-bistro-sablony-A4.pdf) a [A3](Ptaci-bistro-sablony-A3.pdf) | 6 šablon 1 : 1 – přiložit, ťuknout, vrtat |
| [Pro tátu](tisk/Ptaci-bistro-pro-tatu.pdf) | 2 listy: co čekat, plán na 4 dny, rychlé záchrany |
| [Dopis k dárku](tisk/Ptaci-bistro-dopis.pdf) | 1 list úplně navrch krabice |
| [Kartička s ptáky](tisk/Ptaci-bistro-karticka.pdf) | 7 ptáků od krmítka, na parapet |
| [Štítky na sáčky](tisk/Ptaci-bistro-stitky.pdf) a [polep krabice](tisk/Ptaci-bistro-krabice.pdf) | samolepky na balení |
| [Nářezový plán](tisk/Ptaci-bistro-rezy.pdf) | jak nařezat desku, hranolky a kulatinu |

## Co potřebuješ ty

- **Materiál a balení** – všechno je v **[nákupním seznamu](NAKUPNI-SEZNAM.md)**: co koupit, kolik a co patří do kterého sáčku.
- **Tiskárnu** na A4 a A3 (nebo copy centrum) – co na jaký papír, je v nákupním seznamu.
- **Pilu**, nebo nech desku nařezat v prodejně – podle [nářezového plánu](tisk/Ptaci-bistro-rezy.pdf).
- **Nářadí doma na stavbu:** metr, vrtačka s vrtáky ø4 do kovu a ø8 do dřeva (aspoň 11 cm), kladívko, šroubováky PH2 a malý PH1, nůžky. Ostatní je v krabici.
- **Čas:** stavba zabere asi 10–12 hodin, rozložených do 4 dnů.

## Jak na to

1. **Nakup a nařež** podle [nákupního seznamu](NAKUPNI-SEZNAM.md) a [nářezového plánu](tisk/Ptaci-bistro-rezy.pdf).
2. **Vytiskni** soubory ze složky [`tisk/`](tisk/) na 100 % (ne „přizpůsobit stránce“). Návod jednostranně, s kroužkovou vazbou nahoře.
3. **Zabal** díly do 8 sáčků se štítky. Co patří do kterého, je v nákupním seznamu.
4. **Daruj.** Navrch krabice dej dopis a pod něj list Pro tátu.

## Základní parametry krmítka

- **Rozměry:** základna 300 × 220 mm, střecha 300 × 185 mm (E) + 300 × 170 mm (F) s přesahem mimo podestu, výška cca 250 mm.
- **Materiál:** vše vyjde z jedné smrkové spárovky 18 × 300 × 1200 mm, hranolku 20 × 20 × 2000 mm (do sady 2× 50 cm), kulatiny ø20 × 1000 mm (50 cm stačí), akrylátového plexi 3 mm a nerezových vrutů A2.
- **Zásobník:** objem cca 3,4 l (~1,4 kg slunečnice), snadné dosypávání otevíracím víkem na pantech zajištěným bukovým kolíkem H.
- **Stavba:** rozdělená do 7 očíslovaných sáčků (+ sáček Nářadí) (celkem 67 kroků, 86 dílů, jen 2 druhy vrutů, cca 10–12 hodin práce rozložených do 4 dnů).

## Pro vývojáře

Návod, šablony i webové stránky generuje čistý Python 3 z jednoho 3D modelu (`generator/model.py`). Jak je přegenerovat a jak funguje Pomocník, je v **[docs/VYVOJ.md](docs/VYVOJ.md)**. Pravidla pro AI agenty jsou v [CLAUDE.md](CLAUDE.md).

**Chceš si udělat vlastní kopii?** Co upravit po forku (QR kódy, web, Pomocník), je v **[docs/FORK.md](docs/FORK.md)**.

> ⚠️ Adresy `palmovnik.github.io/ptaci-bistro/z/…` a `…/pomocnik/` jsou vytištěné v QR kódech. Nikdy je neměň, nepřesouvej ani nepřejmenovávej.

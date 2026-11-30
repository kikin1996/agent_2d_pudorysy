# Agent na 2D půdorysy

Skripty a podklady pro kontrolu, barevné značení a úpravy 2D půdorysů pro jednotlivé zakázky.

## Struktura

```
Klienti/
  Francova/Půdorysy/
    podklady/       projektová dokumentace (PDF), včetně nového 03 2.NP.pdf
    n1/             původní 2D půdorysy (1PP, 1NP, n1 = 2NP, 3NP)
    n1_chyby/       půdorysy s vyznačenými chybami (kroužek + šipka + popis, EN)
    n1_opraveno/    opravené půdorysy
    barevne/        byty barevně odlišené (tmavě / světle modrá, poloprůhledně)
    karty/          karty jednotlivých bytů (zatím BYT 1)
scripts/
```

## Skripty (`scripts/`)

| Skript | Co dělá |
|---|---|
| `c.py` | Vyrenderuje výřez stránky PDF do PNG: `python c.py <složka> <soubor.pdf> <out.png> x0 y0 x1 y1 dpi` (souřadnice jako zlomky stránky) |
| `grid.py` | Náhled výřezu půdorysu s mřížkou souřadnic (pro lokalizaci míst) |
| `color.py` | Barevné značení bytů: `python color.py <složka n1> <výstup>` |
| `card.py` | Karta jednoho bytu (A4 na šířku, ořez stěn, tabulka místností, umístění v podlaží): `python card.py <složka n1> <výstup>` |
| `annot.py` | Vyznačení chyb do půdorysů → `n1_chyby/` |
| `fix.py` | Opravy 3NP (kuchyňská linka 3.04, tenké čáry) a 1PP (výtahová šachta) → `n1_opraveno/` |
| `fix2.py` | Úprava 2NP podle nového podkladu (výtahová šachta, instalační šachta v 2.20) → `n1_opraveno/n1.jpg` |

Souřadnice v konfiguracích jsou v „display“ jednotkách (obrázek zmenšený na šířku 2000 px); přepočet na plné rozlišení je `× 2.48`.
Cesty ke složkám jsou v `annot.py`, `fix.py` a `fix2.py` zadané napevno, před spuštěním je upravte.

## Závislosti

```
pip install pymupdf pillow numpy scipy
```

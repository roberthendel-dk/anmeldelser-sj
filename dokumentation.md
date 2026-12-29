---
title: Dokumentation til Anmelder-værksted
---

# Dokumentation til Anmelder-værksted

[Åbn Anmelder-værksted](index.html)

Hele appen er én fil, `index.html`, som åbnes i en browser og virker offline. Intet bliver sendt til en server.

## Sådan bruges den
1. Vælg skala: 0-5, 0-6 eller 0-10.
2. Vælg symbol.
3. Skriv, hvad I anmelder, og giv karakter med knapperne eller ved at klikke på symbolerne i grafikken.
4. Tilføj flere, hvis I vil sammenligne, og vælg "Over hinanden" eller "Side om side" under Opstilling.
5. Vælg "Kopiér embed-kode", eller gem som SVG, PNG, PDF eller HTML. "Gem projekt" gemmer en fil, der kan åbnes igen.

Det seneste arbejde bliver gemt i browseren på den computer, du bruger. "Ny anmeldelse" rydder det. Der kan være op til 30 i samme grafik. Tomme felter kommer ikke med.

## Karakterer
- Klik på en valgt karakter i panelet for at fjerne den igen. Uden karakter skriver grafikken "Ikke bedømt".
- I grafikken giver et klik på det sidste farvede symbol én mindre. Sådan kommer man også ned på 0.
- "Halve karakterer" tilføjer knappen +½, fx 3,5 af 6.
- Skifter du skala, bliver tallene stående. De regnes ikke om, så 4 af 5 bliver til 4 af 6. En karakter, der er højere end skalaen, bliver fjernet, og appen siger det.

## Symboler
Der er 56 symboler i seks grupper: til alt, mad, drikke, jul, kultur og fritid samt steder, ting og service. Det valgte symbol gælder hele grafikken. Klik på symbolet ud for et navn for at give netop den et andet. Så kan man fx bedømme mad, betjening og pris hver for sig i samme anmeldelse.

## Sammenligning
- **Bedste øverst** sorterer listen i panelet efter karakter én gang.
- **Vis placering** sætter 1, 2, 3 på og stiller dem i den rækkefølge i grafikken, også når du ændrer en karakter. Lige karakterer deler placering: 1, 2, 2, 4. Dem uden karakter står sidst. Listen i panelet flytter sig ikke, og slår du placering fra, får grafikken sin egen rækkefølge igen.
- **Fremhæv** giver større symboler og et mærkat, fx "Bedst i test". Teksten kan ændres. Kun én kan være fremhævet. Vælger du en anden, flytter mærkatet. Side om side er symbolerne lige store.
- **Side om side** har op til fire på en række, medmindre du selv vælger antallet.

## Indsæt fra tekst
| Skriv | Betydning |
|---|---|
| `Bagerens gløgg: 5` | Navn og karakter |
| `Bagerens gløgg: 5: Rund og krydret.` | Med omtale. Den kan også stå på næste linje |
| `Bagerens gløgg: 4 af 6` | Afvises, hvis skalaen i appen er en anden |

Kolonner fra et regneark virker også: navn, karakter og omtale.

## Embed-koder
| Type | Brug |
|---|---|
| Kun den viste grafik, iframe | Standard. Uden scripts. Er pladsen under 600 pixel, vises den smalle udgave, hvor de står over hinanden |
| Tilpasser sig skærmen | Samme, men som ren HTML og SVG uden iframe. Fjerner CMS'et `<style>`, vises den brede udgave altid |
| Ren SVG | Kræver, at CMS'et tillader SVG |
| Iframe uden mobiludgave | Reserve, hvis standardkoden ikke vises rigtigt |

## Ret i koden
`VERSION`, `KREDIT` og `FONT` står øverst i scriptet, symbolerne i `GRUPPER` og målene i `FORM`.

## Test
`python3 tests/test.py` kræver Python-pakken `playwright` og Chrome.

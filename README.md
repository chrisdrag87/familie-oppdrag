![Familie-oppdrag: barnet gjør et oppdrag, en voksen godkjenner, og det blir skjermtid og ukepenger](docs/img/forside.png)

# Familie-oppdrag

[![HACS](https://img.shields.io/badge/HACS-egendefinert-1f6f5c)](https://hacs.xyz) [![Utgave](https://img.shields.io/github/v/release/chrisdrag87/familie-oppdrag?color=1f6f5c&label=utgave)](https://github.com/chrisdrag87/familie-oppdrag/releases) [![Kontroll](https://github.com/chrisdrag87/familie-oppdrag/actions/workflows/kontroll.yml/badge.svg)](https://github.com/chrisdrag87/familie-oppdrag/actions/workflows/kontroll.yml) [![Lisens: MIT](https://img.shields.io/badge/lisens-MIT-fbd35c)](LICENSE)

Oppdrag, skjermtid og ukepenger for ett barn, som integrasjon i Home Assistant. Barnet melder fra når et oppdrag er gjort. En voksen godkjenner fra mobilen, og da kommer minuttene og kronene. Ingenting blir godkjent av seg selv.

*A chores, screen time and pocket money integration for Home Assistant. The setup is available in English, but the pages for the child and the parents are in Norwegian only.*

<p align="center"><img src="docs/img/slik-virker-det.gif" width="800" alt="Alex melder at bordet er dekket, en voksen godkjenner på telefonen, og Alex får ti minutter og fem kroner"></p>

**Innhold:** [Installer](#installer) · [Barnets side](#barnets-side) · [De voksnes side](#de-voksnes-side) · [Reglene](#reglene) · [Stoppe skjermene](#stoppe-skjermene) · [Feilsøking](#feilsøking) · [Personvern](#personvern) · [For utviklere](#for-utviklere)

## Installer

[![Åpne repoet i HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=chrisdrag87&repository=familie-oppdrag&category=integration)

1. Trykk på knappen over. Eller åpne HACS, velg **Egendefinerte repositorier** i menyen med tre prikker, og legg til `https://github.com/chrisdrag87/familie-oppdrag` med typen **Integrasjon**.
2. Last ned **Familie-oppdrag**, og start Home Assistant på nytt.
3. Gå til **Innstillinger → Enheter og tjenester → Legg til integrasjon**, og søk etter **Familie-oppdrag**.
4. Skriv barnets fornavn, hvem barnet kan spørre, og hvilke skjermer barnet bruker.

Sidemenyen får to nye punkter: ett med barnets navn, og **Oppdrag** for de voksne. Varsler, tilgang og oppsett av et eget nettbrett står i [installasjonsguiden](docs/INSTALL.md).

## Barnets side

![Barnets fire faner: Oppdrag, Spille, Bok og Historikk](docs/img/barnesiden.png)

| Fane | Hva barnet gjør der |
|---|---|
| **Oppdrag** | Ser hva hvert oppdrag gir, og trykker **Jeg er ferdig**. Kan skrive en liten beskjed. |
| **Spille** | Velger skjerm og hvor lenge, og starter tiden. Stopper barnet tidligere, kommer resten tilbake. Kan også be om å spare tid til i morgen. |
| **Bok** | Melder en bok som er lest ferdig, for å få bokbonus. |
| **Historikk** | Ser hva som er godkjent, brukt og betalt ut. |

Siden er laget for å virke på gamle nettbrett også, helt ned til Safari 12. Et nettbrett som ellers ville ligget i en skuff, holder fint.

## De voksnes side

![De voksnes side på telefon: PIN, godkjenning, oppdrag og uka](docs/img/foreldresiden.png)

Den første voksne som åpner siden, velger en PIN på 4 til 8 siffer.

- **Godkjenn:** oppdrag, bøker og sparing som venter. Her gir du også bonustid.
- **Oppdrag:** lag, endre, slå av og slett oppdrag. Ti vanlige oppdrag ligger klare fra start.
- **Uke:** hva du skylder, og en knapp for å markere at du har betalt. Integrasjonen flytter ingen penger.
- **Enheter:** hvilke skjermer huset stopper, og hvilke barnet må stoppe selv.

Med varsler satt opp får du beskjed med en gang barnet melder noe, og kan godkjenne rett fra varselet.

## Reglene

Alt endres under **Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet**.

| Regel | Fra start |
|---|---|
| Gratis skjermtid hver dag | 20 min |
| Mest skjermtid på én dag, medregnet gratistiden | 180 min |
| Mest penger for oppdrag | 20 kr per dag, 100 kr per uke |
| Bonus for en lest bok, utenom ukas maks | 50 kr |
| Spare tid til neste dag | Høyst 30 min per dag og 60 min til sammen, varer i 7 dager |
| Oppdrag i helgen | Gir skjermtid, men ikke penger |

- Når dagens maks for penger er nådd, gir oppdrag fortsatt skjermtid.
- Bonustid fra en voksen kommer utenom dagsmaksen og gjelder bare samme dag.
- Meldes samme bok to ganger, får den voksne beskjed om det før godkjenning.
- Du kan bestemme at gratistiden bare gjelder noen av skjermene. De andre må barnet tjene seg opp til.

## Stoppe skjermene

**En nedtelling på en nettside låser ingen skjerm.** Fra start er derfor alle skjermer merket «Du stopper selv», og da er det tilliten hjemme som gjelder.

Vil du at huset skal stoppe en skjerm, lager du en automasjon. Hver skjerm har en sensor som er på mens en godkjent økt går. [Guiden om enheter](docs/ENHETER.md) har ferdige eksempler for Nintendo Switch, PlayStation 5 og TV. Merk skjermen som «stoppes av huset» i reglene når det virker, så får barnet riktig beskjed.

## Feilsøking

<details><summary><b>Barnets side sier «Får ikke kontakt»</b></summary>

Åpnes siden utenfor Home Assistant, må nettbrettet nå Home Assistant på nettverket hjemme. Bruker du en egen webserver, må den sende videre `/api/familie_oppdrag/barn/`. Se [installasjonsguiden](docs/INSTALL.md#eget-nettbrett).
</details>
<details><summary><b>Barnets side sier «Utenfor hjemmet må du åpne siden i Home Assistant»</b></summary>

Åpne siden fra menyen i Home Assistant-appen, der barnet er logget inn. Uten innlogging virker den bare på nettverket hjemme.
</details>
<details><summary><b>Jeg får ikke varsler</b></summary>

Sjekk navnet på varseltjenesten i tannhjulet under **Familien**. Du finner det under **Utviklerverktøy → Handlinger** ved å søke på `notify.mobile_app`. Skriv det uten `notify.` foran, og med komma mellom flere telefoner.
</details>
<details><summary><b>Knappene i varselet gjør ingenting</b></summary>

Telefonen må være logget inn som en av brukerne du har valgt som forelder. Er ingen valgt, må det være en administrator.
</details>
<details><summary><b>Jeg har glemt PIN-koden</b></summary>

Kjør handlingen `familie_oppdrag.reset_pin` under **Utviklerverktøy → Handlinger** som administrator. Neste voksne som åpner siden, velger en ny.
</details>
<details><summary><b>Minuttene kan ikke brukes på en av skjermene</b></summary>

Da er bare gratistiden igjen, og den er ikke tillatt på den skjermen. Se «Enheter gratistiden kan brukes på» i reglene.
</details>
<details><summary><b>Siden ser gammel ut etter en oppdatering</b></summary>

Start Home Assistant på nytt og last siden på nytt. I appen: dra siden ned, eller lukk appen helt.
</details>

## Personvern

- Alt lagres i ditt eget Home Assistant. Integrasjonen sender ingenting ut av huset, bortsett fra varslene du selv setter opp, som går gjennom Home Assistant-appen.
- **Hjemme har barnets side ingen innlogging.** Alle på nettverket ditt kan se barnets fornavn, oppdrag og historikk, og melde oppdrag. De kan aldri godkjenne noe. Utenfra må man være logget inn i Home Assistant. Mer står på [sikkerhetssiden](docs/SIKKERHET.md).
- De voksnes side krever både en Home Assistant-bruker og PIN, og begge deler kontrolleres på serveren.

## For utviklere

Prøv sidene uten Home Assistant, med en oppdiktet familie:

```
python3 tools/demo.py
```

| Hvor | Hva |
|---|---|
| `custom_components/familie_oppdrag/engine.py` | Regnskapet. Ren Python, uten Home Assistant |
| `custom_components/familie_oppdrag/manager.py`, `api.py` | Lagring, varsler, barnets API og de voksnes kommandoer |
| `custom_components/familie_oppdrag/frontend/` | De to sidene, uten byggesteg |
| `tests/` | Kjør `python3 -m pytest -q` |
| `tools/pictures.py` | Lager alle bildene her, bare med oppdiktet innhold |

Feil og ideer er velkomne i [Issues](https://github.com/chrisdrag87/familie-oppdrag/issues). Ta ikke med navn, bilder eller annet privat om barn. Endringene i hver utgave står i [CHANGELOG.md](CHANGELOG.md).

## Lisens

[MIT](LICENSE)

![Familie-oppdrag: en familietavle på nettbrett og telefon, med hvem som er hjemme, kalender, middag, buss og ting å huske](docs/img/forside.png)

# Familie-oppdrag

[![Marketplace](https://img.shields.io/badge/Marketplace-legg%20til%20fra%20lenke-1f6f5c)](https://www.home-assistant.io/integrations/marketplace) [![Utgave](https://img.shields.io/github/v/release/chrisdrag87/familie-oppdrag?color=1f6f5c&label=utgave)](https://github.com/chrisdrag87/familie-oppdrag/releases) [![Kontroll](https://github.com/chrisdrag87/familie-oppdrag/actions/workflows/kontroll.yml/badge.svg)](https://github.com/chrisdrag87/familie-oppdrag/actions/workflows/kontroll.yml) [![Lisens: MIT](https://img.shields.io/badge/lisens-MIT-fbd35c)](LICENSE)

**Norsk** · [Dansk](README.da.md) · [English](README.md)

Familietavle, oppdrag, skjermtid og ukepenger i Home Assistant. Sett den på et gammelt nettbrett på kjøkkenet, på telefonen eller på veggen.

### [▶ Prøv den i nettleseren](https://chrisdrag87.github.io/familie-oppdrag/?lang=nb)

Demoen kjører den ekte tavla med en oppdiktet familie. Du trenger ikke installere noe, og ingenting lagres. PIN er 2468.

| | |
|---|---|
| **[Familietavla](#familietavla)** | Hvem som er hjemme, kalender, middag, handleliste, buss, søppel, huskeliste og bilder på én side |
| **[Huset](#styr-huset)** | Lys, varme, musikk og dører fra den samme skjermen, og et eget dashbord for de voksne |
| **[Oppdrag](#oppdrag-og-ukepenger)** | Barnet melder fra, en voksen godkjenner, og det blir skjermtid og ukepenger |
| **[Auto-stopp](#auto-stopp)** | Switch, PlayStation, Xbox, Apple TV og TV stopper når tiden er ute |
| **Lett å sette opp** | En side på tavla leder dere gjennom det på rundt ti minutter |
| **Deres eget** | Alt lagres i deres eget Home Assistant. Laget for gamle nettbrett også, helt ned til Safari 12 |

**På denne siden:** [Installer](#installer) · [Familietavla](#familietavla) · [Styr huset](#styr-huset) · [Oppdrag og ukepenger](#oppdrag-og-ukepenger) · [Auto-stopp](#auto-stopp) · [All veiledning](#all-veiledning) · [Feilsøking](#feilsøking) · [Personvern](#personvern) · [For utviklere](#for-utviklere)

## Installer

[![Åpne i Marketplace](https://img.shields.io/badge/%C3%85pne%20i-Marketplace-18bcf2?style=for-the-badge&logo=homeassistant&logoColor=white)](https://my.home-assistant.io/redirect/hacs_repository/?owner=chrisdrag87&repository=familie-oppdrag&category=integration)

1. Trykk på knappen over. Eller gå til **Innstillinger**, **Marketplace**, velg å legge til fra lenke (**Add from link**) øverst til høyre, og lim inn `https://github.com/chrisdrag87/familie-oppdrag`. Home Assistant ber deg koble til en gratis GitHub-konto første gang.
2. Velg **Install** på siden til **Familie-oppdrag**, og start Home Assistant på nytt.
3. Gå til **Innstillinger → Enheter og tjenester → Legg til integrasjon**, og søk etter **Familie-oppdrag**.
4. Skriv barnets fornavn og hvem barnet kan spørre. Velg om barnet skal ha skjermtid, og hvilke skjermer det bruker.
5. Sett opp [auto-stopp](docs/KONSOLLER.md) med tannhjulet ved hver skjerm.
6. Har du flere barn, trykker du **Legg til barn**.
7. Åpne **Familien** i sidemenyen og så **Foreldre**. **Kom i gang** leder dere gjennom [familietavla](docs/TAVLA.md) på rundt ti minutter.

Sidemenyen får ett punkt med navnet til hvert barn, og **Foreldre** for de voksne. Varsler, tilgang og oppsett av et eget nettbrett står i [installasjonsguiden](docs/INSTALL.md).

## Familietavla

![Familietavla på nettbrett og telefon, med kalender, middag, buss og ting å huske](docs/img/tavla.png)

Én side for hele familien, til nettbrettet på kjøkkenet, telefonen eller en skjerm på veggen.

- **I dag:** hvem som er hjemme, hva som skjer, middagen, neste buss, søpla og det som skal være med i morgen.
- **Klar til i morgen?** Om kvelden ser dere hva som mangler: sjåfør, middag, gymtøy eller søpla. Ordne alt på ett sted.
- **Været:** trykk på det, og se om dere trenger regntøy, og når.
- **Kalender:** dag, uke eller måned. Synk begge veier med Google, eller bruk iCloud eller en kalender på tavla. Skolen forsvinner av seg selv på fridager og røde dager. Skriv «Tannlege Alex fredag 14:30», så fylles resten ut. Trykk på en avtale for å se adresse og beskrivelse.
- **Hvem kjører:** velg sjåfør til fotballtreningen. Har ingen sagt ja, får foreldrene spørsmål kvelden før.
- **Rekke det:** skriv adressen, og se hvor lang tid turen tar med bil, buss, sykkel eller til fots. Tavla teller ned når dere må gå, og viser hva som skal med.
- **Varsel når du må dra:** regnet fra der du er, med veibeskrivelsen ett trykk unna.
- **Barn med to hjem:** tavla vet hvem som er her, og når barnet kommer.
- **Middag og handleliste:** velg rett, og legg varene rett på lista, sortert slik butikken deres er.
- **Huset følger med:** når oppvaskmaskinen er ferdig, dukker oppdraget opp hos barna av seg selv.
- **Oppskrifter:** lim inn lenken, velg antall porsjoner, og lag maten ett steg om gangen i stor skrift.
- **Oppdrag:** barna trykker seg inn på sin egen side.
- **Foreldre, med PIN:** godkjenn, legg inn fridager og beskjeder, og endre alt på tavla.

![Kalender, middag, handleliste og bildevisning](docs/img/tavla-faner.png)

![Reisetiden i skjemaet for avtalen, og varselet på telefonen når det er på tide å dra](docs/img/tavla-reise.png)

![Valg av sjåfør, og nedtellingen når det er på tide å gå](docs/img/tavla-ut-dora.png)

Det finnes [fem utseender](docs/UTSEENDER.md), og de gjelder barnas sider og foreldresiden også. Huset er det dere ser i denne veiledningen:

![Huset, Kjøleskapet, Fargene, Døgnet og Tidslinja](docs/img/tavla-utseender.png)

**[Kom i gang med tavla](docs/TAVLA.md)** · [Rekke det](docs/TURER.md) · [Kalendere](docs/KALENDERE.md) · [Nettbrett og skjerm på veggen](docs/NETTBRETT.md)

## Styr huset

![Styring og Hjemmesentral i Velgeren](docs/img/velgeren.png)

Den samme skjermen kan styre huset. Trykk **Bytt**, og velg mellom Familien, Styring og Hjemmesentral. Når ingen bruker skjermen, går den tilbake til valget av seg selv. Begge deler er av til dere slår dem på.

- **[Styring](docs/STYRING.md), for hele familien:** lys, varme, musikk og dører. Rommene lages av områdene dere har i Home Assistant, og tegnes i stilen til utseendet dere har valgt.
- **[Hjemmesentral](docs/HJEMMESENTRAL.md), for de voksne:** klokke, vær, strøm, musikk, dører, avtaler og alle rommene på én skjerm. La tavla fylle den ut, eller velg alt selv.
- **Trygt:** å låse opp en dør eller åpne en port krever PIN hver gang. Kameraer vises bare på skjermer som er logget inn i Home Assistant.

![Huset i Styring, og ett av rommene](docs/img/styring.png)

![Forsiden i Hjemmesentral, og siden for strøm](docs/img/hjemmesentral.png)

## Oppdrag og ukepenger

<p align="center"><img src="docs/img/slik-virker-det.gif" width="800" alt="Alex melder at bordet er dekket, en voksen godkjenner på telefonen, og Alex får ti minutter og fem kroner"></p>

Barnet melder fra når et oppdrag er gjort. En voksen godkjenner fra mobilen, og da kommer minuttene og kronene. Ingenting blir godkjent av seg selv.

### Barnets side

![Barnets fire faner: Oppdrag, Spille, Bok og Historikk](docs/img/barnesiden.png)

| Fane | Hva barnet gjør der |
|---|---|
| **Oppdrag** | Ser hva hvert oppdrag gir, og trykker **Jeg er ferdig**. Kan skrive en liten beskjed. |
| **Spille** | Velger skjerm og hvor lenge, og starter tiden. Stopper barnet tidligere, kommer resten tilbake. Kan også be om å spare tid til i morgen. |
| **Bok** | Melder en bok som er lest ferdig, for å få bokbonus. |
| **Historikk** | Ser hva som er godkjent, brukt og betalt ut. |

Siden har de samme fem utseendene som tavla, og barnet kan velge sitt eget med paletten øverst:

![Barnets side og foreldresiden i de fem utseendene](docs/img/sider-utseender.png)

### Flere barn

![Barna velger navnet sitt, hvert barn har egne oppdrag, og foreldrene godkjenner på telefonen](docs/img/flere-barn.png)

Hvert barn har egne oppdrag, penger, regler og historikk. **Skjermtid er valgfritt for hvert barn.** Uten skjermtid gir oppdrag bare penger, og alt om skjermer er skjult. Du kan slå det på når barnet blir større.

Navn og regler endres med **tannhjulet** ved siden av barnet. Fjerner du et barn, blir historikken liggende i `config/familie_oppdrag`.

### Det foreldrene gjør

![Godkjenning, ferie, buss og avfall, og skole på tavla](docs/img/tavla-foreldre.png)

Den første voksne velger en PIN på 4 til 8 siffer. Med varsler satt opp får dere beskjed med en gang barnet melder noe, og kan godkjenne rett fra varselet. Integrasjonen flytter ingen penger: dere markerer som betalt når dere har betalt.

<details><summary><b>Det finnes også en egen side i sidemenyen til Home Assistant</b></summary>

Den heter **Foreldre**, og har samme PIN. Den er grei hvis dere bare bruker oppdrag og ikke tavla. Der ser dere også hele uka, og hvilke skjermer som stopper av seg selv.

![Den egne siden for foreldre på telefon: PIN, godkjenning, oppdrag og skjermer](docs/img/foreldresiden.png)
</details>

### Reglene

Hvert barn har sine egne regler. De endres under **Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet ved barnet**.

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

## Auto-stopp

Integrasjonen stopper skjermene selv når tiden er ute, uten at du lager automasjoner. Trykk **Legg til skjerm**, velg typen og så enheten.

| Skjerm | Hva som skjer når tiden er ute |
|---|---|
| Nintendo Switch | Den låses, og åpnes igjen når barnet starter godkjent tid |
| PlayStation 5 og 4 | Den går i hvilemodus |
| Xbox og Apple TV | De slås av |
| TV, PC, nettbrett og annet | Det du velger slås av: TV-en, en smartplugg, wifi for enheten eller et skript |

- **Vakt:** skjermen kan også stoppes når den brukes uten godkjent tid. [Av fra start](docs/KONSOLLER.md#vakten-er-av-fra-start).
- **Voksne:** trykk **Jeg skal bruke den** på Foreldre-siden, så får du være i fred.
- **Flere barn på samme skjerm:** den stoppes først når ingen av dem har tid igjen.
- **Stopper den ikke,** får foreldrene varsel.

**[Guiden for konsoller](docs/KONSOLLER.md)** viser hvordan du får Switch, PlayStation 5 og 4, Xbox og Apple TV inn i Home Assistant. Setter du ikke opp auto-stopp, står det «Du stopper selv» på barnets side, og da er det tilliten hjemme som gjelder.

## All veiledning

| Veiledning | Hva den handler om |
|---|---|
| [Installasjon](docs/INSTALL.md) | Marketplace, voksne, varsler, PIN og barnets side |
| [Familietavla](docs/TAVLA.md) | Oppsett steg for steg, alle fanene, og det foreldrene styrer |
| [Velgeren og Styring](docs/STYRING.md) | Lys, varme, musikk og dører fra tavla |
| [Hjemmesentral](docs/HJEMMESENTRAL.md) | Dashbordet for de voksne: oppsett, sider, kameraer og strøm |
| [Rekke det](docs/TURER.md) | Sjåfør, nedtelling, reisetid og varsel når dere må dra |
| [Kalendere](docs/KALENDERE.md) | Google, iCloud, synk med telefonene, og tavla i telefonens kalender |
| [Utseender](docs/UTSEENDER.md) | De fem utseendene, dag og kveld |
| [Nettbrett og skjerm på veggen](docs/NETTBRETT.md) | iPad, Android, gamle nettbrett, og hvordan dere passer på batteriet |
| [Konsoller og auto-stopp](docs/KONSOLLER.md) | Switch, PlayStation 5 og 4, Xbox, Apple TV, TV og PC |
| [Egne automasjoner](docs/ENHETER.md) | Sensorer, hendelser og handlinger, med eksempler |
| [Sikkerhet](docs/SIKKERHET.md) | Hvem som kan hva, og nøyaktig hva som går ut på nettet |
| [Sikkerhetskopi](docs/BACKUP.md) | Hva som lagres hvor, og hvordan dere gjenoppretter |

## Feilsøking

<details><summary><b>Barnets side sier «Får ikke kontakt»</b></summary>

Åpnes siden utenfor Home Assistant, må nettbrettet nå Home Assistant på nettverket hjemme. Bruker du en egen webserver, må den sende videre `/api/familie_oppdrag/skjerm/`. Se [installasjonsguiden](docs/INSTALL.md#eget-nettbrett).
</details>
<details><summary><b>Nettbrettet viser en kode</b></summary>

Skjermer som ikke er logget inn i Home Assistant, må kobles til én gang. Skriv inn koden under **Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Koble til en skjerm**. [Slik gjør dere det](docs/NETTBRETT.md#koble-til-skjermen). Det gjelder også skjermer som virket uten innlogging før 0.8.5. [Mer om oppdateringen](docs/INSTALL.md#fra-084-eller-eldre-til-085). Utenfra åpner barnet siden fra menyen i Home Assistant-appen.
</details>
<details><summary><b>Kalenderen er tom, eller tar ikke imot avtaler</b></summary>

Se [Når kalenderen ikke gjør som du vil](docs/KALENDERE.md#når-kalenderen-ikke-gjør-som-du-vil).
</details>
<details><summary><b>Tavla åpner seg ikke på nettbrettet</b></summary>

Se [Når siden ikke åpner seg](docs/NETTBRETT.md#når-siden-ikke-åpner-seg).
</details>
<details><summary><b>Jeg vil ha sidene på et annet språk</b></summary>

Åpne **tannhjulet** på integrasjonen, velg **Voksne, tilgang og varsler**, og bytt **Språk**.
</details>
<details><summary><b>Jeg får ikke varsler</b></summary>

Åpne Home Assistant-appen på telefonen, og gi den lov til å sende varsler. Velg så telefonen i **tannhjulet** på integrasjonen, under **Voksne, tilgang og varsler**. Bruker dere tavla, velger dere også telefon til hver person under **Foreldre → Familien**.
</details>
<details><summary><b>Knappene i varselet gjør ingenting</b></summary>

Telefonen må være logget inn som en av brukerne du har valgt som forelder. Er ingen valgt, må det være en administrator.
</details>
<details><summary><b>Jeg har glemt PIN-koden</b></summary>

Kjør handlingen `familie_oppdrag.reset_pin` under **Utviklerverktøy → Handlinger** som administrator. Neste voksne som åpner siden, velger en ny.
</details>
<details><summary><b>Minuttene kan ikke brukes på en av skjermene</b></summary>

Da er bare gratistiden igjen, og den er ikke tillatt på den skjermen. Åpne skjermen med tannhjulet, og se «Gratistiden kan brukes her».
</details>
<details><summary><b>Skjermen stopper ikke</b></summary>

Se [Når noe ikke stopper](docs/KONSOLLER.md#når-noe-ikke-stopper).
</details>
<details><summary><b>Siden ser gammel ut etter en oppdatering</b></summary>

Start Home Assistant på nytt og last siden på nytt. I appen: dra siden ned, eller lukk appen helt.
</details>

## Personvern

- Alt lagres i ditt eget Home Assistant. Varsler går gjennom Home Assistant-appen.
- Tavla henter bussavganger, tømmedager og skoleferier fra nettet bare hvis du legger dem inn. Skriver du en adresse på en avtale, slås den opp for å finne reisetiden. Det kan slås av. Navn, hva avtalene heter, beskjeder og bilder blir aldri sendt dit. [Se nøyaktig hva som hentes](docs/SIKKERHET.md#hva-som-hentes-fra-nettet).
- **Alt krever innlogging, også hjemme.** Et nettbrett som ikke kan logge inn, kobles til med en kode og får sin egen nøkkel. Den kan trekkes tilbake når som helst. Mer står på [sikkerhetssiden](docs/SIKKERHET.md).
- **Barnet kan aldri godkjenne noe,** og alt som gjelder foreldrene, krever PIN.
- De voksnes side krever både en Home Assistant-bruker og PIN, og begge deler kontrolleres på serveren.

## For utviklere

[Demoen på nettet](https://chrisdrag87.github.io/familie-oppdrag/) lages fra den ekte koden med `tools/web/build.py`, og kjører helt i nettleseren.

Prøv sidene uten Home Assistant, med en oppdiktet familie:

```
python3 tools/demo.py
python3 tools/demo.py --sprak=en --land=US --valuta=USD
```

| Hvor | Hva |
|---|---|
| `custom_components/familie_oppdrag/engine.py` | Regnskapet. Ren Python, uten Home Assistant |
| `custom_components/familie_oppdrag/manager.py`, `api.py` | Lagring, varsler, barnets API og de voksnes kommandoer |
| `custom_components/familie_oppdrag/control.py` | Auto-stopp og vakt for skjermene |
| `custom_components/familie_oppdrag/board.py`, `hub.py` | Familietavla: innholdet, og koblingen til kalender, vær, buss og avfall |
| `custom_components/familie_oppdrag/frontend/` | Alle sidene, uten byggesteg |
| `custom_components/familie_oppdrag/frontend/sprak/` | Én fil per språk. [Slik oversetter du](docs/en/TRANSLATE.md) |
| `tests/` | Kjør `python3 -m pytest -q` |
| `tools/pictures.py` | Lager alle bildene her, bare med oppdiktet innhold |

Feil og ideer er velkomne i [Issues](https://github.com/chrisdrag87/familie-oppdrag/issues/new/choose). Legg gjerne ved diagnostikk fra integrasjonen, den har ingen navn eller adresser. Ta ikke med navn, bilder eller annet privat om barn. Endringene i hver utgave står i [CHANGELOG.nb.md](CHANGELOG.nb.md).

Vil dere støtte arbeidet? Det er helt frivillig, og settes stor pris på: [Buy Me a Coffee](https://buymeacoffee.com/chrisdrag).

## Lisens

[MIT](LICENSE)

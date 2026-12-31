![Familie-oppdrag: en familietavle på tablet og telefon med hvem der er hjemme, kalender, aftensmad, bus og ting at huske](docs/img/da/forside.png)

# Familie-oppdrag

[![Marketplace](https://img.shields.io/badge/Marketplace-tilf%C3%B8j%20fra%20link-1f6f5c)](https://www.home-assistant.io/integrations/marketplace) [![Udgave](https://img.shields.io/github/v/release/chrisdrag87/familie-oppdrag?color=1f6f5c&label=udgave)](https://github.com/chrisdrag87/familie-oppdrag/releases) [![Kontrol](https://github.com/chrisdrag87/familie-oppdrag/actions/workflows/kontroll.yml/badge.svg)](https://github.com/chrisdrag87/familie-oppdrag/actions/workflows/kontroll.yml) [![Licens: MIT](https://img.shields.io/badge/licens-MIT-fbd35c)](LICENSE)

**Dansk** · [Norsk](README.nb.md) · [English](README.md)

Familietavle, opgaver, skærmtid og lommepenge i Home Assistant. Sæt den på en gammel tablet i køkkenet, på telefonen eller på væggen.

### [▶ Prøv den i browseren](https://chrisdrag87.github.io/familie-oppdrag/?lang=da)

Demoen kører den rigtige tavle med en opdigtet familie. Du skal ikke installere noget, og intet gemmes. PIN er 2468.

| | |
|---|---|
| **[Familietavle](#familietavle)** | Hvem der er hjemme, kalender, aftensmad, indkøbsliste, bus, skrald, huskeliste og billeder på én side |
| **[Huset](#styr-huset)** | Lys, varme, musik og døre fra den samme skærm, og et særskilt dashboard til de voksne |
| **[Opgaver](#opgaver-og-lommepenge)** | Barnet melder fra, en voksen godkender, og det bliver til skærmtid og lommepenge |
| **[Autostop](#autostop)** | Switch, PlayStation, Xbox, Apple TV og tv stopper, når tiden er gået |
| **Let at sætte op** | En side på tavlen fører jer igennem det på omkring ti minutter |
| **Jeres eget** | Alt gemmes i jeres eget Home Assistant. Lavet til gamle tablets også, helt ned til Safari 12 |

Navnet er norsk og betyder »familieopgaver«. Alt i appen findes på dansk. De lange vejledninger er på norsk eller engelsk.

**På denne side:** [Installer](#installer) · [I Danmark](#i-danmark) · [Familietavle](#familietavle) · [Styr huset](#styr-huset) · [Opgaver og lommepenge](#opgaver-og-lommepenge) · [Autostop](#autostop) · [Vejledninger](#vejledninger) · [Fejlfinding](#fejlfinding) · [Privatliv](#privatliv)

## Installer

[![Åbn i Marketplace](https://img.shields.io/badge/%C3%85bn%20i-Marketplace-18bcf2?style=for-the-badge&logo=homeassistant&logoColor=white)](https://my.home-assistant.io/redirect/hacs_repository/?owner=chrisdrag87&repository=familie-oppdrag&category=integration)

1. Tryk på knappen ovenfor. Eller gå til **Indstillinger**, **Marketplace**, vælg at tilføje fra link (**Add from link**) øverst til højre, og sæt `https://github.com/chrisdrag87/familie-oppdrag` ind. Home Assistant beder dig forbinde en gratis GitHub-konto første gang.
2. Vælg **Install** på siden til **Familie-oppdrag**, og genstart Home Assistant.
3. Gå til **Indstillinger → Enheder og tjenester → Tilføj integration**, og søg efter **Familie-oppdrag**.
4. Skriv barnets fornavn, og hvem barnet kan spørge. Vælg, om barnet skal have skærmtid, og hvilke skærme det bruger.
5. Sæt [autostop](#autostop) op med tandhjulet ved hver skærm.
6. Har du flere børn, trykker du på **Tilføj barn**.
7. Åbn **Familien** i sidemenuen og så **Forældre**. **Kom i gang** fører jer gennem familietavlen på omkring ti minutter.

Beskeder på telefonen, adgang og opsætning af en tablet står i [installationsguiden](docs/da/INSTALL.md).

## I Danmark

| | Sådan virker det |
|---|---|
| **Sprog** | Følger Home Assistant. Står det på dansk, er siderne, tavlen og beskederne på dansk |
| **Beløb** | Kroner, når valutaen i Home Assistant er DKK |
| **Helligdage** | Indbygget. Børnehave og skole forsvinder selv fra kalenderen de dage |
| **Skoleferier** | Lægges ind på tavlen under **Forældre → Ferie og fri**. Der er ingen fælles dansk plan at hente |
| **Busser og tog** | Kommer fra [Transitous](https://transitous.org/). Afprøvet med Nørreport i København. Dækningen varierer, så prøv jeres eget stoppested |
| **Skraldedage** | Kommer fra [Waste Collection Schedule](https://github.com/mampfes/hacs_waste_collection_schedule), hvis jeres kommune er med, eller fra jeres egne sensorer. Ellers lægger I dagene ind på tavlen |

Oversættelsen er ny. Lyder noget forkert på dansk, så skriv det i [Issues](https://github.com/chrisdrag87/familie-oppdrag/issues).

## Familietavle

![Familietavlen på tablet og telefon med kalender, aftensmad, bus og ting at huske](docs/img/da/tavla.png)

Én side til hele familien, til tabletten i køkkenet, telefonen eller en skærm på væggen.

- **I dag:** hvem der er hjemme, hvad der sker, aftensmaden, næste bus, skraldet og det, der skal med i morgen.
- **Klar til i morgen?** Om aftenen kan I se, hvad der mangler: chauffør, aftensmad, idrætstøj eller skraldet. Klar det hele ét sted.
- **Vejret:** tryk på det, og se, om I har brug for regntøj, og hvornår.
- **Kalender:** dag, uge eller måned. Synkroniser begge veje med Google, eller brug iCloud eller en kalender på tavlen. Skriv »Tandlæge Alex fredag 14:30«, så udfyldes resten. Tryk på en aftale for at se adresse og beskrivelse.
- **Hvem kører:** vælg, hvem der kører til fodbold. Har ingen sagt ja, får forældrene besked aftenen før.
- **Nå det:** skriv adressen, og se, hvor lang tid turen tager i bil, med bus, på cykel eller til fods. Tavlen tæller ned, når I skal gå, og viser, hvad der skal med.
- **Besked, når du skal af sted:** beregnet fra, hvor du er, med rutevejledningen ét tryk væk.
- **Børn med to hjem:** tavlen ved, hvem der er her, og hvornår barnet kommer.
- **Aftensmad og indkøbsliste:** vælg en ret, og læg varerne direkte på listen, sorteret som jeres butik er.
- **Huset holder øje:** når opvaskemaskinen er færdig, dukker opgaven op hos børnene af sig selv.
- **Opskrifter:** indsæt linket, vælg antal portioner, og lav maden ét trin ad gangen med stor skrift.
- **Opgaver:** børnene trykker sig ind på deres egen side.
- **Forældre, med PIN:** godkend, læg fridage og beskeder ind, og ændr alt på tavlen.

![Kalender, aftensmad, indkøbsliste og billedvisning](docs/img/da/tavla-faner.png)

![Rejsetiden i formularen til aftalen, og beskeden på telefonen, når det er tid til at tage af sted](docs/img/da/tavla-reise.png)

![Valg af, hvem der kører, og nedtællingen, når I skal gå](docs/img/da/tavla-ut-dora.png)

Der er fem udseender: Huset, Køleskabet, Farverne, Døgnet og Tidslinjen. De gælder også børnenes sider og forældresiden, og barnet kan vælge sit eget med paletten øverst på sin side.

![Huset, Køleskabet, Farverne, Døgnet og Tidslinjen](docs/img/da/tavla-utseender.png)

## Styr huset

![Styring og Hjemmecentral i Vælgeren](docs/img/da/velgeren.png)

Den samme skærm kan styre huset. Tryk **Skift**, og vælg mellem Familien, Styring og Hjemmecentral. Når ingen bruger skærmen, går den selv tilbage til valget. Begge dele er slået fra, indtil I slår dem til under **Forældre**.

- **Styring, til hele familien:** lys, varme, musik og døre. Rummene laves ud fra jeres områder i Home Assistant og tegnes i samme stil som det udseende, I har valgt.
- **Hjemmecentral, til de voksne:** ur, vejr, strøm, musik, døre, aftaler og alle rummene på én skærm. Lad tavlen udfylde den, eller vælg det hele selv.
- **Trygt:** at låse en dør op eller åbne en port kræver PIN hver gang. Kameraer vises kun på skærme, der er logget ind i Home Assistant.

> **Bruger andre end familien skærmen?** Alle, der bruger en skærm med tavlen, kan styre lys, varme og musik, når Styring er slået til. Slå **Kræv PIN** til i Hjemmecentral.

![Huset i Styring, og et af rummene](docs/img/da/styring.png)

![Forsiden i Hjemmecentral, og siden for strøm](docs/img/da/hjemmesentral.png)

## Opgaver og lommepenge

<p align="center"><img src="docs/img/da/slik-virker-det.gif" width="800" alt="Alex melder, at bordet er dækket, en voksen godkender på telefonen, og Alex får ti minutter og fem kroner"></p>

Barnet melder fra, når en opgave er gjort. En voksen godkender fra mobilen, og så kommer minutterne og kronerne. Intet bliver godkendt af sig selv, og integrationen flytter ingen penge: I markerer selv, når I har betalt.

![Barnets fire faner: Opgaver, Spille, Bog og Historik](docs/img/da/barnesiden.png)

![Barnets side og forældresiden i de fem udseender](docs/img/da/sider-utseender.png)

**Hvert barn har sine egne opgaver, penge, regler og historik.** Uden skærmtid giver opgaver kun penge, og alt om skærme er skjult. Vil I ikke bruge penge, sætter I kronerne til 0.

![Børnene vælger deres navn, hvert barn har egne opgaver, og forældrene godkender på telefonen](docs/img/da/flere-barn.png)

Reglerne ændres under **Indstillinger → Enheder og tjenester → Familie-oppdrag → tandhjulet ved barnet**.

| Regel | Fra start |
|---|---|
| Gratis skærmtid hver dag | 20 min |
| Mest skærmtid på én dag, inklusive gratistiden | 180 min |
| Flest penge for opgaver | 20 kr om dagen, 100 kr om ugen |
| Bonus for en læst bog, ud over ugens loft | 50 kr |
| Spare tid op til næste dag | Højst 30 min om dagen og 60 min i alt, holder i 7 dage |
| Opgaver i weekenden | Giver skærmtid, men ikke penge |

## Autostop

Integrationen stopper selv skærmene, når tiden er gået. Du skal ikke lave automatiseringer. Tryk på **Tilføj skærm**, vælg typen og så enheden. Skærmen skal være forbundet til Home Assistant først.

| Skærm | Hvad der sker, når tiden er gået |
|---|---|
| Nintendo Switch | Den låses og åbnes igen, når barnet starter godkendt tid |
| PlayStation 5 og 4 | Den går i hviletilstand |
| Xbox og Apple TV | De slukkes |
| Tv, pc, tablet og andet | Det, du vælger, slukkes: tv'et, en smart plug, wi-fi til enheden eller et script |

- **Vagt:** skærmen kan også stoppes, når den bruges uden godkendt tid. [Slået fra som standard](docs/en/CONSOLES.md#the-guard-is-off-by-default).
- **Voksne:** tryk på **Jeg skal bruge den** på siden Forældre, så får du lov at være i fred.
- **Stopper den ikke,** får forældrene besked.

Guiden for konsoller viser, hvordan du får dem ind i Home Assistant: [norsk](docs/KONSOLLER.md) eller [engelsk](docs/en/CONSOLES.md). Sætter du ikke autostop op, står der »Du stopper selv« på barnets side.

## Vejledninger

| Vejledning | Sprog |
|---|---|
| Installation, beskeder, PIN og barnets side | [Dansk](docs/da/INSTALL.md) |
| Familietavlen trin for trin | [Norsk](docs/TAVLA.md) · [Engelsk](docs/en/BOARD.md) |
| Vælgeren og Styring | [Norsk](docs/STYRING.md) · [Engelsk](docs/en/CONTROLS.md) |
| Hjemmecentral | [Norsk](docs/HJEMMESENTRAL.md) · [Engelsk](docs/en/HOME-CENTRE.md) |
| Google, iCloud og kalenderen på telefonen | [Norsk](docs/KALENDERE.md) · [Engelsk](docs/en/CALENDARS.md) |
| Tablets og skærm på væggen | [Norsk](docs/NETTBRETT.md) · [Engelsk](docs/en/TABLET.md) |
| Konsoller og autostop | [Norsk](docs/KONSOLLER.md) · [Engelsk](docs/en/CONSOLES.md) |
| Egne automatiseringer | [Norsk](docs/ENHETER.md) · [Engelsk](docs/en/DEVICES.md) |
| Sikkerhed, og hvad der går ud på nettet | [Norsk](docs/SIKKERHET.md) · [Engelsk](docs/en/SECURITY.md) |
| Sikkerhedskopi | [Norsk](docs/BACKUP.md) · [Engelsk](docs/en/BACKUP.md) |

## Fejlfinding

<details><summary><b>Siderne er ikke på dansk</b></summary>

Åbn **tandhjulet** på integrationen, vælg **Voksne, adgang og beskeder**, og sæt **Sprog** til Dansk eller Auto. Auto følger sproget i Home Assistant.
</details>
<details><summary><b>Barnets side siger »Kan ikke få forbindelse«</b></summary>

Åbnes siden uden for Home Assistant, skal tabletten kunne nå Home Assistant på netværket hjemme.
</details>
<details><summary><b>Tabletten viser en kode</b></summary>

Skærme, der ikke er logget ind i Home Assistant, skal tilsluttes én gang. Skriv koden under **Indstillinger → Enheder og tjenester → Familie-oppdrag → tandhjulet → Tilslut en skærm**. Det gælder også skærme, der virkede uden login før 0.8.5. [Mere om opdateringen](docs/da/INSTALL.md#fra-084-eller-ældre-til-085).
</details>
<details><summary><b>Jeg får ingen beskeder</b></summary>

Åbn Home Assistant-appen på telefonen, og giv den lov til at sende beskeder. Vælg så telefonen med **tandhjulet** på integrationen.
</details>
<details><summary><b>Knapperne i beskeden gør ingenting</b></summary>

Telefonen skal være logget ind som en af de brugere, du har valgt som forælder. Er ingen valgt, skal det være en administrator.
</details>
<details><summary><b>Jeg har glemt PIN-koden</b></summary>

Kør handlingen `familie_oppdrag.reset_pin` under **Udviklerværktøjer → Handlinger** som administrator. Den næste voksne, der åbner siden, vælger en ny.
</details>
<details><summary><b>Siden ser gammel ud efter en opdatering</b></summary>

Genstart Home Assistant, og indlæs siden igen. I appen: træk siden ned, eller luk appen helt.
</details>

## Privatliv

- Alt gemmes i dit eget Home Assistant. Beskeder går gennem Home Assistant-appen.
- Tavlen henter kun busafgange fra nettet, hvis du tilføjer et stoppested. Skriver du en adresse på en aftale, bliver den slået op for at finde rejsetiden. Det kan slås fra. Navne, aftalernes titler, beskeder og billeder bliver aldrig sendt derhen.
- **Alt kræver login, også hjemme.** En tablet, der ikke kan logge ind, tilsluttes med en kode og får sin egen nøgle. Den kan fjernes når som helst.
- **Barnet kan aldrig godkende noget,** og alt for forældrene kræver PIN.
- De voksnes side kræver både en Home Assistant-bruger og PIN.

Fejl og ideer er velkomne i [Issues](https://github.com/chrisdrag87/familie-oppdrag/issues), også på dansk. Skriv ikke navne, billeder eller andet privat om børn.

Vil I støtte arbejdet? Det er helt frivilligt, og jeg sætter stor pris på det: [Buy Me a Coffee](https://buymeacoffee.com/chrisdrag).

## Licens

[MIT](LICENSE)

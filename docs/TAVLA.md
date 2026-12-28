# Familietavla

![Familietavla](img/tavla.png)

**Norsk** · [English](en/BOARD.md)

## Kom i gang

Det tar rundt ti minutter, og alt gjøres på tavla.

1. Åpne **Familien** i sidemenyen til Home Assistant. Ser du den ikke, slår du på tavla under **Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Familietavla**.
2. Trykk **Foreldre** nederst til høyre, og velg en PIN.
3. Følg **Kom i gang**. Den viser hva som er gjort, og hva som er neste:

![Kom i gang-siden med sju steg](img/tavla-start.png)

| Steg | Hva dere gjør |
|---|---|
| Hvem bor her? | Legger inn de voksne. Barna er der fra før |
| Barnehage og skole | Trykker på hvert barn, og setter sted og tider |
| Velg kalender | Google, iCloud, eller en ny på tavla med ett trykk. [Hvilken passer oss?](KALENDERE.md) |
| Ferier og fridager | Henter skoleruta, eller fyller inn barnehagens dager |
| Søpla | Får tømmedagene på tavla |
| Bussen | Søker opp holdeplassen |
| Velg utseende | Velger mellom fire |

Rekkefølgen er valgfri, og dere kan hoppe over det dere ikke trenger. Til slutt setter dere tavla på [nettbrettet eller veggen](NETTBRETT.md).

### Dette skjer av seg selv

- **Røde dager** er lagt inn, og da er skole og barnehage borte fra kalenderen.
- **Fridager** gjør det samme: på en planleggingsdag eller i en ferie vises ikke skolen.
- **Ingenting står to ganger.** Ligger skole, ferier eller røde dager alt i Google eller iCloud, viser tavla dem bare én gang. Rekkefølgen dere legger det inn i, spiller ingen rolle.
- **Neste skolerute** hentes når den kommer. Foreldrene får beskjed, og bestemmer om den skal legges inn.

## Fanene

| Fane | Hva du gjør der |
|---|---|
| **I dag** | Ser dagen. Trykk **I morgen** for å se neste dag. Trykk på middagen for å velge rett, og på bussen for alle avganger |
| **Kalender** | Ser uka og legger inn avtaler |
| **Middag** | Velger middag for dagene som kommer. Hver rett husker varene sine, og kan ha en [oppskrift](#oppskrifter) |
| **Handleliste** | Skriver «2 l melk, brød, egg». Varene sorteres etter avdeling. **Tøm lista** tar bort alt, og krever PIN-koden til foreldrene |
| **Oppdrag** | Barna åpner sin egen side |
| **Foreldre** | Alt som krever en voksen |

### Avtaler

![En avtale med adresse og beskrivelse, og skjemaet for å endre den](img/tavla-avtale.png)

- Skriv det som en setning: «Tannlege Alex fredag 14:30». Dag, tid og person fylles ut mens du skriver.
- Legg til adresse og beskrivelse nederst, for eksempel hva som skal være med.
- Trykk på en avtale for å se den. **Endre** åpner alle valgene. På telefon kan du åpne adressen i kart.
- For en ferie: trykk **Hele dagen**, og velg siste dag.
- Ikke alle kalendere kan endres fra tavla. [Se hvilke](KALENDERE.md).

### Middag til en annen tid

Spiser dere ikke til samme tid hver dag? Trykk på middagen, og så **Endre tiden**. Har dere ikke valgt rett ennå, står tidene i samme vindu som retten.

- Velg en av tidene, eller skriv en egen. På hver tid ser dere hvem som er opptatt, eller «Alle kan». Tidslinja under viser avtalene til hver av dere, og det gule feltet er middagen.
- Slå på **Samme tid hver onsdag** (eller den dagen det gjelder) når det er slik hver uke, for eksempel på grunn av trening.
- Tiden følger dagen. Bytter dere rett, blir den stående. Velg **Vanlig tid** for å gå tilbake.

Den vanlige tiden setter dere under **tannhjulet → Familietavla**.

### Varsel til den som lager mat

Tavla vet når dere spiser og hvor lang tid retten tar. Derfor kan den si når maten må i gang. Det står på middagen, for eksempel «Start kl. 16:25».

Vil dere ha varsel på telefonen også, slå på **Foreldre → Husk og beskjeder → Varsel når det er på tide å begynne**. Det er av fra start.

- Varselet går til den som er valgt til å lage maten, 10 minutter før. Dere kan velge en annen tid. Knappen **Minn meg om 10 min** sender det en gang til.
- Tavla finner telefonen selv når den som lager mat, har en egen bruker i Home Assistant. Ellers velger dere den under **Foreldre → Familien**, i boksen **Telefoner**. Der kan barna få sin telefon også. Vet den ikke hvem det gjelder, går varselet til alle foreldrene.
- Tiden kommer fra oppskriften. Noen sider oppgir bare tiden man jobber selv, og ikke tiden i ovnen. Stemmer den ikke, trykk på middagen og **Endre tiden**. Tavla husker det til neste gang dere lager retten.
- Har ikke retten noen tid, sendes det ikke noe varsel.

### Merkedager

Røde dager, julaften, nyttårsaften, morsdag, farsdag og andre merkedager kommer i kalenderen av seg selv. Merkedagene kan slås av under **Foreldre → Ferie og fri**.

### Oppskrifter

![Oppskriften på en middag, og ett steg om gangen i stor skrift](img/tavla-oppskrift.png)

1. Trykk på en dag på fanen **Middag**, og velg **Hent oppskrift fra Matprat eller en annen side**. Dere kan også lime lenken rett inn i feltet for retten.
2. Lim inn lenken og trykk **Hent**. Dagen dere trykket på, er ferdig valgt. Trykk på knappen, for eksempel **Legg den til onsdag**. Dere kan velge flere dager, eller en annen. Ingenting legges inn før dere trykker. Det er lettest på telefonen, der du kan kopiere lenken rett fra siden.
3. Trykk på middagen for å se oppskriften.

Oppskriften huskes under **Rettene våre**. Neste gang trykker dere på en dag og velger den på bildet. Dere kan også samle oppskrifter uten å velge dag: trykk **Hent oppskrift** øverst, og velg dagen når dere vil.

- **Antall porsjoner:** mengdene og varene til handlelista regnes om. Står det mengder i selve framgangsmåten, gjelder de fortsatt det opprinnelige antallet, og det står det en beskjed om.
- **Legg varene på lista:** bare det som mangler, legges til. Vann, salt og pepper tas ikke med. Vil dere aldri ha med en vare, kan den tas ut av retten.
- **Bytter dere middag, eller tar den bort?** Står varene på handlelista, spør tavla om de skal bort også. Varer som bare var til den retten, er krysset av. Det dere hadde skrevet opp selv, eller som en annen middag trenger, er ikke krysset av. Trenger to middager løk, settes antallet ned. Ingenting forsvinner uten at dere trykker, og det som alt ligger i kurven, blir stående.
- **Lag maten:** ett steg om gangen i stor skrift. Står det en tid i steget, kan den startes som en klokke med lyd. Skjermen går ikke til hvile så lenge.
- **Virker med** Matprat, Godt, Meny og Oda, og med de fleste andre sider som legger ved oppskriften slik søkemotorene vil ha den.
- **Virker ikke lenken?** Noen sider slipper bare inn vanlige nettlesere. Kopier teksten og lim den inn i stedet, med hver ingrediens på sin egen linje.

Oppskriften og bildet lagres i deres eget Home Assistant, til eget bruk. Lenken til siden den kom fra, følger alltid med. Tavla henter bare sider på internett, aldri noe på nettverket hjemme.

## Det foreldrene styrer

![Foreldre-fanen: godkjenning, ferie, buss og avfall, og skole](img/tavla-foreldre.png)

| Under | Hva |
|---|---|
| **Kom i gang** | Stegene for å sette opp tavla. Kan skjules |
| **Godkjenn** | Oppdrag, bøker og sparing som venter. Ekstra tid og ukepenger |
| **Oppdrag** | Lag og endre oppdrag for hvert barn |
| **Kalendere** | Velg kalendere, og få tavla i kalenderen på telefonen |
| **Ferie og fri** | Hent skoleruta, fyll inn barnehagens dager, legg inn andre fridager, og lag nedtellinger. Feriene telles ned av seg selv, men kan fjernes én og én, eller slås av |
| **Husk og beskjeder** | Ting som skal være med, én gang eller hver uke, og beskjeder til familien |
| **Buss, post og avfall** | Holdeplasser, dagene posten kommer, og tømmedager |
| **Ut døra** | Hvem som kjører, og nedtellingen når dere må gå |
| **Familien** | Hvem som bor her, barnehage eller skole, og skoletider |
| **Bilder** | Bilder når ingen bruker tavla, og mørk skjerm om natta |
| **Utseende** | [Huset, Kjøleskapet, Fargene, Døgnet eller Tidslinja](UTSEENDER.md) |

### Barnehage og skole

Hvert barn har sitt eget sted: barnehage, barneskole, ungdomsskole eller videregående. Klokkeslettene settes for hver ukedag, og går barnet på SFO, vises det etter skolen. På fridager forsvinner skolen fra kalenderen av seg selv.

Ferier og fridager ligger under **Ferie og fri → Skole og barnehage**:

- **Barnehage:** barnehager har ingen felles rute. Fyll inn planleggingsdagene og ferien dere har fått fra barnehagen, så legges de inn samlet.
- **Barne- og ungdomsskole:** hentes for kommunen. Går barna på skole i hver sin kommune, henter du én gang for hver.
- **Videregående:** hentes for fylket.

Tavla husker hvor ruta kom fra, og ser etter ny én gang i uka. Sjekk alltid mot skolen. Planleggingsdager må ofte legges inn selv. Røde dager trenger dere aldri å legge inn.

### Buss, trikk, tog og båt

Søk etter holdeplassen, velg linjene du bryr deg om, og skriv hvor lenge dere går dit. Da viser tavla når dere må gå. I Norge kommer tidene fra Entur, og i andre land fra Transitous. Dekningen i andre land varierer.

### Barn med to hjem

Åpne **Foreldre → Familien → Når barna er her**, og trykk på barnet.

- **Annenhver uke:** velg partallsuker eller oddetallsuker, og hvilken dag dere bytter. Bytter dere fredag, lørdag eller søndag, kommer barnet før uka begynner.
- **Annenhver helg:** velg dagen barnet kommer og drar, og om det også er her en fast dag hver uke.
- **Når på dagen:** velg **Via skolen** når barnet går til skolen fra det ene hjemmet og kommer til det andre etterpå. Ellers velger dere et klokkeslett.
- **Unntak:** legg inn ferier og andre dager som ikke følger planen. De går foran.

Datoene under viser når barnet er her, så dere ser at det stemmer. Noen år har 53 uker, og da blir det to oddetallsuker etter hverandre. Tavla sier fra når det nærmer seg.

Når barnet ikke er her, står det for eksempel **Kommer søndag** på tavla. Skole, faste ting å huske og nedtellingen til faste treninger vises ikke. Oppdragene i huset går til de andre barna. Avtaler i kalenderen blir stående, og en juleavslutning eller forestilling kan ha både nedtelling og sjåfør som vanlig. Byttedagene står i kalenderen, og regnes som dager barnet er her.

### Posten

Skriv postnummeret under **Foreldre → Buss, post og avfall**. Da står det en liten konvolutt i kalenderen de dagene posten kommer, og **Posten kommer i dag** på tavla den dagen. Trykk på den når posten er hentet.

- **Norge, Sverige og Finland:** dagene hentes fra Posten, PostNord og Posti to ganger i døgnet. Bare postnummeret sendes dit.
- **Andre land:** velg ukedagene selv. Kommer posten på ulike dager annenhver uke, kan dere velge det. På røde dager vises den ikke.
- **La barna hente den:** legg til **Når posten skal hentes** under **Huset følger med**. Oppdraget dukker opp klokka 15 de dagene posten kommer.

### Hvem kjører?

![Valg av sjåfør, og nedtellingen når det er på tide å gå](img/tavla-ut-dora.png)

Trykk på en avtale på tavla, og velg hvem som kjører. En liten bil på avtalen viser sjåføren. Er bilen rød med et spørsmålstegn, har ingen sagt ja.

- **Hver uke:** velg sjåføren, og slå på **Det samme hver gang**. Dere kan fortsatt velge en annen for én dag.
- **Noen andre:** skriv et navn, for eksempel Bestemor. Velg **Går selv** eller **Trengs ikke** når ingen må kjøre.
- **Få spørsmål:** slå på **Spør hvem som kjører barna** under **Foreldre → Ut døra**. Det gjelder avtaler som bare er for barna, og som har en adresse.
- **Kvelden før:** foreldrene får et varsel for hver tur uten sjåfør, med knappen **Jeg kjører**. De får også beskjed når noen må være to steder samtidig.

### Når dere må gå

Åpne **Foreldre → Ut døra**. Der står turene deres, med når dere må gå, hvem som kjører og hva som skal være med. Trykk på en tur for å endre den, eller på **Ny tur** for å velge skolen eller en avtale. Alt settes på samme sted, og gjelder hver gang. For skolen kommer huskelista for dagen med av seg selv. Dere kan også trykke på avtalen på tavla, og så **Sett opp turen**.

Tjue minutter før kommer nedtellingen på tavla. Når det er ti minutter igjen, fyller den nettbrettet på veggen, med alt som skal være med. Trykk på tingene etter hvert som de er pakket, og på **Vi har gått** når dere går. Under **Slik sier tavla fra** på samme side kan dere endre hvor tidlig den begynner, la et lys blinke og få en høyttaler til å si fra.

### Adresse og reisetid

Begynn å skrive i feltet **Adresse eller sted** på en avtale, så kommer forslagene mens dere skriver. Dere kan skrive nummeret først eller sist. Velger dere bare en gate, skriver dere nummeret etterpå.

Når stedet er valgt, regner tavla ut reisetiden av seg selv. Velg **Bil**, **Buss**, **Sykkel** eller **Til fots**, og la **Minn oss på å gå** stå på hvis dere vil ha nedtelling. Alt kan endres senere under **Sett opp turen**. Tavla viser hvor lang tid det tar hjemmefra med bil, på sykkel eller til fots, og foreslår når dere må gå, med fem minutter ekstra. Tiden er uten kø. Velger dere **Buss**, ser dere hvilken avgang dere må ta for å være framme fem minutter før.

Søket går til Entur i Norge og [Transitous](https://transitous.org/sources) i andre land. Reisetiden kommer fra [FOSSGIS](https://routing.openstreetmap.de/about.html), med kart fra [OpenStreetMap](https://www.openstreetmap.org/copyright). Er noe feil på kartet, kan det [rettes der](https://www.openstreetmap.org/fixthemap). De får det dere skriver i adressefeltet, omtrent hvor dere bor, og adressen dere skal til, men ikke hva avtalen heter eller hvem den gjelder. Alt kan slås av under **Foreldre → Ut døra**.

### Fra der telefonen er

Er du ofte et annet sted enn hjemme før en avtale? Velg **Når skal det sjekkes?** under **Foreldre → Ut døra → Regn ut fra der telefonen er**, og hvem det gjelder. Da skjer dette før en avtale med adresse:

1. Home Assistant spør telefonen hvor den er, for eksempel en time før.
2. Du får et varsel med når du må dra, og hvor lang tid turen tar derfra. Reiser dere med buss, står avgangen der.
3. Når det er på tide, kommer varselet på nytt. Trykk **Veibeskrivelse** for å åpne kartet, eller **Jeg drar nå**.

Skal du hente barna først, tar tavla med turen innom hjemme. **Kart i varselet** velger mellom telefonens eget kart, Google Maps og Waze. Knappen **Veibeskrivelse** er også med i det vanlige varselet når avtalen har en adresse.

Telefonen må ha Home Assistant-appen med posisjon slått på, og være valgt under **Familien → Telefoner**. Svarer den ikke, brukes det siste stedet appen meldte. Finnes det ikke noe sted, får du det vanlige varselet. Si fra til dem det gjelder før du slår det på.

### Varsel på telefonen

Slå på **Varsel på telefonen**, så får dem turen gjelder, og den som kjører, beskjed på sin egen telefon. Varselet har knappen **Vi har gått**. Har ingen av dem en telefon, går det til foreldrene. Hvem som har hvilken telefon, velges under **Foreldre → Familien**.

Høyttaleren trenger en stemme i Home Assistant, for eksempel Piper eller Google Translate.

Til egne automasjoner sendes hendelsen `familie_oppdrag_ut_dora`, der `phase` er `snart` (når nedtellingen begynner), `fem` (fem minutter igjen) og `naa` (på tide å gå). Den har også `title`, `people`, `driver`, `leave`, `start` og `bring`, som er det som ikke er krysset av:

```yaml
triggers:
  - trigger: event
    event_type: familie_oppdrag_ut_dora
    event_data:
      phase: fem
actions:
  - action: light.turn_on
    target:
      entity_id: light.gang
```

### Huset følger med

![Oppdraget dukker opp på tavla og hos barnet når vaskemaskinen er ferdig](img/tavla-huset.png)

Oppvaskmaskinen er ferdig, og «Tømme oppvaskmaskinen» dukker opp hos barna av seg selv. Den som melder det først, får oppdraget, og da forsvinner det hos de andre. Er det ikke gjort ordentlig, sender dere det tilbake, og det ligger klart igjen.

Gå til **Foreldre → Oppdrag → Huset følger med**, trykk **Legg til**, og velg:

- **Oppvaskmaskin, vaskemaskin eller tørketrommel:** velg maskinen hvis den er i Home Assistant, eller smartpluggen den står i. Med smartplugg ser tavla på strømmen, og venter til maskinen har vært stille en stund. Starter noen maskinen på nytt, regnes den som tømt.
- **Når dunkene skal ut:** kommer klokka 16 dagen før tømming, og går bort klokka 12 på dagen. Tømmedagene må være lagt inn.
- **Noe annet:** en sensor som slår seg på, for eksempel at kattedoen er full. Oppdraget går bort når sensoren slår seg av.

**Vil dere bestemme selv om det legges ut?** Slå på **Spør foreldrene på telefonen først**. Den er av fra start. Når maskinen er ferdig, får dere et varsel med to knapper, på iPhone og Android:

- **Legg ut:** barna får oppdraget med en gang.
- **Ikke nå:** ingenting legges ut denne gangen.

Den som svarer først, bestemmer, og varselet forsvinner hos den andre. Svarer ingen, ser ikke barna oppdraget. Dere kan også legge det ut fra tavla. Telefonene velges under **tannhjulet → Voksne, tilgang og varsler**, og må ha Home Assistant-appen.

**Uten sensor eller smartplugg:** velg **Uten sensor, vi sier fra selv**. Når noen ser at maskinen er ferdig, trykker de på **+** ved huskelista, velger **Oppdrag** og trykker på maskinen. Da ligger oppdraget hos barna med en gang. Et trykk til tar det bort. Det trengs ingen PIN, for en voksen godkjenner uansett oppdraget etterpå. Knappene ligger også i den første fanen under **Foreldre**, og virker for dem som har sensor også.

Fra en knapp, en NFC-brikke eller en automasjon bruker du handlingen `familie_oppdrag.chore_ready`:

```yaml
action: familie_oppdrag.chore_ready
data:
  name: Oppvaskmaskinen
```

**Greit å vite:**

- Har barnet oppdraget fra før, brukes det, med samme belønning. Ellers lages det nytt. Belønningen endrer dere på oppdraget i lista til barnet.
- Har dere to like maskiner, trykk på den som er lagt inn, og så **Har dere en til?**.
- **Slutt å følge med** sletter oppdrag som ble laget her. Oppdrag dere hadde fra før, blir vanlige igjen.

Trykk på en av dem og så **Prøv** for å se hvordan det blir. Trengs det ikke likevel, trykk **Ikke nå**.

Til egne automasjoner sendes hendelsen `familie_oppdrag_huset`, med `name`, `kind`, `entity_id` og `tasks`. Med den kan for eksempel en høyttaler si fra.

### Bilde av oppdraget

Vil dere se hvordan det ble, kan dere be om et bilde. Det er av fra før, og slås på for ett oppdrag om gangen: **Foreldre → Oppdrag**, velg oppdraget, og slå på **Be om bilde når det er gjort**.

- Barnet kan ta bildet på tavla, så det trengs ingen telefon. Det kan også sende uten bilde.
- Dere får bildet i varselet og på foreldresiden, og godkjenner derfra.
- Bildet lagres bare i deres eget Home Assistant. Det slettes når dere har svart, og senest når noen sender et nytt bilde etter en uke.

### Tømmedager

- **Trondheim:** søk opp adressen.
- **Andre steder:** installer [Waste Collection Schedule](https://github.com/mampfes/hacs_waste_collection_schedule) fra Marketplace, og legg inn adressen der. Dagene kommer hit av seg selv.
- **Finnes ikke stedet deres:** legg inn dagene selv, for eksempel hver andre tirsdag.

Trykk på en dunk for å gi den samme farge som hjemme hos dere. Med varsel på får foreldrene beskjed kvelden før.

### Beskjeder

Skriv en beskjed under **Husk og beskjeder**, og velg hvor lenge den skal stå. Du kan også sende den til en telefon. Da kan den som får den, svare rett fra varselet, og svaret kommer på tavla.

Fra en automasjon bruker du handlingen `familie_oppdrag.send_message`:

```yaml
action: familie_oppdrag.send_message
data:
  message: Vaskemaskinen er ferdig
  days: 1
```

### Bilder

Legg til bilder rett fra telefonen, eller legg dem i mappen `familietavla` under **Media** i Home Assistant. Bildene vises når ingen har rørt tavla på en stund.

## Hvem er hjemme?

Velg en person fra Home Assistant på hvert familiemedlem. Er de borte, viser tavla stedet hvis de er i en sone du har laget, ellers bare «Ute». Uten valgt person står det ingenting.

# Familietavla

![Familietavla](img/tavla.png)

**Norsk** · [English](en/BOARD.md)

**På denne siden:** [Kom i gang](#kom-i-gang) · [Fanene](#fanene) · [Oppskrifter](#oppskrifter) · [Været](#været) · [Klar til i morgen?](#klar-til-i-morgen) · [Det foreldrene styrer](#det-foreldrene-styrer) · [Barn med to hjem](#barn-med-to-hjem) · [Hvem kjører, og når må dere gå?](#hvem-kjører-og-når-må-dere-gå) · [Huset følger med](#huset-følger-med) · [Når noe ikke virker](#når-noe-ikke-virker)

## Kom i gang

Det tar rundt ti minutter, og alt gjøres på tavla.

1. Åpne **Familien** i sidemenyen til Home Assistant. Ser du den ikke, slår du på tavla under **Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Familietavla**.
2. Trykk **Foreldre** nederst til høyre, og velg en PIN.
3. Følg **Kom i gang**. Den tar ett steg om gangen, og det er bare fire:

![Kom i gang på tavla](img/tavla-start.png)

| Steg | Hva dere gjør |
|---|---|
| Hvem bor her? | Legger inn de voksne. Barna er der fra før |
| Barnehage eller skole? | Trykker på hvert barn, og setter sted og tider |
| Hvilken kalender bruker dere? | Google, iCloud, eller en ny på tavla med ett trykk. [Hvilken passer oss?](KALENDERE.md) |
| Velg utseende | Velger mellom fem |

Dere kan hoppe over steg, eller gå rett til oversikten. Ferier, søppel, buss, bilder og resten legger dere inn når dere har lyst. I oversikten står det **Ikke satt opp** på det som gjenstår.

Til slutt setter dere tavla på [nettbrettet eller veggen](NETTBRETT.md).

### Dette skjer av seg selv

- **Røde dager** er lagt inn, og da er skole og barnehage borte fra kalenderen.
- **Fridager** gjør det samme: på en planleggingsdag eller i en ferie vises ikke skolen.
- **Ingenting står to ganger.** Ligger skole, ferier eller røde dager alt i Google eller iCloud, viser tavla dem bare én gang. Rekkefølgen dere legger det inn i, spiller ingen rolle.
- **Neste skolerute** hentes når den kommer. Foreldrene får beskjed, og bestemmer om den skal legges inn.

## Fanene

| Fane | Hva du gjør der |
|---|---|
| **I dag** | Ser dagen. Trykk **I morgen** for å se neste dag. Trykk på middagen for å velge rett, og på bussen for alle avganger |
| **Kalender** | Ser [dagen, uka eller måneden](#dag-uke-eller-måned), og legger inn avtaler |
| **Middag** | Velger middag for dagene som kommer. Hver rett husker varene sine, og kan ha en [oppskrift](#oppskrifter) |
| **Handleliste** | Skriver «2 l melk, brød, egg». Varene sorteres etter avdeling. **Tøm lista** tar bort alt, og krever PIN-koden til foreldrene |
| **Oppdrag** | Barna åpner sin egen side |
| **Foreldre** | Alt som krever en voksen |
| **Bytt** | Går til [Velgeren](STYRING.md#velgeren). Vises når [Styring](STYRING.md) eller [Hjemmesentral](HJEMMESENTRAL.md) er på |

### Dag, uke eller måned

![Kalenderen som dag og som måned](img/tavla-kalender.png)

Bytt med knappene øverst i kalenderen. Hver skjerm husker sitt valg, så nettbrettet kan vise uka og telefonen dagen.

- **Dag:** alle side om side, med middagen og en strek som viser hvor dere er i dagen.
- **Uke:** som før, tegnet på hver sin måte i de fem utseendene.
- **Måned:** en prikk i fargen til hver som skal noe. Trykk på en dag for å se avtalene. Jobb, skole og barnehage har ikke prikk, for de står nesten hver dag og skjuler det dere leter etter.

### Avtaler

![En avtale med adresse og beskrivelse, og skjemaet for å endre den](img/tavla-avtale.png)

- Skriv det som en setning: «Tannlege Alex fredag 14:30». Dag, tid og person fylles ut mens du skriver.
- Legg til adresse og beskrivelse nederst, for eksempel hva som skal være med. Med adresse får dere [reisetiden](TURER.md#adresse-og-reisetid) med en gang.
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

Planlegger dere middagene i Mealie, kan tavla vise dem ved siden av deres egne. Se [Middager fra Mealie](MEALIE.md).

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

## Været

![Hva dere bør ha på, og været time for time](img/tavla-vaer.png)

Trykk på været på forsiden. Øverst står det om dere bør ta med regntøy, og når regnet kommer og gir seg.

- **Når dere skal ut** viser været til hver avtale, med forslag til klær. Barna får regntøy, og de voksne paraply.
- **Time for time** viser temperatur og nedbør utover dagen, og dagene framover.

Været kommer fra den værtjenesten dere har i Home Assistant. Noen tjenester gir bare dager og ikke timer, og da viser tavla det som finnes. Hvilken som brukes, velger dere under **tannhjulet → Familietavla**.

## Klar til i morgen?

![Linja på forsiden, og lista der alt kan ordnes](img/tavla-morgen.png)

Fra kl. 18 står det en linje øverst ved huskelista, med det som mangler til neste dag. Trykk på den, så ordner dere alt på ett sted:

| Dette mangler | Slik ordner dere det | Når det er med |
|---|---|---|
| **Sjåfør** | Trykk på den som kjører | Avtalen trenger sjåfør, og ingen har sagt ja |
| **Middag** | Trykk på **Velg middag** | Dere bruker middagsplanen |
| **Ting i sekken** | Kryss av etter hvert | Det er lagt inn noe å [huske](#det-foreldrene-styrer) til neste dag |
| **Søpla ut** | Kryss av når dunkene er satt ut | Noe hentes neste dag |

Er alt gjort, står det **Alt er klart til i morgen**. Er det trangt på skjermen, står tingene i sekken bare inne i lista, så forsiden fortsatt får plass uten å rulle. **Husk noe** legger til en ny ting.

## Det foreldrene styrer

![Foreldre-fanen: godkjenning, ferie, buss og avfall, og skole](img/tavla-foreldre.png)

Fanen åpner med en oversikt i tre grupper: **Hver dag**, **Familien og dagene** og **Skjermen og huset**. Under hvert navn står det kort hva som er satt opp. Inne på en del er det viktigste åpent, og resten er foldet sammen. Trykk på en linje for å åpne den. **Kom i gang på nytt** ligger nederst i oversikten.

| Under | Hva |
|---|---|
| **Godkjenn** | Oppdrag, bøker og sparing som venter. Ekstra tid og ukepenger |
| **Oppdrag** | Lag og endre oppdrag for hvert barn |
| **Kalendere** | Velg kalendere, og få tavla i kalenderen på telefonen |
| **Ferie og fri** | Hent skoleruta, fyll inn barnehagens dager, legg inn andre fridager, og lag nedtellinger. Feriene telles ned av seg selv, men kan fjernes én og én, eller slås av |
| **Planer** | [Ukeplanen eller månedsplanen](#ukeplaner) fra skolen eller barnehagen, som PDF eller bilde |
| **Husk og beskjeder** | Ting som skal være med, én gang eller hver uke, og beskjeder til familien |
| **Buss, post og avfall** | Holdeplasser, dagene posten kommer, og tømmedager |
| **Ut døra** | [Hvem som kjører, nedtellingen, reisetid og varsler](TURER.md) |
| **Familien** | Hvem som bor her, barnehage eller skole, når barna er her, og hvem som har hvilken telefon |
| **Bilder** | Bilder når ingen bruker tavla, og mørk skjerm om natta |
| **Utseende** | [Huset, Kjøleskapet, Fargene, Døgnet eller Tidslinja](UTSEENDER.md) |
| **Styring** | [Lys, varme, musikk og dører](STYRING.md) i huset, laget av områdene i Home Assistant |
| **Hjemmesentral** | [Dashbordet for de voksne](HJEMMESENTRAL.md): hva som vises, og hvem som kommer inn |

### Barnehage og skole

Hvert barn har sitt eget sted: barnehage, barneskole, ungdomsskole eller videregående. Klokkeslettene settes for hver ukedag, og går barnet på SFO, vises det etter skolen. Går det bare noen dager, trykker dere av SFO på de andre. På fridager forsvinner skolen fra kalenderen av seg selv.

Ferier og fridager ligger under **Ferie og fri → Skole og barnehage**:

- **Barnehage:** barnehager har ingen felles rute. Fyll inn planleggingsdagene og ferien dere har fått fra barnehagen, så legges de inn samlet.
- **Barne- og ungdomsskole:** hentes for kommunen. Går barna på skole i hver sin kommune, henter du én gang for hver.
- **Videregående:** hentes for fylket.

Tavla husker hvor ruta kom fra, og ser etter ny én gang i uka. Sjekk alltid mot skolen. Planleggingsdager må ofte legges inn selv. Røde dager trenger dere aldri å legge inn.

### Ukeplaner

![Ukeplanen til Alex i stor visning på tavla, og siden der de voksne legger den inn](img/tavla-ukeplan.png)

Får dere en ukeplan fra skolen eller en månedsplan fra barnehagen, som PDF eller på papir, kan barna ha den på tavla.

1. Åpne tavla på telefonen, og gå til **Foreldre → Planer**.
2. Trykk **Legg inn** ved barnet, og velg om planen gjelder denne uka, neste uke, denne måneden, neste måned eller hver uke. **Hver uke** passer til en timeplan.
3. Trykk **Velg PDF eller bilde**. Du kan også ta bilde av planen på papir. Det er plass til åtte sider.
4. Trykk **Lagre**.

Da får forsiden knappen **Ukeplan** eller **Månedsplan**. Den finnes også i kalenderen og på barnets side under **Oppdrag**. Trykk **+** og **−** for å gjøre planen større og mindre. Fra fredag ettermiddag åpnes planen for neste uke, hvis den er lagt inn.

Planen forsvinner av seg selv når uka eller måneden er over. PDF-en gjøres om til bilder på telefonen din, så den også kan vises på eldre nettbrett. Den lagres bare i Home Assistant hos dere. Alle som bruker en skjerm med tavla, kan se den, på samme måte som kalenderen.

### Buss, trikk, tog og båt

Søk etter holdeplassen, velg linjene du bryr deg om, og skriv hvor lenge dere går dit. Da viser tavla når dere må gå. I Norge kommer tidene fra Entur, og i andre land fra Transitous. Dekningen i andre land varierer.

### Barn med to hjem

![Annenhver uke med bytte via skolen, og byttedagen i kalenderen](img/tavla-to-hjem.png)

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

### Hvem kjører, og når må dere gå?

![Valg av sjåfør, og nedtellingen når det er på tide å gå](img/tavla-ut-dora.png)

Velg sjåfør på avtalene, få en nedtelling når dere må gå, og se hvor lang tid turen tar med bil, buss, sykkel eller til fots. Vil dere, kommer det varsel på telefonen, regnet fra der du er.

**[Slik rekker dere det](TURER.md)**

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

**Uten sensor eller smartplugg:** velg **Uten sensor, vi sier fra selv**. Når noen ser at maskinen er ferdig, trykker de på **+** ved huskelista, velger **Oppdrag** og trykker på maskinen. Da ligger oppdraget klart med en gang. Et trykk til tar det bort. Det trengs ingen PIN, for en voksen godkjenner uansett barnas oppdrag etterpå. Knappene ligger også i den første fanen under **Foreldre**, og virker for dem som har sensor også.

**Er det de voksne som gjør det?** Velg **De voksne** i stedet for **Barna** under **Hvem kan ta det?**. Da kommer oppgaven på [kortene til dem dere velger](#oppgaver-til-de-voksne), og barna får den ikke. Den som krysser av først, tar den, og da forsvinner den hos de andre. Et trykk til samme dag angrer. Bytter dere fra barna til de voksne, ryddes oppdragene hos barna som når dere slutter å følge med.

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

Til egne automasjoner sendes hendelsen `familie_oppdrag_huset`, med `name`, `kind`, `entity_id` og `tasks`. Gjelder det de voksne, er `tasks` tom, og `adults` har `name` og `task` for hver av dem. Med den kan for eksempel en høyttaler si fra.

### Oppgaver til de voksne

![Kortene til mor og far, og oppgavene til en av dem](img/tavla-voksne.png)

De voksne kan ha sine egne oppgaver på tavla, uten penger, skjermtid og godkjenning. Det er av til dere slår det på under **Foreldre → Oppdrag → Oppgaver til de voksne**. Der velger dere også hvem som skal ha kort.

1. Trykk **Oppdrag** nederst, og velg den voksne.
2. Trykk **Ny oppgave**. Skriv hva som skal gjøres, og velg hvem og når.
3. Trykk på oppgaven når den er gjort. Trykk en gang til for å angre.

- **Hver uke:** velg én eller flere dager. Ble den ikke gjort, blir den liggende til neste gang.
- **Den som får tid:** oppgaven ligger hos alle de voksne til en av dem krysser den av.
- **Endre eller slette:** trykk **Ny oppgave**, og så **Se alt**.
- **Historikk:** knappen nederst viser hva de voksne har gjort, dag for dag. Det blir stående når en oppgave endres eller slettes. Slettes en voksen, står det uten navn. Oppgaver fra **Huset følger med** er også med. Vil dere ikke ha den, slår dere av **Vis historikk over det som er gjort** samme sted som kortene. Da skrives det ikke noe mer, men det som står der fra før, blir liggende i fila.
- Det trengs ingen PIN, akkurat som på huskelista.

### Bilde av oppdraget

Vil dere se hvordan det ble, kan dere be om et bilde. Det er av fra før, og slås på for ett oppdrag om gangen: **Foreldre → Oppdrag**, velg oppdraget, og slå på **Be om bilde når det er gjort**.

- Barnet kan ta bildet på tavla, så det trengs ingen telefon. Det kan også sende uten bilde.
- Dere får bildet i varselet og på foreldresiden, og godkjenner derfra.
- Bildet lagres bare i deres eget Home Assistant. Det slettes når dere har svart, og senest når noen sender et nytt bilde etter en uke.

### Tømmedager

- **Trondheim, Molde, Hustadvika, Aukra, Gjemnes og Rauma:** søk opp adressen.
- **Andre steder:** installer [Waste Collection Schedule](https://github.com/mampfes/hacs_waste_collection_schedule) fra Marketplace, og legg inn adressen der. Dagene kommer hit av seg selv.
- **Har dere sensorer med tømmedagene:** velg dem under **Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Familietavla → Avfallssensorer**, én for hver type avfall. Sensoren må vise en dato (`2027-01-06`, `2027-01-06 00:00:00` eller `06.01.2027`) eller hvor mange dager det er igjen. Navnet på sensoren vises på tavla, så kall den for eksempel «Restavfall».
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

## Når noe ikke virker

- **Siden ser gammel ut etter en oppdatering:** start Home Assistant på nytt, og last siden på nytt. På en datamaskin trykker du Ctrl og F5.
- **Kalenderen er tom, eller tar ikke imot avtaler:** se [Når kalenderen ikke gjør som du vil](KALENDERE.md#når-kalenderen-ikke-gjør-som-du-vil).
- **Tavla åpner seg ikke på nettbrettet:** se [Når siden ikke åpner seg](NETTBRETT.md#når-siden-ikke-åpner-seg).
- **Varselet kommer ikke:** se etter at telefonen er valgt under **Foreldre → Familien → Telefoner**, og at Home Assistant-appen har lov til å sende varsler. Godkjenning av oppdrag går til telefonene under **Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Voksne, tilgang og varsler**.
- **Reisetiden mangler:** velg adressen fra forslagene, og se etter at hjemstedet er riktig i Home Assistant under **Innstillinger → System → Generelt**. Tavla gjetter ikke når stedet ikke finnes på kartet, for eksempel «Hos Ella».

Hjelper ikke det, kan du [melde fra](https://github.com/chrisdrag87/familie-oppdrag/issues/new/choose). Legg ved diagnostikk: **Innstillinger → Enheter og tjenester → Familie-oppdrag**, trykk på de tre prikkene, og last ned. Vår del har bare antall og valg, aldri navn, adresser eller avtaler.

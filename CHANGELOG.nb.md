# Endringer

**Norsk** · [English](CHANGELOG.md)

## 0.8.8

To nye ting: Styring kan vise familiens eget dashbord fra Home Assistant, og middagene kan hentes fra Mealie. Begge er av til dere slår dem på. Takk til Philippe for ønsket om Mealie!

### Nytt: eget dashbord i Styring

- **Velg det** under **Foreldre → Styring → Hva skal Styring vise?**, og pek ut et av dashbordene deres i Home Assistant. Hjemmesentral endres ikke. [Slik virker det](docs/EGET-DASHBORD.md)
- **Velgeren** har nye tegninger i alle fem utseendene, med navnet på dashbordet.
- **Skjermer som er koblet til med kode**, logger inn i Home Assistant én gang. Bruk en egen bruker uten administrator.
- **PIN-koden til tavla gjelder ikke i dashbordet deres.** Alle som bruker skjermen, kan gjøre det den innloggede brukeren kan, også låse opp dører.
- **Gamle nettbrett:** er nettleseren for gammel for Home Assistant, sier tavla fra med en gang og tilbyr vanlig Styring eller **Prøv likevel**. Ellers sier den fra etter 30 sekunder. Eget dashbord virker ikke på iPad med iOS 12.
- **I appen til Home Assistant** åpnes dashbordet i appen.
- Dere kan skjule menyen til Home Assistant på en skjerm.
- Blir dashbordet slettet, vises vanlig Styring, og Foreldre får beskjed.

### Nytt: middager fra Mealie

- Middagsfanen, forsiden og oppskriftsvinduet viser planen fra [Mealie](https://mealie.io/), med bilde, porsjoner, ingredienser og steg. Varene kan legges på handlelista.
- Tavla henter bare, og endrer aldri planen i Mealie. Middagene derfra byttes i Mealie. Hvem som lager maten og når det skal spises, settes på tavla.
- **Dager uten middag i Mealie velger dere selv**, med **Hent oppskrift** og **Rettene våre** som før. Får dagen middag i Mealie senere, vises den derfra, og vinduet sier hva dere hadde valgt. Valget deres slettes ikke.
- Svarer ikke Mealie, vises sist hentede plan med en beskjed, også etter omstart.
- Krever Mealie 3.2.0 eller nyere og Mealie-integrasjonen. Bare måltider av typen middag tas med, og endringer kan ta et par minutter. [Slik virker det](docs/MEALIE.md)
- Slår dere Mealie av, gjelder bare deres egne middager. Ingenting slettes.

### Rettet

- **Familiebildene** kommer raskere: Home Assistant krymper hvert bilde bare én gang. Lappen på Kjøleskapet viser tegningen eller det forrige bildet til det neste er klart, og bildet byttes hvert femte minutt.
- **Gamle iPader (iOS 12):** lappen på Kjøleskapet kunne bli stående hvit, og det samme kunne skje med fargefeltene i Velgeren i Fargene. Et bilde tatt med kameraet kunne også bli borte, fordi siden ble tegnet på nytt eller Foreldre låste seg imens. Begge deler er rettet. Bildelappen og bilder fra kameraet er bekreftet på en ekte iPad.
- **Bilder, planer og bilde av oppdrag:** tavla venter mens dere velger eller sender, i høyst fem minutter om gangen, og sier fra når noe går galt.
- **Tegningene til middag:** kylling, pølser, burger, biff og ribbe fikk tegningen av kjøttkaker. Nå får bare kjøttkaker og lignende den, og resten får den nøytrale klokka.
- **Bytt middag:** linja «Dette trenger dere» med «Legg alle på lista» havnet øverst til venstre, bak vinduet.
- **Gamle filer etter oppdatering:** et bokmerke eller en snarvei på hjemskjermen med gammelt versjonsnummer i adressen hentet fortsatt gamle filer, når dere hadde valgt et annet utseende enn Huset.
- **Middag på mobil:** et langt navn på retten gikk oppi navnet på den som lager maten.
- **Menyen:** tallet ved Handleliste falt ned på egen linje på skjermer rundt 1180 punkter.
- **Velgeren:** barnas hoder i Fargene står på én rad, «nå» i Linja har luft over, og «Hjemmesentral» går ikke bak telefonen på svært smale skjermer.
- **Været på Kjøleskapet:** uten nedbør i vente sto graden alene på lappen. Nå står været i ord under, for eksempel «Skyet». På mobil er lappen like høy som datoen, og ikke bredere enn innholdet. På de smaleste telefonene dekker ikke «Ukeplaner» klokka lenger.
- **Kjøleskapet:** Velgeren får ikke lenger et stort, tomt ark på store skjermer.
- **Oppskriften på smale telefoner:** knappen for flere porsjoner havnet utenfor skjermen på 320 punkter.

### Når dere oppdaterer

- Start Home Assistant på nytt, og last siden på nytt på telefoner og nettbrett.
- Ingenting endres før dere slår på en av de nye tingene.

### Prøvd, og ikke prøvd

Middager og oppskrifter fra Mealie og vanlig Styring er prøvd på en ekte iPad med iOS 12.

**Ikke prøvd ennå:** eget dashbord på en nyere iPad eller i appen til Home Assistant. Si gjerne fra hvordan det går.

## 0.8.7

De voksne får oppgaver fra huset og en historikk, SFO kan velges for hver dag, og trykk på iPad treffer der de skal. De tre nyhetene og to av rettelsene er laget av [Erik Barsøe (hillmar)](https://github.com/hillmar). Tusen takk!

### Nytt

- **Huset følger med kan gi oppgaver til de voksne.** Velg **De voksne** i stedet for **Barna** når dere legger inn for eksempel vaskemaskinen. Oppgaven kommer på kortene til dem dere velger, og den som krysser av først, tar den.
- **Historikk for de voksne.** Knappen nederst på siden til hver voksen viser hva som er gjort, dag for dag, også det som kom fra huset. Alle som bruker tavla, kan se den. Vil dere ikke ha den, slår dere av **Vis historikk over det som er gjort** under **Foreldre → Oppdrag → Oppgaver til de voksne**.
- **SFO for hver skoledag.** Går barnet på SFO bare noen dager, trykker dere av SFO på de andre.

### Rettet

- **iPad:** raske trykk, for eksempel når dere taster PIN-koden, kunne flytte siden, og da traff trykkene feil sted. Nå blir siden stående.
- **Ukeplanen** kan også lukkes ved å trykke på det grå feltet rundt den.
- **Vinduene** hopper ikke til toppen når dere trykker på en bryter langt nede.
- **Brytere** beholder formen når navnet er langt.
- **Værvinduet:** rådet øverst, for eksempel «Kle dere godt i natt», ble klemt sammen til en liten rund flekk. Feilen kom i 0.8.5.

### Når dere oppdaterer

- Start Home Assistant på nytt, og last siden på nytt på telefonen og nettbrettet.
- Ingen innstillinger er endret. Historikken er på fra start, og begynner å telle etter oppdateringen. Den ligger i `config/familie_oppdrag/historikk-voksne.jsonl`.
- Hendelsen `familie_oppdrag_huset` har fått feltet `adults`. Egne automasjoner virker som før.
- Kommer dere fra 0.8.4 eller eldre, les først om [innloggingen som kom i 0.8.5](docs/INSTALL.md#fra-084-eller-eldre-til-085).

## 0.8.6

Tømmedager kan komme fra egne sensorer, og Foreldre ligger fast på alle mobiler. Sensorene er ønsket av en familie i en kommune uten oppslag.

> **Oppdaterer dere fra 0.8.4 eller eldre?** Les først om [innloggingen som kom i 0.8.5](docs/INSTALL.md#fra-084-eller-eldre-til-085). Nettbrett som ikke er logget inn, viser en kode første gang.

### Tømmedager fra sensorer

- **Velg sensorene** under **Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Familietavla → Avfallssensorer**, én for hver type avfall.
- **Tavla forstår** en dato (`2027-01-06`), en dato med klokkeslett (`2027-01-06 00:00:00`), norsk datoformat (`06.01.2027`) og hvor mange dager det er igjen.
- **Navnet på sensoren** vises på tavla, og bestemmer fargen på dunken. Kall den for eksempel «Restavfall».
- **Endrer sensoren seg,** følger tavla etter med en gang. Varselet kvelden før virker som for de andre tømmedagene.
- **Forstår ikke tavla datoen,** står det under **Foreldre** hvilken sensor det gjelder.
- Dere kan fortsatt bruke adressesøk, avfallskalender og dager dere legger inn selv, også sammen med sensorer.

**Hvorfor:** oppslaget dekker bare noen kommuner. Mange har alt laget sine egne sensorer, og skal slippe å legge inn dagene en gang til. [Slik virker det](docs/TAVLA.md#tømmedager)

### Nintendo Switch

- **Melding i Home Assistant** hvis Nintendo ikke svarer når dere fjerner Familie-oppdrag. Da kan konsollen fortsatt være låst, og meldingen sier hvilken det gjelder og hva dere gjør.

**Hvorfor:** før sto det bare i loggen, og der ser de færreste. Takk til Franck Nijhof for forslaget. [Mer om Switch](docs/KONSOLLER.md#nintendo-switch)

### Bedre på mobil

- **Foreldre kan ikke lenger dras sidelengs** på de smaleste mobilene. Knappene går ned på neste linje når det er trangt.
- **Navnene på utseendene** får plass på kortene sine.

**Når dere oppdaterer:** ta en [sikkerhetskopi](docs/BACKUP.md), start Home Assistant på nytt, og last siden på nytt på telefonen og nettbrettet. Ingen innstillinger er endret.

**Prøvd:** tømmedager og meldingen i en ekte Home Assistant, med oppdiktede sensorer og en oppdiktet Switch. Alle sidene under Foreldre er målt i fem utseender på fire mobilbredder, på norsk, dansk og engelsk.
**Ikke prøvd ennå:** med alle slags avfallssensorer, og på en ekte Switch. [Si gjerne fra hvordan det går](https://github.com/chrisdrag87/familie-oppdrag/issues).

## 0.8.5

De voksne kan ha egne oppgaver, og Styring viser vaskemaskinen. Begge deler er ønsket av en familie som bruker tavla. Den største endringen er likevel at **alt nå krever innlogging, også hjemme**. Den bør alle ta seg tid til å lese om.

### Les dette før dere oppdaterer

| Bruker dere … | Etter oppdateringen |
|---|---|
| Home Assistant-appen, eller en nettleser som er logget inn | Alt er som før |
| Et nettbrett eller en TV som **ikke** er logget inn | Skjermen viser en kode. Koble den til én gang, se under |
| Barnesiden på et eget nettbrett (`barn.html`) | Det samme: en kode, én gang |
| Barnesiden gjennom en egen webserver | **Slutter å virke** til dere har kopiert filene på nytt og byttet nginx-regelen. [Slik gjør dere det](docs/INSTALL.md#gjennom-en-egen-webserver) |
| Nintendo Switch med auto-stopp | Virker som før. Les om grensen under **Nintendo Switch** |

**Slik oppdaterer dere:**

1. Ta en [sikkerhetskopi](docs/BACKUP.md).
2. Oppdater i Marketplace, og start Home Assistant på nytt.
3. Last siden på nytt på telefonen og nettbrettet.
4. Viser et nettbrett en kode? Åpne Home Assistant på telefonen eller PC-en som administrator, og gå til **Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Koble til en skjerm**. Skriv inn koden og et navn, så åpner siden seg. Det tar et halvt minutt. [Med bilde](docs/NETTBRETT.md#koble-til-skjermen)

Oppdrag, penger, minutter, avtaler, innstillinger og PIN blir med videre.

### Tryggere: hva som er endret, og hvorfor

Vi har søkt om plass i katalogen til Marketplace. Der blir koden lest av andre før den slipper inn. Takk til Franck Nijhof, som gikk grundig gjennom den og fant dette:

**Innlogging overalt**

- **Før:** barnesiden var alltid åpen på nettverket hjemme. I nye oppsett var tavla det også, hvis dere ikke tok bort krysset. Det gjorde det enkelt med gamle nettbrett. Men det betydde at en gjest på nettverket kunne lese kalenderen, starte skjermtid og styre huset hvis Styring var på. Alt under **Foreldre** krevde PIN, også da.
- **Nå:** ingenting vises eller endres uten innlogging. Valget **Åpen uten innlogging hjemme** er borte.
- **Gamle nettbrett får sin egen nøkkel.** De klarer ofte ikke å vise innloggingen til Home Assistant. Derfor viser de en kode, som bare en administrator kan skrive inn. Koden gjelder i ti minutter og kan brukes én gang.
- **Dere ser skjermene under Foreldre → Skjermer,** og kan fjerne dem der. En skjerm som fjernes, er stengt ute med en gang.
- **En skjerm som kobles til fra barnesiden,** kommer bare inn på barnesiden. Den ser verken kalenderen eller Styring.

**Nintendo Switch**

- **Før:** grensen dere hadde satt i appen til Nintendo, ble skrevet over. Fjernet dere skjermen eller integrasjonen, kunne konsollen bli stående låst.
- **Nå:** grensen lagres før vi endrer noe, og settes tilbake når skjermen eller integrasjonen fjernes. Svarer ikke Nintendo med en gang, prøver vi igjen.
- **Mangler tallet på brukt tid, endres ingenting.** Før ble det regnet som null, og da kunne konsollen låse seg for tidlig.
- **Hadde dere Switchen i en eldre versjon?** Da vet vi ikke hva grensen var. Fjerner dere skjermen, settes den til uten grense. Sett den dere vil ha, i appen til Nintendo.

**Tidssonen**

- **Før:** dagen, uka og helgen fulgte alltid norsk tid. For en familie i New York begynte en ny dag klokka 18.
- **Nå:** den følger tidssonen i Home Assistant. For familier i Norge, Sverige og Danmark er det ingen forskjell.

**PIN**

- Fem feil gir fortsatt ti minutters pause. Nå telles hvert forsøk før koden sjekkes, så det ikke hjelper å sende mange på en gang.

### Oppgaver til de voksne

![Kortene til mor og far, og oppgavene til en av dem](docs/img/tavla-voksne.png)

- **Egne kort for de voksne** under **Oppdrag**, ved siden av barna. Oppgaven krysses av med ett trykk, og ett til angrer. Den har ingen penger, skjermtid eller godkjenning.
- **Én dag eller hver uke.** Det som ikke ble gjort, blir liggende til det er gjort, eller til neste gang det skal gjøres.
- **Den som får tid.** Oppgaven ligger hos alle de voksne til en av dem tar den.
- **Av til dere slår det på:** **Foreldre → Oppdrag → Oppgaver til de voksne**. Der velger dere også hvem som skal ha kort.

[Slik virker det](docs/TAVLA.md#oppgaver-til-de-voksne)

### Maskinene i Styring

- **Vaskemaskin, tørketrommel og oppvaskmaskin** er tegnet i rommet de står i, i alle fem utseender. Dere ser om de går, er ferdige eller står stille.
- **Minuttene igjen** vises når maskinen selv oppgir det. Står den i en smartplugg, står det «I gang».
- **Tømt:** ett trykk, så er «Ferdig» borte.
- **Barna må ikke ha oppdraget.** Velger dere ingen under **Huset følger med**, vises maskinen bare i Styring.
- Maskiner dere alt følger med på, kommer av seg selv når de har et område i Home Assistant.

[Slik virker det](docs/STYRING.md#maskinene)

### Bedre på mobil

- «Hvem er du?» har lavere kort når de voksne er med, så alle får plass.
- I **Kjøleskapet** la temperaturen seg oppå lange romnavn.

### For dere som bygger noe selv

- `/api/familie_oppdrag/barn/` og tavlas adresser svarer ikke lenger uten en innlogget Home Assistant-bruker. Skjermer med egen nøkkel bruker `/api/familie_oppdrag/skjerm/`.
- [`nginx-barn.conf`](docs/nginx-barn.conf) er ny, og webserveren må ha filen `skjerm.js` i tillegg til de andre.
- Nøkkelen er på 256 bit, og ligger i en informasjonskapsel siden selv ikke kan lese. Home Assistant lagrer bare et avtrykk av den. [Mer om sikkerhet](docs/SIKKERHET.md#skjermer-som-ikke-kan-logge-inn)

### Prøvd, og ikke prøvd

**Prøvd:** i en ekte Home Assistant med prøvemaskiner og en oppdiktet Switch, i alle utseender på mobil, nettbrett og stor skjerm, på norsk, dansk og engelsk, og i motoren til Safari.
**Ikke prøvd ennå:** på ekte telefoner, nettbrett og Switch, og med en maskin som selv oppgir minuttene igjen. [Si gjerne fra hvordan det ser ut hos dere](https://github.com/chrisdrag87/familie-oppdrag/issues).

## 0.8.4

En liten utgave som retter tavla på mobil. Bruker dere bare nettbrett, merker dere lite.

### Rettet på mobil

- **Kjøleskapet** kunne dras sidelengs, og klokka, datoen og været havnet utenfor skjermen. Feilen kom med 0.8.3.
- I **Kjøleskapet** står «I dag» og «I morgen» på én linje igjen.
- I **Døgnet** var været øverst kuttet på noen telefoner.
- I **Huset**, **Fargene** og **Tidslinja** stakk knappene øverst litt utenfor på smale telefoner, mest på engelsk.

### Bedre på mobil

- **Velgeren** er tegnet på nytt når både Familien, Styring og Hjemmesentral, eller to av dem med delt skjerm, er på. Hvert dashbord har sitt eget felt, og vises som en liten telefon ved siden av navnet.

### Demoen på nettet

- Den begynner med at dere velger utseende, har fått med Hjemmesentral, og virker også når lenken åpnes inne i Facebook. [Prøv den](https://chrisdrag87.github.io/familie-oppdrag/?lang=nb)

**Når dere oppdaterer:** ta en [sikkerhetskopi](docs/BACKUP.md), start Home Assistant på nytt, og last siden på nytt på telefonen. Ingen innstillinger er endret.

**Prøvd:** alle utseendene og fanene i tre telefonbredder, på norsk, dansk og engelsk, i nettleser på datamaskin.
**Ikke prøvd ennå:** på en ekte telefon. Si gjerne fra hvordan det ser ut hos dere.

## 0.8.3

Tavla er ikke lenger bare for familien. Den samme skjermen kan nå styre lys, varme, musikk og dører, og de voksne får sitt eget dashbord. Resten av utgaven gjør kvelden enklere og oppsettet kortere.

**Oppdaterer dere?** Alt dere har lagt inn, blir med videre, og Styring, Hjemmesentral og kameraer er av til dere slår dem på. Les [Når dere oppdaterer til 0.8.3](#når-dere-oppdaterer-til-083) nederst, særlig hvis tavla er åpen uten innlogging.

### Styr huset

- **Styring.** Lys, varme, musikk og dører fra tavla. Slå det på under **Foreldre → Styring**. Rommene lages av områdene dere alt har i Home Assistant, og tegnes i stilen til hvert av de fem utseendene. Dere kan skjule rom, slå sammen to rom, ta med brytere, og sette grenser for hvor varmt og kaldt det kan stilles. [Slik virker det](docs/STYRING.md)
- **Hjemmesentral, et dashbord for de voksne.** Klokke, vær, strøm, musikk, dører, avtaler og alle rommene på én skjerm, med egne sider for rom, sikkerhet, vær, strøm, musikk og kalender. [Slik virker det](docs/HJEMMESENTRAL.md)
  - **Oppsettet begynner med å sjekke områdene,** så ting havner i riktig rom. Ting uten område listes opp.
  - **Dere velger hvordan den fylles:** tavla gjør det for dere, eller dere velger alt selv. Fyller tavla ut, ser dere hva som er utelatt, og hvorfor: brytere, signallys, det som finnes dobbelt, og målere som ikke måler lufta i rommet.
  - **Alt kan endres etterpå:** rom, rekkefølge, hver enkelt ting, sidene i menyen og strømmålerne.
  - **PIN for å åpne** hvis dere vil. Den kan også slås av på enkelte skjermer.
  - **God natt:** hold knappen inne, så slås alle lysene av og musikken settes på pause.
- **Kameraer** i Hjemmesentral, hvis dere slår det på. Bildene vises bare på skjermer som er logget inn i Home Assistant, aldri på en tavle som er åpen uten innlogging. [Les mer](docs/HJEMMESENTRAL.md#kameraer)
- **Velgeren.** Er Styring eller Hjemmesentral på, står det **Bytt** nederst til høyre. Der velger dere mellom Familien, Styring og Hjemmesentral. Er skjermen ikke i bruk, går den tilbake dit av seg selv, og foreslår det som passer nå. Dere velger hvor lenge den skal vente. [Slik virker det](docs/STYRING.md#velgeren)
- **PIN hver gang** noen vil låse opp en dør eller åpne en port. Det gjelder begge dashbordene, og kan ikke slås av.

### Hverdagen på tavla

- **Klar til i morgen?** Fra kl. 18 viser forsiden hva som mangler til neste dag: sjåfør, middag, ting i sekken og søpla som skal ut. Et trykk åpner lista, og der ordner dere alt på ett sted. [Slik virker det](docs/TAVLA.md#klar-til-i-morgen)
- **Været med ett trykk.** Trykk på været på forsiden. Tavla sier om dere bør ta med regntøy, når regnet kommer og gir seg, og hva dere bør ha på til hver avtale. **Time for time** viser temperatur og nedbør, og dagene framover. [Slik virker det](docs/TAVLA.md#været)
- **Kalenderen som dag, uke eller måned.** Bytt med knappene øverst. Dagen viser alle side om side, og måneden har en prikk til hver som skal noe. Hver skjerm husker sitt valg. [Slik virker det](docs/TAVLA.md#dag-uke-eller-måned)
- **Plan for en hel måned.** Barnehager gir ofte ut én plan for måneden. Nå kan den legges inn for denne eller neste måned, som PDF eller bilde. Derfor heter det **Planer** under **Foreldre**, og ikke lenger Ukeplaner. [Slik virker det](docs/TAVLA.md#ukeplaner)
- **Tømmedager fra RIR.** Bor dere i Molde, Hustadvika, Aukra, Gjemnes eller Rauma, kan dere søke opp adressen under **Foreldre → Buss, post og avfall**. Takk til @knutiv4r for forslaget og den grundige beskrivelsen ([#1](https://github.com/chrisdrag87/familie-oppdrag/issues/1)).

### Enklere å sette opp

- **Ny oversikt under Foreldre.** Sidemenyen med alle delene er borte. I stedet åpner fanen med tre grupper: **Hver dag**, **Familien og dagene** og **Skjermen og huset**. Under hvert navn står det kort hva som er satt opp.
- **Kom i gang er fire steg, ikke sju,** og tar ett om gangen: hvem som bor her, barnehage eller skole, kalender og utseende. Resten legger dere inn når det passer.
- **Mindre på skjermen om gangen.** Inne på hver del er det viktigste åpent, og resten er foldet sammen. Ingen innstillinger er fjernet.
- **Hele veien til innstillingen.** Er det ikke valgt telefoner for varsler, viser tavla nå nøyaktig hvor dere gjør det i Home Assistant.

### Rettet

- På Android-nettbrett lukket tastaturet seg med en gang når dere trykket i et tomt felt, for eksempel i «Ny avtale». Nå blir det stående, også i beskjeder og oppskrifter. En feilmelding i et åpent vindu blir heller ikke borte når tastaturet lukkes.
- «Hver 3. uke», «Hver 4. uke» og lignende på tømmedagene sto på norsk også når tavla var på dansk eller engelsk.

### Veiledning

- To nye sider: [Velgeren og Styring](docs/STYRING.md) og [Hjemmesentral](docs/HJEMMESENTRAL.md).
- [Tavleguiden](docs/TAVLA.md) har fått med været, kalenderen, Klar til i morgen og den nye oversikten. Alle bildene er tatt på nytt.
- [Sikkerhetssiden](docs/SIKKERHET.md#styring-og-hjemmesentral) forklarer hvem som kan styre hva.

### Når dere oppdaterer til 0.8.3

1. Ta en [sikkerhetskopi](docs/BACKUP.md), slik dere bør før alle oppdateringer.
2. Oppdater i Marketplace, og start Home Assistant på nytt.
3. Last siden på nytt på hver skjerm. Ser den gammel ut på en datamaskin, trykk Ctrl og F5.

| Dette merker dere med en gang | Dette er av til dere slår det på |
|---|---|
| Linja **Klar til i morgen?** fra kl. 18 | Styring |
| Den nye oversikten under **Foreldre** | Hjemmesentral, og PIN for å åpne den |
| Dag, uke og måned i kalenderen | Kameraer |
| Værmeldingen når dere trykker på været | Velgeren og **Bytt**, som kommer med Styring eller Hjemmesentral |

- **Er tavla åpen uten innlogging hjemme?** Slår dere på Styring, kan alle på nettverket deres styre lys, varme og musikk. Slår dere på Hjemmesentral, kan de også se hvem som er hjemme, om dørene er låst, og strømforbruket. Bruk **Krev PIN for å åpne**, eller krev innlogging, hvis andre bruker nettverket. [Les om sikkerheten](docs/SIKKERHET.md#styring-og-hjemmesentral)
- **Se over områdene i Home Assistant** før dere slår på Styring eller Hjemmesentral. Det sparer dere for mest rydding etterpå.
- **Nytt fra nettet:** bare tømmedagene fra RIR, og bare hvis dere søker opp adressen. Når dere søker, sendes adressen til både Trondheim Renholdsverk og RIR. [Se hva som sendes](docs/SIKKERHET.md#hva-som-hentes-fra-nettet)

**Prøvd:** Styring og Velgeren i Safari på en ekte iPad, og alt i et eget prøveoppsett av Home Assistant og i nettlesermotoren til Safari.
**Ikke prøvd ennå:** Hjemmesentral på en ekte iPad eller iPhone, og noe av det nye på nettbrett som bare har Safari 12. Si gjerne fra hvordan det går.

### Kommer i 0.9.0

Styring av Spotify, radio, Music Assistant, YouTube Music med mer, med høyttalervelger.

## 0.8.2

- **Ukeplanen fra skolen.** Legg inn ukeplanen som PDF eller bilde under **Foreldre → Ukeplaner**, for denne uka, neste uke eller hver uke. Barna åpner den med ett trykk på forsiden, i kalenderen eller på sin egen side. [Slik virker det](docs/TAVLA.md#ukeplaner)
- **Ukenummeret** står nå på forsiden i alle utseendene. I kalenderen står det øverst, som før.
- I Kjøleskapet lå «Heng opp en tegning» litt oppå tegningen på eldre iPader. Det er rettet.

## 0.8.1

- Når dere har hentet en oppskrift og valgt dag på telefonen, kunne knappen **Legg den til søndag** ligge skjult bak knappene nederst. Nå blas det fram til den.
- Byttet dere språk tilbake til norsk mens tavla sto åpen, ble ukedager og måneder stående på det forrige språket.
- Forsiden får plass på ett nettbrett uten å bla, i alle utseendene når dere er fire i familien. Før lå de nederste beskjedene gjemt under fanene i Huset, Døgnet og Tidslinja.
- Knappen **Legg til** under **Husk og beskjeder** stikker ikke lenger utenfor kortet på telefonen.

## 0.8.0

Den største utgaven så langt. Tavla hjelper dere nå med å rekke ting: hvem som kjører, når dere må gå, og hvor lang tid turen tar. Oppskrifter havner rett på middagen, og oppdrag dukker opp av seg selv når maskinen er ferdig.

**Oppdaterer du fra en eldre utgave?** Les [Når dere oppdaterer](#når-dere-oppdaterer-til-080) nederst.

### Kalender og turer

- **Hvem kjører?** Velg sjåfør på en avtale, for én dag eller hver uke. En rød bil med spørsmålstegn viser at ingen har sagt ja. Kvelden før får foreldrene spørsmål på telefonen, med knappen **Jeg kjører**. De får også beskjed når noen må være to steder samtidig. [Slik virker det](docs/TURER.md#hvem-kjører)
- **Ut døra.** Tavla teller ned når dere må gå, og viser hva som skal være med. Det gjelder skolen også, og den sier fra om nedbør. Et lys kan blinke, og en høyttaler kan si det. [Slik virker det](docs/TURER.md#når-dere-må-gå)
- **Adresse og reisetid.** Få forslag mens du skriver adressen, og se med en gang hvor lang tid turen tar med bil, buss, sykkel eller til fots. Med buss ser dere hvilken avgang dere må ta. [Slik virker det](docs/TURER.md#adresse-og-reisetid)
- **Fra der telefonen er.** Er du på jobb før en avtale, kan tavla regne fra der du er, og si fra når du må dra. Varselet åpner veibeskrivelsen i Apple Kart, Google Maps eller Waze. Av til dere slår det på. [Slik virker det](docs/TURER.md#fra-der-telefonen-er)
- **Barn med to hjem.** Velg annenhver uke eller annenhver helg, hvilken dag dere bytter, og unntak for ferier. Tavla viser når barnet kommer. [Slik virker det](docs/TAVLA.md#barn-med-to-hjem)
- **Posten.** Se hvilke dager posten kommer. Dagene hentes i Norge, Sverige og Finland, og andre steder velger dere dem selv. [Slik virker det](docs/TAVLA.md#posten)
- **Merkedager** som julaften, nyttårsaften, morsdag og farsdag står i kalenderen. Kan slås av.
- **Nedtellinger** til ferier kan fjernes én og én, eller slås av. En bursdag som har vært, teller ned til neste år.
- **Private kalendere.** Dere velger tydeligere om en kalender skal vises, bare vise «Opptatt», eller være skjult.

### Middag og handleliste

- **Oppskrifter.** Lim inn lenken fra for eksempel Matprat, Godt, Meny eller Oda, eller lim inn teksten. Velg antall porsjoner, og lag maten ett steg om gangen i stor skrift, med klokke. [Slik virker det](docs/TAVLA.md#oppskrifter)
- **Varsel til den som lager mat.** Tavla vet hvor lang tid retten tar, og når dere spiser. Derfor kan den si når maten må i gang. Av til dere slår det på. [Slik virker det](docs/TAVLA.md#varsel-til-den-som-lager-mat)
- **Middag til en annen tid.** Flytt middagen én dag, eller fast på en ukedag. Tidslinja viser hvem som er opptatt når. [Slik virker det](docs/TAVLA.md#middag-til-en-annen-tid)
- **Varene følger middagen.** Bytter dere middag eller tar den bort, kan varene bli med ut av handlelista. Det dere har skrevet selv, blir stående.
- **Tøm lista** med ett trykk og PIN-koden til foreldrene.
- **Bedre handleliste.** Flere varer havner i riktig hylle, og mengder fra oppskrifter rundes av til noe som kan kjøpes.

### Barn og oppdrag

- **Huset følger med.** Oppdraget dukker opp av seg selv når oppvaskmaskinen, vaskemaskinen eller tørketrommelen er ferdig, når dunkene skal ut, når posten skal hentes, eller når en annen sensor sier fra. Uten sensor legger dere det ut selv med to trykk. Den som er først, får det. [Slik virker det](docs/TAVLA.md#huset-følger-med)
- **Spør foreldrene først.** Vil dere bestemme selv om oppdraget skal ut, får dere et varsel med **Legg ut** og **Ikke nå**.
- **Bilde av oppdraget**, hvis dere vil. Av fra før, og slås på for ett oppdrag om gangen. Bildet kan tas på tavla, kommer i varselet, og slettes når dere har svart. [Slik virker det](docs/TAVLA.md#bilde-av-oppdraget)

### Varsler

- **Hver sin telefon.** Velg telefon til hver person, så går varslene til den de gjelder.
- **Varsel når dere må gå**, med knappene **Vi har gått** og **Veibeskrivelse**. Av til dere slår det på. [Slik virker det](docs/TURER.md#varsel-på-telefonen)

### Utseende

- **Nytt utseende: Kjøleskapet.** Dagen som lapper, bilder og bokstavmagneter på kjøleskapsdøra. Det gjelder også barnas sider og foreldresiden. [Se utseendene](docs/UTSEENDER.md)

### Rettet

- Vinduene hopper ikke lenger til toppen når dere trykker på noe langt nede.
- Mens Home Assistant starter, står det en vanlig beskjed i stedet for en teknisk feil, og det dere skrev, blir sendt når den er klar.
- Ferie i familiens egen kalender og skoleferien samme dag vises bare én gang, også når de heter noe forskjellig for hvert barn.
- Avtaler fra tavla havner aldri i en kalender som bare viser «Opptatt».

### Til egne automasjoner

- Hendelsene `familie_oppdrag_ut_dora` og `familie_oppdrag_huset`, og handlingen `familie_oppdrag.chore_ready`. [Eksempler](docs/TAVLA.md#huset-følger-med)

### Når noe ikke virker

- **Feilrapport.** Last ned diagnostikk fra integrasjonen, og legg den ved når du [melder fra](https://github.com/chrisdrag87/familie-oppdrag/issues/new/choose). Vår del har bare antall og valg, ikke navn, adresser eller avtaler.

### Når dere oppdaterer til 0.8.0

- Alt dere har lagt inn, blir med videre. Ta likevel en [sikkerhetskopi](docs/BACKUP.md) først, slik dere bør før alle oppdateringer.
- **Nytt fra start:** merkedagene i kalenderen, og adresseforslag og reisetid. Når dere skriver en adresse eller åpner en avtale med adresse, slås den opp hos Entur eller Transitous, og ruta regnes ut av FOSSGIS. Det kan slås av under **Foreldre → Ut døra**. [Se hva som sendes](docs/SIKKERHET.md#hva-som-hentes-fra-nettet)
- **Av til dere slår det på:** alle nye varsler, posisjon fra telefonen, og bilde av oppdrag.
- **Endres ikke hos dere:** hvem som må logge inn, vakten på skjermene og utseendet. Bare nye oppsett får tavla åpen uten innlogging på nettverket hjemme, og vakten av fra start. [Les om sikkerheten](docs/SIKKERHET.md#familietavla)
- Laster dere ned igjen en eldre utgave enn 0.8.0, kan det hende Marketplace ikke finner filen. Hent den i så fall fra [siden med utgaver](https://github.com/chrisdrag87/familie-oppdrag/releases).
- Varslene er prøvd på en ekte iPhone. På Android er de laget etter veiledningen til Home Assistant-appen, men ikke prøvd på en ekte telefon ennå. Si gjerne fra hvordan det går.

## 0.7.0

- **Nytt utseende på barnas sider og foreldresiden**, med de samme [fire utseendene](docs/UTSEENDER.md#barnas-sider-og-foreldresiden) som tavla. Barnet kan velge sitt eget.
- **Barnets side:** det som kan gjøres nå, står øverst, og det som venter eller er gjort, er samlet under. Dyr, tegninger til oppdrag og skjermer, og en stor nedtelling når skjermtiden går. På telefon ligger fanene nederst.
- **Foreldresiden:** det som venter, står først, bonustid gis med ett trykk, og oppdragene er en ryddig liste.
- **Dansk** på alle sider, varsler og innstillinger, med dansk [forside](README.da.md), [installasjonsguide](docs/da/INSTALL.md) og [demo](https://chrisdrag87.github.io/familie-oppdrag/?lang=da).
- **Danske helligdager** er innebygd, så barnehage og skole forsvinner av seg selv de dagene.
- **Handlelista** kjenner igjen vanlige danske varer og setter dem i riktig avdeling.
- Beløp i andre kroner enn norske vises kortere på barnets side: «15 / 20 kr».
- Tekstene på tavla sier Marketplace i stedet for HACS.
- **Oppgradering:** språket er det samme som før. Bruker dere ikke tavla, ser barnas sider og foreldresiden også ut som før, til dere velger et utseende under **Foreldre → Utseende**.

## 0.6.0

- **Familietavla.** Én side for hele familien med faner for i dag, kalender, middag, handleliste, oppdrag og foreldre. Fire utseender. [Kom i gang](docs/TAVLA.md).
- **Kalender:** Google, iCloud, lokal eller abonnement. Skriv avtalen som en setning, og legg til adresse og beskrivelse.
- **Middag og handleliste** som henger sammen, sortert etter avdeling.
- **Buss og avfall:** neste avgang med når dere må gå, og tømmedager med varsel kvelden før.
- **Barnehage, skole og SFO** for hvert barn. Ferier rett fra skoleruta, også neste skoleår. Skolen forsvinner på fridager og røde dager.
- **Kom i gang** på tavla viser stegene ett for ett. Kalendere velges også der.
- **Ingenting står to ganger**, selv om skole og ferier alt ligger i Google eller iCloud.
- **Tavla i kalenderen på telefonen:** abonner på skoletider, fridager, middager og tømmedager.
- **Beskjeder** til tavla og telefonen, med svar rett fra varselet. Ny handling: `familie_oppdrag.send_message`.
- **Bilder** når ingen bruker tavla, og mørk skjerm om natta.
- **Virker i vanlig nettleser** på gamle nettbrett, på adressen `/tavla`. Kan åpnes uten innlogging hjemme hvis du velger det.
- **Engelsk** på alle sider, varsler og innstillinger, med valuta og klokke fra Home Assistant. Flere språk kan legges til med én fil.
- **[Demo i nettleseren](https://chrisdrag87.github.io/familie-oppdrag/)**, så alle kan prøve uten å installere.
- Veiledning på norsk og engelsk, med egne sider for tavla, kalendere og nettbrett.
- **Oppgradering:** tavla er av til du slår den på, og språket er norsk til du bytter det. Alt annet er som før.

## 0.5.0

- **Flere barn.** Hvert barn har egne oppdrag, penger, regler, historikk, sensorer og side i menyen.
- **Skjermtid er valgfritt** for hvert barn, og kan slås av og på senere.
- **Auto-stopp uten automasjoner.** Legg til Nintendo Switch, PlayStation 5 og 4, Xbox, Apple TV, TV eller andre skjermer, så stopper integrasjonen dem når tiden er ute. Med vakt, bryter for voksne og varsel hvis noe ikke stopper.
- Ny [guide](docs/KONSOLLER.md) for å få konsollene inn i Home Assistant.
- Økter avsluttes på sekundet.
- De voksnes side heter nå **Foreldre** i menyen.
- På et felles nettbrett velger barnet navnet sitt først.
- Hendelsen `familie_oppdrag_event` har feltene `child` og `child_id`, og handlingene for bonustid, utbetaling og nullstilling har feltet `child`.
- Rettet: **Slett** på et oppdrag virket ikke.
- Krever Home Assistant 2026.8 eller nyere.
- Oppsett fra 0.4 flyttes automatisk. Sensorene beholder navnene sine, og egne automasjoner virker som før. Det går ikke an å gå tilbake til 0.4 uten en sikkerhetskopi.

## 0.4.1

- **Sikkerhet:** barnets API krever innlogging når det brukes utenfra. Hjemme er alt som før.
- Barnets side i Home Assistant-appen virker fortsatt utenfra, med barnets egen innlogging.

## 0.4.0

- **Reglene endres nå i innstillingene:** gratistid, dagsmaks, penger, bokbonus, sparing, helg og enheter.
- Du velger hvilke skjermer barnet bruker, og hvilke huset stopper. Før var dette låst i koden.
- Du velger navnene på de voksne barnet kan spørre. Uten navn står det «en voksen».
- Barnets side får adresse etter barnets navn, for eksempel `/alex`.
- Oppsettet finnes på engelsk.
- Eget ikon.
- «Hjem»-knappen på en kopi av barnesiden er av fra start, og slås på med `<meta name="hjem">`.
- Ny dokumentasjon med bilder, og `tools/demo.py` for å prøve sidene uten Home Assistant.
- Oppsett fra tidligere utgaver beholder reglene og enhetene sine.

## 0.3.0

- Apple TV er med som skjerm.
- Gratistiden kan begrenses til noen av skjermene.

## 0.2.0

- Barnets side trenger ikke lenger kode.
- De voksnes side har PIN, som kontrolleres på serveren.

## 0.1.0

- Første utgave: oppdrag, godkjenning fra varsel, skjermtid, sparing, bokbonus, ukepenger og bonustid.

# Sikkerhet

**Norsk** · [English](en/SECURITY.md)

## Hvem kan hva

| Hvem | Hvordan | Kan |
|---|---|---|
| Barnet | Ingen innlogging hjemme, Home Assistant-bruker utenfra | Se status og historikk, melde oppdrag og bøker, starte og stoppe tid, be om å spare tid |
| Voksne | Home Assistant-bruker valgt som forelder, og PIN | Godkjenne, gi bonustid, endre oppdrag, markere utbetaling, nullstille |
| Voksne, fra varsel | Knapp i varselet | Godkjenne eller avvise det varselet gjelder. Krever ikke PIN |
| Alle på tavla | Home Assistant-bruker, eller åpen hjemme hvis du velger det | Se og endre avtaler, middag, handleliste og ting å huske |
| Administrator | Home Assistant-administrator | Det samme som voksne, og fjerne PIN-en |

Reglene kontrolleres på serveren. Barnet kan ikke godkjenne noe eller endre saldoen, uansett hva som sendes fra nettbrettet.

## Barnets side er åpen hjemme

På nettverket hjemme har barnets API (`/api/familie_oppdrag/barn/`) ingen innlogging, så et nettbrett på veggen virker uten bruker. Alle på nettverket kan lese fornavn, oppdrag, beskjeder og historikk for alle barna, og melde oppdrag i navnet deres. Gi gjester et eget gjestenett, og bruk bare fornavn eller et kallenavn.

Utenfra kreves en innlogget Home Assistant-bruker. Det gjelder både Nabu Casa og adresser som ikke hører til et hjemmenett. Selve siden `barn.html` kan lastes uten innlogging, men den inneholder ingenting om familien.

**Har du en egen proxy foran Home Assistant,** må den sende med hvor besøkende kommer fra (`X-Forwarded-For`), og være lagt inn under `trusted_proxies`. Ellers ser alle ut til å være hjemme.

## Familietavla

Når du setter opp Familie-oppdrag, er det krysset av for at **tavla åpnes uten innlogging hjemme**. Det gjør det enkelt på nettbrett og TV. Du kan ta bort krysset der, eller slå det av senere under **tannhjulet → Familietavla**. Har du oppgradert fra 0.7 eller eldre, beholder du det du hadde.

Slå det av hvis andre enn familien bruker nettverket, for eksempel i bofellesskap eller når gjester får passordet til wifi. Når det er på, gjelder dette:

- Alle på nettverket deres kan se avtaler med adresse og beskrivelse, bilder, beskjeder og hvem som er hjemme.
- De kan også legge til, endre og fjerne avtaler, middager og varer.
- Alt under **Foreldre** krever fortsatt PIN.
- Utenfra kreves innlogging uansett.
- Tavla svarer bare på IP-adresser, navn på hjemmenettet (for eksempel `homeassistant.local`) og adressene Home Assistant er satt opp med. Bruker du et annet navn, legg det inn under **Innstillinger → System → Nettverk**.
- Kommer besøkende gjennom en proxy som ikke forteller hvem de er, kreves innlogging.

Foreldre med PIN kan velge hvilke av kalenderne i Home Assistant som vises. Kalendere som er satt til å bare vise «Opptatt», sendes til tavla uten tittel, sted og beskrivelse. Nettleseren får dem aldri. Hvem som er opptatt, vises, også når navnet bare står i tittelen. Avtaler dere skriver på tavla, havner aldri i en slik kalender.

## Styring og Hjemmesentral

Begge er av til dere slår dem på. Er tavla åpen uten innlogging hjemme, kan alle på nettverket deres bruke dem, akkurat som resten av tavla.

| Hva | Hvem |
|---|---|
| Lys, varme og musikk, låse og lukke, gardiner | Alle som kan åpne tavla |
| Låse opp en dør eller åpne en port | Bare med PIN, hver gang |
| Åpne Hjemmesentral | Alle som kan åpne tavla, eller bare med PIN hvis dere slår det på |
| Kamerabilder | Bare skjermer som er logget inn i Home Assistant, aldri en åpen tavle. Av fra start |

- Tavla kan bare styre det den viser. Skjulte ting, og ting uten område, kan ikke styres herfra. Det kontrolleres på serveren.
- Varmen kan bare stilles innenfor grensene dere har satt.
- Andre nettsider kan ikke styre huset gjennom nettleseren til noen hjemme.
- Hjemmesentral viser hvem som er hjemme, om dørene er låst, og strømforbruket. Slå på PIN hvis andre bruker nettverket.
- **Vis på denne skjermen** er for ryddighet, ikke sikkerhet. Valget ligger i nettleseren. Bruk PIN for å holde noen ute.

## Abonnementet til telefonen

Abonnementet er av fra start. Slår dere det på, lages en lang, tilfeldig lenke. Google og Apple kan ikke logge inn, så lenken er selve nøkkelen, også utenfra.

- Den gir bare det tavla lager selv: skoletider, fridager, middager og tømmedager. Avtaler fra kalenderne deres er aldri med, og ingenting kan endres.
- Barnas fornavn og skoletider er med, men ikke navnet på skolen.
- Bruker dere Google, henter og lagrer Google innholdet.
- Lager dere en ny lenke, eller slår abonnementet av, slutter den gamle å virke med en gang.

## Hva som hentes fra nettet

Integrasjonen har ingen egen server og samler ikke inn noe. Tavla henter dette, og bare når du har lagt det inn:

| Hva | Fra | Hva som sendes |
|---|---|---|
| Avganger i Norge | Entur | Holdeplassen. Når du søker: søkeordet og omtrentlig sted |
| Avganger i andre land | [Transitous](https://transitous.org/) | Det samme |
| Forslag til adresser | Entur i Norge, [Transitous](https://transitous.org/) i andre land | Det dere skriver i adressefeltet, og omtrentlig sted |
| Reisetid | Adressen søkes opp som over. Ruta kommer fra [FOSSGIS](https://routing.openstreetmap.de/about.html) | Punktet dere skal til, og punktet hjemme rundet av til rundt hundre meter |
| Reisetid med buss | Entur i Norge, Transitous i andre land | Det samme, og når dere skal være framme |
| Reisetid fra der telefonen er (av til dere slår det på) | FOSSGIS, eller Entur og Transitous for buss | Hvor telefonen er, rundet av til rundt hundre meter, og punktet dere skal til |
| Tømmedager der tavla har oppslag | Trondheim Renholdsverk og RIR | Adressen du søker opp. Søket går til begge, og dagene hentes fra den du velger |
| Skoleferier i Norge | skoleruta.com | Kommunen eller fylket |
| Skoleferier og røde dager i andre land | [OpenHolidays API](https://www.openholidaysapi.org/) | Landet og regionen |
| Oppskrifter | Siden dere limer inn lenken til | Bare at noen åpner siden, idet dere henter den |

Skoleferiene sjekkes én gang i uka så lenge de står under **Hentes av seg selv**. Omtrentlig sted er rundet av til rundt ti kilometer. Alle ser også IP-adressen din, som ved vanlig nettbruk. Trykker du **Åpne i kart** på en avtale, åpnes adressen i Google Maps.

Adresseforslag og reisetid kan slås av under **Foreldre → Ut døra**. Posisjonen til en telefon brukes bare når dere har slått på **Regn ut fra der telefonen er**, bare for dem dere har valgt, og bare rett før en avtale med adresse. Den vises ikke på tavla, lagres ikke av Familie-oppdrag, og sendes uten navn. Trykker noen **Veibeskrivelse**, åpnes adressen i kartet på telefonen.

Navn, hva avtalene heter, beskjeder, bilder og oppdrag blir aldri sendt til disse tjenestene. Beskjeder du sender til en telefon, går gjennom Home Assistant-appen.

**Bilde av et oppdrag** tas bare når dere har bedt om det for det oppdraget. Det lagres hos dere, og vises bare for foreldrene, gjennom en adresse som er signert og går ut. Det slettes når dere har svart.

**Ukeplaner** leses på telefonen din og lagres hos dere. De sendes aldri til noen tjeneste på internett, og slettes når uka er over. Alle som kan se tavla, kan se dem.

## PIN

PIN-en lagres som en saltet scrypt-hash. Fem feil gir ti minutters pause. Siden låses igjen etter en stund uten bruk, og når Home Assistant starter på nytt.

## Varselknapper

Er brukeren bak knappetrykket kjent, må det være en forelder. Appen sender ikke alltid med hvem brukeren er, og da godtas trykket. Send derfor bare foreldrevarsler til telefonene til de voksne.

## Melde fra om sikkerhetsfeil

Bruk **Report a vulnerability** under fanen **Security** på GitHub, eller lag en Issue uten detaljer hvis knappen ikke finnes.

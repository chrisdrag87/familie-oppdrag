# Konsoller og auto-stopp

**Norsk** · [English](en/CONSOLES.md)

Integrasjonen kan stoppe skjermene selv når tiden er ute. Du trenger ingen automasjoner. Det er tre steg:

1. Få konsollen inn i Home Assistant. Det gjør du én gang, og guiden for hver av dem står under.
2. Gå til **Innstillinger → Enheter og tjenester → Familie-oppdrag → Legg til skjerm**. Velg typen, og så enheten. Finnes det bare én av den typen, er den allerede valgt.
3. Bestem om [vakten](#vakten-er-av-fra-start) skal være på. Den er av fra start.

| Skjerm | Stopper av seg selv | Slås på når tiden starter | Trenger |
|---|---|---|---|
| [Nintendo Switch](#nintendo-switch) | Ja, den låses | Ja, den åpnes | Nintendo-konto til en voksen |
| [PlayStation 5](#playstation-5) | Ja, den går i hvilemodus | Ja | MQTT og appen PS5 MQTT |
| [PlayStation 4](#playstation-4) | Ja, den går i hvilemodus | Ja, fra hvilemodus | Mobilappen PS4 Second Screen, eller PS5 MQTT |
| [Xbox](#xbox) | Ja, den slås av | Bare i hvilemodus | Microsoft-konto til en voksen |
| [Apple TV](#apple-tv) | Ja | Ja | Ingen konto |
| [TV, PC og andre](#tv-pc-og-andre-skjermer) | Ja, med det du velger | Ja, med det du velger | Smartplugg, TV eller ruter i Home Assistant |

> **Lagre spillet i tide.** Barnet ser nedtellingen på siden sin, og får varsel ti minutter før hvis telefonen er satt opp. Avtal at spillet lagres før tiden er ute.

## Vakten er av fra start

Skjermen stoppes når tiden er ute. Men på PlayStation, Xbox, Apple TV og TV kan barnet slå den på igjen selv, for eksempel med kontrolleren. Da stoppes den **ikke** en gang til, med mindre vakten er på.

I vinduet der du velger enheten, heter vakten **Stopp den også når den brukes uten godkjent tid**.

| | Vakten er av (fra start) | Vakten er på |
|---|---|---|
| Tiden er ute | Stoppes | Stoppes |
| Barnet slår den på igjen uten tid | Ingenting skjer | Stoppes etter 20 sekunder |
| En voksen vil bruke den | Bare å slå på | Trykk **Jeg skal bruke den** på Foreldre-siden først, ellers stoppes den etter 20 sekunder |

- **Slå den på** hvis barnet skal holde seg til tiden uten at dere følger med.
- **La den være av** hvis dere voksne bruker skjermen mye, eller hvis dere stoler på avtalen.

**Endre det senere:** gå til **Innstillinger → Enheter og tjenester → Familie-oppdrag**, åpne menyen på skjermen og velg å konfigurere den på nytt.

Nintendo Switch har ikke dette valget. Den er alltid låst når ingen har godkjent tid.

## Nintendo Switch

Bruker integrasjonen [Nintendo Switch parental controls](https://www.home-assistant.io/integrations/nintendo_parental_controls/), som følger med Home Assistant.

1. Sett først opp foreldrekontroll på Switchen med appen til Nintendo, hvis du ikke har gjort det.
2. Bruk en datamaskin eller telefon som **ikke** har Nintendos foreldreapp.
3. Gå til **Innstillinger → Enheter og tjenester → Legg til integrasjon**, og søk etter **Nintendo Switch parental controls**.
4. Åpne lenken i vinduet og logg inn med kontoen til den voksne.
5. På siden der du skal velge person: høyreklikk på knappen og **kopier lenken**. Ikke trykk på den.
6. Lim hele lenken inn i feltet i Home Assistant, og send inn.

**Slik virker det:** Switchen er låst når ingen har godkjent tid. Når barnet starter, åpnes den med akkurat så mange minutter. Når tiden er ute, eller barnet stopper før, låses den igjen.

**Greit å vite:**

- Switchen må være på nett. Styringen går gjennom Nintendo, så det kan ta et minutt eller to.
- Spiller barnet uten nett, gjelder den siste grensen Switchen fikk.
- Grensen er høyst 360 minutter per dag.
- **Grensen dere hadde fra før, tas vare på.** Fjerner dere skjermen eller hele Familie-oppdrag, settes den tilbake. Hadde dere Switchen i en eldre versjon enn 0.8.5, vet vi ikke hva den var. Da settes den til uten grense.
- **Svarer ikke Nintendo når dere fjerner Familie-oppdrag,** får dere en melding i Home Assistant. Åpne da appen til Nintendo, og sett grensen dere vil ha.
- **Svarer ikke Nintendo,** eller mangler tallet på brukt tid, endres ingenting. Det prøves igjen til det virker.

## PlayStation 5

Den innebygde PlayStation-integrasjonen kan bare vise hva som spilles. For å stoppe konsollen trengs appen [PS5 MQTT](https://github.com/FunkeyFlo/ps5-mqtt), som ikke er laget av Sony eller oss.

**På konsollen:**

1. **Innstillinger → System → Remote Play** (fjernspilling): slå på Remote Play.
2. **Innstillinger → System → Strømsparing → Funksjoner tilgjengelige i hvilemodus**: slå på at konsollen holder seg tilkoblet internett, og at den kan slås på fra nettverket.

**I Home Assistant:**

3. Sett opp [MQTT](https://www.home-assistant.io/integrations/mqtt/) hvis du ikke har det. Den enkleste megleren er appen Mosquitto broker.
4. Legg til `https://github.com/FunkeyFlo/ps5-mqtt` som app-kilde, og installer **PS5 MQTT**. Ikke velg «edge».
5. Start appen, åpne nettsiden dens og koble til konsollen slik den viser.

**Slik virker det:** konsollen settes i hvilemodus når tiden er ute.

**Greit å vite:**

- Barnet kan vekke konsollen igjen med kontrolleren. Vil dere hindre det, slå på [vakten](#vakten-er-av-fra-start). Den er av fra start.
- Når en voksen skal spille, trykker du **Jeg skal bruke den** på Foreldre-siden først.
- Gi konsollen fast adresse i ruteren.

## PlayStation 4

Bruker integrasjonen [Sony PlayStation 4](https://www.home-assistant.io/integrations/ps4/), som følger med Home Assistant.

1. På konsollen: gå til innstillingene for strømsparing, og funksjoner som er tilgjengelige i hvilemodus. Slå på at konsollen holder seg tilkoblet internett, og at den kan slås på fra nettverket.
2. Installer mobilappen **PS4 Second Screen** fra Sony, og sjekk at den finner og kan styre konsollen.
3. I Home Assistant: **Legg til integrasjon → Sony PlayStation 4**, og følg stegene. Når den ber deg koble til fra mobilen, gjør du det i PS4 Second Screen.
4. På konsollen: **Innstillinger → Tilkoblingsinnstillinger for mobilapp → Legg til enhet**. Skriv koden du får, inn i Home Assistant.

**Greit å vite:**

- Barnet kan vekke konsollen igjen med kontrolleren. Vil dere hindre det, slå på [vakten](#vakten-er-av-fra-start). Den er av fra start.
- Har du alt PS5 MQTT, kan den styre PS4 også: slå på `include_ps4_devices` i innstillingene til appen. Da trenger du ikke stegene over.

## Xbox

Bruker integrasjonen [Xbox](https://www.home-assistant.io/integrations/xbox/), som følger med Home Assistant.

1. På konsollen: **Innstillinger → Enheter og tilkoblinger → Eksterne funksjoner**: slå på eksterne funksjoner.
2. Vil du at konsollen skal slås på når tiden starter, må strømvalget være **Hvilemodus**. Den bruker da mer strøm når den er av.
3. I Home Assistant: **Legg til integrasjon → Xbox**, og logg inn. Det må være kontoen til en voksen.

**Greit å vite:** barnet kan slå på konsollen igjen med kontrolleren. Vil dere hindre det, slå på [vakten](#vakten-er-av-fra-start). Den er av fra start. Når du velger enheten, må du velge konsollen, ikke en spiller.

## Apple TV

Bruker integrasjonen [Apple TV](https://www.home-assistant.io/integrations/apple_tv/), som følger med Home Assistant.

1. Pass på at Apple TV og Home Assistant er på samme nettverk.
2. Home Assistant finner den vanligvis selv under **Innstillinger → Enheter og tjenester**. Ellers velger du **Legg til integrasjon → Apple TV**.
3. Skriv inn PIN-kodene som vises på TV-en. Kommer det ingen kode, sjekker du at AirPlay er på og tillater alle på samme nettverk.

**Greit å vite:** dette setter boksen i dvale. Om TV-en også slås av, avhenger av TV-en. Vil du være sikker, velger du heller TV-en som skjerm.

## TV, PC og andre skjermer

Velg typen **TV**, **PC**, **Mobil eller nettbrett** eller **Annet**, og så det som skal slås av. Du kan velge flere ting.

| Hva du har | Velg | Husk |
|---|---|---|
| TV i Home Assistant | TV-en (`media_player`) | |
| Smartplugg | Bryteren til pluggen | Slå på «Slå på igjen når tiden starter». Bruk den bare på skjermer som tåler å miste strømmen, ikke på PC og konsoller |
| Ruter som kan stenge nettet for en enhet | Bryteren for enheten | Slå på «Slå på igjen når tiden starter» |
| Ruter med bryter som **blokkerer** når den er på | Bryteren for enheten | Slå også på «Omvendt» |
| Noe helt annet | Et skript du har laget | Skript kan bare stoppe, ikke starte |

Å stenge wifi stopper ikke spill uten nett, og heller ikke en telefon med mobildata. For PC og iPhone er skjermtiden fra [Microsoft Family Safety](https://www.microsoft.com/microsoft-365/family-safety) og Apple ofte sikrere.

## Voksen bruker skjermen

Skjermer som integrasjonen styrer, får en bryter som heter «Voksen bruker». Den ligger også på Foreldre-siden under **Skjermer**. Mens den er på, stoppes ikke skjermen. Den slår seg av selv klokken fire om natten hvis skjermen er av.

## Når noe ikke stopper

Integrasjonen prøver tre ganger. Er skjermen fortsatt på, får foreldrene varsel, og det står på Foreldre-siden.

- Sjekk at enheten er tilgjengelig i Home Assistant, og at du kan slå den av derfra.
- Er konsollen byttet eller lagt inn på nytt, åpner du skjermen med tannhjulet og velger enheten igjen.

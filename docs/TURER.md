# Rekke det: sjåfør, nedtelling og reisetid

**Norsk** · [English](en/TRIPS.md)

Tavla hjelper dere å komme dere ut døra. Dere bestemmer selv hvor mye av dette dere vil bruke.

| Jeg vil … | Gå hit |
|---|---|
| vite hvem som kjører til treningen | [Hvem kjører?](#hvem-kjører) |
| ha en nedtelling på tavla om morgenen | [Når dere må gå](#når-dere-må-gå) |
| se hvor lang tid turen tar, også med buss | [Adresse og reisetid](#adresse-og-reisetid) |
| få vite når jeg må dra fra jobb | [Fra der telefonen er](#fra-der-telefonen-er) |
| få beskjed på telefonen når vi må gå | [Varsel på telefonen](#varsel-på-telefonen) |

## Hvem kjører?

![Valg av sjåfør, og nedtellingen når det er på tide å gå](img/tavla-ut-dora.png)

Trykk på en avtale på tavla, og velg hvem som kjører. En liten bil på avtalen viser sjåføren. Er bilen rød med et spørsmålstegn, har ingen sagt ja.

- **Hver uke:** velg sjåføren, og slå på **Det samme hver gang**. Dere kan fortsatt velge en annen for én dag.
- **Noen andre:** skriv et navn, for eksempel Bestemor. Velg **Går selv** eller **Trengs ikke** når ingen må kjøre.
- **Få spørsmål:** slå på **Spør hvem som kjører barna** under **Foreldre → Ut døra**. Det gjelder avtaler som bare er for barna, og som har en adresse.
- **Kvelden før:** foreldrene får et varsel for hver tur uten sjåfør, med knappen **Jeg kjører**. De får også beskjed når noen må være to steder samtidig.

## Når dere må gå

Åpne **Foreldre → Ut døra**. Der står turene deres, med når dere må gå, hvem som kjører og hva som skal være med. Trykk på en tur for å endre den, eller på **Ny tur** for å velge skolen eller en avtale. Alt settes på samme sted, og gjelder hver gang. For skolen kommer huskelista for dagen med av seg selv. Dere kan også trykke på avtalen på tavla, og så **Sett opp turen**.

Tjue minutter før kommer nedtellingen på tavla. Når det er ti minutter igjen, fyller den nettbrettet på veggen, med alt som skal være med. Trykk på tingene etter hvert som de er pakket, og på **Vi har gått** når dere går. Under **Slik sier tavla fra** på samme side kan dere endre hvor tidlig den begynner, la et lys blinke og få en høyttaler til å si fra.

## Adresse og reisetid

![Reisetiden i skjemaet for avtalen, og varselet på telefonen når det er på tide å dra](img/tavla-reise.png)

Begynn å skrive i feltet **Adresse eller sted** på en avtale, så kommer forslagene mens dere skriver. Dere kan skrive nummeret først eller sist. Velger dere bare en gate, skriver dere nummeret etterpå.

Når stedet er valgt, regner tavla ut reisetiden av seg selv. Velg **Bil**, **Buss**, **Sykkel** eller **Til fots**, og la **Minn oss på å gå** stå på hvis dere vil ha nedtelling. Alt kan endres senere under **Sett opp turen**. Tavla viser hvor lang tid det tar hjemmefra med bil, på sykkel eller til fots, og foreslår når dere må gå, med fem minutter ekstra. Tiden er uten kø. Velger dere **Buss**, ser dere hvilken avgang dere må ta for å være framme fem minutter før.

Søket går til Entur i Norge og [Transitous](https://transitous.org/sources) i andre land. Reisetiden kommer fra [FOSSGIS](https://routing.openstreetmap.de/about.html), med kart fra [OpenStreetMap](https://www.openstreetmap.org/copyright). Er noe feil på kartet, kan det [rettes der](https://www.openstreetmap.org/fixthemap). De får det dere skriver i adressefeltet, omtrent hvor dere bor, og adressen dere skal til, men ikke hva avtalen heter eller hvem den gjelder. Alt kan slås av under **Foreldre → Ut døra**.

## Fra der telefonen er

Er du ofte et annet sted enn hjemme før en avtale? Velg **Når skal det sjekkes?** under **Foreldre → Ut døra → Regn ut fra der telefonen er**, og hvem det gjelder. Da skjer dette før en avtale med adresse:

1. Home Assistant spør telefonen hvor den er, for eksempel en time før.
2. Du får et varsel med når du må dra, og hvor lang tid turen tar derfra. Reiser dere med buss, står avgangen der.
3. Når det er på tide, kommer varselet på nytt. Trykk **Veibeskrivelse** for å åpne kartet, eller **Jeg drar nå**.

Skal du hente barna først, tar tavla med turen innom hjemme. **Kart i varselet** velger mellom telefonens eget kart, Google Maps og Waze. Knappen **Veibeskrivelse** er også med i det vanlige varselet når avtalen har en adresse.

Telefonen må ha Home Assistant-appen med posisjon slått på, og være valgt under **Familien → Telefoner**. Svarer den ikke, brukes det siste stedet appen meldte. Finnes det ikke noe sted, får du det vanlige varselet. Si fra til dem det gjelder før du slår det på.

## Varsel på telefonen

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

# Installation

**Dansk** · [Norsk](../INSTALL.md) · [English](../en/INSTALL.md)

Du skal bruge Home Assistant 2026.8 eller nyere. Fra 2026.11 er Marketplace indbygget, og opdateringerne kommer derfra. På 2026.8 til 2026.10 hedder det samme HACS og skal installeres først. Afprøvet på Home Assistant 2026.12.

## 1. Tilføj integrationen

Følg trinnene i [README](../../README.da.md#installer).

Uden Marketplace: kopier mappen `custom_components/familie_oppdrag` til `config/custom_components/`, genstart Home Assistant, og tilføj integrationen.

## 2. Vælg, hvem der er voksne, og sæt beskeder op

Åbn **Indstillinger → Enheder og tjenester → Familie-oppdrag → tandhjulet**, og vælg **Voksne, adgang og beskeder**.

| Felt | Eksempel | Hvad det gør |
|---|---|---|
| Hvem barnet kan spørge | `Mor, Far` | De navne, barnet ser på sin side |
| Forældre | vælg brugere | Kun disse kan godkende. Vælger du ingen, gælder det administratorerne |
| Beskeder til forældrene | vælg telefoner | Hvem der får besked, når barnet melder noget |
| Sprog | `Auto` | Sproget på siderne, tavlen og beskederne. Auto følger Home Assistant |

Mangler en telefon på listen, skal Home Assistant-appen åbnes på den først.

Barnets egen telefon vælges med **tandhjulet** ved barnet. Så får barnet besked ti minutter før, tiden er gået, og når den er gået.

Prøv det: meld en opgave fra barnets side, og godkend den fra beskeden.

## 3. Vælg PIN

Åbn **Forældre** i sidemenuen. Den første voksne vælger den PIN, som er fælles for alle voksne.

## 4. Sæt autostop op

Følg guiden for konsoller på [norsk](../KONSOLLER.md) eller [engelsk](../en/CONSOLES.md). Du kan springe det over og gøre det senere.

## 5. Sæt familietavlen op

Åbn **Familien** i sidemenuen og så **Forældre → Kom i gang**. Siden fører jer igennem det på dansk. Den lange vejledning findes på [norsk](../TAVLA.md) og [engelsk](../en/BOARD.md).

**Skoleferier** lægger I selv ind under **Forældre → Ferie og fri**. Helligdage er der allerede.

## 6. Giv barnet sin side

**På barnets telefon:** installer Home Assistant-appen, og log ind med en almindelig bruger til barnet, ikke en administrator. Siden ligger i menuen under barnets navn.

**På en tablet hjemme:** åbn denne adresse i browseren med adressen til dit Home Assistant:

```
http://homeassistant.local:8123/familie_oppdrag_static/barn.html
```

Første gang viser tabletten en kode. Skriv den i Home Assistant under **Familie-oppdrag → tandhjulet → Tilslut en skærm**. Siden virker kun på netværket hjemme. Med flere børn vælger de deres navn først. Skal tabletten kun tilhøre ét barn, tilføjer du navnet: `barn.html?barn=Alex`. På iPad kan du lægge den på hjemmeskærmen med **Del → Føj til hjemmeskærm**.

## Opdatere

Opdater i Marketplace, og genstart Home Assistant. Regnskabet, opgaverne og PIN-koden følger med. Tag gerne en sikkerhedskopi først. Genindlæs så siden på telefonen og tabletten.

### Fra 0.8.4 eller ældre til 0.8.5

Alt kræver nu login, også hjemme. Før kunne alle på netværket åbne barnets side, og i nye opsætninger også tavlen, hvis I ikke fjernede krydset.

- **Viser en tablet eller et tv en kode?** Så er skærmen ikke logget ind i Home Assistant. Åbn Home Assistant som administrator på telefonen eller pc'en, og gå til **Indstillinger → Enheder og tjenester → Familie-oppdrag → tandhjulet → Tilslut en skærm**. Skriv koden og et navn, så åbner siden sig. Det gøres én gang for hver skærm.
- **På iPad:** læg tavlen på hjemmeskærmen først, og åbn den derfra, før I tilslutter den.
- **Skal en skærm ikke længere have adgang?** Fjern den under **Forældre → Skærme**.
- **Går barnets side gennem jeres egen webserver?** Så virker den ikke, før I har kopieret filerne igen, også `skjerm.js`, og skiftet nginx-reglen. Se [vejledningen på norsk](../INSTALL.md#gjennom-en-egen-webserver) eller [engelsk](../en/INSTALL.md#through-your-own-web-server).
- **Nintendo Switch:** grænsen, I havde i forvejen, gemmes nu og sættes tilbage, når I fjerner skærmen. Havde I Switchen i en ældre version, sættes den til ingen grænse.

Nyt i 0.8.5 er også **Opgaver til de voksne**, som I slår til under **Forældre → Opgaver**, og vaskemaskinen på Styring. Hele listen findes på [norsk](../../CHANGELOG.nb.md) og [engelsk](../../CHANGELOG.md).

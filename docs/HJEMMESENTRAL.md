# Hjemmesentral

**Norsk** · [English](en/HOME-CENTRE.md)

![Forsiden i Hjemmesentral, og siden for strøm](img/hjemmesentral.png)

Et dashbord for de voksne: klokke, vær, strøm, musikk, dører, avtaler og alle rommene på én skjerm. Det står i [Velgeren](STYRING.md#velgeren) ved siden av Familien, og bruker de samme områdene i Home Assistant som Styring. Dere trenger ikke ha Styring på for å bruke Hjemmesentral.

**På denne siden:** [Sett det opp](#sett-det-opp) · [Hva tavla utelater, og hvorfor](#hva-tavla-utelater-og-hvorfor) · [Sidene](#sidene) · [Endre det etterpå](#endre-det-etterpå) · [Kameraer](#kameraer) · [Strøm](#strøm) · [Hvem kommer inn?](#hvem-kommer-inn) · [Når noe ikke stemmer](#når-noe-ikke-stemmer)

## Sett det opp

![Sjekken av områdene, og valgene for ett rom](img/hjemmesentral-oppsett.png)

Åpne **Foreldre → Hjemmesentral**, og trykk **Sett opp**. Det er tre steg, og ingenting vises før dere trykker **Ta i bruk**.

### 1. Er alt i riktig rom?

Dette er det viktigste steget. Hjemmesentral vet bare det områdene forteller. Ligger en lampe i feil område, havner den i feil rom her også.

1. Åpne Home Assistant, og gå til **Innstillinger → Områder, etiketter og soner**.
2. Åpne hvert rom, og se at enhetene som ligger der, hører hjemme der.
3. Skjul det dere ikke vil se noe sted. Det som er skjult i Home Assistant, blir aldri med.
4. Kom tilbake til tavla, og trykk **Se på nytt**.

Tavla viser hva den fant i hvert rom, og lister opp ting som mangler område. De kan ikke være med før de har fått et.

### 2. Hvordan vil dere fylle den?

| | **Fyll ut for oss** | **Vi velger alt selv** |
|---|---|---|
| Fra start | Lys, varme, musikk, dører og målinger som hører til rommene | Tomme rom |
| Nye ting i Home Assistant | Kommer med av seg selv | Må slås på |
| Passer for | De fleste, når områdene er i orden | Dere som vil ha få ting, eller full kontroll |

### 3. Se over rommene

Hvert rom viser hvor mange ting som er med, og hvor mange som er utelatt. Trykk på et rom for å se dem og endre. Når det ser riktig ut, trykker dere **Ta i bruk**.

## Hva tavla utelater, og hvorfor

Fyller tavla ut selv, tar den bare med det som hører hjemme i et rom. Alt annet står i lista med en grunn, og kan slås på med ett trykk.

| Grunn | Hva det er |
|---|---|
| **Bryter. Ta den med hvis den styrer noe dere bruker** | En bryter kan styre hva som helst, også ting som ikke bør slås av fra en skjerm på veggen |
| **Signallys på en enhet** | Den lille lampa på en ruter, stikkontakt eller sensor |
| **Lysene i gruppa er med hver for seg** | En lysgruppe der alle lysene alt er med |
| **TV** | Slås på hvis dere vil styre den herfra |
| **Samme høyttaler er med fra før** | Høyttaleren finnes i flere integrasjoner |
| **Rommet har en slik måling fra før** | Én temperatur, én fuktighet og én CO₂ er nok. En måler som måler både temperatur og fukt, går foran |
| **Måler ikke lufta i rommet** | Målere i kjøleskap, fryser, vann, gulv, ovn og datamaskiner |
| **Uten kontakt nå** | Lys og annet som er av akkurat nå, blir med når kontakten er tilbake. En måling som mangler, må dere slå på selv, eller la tavla se på nytt |

## Sidene

| Side | Hva den viser |
|---|---|
| **Hjem** | Klokka med strømforbruket rundt, været, musikken, hvem som er hjemme, det som er åpent, de neste avtalene, og alle rommene |
| **Rom** | Alt i ett rom: lys med demping, varmt og kaldt lys og farger, varme, høyttalere, dører, luft og varslere |
| **Sikkerhet** | Dører, låser og porter, de siste hendelsene, varslere for røyk, gass og vann, bevegelse, og batterier med 15 % eller mindre |
| **Kamera** | Bare hvis dere slår det på. Trykk på et bilde for å se det stort |
| **Vær** | Time for time, og dagene framover |
| **Strøm** | Forbruket nå, i dag og de siste tolv timene |
| **Musikk** | Alle høyttalerne |
| **Kalender** | Avtaler og middager den neste uka |

En side vises bare når den har noe å vise. **God natt** på forsiden slår av alle lysene og setter musikken på pause. Hold den inne, så den ikke slås på ved et uhell. Dører og varme røres ikke.

De siste hendelsene er de åtte siste fra de to siste døgnene. Rett etter en omstart av Home Assistant telles ikke de første to minuttene, for da ser alt nytt ut.

## Endre det etterpå

Trykk **Rediger** i menyen, eller åpne **Foreldre → Hjemmesentral**.

- **Rommene:** vis eller skjul rom og ting, og flytt rommene opp og ned.
- **Forsiden og menyen:** velg om det skal stå avtaler eller et kamera nederst til høyre, og hvilke sider som er med i menyen.
- **Velgeren:** **Delt skjerm** eller **Som utseendet**. Er både Familien, Styring og Hjemmesentral på, brukes alltid delt skjerm.
- **Vis på denne skjermen:** slå det av på skjermen på barnerommet, og la det være på i gangen. Valget gjelder bare den skjermen dere står ved, og ligger i nettleseren. Tømmer dere nettleseren, må dere velge på nytt. Skal noen holdes ute, bruker dere [PIN](#hvem-kommer-inn).
- **Sett opp på nytt:** begynn på nytt med de tre stegene.

Slår dere sammen eller skjuler rom i [Styring](STYRING.md), gjelder sammenslåingen her også. Det dere skjuler, velges hver for seg.

## Kameraer

Kameraer er av til dere slår dem på under **Foreldre → Hjemmesentral → Kameraer**.

- **Bildene vises bare på skjermer som er logget inn i Home Assistant.** Åpner dere tavla uten innlogging, for eksempel på adressen `/tavla`, står det at dere må logge inn. Slik kan ikke gjester på nettverket se kameraene deres.
- Vil dere ha dem på et nettbrett, åpner dere **Familien** i sidemenyen i Home Assistant og logger inn der.
- Dere får et bilde som skiftes ut hvert tiende sekund på forsiden og hvert tredje sekund på kamerasiden. Det er ikke video.

## Strøm

Har dere satt opp **Energi** i Home Assistant, finner tavla målerne selv. Ellers velger dere dem under **Foreldre → Hjemmesentral → Strøm**.

- **Forbruk nå** er en måler i W eller kW, for eksempel fra Tibber Pulse eller en leser i HAN-porten.
- **Forbruk i dag** er en måler i kWh.
- Strekene rundt klokka er snittet for hvert kvarter de siste tolv timene. Hver strek står der klokka var da strømmen ble brukt.

Historikken kommer fra Home Assistant. Er måleren ny, fylles den etter hvert.

## Hvem kommer inn?

| Hva | Hvordan |
|---|---|
| Åpne Hjemmesentral | Alle som kan åpne tavla, eller bare med PIN hvis dere slår på **Krev PIN for å åpne** |
| Låse opp en dør eller åpne en port | Alltid PIN, hver gang |
| Se kameraene | Bare skjermer som er logget inn i Home Assistant |
| Endre hva som vises | PIN, som alt annet under Foreldre |

> **Er tavla åpen uten innlogging hjemme?** Da kan alle på nettverket deres åpne Hjemmesentral, og se hvem som er hjemme, om dørene er låst og hvor mye strøm dere bruker. Slå på **Krev PIN for å åpne** hvis andre bruker nettverket. [Les mer om sikkerhet](SIKKERHET.md#styring-og-hjemmesentral).

Med PIN låses Hjemmesentral når skjermen går tilbake til Velgeren.

## Når noe ikke stemmer

- **En ting mangler:** åpne rommet under **Foreldre → Hjemmesentral → Rommene**. Står den der, ser dere hvorfor den er utelatt. Står den ikke der, mangler den område eller er skjult i Home Assistant.
- **Nye ting dukker ikke opp:** valgte dere alt selv, må nye ting slås på. Trykk **Se på nytt** først.
- **Siden for strøm mangler:** tavla fant ingen måler. Velg den selv under **Strøm**.
- **«Får ikke bilde fra kameraet»:** se om kameraet virker i Home Assistant.
- **Hjemmesentral står ikke i Velgeren:** se om **Vis på denne skjermen** er på. Valget gjelder hver skjerm.

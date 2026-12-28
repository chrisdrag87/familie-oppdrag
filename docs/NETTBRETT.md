# Nettbrett og skjerm på veggen

**Norsk** · [English](en/TABLET.md)

Tavla er en vanlig nettside. Den trenger ikke Home Assistant-appen, og er laget for gamle nettlesere, helt ned til Safari 12. Et nettbrett som ellers ville ligget i en skuff, kan derfor få nytt liv.

## Åpne tavla

```
http://homeassistant.local:8123/tavla
```

Du finner adressen din, med en QR-kode du kan skanne, under **Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Adressen til tavla**.

**Innlogging:** tavla åpnes rett opp på nettverket hjemme, hvis du lot krysset stå da du satte opp Familie-oppdrag. Spør den om innlogging, slår du på **Åpen uten innlogging hjemme** under **tannhjulet → Familietavla**. Alle på nettverket deres kan da se kalenderen, også adresser og beskrivelser, og endre det som ikke krever PIN. Utenfra kreves alltid innlogging. [Les mer om sikkerhet](SIKKERHET.md#familietavla).

## iPad

1. Åpne adressen i Safari.
2. Trykk **Del → Legg til på Hjem-skjerm**. Åpnet derfra fyller tavla hele skjermen.
3. Sett **Innstillinger → Skjerm og lysstyrke → Autolås** til **Aldri**.
4. Vil du at nettbrettet bare skal vise tavla, slår du på **Veiledet tilgang** under **Tilgjengelighet**.

## Android

Åpne adressen i Chrome, og velg **Legg til på startskjermen** i menyen. Skal skjermen henge på veggen, er en kioskapp som [Fully Kiosk Browser](https://www.fully-kiosk.com/) bedre: den fyller skjermen, holder den på og kan slå den av om natta. Bruk så ny nettleser som nettbrettet tar imot.

## Bilder og natt

Under **Foreldre → Bilder** velger du om tavla skal vise bilder når ingen bruker den, og om den skal være mørk om natta. Mørk skjerm er bare svart. For å spare strøm må selve skjermen slås av, for eksempel med kioskappen.

## Batteriet, hvis nettbrettet alltid står i lading

**Gamle batterier kan svelle når de alltid er fulle og varme.** Det kan sprenge skjermen løs, og i verste fall ta fyr.

- Bruk en smartplugg, og la Home Assistant slå av ladingen på 80 % og på igjen på 40 %. Med Home Assistant-appen eller en kioskapp får du batterinivået.
- Får du ikke batterinivået, setter du pluggen på noen timer om dagen.
- Ikke heng nettbrettet i sola, over en ovn eller i en tett ramme.
- Kjenn etter en gang i måneden. Buler baksiden, eller løfter skjermen seg, tar du det ut av strømmen med en gang. Ikke lad det mer, ikke stikk hull på det, og lever det som farlig avfall.

## Når siden ikke åpner seg

- Er nettbrettet på samme nettverk som Home Assistant? Gjestenett virker ofte ikke.
- Bruk IP-adressen i stedet for navnet: `http://10.0.0.10:8123/tavla`, med adressen til ditt eget Home Assistant. Mange Android-nettbrett finner ikke `homeassistant.local`.
- Bruker du `https`, kan gamle nettbrett nekte. Prøv `http` på nettverket hjemme.
- Helt blank side betyr som regel at nettleseren er for gammel. Prøv en annen nettleser.

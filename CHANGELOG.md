# Endringer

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

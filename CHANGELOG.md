# Endringer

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

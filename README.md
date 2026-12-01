# Familie-oppdrag

Oppdrag, skjermtid og ukepenger for én familie, bygget som en egen integrasjon for Home Assistant OS.
Barnet velger oppdrag på en iPad og melder dem ferdige. En forelder godkjenner fra mobilen. Godkjenning gir skjermtid og eventuelt penger. Ingenting godkjennes automatisk.

**Status: tidlig utvikling (0.1.0-dev).** Bare regelmotoren er ferdig og testet. Se `CHANGELOG.md`.

## Regler (alt kan endres i innstillinger)
- 20 gratis minutter per dag. Maks 180 minutter totalt per dag, uansett belønning.
- Hvert oppdrag gir sine minutter og kroner. Tak: 20 kr per dag og 100 kr per uke (mandag til fredag, utbetaling fredag). Når dagstaket er nådd gir oppdrag fortsatt minutter.
- Bokbonus: 50 kr utenfor taket. Samme bok gir ikke ny bonus uten at en forelder godkjenner det eksplisitt.
- Overføring av tid til neste dag er av som standard og må godkjennes av en forelder (forslag: maks 30 min per dag, 60 min i banken, utløp etter 7 dager).
- Helg: oppdrag teller ikke for neste uke. Helgens skjermtid er innstillinger som foreløpig er like hverdagene.

## Hva systemet kan og ikke kan styre
Ærlig merking per enhet: **automatisk**, **med foreldrehjelp** eller **æresord**. En knapp eller nedtelling i dashbordet er ikke en låsing av enheten. Se `docs/` for matrisen.

## Struktur
```
custom_components/familie_oppdrag/   Home Assistant-integrasjon (engine.py = regelmotor)
tests/                               Enhetstester av regelmotoren
```

## Test
```
python3 -m pip install pytest
python3 -m pytest -q
```

## Sikkerhet
Ingen passord, tokens eller personlige data i dette repoet. Barnesiden skal bruke en egen, tilbakekallbar enhetsnøkkel mot et smalt API. Foreldre bruker egne Home Assistant-brukere.

## Lisens
MIT, se `LICENSE`.

# Familie-oppdrag

Oppdrag, skjermtid og ukepenger for én familie, bygget som en egen integrasjon for Home Assistant OS.
Barnet velger oppdrag på en iPad og melder dem ferdige. En forelder godkjenner fra mobilen. Godkjenning gir skjermtid og eventuelt penger. Ingenting godkjennes automatisk.

**Status: 0.1.1, tidlig, men i bruk hos oss.** Ferdig og testet: regelmotor (22 enhetstester). Kjørt i ekte Home Assistant: barneside, godkjenning fra varsel på telefon, foreldrepanel i sidemenyen. Ikke ferdig: automatisk låsing av enheter (alt er «æresord» foreløpig), Windows-PC, varsel-feilsøking på én av telefonene. Se `CHANGELOG.md`.

## Regler (alt kan endres i innstillinger)
- 20 gratis minutter per dag. Maks 180 minutter totalt per dag, uansett belønning.
- Hvert oppdrag gir sine minutter og kroner. Tak: 20 kr per dag og 100 kr per uke (mandag til fredag, utbetaling fredag). Når dagstaket er nådd gir oppdrag fortsatt minutter.
- Bokbonus: 50 kr utenfor taket. Samme bok gir ikke ny bonus uten at en forelder godkjenner det eksplisitt.
- Overføring av tid til neste dag er av som standard og må godkjennes av en forelder (forslag: maks 30 min per dag, 60 min i banken, utløp etter 7 dager).
- Helg: oppdrag teller ikke for neste uke. Helgens skjermtid er innstillinger som foreløpig er like hverdagene.

## Hva systemet kan og ikke kan styre
Ærlig merking per enhet: **automatisk**, **med foreldrehjelp** eller **æresord**. En knapp eller nedtelling i dashbordet er ikke en låsing av enheten. Se `docs/ENHETER.md` for matrisen.

## Dokumentasjon
`docs/INSTALL.md` (installasjon), `docs/SIKKERHET.md`, `docs/BACKUP.md`, `docs/ENHETER.md`.

## Struktur
```
custom_components/familie_oppdrag/   Home Assistant-integrasjon (engine.py = regelmotor, api.py = barne-API og websocket)
custom_components/familie_oppdrag/frontend/   Foreldrepanel (sidemeny «Oppdrag»), vanlig JavaScript uten byggesteg
custom_components/familie_oppdrag/frontend/barn.html   Barnesiden (gamle Safari på iPad Air 1 og telefon)
docs/                                nginx-eksempel og skript for å legge «Isak» i et eksisterende iPad-dashbord
tests/                               Enhetstester av regelmotoren
```

## Test
```
python3 -m pip install pytest
python3 -m pytest -q
```

## Sikkerhet
Ingen passord, tokens eller personlige data i dette repoet. Barnesiden har ingen kode og bruker et smalt API som kan melde oppdrag og starte/stoppe økter, men hverken godkjenne eller endre saldo. Foreldre bruker egne Home Assistant-brukere, og foreldrepanelet har i tillegg en PIN (saltet hash, sperre etter fem feil) som kontrolleres på serveren. Glemt PIN: tjenesten `familie_oppdrag.reset_pin`. Home Assistant skal ikke eksponeres direkte mot internett. Barnesiden går via en nginx som bare videresender `/api/familie_oppdrag/barn/` på lokalnettet.

## Lisens
MIT, se `LICENSE`.

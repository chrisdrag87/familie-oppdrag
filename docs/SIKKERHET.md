# Sikkerhet

## Hvem kan hva

| Hvem | Hvordan | Kan |
|---|---|---|
| Barnet | Ingen innlogging | Se status og historikk, melde oppdrag og bøker, starte og stoppe tid, be om å spare tid |
| Voksne | Home Assistant-bruker valgt som forelder, og PIN | Godkjenne, gi bonustid, endre oppdrag, markere utbetaling, nullstille |
| Voksne, fra varsel | Knapp i varselet | Godkjenne eller avvise det varselet gjelder. Krever ikke PIN |
| Administrator | Home Assistant-administrator | Det samme som voksne, og fjerne PIN-en |

Reglene kontrolleres på serveren. Barnet kan ikke godkjenne noe eller endre saldoen, uansett hva som sendes fra nettbrettet.

## Barnets side er åpen

Barnets API (`/api/familie_oppdrag/barn/`) og siden `barn.html` har ingen innlogging. Alle som når Home Assistant, kan lese barnets fornavn, oppdrag, beskjeder og historikk, og melde oppdrag i barnets navn.

- Hjemme gjelder det alle på samme nettverk. Gi gjester et eget gjestenett.
- **Når Home Assistant kan nås fra internett, kan også barnets API nås derfra** av den som kjenner adressen. Bruk helst VPN, eller sperr `/api/familie_oppdrag/barn/` for trafikk utenfra i en proxy foran Home Assistant. Hold adressen for deg selv.
- Bruk bare fornavn eller et kallenavn.

## PIN

PIN-en lagres som en saltet scrypt-hash. Fem feil gir ti minutters pause. Siden låses igjen etter en stund uten bruk, og når Home Assistant starter på nytt.

## Varselknapper

Er brukeren bak knappetrykket kjent, må det være en forelder. Appen sender ikke alltid med hvem brukeren er, og da godtas trykket. Send derfor bare foreldrevarsler til telefonene til de voksne.

## Melde fra om sikkerhetsfeil

Bruk **Report a vulnerability** under fanen **Security** på GitHub, eller lag en Issue uten detaljer hvis knappen ikke finnes.

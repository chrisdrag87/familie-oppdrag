# Sikkerhet

## Hvem kan hva

| Hvem | Hvordan | Kan |
|---|---|---|
| Barnet | Ingen innlogging hjemme, Home Assistant-bruker utenfra | Se status og historikk, melde oppdrag og bøker, starte og stoppe tid, be om å spare tid |
| Voksne | Home Assistant-bruker valgt som forelder, og PIN | Godkjenne, gi bonustid, endre oppdrag, markere utbetaling, nullstille |
| Voksne, fra varsel | Knapp i varselet | Godkjenne eller avvise det varselet gjelder. Krever ikke PIN |
| Administrator | Home Assistant-administrator | Det samme som voksne, og fjerne PIN-en |

Reglene kontrolleres på serveren. Barnet kan ikke godkjenne noe eller endre saldoen, uansett hva som sendes fra nettbrettet.

## Barnets side er åpen hjemme

På nettverket hjemme har barnets API (`/api/familie_oppdrag/barn/`) ingen innlogging, så et nettbrett på veggen virker uten bruker. Alle på nettverket kan lese fornavn, oppdrag, beskjeder og historikk for alle barna, og melde oppdrag i navnet deres. Gi gjester et eget gjestenett, og bruk bare fornavn eller et kallenavn.

Utenfra kreves en innlogget Home Assistant-bruker. Det gjelder både Nabu Casa og adresser som ikke hører til et hjemmenett. Selve siden `barn.html` kan lastes uten innlogging, men den inneholder ingenting om familien.

**Har du en egen proxy foran Home Assistant,** må den sende med hvor besøkende kommer fra (`X-Forwarded-For`), og være lagt inn under `trusted_proxies`. Ellers ser alle ut til å være hjemme.

## PIN

PIN-en lagres som en saltet scrypt-hash. Fem feil gir ti minutters pause. Siden låses igjen etter en stund uten bruk, og når Home Assistant starter på nytt.

## Varselknapper

Er brukeren bak knappetrykket kjent, må det være en forelder. Appen sender ikke alltid med hvem brukeren er, og da godtas trykket. Send derfor bare foreldrevarsler til telefonene til de voksne.

## Melde fra om sikkerhetsfeil

Bruk **Report a vulnerability** under fanen **Security** på GitHub, eller lag en Issue uten detaljer hvis knappen ikke finnes.

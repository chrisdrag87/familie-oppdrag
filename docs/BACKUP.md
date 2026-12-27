# Sikkerhetskopi

| Hva | Hvor |
|---|---|
| Alt som har skjedd: oppdrag, økter, penger | `config/familie_oppdrag/historikk.jsonl` |
| Oppdragene, reglene fra eldre utgaver og PIN-en (som hash) | `config/.storage/familie_oppdrag` |
| Navn, tilgang, varsler og regler | `config/.storage/core.config_entries` |

Alt er med i en vanlig sikkerhetskopi av Home Assistant.

## Gjenopprette

1. Gjenopprett sikkerhetskopien, eller legg filene tilbake mens Home Assistant er stoppet.
2. Start Home Assistant. Saldoen regnes ut på nytt fra historikkfilen.
3. En ødelagt linje i historikkfilen hoppes over, med en advarsel i loggen. Resten leses som vanlig.

Historikkfilen inneholder barnets oppdrag og beskjeder. Ikke legg den ut på nettet, heller ikke i en feilmelding.

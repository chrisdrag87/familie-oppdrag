# Sikkerhetskopi

**Norsk** · [English](en/BACKUP.md)

| Hva | Hvor |
|---|---|
| Alt som har skjedd med det første barnet | `config/familie_oppdrag/historikk.jsonl` |
| Alt som har skjedd med de andre barna | `config/familie_oppdrag/historikk-….jsonl`, én fil per barn |
| Det de voksne har krysset av | `config/familie_oppdrag/historikk-voksne.jsonl` |
| Oppdragene, reglene fra eldre utgaver og PIN-en (som hash) | `config/.storage/familie_oppdrag` |
| Alt på familietavla, utenom avtalene | `config/.storage/familie_oppdrag.tavle` |
| Profilbildene og bildene til oppskriftene på tavla | `config/familie_oppdrag/bilder` |
| Bildene som vises når ingen bruker tavla | `familietavla` i mediamappen |
| Navn, tilgang, varsler og regler | `config/.storage/core.config_entries` |

Alt er med i en vanlig sikkerhetskopi av Home Assistant.

## Tilbake til 0.4

Home Assistant kan ikke laste 0.4 etter at oppsettet er flyttet til 0.5. Skal du tilbake, må du gjenopprette en sikkerhetskopi av Home Assistant fra før oppdateringen.

## Gjenopprette

1. Gjenopprett sikkerhetskopien, eller legg filene tilbake mens Home Assistant er stoppet.
2. Start Home Assistant. Saldoen regnes ut på nytt fra historikkfilen.
3. En ødelagt linje i historikkfilen hoppes over, med en advarsel i loggen. Resten leses som vanlig.

Historikkfilene inneholder barnas oppdrag og beskjeder, og oppgavene til de voksne. Ikke legg dem ut på nettet, heller ikke i en feilmelding.

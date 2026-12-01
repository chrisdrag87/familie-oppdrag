# Sikkerhetskopi og gjenoppretting

## Hva som må tas vare på
| Hva | Hvor |
|---|---|
| Hendelseslogg (alt som er skjedd) | `/config/familie_oppdrag/historikk.jsonl` |
| Oppdrag, innstillinger, enhetsnøkler (hash) | `/config/.storage/familie_oppdrag` |

Begge ligger i `/config` og følger med en vanlig fullstendig HA-sikkerhetskopi.

## Anbefalt
- Bruk HAs automatiske sikkerhetskopier, og sjekk at siste kopi inneholder konfigurasjonen.
- Før du oppdaterer integrasjonen: ta en manuell kopi.

## Gjenopprette
1. Gjenopprett HA-sikkerhetskopien (eller kopier de to filene tilbake med HA stoppet).
2. Start HA. Saldoer regnes ut fra historikkfilen, så de er riktige så lenge loggen er hel.
3. Ødelagte linjer i loggen hoppes over med en advarsel i HA-loggen. Resten leses som vanlig.
4. Barneenheter kan måtte kobles på nytt hvis `.storage/familie_oppdrag` ikke ble gjenopprettet.

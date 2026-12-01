# Sikkerhet

## Modell
| Hvem | Hvordan | Kan |
|---|---|---|
| Barn (iPad) | Egen enhetsnøkkel i header `X-Familie-Token` | Se status, melde oppdrag, starte/stoppe økt, be om sparing, melde bok |
| Forelder | Vanlig HA-bruker (utpekt i valgene) | Godkjenne/avvise, redigere oppdrag, markere utbetaling |
| Admin | HA-administrator | I tillegg: koble til/fra enheter, lage paringskoder |

Barnet kan ikke godkjenne, endre saldo eller redigere oppdrag. Alt kontrolleres på serveren, ikke i grensesnittet.

## Tiltak
- Enhetsnøkler lagres som SHA-256-hash, sammenlignes med `hmac.compare_digest`. Feilforsøk telles og forsinkes.
- Paringskode: 6 siffer, engangs, 10 minutter, låses etter 5 feil på 10 minutter.
- Historikk er append-only (`/config/familie_oppdrag/historikk.jsonl`, fsync). Rettelser skjer som nye hendelser.
- Varselknapper på telefonen godtas bare fra utpekte foreldre. Ukjent bruker-id godtas foreløpig (Companion-appen sender ikke alltid bruker-id), men varselknappene kan bare godkjenne eller avvise oppdrag, sparing og bøker. De kan ikke endre oppdrag, saldo eller enheter.
- Ingenting auto-godkjennes. Ingen passord, tokens eller personopplysninger i repoet.
- nginx slipper bare `GET/POST` til `/api/familie_oppdrag/barn/`.

## Kjente begrensninger
- Barnesiden går over vanlig HTTP på lokalnettet (gammel Safari takler ikke moderne TLS). Alle på samme nett kan i prinsippet se trafikken. Enhetsnøkkelen kan kopieres fra enhetens nettleser av den som har enheten i hånden. Kobles fra i panelet om det skjer.
- Enhetene er foreløpig «æresord»: systemet kan ikke stenge dem (se `ENHETER.md`).

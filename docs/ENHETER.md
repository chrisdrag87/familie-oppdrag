# Enheter: hva kan systemet styre?

Ærlig merking. En knapp eller nedtelling i dashbordet stenger ikke en enhet.

| Enhet | I dag | Mulig | Hva som trengs |
|---|---|---|---|
| Nintendo Switch | Æresord | **Automatisk** | HA-integrasjonen `nintendo_parental_controls` (innebygd). Gir daglig grense, «Suspend software», bonusminutter og brukt/gjenstående tid. Krever Nintendo-konto i HA (engangs-token fra innlogging; må gjøres på en enhet uten Nintendos foreldreapp). Skyen-basert, oppdateres hvert 60. sekund, Switchen må ha internett. **Ikke satt opp ennå.** |
| PlayStation 5 | Æresord | Delvis | HAs PlayStation Network-integrasjon er bare lesing (status, spill). Den kan ikke stenge konsollen eller sette tidsgrense. Løsning: PS5 MQTT (på/standby) og en vakt i HA, se «PS5: vakt i HA». Nødløsning senere: smartplugg. PSN-integrasjonen er satt opp i HA, men konsollen er «utilgjengelig» nå. |
| PC (Windows) | Æresord | Delvis | Egen brukerkonto for barnet og Microsoft Family Safety (skjermtid, blokkering av Fortnite/Minecraft/Roblox). **Utsatt av Chris.** |
| iPhone | Æresord | Med foreldrehjelp | Apples Skjermtid kan ikke styres fra HA. Forelder gir ekstra tid manuelt. |

## Nintendo Switch: plan
1. Chris/Stine setter opp `nintendo_parental_controls` (Nintendo-innlogging må gjøres av en forelder).
2. `familie_oppdrag` får en valgfri enhetsmodul som setter «Max screentime today» og kaller `add_bonus_time` ved godkjenning, og setter grensen til 0 når økten er over.
3. Først da endres merkingen til «Automatisk». Frem til da står Switch som «Æresord».

## PS5: vakt i HA (0.1.3)

PS5 har ingen smartplugg og Isak spiller på Chris sin PSN-konto, så Sonys egen tidsgrense (kun barnekontoer) kan ikke brukes. I stedet bruker vi PS5 MQTT-appen (kun på/standby) og en vakt i HA. Dette er «delvis»: Isak kan vekke konsollen med kontrolleren, men vakten sender den i standby igjen.

**Deler**
- `binary_sensor.familie_oppdrag_playstation_5_godkjent_okt`: på bare mens en godkjent PS5-økt går. Finnes også for Switch, PC og iPhone.
- `input_boolean.ps5_foreldremodus`: slå PÅ når en forelder spiller selv. Da gjør vakten ingenting. Husk å slå den AV igjen.
- `automation.ps5_vakt_standby_uten_godkjent_okt`: er PS5 våken uten økt (og foreldremodus av), sendes standby. Utløses 20 s etter at PS5 våkner, når en økt slutter, når foreldremodus slås av, og hvert 2. minutt som sikkerhetsnett. Prøver 3 ganger og varsler begge foreldre hvis PS5 ikke lystrer.
- `automation.ps5_vekk_nar_godkjent_okt_starter`: slår PS5 på når en godkjent økt starter.
- `automation.remote_isak_bedroom_gaming`: fjernkontrollen vekker bare PS5 hvis det er godkjent økt (eller foreldremodus). Lys og lampe-plugg virker som før.

**Begrensninger (ikke testet ende til ende)**
- Alt avhenger av at PS5 MQTT når konsollen (hvilemodus, «hold deg koblet til internett», Remote Play på, riktig IP). Er `switch.ps5_483_power` utilgjengelig, gjør vakten ingenting.
- Spiller Isak aktivt, stenger standby spillet. Det kan være avbrutt lagring: ta det opp med Isak.
- Vakten stopper ikke en konsoll som allerede er våken og i bruk i løpet av de første ~20 sekundene.

## Vurdert: willcm/ps5-time-management

Ekstra tillegg til ps5-mqtt som teller spilletid per bruker og sender avslutning ved grensen. Det bruker samme MQTT-kanal som vakten vår, så det gir ingen ny kontroll. Prosjektet er helt nytt (4 commits, ingen releaser), admin-PIN er 0000 som standard, og det er en ekstra nettside å sikre. Konklusjon: brukes ikke. Spilletid styres av Familie-oppdrag.

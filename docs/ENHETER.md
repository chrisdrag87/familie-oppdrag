# Enheter: hva kan systemet styre?

Ærlig merking. En knapp eller nedtelling i dashbordet stenger ikke en enhet.

| Enhet | I dag | Mulig | Hva som trengs |
|---|---|---|---|
| Nintendo Switch | Æresord | **Automatisk** | HA-integrasjonen `nintendo_parental_controls` (innebygd). Gir daglig grense, «Suspend software», bonusminutter og brukt/gjenstående tid. Krever Nintendo-konto i HA (engangs-token fra innlogging; må gjøres på en enhet uten Nintendos foreldreapp). Skyen-basert, oppdateres hvert 60. sekund, Switchen må ha internett. **Ikke satt opp ennå.** |
| PlayStation 5 | Æresord | Delvis | HAs PlayStation Network-integrasjon er bare lesing (status, spill). Den kan ikke stenge konsollen eller sette tidsgrense. Mulig vei: Sonys foreldrekontroller manuelt, eller HDMI-CEC/smartplugg-strøm som nødløsning. PSN-integrasjonen er satt opp i HA, men konsollen er «utilgjengelig» nå. |
| PC (Windows) | Æresord | Delvis | Egen brukerkonto for barnet og Microsoft Family Safety (skjermtid, blokkering av Fortnite/Minecraft/Roblox). **Utsatt av Chris.** |
| iPhone | Æresord | Med foreldrehjelp | Apples Skjermtid kan ikke styres fra HA. Forelder gir ekstra tid manuelt. |

## Nintendo Switch: plan
1. Chris/Stine setter opp `nintendo_parental_controls` (Nintendo-innlogging må gjøres av en forelder).
2. `familie_oppdrag` får en valgfri enhetsmodul som setter «Max screentime today» og kaller `add_bonus_time` ved godkjenning, og setter grensen til 0 når økten er over.
3. Først da endres merkingen til «Automatisk». Frem til da står Switch som «Æresord».

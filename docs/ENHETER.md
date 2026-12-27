# Egne automasjoner

**Norsk** · [English](en/DEVICES.md)

De fleste trenger ikke denne siden. [Auto-stoppen](KONSOLLER.md) er innebygd. Her står det du trenger hvis du vil lage noe eget i tillegg, eller styre en skjerm helt selv.

Styrer du en skjerm selv, slår du på **Jeg har laget en egen automasjon som stopper den** på skjermen. Da lar integrasjonen den være i fred.

## Sensorene

Hver skjerm får en sensor for hvert barn som er på mens en godkjent økt går:

- `binary_sensor.familie_oppdrag_nintendo_switch_godkjent_okt`
- `binary_sensor.familie_oppdrag_playstation_5_godkjent_okt`
- `binary_sensor.familie_oppdrag_apple_tv_godkjent_okt`

Dette er sensorene til det første barnet. Barn du legger til senere får navnet sitt i stedet, for eksempel `binary_sensor.sam_playstation_5_godkjent_okt`. Deler barna en skjerm, må automasjonen sjekke at ingen av dem har en økt før den slår av.

Skjermer som integrasjonen styrer, har også en bryter, for eksempel `switch.playstation_5_voksen_bruker`.

Attributtene `slutter` og `minutter` forteller når økten er ferdig, og hvor lang den er.

Navnene følger språket i Home Assistant. Er det på engelsk, slutter de på `_approved_session` og `_adult_is_using_it`.

## Eksempel: slå av når tiden er ute

Bytt ut `media_player.tv` med din egen TV eller konsoll.

```yaml
alias: Slå av TV-en når økten er ferdig
triggers:
  - trigger: state
    entity_id: binary_sensor.familie_oppdrag_apple_tv_godkjent_okt
    from: "on"
    to: "off"
actions:
  - action: media_player.turn_off
    target:
      entity_id: media_player.tv
```

## Hendelser

Alt som skjer, sendes også som hendelsen `familie_oppdrag_event`. Feltet `child` sier hvilket barn det gjelder. Når det er ti minutter igjen, har den typen `session_warning`. Slik kan en høyttaler si fra:

```yaml
alias: Si fra når det er ti minutter igjen
triggers:
  - trigger: event
    event_type: familie_oppdrag_event
conditions:
  - condition: template
    value_template: "{{ trigger.event.data.event.type == 'session_warning' }}"
actions:
  - action: tts.speak
    target:
      entity_id: tts.home_assistant_cloud
    data:
      media_player_entity_id: media_player.stue
      message: "Det er {{ trigger.event.data.event.minutes_left }} minutter igjen av skjermtiden."
```

En alarmlyd ligger klar på `/familie_oppdrag_static/alarm.mp3`.

## Handlinger

Alle krever administrator når de kjøres av en bruker. Med flere barn må bonustid, utbetaling og nullstilling få feltet `child` med navnet til barnet.

| Handling | Hva den gjør |
|---|---|
| `familie_oppdrag.grant_bonus` | Gir 5 til 120 minutter bonustid |
| `familie_oppdrag.approve_task`, `reject_task` | Godkjenner eller avviser et meldt oppdrag |
| `familie_oppdrag.decide_carryover`, `decide_book` | Svarer på sparing og bøker |
| `familie_oppdrag.mark_payout` | Markerer ukepengene som betalt |
| `familie_oppdrag.send_message` | Viser en beskjed på familietavla i 1 til 30 dager |
| `familie_oppdrag.chore_ready` | Legger ut et oppdrag fra «Huset følger med», eller tar det bort med `ready: false` |
| `familie_oppdrag.reset_child` | Nullstiller tid, penger og alt som venter. Kan ikke angres |
| `familie_oppdrag.reset_pin` | Fjerner PIN-en, så en ny kan velges |

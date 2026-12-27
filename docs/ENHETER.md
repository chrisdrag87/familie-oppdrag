# Stoppe skjermene

Integrasjonen holder regnskapet, men den låser ingen skjermer selv. Dette er veien videre for hver type.

| Skjerm | Kan huset stoppe den? | Hvordan |
|---|---|---|
| Nintendo Switch | Ja | Integrasjonen [Nintendo Switch Parental Controls](https://www.home-assistant.io/integrations/nintendo_parental_controls/) i Home Assistant |
| PlayStation 5 | Delvis | Send konsollen i hvilemodus, for eksempel med tillegget PS5 MQTT eller en smartplugg. Barnet kan vekke den igjen med kontrolleren |
| TV og Apple TV | Ja, i de fleste hus | Slå av TV-en, eller bytt til en annen kilde |
| PC | Ikke herfra | Bruk Microsoft Family Safety |
| iPhone | Ikke herfra | Bruk Skjermtid i iOS |

## Sensorene

Hver skjerm du har valgt, får en sensor som er på mens en godkjent økt går:

- `binary_sensor.familie_oppdrag_nintendo_switch_godkjent_okt`
- `binary_sensor.familie_oppdrag_playstation_5_godkjent_okt`
- `binary_sensor.familie_oppdrag_apple_tv_godkjent_okt`

Attributtene `slutter` og `minutter` forteller når økten er ferdig, og hvor lang den er.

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

## Eksempel: vakt som også stopper bruk uten økt

Voksne bruker ofte samme konsoll. Lag derfor først en bryter, `input_boolean.voksen_spiller`, under **Innstillinger → Enheter og tjenester → Hjelpere**. Når den er på, gjør vakten ingenting.

```yaml
alias: Konsollvakt
triggers:
  - trigger: state
    entity_id: switch.konsoll
    to: "on"
    for: "00:00:20"
  - trigger: state
    entity_id: binary_sensor.familie_oppdrag_playstation_5_godkjent_okt
    from: "on"
    to: "off"
  - trigger: time_pattern
    minutes: "/2"
conditions:
  - condition: state
    entity_id: switch.konsoll
    state: "on"
  - condition: state
    entity_id: binary_sensor.familie_oppdrag_playstation_5_godkjent_okt
    state: "off"
  - condition: state
    entity_id: input_boolean.voksen_spiller
    state: "off"
actions:
  - action: switch.turn_off
    target:
      entity_id: switch.konsoll
```

Avtal med barnet at spillet må lagres før tiden er ute. En konsoll som slås av midt i et spill, kan miste det som ikke er lagret.

## Hendelser

Alt som skjer, sendes også som hendelsen `familie_oppdrag_event`. Når det er ti minutter igjen, har den typen `session_warning`. Slik kan en høyttaler si fra:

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

Alle krever administrator når de kjøres av en bruker.

| Handling | Hva den gjør |
|---|---|
| `familie_oppdrag.grant_bonus` | Gir 5 til 120 minutter bonustid |
| `familie_oppdrag.approve_task`, `reject_task` | Godkjenner eller avviser et meldt oppdrag |
| `familie_oppdrag.decide_carryover`, `decide_book` | Svarer på sparing og bøker |
| `familie_oppdrag.mark_payout` | Markerer ukepengene som betalt |
| `familie_oppdrag.reset_child` | Nullstiller tid, penger og alt som venter. Kan ikke angres |
| `familie_oppdrag.reset_pin` | Fjerner PIN-en, så en ny kan velges |

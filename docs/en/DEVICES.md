# Your own automations

**English** · [Norsk](../ENHETER.md)

Most people do not need this page. [Auto-stop](CONSOLES.md) is built in. This is for making something extra, or controlling a screen entirely by yourself.

If you control a screen yourself, turn on **I have made my own automation to stop it** on the screen. The integration then leaves it alone.

## The sensors

Each screen gets a sensor for each child, which is on while an approved session is running:

- `binary_sensor.familie_oppdrag_nintendo_switch_approved_session`
- `binary_sensor.familie_oppdrag_playstation_5_approved_session`
- `binary_sensor.familie_oppdrag_apple_tv_approved_session`

These are the first child's sensors. Children you add later get their name instead, for example `binary_sensor.sam_playstation_5_approved_session`. If the children share a screen, the automation must check that none of them has a session before it turns off.

Screens controlled by the integration also have a switch called **Adult is using it**. The names follow the language of Home Assistant. If you used the integration while it was in Norwegian, the old names remain.

The attributes `slutter` and `minutter` tell when the session ends, and how long it is.

## Example: turn off when the time is up

Replace `media_player.tv` with your own TV or console.

```yaml
alias: Turn off the TV when the session ends
triggers:
  - trigger: state
    entity_id: binary_sensor.familie_oppdrag_apple_tv_approved_session
    from: "on"
    to: "off"
actions:
  - action: media_player.turn_off
    target:
      entity_id: media_player.tv
```

## Events

Everything that happens is also sent as the event `familie_oppdrag_event`. The field `child` says which child it is about. When ten minutes are left, it has the type `session_warning`. This lets a speaker announce it:

```yaml
alias: Say when ten minutes are left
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
      media_player_entity_id: media_player.living_room
      message: "{{ trigger.event.data.event.minutes_left }} minutes of screen time left."
```

There is an alarm sound at `/familie_oppdrag_static/alarm.mp3`.

## Actions

All of them need an administrator when run by a user. With several children, bonus time, payout and reset need the field `child` with the child's name.

| Action | What it does |
|---|---|
| `familie_oppdrag.grant_bonus` | Gives 5 to 120 minutes of bonus time |
| `familie_oppdrag.approve_task`, `reject_task` | Approves or rejects a reported chore |
| `familie_oppdrag.decide_carryover`, `decide_book` | Answers savings and books |
| `familie_oppdrag.mark_payout` | Marks the pocket money as paid |
| `familie_oppdrag.send_message` | Shows a message on the family board for 1 to 30 days |
| `familie_oppdrag.chore_ready` | Puts out a chore from "The house keeps an eye out", or takes it away with `ready: false` |
| `familie_oppdrag.reset_child` | Resets time, money and everything waiting. Cannot be undone |
| `familie_oppdrag.reset_pin` | Removes the PIN, so a new one can be chosen |

# Get there on time: driver, countdown and travel time

**English** · [Norsk](../TURER.md)

The board helps you get out of the door. You decide how much of this you want to use.

| I want to … | Go here |
|---|---|
| know who is driving to practice | [Who is driving?](#who-is-driving) |
| have a countdown on the board in the morning | [When you need to leave](#when-you-need-to-leave) |
| see how long the trip takes, by bus too | [Address and travel time](#address-and-travel-time) |
| know when to leave work | [From where the phone is](#from-where-the-phone-is) |
| be told on the phone when we need to leave | [Notification on the phone](#notification-on-the-phone) |

## Who is driving?

![Choosing a driver, and the countdown when it is time to leave](../img/en/tavla-ut-dora.png)

Tap an event, and choose who is driving. A small car on the event shows the driver. If the car is red with a question mark, nobody has said yes.

- **Every week:** choose the driver, and turn on **The same every time**. You can still pick someone else for a single day.
- **Someone else:** write a name, for example Grandma. Choose **Goes alone** or **Not needed** when nobody has to drive.
- **Get asked:** turn on **Ask who is driving the children** under **Parents → Time to leave**. It applies to events that are only for the children and have an address.
- **The evening before:** the parents get a notification for each trip without a driver, with the button **I'll drive**. They are also told when someone has to be in two places at once.

## When you need to leave

Open **Parents → Time to leave**. Your trips are there, with when to leave, who is driving and what to bring. Tap a trip to change it, or **New trip** to choose school or an event. Everything is set in one place and applies every time. For school, the day's reminders are added by themselves. You can also tap the event on the board, and then **Set up the trip**.

Twenty minutes before, the countdown appears on the board. When ten minutes are left, it fills the wall tablet, with everything to bring. Tap things as you pack them, and **We have left** when you go. Under **How the board tells you** on the same page you can change how early it starts, make a light flash, and have a speaker say it.

## Address and travel time

![Travel time in the event form, and the notification on the phone when it is time to leave](../img/en/tavla-reise.png)

Start typing in the field **Address or place** on an event, and suggestions appear as you type. You can write the number first or last. If you choose only a street, add the number afterwards.

When the place is chosen, the board works out the travel time by itself. Choose **Car**, **Bus**, **Bike** or **On foot**, and leave **Remind us to leave** on if you want a countdown. Everything can be changed later under **Set up the trip**. The board shows how long it takes from home by car, by bike or on foot, and suggests when to leave, with five extra minutes. The time does not include traffic. If you choose **Bus**, you see which departure to take to arrive five minutes early.

The search goes to Entur in Norway and [Transitous](https://transitous.org/sources) in other countries. Travel time comes from [FOSSGIS](https://routing.openstreetmap.de/about.html), with maps from [OpenStreetMap](https://www.openstreetmap.org/copyright). If something is wrong on the map, you can [fix it there](https://www.openstreetmap.org/fixthemap). They get what you type in the address field, roughly where you live, and the address you are going to, but not what the event is called or who it is for. All of it can be turned off under **Parents → Time to leave**.

## From where the phone is

Are you often somewhere else than home before an event? Choose **When should it be checked?** under **Parents → Time to leave → Work out from where the phone is**, and who it is for. This then happens before an event with an address:

1. Home Assistant asks the phone where it is, for example an hour before.
2. You get a notification with when to leave, and how long the trip takes from there. If you travel by bus, it names the departure.
3. When it is time, the notification comes again. Tap **Directions** to open the map, or **I'm leaving now**.

If you need to pick up the children first, the board includes stopping at home. **Map in the notification** chooses between the phone's own map, Google Maps and Waze. The **Directions** button is also in the regular notification when the event has an address.

The phone needs the Home Assistant app with location turned on, and must be chosen under **Family → Phones**. If it does not answer, the last place the app reported is used. If there is no place at all, you get the regular notification. Tell the people it is for before you turn it on.

## Notification on the phone

Turn on **Notification on the phone**, and those the trip concerns, and the driver, are told on their own phones. The notification has the button **We have left**. If none of them has a phone, it goes to the parents. Who has which phone is chosen under **Parents → Family**.

The speaker needs a voice in Home Assistant, such as Piper or Google Translate.

For your own automations, the event `familie_oppdrag_ut_dora` is sent with `phase` set to `snart` (when the countdown starts), `fem` (five minutes left) and `naa` (time to go). It also has `title`, `people`, `driver`, `leave`, `start` and `bring`, which is what has not been ticked:

```yaml
triggers:
  - trigger: event
    event_type: familie_oppdrag_ut_dora
    event_data:
      phase: fem
actions:
  - action: light.turn_on
    target:
      entity_id: light.hall
```

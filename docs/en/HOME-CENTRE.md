# Home centre

**English** · [Norsk](../HJEMMESENTRAL.md)

![The front page of Home centre, and the energy page](../img/en/hjemmesentral.png)

A dashboard for the adults: clock, weather, energy, music, doors, events and every room on one screen. It sits in [the chooser](CONTROLS.md#the-chooser) next to Family, and uses the same Home Assistant areas as Controls. You don't need Controls turned on to use Home centre.

**On this page:** [Set it up](#set-it-up) · [What the board leaves out, and why](#what-the-board-leaves-out-and-why) · [The pages](#the-pages) · [Change it later](#change-it-later) · [Cameras](#cameras) · [Energy](#energy) · [Who gets in?](#who-gets-in) · [When something is not right](#when-something-is-not-right)

## Set it up

![The check of your areas, and the choices for one room](../img/en/hjemmesentral-oppsett.png)

Open **Parents → Home centre**, and press **Set up**. There are three steps, and nothing is shown until you press **Start using it**.

### 1. Is everything in the right room?

This is the most important step. Home centre only knows what your areas tell it. A light in the wrong area ends up in the wrong room here too.

1. Open Home Assistant, and go to **Settings → Areas, labels & zones**.
2. Open each room, and check that the devices in it belong there.
3. Hide anything you don't want to see anywhere. What is hidden in Home Assistant is never included.
4. Come back to the board, and press **Look again**.

The board shows what it found in each room, and lists the things without an area. They can't be included until they have one.

### 2. How do you want to fill it?

| | **Fill it in for us** | **We choose everything** |
|---|---|---|
| To begin with | Lights, heating, music, doors and measurements that belong to the rooms | Empty rooms |
| New things in Home Assistant | Included by themselves | You turn them on |
| Suits | Most families, when the areas are in order | Those who want just a few things, or full control |

### 3. Check the rooms

Each room shows how many things are included, and how many are left out. Tap a room to see them and make changes. When it looks right, press **Start using it**.

## What the board leaves out, and why

When the board fills it in, it only includes what belongs in a room. Everything else is in the list with a reason, and can be turned on with one tap.

| Reason | What it is |
|---|---|
| **Switch. Include it if it controls something you use** | A switch can control anything, including things that should not be turned off from a screen on the wall |
| **Indicator light on a device** | The small light on a router, a socket or a sensor |
| **The lights in the group are shown one by one** | A light group where every light is already included |
| **TV** | Turn it on if you want to control it from here |
| **The same speaker is already included** | The speaker exists in more than one integration |
| **The room already has this reading** | One temperature, one humidity and one CO₂ is enough. A sensor that measures both temperature and humidity goes first |
| **Does not measure the air in the room** | Sensors in fridges, freezers, water, floors, ovens and computers |
| **No contact right now** | Lights and other things that are off right now are included when the contact is back. A missing measurement you turn on yourself, or let the board look again |

## The pages

| Page | What it shows |
|---|---|
| **Home** | The clock with the energy use around it, the weather, the music, who is home, what is open, the next events, and every room |
| **Rooms** | Everything in one room: lights with dimming, warm and cool light and colours, heating, speakers, doors, air and detectors |
| **Security** | Doors, locks and gates, recent events, detectors for smoke, gas and water, motion, and batteries at 15 % or less |
| **Cameras** | Only if you turn it on. Tap a picture to see it large |
| **Weather** | Hour by hour, and the days ahead |
| **Energy** | What you use now, today and in the last twelve hours |
| **Music** | All the speakers |
| **Calendar** | Events and dinners for the next week |

A page only appears when it has something to show. **Good night** on the front page turns off all the lights and pauses the music. Hold it down, so it is not pressed by accident. Doors and heating are left alone.

Recent events are the last eight from the past two days. The first two minutes after Home Assistant restarts don't count, because everything looks new then.

## Change it later

Press **Edit** in the menu, or open **Parents → Home centre**.

- **The rooms:** show or hide rooms and things, and move the rooms up and down.
- **The front page and the menu:** choose between events and a camera at the bottom right, and which pages are in the menu.
- **The chooser:** **Split screen** or **Like the look**. When Family, Controls and Home centre are all on, the split screen is always used.
- **Show on this screen:** turn it off on the screen in the children's room, and leave it on in the hallway. The choice applies only to the screen you are standing at, and is kept in the browser. If you clear the browser, you need to choose again. To keep someone out, use the [PIN](#who-gets-in).
- **Set up again:** start over with the three steps.

If you merge rooms in [Controls](CONTROLS.md), they are merged here too. What you hide is chosen separately.

## Cameras

Cameras are off until you turn them on under **Parents → Home centre → Cameras**.

- **The pictures are only shown on screens that are logged in to Home Assistant.** If you open the board without login, for example at the address `/tavla`, it says that you need to log in. That way guests on your network can't see your cameras.
- To see them on a tablet, open **Family** in the Home Assistant sidebar and log in there.
- You get a picture that is replaced every ten seconds on the front page and every three seconds on the camera page. It is not video.

## Energy

If you have set up **Energy** in Home Assistant, the board finds the meters by itself. Otherwise you choose them under **Parents → Home centre → Energy**.

- **In use now** is a sensor in W or kW, for example from a Tibber Pulse or another smart meter reader.
- **Used today** is a sensor in kWh.
- The bars around the clock are the average for each quarter of an hour in the last twelve hours. Each bar is where the clock was when the energy was used.

The history comes from Home Assistant. If the sensor is new, it fills up over time.

## Who gets in?

| What | How |
|---|---|
| Open Home centre | Everyone who can open the board, or only with the PIN if you turn on **Require PIN to open** |
| Unlock a door or open a gate | Always the PIN, every time |
| See the cameras | Only screens that are logged in to Home Assistant |
| Change what is shown | The PIN, like everything else under Parents |

> **Does the board open without login at home?** Then everyone on your network can open Home centre, and see who is home, whether the doors are locked and how much energy you use. Turn on **Require PIN to open** if others use the network. [Read more about security](SECURITY.md#controls-and-home-centre).

With the PIN on, Home centre locks when the screen goes back to the chooser.

## When something is not right

- **Something is missing:** open the room under **Parents → Home centre → The rooms**. If it is there, you can see why it was left out. If it is not, it has no area or is hidden in Home Assistant.
- **New things don't appear:** if you chose everything yourself, new things must be turned on. Press **Look again** first.
- **The energy page is missing:** the board found no meter. Choose one yourself under **Energy**.
- **"No picture from the camera":** check that the camera works in Home Assistant.
- **Home centre is not in the chooser:** check that **Show on this screen** is on. The choice applies to each screen.

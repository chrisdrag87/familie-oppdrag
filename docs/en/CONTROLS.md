# The chooser and Controls

**English** · [Norsk](../STYRING.md)

![The house in Controls, and one of the rooms](../img/en/styring.png)

Control lights, heating, music and doors from the same screen as the family board. The rooms are built from the areas you already have in Home Assistant, so there is nothing to draw or put together.

**On this page:** [Turn it on](#turn-it-on) · [What is included](#what-is-included) · [What you can control](#what-you-can-control) · [The machines](#the-machines) · [The chooser](#the-chooser) · [Who can control the house?](#who-can-control-the-house) · [When something is not right](#when-something-is-not-right)

Would you rather show your own Home Assistant dashboard when you tap Controls? See [Your own dashboard](OWN-DASHBOARD.md).

## Turn it on

Controls is off until you turn it on.

1. **Look over your areas in Home Assistant first:** **Settings → Areas, labels & zones**. A light in the wrong area ends up in the wrong room on the board too.
2. Open **Parents → Controls** on the board, and turn on **Show Controls**.
3. Press **Switch** at the bottom right, and choose **Controls**.

| Choice | What it does | To begin with |
|---|---|---|
| **Back to the chooser** | How long the screen must be left alone before it goes back: never, 2, 5, 10 or 30 minutes | 5 min |
| **Heating limits** | The coldest and warmest temperature you can choose on the board, between 5 and 35 °C | 15 to 28 °C |
| **The rooms** | Hide a room, merge it with another, or include switches | Every area with something to show |

## What is included

- **Every area with something to show:** lights, heating, speakers, doors, windows, locks, gates, covers or a temperature.
- **Everything outdoors becomes one room.** Areas called for example Garden, Patio or Balcony are gathered under **Outside**.
- **Floors:** if every room has a floor in Home Assistant, the house is drawn floor by floor.
- **Light groups** are left out when all the lights in the group are already there. You don't have to see the same thing twice.
- **The temperature** is the one you have chosen for the area in Home Assistant. If you have not chosen one, a sensor in the room is used. Sensors in fridges, water, floors and computers don't count.

**These are never shown by themselves:**

- Anything hidden or disabled in Home Assistant.
- Anything without an area.
- **Switches.** A switch can control anything. Tap the room under **Parents → Controls → The rooms**, and include the ones that control a lamp or something else you use. They then appear as lights that can only be turned on and off.
- **TVs.** They can be included in [Home centre](HOME-CENTRE.md).

## What you can control

| Page | What you do there |
|---|---|
| **Rooms** | See the whole house. Tap a room to open it |
| **Lights** | Turn lights on and off, and dim the ones that can be dimmed. **Turn all off** turns off every light in the house |
| **Heating** | Set the temperature, within your limits |
| **Music** | Play, pause, skip and change the volume of what is already playing. Choosing what to play is coming in 0.9.0 |
| **Doors** | See what is open. Lock and close, and move the covers |

A page only appears when it has something to show. Controls follows the look of the board, and is drawn in its own way in all five:

![Controls in The house, The fridge, The colours, The day and The line](../img/en/styring-utseender.png)

## The machines

Washing machine, tumble dryer and dishwasher are shown in the room where they stand: running, done or not running.

1. Go to **Parents → Chores → The house keeps an eye out**, and press **Add**.
2. Choose the machine, or the smart plug it is connected to.
3. Choose which of the children should get the chore when it is done. Choose nobody, and the machine is only shown on Controls.

- **It must have an area** in Home Assistant. Otherwise the board does not know which room it is in.
- **Minutes left** are shown when the machine reports them to Home Assistant. A smart plug does not, and then it says "Running".
- **Emptied:** tap the room, then **Emptied**. No PIN is needed. If someone starts the machine again, it also counts as emptied.

## The chooser

![The split chooser with three dashboards, and the chooser in The house](../img/en/velgeren.png)

The chooser is where you pick **Family**, **Controls** or [**Home centre**](HOME-CENTRE.md). It is there when at least one of the last two is turned on.

- **Switch** at the bottom right always goes to the chooser.
- **It comes back by itself** when nobody has used the screen for a while, and after the photos have been showing.
- **It suggests what fits right now:** Family in the morning, and when the next event or dinner is close. Otherwise whatever you used last. If someone touches the screen after a pause, the suggestion opens after ten seconds.
- **Choose Never** under **Back to the chooser** if the screen should stay where you left it.
- On phones it does not go back by itself.

With Home centre turned on, the dashboards are shown side by side, with the clock in the middle. If you only have two, you can choose **Like the look** under **Parents → Home centre → The chooser** instead.

## Who can control the house?

| What | Without the PIN | With the PIN |
|---|---|---|
| Lights, heating and music | Yes | |
| Lock a door, close a gate, move covers | Yes | |
| **Unlock a door or open a gate** | No | Every time |

> **Do others than the family use the screen?** Everyone who uses a screen with the board can control lights, heating and music when Controls is on. [Read more about security](SECURITY.md#controls-and-home-centre).

The board can only control what it shows. If you hide a room, it can't be controlled from here either.

## When something is not right

- **A room is missing:** check that the area has something in it, and that it is not hidden in Home Assistant or under **Parents → Controls → The rooms**.
- **A light is missing:** it has no area, is hidden, or is a switch you need to include yourself.
- **A light is in the wrong room:** move it in Home Assistant. The board follows.
- **The room shows the wrong temperature:** open the area in Home Assistant, and choose which sensor to use.
- **The house is drawn without floors:** at least one of the rooms has no floor in Home Assistant.
- **"Can't reach …":** the device has no power or no network. Check it in Home Assistant.

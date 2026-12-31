![Familie-oppdrag: a family board on a tablet and a phone, with who is home, the calendar, dinner, the bus and things to remember](docs/img/en/forside.png)

# Familie-oppdrag

[![Marketplace](https://img.shields.io/badge/Marketplace-add%20from%20link-1f6f5c)](https://www.home-assistant.io/integrations/marketplace) [![Release](https://img.shields.io/github/v/release/chrisdrag87/familie-oppdrag?color=1f6f5c&label=release)](https://github.com/chrisdrag87/familie-oppdrag/releases) [![Checks](https://github.com/chrisdrag87/familie-oppdrag/actions/workflows/kontroll.yml/badge.svg)](https://github.com/chrisdrag87/familie-oppdrag/actions/workflows/kontroll.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-fbd35c)](LICENSE)

**English** · [Norsk](README.nb.md) · [Dansk](README.da.md)

A family board, chores, screen time and pocket money for Home Assistant. Put it on an old tablet in the kitchen, on your phone or on the wall.

### [▶ Try it in your browser](https://chrisdrag87.github.io/familie-oppdrag/?lang=en)

The demo runs the real thing with a made-up family. Nothing to install, and nothing is saved. The PIN is 2468.

| | |
|---|---|
| **[Family board](#family-board)** | Who is home, calendar, dinner, shopping list, bus, bins, reminders and photos on one page |
| **[The house](#control-the-house)** | Lights, heating, music and doors from the same screen, and a separate dashboard for the adults |
| **[Chores](#chores-and-pocket-money)** | The child reports, an adult approves, and it becomes screen time and pocket money |
| **[Auto-stop](#auto-stop)** | Switch, PlayStation, Xbox, Apple TV and TV stop when the time is up |
| **Easy to set up** | A page on the board takes you through it in about ten minutes |
| **Yours** | Everything is stored in your own Home Assistant. Made for old tablets too, down to Safari 12 |

The name is Norwegian for "family chores". Everything is available in English, Norwegian and Danish, and you can [add your own language](docs/en/TRANSLATE.md).

**On this page:** [Install](#install) · [Family board](#family-board) · [Control the house](#control-the-house) · [Chores and pocket money](#chores-and-pocket-money) · [Auto-stop](#auto-stop) · [All the guides](#all-the-guides) · [Troubleshooting](#troubleshooting) · [Privacy](#privacy) · [For developers](#for-developers)

## Install

[![Open in the Marketplace](https://img.shields.io/badge/Open%20in-Marketplace-18bcf2?style=for-the-badge&logo=homeassistant&logoColor=white)](https://my.home-assistant.io/redirect/hacs_repository/?owner=chrisdrag87&repository=familie-oppdrag&category=integration)

1. Press the button above. Or go to **Settings**, **Marketplace**, select **Add from link** in the upper-right corner, and paste `https://github.com/chrisdrag87/familie-oppdrag`. Home Assistant asks you to connect a free GitHub account the first time.
2. Select **Install** on the **Familie-oppdrag** page, and restart Home Assistant.
3. Go to **Settings → Devices & services → Add integration**, and search for **Familie-oppdrag**.
4. Enter the child's first name and who the child can ask. Choose whether the child has screen time, and which screens it uses.
5. Set up [auto-stop](docs/en/CONSOLES.md) with the gear next to each screen.
6. If you have more children, press **Add child**.
7. Open **Family** in the sidebar and then **Parents**. **Get started** takes you through the [family board](docs/en/BOARD.md) in about ten minutes.

The sidebar gets one item with each child's name, and **Parents** for the adults. Notifications, access and a separate tablet are covered in the [installation guide](docs/en/INSTALL.md).

## Family board

![The family board on a tablet and a phone, with calendar, dinner, bus and things to remember](docs/img/en/tavla.png)

One page for the whole family, for the kitchen tablet, your phone or a screen on the wall.

- **Today:** who is home, what is happening, dinner, the next bus, the bins and what to bring tomorrow.
- **Ready for tomorrow?** In the evening you see what is missing: a driver, dinner, the gym kit or the bins. Sort it all out in one place.
- **The weather:** tap it, and see whether you need rain gear, and when.
- **Calendar:** by day, week or month. Sync both ways with Google, or use iCloud or a calendar on the board. School disappears by itself on days off. Type "Dentist Alex Friday 2:30 pm" and the rest is filled in. Tap an event to see its address and description.
- **Who is driving:** choose a driver for football practice. If nobody has said yes, the parents are asked the evening before.
- **There on time:** type the address, and see how long the trip takes by car, bus, bike or on foot. The board counts down when you need to leave, and shows what to bring.
- **A notification when to leave:** worked out from where you are, with directions one tap away.
- **Children with two homes:** the board knows who is here, and when the child comes.
- **Dinner and shopping list:** choose a dish and send its items straight to the list, sorted the way your shop is.
- **The house keeps an eye out:** when the dishwasher is done, the chore appears for the children by itself.
- **Recipes:** paste a link, choose the number of servings, and cook one step at a time in large text.
- **Chores:** the kids open their own page.
- **Parents, behind a PIN:** approve, add days off and messages, and change everything on the board.

![Calendar, dinner, shopping list and photo mode](docs/img/en/tavla-faner.png)

![Travel time in the event form, and the notification on the phone when it is time to leave](docs/img/en/tavla-reise.png)

![Choosing a driver, and the countdown when it is time to leave](docs/img/en/tavla-ut-dora.png)

There are [five looks](docs/en/LOOKS.md). The house is the one shown in this guide:

![The house, The fridge, The colours, The day and The line](docs/img/en/tavla-utseender.png)

**[Get started with the board](docs/en/BOARD.md)** · [Get there on time](docs/en/TRIPS.md) · [Calendars](docs/en/CALENDARS.md) · [Tablets and wall screens](docs/en/TABLET.md)

## Control the house

![Controls and Home centre in the chooser](docs/img/en/velgeren.png)

The same screen can control the house. Press **Switch**, and choose between Family, Controls and Home centre. When nobody is using the screen, it goes back to the choice by itself. Both are off until you turn them on.

- **[Controls](docs/en/CONTROLS.md), for the whole family:** lights, heating, music and doors. The rooms are built from the areas you have in Home Assistant, and drawn in the style of the look you have chosen.
- **[Home centre](docs/en/HOME-CENTRE.md), for the adults:** clock, weather, energy, music, doors, events and every room on one screen. Let the board fill it in, or choose everything yourself.
- **Safe:** unlocking a door or opening a gate needs the PIN every time. Cameras are only shown on screens that are logged in to Home Assistant.

![The house in Controls, and one of the rooms](docs/img/en/styring.png)

![The front page of Home centre, and the energy page](docs/img/en/hjemmesentral.png)

## Chores and pocket money

<p align="center"><img src="docs/img/en/slik-virker-det.gif" width="800" alt="Alex reports that the table is set, an adult approves on the phone, and Alex gets ten minutes and one pound"></p>

The child reports a chore as done. An adult approves it from their phone, and only then do the minutes and the money arrive. Nothing approves itself.

### The child's page

![The child's four tabs: Chores, Play, Book and History](docs/img/en/barnesiden.png)

| Tab | What the child does there |
|---|---|
| **Chores** | Sees what each chore gives, and presses **I'm done**. Can add a short message. |
| **Play** | Chooses a screen and for how long, and starts the time. If the child stops early, the rest comes back. Can also ask to save time for tomorrow. |
| **Book** | Reports a finished book, to get the book bonus. |
| **History** | Sees what has been approved, used and paid out. |

The page has the same five looks as the board, and the child can choose their own with the palette at the top:

![The child's page and the parents' page in the five looks](docs/img/en/sider-utseender.png)

### Several children

![The children choose their name, each has their own chores, and the parents approve on the phone](docs/img/en/flere-barn.png)

Each child has their own chores, money, rules and history. **Screen time is optional for each child.** Without it, chores only give money, and everything about screens is hidden. You can turn it on when the child is older.

Names and rules are changed with the **gear** next to the child. If you remove a child, the history stays in `config/familie_oppdrag`.

### What the parents do

![Approval, reminders, bus and bins, and school on the board](docs/img/en/tavla-foreldre.png)

The first adult chooses a PIN of 4 to 8 digits. With notifications set up, you hear about it as soon as the child reports something, and can approve straight from the notification. The integration does not move any money: you mark it as paid when you have paid.

<details><summary><b>There is also a separate page in the Home Assistant sidebar</b></summary>

It is called **Parents**, and has the same PIN. It is handy if you only use chores and not the board. It also shows the whole week, and which screens stop by themselves.

![The separate page for parents on a phone: PIN, approval, chores and screens](docs/img/en/foreldresiden.png)
</details>

### The rules

Each child has their own rules. Change them under **Settings → Devices & services → Familie-oppdrag → the gear next to the child**.

| Rule | From the start |
|---|---|
| Free screen time every day | 20 min |
| Most screen time in one day, including the free time | 180 min |
| Most money for chores | 3 per day and 15 per week, in your currency |
| Bonus for a finished book, outside the weekly limit | 5 |
| Saving time for the next day | At most 30 min per day and 60 min in total, lasts 7 days |
| Chores at the weekend | Give screen time, but no money |

The amounts are in whole units of the currency set in Home Assistant. Currencies where 5 is a small amount, such as Norwegian kroner, start higher.

- When the daily limit for money is reached, chores still give screen time.
- Bonus time from an adult is outside the daily limit, and is only valid that day.
- If the same book is reported twice, the adult is told before approving.
- You can decide that the free time only counts for some of the screens. The child must earn time for the others.

## Auto-stop

The integration stops the screens itself when the time is up. You do not need any automations. Press **Add screen**, choose the type and then the device.

| Screen | What happens when the time is up |
|---|---|
| Nintendo Switch | It locks, and opens again when the child starts approved time |
| PlayStation 5 and 4 | It goes into rest mode |
| Xbox and Apple TV | They turn off |
| TV, PC, tablet and others | What you choose is turned off: the TV, a smart plug, Wi-Fi for the device, or a script |

- **Guard:** the screen can also be stopped when it is used without approved time. [Off by default](docs/en/CONSOLES.md#the-guard-is-off-by-default).
- **Adults:** press **I'm going to use it** on the parents' page, and you are left in peace.
- **Several children on one screen:** it stops only when none of them has time left.
- **If it does not stop,** the parents get a notification.

The **[guide for consoles](docs/en/CONSOLES.md)** shows how to get Switch, PlayStation 5 and 4, Xbox and Apple TV into Home Assistant. Without auto-stop, the child's page says "You stop it", and it is down to trust.

## All the guides

| Guide | What it covers |
|---|---|
| [Installation](docs/en/INSTALL.md) | Marketplace, adults, notifications, PIN and the child's page |
| [Family board](docs/en/BOARD.md) | Setup step by step, all the tabs, and what the parents control |
| [The chooser and Controls](docs/en/CONTROLS.md) | Lights, heating, music and doors from the board |
| [Home centre](docs/en/HOME-CENTRE.md) | The dashboard for the adults: setup, pages, cameras and energy |
| [Get there on time](docs/en/TRIPS.md) | Driver, countdown, travel time, and a notification when to leave |
| [Calendars](docs/en/CALENDARS.md) | Google, iCloud, sync with your phones, and the board in your phone's calendar |
| [Looks](docs/en/LOOKS.md) | The five looks, day and evening |
| [Tablets and wall screens](docs/en/TABLET.md) | iPad, Android, old tablets, and how to look after the battery |
| [Consoles and auto-stop](docs/en/CONSOLES.md) | Switch, PlayStation 5 and 4, Xbox, Apple TV, TV and PC |
| [Your own automations](docs/en/DEVICES.md) | Sensors, events and actions, with examples |
| [Security](docs/en/SECURITY.md) | Who can do what, and exactly what goes online |
| [Backup](docs/en/BACKUP.md) | What is stored where, and how to restore |
| [Translate](docs/en/TRANSLATE.md) | Add your own language with one file |

## Troubleshooting

<details><summary><b>The child's page cannot connect</b></summary>

If the page is opened outside Home Assistant, the tablet must reach Home Assistant on your home network. If you use your own web server, it must pass on `/api/familie_oppdrag/skjerm/`. See the [installation guide](docs/en/INSTALL.md#a-separate-tablet).
</details>
<details><summary><b>The tablet shows a code</b></summary>

Screens that are not logged in to Home Assistant must be connected once. Enter the code under **Settings → Devices & services → Familie-oppdrag → the gear → Connect a screen**. [How to do it](docs/en/TABLET.md#connect-the-screen). This also goes for screens that worked without a login before 0.8.5. [More about the upgrade](docs/en/INSTALL.md#from-084-or-older-to-085). Away from home, the child opens the page from the menu in the Home Assistant app.
</details>
<details><summary><b>The calendar is empty, or does not accept events</b></summary>

See [When the calendar does not do what you want](docs/en/CALENDARS.md#when-the-calendar-does-not-do-what-you-want).
</details>
<details><summary><b>The board does not open on the tablet</b></summary>

See [When the page does not open](docs/en/TABLET.md#when-the-page-does-not-open).
</details>
<details><summary><b>The pages are in the wrong language</b></summary>

Open the **gear** on the integration, choose **Adults, access and notifications**, and change **Language**. If you installed a version before 0.6, it stays in Norwegian until you change it.
</details>
<details><summary><b>I get no notifications</b></summary>

Open the **gear** on the integration, and check that your phone is chosen under **Notifications to the parents**. If it is not in the list, open the Home Assistant app on the phone first. If you use the board, you also choose a phone for each person under **Parents → Family**.
</details>
<details><summary><b>The buttons in the notification do nothing</b></summary>

The phone must be logged in as one of the users you chose as a parent. If none is chosen, it must be an administrator.
</details>
<details><summary><b>I forgot the PIN</b></summary>

Run the action `familie_oppdrag.reset_pin` under **Developer tools → Actions** as an administrator. The next adult who opens the page chooses a new one.
</details>
<details><summary><b>The minutes cannot be used on one of the screens</b></summary>

Then only the free time is left, and it is not allowed on that screen. Open the screen with the gear, and look at "The free time can be used here".
</details>
<details><summary><b>The screen does not stop</b></summary>

See [When something does not stop](docs/en/CONSOLES.md#when-something-does-not-stop).
</details>
<details><summary><b>The page looks old after an update</b></summary>

Restart Home Assistant and reload the page. In the app: pull the page down, or close the app completely.
</details>

## Privacy

- Everything is stored in your own Home Assistant. Notifications go through the Home Assistant app.
- The board fetches departures, collection days and school holidays from the internet only if you add them. If you type an address on an event, it is looked up to find the travel time. This can be turned off. Names, event titles, messages and photos are never sent there. [See exactly what is fetched](docs/en/SECURITY.md#what-is-fetched-from-the-internet).
- **Everything needs a login, also at home.** A tablet that can't log in is connected with a code and gets a key of its own, which can be revoked at any time. There is more on the [security page](docs/en/SECURITY.md).
- **The child can never approve anything,** and everything for the parents needs the PIN.
- The parents' page needs both a Home Assistant user and a PIN, and both are checked on the server.

## For developers

The [online demo](https://chrisdrag87.github.io/familie-oppdrag/) is built from the real code by `tools/web/build.py`, and runs entirely in the browser.

Try the pages without Home Assistant, with a made-up family:

```
python3 tools/demo.py --sprak=en --land=US --valuta=USD
```

| Where | What |
|---|---|
| `custom_components/familie_oppdrag/engine.py` | The accounts. Pure Python, without Home Assistant |
| `custom_components/familie_oppdrag/manager.py`, `api.py` | Storage, notifications, the child's API and the parents' commands |
| `custom_components/familie_oppdrag/control.py` | Auto-stop and guard for the screens |
| `custom_components/familie_oppdrag/board.py`, `hub.py` | The family board: its content, and the link to calendars, weather, buses and bins |
| `custom_components/familie_oppdrag/frontend/` | All the pages, with no build step |
| `custom_components/familie_oppdrag/frontend/sprak/` | One file per language. [How to translate](docs/en/TRANSLATE.md) |
| `tests/` | Run `python3 -m pytest -q` |
| `tools/pictures.py` | Makes all the pictures here, with made-up content only |

The code and its comments are in Norwegian. Issues and ideas are welcome in English or Norwegian in [Issues](https://github.com/chrisdrag87/familie-oppdrag/issues/new/choose). Diagnostics from the integration help a lot, and have no names or addresses. Please leave out names, pictures and anything else private about children. The changes in each release are in [CHANGELOG.md](CHANGELOG.md).

Would you like to support the work? It is entirely optional, and much appreciated: [Buy Me a Coffee](https://buymeacoffee.com/chrisdrag).

## License

[MIT](LICENSE)

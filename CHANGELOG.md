# Changes

**English** · [Norsk](CHANGELOG.nb.md)

## 0.8.5

The adults can have tasks of their own, and Controls shows the washing machine. Both were requested by a family using the board. Everything also needs a login now, even at home.

> **Important when you upgrade:** tablets that are not logged in to Home Assistant show a code the first time afterwards. Enter it in Home Assistant, and the board opens again. It takes half a minute, and is done once for each screen. [How to do it](docs/en/TABLET.md#connect-the-screen)

### Safer

- **Everything needs a login, also at home.** Until now anyone on the network could open the child's page, and the board if you had chosen that.
- **Old tablets get a key of their own.** They are connected with a code that only an administrator can enter, and can be removed under **Parents → Screens**. A tablet can also get only the child's page.
- **PIN:** the lock after five wrong tries also holds when many tries arrive at the same time.
- **Nintendo Switch:** the limit you had before is kept, and put back when the screen or the integration is removed. If the used time is missing, nothing is changed, so the console doesn't lock too early.
- **The time zone** is the one in Home Assistant. Until now the day, the week and the weekend always followed Norwegian time.

Thanks to Franck Nijhof, who reviewed the code and found this.

### Tasks for the adults

- **Cards for the adults** under **Chores**, next to the children. A task is ticked off with one tap. There is no money, screen time or approval.
- **One day or every week.** What was not done stays until it is done, or until the next time it is due.
- **Whoever has time.** The task is shown to all the adults until one of them takes it.
- **Off until you turn it on:** **Parents → Chores → Tasks for the adults**. You also choose who should have a card there. [How it works](docs/en/BOARD.md#tasks-for-the-adults)

### The machines on Controls

- **Washing machine, tumble dryer and dishwasher** are drawn in the room where they stand, in all five looks. You see whether they are running, done or not running.
- **Minutes left** are shown when the machine reports them itself. On a smart plug it says "Running".
- **Emptied:** one tap, and "Done" is gone.
- **The children don't need to have the chore.** Choose nobody under **The house keeps an eye out**, and the machine is only shown on Controls. [How it works](docs/en/CONTROLS.md#the-machines)

### Better on phones

- "Who are you?" has lower cards when the adults are included, so everyone fits.
- In **The fridge**, the temperature covered part of long room names.

**When you upgrade:** take a [backup](docs/en/BACKUP.md), restart Home Assistant, and reload the page on your phone and tablet. Machines you already follow appear on Controls by themselves, as long as they have an area in Home Assistant.

**Tested:** in a real Home Assistant with test machines and a simulated Switch, in all the looks on phone, tablet and large screen, in Norwegian, Danish and English, and in the Safari engine.
**Not tested yet:** on real phones, tablets and a Switch, and with a machine that reports the minutes left itself. Please tell us how it looks at your place.

## 0.8.4

A small release that fixes the board on phones. If you only use a tablet, you will notice little.

### Fixed on phones

- **The fridge** could be dragged sideways, and the clock, the date and the weather ended up outside the screen. This came with 0.8.3.
- In **The fridge**, "Today" and "Tomorrow" are on one line again.
- In **The day**, the weather at the top was cut off on some phones.
- In **The house**, **The colours** and **The line**, the buttons at the top stuck out a little on narrow phones, mostly in English.

### Better on phones

- **The chooser** has been redrawn for when Family, Controls and Home centre are all on, or two of them with a split screen. Each dashboard has its own field, and is shown as a small phone next to its name.

### The demo on the web

- It starts by letting you pick a look, now includes Home centre, and also works when the link is opened inside Facebook. [Try it](https://chrisdrag87.github.io/familie-oppdrag/?lang=en)

**When you upgrade:** take a [backup](docs/en/BACKUP.md), restart Home Assistant, and reload the page on your phone. No settings have changed.

**Tested:** all the looks and tabs in three phone widths, in Norwegian, Danish and English, in a browser on a computer.
**Not tested yet:** on a real phone. Please tell us how it looks at your place.

## 0.8.3

The board is no longer just for the family. The same screen can now control lights, heating, music and doors, and the adults get a dashboard of their own. The rest of the release makes the evening easier and the setup shorter.

**Upgrading?** Everything you have added stays, and Controls, Home centre and cameras are off until you turn them on. Read [When you upgrade to 0.8.3](#when-you-upgrade-to-083) at the bottom, especially if the board opens without login.

### Control the house

- **Controls.** Lights, heating, music and doors from the board. Turn it on under **Parents → Controls**. The rooms are built from the areas you already have in Home Assistant, and drawn in the style of each of the five looks. You can hide rooms, merge two rooms, include switches, and set limits for how warm and cold it can be set. [How it works](docs/en/CONTROLS.md)
- **Home centre, a dashboard for the adults.** Clock, weather, energy, music, doors, events and every room on one screen, with separate pages for rooms, security, weather, energy, music and calendar. [How it works](docs/en/HOME-CENTRE.md)
  - **The setup starts by checking your areas,** so things end up in the right room. Things without an area are listed.
  - **You choose how it is filled:** the board does it for you, or you choose everything yourself. If the board fills it in, you see what was left out, and why: switches, indicator lights, duplicates, and sensors that don't measure the air in the room.
  - **Everything can be changed later:** rooms, their order, every single thing, the pages in the menu and the energy meters.
  - **A PIN to open it** if you like. It can also be turned off on individual screens.
  - **Good night:** hold the button, and all the lights turn off and the music pauses.
- **Cameras** in Home centre, if you turn them on. The pictures are only shown on screens that are logged in to Home Assistant, never on a board that opens without login. [Read more](docs/en/HOME-CENTRE.md#cameras)
- **The chooser.** When Controls or Home centre is on, there is a **Switch** button at the bottom right. That is where you choose between Family, Controls and Home centre. When the screen is not in use, it goes back there by itself, and suggests what fits right now. You choose how long it should wait. [How it works](docs/en/CONTROLS.md#the-chooser)
- **The PIN every time** someone wants to unlock a door or open a gate. This applies to both dashboards, and can't be turned off.

### Every day on the board

- **Ready for tomorrow?** From 18:00 the front page shows what is missing for the next day: a driver, dinner, things for the bag and the bins. One tap opens the list, where you sort it all out in one place. [How it works](docs/en/BOARD.md#ready-for-tomorrow)
- **The weather with one tap.** Tap the weather on the front page. The board says whether to bring rain gear, when the rain starts and stops, and what to wear to each event. **Hour by hour** shows temperature and rain, and the days ahead. [How it works](docs/en/BOARD.md#the-weather)
- **The calendar by day, week or month.** Switch with the buttons at the top. The day shows everyone side by side, and the month has a dot for each person who has something on. Each screen remembers its own choice. [How it works](docs/en/BOARD.md#day-week-or-month)
- **A plan for a whole month.** Nurseries often give out one plan for the month. You can now add it for this month or the next, as a PDF or a picture. That is why it is called **Plans** under **Parents**, and no longer Weekly plans. [How it works](docs/en/BOARD.md#weekly-plans)
- **Collection days from RIR** in Norway. If you live in Molde, Hustadvika, Aukra, Gjemnes or Rauma, you can search for your address under **Parents → Bus, post and bins**. Thanks to @knutiv4r for the suggestion and the thorough description ([#1](https://github.com/chrisdrag87/familie-oppdrag/issues/1)).

### Easier to set up

- **A new overview under Parents.** The side menu with all the sections is gone. Instead the tab opens with three groups: **Every day**, **The family and your days** and **The screen and the house**. Below each name you see briefly what is set up.
- **Get started is four steps, not seven,** one at a time: who lives here, nursery or school, calendar and look. Add the rest when it suits you.
- **Less on the screen at once.** Inside each section the most important part is open, and the rest is folded away. No settings have been removed.
- **The full path to the setting.** If no phones are chosen for notifications, the board now shows exactly where to do it in Home Assistant.

### Fixed

- On Android tablets the keyboard closed right away when you tapped an empty field, for example in "New event". Now it stays open, also in messages and recipes. An error message in an open window no longer disappears when the keyboard closes.
- "Every 3 weeks", "Every 4 weeks" and similar on the collection days were shown in Norwegian even when the board was in English or Danish.

### Guides

- Two new pages: [The chooser and Controls](docs/en/CONTROLS.md) and [Home centre](docs/en/HOME-CENTRE.md).
- The [board guide](docs/en/BOARD.md) now covers the weather, the calendar, Ready for tomorrow and the new overview. All the pictures are new.
- The [security page](docs/en/SECURITY.md#controls-and-home-centre) explains who can control what.

### When you upgrade to 0.8.3

1. Take a [backup](docs/en/BACKUP.md), as you should before every upgrade.
2. Update in the Marketplace, and restart Home Assistant.
3. Reload the page on every screen. If it looks old on a computer, press Ctrl and F5.

| What you notice right away | What is off until you turn it on |
|---|---|
| The line **Ready for tomorrow?** from 18:00 | Controls |
| The new overview under **Parents** | Home centre, and the PIN to open it |
| Day, week and month in the calendar | Cameras |
| The forecast when you tap the weather | The chooser and **Switch**, which come with Controls or Home centre |

- **Does the board open without login at home?** If you turn on Controls, everyone on your network can control lights, heating and music. If you turn on Home centre, they can also see who is home, whether the doors are locked, and your energy use. Use **Require PIN to open**, or require login, if others use the network. [Read about security](docs/en/SECURITY.md#controls-and-home-centre)
- **Look over your areas in Home Assistant** before you turn on Controls or Home centre. It saves you most of the tidying afterwards.
- **New from the internet:** only the collection days from RIR, and only if you search for your address. When you search, the address is sent to both Trondheim Renholdsverk and RIR. [See what is sent](docs/en/SECURITY.md#what-is-fetched-from-the-internet)

**Tested:** Controls and the chooser in Safari on a real iPad, and everything in a separate test installation of Home Assistant and in Safari's browser engine.
**Not tested yet:** Home centre on a real iPad or iPhone, and the new parts on tablets that only have Safari 12. We would love to hear how it goes.

### Coming in 0.9.0

Control of Spotify, radio, Music Assistant, YouTube Music and more, with a speaker picker.

## 0.8.2

- **The weekly plan from school.** Add it as a PDF or a picture under **Parents → Weekly plans**, for this week, next week or every week. The children open it with one tap on the front page, in the calendar or on their own page. [How it works](docs/en/BOARD.md#weekly-plans)
- **The week number** is now on the front page in every look. It is still at the top of the calendar.
- In The fridge, "Put up a drawing" sat partly on top of the drawing on older iPads. This is fixed.

## 0.8.1

- After fetching a recipe and picking a day on a phone, the **Add it to Sunday** button could be hidden behind the buttons at the bottom. The page now scrolls to it.
- If you switched back to Norwegian while the board was open, weekdays and months stayed in the previous language.
- The front page now fits on one tablet screen without scrolling, in every look for a family of four. Before, the last messages were hidden behind the tabs in The house, The day and The line.
- The **Add** button under **Remember and messages** no longer sticks out of its card on phones.

## 0.8.0

The biggest release so far. The board now helps you get there on time: who is driving, when to leave, and how long the trip takes. Recipes go straight onto the dinner, and chores appear by themselves when the machine is done.

**Upgrading from an older version?** Read [When you upgrade](#when-you-upgrade-to-080) at the bottom.

### Calendar and trips

- **Who is driving?** Choose a driver for an event, for one day or every week. A red car with a question mark shows that nobody has said yes. The evening before, the parents are asked on their phones, with the button **I'll drive**. They are also told when someone has to be in two places at once. [How it works](docs/en/TRIPS.md#who-is-driving)
- **Time to leave.** The board counts down when you need to go, and shows what to bring. It works for school too, and mentions rain or snow. A light can flash, and a speaker can say it. [How it works](docs/en/TRIPS.md#when-you-need-to-leave)
- **Address and travel time.** Get suggestions as you type the address, and see at once how long the trip takes by car, bus, bike or on foot. By bus, you see which departure to take. [How it works](docs/en/TRIPS.md#address-and-travel-time)
- **From where the phone is.** If you are at work before an event, the board can work it out from where you are, and tell you when to leave. The notification opens directions in Apple Maps, Google Maps or Waze. Off until you turn it on. [How it works](docs/en/TRIPS.md#from-where-the-phone-is)
- **Children with two homes.** Choose every two weeks or every other weekend, which day you switch, and exceptions for holidays. The board shows when the child comes. [How it works](docs/en/BOARD.md#children-with-two-homes)
- **The post.** See which days post is delivered. The days are looked up in Norway, Sweden and Finland, and elsewhere you choose them yourselves. [How it works](docs/en/BOARD.md#the-post)
- **Special days** such as Christmas Eve, New Year's Eve, Mother's Day and Father's Day are in the calendar. Can be turned off.
- **Countdowns** to holidays can be removed one by one, or turned off. A birthday that has passed counts down to next year.
- **Private calendars.** It is clearer whether a calendar is shown, only shows "Busy", or is hidden.

### Dinner and shopping list

- **Recipes.** Paste the link to a recipe, or paste the text. Choose the number of servings, and cook one step at a time in large text, with a timer. [How it works](docs/en/BOARD.md#recipes)
- **A notification to the person who cooks.** The board knows how long the dish takes and when you eat, so it can say when to start. Off until you turn it on. [How it works](docs/en/BOARD.md#a-notification-to-the-person-who-cooks)
- **Dinner at another time.** Move dinner for one day, or every week on the same weekday. The timeline shows who is busy when. [How it works](docs/en/BOARD.md#dinner-at-another-time)
- **The items follow the dinner.** If you change or remove a dinner, its items can leave the shopping list too. Anything you wrote yourselves stays.
- **Empty the list** with one tap and the parents' PIN.
- **A better shopping list.** More items land on the right shelf, and amounts from recipes are rounded to something you can buy.

### Children and chores

- **The house keeps an eye out.** The chore appears by itself when the dishwasher, washing machine or tumble dryer is done, when the bins go out, when the post is to be fetched, or when another sensor says so. Without a sensor, you put it out yourselves with two taps. Whoever is first gets it. [How it works](docs/en/BOARD.md#the-house-keeps-an-eye-out)
- **Ask the parents first.** If you want to decide whether the chore goes out, you get a notification with two buttons: put it out, or not now.
- **A photo of the chore**, if you want one. Off by default, and turned on for one chore at a time. The photo can be taken on the board, comes in the notification, and is deleted when you have answered. [How it works](docs/en/BOARD.md#a-photo-of-the-chore)

### Notifications

- **Everyone's own phone.** Choose a phone for each person, so notifications go to the person they are for.
- **A notification when you need to leave**, with a button to say you have left, and one for directions. Off until you turn it on. [How it works](docs/en/TRIPS.md#notification-on-the-phone)

### Looks

- **A new look: The fridge.** The day as notes, photos and letter magnets on the fridge door. It works on the children's pages and the parents' page too. [See the looks](docs/en/LOOKS.md)

### Fixed

- Windows no longer jump to the top when you tap something further down.
- While Home Assistant starts, you see an ordinary message instead of a technical error, and what you wrote is sent when it is ready.
- A holiday in the family's own calendar and the school holiday on the same day are shown once, even when they have different names for each child.
- Events from the board never end up in a calendar that only shows "Busy".

### For your own automations

- The events `familie_oppdrag_ut_dora` and `familie_oppdrag_huset`, and the action `familie_oppdrag.chore_ready`. [Examples](docs/en/BOARD.md#the-house-keeps-an-eye-out)

### When something does not work

- **Diagnostics.** Download diagnostics from the integration, and attach the file when you [report it](https://github.com/chrisdrag87/familie-oppdrag/issues/new/choose). Our part has only counts and choices, no names, addresses or events.

### When you upgrade to 0.8.0

- Everything you have added comes along. Still, take a [backup](docs/en/BACKUP.md) first, as you should before every update.
- **New from the start:** the special days in the calendar, and address suggestions and travel time. When you type an address, or open an event with an address, it is looked up with Entur or Transitous, and the route is worked out by FOSSGIS. This can be turned off under **Parents → Time to leave**. [See what is sent](docs/en/SECURITY.md#what-is-fetched-from-the-internet)
- **Off until you turn it on:** all new notifications, the location of the phone, and photos of chores.
- **Not changed for you:** who has to log in, the guard on the screens, and the look. Only new setups get the board open without a login on the home network, and the guard off from the start. [About security](docs/en/SECURITY.md#the-family-board)
- If you download a version older than 0.8.0 again, Marketplace may not find the file. If so, get it from [the releases page](https://github.com/chrisdrag87/familie-oppdrag/releases).
- The notifications are tested on a real iPhone. On Android they are made according to the Home Assistant app's documentation, but not tested on a real phone yet. Please tell us how it goes.

## 0.7.0

- **New design for the children's pages and the parents' page**, with the same [four looks](docs/en/LOOKS.md#the-childrens-pages-and-the-parents-page) as the board. Children can choose their own.
- **The child's page:** what can be done now is at the top, and what is waiting or done is gathered below. Animals, drawings for chores and screens, and a big countdown while screen time is running. On a phone, the tabs are at the bottom.
- **The parents' page:** what is waiting comes first, bonus time takes one tap, and the chores are a tidy list.
- **Danish** on every page, notification and setting, with a Danish [front page](README.da.md), [installation guide](docs/da/INSTALL.md) and [demo](https://chrisdrag87.github.io/familie-oppdrag/?lang=da).
- **Danish public holidays** are built in, so nursery and school disappear by themselves on those days.
- **The shopping list** knows common Danish items and puts them in the right section.
- Amounts in kroner are shorter on the child's page: "15 / 20 kr".
- The texts on the board say Marketplace instead of HACS.
- **Upgrading:** the language stays as it was. If you do not use the board, the children's pages and the parents' page also look as before, until you choose a look under **Parents → Look**.

## 0.6.0

- **Family board.** One page for the whole family, with tabs for today, calendar, dinner, shopping list, chores and parents. Four looks. [Get started](docs/en/BOARD.md).
- **Calendar:** Google, iCloud, local or subscription. Type the event as a sentence, and add an address and a description.
- **Dinner and shopping list** that work together, sorted by section.
- **Bus and bins:** the next departure with when you need to leave, and collection days with a reminder the evening before.
- **Nursery, school and after-school club** for each child. School holidays where they are available, also for the next school year. School disappears on days off and public holidays.
- **Get started** on the board shows the steps one by one. Calendars are chosen there too.
- **Nothing is shown twice**, even if school and holidays are already in Google or iCloud.
- **The board in your phone's calendar:** subscribe to school hours, days off, dinners and collection days.
- **Messages** to the board and to phones, with replies straight from the notification. New action: `familie_oppdrag.send_message`.
- **Photos** when nobody is using the board, and a dark screen at night.
- **Works in an ordinary browser** on old tablets, at the address `/family`. Can be opened without a login at home if you choose so.
- **English** on all pages, notifications and settings, with currency and clock from Home Assistant. More languages can be added with one file.
- **[Demo in the browser](https://chrisdrag87.github.io/familie-oppdrag/)**, so anyone can try it without installing.
- Guides in English and Norwegian, with separate pages for the board, calendars and tablets.
- **Upgrading:** the board is off until you turn it on, and the language stays Norwegian until you change it. Everything else is as before.

## Older versions

- **0.5.0:** several children, optional screen time, and auto-stop for Nintendo Switch, PlayStation, Xbox, Apple TV, TV and others. Requires Home Assistant 2026.8.
- **0.4.1:** the child's API requires a login from outside.
- **0.4.0:** the rules are changed in the settings.

The full history is in the [Norwegian version](CHANGELOG.nb.md).

# Changes

**English** · [Norsk](CHANGELOG.nb.md)

## 0.8.8

Two new things: Controls can show your own Home Assistant dashboard, and the dinners can come from Mealie. Both are off until you turn them on. Thank you, Philippe, for asking for Mealie!

### New: your own dashboard in Controls

- **Choose it** under **Parents → Controls → What should Controls show?** and pick one of your Home Assistant dashboards. The Home centre is not changed. [How it works](docs/en/OWN-DASHBOARD.md)
- **The chooser** has new drawings in all five looks, with the name of your dashboard.
- **Screens connected with a code** sign in to Home Assistant once. Use a separate user without administrator rights.
- **The board's PIN does not apply inside your dashboard.** Anyone using the screen can do what the signed-in user can do, including unlocking doors.
- **Old tablets:** if the browser is too old for Home Assistant, the board says so at once and offers the standard Controls or **Try anyway**. Otherwise it says so after 30 seconds. Your own dashboard does not work on an iPad with iOS 12.
- **In the Home Assistant app** the dashboard opens in the app.
- You can hide the Home Assistant menu on a screen.
- If the dashboard is deleted, the standard Controls are shown and Parents is told.

### New: dinners from Mealie

- The dinner tab, the front page and the recipe window show the plan from [Mealie](https://mealie.io/), with picture, portions, ingredients and steps. The items can be put on the shopping list.
- The board only reads, and never changes the plan in Mealie. Dinners from there are changed in Mealie. Who is cooking and when to eat are set on the board.
- **Days without dinner in Mealie you choose yourselves**, with **Get a recipe** and **Our dishes** as before. If the day later gets a dinner in Mealie, that one is shown, and the window tells you what you had chosen. Your choice is not deleted.
- If Mealie does not answer, the last fetched plan is shown with a notice, also after a restart.
- Needs Mealie 3.2.0 or newer and the Mealie integration. Only meals of the type dinner are included, and changes can take a couple of minutes. [How it works](docs/en/MEALIE.md)
- If you turn Mealie off, only your own dinners are used. Nothing is deleted.

### Fixed

- **Family photos** show up faster: Home Assistant now resizes each photo only once. The photo note on The fridge shows the drawing or the previous photo until the next one is ready, and the photo changes every five minutes.
- **Old iPads (iOS 12):** the photo note on The fridge could stay blank, and so could the color fields in the chooser in The colours. A photo taken with the camera could also get lost, because the page was redrawn or Parents locked itself in the meantime. Both are fixed. The photo note and photos from the camera are confirmed on a real iPad.
- **Photos, plans and photos of tasks:** the board waits while you choose or send, for at most five minutes at a time, and tells you when something goes wrong.
- **Dinner drawings:** chicken, sausages, burgers, steak and ribs got the drawing of meatballs. Only meatballs and the like do now; the rest get the neutral cover.
- **Change dinner:** the line "You need this" with "Add all to the list" ended up in the top left corner, behind the window.
- **Old files after an update:** a bookmark or home screen shortcut with an old version number in the address kept loading old files, when you had chosen another look than The house.
- **Dinner on phones:** a long dish name ran into the name of the person cooking.
- **The menu:** the number next to Shopping list dropped to a line of its own on screens around 1180 points wide.
- **The chooser:** the children's heads in Colours stay on one row, "now" in The line has room above it, and "Home centre" no longer hides behind the phone on very narrow screens.
- **The weather on The fridge:** with no rain or snow on the way, the temperature stood alone on the note. Now the weather is written below it, for example "Cloudy". On phones the note is as tall as the date, and no wider than its content. On the narrowest phones "Weekly plans" no longer covers the clock.
- **The fridge:** the chooser no longer leaves a large empty sheet on big screens.
- **The recipe on narrow phones:** the button for more portions ended up outside the screen at 320 points.

### When you update

- Restart Home Assistant, and reload the page on your phones and tablets.
- Nothing changes unless you turn on one of the new things.

### Tried, and not tried

Dinners and recipes from Mealie and the standard Controls have been tried on a real iPad with iOS 12.

**Not tried yet:** your own dashboard on a newer iPad or in the Home Assistant app. Please tell us how it goes.

## 0.8.7

The adults get tasks from the house and a history, after school can be chosen for each day, and taps on an iPad land where they should. The three new features and two of the fixes were made by [Erik Barsøe (hillmar)](https://github.com/hillmar). Thank you!

### New

- **The house keeps an eye out can give tasks to the adults.** Choose **The adults** instead of **The children** when you add the washing machine, for example. The task appears on the cards of the adults you choose, and whoever ticks it off first takes it.
- **A history for the adults.** The button at the bottom of each adult's page shows what has been done, day by day, including what came from the house. Everyone who uses the board can see it. If you don't want it, turn off **Show a history of what has been done** under **Parents → Chores → Tasks for the adults**.
- **After school for each school day.** If your child only goes on some days, tap **After school** off on the others.

### Fixed

- **iPad:** quick taps, for example when entering the PIN, could move the page, and then taps landed in the wrong place. Now the page stays put.
- **The week plan** can also be closed by tapping the grey area around it.
- **Windows** no longer jump to the top when you tap a switch far down.
- **Switches** keep their shape when the name is long.
- **The weather window:** the advice at the top was squeezed into a small round spot. The bug came with 0.8.5.

### When you update

- Restart Home Assistant, and reload the page on your phone and tablet.
- No settings have changed. The history is on from the start, and begins counting after the update. It is stored in `config/familie_oppdrag/historikk-voksne.jsonl`.
- The event `familie_oppdrag_huset` has a new field, `adults`. Your own automations work as before.
- If you come from 0.8.4 or older, first read about [the sign-in that came with 0.8.5](docs/en/INSTALL.md#from-084-or-older-to-085).

## 0.8.6

Collection days can come from your own sensors, and Parents stays in place on every phone. The sensors were requested by a family in a place without a lookup.

> **Upgrading from 0.8.4 or older?** First read about [the login that came in 0.8.5](docs/en/INSTALL.md#from-084-or-older-to-085). Tablets that are not logged in show a code the first time.

### Collection days from sensors

- **Choose the sensors** under **Settings → Devices & services → Familie-oppdrag → the gear → Family board → Waste collection sensors**, one for each type of waste.
- **The board understands** a date (`2027-01-06`), a date with a time (`2027-01-06 00:00:00`), the format `06.01.2027`, and how many days are left.
- **The name of the sensor** is shown on the board, and decides the colour of the bin. Call it for example "General waste".
- **When the sensor changes,** the board follows at once. The notification the evening before works as for other collection days.
- **If the board can't read the date,** you see which sensor it is under **Parents**.
- You can still use a calendar and days you add yourself, also together with sensors.

**Why:** the lookup only covers some places. Many have already made their own sensors, and shouldn't have to enter the days again. [How it works](docs/en/BOARD.md#collection-days)

### Nintendo Switch

- **A notification in Home Assistant** if Nintendo doesn't answer when you remove Familie-oppdrag. The console may then still be locked, and the notification says which one and what to do.

**Why:** it used to be written only in the log, where few people look. Thanks to Franck Nijhof for the suggestion. [More about Switch](docs/en/CONSOLES.md#nintendo-switch)

### Better on phones

- **Parents can no longer be dragged sideways** on the narrowest phones. The buttons move to the next line when there is little room.
- **The names of the looks** fit on their cards.

**When you upgrade:** take a [backup](docs/en/BACKUP.md), restart Home Assistant, and reload the page on your phone and tablet. No settings have changed.

**Tested:** collection days and the notification in a real Home Assistant, with made-up sensors and a simulated Switch. Every page under Parents has been measured in five looks at four phone widths, in Norwegian, Danish and English.
**Not tested yet:** with every kind of waste sensor, and on a real Switch. [Please tell us how it goes](https://github.com/chrisdrag87/familie-oppdrag/issues).

## 0.8.5

The adults can have tasks of their own, and Controls shows the washing machine. Both were requested by a family using the board. The biggest change is still that **everything now needs a login, also at home**. Please take a minute to read about that one.

### Read this before you upgrade

| If you use … | After the upgrade |
|---|---|
| The Home Assistant app, or a browser that is logged in | Everything is as before |
| A tablet or TV that is **not** logged in | The screen shows a code. Connect it once, see below |
| The child's page on a tablet of its own (`barn.html`) | The same: a code, once |
| The child's page through your own web server | **Stops working** until you have copied the files again and changed the nginx rule. [How to do it](docs/en/INSTALL.md#through-your-own-web-server) |
| Nintendo Switch with auto-stop | Works as before. Read about the limit under **Nintendo Switch** |

**How to upgrade:**

1. Take a [backup](docs/en/BACKUP.md).
2. Upgrade in Marketplace, and restart Home Assistant.
3. Reload the page on your phone and tablet.
4. Does a tablet show a code? Open Home Assistant on your phone or computer as an administrator, and go to **Settings → Devices & services → Familie-oppdrag → the gear → Connect a screen**. Enter the code and a name, and the page opens. It takes half a minute. [With a picture](docs/en/TABLET.md#connect-the-screen)

Chores, money, minutes, events, settings and the PIN are kept.

### Safer: what has changed, and why

We have applied for a place in the Marketplace catalog. There, others read the code before it is let in. Thanks to Franck Nijhof, who reviewed it thoroughly and found this:

**A login everywhere**

- **Before:** the child's page was always open on your home network. In new setups, so was the board, unless you removed the tick. That made old tablets easy. But it meant that a guest on the network could read the calendar, start screen time, and control the house if Controls was on. Everything under **Parents** needed the PIN, also then.
- **Now:** nothing is shown or changed without a login. The setting **Open without login at home** is gone.
- **Old tablets get a key of their own.** They often can't show the Home Assistant login. So they show a code instead, which only an administrator can enter. The code is valid for ten minutes and works once.
- **You see the screens under Parents → Screens,** and can remove them there. A screen you remove is shut out at once.
- **A screen connected from the child's page** only gets the child's page. It sees neither the calendar nor Controls.

**Nintendo Switch**

- **Before:** the limit you had set in Nintendo's app was overwritten. If you removed the screen or the integration, the console could stay locked.
- **Now:** the limit is saved before we change anything, and put back when the screen or the integration is removed. If Nintendo doesn't answer right away, we try again.
- **If the used time is missing, nothing is changed.** It used to count as zero, and the console could lock too early.
- **Did you have the Switch in an older version?** Then we don't know what the limit was. If you remove the screen, it is set to no limit. Set the one you want in Nintendo's app.

**The time zone**

- **Before:** the day, the week and the weekend always followed Norwegian time. For a family in New York, a new day began at 6 pm.
- **Now:** they follow the time zone in Home Assistant. For families in Norway, Sweden and Denmark, nothing changes.

**PIN**

- Five wrong tries still give a ten minute pause. Each try is now counted before the code is checked, so sending many at once doesn't help.

### Tasks for the adults

![The cards for the adults, and the tasks of one of them](docs/img/tavla-voksne.png)

- **Cards for the adults** under **Chores**, next to the children. A task is ticked off with one tap, and one more undoes it. There is no money, screen time or approval.
- **One day or every week.** What was not done stays until it is done, or until the next time it is due.
- **Whoever has time.** The task is shown to all the adults until one of them takes it.
- **Off until you turn it on:** **Parents → Chores → Tasks for the adults**. You also choose who should have a card there.

[How it works](docs/en/BOARD.md#tasks-for-the-adults)

### The machines on Controls

- **Washing machine, tumble dryer and dishwasher** are drawn in the room where they stand, in all five looks. You see whether they are running, done or not running.
- **Minutes left** are shown when the machine reports them itself. On a smart plug it says "Running".
- **Emptied:** one tap, and "Done" is gone.
- **The children don't need to have the chore.** Choose nobody under **The house keeps an eye out**, and the machine is only shown on Controls.
- Machines you already follow appear by themselves, as long as they have an area in Home Assistant.

[How it works](docs/en/CONTROLS.md#the-machines)

### Better on phones

- "Who are you?" has lower cards when the adults are included, so everyone fits.
- In **The fridge**, the temperature covered part of long room names.

### If you build things yourself

- `/api/familie_oppdrag/barn/` and the addresses of the board no longer answer without a logged-in Home Assistant user. Screens with a key of their own use `/api/familie_oppdrag/skjerm/`.
- [`nginx-barn.conf`](docs/nginx-barn.conf) is new, and the web server needs the file `skjerm.js` as well as the others.
- The key is 256 bits, in a cookie the page itself can't read. Home Assistant only stores a digest of it. [More about security](docs/en/SECURITY.md#screens-that-cant-log-in)

### Tested, and not tested

**Tested:** in a real Home Assistant with test machines and a simulated Switch, in all the looks on phone, tablet and large screen, in Norwegian, Danish and English, and in the Safari engine.
**Not tested yet:** on real phones, tablets and a Switch, and with a machine that reports the minutes left itself. [Please tell us how it looks at your place](https://github.com/chrisdrag87/familie-oppdrag/issues).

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

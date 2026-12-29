# Changes

**English** · [Norsk](CHANGELOG.nb.md)

## 0.8.3

- **The weather forecast in one tap.** Tap the weather on the front page. The board tells you whether to take rain gear, and shows the weather for each event. **Hour by hour** shows temperature and rain, and the days ahead.
- **The calendar as day, week or month.** Switch with the buttons at the top. Each screen remembers its own choice. The day shows everyone side by side, and the month has a dot for each person with something on.
- **Plans for a whole month.** Kindergartens often hand out one plan for the month. You can now add it under **Parents → Plans**, for this month or the next, just like the weekly plan.
- **Control your home.** Turn it on under **Parents → Controls**. The board builds the rooms itself from your areas in Home Assistant: lights, heating, music and doors, drawn in the style of each look. Anything hidden in Home Assistant stays hidden. Unlocking a door or opening a gate needs the PIN.
- **Home centre, a dashboard for the adults.** Clock, weather, energy, music, doors and every room on one screen. Set it up under **Parents → Home centre**. The board first checks that things are in the right area, then asks whether to fill it in for you or let you choose everything. If it fills it in, you can see what was left out, and why. You can change everything later. You can require the PIN to open it, turn it off on single screens, and include cameras. Camera pictures are only shown on screens that are signed in to Home Assistant.
- **Collection days from RIR.** If you live in Molde, Hustadvika, Aukra, Gjemnes or Rauma in Norway, you can now look up your address under **Parents → Bus, post and bins**. Thanks to @knutiv4r for the idea and the thorough write-up ([#1](https://github.com/chrisdrag87/familie-oppdrag/issues/1)).
- **The chooser.** “Switch” at the bottom right goes between Family, Controls and Home centre. When nobody is using the screen, it returns to the chooser by itself and suggests the best match.
- **A calmer Parents tab.** It opens with an overview in three groups, and shows briefly what is set up. **Get started** takes one step at a time, and four steps are enough. Inside each section the most important part is open, and the rest is folded away until you need it.
- **Ready for tomorrow?** From 18:00 the front page shows what is still missing for the next day: a driver, dinner, things for the bag and the bins. One tap opens the list, where you can sort it all out in one place.
- The “You need to leave” countdown no longer covers the buttons in the chooser.
- If no phones are chosen for notifications, the board now shows the full path to the setting in Home Assistant.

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

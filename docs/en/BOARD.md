# Family board

![The family board](../img/en/tavla.png)

**English** · [Norsk](../TAVLA.md)

**On this page:** [Get started](#get-started) · [The tabs](#the-tabs) · [Recipes](#recipes) · [The weather](#the-weather) · [Ready for tomorrow?](#ready-for-tomorrow) · [What the parents control](#what-the-parents-control) · [Children with two homes](#children-with-two-homes) · [Who is driving, and when do you leave?](#who-is-driving-and-when-do-you-leave) · [The house keeps an eye out](#the-house-keeps-an-eye-out) · [When something does not work](#when-something-does-not-work)

## Get started

It takes about ten minutes, and everything is done on the board.

1. Open **Family** in the Home Assistant sidebar. If it is not there, turn on the board under **Settings → Devices & services → Familie-oppdrag → the gear → Family board**.
2. Press **Parents** at the bottom right, and choose a PIN.
3. Follow **Get started**. It takes one step at a time, and there are only four:

![Get started on the board](../img/en/tavla-start.png)

| Step | What you do |
|---|---|
| Who lives here? | Add the adults. The children are already there |
| Nursery or school? | Tap each child, and set the place and the hours |
| Which calendar do you use? | Google, iCloud, or a new one on the board with one tap. [Which one suits us?](CALENDARS.md) |
| Choose a look | Choose between five |

You can skip steps, or go straight to the overview. Add holidays, bins, buses, photos and the rest whenever you like. The overview says **Not set up** on anything that is left.

Finally, put the board on a [tablet or on the wall](TABLET.md).

### What happens by itself

- **Days off** remove school from the calendar: during a holiday or on a training day, school is not shown.
- **Public holidays** do the same. In Norway and Denmark they are built in. In countries covered by the OpenHolidays API, they come along when you get the school holidays.
- **Nothing is shown twice.** If school or holidays are already in Google or iCloud, the board shows them only once. The order you add things in does not matter.
- **The next school year** is fetched when it is published. The parents are told, and decide whether to add it.

## The tabs

| Tab | What you do there |
|---|---|
| **Today** | See the day. Press **Tomorrow** for the next one. Tap dinner to choose a dish, and the bus for all departures |
| **Calendar** | See [the day, the week or the month](#day-week-or-month), and add events |
| **Dinner** | Choose dinners for the days ahead. Each dish remembers its items, and can have a [recipe](#recipes) |
| **Shopping list** | Type "2 l milk, bread, eggs". Items are sorted by section. **Empty the list** removes everything, and needs the parents' PIN |
| **Chores** | The kids open their own page |
| **Parents** | Everything that needs an adult |
| **Switch** | Goes to [the chooser](CONTROLS.md#the-chooser). Shown when [Controls](CONTROLS.md) or [Home centre](HOME-CENTRE.md) is on |

### Day, week or month

![The calendar as a day and as a month](../img/en/tavla-kalender.png)

Switch with the buttons at the top of the calendar. Each screen remembers its own choice, so the tablet can show the week and your phone the day.

- **Day:** everyone side by side, with dinner and a line that shows where you are in the day.
- **Week:** as before, drawn in its own way in each of the five looks.
- **Month:** a dot in the colour of each person who has something on. Tap a day to see the events. Work, school and nursery have no dot, because they are there almost every day and hide what you are looking for.

### Events

![An event with address and description, and the form to edit it](../img/en/tavla-avtale.png)

- Write it as a sentence: "Dentist Alex Friday 2:30 pm". Day, time and person are filled in as you type.
- Add an address and a description at the bottom, for example what to bring.
- Tap an event to see it. **Edit** opens all the choices. On a phone you can open the address in maps.
- For a holiday: press **All day**, and choose the last day.
- Not every calendar can be changed from the board. [See which](CALENDARS.md).

### Dinner at another time

Don't you eat at the same time every day? Tap the dinner, and then **Change the time**. If you haven't chosen a dish yet, the times are in the same window as the dish.

- Choose one of the times, or type your own. Each time shows who is busy, or "Everyone can". The timeline below shows everybody's events, and the yellow field is the dinner.
- Turn on **Same time every Wednesday** (or the day in question) when it is like that every week, for example because of training.
- The time belongs to the day. If you change the dish, it stays. Choose **Usual time** to go back.

You set the usual time under **the gear → Family board**.

### A notification to the person who cooks

The board knows when you eat and how long the dish takes. That is why it can tell when cooking has to start. It is shown on the dinner, for example "Start at 16:25".

If you want a notification on the phone too, turn on **Parents → Remember and messages → Notification when it is time to start**. It is off by default.

- The notification goes to the person chosen to cook, 10 minutes before. You can choose another time. The button **Remind me in 10 min** sends it once more.
- The board finds the phone itself when the person who cooks has their own user in Home Assistant. Otherwise, you choose it under **Parents → Family**, in the box **Phones**. The children's phones can be chosen there too. If it does not know who it is, the notification goes to all the parents.
- The time comes from the recipe. Some websites only give the time you work yourself, and not the time in the oven. If it is wrong, tap the dinner and **Change the time**. The board remembers it for the next time you make the dish.
- If the dish has no time, no notification is sent.

### Special days

Public holidays, Christmas Eve, New Year's Eve, Mother's Day, Father's Day and other special days are in the calendar by themselves. The special days can be turned off under **Parents → Holidays and days off**.

If you plan dinners in Mealie, the board can show them next to your own. See [Dinners from Mealie](MEALIE.md).

### Recipes

![The recipe for a dinner, and one step at a time in large text](../img/en/tavla-oppskrift.png)

1. Tap a day on the **Dinner** tab, and choose **Get the recipe from a website**. You can also paste the link straight into the field for the dish.
2. Paste the link and press **Get**. The day you tapped is already chosen. Press the button, for example **Add for Wednesday**. You can choose more days, or another one. Nothing is added until you press it. This is easiest on a phone, where you can copy the link straight from the page.
3. Tap the dinner to see the recipe.

The recipe is remembered under **Our dishes**. Next time, tap a day and choose it by its photo. You can also collect recipes without choosing a day: press **Get a recipe** at the top, and choose the day whenever you like.

- **Servings:** the amounts and the items for the shopping list are recalculated. If there are amounts in the method itself, they are still for the original number, and a note says so.
- **Add to shopping list:** only what is missing is added. Water, salt and pepper are left out. If you never want an item, remove it from the dish.
- **Changing or removing a dinner?** If its items are on the shopping list, the board asks whether to remove them too. Items that were only for that dish are ticked. Anything you wrote yourself, or that another dinner needs, is not. If two dinners need onions, the number goes down instead. Nothing disappears unless you press the button, and items already in the basket stay.
- **Start cooking:** one step at a time in large text. If a step mentions a time, you can start it as a timer with sound. The screen stays on meanwhile.
- **Works with** most recipe sites, since they include the recipe in the form search engines ask for.
- **The link doesn't work?** Some sites only let ordinary browsers in. Copy the text and paste it instead, with each ingredient on its own line.

The recipe and the photo are stored in your own Home Assistant, for your own use. The link to the page it came from is always shown. The board only fetches pages on the internet, never anything on your home network.

## The weather

![What to wear, and the weather hour by hour](../img/en/tavla-vaer.png)

Tap the weather on the front page. At the top it says whether to bring rain gear, and when the rain starts and stops.

- **When you go out** shows the weather for each event, with a suggestion for what to wear. The children get rain gear, and the adults an umbrella.
- **Hour by hour** shows temperature and rain through the day, and the days ahead.

The weather comes from the weather service you have in Home Assistant. Some services only give days and not hours, and then the board shows what there is. You choose which one to use under **the gear → Family board**.

## Ready for tomorrow?

![The line on the front page, and the list where you sort everything out](../img/en/tavla-morgen.png)

From 18:00 there is a line at the top of the reminders with what is missing for the next day. Tap it, and sort everything out in one place:

| What is missing | How to sort it out | When it is included |
|---|---|---|
| **A driver** | Tap the person who is driving | The event needs a driver, and nobody has said yes |
| **Dinner** | Tap **Choose dinner** | You use the dinner plan |
| **Things for the bag** | Tick them off as you go | There is something to [remember](#what-the-parents-control) for the next day |
| **Bins out** | Tick when the bins are out | Something is collected the next day |

When everything is done, it says **All set for tomorrow**. If space is tight, the things for the bag are only shown inside the list, so the front page still fits without scrolling. **Add reminder** adds a new thing.

## What the parents control

![The Parents tab: approval, reminders, bus and bins, and school](../img/en/tavla-foreldre.png)

The tab opens with an overview in three groups: **Every day**, **The family and your days** and **The screen and the house**. Below each name you see briefly what is set up. Inside a section the most important part is open, and the rest is folded away. Tap a line to open it. **Start the guide again** is at the bottom of the overview.

| Under | What |
|---|---|
| **Approve** | Chores, books and savings that are waiting. Extra time and pocket money |
| **Chores** | Create and edit chores for each child |
| **Calendars** | Choose calendars, and get the board in your phone's calendar |
| **Holidays** | Get school holidays, fill in the nursery's days, add other days off, and make countdowns. Holidays count down automatically, but you can remove them one by one, or turn it off |
| **Plans** | [The weekly or monthly plan](#weekly-plans) from school or kindergarten, as a PDF or a picture |
| **Reminders** | Things to bring, once or every week, and messages to the family |
| **Bus, post and bins** | Stops, the days post is delivered, and collection days |
| **Time to leave** | Who is driving, and the countdown when you need to leave |
| **Family** | Who lives here, nursery or school, and school hours |
| **Photos** | Photos when nobody is using the board, and a dark screen at night |
| **Look** | [The house, The fridge, The colours, The day or The line](LOOKS.md) |
| **Controls** | [Lights, heating, music and doors](CONTROLS.md) in the house, built from your areas in Home Assistant |
| **Home centre** | [The dashboard for the adults](HOME-CENTRE.md): what it shows, and who gets in |

### Nursery and school

Each child has their own place: nursery, primary, lower secondary or upper secondary school. The hours are set for each weekday, and after-school club is shown after school. If your child only goes on some days, tap **After school** off on the others. On days off, school disappears from the calendar by itself.

Holidays are under **Holidays → School and nursery**:

- **Nursery:** nurseries have no shared calendar. Fill in the training days and the holiday you got from the nursery, and they are added together.
- **School:** in Norway, and in the countries covered by the OpenHolidays API, you can get the school holidays for your area. If your country is not covered, this choice is hidden, and you add the days with **Add day off**.

The board remembers where the dates came from, and looks for new ones once a week. Always check them against the school.

### Weekly plans

![Alex's weekly plan in a large view on the board, and the page where the adults add it](../img/en/tavla-ukeplan.png)

If you get a weekly plan from school or a monthly plan from kindergarten, as a PDF or on paper, the children can have it on the board.

1. Open the board on your phone, and go to **Parents → Plans**.
2. Press **Add** next to the child, and choose whether the plan is for this week, next week, this month, next month or every week. **Every week** suits a timetable.
3. Press **Choose a PDF or picture**. You can also take a picture of a plan on paper. There is room for eight pages.
4. Press **Save**.

The front page then gets a **Weekly plan** or **Monthly plan** button. It is also in the calendar and on the child's page under **Chores**. Press **+** and **−** to make the plan larger and smaller. From Friday afternoon, next week's plan is opened if you have added it.

The plan goes away by itself when the week or month is over. The PDF is turned into pictures on your phone, so older tablets can show it too. It is only stored in your own Home Assistant. Everyone who uses a screen with the board can see it, just like the calendar.

### Bus, tram, train and ferry

Search for the stop, choose the lines you care about, and enter how long it takes you to walk there. The board then shows when you need to leave. The times come from Entur in Norway, and from [Transitous](https://transitous.org/) in other countries. Coverage varies, so try your own stop.

### Children with two homes

![Every two weeks, switching via school, and the day of the switch in the calendar](../img/en/tavla-to-hjem.png)

Open **Parents → Family → When the children are here**, and tap the child.

- **Every two weeks:** choose even or odd weeks, and which day you switch. If you switch on Friday, Saturday or Sunday, the child comes before the week begins.
- **Every other weekend:** choose the day the child comes and leaves, and whether the child is also here on a fixed day every week.
- **Time of day:** choose **Via school** when the child goes to school from one home and comes to the other afterwards. Otherwise, choose a time.
- **Exceptions:** add holidays and other days that do not follow the plan. They go first.

The dates below show when the child is here, so you can check that it is right. Some years have 53 weeks, and then there are two odd weeks in a row. The board tells you when that is coming up.

When the child is not here, the board says for example **Comes Sunday**. School, regular reminders and the countdown for regular activities are not shown. The chores in the house go to the other children. Events in the calendar stay, and an end-of-term event or a performance can have a countdown and a driver as usual. The handover days are in the calendar, and count as days the child is here.

### The post

Enter your postcode under **Parents → Bus, post and bins**. A small envelope is shown in the calendar on the days post is delivered, and **The post arrives today** on the board that day. Tap it when the post is in.

- **Norway, Sweden and Finland:** the days come from Posten, PostNord and Posti, twice a day. Only the postcode is sent.
- **Other countries:** choose the weekdays yourself. If the days are different every other week, you can choose that. It is not shown on public holidays.
- **Let the children get it:** add **When the post needs fetching** under **The house keeps an eye out**. The chore appears at 3 pm on the days post is delivered.

### Who is driving, and when do you leave?

![Choosing a driver, and the countdown when it is time to leave](../img/en/tavla-ut-dora.png)

Choose a driver for your events, get a countdown when you need to leave, and see how long the trip takes by car, bus, bike or on foot. If you want, you get a notification on the phone, worked out from where you are.

**[How to get there on time](TRIPS.md)**

### The house keeps an eye out

![The chore appears on the board and on the child's page when the washing machine is done](../img/en/tavla-huset.png)

The dishwasher is done, and "Empty the dishwasher" appears on the children's pages by itself. Whoever reports it first gets the chore, and it goes away for the others. If it was not done properly, send it back, and it is ready again.

Go to **Parents → Chores → The house keeps an eye out**, press **Add**, and choose:

- **Dishwasher, washing machine or tumble dryer:** choose the machine if it is in Home Assistant, or the smart plug it is connected to. With a smart plug, the board looks at the power and waits until the machine has been quiet for a while. If somebody starts the machine again, it counts as emptied.
- **When the bins go out:** appears at 16:00 the day before collection, and goes away at 12:00 on the day. The collection days must be set up.
- **Something else:** a sensor that turns on, for example when the litter box is full. The chore goes away when the sensor turns off.

**Do you want to decide yourselves whether it is put out?** Turn on **Ask the parents on their phones first**. It is off by default. When the machine is done, you get a notification with two buttons, on iPhone and Android:

- **Put it out:** the children get the chore right away.
- **Not now:** nothing is put out this time.

Whoever answers first decides, and the notification goes away for the other one. If nobody answers, the children do not see the chore. You can also put it out from the board. The phones are chosen under **the gear → Adults, access and notifications**, and need the Home Assistant app.

**No sensor or smart plug:** choose **No sensor, we'll say so ourselves**. When somebody sees that the machine is done, they press **+** by the remember list, choose **Chores**, and tap the machine. The chore is ready right away. Tap again to take it away. No PIN is needed, since an adult approves the children's chores afterwards anyway. The buttons are also at the top of the first tab under **Parents**, and they work if you have a sensor too.

**Do the adults do it?** Choose **The adults** instead of **The children** under **Who can do it?**. The task then appears on [the cards of the adults you choose](#tasks-for-the-adults), and the children don't get it. Whoever ticks it off first takes it, and it goes away for the others. Tap again the same day to undo. If you switch from the children to the adults, the children's chores are tidied up as when you stop keeping an eye out.

From a button, an NFC tag or an automation, use the action `familie_oppdrag.chore_ready`:

```yaml
action: familie_oppdrag.chore_ready
data:
  name: The dishwasher
```

**Good to know:**

- If the child already has the chore, it is used, with the same reward. Otherwise a new one is made. You change the reward on the chore in the child's list.
- If you have two machines of the same kind, tap the one you added, and then **Do you have another one?**.
- Stopping deletes chores that were made here. Chores you already had become ordinary chores again.

Tap one of them and then **Try it** to see what it looks like. If it isn't needed after all, press **Not now**.

For your own automations, the event `familie_oppdrag_huset` is sent with `name`, `kind`, `entity_id` and `tasks`. For the adults, `tasks` is empty, and `adults` has `name` and `task` for each of them. You can use it to have a speaker announce it, for example.

### Tasks for the adults

![The cards for mum and dad, and the tasks of one of them](../img/tavla-voksne.png)

The adults can have tasks of their own on the board, without money, screen time or approval. It is off until you turn it on under **Parents → Chores → Tasks for the adults**. You also choose who should have a card there.

1. Press **Chores** at the bottom, and choose the adult.
2. Press **New task**. Write what needs doing, and choose who and when.
3. Tap the task when it is done. Tap again to undo.

- **Every week:** choose one or more days. If it wasn't done, it stays until the next time.
- **Whoever has time:** the task is shown to all the adults until one of them ticks it off.
- **Edit or delete:** press **New task**, then **See all**.
- **History:** the button at the bottom shows what the adults have done, day by day. It stays when a task is changed or deleted. If an adult is deleted, it is shown without a name. Tasks from **The house keeps an eye out** are included. If you don't want it, turn off **Show a history of what has been done** in the same place as the cards. Nothing more is written then, but what is already there stays in the file.
- No PIN is needed, just like the list of things to remember.

### A photo of the chore

If you want to see how it turned out, you can ask for a photo. It is off by default, and is turned on for one chore at a time: **Parents → Chores**, choose the chore, and turn on **Ask for a photo when it's done**.

- The child can take the photo on the board, so no phone is needed. They can also send without one.
- You get the photo in the notification and on the parents' page, and approve from there.
- The photo is only stored in your own Home Assistant. It is deleted when you have answered, or at the latest when somebody sends a new photo after a week.

### Collection days

- **Most places:** install [Waste Collection Schedule](https://github.com/mampfes/hacs_waste_collection_schedule) from the Marketplace, and add your address there. The days show up on the board by themselves.
- **If you have sensors with the collection days:** choose them under **Settings → Devices & services → Familie-oppdrag → the gear → Family board → Waste collection sensors**, one for each type of waste. The sensor must show a date (`2027-01-06`, `2027-01-06 00:00:00` or `06.01.2027`) or how many days are left. The name of the sensor is shown on the board, so call it for example "General waste".
- **Trondheim, Molde, Hustadvika, Aukra, Gjemnes and Rauma in Norway:** search for the address on the board.
- **If your place is not covered:** add the days yourself, for example every other Tuesday.

Tap a bin to give it the same colour as yours. With the reminder on, the parents are told the evening before.

### Messages

Write a message under **Reminders**, and choose how long it stays. You can also send it to a phone. The person who gets it can reply straight from the notification, and the reply appears on the board.

From an automation, use the action `familie_oppdrag.send_message`:

```yaml
action: familie_oppdrag.send_message
data:
  message: The washing machine is done
  days: 1
```

### Photos

Add photos straight from your phone, or put them in the folder `familietavla` under **Media** in Home Assistant. They are shown when nobody has touched the board for a while.

## Who is home?

Choose a person from Home Assistant on each family member. If they are out, the board shows the place if they are in a zone you have made, otherwise only "Out". Without a chosen person, nothing is shown.

## When something does not work

- **The page looks old after an update:** restart Home Assistant, and reload the page. On a computer, press Ctrl and F5.
- **The calendar is empty, or does not accept events:** see [Calendars](CALENDARS.md).
- **The board does not open on the tablet:** see [Tablets and wall screens](TABLET.md).
- **The notification does not come:** check that the phone is chosen under **Parents → Family → Phones**, and that the Home Assistant app is allowed to send notifications.
- **The travel time is missing:** choose the address from the suggestions, and check that your home location is right in Home Assistant under **Settings → System → General**. The board does not guess when the place is not on the map, for example "At Ella's".

If that does not help, you can [report it](https://github.com/chrisdrag87/familie-oppdrag/issues/new/choose). Attach diagnostics: **Settings → Devices & services → Familie-oppdrag**, press the three dots, and download. Our part has only counts and choices, never names, addresses or events.

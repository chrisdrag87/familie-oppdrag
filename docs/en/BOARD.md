# Family board

![The family board](../img/en/tavla.png)

**English** · [Norsk](../TAVLA.md)

## Get started

It takes about ten minutes, and everything is done on the board.

1. Open **Family** in the Home Assistant sidebar. If it is not there, turn on the board under **Settings → Devices & services → Familie-oppdrag → the gear → Family board**.
2. Press **Parents** at the bottom right, and choose a PIN.
3. Follow **Get started**. It shows what is done, and what is next:

![The Get started page with seven steps](../img/en/tavla-start.png)

| Step | What you do |
|---|---|
| Who lives here? | Add the adults. The children are already there |
| Nursery and school | Tap each child, and set the place and the hours |
| Choose a calendar | Google, iCloud, or a new one on the board with one tap. [Which one suits us?](CALENDARS.md) |
| Holidays and days off | Get the school holidays, or fill in the nursery's days |
| The bins | Get the collection days on the board |
| The bus | Search for your stop |
| Look | Choose between four |

The order is up to you, and you can skip what you don't need. Finally, put the board on a [tablet or on the wall](TABLET.md).

### What happens by itself

- **Days off** remove school from the calendar: during a holiday or on a training day, school is not shown.
- **Public holidays** do the same. In Norway and Denmark they are built in. In countries covered by the OpenHolidays API, they come along when you get the school holidays.
- **Nothing is shown twice.** If school or holidays are already in Google or iCloud, the board shows them only once. The order you add things in does not matter.
- **The next school year** is fetched when it is published. The parents are told, and decide whether to add it.

## The tabs

| Tab | What you do there |
|---|---|
| **Today** | See the day. Press **Tomorrow** for the next one. Tap dinner to choose a dish, and the bus for all departures |
| **Calendar** | See the week and add events |
| **Dinner** | Choose dinners for the days ahead. Each dish remembers its items, and can have a [recipe](#recipes) |
| **Shopping list** | Type "2 l milk, bread, eggs". Items are sorted by section. **Empty the list** removes everything, and needs the parents' PIN |
| **Chores** | The kids open their own page |
| **Parents** | Everything that needs an adult |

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

## What the parents control

![The Parents tab: approval, reminders, bus and bins, and school](../img/en/tavla-foreldre.png)

| Under | What |
|---|---|
| **Get started** | The steps to set up the board. Can be hidden |
| **Approve** | Chores, books and savings that are waiting. Extra time and pocket money |
| **Chores** | Create and edit chores for each child |
| **Calendars** | Choose calendars, and get the board in your phone's calendar |
| **Holidays** | Get school holidays, fill in the nursery's days, add other days off, and make countdowns. Holidays count down automatically, but you can remove them one by one, or turn it off |
| **Reminders** | Things to bring, once or every week, and messages to the family |
| **Bus, post and bins** | Stops, the days post is delivered, and collection days |
| **Time to leave** | Who is driving, and the countdown when you need to leave |
| **Family** | Who lives here, nursery or school, and school hours |
| **Photos** | Photos when nobody is using the board, and a dark screen at night |
| **Look** | [The house, The fridge, The colours, The day or The line](LOOKS.md) |

### Nursery and school

Each child has their own place: nursery, primary, lower secondary or upper secondary school. The hours are set for each weekday, and after-school club is shown after school. On days off, school disappears from the calendar by itself.

Holidays are under **Holidays → School and nursery**:

- **Nursery:** nurseries have no shared calendar. Fill in the training days and the holiday you got from the nursery, and they are added together.
- **School:** in Norway, and in the countries covered by the OpenHolidays API, you can get the school holidays for your area. If your country is not covered, this choice is hidden, and you add the days with **Add day off**.

The board remembers where the dates came from, and looks for new ones once a week. Always check them against the school.

### Bus, tram, train and ferry

Search for the stop, choose the lines you care about, and enter how long it takes you to walk there. The board then shows when you need to leave. The times come from Entur in Norway, and from [Transitous](https://transitous.org/) in other countries. Coverage varies, so try your own stop.

### Children with two homes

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

### Who is driving?

![Choosing a driver, and the countdown when it is time to leave](../img/en/tavla-ut-dora.png)

Tap an event, and choose who is driving. A small car on the event shows the driver. If the car is red with a question mark, nobody has said yes.

- **Every week:** choose the driver, and turn on **The same every time**. You can still pick someone else for a single day.
- **Someone else:** write a name, for example Grandma. Choose **Goes alone** or **Not needed** when nobody has to drive.
- **Get asked:** turn on **Ask who is driving the children** under **Parents → Time to leave**. It applies to events that are only for the children and have an address.
- **The evening before:** the parents get a notification for each trip without a driver, with the button **I'll drive**. They are also told when someone has to be in two places at once.

### When you need to leave

Open **Parents → Time to leave**. Your trips are there, with when to leave, who is driving and what to bring. Tap a trip to change it, or **New trip** to choose school or an event. Everything is set in one place and applies every time. For school, the day's reminders are added by themselves. You can also tap the event on the board, and then **Set up the trip**.

Twenty minutes before, the countdown appears on the board. When ten minutes are left, it fills the wall tablet, with everything to bring. Tap things as you pack them, and **We have left** when you go. Under **How the board tells you** on the same page you can change how early it starts, make a light flash, and have a speaker say it.

### Address and travel time

Start typing in the field **Address or place** on an event, and suggestions appear as you type. You can write the number first or last. If you choose only a street, add the number afterwards.

When the place is chosen, the board works out the travel time by itself. Choose **Car**, **Bus**, **Bike** or **On foot**, and leave **Remind us to leave** on if you want a countdown. Everything can be changed later under **Set up the trip**. The board shows how long it takes from home by car, by bike or on foot, and suggests when to leave, with five extra minutes. The time does not include traffic. If you choose **Bus**, you see which departure to take to arrive five minutes early.

The search goes to Entur in Norway and [Transitous](https://transitous.org/sources) in other countries. Travel time comes from [FOSSGIS](https://routing.openstreetmap.de/about.html), with maps from [OpenStreetMap](https://www.openstreetmap.org/copyright). If something is wrong on the map, you can [fix it there](https://www.openstreetmap.org/fixthemap). They get what you type in the address field, roughly where you live, and the address you are going to, but not what the event is called or who it is for. All of it can be turned off under **Parents → Time to leave**.

### From where the phone is

Are you often somewhere else than home before an event? Choose **When should it be checked?** under **Parents → Time to leave → Work out from where the phone is**, and who it is for. This then happens before an event with an address:

1. Home Assistant asks the phone where it is, for example an hour before.
2. You get a notification with when to leave, and how long the trip takes from there. If you travel by bus, it names the departure.
3. When it is time, the notification comes again. Tap **Directions** to open the map, or **I'm leaving now**.

If you need to pick up the children first, the board includes stopping at home. **Map in the notification** chooses between the phone's own map, Google Maps and Waze. The **Directions** button is also in the regular notification when the event has an address.

The phone needs the Home Assistant app with location turned on, and must be chosen under **Family → Phones**. If it does not answer, the last place the app reported is used. If there is no place at all, you get the regular notification. Tell the people it is for before you turn it on.

### Notification on the phone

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

**No sensor or smart plug:** choose **No sensor, we'll say so ourselves**. When somebody sees that the machine is done, they press **+** by the remember list, choose **Chores**, and tap the machine. The children have the chore right away. Tap again to take it away. No PIN is needed, since an adult approves the chore afterwards anyway. The buttons are also at the top of the first tab under **Parents**, and they work if you have a sensor too.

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

For your own automations, the event `familie_oppdrag_huset` is sent with `name`, `kind`, `entity_id` and `tasks`. You can use it to have a speaker announce it, for example.

### A photo of the chore

If you want to see how it turned out, you can ask for a photo. It is off by default, and is turned on for one chore at a time: **Parents → Chores**, choose the chore, and turn on **Ask for a photo when it's done**.

- The child can take the photo on the board, so no phone is needed. They can also send without one.
- You get the photo in the notification and on the parents' page, and approve from there.
- The photo is only stored in your own Home Assistant. It is deleted when you have answered, or at the latest when somebody sends a new photo after a week.

### Collection days

- **Most places:** install [Waste Collection Schedule](https://github.com/mampfes/hacs_waste_collection_schedule) from the Marketplace, and add your address there. The days show up on the board by themselves.
- **Trondheim in Norway:** search for the address on the board.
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

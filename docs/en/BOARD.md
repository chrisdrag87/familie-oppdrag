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
| **Dinner** | Choose dinners for the days ahead. Each dish remembers its items |
| **Shopping list** | Type "2 l milk, bread, eggs". Items are sorted by section |
| **Chores** | The kids open their own page |
| **Parents** | Everything that needs an adult |

### Events

![An event with address and description, and the form to edit it](../img/en/tavla-avtale.png)

- Write it as a sentence: "Dentist Alex Friday 2:30 pm". Day, time and person are filled in as you type.
- Add an address and a description at the bottom, for example what to bring.
- Tap an event to see it. **Edit** opens all the choices. On a phone you can open the address in maps.
- For a holiday: press **All day**, and choose the last day.
- Not every calendar can be changed from the board. [See which](CALENDARS.md).

## What the parents control

![The Parents tab: approval, reminders, bus and bins, and school](../img/en/tavla-foreldre.png)

| Under | What |
|---|---|
| **Get started** | The steps to set up the board. Can be hidden |
| **Approve** | Chores, books and savings that are waiting. Extra time and pocket money |
| **Chores** | Create and edit chores for each child |
| **Calendars** | Choose calendars, and get the board in your phone's calendar |
| **Holidays** | Get school holidays, fill in the nursery's days, add other days off, and make countdowns |
| **Reminders** | Things to bring, once or every week, and messages to the family |
| **Bus and bins** | Stops and collection days |
| **Family** | Who lives here, nursery or school, and school hours |
| **Photos** | Photos when nobody is using the board, and a dark screen at night |
| **Look** | [The house, The colours, The day or The line](LOOKS.md) |

### Nursery and school

Each child has their own place: nursery, primary, lower secondary or upper secondary school. The hours are set for each weekday, and after-school club is shown after school. On days off, school disappears from the calendar by itself.

Holidays are under **Holidays → School and nursery**:

- **Nursery:** nurseries have no shared calendar. Fill in the training days and the holiday you got from the nursery, and they are added together.
- **School:** in Norway, and in the countries covered by the OpenHolidays API, you can get the school holidays for your area. If your country is not covered, this choice is hidden, and you add the days with **Add day off**.

The board remembers where the dates came from, and looks for new ones once a week. Always check them against the school.

### Bus, tram, train and ferry

Search for the stop, choose the lines you care about, and enter how long it takes you to walk there. The board then shows when you need to leave. The times come from Entur in Norway, and from [Transitous](https://transitous.org/) in other countries. Coverage varies, so try your own stop.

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

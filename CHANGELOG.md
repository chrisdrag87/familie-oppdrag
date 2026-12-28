# Changes

**English** · [Norsk](CHANGELOG.nb.md)

## 0.8.0

- **Who is driving?** Choose a driver for each event, for one day or every week. A red car with a question mark shows that nobody has said yes. The evening before, the parents are asked on their phones, with the button **I'll drive**. They are also told when someone has to be in two places at once. [How it works](docs/en/BOARD.md#who-is-driving).
- **Time to leave.** The board counts down when you need to go, and shows what to bring. It works for school too, and mentions rain or snow. A light can flash, and a speaker can say it. There is an event for your own automations. [How it works](docs/en/BOARD.md#when-you-need-to-leave).
- **Recipes.** Paste the link to a recipe, and it sits on the dinner. Choose the number of servings, add the items to the shopping list (they can go again if you change dinner), and cook one step at a time in large text, with a timer. You can also paste the text. [How it works](docs/en/BOARD.md#recipes).
- **The house keeps an eye out.** The chore appears by itself when the dishwasher, washing machine or tumble dryer is done, when the bins go out, or when another sensor says so. Without a sensor, you put it out yourselves with two taps. Whoever is first gets it. [How it works](docs/en/BOARD.md#the-house-keeps-an-eye-out).
- **A photo of the chore**, if you want one. Off by default, and turned on for one chore at a time. The photo can be taken on the board, comes in the notification, and is deleted when you have answered. [How it works](docs/en/BOARD.md#a-photo-of-the-chore).
- **Easier to get the board up.** It opens without a login on your home network when you set up from scratch. You can untick it, and existing setups are not changed. [About security](docs/en/SECURITY.md#the-family-board).
- **Dinner at another time.** Move dinner for one day, or every week on the same weekday, for example when somebody has training. [How it works](docs/en/BOARD.md#dinner-at-another-time).
- **A notification to the person who cooks.** The board works out when dinner has to be started, and tells you on the phone if you want. [How it works](docs/en/BOARD.md#a-notification-to-the-person-who-cooks).
- **From where the phone is.** Get a notification with when to leave, worked out from where you are, with a button that opens the directions. Off until you turn it on. [How it works](docs/en/BOARD.md#from-where-the-phone-is).
- **Travel time by bus, tram and train.** See which departure to take to make it to the event.
- **Address and travel time.** Get suggestions as you type the address, and see how long the trip takes and when to leave. [How it works](docs/en/BOARD.md#address-and-travel-time).
- **Children with two homes.** Choose every two weeks or every other weekend, and add exceptions. The board shows when the child comes. [How it works](docs/en/BOARD.md#children-with-two-homes).
- **Everyone's own phone.** Choose a phone for each person, and get a notification when you need to leave.
- **The post.** Enter your postcode, and the board shows which days post is delivered. It works in Norway, Sweden and Finland. Elsewhere, you choose the days yourself. [How it works](docs/en/BOARD.md#the-post).
- **A simpler Time to leave.** All trips are in one list, and everything about a trip is set in one place.
- **Empty the list.** The whole shopping list can be emptied with one tap and the parents' PIN.
- **Special days** such as Christmas Eve, New Year's Eve, Mother's Day and Father's Day are in the calendar. Can be turned off.
- **A new look: The fridge.** The day as notes, photos and letter magnets on the fridge door. It works on the children's pages and the parents' page too. [See the looks](docs/en/LOOKS.md).
- **Upgrading:** nothing changes until you tap an event or choose the new look.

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

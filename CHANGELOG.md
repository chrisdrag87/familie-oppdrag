# Changes

**English** · [Norsk](CHANGELOG.nb.md)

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

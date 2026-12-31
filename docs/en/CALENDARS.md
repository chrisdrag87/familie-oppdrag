# Calendars

**English** · [Norsk](../KALENDERE.md)

Everything about calendars is on the board, under **Parents → Calendars**.

![Choosing calendars on the board](../img/en/tavla-kalendere.png)

## Which one suits us?

- **Do you want to change events both on the board and on your phones?** Choose Google. It works on both iPhone and Android.
- **Does everyone have an iPhone?** Then iCloud is easiest. New events go both ways, but changes are made on the phone.
- **Is it enough to have the events on the board?** Press **Only on the board**, and the calendar is ready.

| Calendar | From the board to the phone | From the phone to the board | Updated |
|---|---|---|---|
| [Google](#google-calendar) | Add, change and delete | Everything | Within 15 minutes |
| [iCloud](#icloud) | Add only | Everything | Within 15 minutes |
| Outlook, with [Microsoft Calendar](https://github.com/svrooij/homeassistant-microsoft-calendar) and read-write access | Add, change and delete. We have not tried it ourselves | Everything | Within 15 minutes |
| [Only on the board](#the-calendar-in-home-assistant) | No | No | At once |
| [Subscription (ICS)](#subscriptions) | No | Read-only | Once a day |

It is a good idea to make a separate calendar called "Family", and share it with each other on your phones. Then everyone has the same events.

## The calendar in Home Assistant

Press **Only on the board** under **Parents → Calendars**, and give it a name. It is turned on by itself.

It works without an account and without the internet. You also see it in the Home Assistant app, but not in the calendar app on your phone.

## Google Calendar

Google requires you to make your own key. It takes about fifteen minutes, once. Follow the [Home Assistant guide](https://www.home-assistant.io/integrations/google/), and watch out for this:

- Choose **read and write** when you are asked about access. Otherwise the board can only show events.
- The address Google asks for is `https://my.home-assistant.io/redirect/oauth`.
- **Publish the app** in Google Cloud when you are done. If you don't, you must log in again every seven days.

## iCloud

1. Log in at [account.apple.com](https://account.apple.com), and make an **app-specific password**. Do not use your ordinary password.
2. In Home Assistant: **Add integration → CalDAV**.
3. The address is `https://caldav.icloud.com/`. The user name is your Apple account, and the password is the one you just made.

New events from the board appear on your phone. To change or delete an event, use the Calendar app on the phone.

## Subscriptions

For the football team, the school or others who share an address ending in `.ics`: **Settings → Devices & services → Add integration → Remote Calendar**, and paste the address. Turn it on under **Parents → Calendars**. These can only be read.

## The board in your phone's calendar

School hours, holidays, dinners and collection days are made by the board itself. With a subscription, you get them in your phone's calendar too. They are read-only there.

1. Open **Parents → Calendars** on your phone, and turn on the **subscription**.
2. Choose what to include.
3. **iPhone:** press **Subscribe on iPhone**. If nothing happens, copy the link. Open Calendar, tap **Calendars → Add Calendar → Add Subscription Calendar**, and paste it.
4. **Android and Google:** copy the link, and open [calendar.google.com](https://calendar.google.com) on a computer. Press **+** next to **Other calendars**, choose **From URL**, and paste it. It appears on your phone afterwards.

- **An address from outside:** Google fetches the link from the internet. Home Assistant therefore needs an outside address starting with `https`, for example with Home Assistant Cloud. An iPhone manages without, but then only updates at home.
- **Delay:** Google often takes a day to show changes. Tonight's dinner therefore works best on an iPhone.
- **The link is secret.** Anyone who has it can see the children's names and school hours. If it gets out, press **Make a new link**, and the old one stops working.
- Events from your own calendars are not included. They are already on your phone.

## School and holidays are already in our calendar

That is no problem. The board recognises school, nursery, after-school club, holidays, training days and public holidays, and shows them only once. The board's school hours are used, because it knows about days off. Under **Calendars** you can see what is hidden.

The board only hides what is clearly the school hours, such as "School", "Alex school" or the name of the school. "Parents' evening at school" is always shown. Nothing is deleted from your calendar.

## Who is the event for?

The board works it out in this order:

1. What was chosen on the board. It is stored as a line in the description, for example "Who: Alex, Sam".
2. Who owns the calendar. You choose that on the person, under **Parents → Family**.
3. Names in the title, such as "Alex: football".

Otherwise the event is for the whole family.

## Calendars that should not be shown in full

Go to **Parents → Calendars**, and choose **Only "Busy"** on your work calendar. The time is shown, but not the title, place or description.

## When the calendar does not do what you want

- **Events are missing:** check whether they show under **Calendar** in the Home Assistant sidebar. If not, the problem is in the calendar integration.
- **None of the calendars can take new events:** you have only chosen calendars that can be read. Add a local calendar next to them.
- **"Change it in the calendar it comes from":** the calendar does not let Home Assistant change events. This applies to iCloud and subscriptions.
- **The event ended up in another calendar:** an event for one person goes into that person's own calendar, if it accepts events. Others go into a shared calendar.

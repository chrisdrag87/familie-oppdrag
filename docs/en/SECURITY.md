# Security

**English** · [Norsk](../SIKKERHET.md)

## Who can do what

| Who | How | Can |
|---|---|---|
| The child | A Home Assistant user, or a screen you have connected | See status and history, report chores and books, start and stop time, ask to save time |
| Everyone at the board | A Home Assistant user, or a screen you have connected | See and change events, dinners, the shopping list and reminders |
| Adults | A Home Assistant user chosen as a parent, and the PIN | Approve, give bonus time, edit chores, mark payouts, reset |
| Adults, from a notification | A button in the notification | Approve or reject what the notification is about. No PIN needed |
| Administrator | A Home Assistant administrator | The same as adults, connect screens, and remove the PIN |

The rules are checked on the server. The child cannot approve anything or change the balance, whatever is sent from the tablet.

## Everything needs a login

The board and the child's page need a screen that is logged in to Home Assistant, also on your home network. Before 0.8.5 the child's page was always open on your home network. In new setups, so was the board, unless you removed the tick. [What has changed, and why](../../CHANGELOG.md#085).

## Screens that can't log in

An old tablet often can't show the Home Assistant login. It can get a key of its own instead. [How to connect it](TABLET.md#connect-the-screen).

- **The screen shows a code with six characters.** It is valid for ten minutes and works once.
- **Only a Home Assistant administrator** can enter it. The key is not made until then.
- **The key is random, 256 bits,** and is kept in a cookie that the page itself can't read. Home Assistant only stores a digest (SHA-256).
- **It is checked on every request,** in constant time, and only works on your home network.
- **A screen connected from the child's page** only gets the child's page. If the address was made for one child, it only covers that child.
- **Lost a tablet?** Remove it under **Parents → Screens**. It is locked out at once.
- **A screen with a key never sees cameras,** and can't connect other screens.

Those who use a screen connected to the board can see the calendar and change events, dinners and shopping. Everything under **Parents** needs the PIN.

The addresses `/family` and `barn.html` load without a key. They only give an empty page and the code, and nothing about the family.

**If you have your own proxy in front of Home Assistant,** it should pass on where visitors come from (`X-Forwarded-For`), and be listed under `trusted_proxies`. The key is required in any case.

## The family board

Parents with the PIN can choose which of the calendars in Home Assistant are shown. Calendars set to only show "Busy" are sent to the board without title, place and description. The browser never gets them. Who is busy is shown, also when the name is only in the title. Events you write on the board never end up in such a calendar.

## Controls and Home centre

Both are off until you turn them on. Then everyone who uses a screen with the board can use them.

| What | Who |
|---|---|
| Lights, heating and music, locking and closing, covers | Everyone who can open the board |
| Unlock a door or open a gate | Only with the PIN, every time |
| Open Home centre | Everyone who can open the board, or only with the PIN if you turn it on |
| Camera pictures | Only screens that are logged in to Home Assistant, never a screen that only has a key. Off to begin with |

- The board can only control what it shows. Hidden things, and things without an area, can't be controlled from here. The server checks this.
- The heating can only be set within your limits.
- Other websites can't control the house through the browser of someone at home.
- Home centre shows who is home, whether the doors are locked, and the energy use. Turn on the PIN if others than the family use the screen.
- **Show on this screen** is for tidiness, not security. The choice is kept in the browser. Use the PIN to keep someone out.

## The phone subscription

The subscription is off from the start. If you turn it on, a long, random link is made. Google and Apple cannot log in, so the link itself is the key, also from outside.

- It only gives what the board makes itself: school hours, days off, dinners and collection days. Events from your calendars are never included, and nothing can be changed.
- The children's first names and school hours are included, but not the name of the school.
- If you use Google, Google fetches and stores the content.
- If you make a new link, or turn the subscription off, the old one stops working at once.

## What is fetched from the internet

The integration has no server of its own and collects nothing. The board fetches the following, and only when you have added it:

| What | From | What is sent |
|---|---|---|
| Departures in Norway | Entur | The stop. When you search: the search text and your approximate location |
| Departures in other countries | [Transitous](https://transitous.org/) | The same |
| Address suggestions | Entur in Norway, [Transitous](https://transitous.org/) in other countries | What you type in the address field, and your approximate location |
| Travel time | The address is looked up as above. The route comes from [FOSSGIS](https://routing.openstreetmap.de/about.html) | The point you are going to, and your home rounded to about a hundred metres |
| Travel time by bus | Entur in Norway, Transitous in other countries | The same, and when you need to be there |
| Travel time from where the phone is (off until you turn it on) | FOSSGIS, or Entur and Transitous for buses | Where the phone is, rounded to about a hundred metres, and the point you are going to |
| Collection days where the board has a lookup | Trondheim Renholdsverk and RIR | The address you search for. The search goes to both, and the days come from the one you choose |
| School holidays in Norway | skoleruta.com | The municipality or county |
| School and public holidays in other countries | [OpenHolidays API](https://www.openholidaysapi.org/) | The country and region |
| Recipes | The page you paste the link to | Only that somebody opens the page, when you fetch it |

School holidays are checked once a week, as long as they are listed under **Updated by itself**. The approximate location is rounded to about ten kilometres. They all see your IP address, as with any use of the web. If you press **Open in maps** on an event, the address is opened in Google Maps.

Address suggestions and travel time can be turned off under **Parents → Time to leave**. The location of a phone is only used when you have turned on **Work out from where the phone is**, only for the people you have chosen, and only shortly before an event with an address. It is not shown on the board, not stored by Familie-oppdrag, and sent without a name. If someone taps **Directions**, the address opens in the map on the phone.

Names, event titles, messages, photos and chores are never sent to these services. Messages you send to a phone go through the Home Assistant app.

**A photo of a chore** is only taken when you have asked for it for that chore. It is stored in your home, and only shown to the parents, through an address that is signed and expires. It is deleted when you have answered.

**Weekly plans** are read on your phone and stored in your home. They are never sent to any service on the internet, and are deleted when the week is over. Everyone who can see the board can see them.

## PIN

The PIN is stored as a salted scrypt hash. Five wrong tries give a ten-minute pause, also when many arrive at the same time. The page locks again after a while without use, and when Home Assistant restarts.

## Notification buttons

If the user behind the button is known, it must be a parent. The app does not always send who the user is, and then the press is accepted. So only send parent notifications to the adults' phones.

## Reporting a security problem

Use **Report a vulnerability** under the **Security** tab on GitHub, or make an issue without details if the button is not there.

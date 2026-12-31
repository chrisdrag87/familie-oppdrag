# Installation

**English** · [Norsk](../INSTALL.md) · [Dansk](../da/INSTALL.md)

You need Home Assistant 2026.8 or newer. From 2026.11 the Marketplace is built in, and updates come from there. On 2026.8 to 2026.10 the same thing is called HACS and has to be installed first. Tested on Home Assistant 2026.12.

## 1. Add the integration

Follow the steps in the [README](../../README.md#install).

Without the Marketplace: copy the folder `custom_components/familie_oppdrag` to `config/custom_components/`, restart Home Assistant, and add the integration.

## 2. Choose the adults, and set up notifications

Open **Settings → Devices & services → Familie-oppdrag → the gear → Adults, access and notifications**.

| Field | Example | What it does |
|---|---|---|
| Who the child can ask | `Mum, Dad` | The names the child sees on their page |
| Parents | choose users | Only these can approve. If you choose none, administrators can |
| Notifications to the parents | choose phones | Who is told when the child reports something |
| Language | `Auto` | The language of the pages, the board and the notifications. Auto follows Home Assistant |

The child's own phone is added on the child, with the **gear** next to the child. The child is then told ten minutes before the time is up, and when it is up.

Try it: report a chore from the child's page, and approve it from the notification.

## 3. Choose a PIN

Open **Parents** in the sidebar. The first adult chooses the PIN, which is shared by all the adults.

## 4. Set up auto-stop

Follow the [guide for consoles](CONSOLES.md). You can skip this and do it later.

## 5. Set up the family board

Follow the [guide for the board](BOARD.md), and give an [old tablet](TABLET.md) a new job.

## 6. Give the child their page

**On the child's phone:** install the Home Assistant app and log in with a separate, ordinary user for the child, not an administrator. The page is in the sidebar under the child's name.

### A separate tablet

Open this address in the browser on the tablet, with the address of your own Home Assistant:

```
http://homeassistant.local:8123/familie_oppdrag_static/barn.html
```

The first time, the tablet shows a code. Enter it in Home Assistant, and it is [connected](TABLET.md#connect-the-screen). The page only works on your home network. With several children, they choose their name first. If the tablet belongs to one child, add the name: `barn.html?barn=Alex`. On an iPad you can put it on the Home Screen with **Share → Add to Home Screen**.

### Through your own web server

You only need this if the child's page is to be part of a dashboard you already have on a web server.

1. Copy `custom_components/familie_oppdrag/frontend/barn.html`, `skjerm.js`, `sprak.js`, and the folders `sprak` and `tavle` to the web server, for example as `/barn/index.html`.
2. Put [`nginx-barn.conf`](../nginx-barn.conf) in the server block, and change the address. It only lets through what screens with a key use, and is connected with a code like other screens.
3. If you want a **Home** button back to the dashboard, write its address in the line `<meta name="hjem" content="">` at the top of the copy.

The Marketplace does not update the copy. Copy the files again after each update.

## Updating

Update in the Marketplace and restart Home Assistant. The accounts, the chores and the PIN come along. It is a good idea to make a [backup](BACKUP.md) first.

Then reload the page on your phone and tablet. The [changelog](../../CHANGELOG.md) says what is new in each release.

### From 0.8.4 or older to 0.8.5

Everything now needs a login, also at home. [Why](../../CHANGELOG.md#safer-what-has-changed-and-why).

- **Does a tablet or TV show a code?** It is not logged in to Home Assistant. [Connect it](TABLET.md#connect-the-screen), once.
- **Does the child's page go through your own web server?** Then it doesn't work until you have [copied the files again](#through-your-own-web-server), `skjerm.js` included, and changed the nginx rule. List the address of the web server under `trusted_proxies` in Home Assistant.
- **Do you have a Nintendo Switch?** If you ever remove the screen, set the limit you want in Nintendo's app. We don't know what it was before an older version changed it. [More about Switch](CONSOLES.md#nintendo-switch)
- **Tasks for the adults** are off until you [turn them on](BOARD.md#tasks-for-the-adults).

### From older versions

**From 0.5 to 0.6:** the family board is off until you turn it on, and the language stays Norwegian until you change it.

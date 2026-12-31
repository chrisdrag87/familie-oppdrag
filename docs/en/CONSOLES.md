# Consoles and auto-stop

**English** · [Norsk](../KONSOLLER.md)

The integration can stop the screens itself when the time is up. You need no automations. There are three steps:

1. Get the console into Home Assistant. You do this once, and there is a guide for each below.
2. Go to **Settings → Devices & services → Familie-oppdrag → Add screen**. Choose the type, and then the device. If there is only one of that type, it is already chosen.
3. Decide whether [the guard](#the-guard-is-off-by-default) should be on. It is off by default.

| Screen | Stops by itself | Turns on when the time starts | Needs |
|---|---|---|---|
| [Nintendo Switch](#nintendo-switch) | Yes, it locks | Yes, it opens | An adult's Nintendo account |
| [PlayStation 5](#playstation-5) | Yes, it goes into rest mode | Yes | MQTT and the app PS5 MQTT |
| [PlayStation 4](#playstation-4) | Yes, it goes into rest mode | Yes, from rest mode | The mobile app PS4 Second Screen, or PS5 MQTT |
| [Xbox](#xbox) | Yes, it turns off | Only in sleep mode | An adult's Microsoft account |
| [Apple TV](#apple-tv) | Yes | Yes | No account |
| [TV, PC and others](#tv-pc-and-other-screens) | Yes, with what you choose | Yes, with what you choose | A smart plug, TV or router in Home Assistant |

> **Save the game in time.** The child sees the countdown on their page, and gets a notification ten minutes before if the phone is set up. Agree that the game is saved before the time is up.

## The guard is off by default

The screen stops when the time is up. But on PlayStation, Xbox, Apple TV and TV, the child can turn it on again, for example with the controller. It is then **not** stopped a second time, unless the guard is on.

In the window where you choose the device, the guard is called **Also stop it when used without approved time**.

| | The guard is off (default) | The guard is on |
|---|---|---|
| The time is up | Stops | Stops |
| The child turns it on again without time | Nothing happens | Stops after 20 seconds |
| An adult wants to use it | Just turn it on | Press **I'm going to use it** on the parents' page first, or it stops after 20 seconds |

- **Turn it on** if the child should keep to the time without you watching.
- **Leave it off** if you adults use the screen a lot, or if you trust the agreement.

**Change it later:** go to **Settings → Devices & services → Familie-oppdrag**, open the menu on the screen and choose to reconfigure it.

Nintendo Switch does not have this choice. It is always locked when nobody has approved time.

## Nintendo Switch

Uses the [Nintendo Switch parental controls](https://www.home-assistant.io/integrations/nintendo_parental_controls/) integration, which comes with Home Assistant.

1. First set up parental controls on the Switch with Nintendo's app, if you have not done so.
2. Use a computer or phone that does **not** have Nintendo's parental controls app.
3. Go to **Settings → Devices & services → Add integration**, and search for **Nintendo Switch parental controls**.
4. Open the link in the window and log in with the adult's account.
5. On the page where you choose a person: right-click the button and **copy the link**. Do not press it.
6. Paste the whole link into the field in Home Assistant, and submit.

**How it works:** the Switch is locked when nobody has approved time. When the child starts, it opens with exactly that many minutes. When the time is up, or the child stops early, it locks again.

**Good to know:**

- The Switch must be online. Control goes through Nintendo, so it can take a minute or two.
- If the child plays offline, the last limit the Switch received applies.
- The limit is at most 360 minutes per day.
- **The limit you had before is kept.** If you remove the screen, or all of Familie-oppdrag, it is put back. If you had the Switch in a version older than 0.8.5, we don't know what it was, and it is set to no limit.
- **If Nintendo doesn't answer when you remove Familie-oppdrag,** you get a notification in Home Assistant. Then open Nintendo's app, and set the limit you want.
- **If Nintendo doesn't answer,** or the used time is missing, nothing is changed. It tries again until it works.

## PlayStation 5

The built-in PlayStation integration can only show what is being played. To stop the console you need the app [PS5 MQTT](https://github.com/FunkeyFlo/ps5-mqtt), which is not made by Sony or by us.

**On the console:**

1. **Settings → System → Remote Play**: turn on Remote Play.
2. **Settings → System → Power Saving → Features Available in Rest Mode**: turn on that the console stays connected to the internet, and that it can be turned on from the network.

**In Home Assistant:**

3. Set up [MQTT](https://www.home-assistant.io/integrations/mqtt/) if you do not have it. The easiest broker is the app Mosquitto broker.
4. Add `https://github.com/FunkeyFlo/ps5-mqtt` as an app repository, and install **PS5 MQTT**. Do not choose "edge".
5. Start the app, open its web page and connect to the console as it shows.

**How it works:** the console is put into rest mode when the time is up.

**Good to know:**

- The child can wake the console again with the controller. To prevent that, turn on [the guard](#the-guard-is-off-by-default). It is off by default.
- When an adult wants to play, press **I'm going to use it** on the parents' page first.
- Give the console a fixed address in the router.

## PlayStation 4

Uses the [Sony PlayStation 4](https://www.home-assistant.io/integrations/ps4/) integration, which comes with Home Assistant.

1. On the console: go to the power saving settings, and the features available in rest mode. Turn on that the console stays connected to the internet, and that it can be turned on from the network.
2. Install the mobile app **PS4 Second Screen** from Sony, and check that it finds and can control the console.
3. In Home Assistant: **Add integration → Sony PlayStation 4**, and follow the steps. When it asks you to connect from the mobile, do so in PS4 Second Screen.
4. On the console: **Settings → Mobile App Connection Settings → Add Device**. Enter the code you get in Home Assistant.

**Good to know:**

- The child can wake the console again with the controller. To prevent that, turn on [the guard](#the-guard-is-off-by-default). It is off by default.
- If you already have PS5 MQTT, it can control the PS4 too: turn on `include_ps4_devices` in the app's settings. Then you do not need the steps above.

## Xbox

Uses the [Xbox](https://www.home-assistant.io/integrations/xbox/) integration, which comes with Home Assistant.

1. On the console: **Settings → Devices & connections → Remote features**: turn on remote features.
2. If you want the console to turn on when the time starts, the power option must be **Sleep**. It then uses more power when off.
3. In Home Assistant: **Add integration → Xbox**, and log in. It must be an adult's account.

**Good to know:** the child can turn the console on again with the controller. To prevent that, turn on [the guard](#the-guard-is-off-by-default). It is off by default. When choosing the device, choose the console, not a player.

## Apple TV

Uses the [Apple TV](https://www.home-assistant.io/integrations/apple_tv/) integration, which comes with Home Assistant.

1. Make sure that Apple TV and Home Assistant are on the same network.
2. Home Assistant usually finds it by itself under **Settings → Devices & services**. Otherwise choose **Add integration → Apple TV**.
3. Enter the PIN codes shown on the TV. If no code appears, check that AirPlay is on and allows everyone on the same network.

**Good to know:** this puts the box to sleep. Whether the TV also turns off depends on the TV. To be sure, choose the TV as the screen instead.

## TV, PC and other screens

Choose the type **TV**, **PC**, **Phone or tablet** or **Other**, and then what should be turned off. You can choose several things.

| What you have | Choose | Remember |
|---|---|---|
| A TV in Home Assistant | The TV (`media_player`) | |
| A smart plug | The switch of the plug | Turn on "Turn on again when the time starts". Only use it on screens that can take losing power, not PCs and consoles |
| A router that can cut the network for a device | The switch for the device | Turn on "Turn on again when the time starts" |
| A router with a switch that **blocks** when it is on | The switch for the device | Also turn on "Reversed: turn on to stop" |
| Something else | A script you have made | Scripts can only stop, not start |

Cutting Wi-Fi does not stop offline games, nor a phone with mobile data. For PC and iPhone, the screen time features of [Microsoft Family Safety](https://www.microsoft.com/microsoft-365/family-safety) and Apple are often safer.

## An adult is using the screen

Screens controlled by the integration get a switch called "Adult is using it". It is also on the parents' page under **Screens**. While it is on, the screen is not stopped. It turns itself off at four in the morning if the screen is off.

## When something does not stop

The integration tries three times. If the screen is still on, the parents get a notification, and it says so on the parents' page.

- Check that the device is available in Home Assistant, and that you can turn it off from there.
- If the console has been replaced or added again, open the screen with the gear and choose the device again.

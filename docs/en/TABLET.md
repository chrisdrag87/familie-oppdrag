# Tablets and wall screens

**English** · [Norsk](../NETTBRETT.md)

The board is an ordinary web page. It does not need the Home Assistant app, and is made for old browsers, down to Safari 12. A tablet that would otherwise lie in a drawer can get a new life.

## Open the board

```
http://homeassistant.local:8123/family
```

You find your own address, with a QR code to scan, under **Settings → Devices & services → Familie-oppdrag → the gear → Connect a screen**.

## Connect the screen

![The code the tablet shows the first time](../img/en/koble-til.png)

The first time, the tablet shows a code with six characters. This is only done once for each screen:

1. Open Home Assistant on your phone or computer. You must be an administrator.
2. Go to **Settings → Devices & services → Familie-oppdrag → the gear → Connect a screen**.
3. Enter the code and a name, for example "Kitchen". The board opens on the tablet by itself.

You can also do it under **Parents → Screens** in Home Assistant. There you see the connected screens, and can remove them.

- **iPad:** add the board to the Home Screen first, and open it from there before you connect. Safari and the icon on the Home Screen remember separately.
- **Can the tablet log in to Home Assistant?** Press **Log in instead**. Then no code is needed, and the cameras in Home centre work too.
- **Does it ask for a code again?** Then the browser data was cleared, or the screen was removed. Connect it again.

[Read more about security](SECURITY.md#screens-that-cant-log-in).

## iPad

1. Open the address in Safari.
2. Press **Share → Add to Home Screen**. Opened from there, the board fills the screen.
3. Set **Settings → Display & Brightness → Auto-Lock** to **Never**.
4. If the tablet should show nothing but the board, turn on **Guided Access** under **Accessibility**.

## Android

Open the address in Chrome, and choose **Add to Home screen** in the menu. For a screen on the wall, a kiosk app such as [Fully Kiosk Browser](https://www.fully-kiosk.com/) is better: it fills the screen, keeps it on and can turn it off at night. Use as new a browser as the tablet accepts.

## Photos and night

Under **Parents → Photos** you choose whether the board shows photos when nobody is using it, and whether it goes dark at night. A dark screen is only black. To save power, the screen itself must be turned off, for example by the kiosk app.

## The battery, if the tablet is always charging

**Old batteries can swell when they are always full and warm.** This can push the screen off, and at worst start a fire.

- Use a smart plug, and let Home Assistant turn charging off at 80% and on again at 40%. The Home Assistant app or a kiosk app gives you the battery level.
- If you cannot get the battery level, turn the plug on for a few hours a day.
- Do not hang the tablet in the sun, above a heater or in a tight frame.
- Check it once a month. If the back bulges or the screen lifts, unplug it at once. Do not charge it again, do not puncture it, and hand it in as hazardous waste.

## When the page does not open

- Is the tablet on the same network as Home Assistant? Guest networks often do not work.
- Use the IP address instead of the name: `http://10.0.0.10:8123/family`, with the address of your own Home Assistant. Many Android tablets cannot find `homeassistant.local`.
- If you use `https`, old tablets may refuse. Try `http` on your home network.
- A completely blank page usually means that the browser is too old. Try another browser.

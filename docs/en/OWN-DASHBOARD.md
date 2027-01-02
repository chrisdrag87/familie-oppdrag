# Your own dashboard in Controls

[Norsk](../EGET-DASHBORD.md) · **English** · [Dansk](../da/EGET-DASHBOARD.md)

If you already have a Home Assistant dashboard you like, the board can show it when you tap **Controls**, instead of the rooms from Familie-oppdrag. The [Home centre](HOME-CENTRE.md) is not changed.

**Read this first:** the board's PIN does not apply inside your dashboard. Anyone using the screen can do everything the signed-in user is allowed to do in Home Assistant, including unlocking a door or opening a gate.

## Turn it on

1. Turn on Controls under **Parents → Controls → Show Controls**.
2. Open **What should Controls show?**, and choose **Our own dashboard**.
3. Choose the dashboard. The list holds your Home Assistant dashboards.

You build and edit the dashboard in Home Assistant, as before. With your own dashboard, **Heating limits** and **The rooms** are hidden. What you chose there is kept until you switch back. The chooser shows the name of the dashboard, and the drawings there are decoration only: they do not show lights or temperature.

At the bottom are the name of the dashboard, **Reload** and **Switch**. Taps inside the dashboard count as using the screen, so it does not go back to the chooser while you are busy.

## Signing in

- **The board opened from the sidebar in Home Assistant** is already signed in. The dashboard appears at once.
- **Screens connected with a code** only have access to the board. The dashboard needs a Home Assistant sign-in, once on each screen. Tap **Sign in**. If Home Assistant asks whether to keep you signed in, say yes.

### Make a separate user without administrator rights

Do not use your own user on a screen in the kitchen.

1. Go to **Settings → People** in Home Assistant, and add a user, for example "Kitchen screen".
2. Leave **Administrator** off.
3. Sign in with that user on the screen.

A dashboard that is only for administrators does not appear for such a user. The Parents page tells you when you choose one.

## The Home Assistant menu

Under **What should Controls show?** you can turn on **Hide the Home Assistant menu on this screen**. It applies to all of Home Assistant in that browser, not just the board. Turn it off and the menu comes back as it was.

## In the Home Assistant app

The dashboard cannot be shown inside the board there. Tap **Open the dashboard** to open it in the app. To get back to the board, tap the menu at the top left and choose **Familien**.

## Old tablets

Home Assistant needs a newer browser than the board does. **We have tried an iPad with iOS 12, and your own dashboard does not work there.** Use the standard Controls on tablets like that. They work as before, and so does the rest of the board.

If Home Assistant itself says the browser is too old, the board shows **This tablet is too old** at once. You can choose **Show standard Controls** or **Try anyway**, as some slightly newer browsers manage it. If the dashboard does not appear within 30 seconds, the board says so and remembers it, so you don't have to wait next time. **Try again** gives it another go.

## If something is wrong

- **The dashboard was deleted:** the board shows the standard Controls, and Parents is told. Choose another.
- **The sign-in page keeps coming back:** the browser does not remember the sign-in. Check that it is not in private mode.
- **The dashboard did not appear:** tap **Try again**, and see whether it works in a normal browser on the same screen.

# Dinners from Mealie

[Norsk](../MEALIE.md) · **English** · [Dansk](../da/MEALIE.md)

If you plan your dinners in [Mealie](https://mealie.io/), the board can show them, with picture, ingredients and method. The board only reads, and never changes the plan in Mealie. Days without dinner in Mealie you can choose yourselves on the board.

## What you need

- Mealie 3.2.0 or newer.
- The [Mealie integration](https://www.home-assistant.io/integrations/mealie/) set up in Home Assistant.
- The family board turned on.

## Set it up

1. **Create a token in Mealie:** your profile → **API Tokens**. Copy the token.
2. **Add the integration in Home Assistant:** **Settings → Devices & services → Add integration → Mealie**. Enter the address of Mealie and paste the token.
3. **Choose it in Familie-oppdrag:** **Settings → Devices & services → Familie-oppdrag → the gear → Family board → Dinners from Mealie**. The field only appears when the Mealie integration exists.

## How it works

- **Only meals of the type dinner** are included. Breakfast, lunch and sides are not shown.
- The plan is fetched 14 days back and 6 weeks ahead.
- **Changes can take a couple of minutes** to appear. If you only change the content of a recipe, for example a step, it can take up to half an hour.
- Several dinners on one day are shown together, and you can switch between the recipes.
- A dinner can be just text, without a recipe.
- **Days without dinner in Mealie** show **Choose dinner**. Tap the day and choose as usual. Your choice is only kept on the board and is not sent to Mealie.
- **Days with dinner from Mealie** are changed in Mealie.
- **If you have chosen something yourselves, and the day later gets a dinner in Mealie,** the one from Mealie is shown. Tap the day to see what you had chosen. Your choice is not deleted, and comes back if the dinner is removed in Mealie.
- Who is cooking and when to eat are set on the board.
- **Add items to the shopping list** works for dishes from Mealie too.
- **Our dishes** and **Get a recipe** work as before. **Our dishes** only shows your own dishes, not those from Mealie.
- If you turn Mealie off, only your own dinners are used. Nothing is deleted.

## If something is wrong

- **"Can't reach Mealie":** the board shows the plan as it was last fetched, with the date or time, also after a restart. Check that Mealie is running and that the address in the integration is right.
- **A dinner is missing:** check that it is planned as dinner in Mealie.
- **The picture is missing:** Home Assistant must be able to reach the address of Mealie.
- **Turn it off:** empty the field **Dinners from Mealie** under the gear.

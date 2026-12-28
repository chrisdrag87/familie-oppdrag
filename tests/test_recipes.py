"""Prøver oppskriftene: lesing fra sider og tekst, porsjoner, og varer til handlelista."""
import importlib
import json
import sys
import types
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

ROOT = Path(__file__).resolve().parent.parent / "custom_components/familie_oppdrag"
pkg = types.ModuleType("fo_recipes")
pkg.__path__ = [str(ROOT)]
sys.modules["fo_recipes"] = pkg
recipes = importlib.import_module("fo_recipes.recipes")
board = importlib.import_module("fo_recipes.board")
URL = "https://www.eksempel.no/mat/gryte/"


def page(**more):
    data = {"@type": "Recipe", "name": "Prøvegryte", "recipeYield": "4 PORSJONER", "totalTime": "PT1H20M", "image": [{"url": "/bilde.webp?a=1&amp;b=2"}],
            "recipeIngredient": [" 400 g kjøttdeig", "1 stk. finhakket løk", "ca. 2 dl kraft , buljong", "3 ss smør", "1 ts salt"],
            "recipeInstructions": [{"@type": "HowToStep", "text": "Stek kjøttet."}, {"@type": "HowToSection", "name": "Saus", "itemListElement": [{"@type": "HowToStep", "text": "Kok sausen."}]}], **more}
    return f'<html><script type="application/ld+json">{json.dumps({"@graph": [{"@type": "WebPage"}, data]})}</script></html>'


def test_reads_the_recipe_the_page_offers():
    r = recipes.from_page(page(), URL)
    assert (r["name"], r["portions"], r["minutes"], r["site"], r["picture"]) == ("Prøvegryte", 4, 80, "eksempel.no", "https://www.eksempel.no/bilde.webp?a=1&b=2")
    assert [s["text"] for s in r["steps"]] == ["Stek kjøttet.", "Kok sausen."] and r["steps"][1]["group"] == "Saus"
    assert recipes.shopping(r["lines"]) == ["400 g kjøttdeig", "1 løk", "2 dl kraft", "Smør"]
    assert recipes.shopping(r["lines"], 1.5) == ["600 g kjøttdeig", "1,5 løk", "3 dl kraft", "Smør"]


def test_pages_that_write_it_differently():
    assert recipes.from_page(page(recipeYield=7, recipeInstructions="1. Kok.<br>2. Server."), URL)["steps"] == [{"group": "", "text": "Kok."}, {"group": "", "text": "Server."}]
    assert recipes.from_page(page(recipeYield="1 PORSJONER (gir 50 kaker)"), URL)["portions"] == 1
    assert len(recipes.from_page(page(recipeIngredient="tomat, løk, salt"), URL)["lines"]) == 3
    assert recipes.from_page(page(totalTime="P0DT01H30M00S"), URL)["minutes"] == 90
    marked = '<title>x</title><h1 itemprop="name">Suppe</h1><ul><li itemprop="ingredients">2 dl melk</li><li itemprop="ingredients">1 egg</li></ul><div itemprop="recipeInstructions"><p>Kok.</p><p>Spis.</p></div>'
    r = recipes.from_page(marked, URL)
    assert r["name"] == "Suppe" and len(r["lines"]) == 2 and [s["text"] for s in r["steps"]] == ["Kok.", "Spis."]
    assert recipes.from_page("<html><script type='application/ld+json'>{ødelagt</script>hei</html>", URL) is None


@pytest.mark.parametrize("line, factor, want", [
    ("400 g kjøttdeig", 1.5, "600 g kjøttdeig"), ("1/2 ts salt", 3, "1 ½ ts salt"), ("1 ½ dl melk", 2, "3 dl melk"), ("2-3 egg", 2, "4–6 egg"), ("3 egg", 1.25, "4 egg"), ("ca. 2 dl vann", .5, "ca. 1 dl vann"),
    ("1.4 kg rødkål", 2, "2,8 kg rødkål"), ("0,25 potte frisk basilikum eller oregano", 1, "¼ potte frisk basilikum eller oregano"), ("0.5 ts salt", 1, "½ ts salt"), ("750g mince", 2, "1500 g mince"), ("salt", 2, "salt"), ("2 cups flour", .5, "1 cups flour")])
def test_portions(line, factor, want):
    assert recipes.scale(line, factor) == want


@pytest.mark.parametrize("line, want", [
    ("2 fedd hvitløk, finhakket", ("Hvitløk", "")), ("2 bokser hakkede tomater (à 400 g)", ("Hakkede tomater", "2 bokser")), ("1 stk. eggeplomme", ("Egg", "1")), ("3 dl revet hvitost til toppen", ("Hvitost", "3 dl")),
    ("kokende vann", None), ("0,5 ts kvernet pepper", None), ("2 eggs, beaten", ("Eggs", "2")), ("2 cloves garlic", ("Garlic", "")), ("1 spsk hakket persille", ("Persille", "")), ("En klype muskat", ("Muskat", "")),
    ("1 båt hvitløk", ("Hvitløk", "")), ("0,25 potte frisk basilikum eller oregano", ("Basilikum", "0,25 potte")), ("0,5 stk. agurk i skiver", ("Agurk", "0,5")), ("0,5 dl ris- eller eplecidereddik", ("Eplecidereddik", "0,5 dl")),
    ("2 cm revet frisk ingefær", ("Ingefær", "")), ("1 ts fersk ingefær", ("Ingefær", "")), ("250 g fersk pasta", ("Fersk pasta", "250 g")), ("2 stk rå eggeplommer", ("Egg", "2")), ("2 ss hot honey", ("Hot honey", ""))])
def test_what_goes_on_the_shopping_list(line, want):
    assert recipes.item(line) == want


def test_pasted_text():
    r = recipes.from_text("Fiskegrateng\n4 porsjoner\nIngredienser:\n400 g torsk\nTil sausen:\n4 dl melk\n\nSlik gjør du:\n1. Kok sausen.\n2. Stek.")
    assert (r["name"], r["portions"]) == ("Fiskegrateng", 4) and r["lines"][1] == {"group": "Til sausen", "text": "4 dl melk"} and [s["text"] for s in r["steps"]] == ["Kok sausen.", "Stek."]
    r = recipes.from_text("Pandekager\nTil 4 personer\n- 3 æg\n- 5 dl mælk\nPisk æg og mælk sammen i en skål.\nBag dem.")
    assert (r["name"], r["portions"], len(r["lines"]), len(r["steps"])) == ("Pandekager", 4, 2, 2)
    assert not (recipes.from_text("hei på deg") or {}).get("lines")


def test_links():
    assert recipes.link("Se denne: https://www.eksempel.no/x/ sendt fra telefonen") == "https://www.eksempel.no/x/"
    assert recipes.link("eksempel.no/mat/1") == "https://eksempel.no/mat/1"
    assert recipes.link("400 g kjøttdeig\n1/2 løk") is None


def test_recipe_on_the_board():
    b = board.Board()
    b.save_dish("Prøvegryte", ["Noe eget"])
    r = recipes.from_page(page(), URL)
    dish = b.add_recipe(r, "2026-09-18")
    assert dish["name"] == "Prøvegryte (eksempel.no)" and b.dinners["2026-09-18"]["dish"] == dish["id"]  # familiens egen rett står i fred
    assert b.add_recipe(r)["id"] == dish["id"] and len(b.recipes) == 1
    dish["items"].append("Brød")
    dish["items"].remove("Smør")
    b.set_portions(dish["id"], 6)
    assert dish["items"] == ["600 g kjøttdeig", "1,5 løk", "3 dl kraft", "Brød"]
    b.set_portions(dish["id"], 4)
    assert dish["items"] == ["400 g kjøttdeig", "1 løk", "2 dl kraft", "Brød"]
    again = board.Board(json.loads(json.dumps(b.dump())))
    view = again.view(datetime(2026, 9, 17, 12, tzinfo=ZoneInfo("Europe/Oslo")))
    assert [bool(d["recipe"]) for d in view["dishes"]] == [False, True] and again.recipe_view(dish["id"])["lines"][0]["text"] == "400 g kjøttdeig"
    b.delete_dish(dish["id"])
    assert not b.recipes and b.recipe_view(dish["id"]) is None and date(2026, 9, 18).isoformat() in b.dinners


def test_two_dinners_share_one_pot():
    b = board.Board()
    b.save_dish("Lasagne", ["0,25 potte basilikum", "0,5 agurk", "1,5 kg poteter"])
    b.save_dish("Pasta", ["0,5 potte basilikum", "1 agurk"])
    b.set_dinner("2026-09-18", "Lasagne")
    b.set_dinner("2026-09-19", "Pasta")
    add = lambda first, days, have=(): b.shop_plan([{"id": n, "name": x, "done": False} for n, x in enumerate(have)], b.ingredients(first, days))  # noqa: E731
    assert [t for _, _, t in add("2026-09-18", 1)] == ["1 potte basilikum", "1 agurk", "1,5 kg poteter"]
    assert [t for _, _, t in add("2026-09-18", 2)] == ["1 potte basilikum", "2 agurk", "1,5 kg poteter"]


def test_a_decimal_comma_does_not_split_the_item():
    split = importlib.import_module("fo_recipes.groceries").split
    assert split("1,5 l melk, brød og 0,5 agurk") == ["1,5 l melk", "brød", "0,5 agurk"]
    assert split("melk,brød") == ["melk", "brød"] and split("2,ost") == ["2", "ost"]


def test_marks_for_bold_text_are_removed():
    page = '<script type="application/ld+json">{"@type":"Recipe","name":"Grateng","recipeIngredient":["*2 ss* smør","1 dl melk"],"recipeInstructions":["**Hvit saus:** Smelt smøret.","**Stek i 30 minutter**, midt i ovnen.","Se [tipset](https://eksempel.no/tips) vårt"]}</script>'
    found = recipes.from_page(page, "https://eksempel.no/x")
    assert [s["text"] for s in found["steps"]] == ["Hvit saus: Smelt smøret.", "Stek i 30 minutter, midt i ovnen.", "Se tipset vårt"]
    assert not any("*" in str(x) for x in found["lines"])

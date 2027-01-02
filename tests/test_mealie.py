"""Middager fra Mealie: planen, oppskriften, og det tavla gjør med dem."""
import copy
import importlib
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from test_recipes import board, recipes  # samme pakke, så modulene er de samme

mealie = importlib.import_module("fo_recipes.mealie")
NOW = datetime(2027, 1, 2, 14, 5, tzinfo=ZoneInfo("Europe/Oslo"))
TODAY = NOW.date().isoformat()
R1, R2 = "11111111-2222-4333-8444-555555555555", "66666666-2222-4333-8444-555555555555"


def meal(day=0, recipe=None, title=None, text=None, kind="dinner"):
    return {"entry_type": kind, "mealplan_date": date(2027, 1, 2) + timedelta(days=day), "title": title, "description": text, "recipe": recipe}


def short(rid, name, **more):
    return {"recipe_id": rid, "name": name, "image": None, "total_time": None, **more}


def line(quantity=None, unit=None, food=None, note="", title=None, **more):
    return {"quantity": quantity, "unit": unit and {"name": unit, "abbreviation": ""}, "food": food and {"name": food}, "note": note, "title": title, "display": None, **more}


FISH = {"name": "Fiskegrateng", "image": "abc", "total_time": "1 time", "recipe_servings": 4.0,
        "ingredients": [line(600, "g", "torsk"), line(4, None, "gulrot", "revet"), line(6, "dl", "melk", title="Til sausen"), line(0, None, None, "150 g revet ost"), line(0.5, "ts", "salt")],
        "instructions": [{"title": "", "text": "Kok makaronien.\n\nSmelt **smøret**."}, {"title": "Ovnen", "text": "1. Stek i 35 minutter."}]}


def filled(raw, recipe=FISH, old=None):
    days, found = mealie.plan("e1", raw)
    got = {i: mealie.recipe(copy.deepcopy(recipe)) for i in found}
    return mealie.merge(old or mealie.load(None), "e1", NOW.isoformat(), days, found, got, {})


def family(raw, **more):
    b = board.Board()
    b.set_dinner(TODAY, "Taco", "Mamma")
    b.use_mealie("e1")
    b.mealie = filled(raw, **more)
    return b


@pytest.mark.parametrize(("text", "want"), [("1 time", 60), ("1 hour 20 minutes", 80), ("45 min", 45), ("45", 45), ("PT1H20M", 80), ("1:15", 75), ("1,5 timer", 90), ("1 ½ time", 90), ("2 Std. 10 Min.", 130), ("over natten", None), ("", None), (None, None)])
def test_time_is_free_text(text, want):
    assert mealie.minutes(text) == want


def test_recipe_is_read():
    r = mealie.recipe(FISH)
    assert [x["text"] for x in r["lines"]] == ["600 g torsk", "4 gulrot, revet", "6 dl melk", "150 g revet ost", "0,5 ts salt"]
    assert [x["group"] for x in r["lines"]] == ["", "", "Til sausen", "Til sausen", "Til sausen"]
    assert [(x["group"], x["text"]) for x in r["steps"]] == [("", "Kok makaronien."), ("", "Smelt smøret."), ("Ovnen", "Stek i 35 minutter.")]
    assert (r["portions"], r["minutes"]) == (4, 60)


@pytest.mark.parametrize("servings", [0, 0.0, None, 400])
def test_recipe_without_portions(servings):
    b = family([meal(recipe=short(R1, "Fiskegrateng"))], recipe={**FISH, "recipe_servings": servings})
    r = b.view(NOW)["dishes"][0]["recipe"]
    assert (r["portions"], r["want"]) == (None, 1)


def test_plan_only_has_dinners():
    days, found = mealie.plan("e1", [meal(recipe=short(R1, "Fiskegrateng")), meal(title="Havregrøt", kind="breakfast"), meal(1, title="Rester", text="Det som er igjen"), meal(2, text="Ute og spiser"), meal(3)])
    assert [(d, [x["name"] for x in m]) for d, m in days.items()] == [(TODAY, ["Fiskegrateng"]), ("2027-01-03", ["Rester"]), ("2027-01-04", ["Ute og spiser"])]
    assert days["2027-01-03"][0]["note"] == "Det som er igjen" and len(found) == 1


@pytest.mark.parametrize("raw", [None, {}, ["x"], [{}], [{"entry_type": "dinner", "mealplan_date": "tull"}]])
def test_odd_answers_give_an_empty_plan(raw):
    assert mealie.plan("e1", raw) == ({}, {})


def test_several_dinners_the_same_day():
    b = family([meal(title="Brød"), meal(recipe=short(R1, "Fiskegrateng")), meal(recipe=short(R2, "Suppe")), meal(recipe=short(R1, "Fiskegrateng"))])
    d = b.view(NOW)["dinners"][TODAY]
    assert d["name"] == "Fiskegrateng, Suppe, Brød" and len(d["parts"]) == 3
    assert {name for _, name, _ in b.ingredients(TODAY, 1)} == {"Fiskegrateng", "Suppe"}


def test_more_dinners_than_fit_and_a_recipe_without_a_name():
    raw = [meal(0, short(f"1111111{i}-2222-4333-8444-555555555555", f"Rett {i}")) for i in range(9)] + [meal(1, short(R2, ""))]
    days, found = mealie.plan("e1", raw)
    assert len(days[TODAY]) == mealie.MAX_MEALS and len(days) == 1
    assert set(found) == {x["dish"] for x in days[TODAY]}
    assert filled(raw)["ok"]


def test_own_dinners_are_kept_and_come_back():
    b = family([meal(recipe=short(R1, "Fiskegrateng"))])
    assert b.view(NOW)["dinners"][TODAY]["name"] == "Fiskegrateng"
    assert [(d["name"], d.get("mealie", False)) for d in b.view(NOW)["dishes"]] == [("Fiskegrateng", True), ("Taco", False)]
    with pytest.raises(board.EngineError):
        b.own_dinner(TODAY)
    b.use_mealie(None)
    view = b.view(NOW)
    assert (view["dinners"][TODAY]["name"], view["dinners"][TODAY]["cook"], view["mealie"]) == ("Taco", "Mamma", None)
    b.own_dinner(TODAY)


def test_own_dinner_on_an_empty_day():
    b = family([meal(recipe=short(R1, "Fiskegrateng"))])
    free = (NOW.date() + timedelta(days=1)).isoformat()
    b.own_dinner(free)
    b.set_dinner(free, "Pizza", "Mamma")
    b.save_dish("Pizza", ["2 dl tomatsaus"])
    b.set_minutes(b.dinners[free]["dish"], 40)
    d = b.view(NOW)["dinners"][free]
    assert (d["name"], d["cook"], d.get("mealie"), d.get("own")) == ("Pizza", "Mamma", None, None)
    assert b.dish_minutes(d["dish"]) == 40
    assert {(name, n) for _, name, n in b.ingredients(TODAY, 8)} == {("Fiskegrateng", 0), ("Pizza", 1)}
    b.set_cook(free, "Pappa")
    assert b.planned()[free]["cook"] == "Pappa" and not b.mealie["cooks"]
    b.set_dinner(free, "")
    assert free not in b.planned()


def test_mealie_takes_over_a_day_and_gives_it_back():
    b = family([])
    assert b.planned()[TODAY]["name"] == "Taco"
    b.mealie = filled([meal(recipe=short(R1, "Fiskegrateng"))], old=b.mealie)
    d = b.view(NOW)["dinners"][TODAY]
    assert (d["name"], d["cook"], d["own"], d["mealie"]) == ("Fiskegrateng", None, "Taco", True)
    b.set_cook(TODAY, "Pappa")
    assert (b.planned()[TODAY]["cook"], b.dinners[TODAY]["cook"]) == ("Pappa", "Mamma")
    b.mealie = filled([], old=b.mealie)
    assert (b.planned()[TODAY]["name"], b.planned()[TODAY]["cook"]) == ("Taco", "Mamma")


def test_own_recipe_works_next_to_mealie():
    b = family([meal(recipe=short(R1, "Fiskegrateng"))])
    free = (NOW.date() + timedelta(days=2)).isoformat()
    dish = b.add_recipe({"name": "Lapskaus", "url": None, "site": None, "lines": [{"group": "", "text": "500 g poteter"}], "steps": [], "portions": 2, "minutes": 60}, free)
    b.set_portions(dish["id"], 4)
    assert b.recipe_view(dish["id"])["lines"][0]["text"] == "1000 g poteter"
    assert b.planned()[free]["dish"] == dish["id"] and b.dish_minutes(dish["id"]) == 60


def test_plan_is_stored_with_the_time():
    b = family([meal(recipe=short(R1, "Fiskegrateng"))])
    b.mealie["ok"] = False
    again = board.Board(b.dump())
    again.use_mealie("e1")
    view = again.view(NOW)
    assert view["mealie"] == {"ok": False, "at": NOW.isoformat()} and view["dinners"][TODAY]["name"] == "Fiskegrateng"
    assert again.recipe_view(view["dinners"][TODAY]["dish"])["lines"]


def test_another_mealie_does_not_show_the_old_plan():
    b = family([meal(recipe=short(R1, "Fiskegrateng"))])
    b.use_mealie("e2")
    assert [d["name"] for d in b.view(NOW)["dinners"].values()] == ["Taco"]  # bare familiens egen


def test_what_is_set_on_the_board_survives_a_new_plan():
    raw = [meal(recipe=short(R1, "Fiskegrateng"))]
    b = family(raw)
    ident = b.planned()[TODAY]["dish"]
    b.set_cook(TODAY, "Pappa")
    b.set_portions(ident, 6)
    b.set_minutes(ident, 50)
    b.mealie = filled(raw, old=b.mealie)
    view = b.view(NOW)
    assert view["dinners"][TODAY]["cook"] == "Pappa" and (view["dishes"][0]["recipe"]["want"], view["dishes"][0]["minutes"]) == (6, 50)
    assert any("900" in x for x in view["dishes"][0]["items"])
    assert b.recipe_view(ident)["lines"][0]["text"] == "900 g torsk"
    assert b.dinners[TODAY]["cook"] == "Mamma"


def test_shopping_from_mealie():
    b = family([meal(recipe=short(R1, "Fiskegrateng"))])
    b.shop_apply(b.shop_plan([], b.ingredients(TODAY, 8), fill=True))
    names = " ".join(x["name"].lower() for x in b.shopping)
    assert "torsk" in names and "salt" not in names
    assert not b.shop_left(b.shopping, ["Fiskegrateng"], TODAY)  # skal fortsatt lages


def test_names_from_mealie_never_become_a_path():
    days, _ = mealie.plan("e1", [meal(recipe=short("../../x", "Ut"))])
    assert days[TODAY][0]["dish"].isalnum()
    assert mealie.picture("http://mealie:9000/", "../../x") is None
    assert mealie.picture("file:///etc", R1) is None
    assert mealie.picture("http://mealie:9000/", R1) == f"http://mealie:9000/api/media/recipes/{R1}/images/min-original.webp"


def test_old_recipes_are_cleared():
    state = mealie.load(None)
    for n in range(mealie.MAX_KEPT + 20):
        rid = f"{n:08x}-2222-4333-8444-555555555555"
        state = filled([meal(recipe=short(rid, f"Rett {n}"))], old=state)
    assert len(state["dishes"]) == mealie.MAX_KEPT == len(state["recipes"])
    assert state["days"][TODAY][0]["dish"] in state["recipes"]

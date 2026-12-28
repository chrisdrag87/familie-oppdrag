"""Middagen byttes eller tas bort: hvilke varer kan bli med ut av handlelista?"""
import importlib

import pytest

importlib.import_module("test_board")
board = importlib.import_module("fo_board.board")
MON, TUE, FRI = "2026-09-14", "2026-09-15", "2026-09-18"


class Home:
    def __init__(self, *have):
        self.b = board.Board()
        self.b.shop_apply([("add", None, x) for x in have])

    def dish(self, name, *items):
        self.b.save_dish(name, list(items))

    def add(self, dish, fill=False):
        self.b.shop_apply(self.b.shop_plan(self.b.shopping, [(x, dish) for x in self.b._dish(dish)["items"]], fill))

    def week(self):
        self.b.shop_apply(self.b.shop_plan(self.b.shopping, self.b.ingredients(MON, 7), True))

    def left(self, *dishes):
        return {r["name"]: r for r in self.b.shop_left(self.b.shopping, list(dishes), MON)}

    def release(self, *dishes, names=None):
        rows = self.left(*dishes)
        plan, gone = self.b.shop_release(self.b.shopping, list(dishes), [r["id"] for n, r in rows.items() if (n in names if names is not None else r["chosen"])], MON)
        self.b.shop_apply(plan)
        self.b.shop_remove(gone)
        return self.list()

    def list(self):
        return [x["name"] for x in self.b.shopping]


@pytest.fixture
def home():
    h = Home("Melk")
    h.dish("Taco", "500 g kjøttdeig", "lefser", "2 løk", "melk")
    h.dish("Suppe", "1 løk", "gulrot")
    return h


def test_only_what_the_dish_brought(home):
    home.b.set_dinner(MON, "Taco")
    home.add("Taco")
    home.b.set_dinner(MON, "")
    left = home.left("Taco")
    assert {n: r["chosen"] for n, r in left.items()} == {"Melk": False, "Kjøttdeig": True, "Lefser": True, "Løk": True} and left["Melk"]["own"]
    assert home.release("Taco") == ["Melk"]
    assert home.left("Taco") == {}  # spør ikke om det samme igjen


def test_planned_another_day_keeps_everything(home):
    home.b.set_dinner(MON, "Taco")
    home.b.set_dinner(FRI, "Taco")
    home.add("Taco")
    home.b.set_dinner(MON, "")
    assert home.left("Taco") == {}


def test_twice_on_the_menu_goes_down_to_once(home):
    home.b.set_dinner(MON, "Taco")
    home.b.set_dinner(FRI, "Taco")
    home.week()
    assert "1000 g kjøttdeig" in home.list() and "4 løk" in home.list()
    home.b.set_dinner(MON, "")
    left = home.left("Taco")
    assert left["Kjøttdeig"]["to"] == "500 g" and left["Løk"]["to"] == "2" and "Lefser" not in left
    home.release("Taco")
    assert "500 g kjøttdeig" in home.list() and "2 løk" in home.list() and "Lefser" in home.list()
    home.b.set_dinner(FRI, "")
    assert home.release("Taco") == ["Melk"]


def test_others_need_it(home):
    home.b.set_dinner(MON, "Taco")
    home.b.set_dinner(TUE, "Suppe")
    home.week()
    assert "3 løk" in home.list()
    home.b.set_dinner(MON, "")
    assert home.left("Taco")["Løk"]["to"] == "1" and home.left("Taco")["Løk"]["others"] == ["Suppe"]
    assert home.release("Taco") == ["Melk", "1 løk", "Gulrot"]


def test_swapped_for_a_dish_that_needs_the_same(home):
    home.b.set_dinner(MON, "Taco")
    home.add("Taco")
    home.b.set_dinner(MON, "Suppe")
    left = home.left("Taco")
    assert left["Løk"]["to"] == "1" and left["Løk"]["others"] == ["Suppe"]
    assert home.release("Taco") == ["Melk", "1 løk"] and home.b.shop_for["løk"] == ["Suppe"]


def test_the_other_way_needs_more(home):
    home.dish("Gryte", "3 løk", "gulrot, 2 dl fløte")
    home.b.set_dinner(MON, "Suppe")
    home.add("Suppe")
    home.b.set_dinner(MON, "Gryte")
    assert home.left("Suppe")["Løk"]["to"] == "3" and not home.left("Suppe")["Gulrot"]["chosen"]


def test_changed_by_hand_is_left_alone(home):
    home.b.shop_apply(home.b.shop_plan(home.b.shopping, [("400 g kjøttdeig", "")]))
    home.add("Taco")
    assert "900 g kjøttdeig" in home.list()
    assert home.left("Taco")["Kjøttdeig"]["to"] == "400 g"
    next(x for x in home.b.shopping if "kjøttdeig" in x["name"])["name"] = "1 kg kjøttdeig"
    row = home.left("Taco")["Kjøttdeig"]
    assert row["to"] is None and not row["chosen"]


def test_bought_stays_and_untouched_is_ours(home):
    home.add("Taco")
    next(x for x in home.b.shopping if x["name"] == "Lefser")["done"] = True
    assert "Lefser" not in home.left("Taco")
    assert home.release("Taco", names=["Løk"]) == ["Melk", "500 g kjøttdeig", "Lefser"]
    assert home.left("Taco") == {}


def test_new_name_and_removed_items(home):
    home.add("Taco")
    home.b.save_dish("Fredagstaco", ["x"], home.b._dish("Taco")["id"])
    assert home.left("Fredagstaco")["Lefser"]["chosen"]
    home.b.shop_remove([x["id"] for x in home.b.shopping if x["name"] == "Lefser"])
    home.b.shop_apply(home.b.shop_plan(home.b.shopping, [("lefser", "")]))  # skrevet opp på nytt for hånd
    assert "Lefser" not in home.left("Fredagstaco")
    home.b.shop_renamed("2 løk", "3 sjalottløk")
    assert home.b.shop_for["sjalottløk"] == ["Fredagstaco"]


def test_from_an_older_version(home):
    home.add("Taco")
    home.b.shop_from = {}
    assert home.left("Taco")["Kjøttdeig"]["chosen"]

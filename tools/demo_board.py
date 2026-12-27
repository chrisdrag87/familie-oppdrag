"""Oppdiktet innhold til tavla i demoen: kalender, vær, middager, handleliste, huskeliste og beskjeder."""
from __future__ import annotations

from datetime import date, datetime, timedelta

PEOPLE = [
    {"id": "mamma", "avatar": "rev", "name": "Mamma", "color": "#d6452f"},
    {"id": "pappa", "avatar": "bjorn", "name": "Pappa", "color": "#1f78d1"},
    {"id": "alex", "avatar": "ugle", "name": "Alex", "color": "#1c8a55", "kid": "1", "school": {str(d): ["08:30", "14:00"] for d in range(5)}, "place": {"kind": "barneskole", "name": "Fjellhaug skole"}},
    {"id": "sam", "avatar": "kanin", "name": "Sam", "color": "#8a4fc4", "kid": "2", "school": {str(d): ["08:00", "15:45"] for d in range(4)}, "place": {"kind": "barnehage", "name": "Blåbærtoppen"}},
]
MORE = [{"id": "noor", "avatar": "katt", "name": "Noor", "color": "#c0307a", "school": {str(d): ["08:15", "15:30"] for d in range(5)}, "place": {"kind": "videregaende", "name": None}}, {"id": "bestefar", "avatar": "pingvin", "name": "Bestefar", "color": "#0f7f8c"},
        {"id": "emma", "avatar": "enhjorning", "name": "Emma", "color": "#4a5fc1"}, {"id": "jonas", "avatar": "love", "name": "Jonas", "color": "#c2410c"}]
AWAY = {"mamma": "Jobb", "noor": "Trening"}
DISHES = {
    "Fiskegrateng": ["Fiskegrateng", "Gulrøtter", "Poteter"], "Taco": ["Tacolefser", "Kjøttdeig", "Mais", "Rømme", "Paprika"], "Lasagne": ["Lasagneplater", "Kjøttdeig", "Hakkede tomater", "Melk"],
    "Kjøttkaker": ["Kjøttkaker", "Poteter", "Ertestuing"], "Pannekaker": ["Egg", "Melk", "Bacon"], "Pizza": ["Pizzabunn", "Ost", "Skinke"], "Laks og ris": ["Laks", "Ris", "Brokkoli"], "Tomatsuppe": ["Tomatsuppe", "Egg", "Makaroni"],
}
DINNERS = (("Tomatsuppe", "Pappa"), ("Kjøttkaker", "Mamma"), ("Laks og ris", "Pappa"), ("Fiskegrateng", "Pappa"), ("Taco", "Mamma"), ("Pizza", "Alex"), (None, None), ("Lasagne", "Mamma"))
# ukedag, fra, til, tittel, personer
WEEK = [
    *((d, 8, 15.5, "Jobb", ["mamma"]) for d in range(5)), *((d, 7.5, 15, "Jobb", ["pappa"]) for d in (0, 1, 2, 4)), (3, 7.5, 13, "Jobb", ["pappa"]),
    (0, 18, 19, "Kor", ["mamma"]), (1, 17.5, 18.5, "Fotball", ["alex"]), (2, 15.5, 16, "Tannlege", ["alex"]), (3, 18, 19.25, "Fotball", ["alex"]), (3, 19.5, 21, "Bokklubb", ["mamma"]), (3, 18, 18.75, "Svømming", ["sam"]),
    (5, 11, 13, "Kamp på Løkka", ["alex", "pappa"]), (5, 14, 16.5, "Bursdag hos Ella", ["sam"]), (6, 12, 15, "Tur til hytta", ["mamma", "pappa", "alex", "sam"]),
]

REMEMBER = (("alex", "Gymtøy", [4]), ("alex", "Leksebok", [4]), ("sam", "Regntøy", [4]), ("alex", "Fotballsko", [1, 3]))
TRIPS = (("Fotball", ["alex"], 25, ("Fotballsko", "Vannflaske", "Leggskinn"), "pappa"), ("Svømming", ["sam"], 20, ("Badetøy", "Håndkle"), None), ("Tannlege", ["alex"], 20, (), "mamma"))
TEXTS = ("Høstferie", "Farmor kommer på besøk lørdag", "Mamma")


def fill(board, now: datetime) -> None:
    monday = now.date() - timedelta(days=now.weekday())
    for name, items in DISHES.items():
        board.save_dish(name, items)
    for n, (name, cook) in enumerate(DINNERS):
        if name:
            board.set_dinner((monday + timedelta(days=n)).isoformat(), name, cook)
    board.people = [dict(p) for p in PEOPLE]
    for person, text, days in REMEMBER:
        board.save_remember({"person": person, "text": text, "days": days})
    board.add_free(TEXTS[0], (monday + timedelta(days=21)).isoformat(), (monday + timedelta(days=25)).isoformat(), people=["alex"], source="skolerute")
    board.save_stop({k: v for k, v in STOP.items() if k != "source"}, "entur")
    for kind, day, weeks in (("rest", 4, 2), ("mat", 4, 1), ("papir", 11, 4), ("plast", 9, 4)):
        board.save_waste_plan({"kind": kind, "first": (monday + timedelta(days=day)).isoformat(), "weeks": weeks})
    board.add_message(now, TEXTS[1], TEXTS[2], 3)
    for title, who, walk, bring, driver in TRIPS:
        board.trips[f"{title.casefold()}|{','.join(who)}"] = {"walk": walk, "bring": list(bring), "need": True, "usual": {"who": driver} if driver else None}


DETAILS = {
    "Fotball": {"place": "Fjellhaug idrettspark, bane 2", "notes": "Leggskinn og vannflaske.\nOppmøte ti minutter før."},
    "Tannlege": {"place": "Storgata 12, Demobyen", "notes": "Andre etasje. Ta med ID."},
    "Football": {"place": "Hillside Park, pitch 2", "notes": "Shin pads and a water bottle.\nBe there ten minutes early."},
    "Fodbold": {"place": "Bakkeparken, bane 2", "notes": "Benskinner og drikkedunk.\nMød ti minutter før."},
    "Tandlæge": {"place": "Storegade 12, Demobyen", "notes": "Anden sal. Husk sundhedskort."},
    "Dentist": {"place": "12 High Street, Demotown", "notes": "Second floor. Bring ID."},
}


def events(now: datetime, monday: date) -> list[dict]:
    out = []
    for n, (day, a, b, title, people) in enumerate(WEEK):
        at = datetime.combine(monday + timedelta(days=day), datetime.min.time(), now.tzinfo)
        out.append({"id": f"{monday}-{n}", "title": title, "all_day": False, "people": people, "start": (at + timedelta(hours=a)).isoformat(), "end": (at + timedelta(hours=b)).isoformat(), **DETAILS.get(title, {})})
    return out


def weather(now: datetime) -> dict:
    sky = {8: ("fog", 8), 10: ("cloudy", 10), 12: ("partlycloudy", 13), 14: ("sunny", 15), 16: ("partlycloudy", 14), 18: ("rainy", 12), 20: ("rainy", 10), 21: ("cloudy", 10)}
    hours = []
    for day in (0, 1):
        for h in range(24):
            c, t = sky[max((k for k in sky if k <= h), default=8)]
            at = datetime.combine(now.date() + timedelta(days=day), datetime.min.time(), now.tzinfo) + timedelta(hours=h)
            hours.append({"time": at.isoformat(), "temperature": t + day, "condition": c if day == 0 else ("sunny" if 9 < h < 19 else "partlycloudy")})
    return {"now": {"temperature": 14, "condition": "partlycloudy"}, "hours": hours}


# avganger: minutter fra nå
STOP = {"source": "entur", "stop": "demo", "name": "Fjordgata", "walk": 5}
LINES = (("4", "Sentrum", "a", 9, 12), ("4", "Løkka", "b", 17, 12), ("31", "Fjellhaug via Skolen", "a", 12, 20), ("12", "Havna", "a", 26, 15))


def departures(now: datetime) -> list[dict]:
    out = []
    for line, to, way, first, every in LINES:
        for n in range(8):
            plan = (now + timedelta(minutes=first + n * every)).replace(second=0, microsecond=0)
            late = 3 if line == "31" and n == 0 else 0
            out.append({"route": f"{line}|{way}", "line": line, "to": to, "mode": "trikk" if line == "12" else "buss", "at": (plan + timedelta(minutes=late)).isoformat(), "plan": plan.isoformat(), "live": n < 3, "off": line == "4" and way == "b" and n == 1, "track": "1" if way == "a" else "2"})
    return sorted(out, key=lambda d: d["at"])


HILLS = (("#f6c89a", "#8c6f9c", "#4b4470", "#ffe7b0"), ("#9fd3ea", "#5f9e6a", "#2f6b4a", "#fff3b8"), ("#c9d9e4", "#8ea6b8", "#eef3f6", "#ffffff"), ("#27305f", "#1b2247", "#0f1430", "#f4efd2"), ("#f2a37c", "#b0584f", "#5d2f45", "#ffd98a"))


def picture(n: int) -> str:
    """Et tegnet landskap, så demoen ikke trenger ekte bilder."""
    sky, far, near, sun = HILLS[n % len(HILLS)]
    w, h = (900, 1200) if n == 3 else (1600, 1200)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{sky}"/><circle cx="{w * .7}" cy="{h * .3}" r="90" fill="{sun}"/>'
            f'<path d="M0 {h * .62}L{w * .22} {h * .36}L{w * .4} {h * .58}L{w * .62} {h * .33}L{w} {h * .64}V{h}H0z" fill="{far}"/><path d="M0 {h * .74}C{w * .3} {h * .6} {w * .6} {h * .86} {w} {h * .68}V{h}H0z" fill="{near}"/></svg>')

ENGLISH = {
    "Vannflaske": "Water bottle", "Leggskinn": "Shin pads", "Badetøy": "Swimwear", "Håndkle": "Towel", "Lys i gangen": "Hall light", "Kjøkkenet": "Kitchen",
    "Mamma": "Mum", "Pappa": "Dad", "Bestefar": "Grandad", "Jobb": "Work", "Trening": "Practice", "Fiskegrateng": "Fish pie", "Kjøttkaker": "Meatballs", "Pannekaker": "Pancakes", "Laks og ris": "Salmon and rice", "Tomatsuppe": "Tomato soup",
    "Kor": "Choir", "Fotball": "Football", "Tannlege": "Dentist", "Bokklubb": "Book club", "Svømming": "Swimming", "Kamp på Løkka": "Match at the park", "Bursdag hos Ella": "Ella's birthday party", "Tur til hytta": "Trip to the cabin",
    "Blåbærtoppen": "Blueberry Hill", "Fjellhaug skole": "Hillside School", "Gymtøy": "Gym kit", "Leksebok": "Homework book", "Regntøy": "Rain gear", "Fotballsko": "Football boots", "Høstferie": "Autumn break",
    "Farmor kommer på besøk lørdag": "Grandma is visiting on Saturday", "Fjordgata": "Bridge Street", "Sentrum": "City centre", "Løkka": "Riverside", "Fjellhaug via Skolen": "Hillside via School", "Havna": "Harbour",
    "Gulrøtter": "Carrots", "Poteter": "Potatoes", "Tacolefser": "Tortillas", "Kjøttdeig": "Mince", "Mais": "Sweetcorn", "Rømme": "Sour cream", "Paprika": "Peppers", "Lasagneplater": "Lasagne sheets", "Hakkede tomater": "Chopped tomatoes", "Melk": "Milk",
    "Ertestuing": "Peas", "Egg": "Eggs", "Pizzabunn": "Pizza base", "Ost": "Cheese", "Skinke": "Ham", "Laks": "Salmon", "Ris": "Rice", "Brokkoli": "Broccoli", "Makaroni": "Macaroni",
    "2 l melk": "2 l milk", "Brød": "Bread", "Bananer": "Bananas", "Kaffe": "Coffee", "Dopapir": "Toilet paper", "Norvegia": "Cheddar", "4 yoghurt naturell": "4 plain yoghurt", "Tannkrem": "Toothpaste", "Kattemat": "Cat food", "500 g kjøttdeig": "500 g mince",
    "kjøttdeig": "mince", "Smør": "Butter", "Tomater": "Tomatoes", "Pålegg": "Ham", "Vaskemiddel": "Laundry detergent", "Potetgull": "Crisps", "Vannflaska også!": "The water bottle too!", "Skattejakten på Måkeøya": "Treasure on Gull Island",
    "Mate katten": "Feed the cat", "En skje i skåla.": "One spoon in the bowl.", "Dyr": "Pets", "skole": "School", "stasjon": "Station", "Demobyen": "Demo Town",
}


DANISH = {
    "Vannflaske": "Drikkedunk", "Leggskinn": "Benskinner", "Badetøy": "Badetøj", "Håndkle": "Håndklæde", "Lys i gangen": "Lys i gangen", "Kjøkkenet": "Køkkenet",
    "Mamma": "Mor", "Pappa": "Far", "Bestefar": "Bedstefar", "Jobb": "Arbejde", "Trening": "Træning", "Fiskegrateng": "Fiskefrikadeller", "Kjøttkaker": "Frikadeller", "Pannekaker": "Pandekager", "Laks og ris": "Laks og ris", "Tomatsuppe": "Tomatsuppe", "Taco": "Tacos",
    "Fotball": "Fodbold", "Tannlege": "Tandlæge", "Bokklubb": "Bogklub", "Svømming": "Svømning", "Kamp på Løkka": "Kamp i parken", "Bursdag hos Ella": "Fødselsdag hos Ella", "Tur til hytta": "Tur i skoven",
    "Blåbærtoppen": "Blåbærhuset", "Fjellhaug skole": "Bakkeskolen", "Gymtøy": "Idrætstøj", "Leksebok": "Lektiebog", "Regntøy": "Regntøj", "Fotballsko": "Fodboldstøvler", "Høstferie": "Efterårsferie",
    "Farmor kommer på besøk lørdag": "Farmor kommer på besøg lørdag", "Fjordgata": "Havnegade", "Sentrum": "Centrum", "Løkka": "Parken", "Fjellhaug via Skolen": "Bakken via Skolen", "Havna": "Havnen",
    "Gulrøtter": "Gulerødder", "Poteter": "Kartofler", "Tacolefser": "Tortillas", "Kjøttdeig": "Hakket oksekød", "Mais": "Majs", "Rømme": "Creme fraiche", "Paprika": "Peberfrugt", "Lasagneplater": "Lasagneplader", "Hakkede tomater": "Hakkede tomater", "Melk": "Mælk",
    "Ertestuing": "Ærter", "Egg": "Æg", "Pizzabunn": "Pizzabund", "Ost": "Ost", "Skinke": "Skinke", "Brokkoli": "Broccoli", "Makaroni": "Makaroni",
    "2 l melk": "2 l mælk", "Brød": "Rugbrød", "Bananer": "Bananer", "Dopapir": "Toiletpapir", "Norvegia": "Skiveost", "4 yoghurt naturell": "4 yoghurt naturel", "Tannkrem": "Tandpasta", "Kattemat": "Kattemad", "500 g kjøttdeig": "500 g hakket oksekød",
    "kjøttdeig": "hakket oksekød", "Smør": "Smør", "Tomater": "Tomater", "Pålegg": "Pålæg", "Vaskemiddel": "Vaskemiddel", "Potetgull": "Chips", "Vannflaska også!": "Også drikkedunken!", "Skattejakten på Måkeøya": "Skattejagten på Mågeøen",
    "Mate katten": "Fodre katten", "En skje i skåla.": "Én skefuld i skålen.", "Dyr": "Dyr", "skole": "Skole", "stasjon": "Station", "Demobyen": "Demobyen",
}


def told_in(lang):
    """Den samme familien, på et annet språk."""
    words = {"en": ENGLISH, "da": DANISH}.get(lang, {} if lang == "nb" else ENGLISH)

    def tell(value):
        if isinstance(value, str):
            return words.get(value, value)
        if isinstance(value, dict):
            return {tell(k): tell(v) for k, v in value.items()}
        return type(value)(tell(v) for v in value) if isinstance(value, (list, tuple)) else value
    return tell


def speak(lang: str) -> None:
    tell = told_in(lang)
    for name in ("PEOPLE", "MORE", "AWAY", "DISHES", "DINNERS", "WEEK", "STOP", "LINES", "REMEMBER", "TRIPS", "TEXTS"):
        globals()[name] = tell(globals()[name])

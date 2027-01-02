"""Oppdiktet innhold til tavla i demoen: kalender, vær, middager, handleliste, huskeliste og beskjeder."""
from __future__ import annotations

from datetime import date, datetime, timedelta
import sys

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

if "--mangler" in sys.argv:  # i morgen mangler sjåfør og middag
    WEEK.append((4, 18, 18.75, "Svømming", ["sam"]))
    DINNERS = (*DINNERS[:4], (None, None), *DINNERS[5:])

# Andre uker har det faste, og noe eget. Uker fra nå: ukedag, fra, til, tittel, personer
ONCE = ("Jobb", "Kor", "Fotball", "Svømming")
OTHER = {-3: [(5, 10, 14, "Loppemarked", ["mamma", "pappa", "alex", "sam"])], -2: [(2, 18, 19.5, "Foreldremøte", ["mamma", "alex"]), (5, 19, 21.5, "Kino", ["mamma", "pappa"])], -1: [(5, 10, 14, "Loppemarked", ["mamma", "pappa", "alex", "sam"])],
         1: [(4, 17, 18, "Frisør", ["sam"]), (5, 12, 17, "Farmor på besøk", ["mamma", "pappa", "alex", "sam"])], 2: [(6, 13, 15, "Kamp på Løkka", ["alex", "pappa"])]}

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
    board.save_plan("alex", monday.isoformat(), 1, now.date())
    board.save_plan("sam", monday.isoformat(), 1, now.date())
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
    out, off = [], (monday - now.date() + timedelta(days=now.weekday())).days // 7
    for n, (day, a, b, title, people) in enumerate(WEEK if not off else [x for x in WEEK if x[3] in ONCE] + OTHER.get(off, [])):
        at = datetime.combine(monday + timedelta(days=day), datetime.min.time(), now.tzinfo)
        out.append({"id": f"{monday}-{n}", "title": title, "all_day": False, "people": people, "start": (at + timedelta(hours=a)).isoformat(), "end": (at + timedelta(hours=b)).isoformat(), **DETAILS.get(title, {})})
    return out


def weather(now: datetime) -> dict:
    sky = {0: ("cloudy", 9, 0), 8: ("fog", 8, 0), 10: ("cloudy", 10, 0), 12: ("partlycloudy", 13, 0), 14: ("partlycloudy", 14, 0), 16: ("partlycloudy", 14, 0), 17: ("cloudy", 13, 0), 18: ("rainy", 12, .8), 19: ("rainy", 12, 1.4), 20: ("rainy", 11, 1.1), 21: ("rainy", 10, .5), 22: ("cloudy", 10, 0)}
    hours = []
    for n in range(48):
        at = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=n)
        c, t, rain = sky[max(k for k in sky if k <= at.hour)]
        if at.date() != now.date():
            c, t, rain = ("sunny" if 9 < at.hour < 19 else "partlycloudy"), t + 1, 0
        hours.append({"time": at.isoformat(), "temperature": t, "condition": c, "rain": rain, "chance": None, "wind": {"speed": 4, "unit": "m/s"}})
    ahead = (("rainy", 14, 8, 3.8), ("sunny", 16, 9, 0), ("partlycloudy", 16, 8, 0), ("rainy", 13, 9, 4.1), ("rainy", 12, 8, 6.2), ("partlycloudy", 12, 6, 0), ("sunny", 13, 5, 0))
    return {"now": {"temperature": 14, "condition": "partlycloudy", "wind": {"speed": 4, "unit": "m/s"}}, "hours": hours, "warm": False, "rain_unit": "mm",
            "days": [{"date": (now.date() + timedelta(days=n)).isoformat(), "condition": c, "high": a, "low": b, "rain": r} for n, (c, a, b, r) in enumerate(ahead)]}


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


def dashboard(name: str) -> str:
    """Et oppdiktet dashbord, så demoen kan vise hvordan et eget dashbord ser ut i Styring."""
    cards = "".join(f'<button onclick="this.className=this.className?\'\':\'on\'"><i></i><b>{x}</b></button>' for x in ("Taklys", "Leselampe", "Benklys", "Ytterdør", "Garasjeport", "Varmepumpe", "Utelys", "Høyttaler"))
    return f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{name}</title><style>body{{margin:0;background:#f3f5f9;font:16px/1.3 Roboto,Arial,sans-serif;color:#1c1f26}}header{{background:#fff;padding:18px 24px;font-size:20px;border-bottom:1px solid #dde1e8}}main{{padding:16px;max-width:1000px}}
button{{width:calc(50% - 12px);margin:6px;padding:16px;border:1px solid #dde1e8;border-radius:12px;background:#fff;text-align:left;font:inherit}}i{{display:inline-block;width:28px;height:28px;border-radius:50%;background:#a9afbb;vertical-align:middle;margin-right:12px}}.on i{{background:#f9b23c}}p{{height:900px}}</style><header>{name}</header><main>{cards}<p></p></main>"""


def picture(n: int) -> str:
    """Et tegnet landskap, så demoen ikke trenger ekte bilder."""
    sky, far, near, sun = HILLS[n % len(HILLS)]
    w, h = (900, 1200) if n == 3 else (1600, 1200)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{sky}"/><circle cx="{w * .7}" cy="{h * .3}" r="90" fill="{sun}"/>'
            f'<path d="M0 {h * .62}L{w * .22} {h * .36}L{w * .4} {h * .58}L{w * .62} {h * .33}L{w} {h * .64}V{h}H0z" fill="{far}"/><path d="M0 {h * .74}C{w * .3} {h * .6} {w * .6} {h * .86} {w} {h * .68}V{h}H0z" fill="{near}"/></svg>')

PLAN = {
    "nb": {"alex": ("Ukeplan 5B", "Uke 38", ("Mandag", "Tirsdag", "Onsdag", "Torsdag", "Fredag"), (("Norsk", "Matte", "Engelsk", "Norsk", "Matte"), ("Norsk", "Matte", "Gym", "Naturfag", "Kunst"), ("Matte", "KRLE", "Gym", "Matte", "Kunst"), ("Samfunn", "Engelsk", "Norsk", "Musikk", "Klassens time")),
                    "Lekser", ("Til tirsdag: Les side 24 til 27 høyt for en voksen.", "Til onsdag: Husk gymtøy. Øv på gangetabellen for 7.", "Til torsdag: Skriv fem setninger om noe du liker.", "Til fredag: Lever leksebok. Ta med en ting til kunst."), "Beskjeder", ("Torsdag går vi på tur til Blåbærtoppen. Ta med sekk, matpakke og varme klær.", "Foreldremøte onsdag kl. 18.")),
           "sam": ("Ukeplan Maurtua", "Uke 38", ("Mandag", "Tirsdag", "Onsdag", "Torsdag", "Fredag"), (("Lek ute", "Maling", "Turdag", "Musikk", "Lek ute"), ("Lesestund", "Gymsal", "Bål", "Lek ute", "Baking")), "Ta med", ("Onsdag: Sekk med matpakke, drikke og sitteunderlag.", "Fredag: Et bilde av noe dere gjorde i sommer."), "Beskjeder", ("Husk ekstra skift og regntøy.",))},
    "en": {"alex": ("Weekly plan 5B", "Week 38", ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday"), (("English", "Maths", "French", "English", "Maths"), ("English", "Maths", "PE", "Science", "Art"), ("Maths", "History", "PE", "Maths", "Art"), ("Geography", "French", "English", "Music", "Class time")),
                    "Homework", ("For Tuesday: Read pages 24 to 27 aloud to an adult.", "For Wednesday: Bring your gym kit. Practise the 7 times table.", "For Thursday: Write five sentences about something you like.", "For Friday: Hand in your homework book. Bring one thing for art."), "Messages", ("On Thursday we are walking to Blueberry Hill. Bring a bag, lunch and warm clothes.", "Parents' evening on Wednesday at 6 pm.")),
           "sam": ("Weekly plan, Ladybirds", "Week 38", ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday"), (("Outdoor play", "Painting", "Day trip", "Music", "Outdoor play"), ("Story time", "Gym", "Campfire", "Outdoor play", "Baking")), "Bring", ("Wednesday: A bag with lunch, a drink and a seat pad.", "Friday: A picture of something you did this summer."), "Messages", ("Remember spare clothes and rain gear.",))},
    "da": {"alex": ("Ugeplan 5B", "Uge 38", ("Mandag", "Tirsdag", "Onsdag", "Torsdag", "Fredag"), (("Dansk", "Matematik", "Engelsk", "Dansk", "Matematik"), ("Dansk", "Matematik", "Idræt", "Natur/teknik", "Billedkunst"), ("Matematik", "Historie", "Idræt", "Matematik", "Billedkunst"), ("Kristendom", "Engelsk", "Dansk", "Musik", "Klassens tid")),
                    "Lektier", ("Til tirsdag: Læs side 24 til 27 højt for en voksen.", "Til onsdag: Husk idrætstøj. Øv 7-tabellen.", "Til torsdag: Skriv fem sætninger om noget, du kan lide.", "Til fredag: Aflever lektiebogen. Tag en ting med til billedkunst."), "Beskeder", ("Torsdag går vi tur til Blåbærhuset. Tag taske, madpakke og varmt tøj med.", "Forældremøde onsdag kl. 18.")),
           "sam": ("Ugeplan Mariehønen", "Uge 38", ("Mandag", "Tirsdag", "Onsdag", "Torsdag", "Fredag"), (("Leg ude", "Maling", "Turdag", "Musik", "Leg ude"), ("Højtlæsning", "Gymnastiksal", "Bål", "Leg ude", "Bagning")), "Tag med", ("Onsdag: Taske med madpakke, drikkelse og siddeunderlag.", "Fredag: Et billede af noget, I lavede i sommer."), "Beskeder", ("Husk skiftetøj og regntøj.",))},
}


def week_plan(person: str, lang: str) -> str:
    """En oppdiktet ukeplan i A4, slik skolen gjerne lager dem."""
    title, week, days, rows, h1, work, h2, notes = PLAN.get(lang, PLAN["en"])[person]
    out = [f'<text x="70" y="120" font-size="54" font-weight="700">{title}</text><text x="1170" y="120" font-size="40" text-anchor="end">{week}</text>']
    for i, day in enumerate(days):
        out.append(f'<rect x="{70 + i * 220}" y="165" width="220" height="62" fill="#2f6f8f"/><text x="{180 + i * 220}" y="206" font-size="27" font-weight="700" fill="#fff" text-anchor="middle">{day}</text>')
        out += [f'<rect x="{70 + i * 220}" y="{227 + n * 84}" width="220" height="84" fill="{"#eef4f7" if n % 2 else "#fff"}" stroke="#9db4c0"/><text x="{180 + i * 220}" y="{279 + n * 84}" font-size="26" text-anchor="middle">{row[i]}</text>' for n, row in enumerate(rows)]
    y = 227 + len(rows) * 84 + 90
    for head, lines in ((h1, work), (h2, notes)):
        out.append(f'<text x="70" y="{y}" font-size="36" font-weight="700" fill="#2f6f8f">{head}</text>')
        for line in lines:
            y += 58
            out.append(f'<circle cx="82" cy="{y - 9}" r="6" fill="#2f6f8f"/><text x="104" y="{y}" font-size="27">{line}</text>')
        y += 100
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="1754" viewBox="0 0 1240 1754" font-family="Arial, sans-serif" fill="#1d2a30"><rect width="1240" height="1754" fill="#fff"/>{"".join(out)}</svg>'


ENGLISH = {
    "Bestille time til bilen": "Book the car in", "Vanne plantene": "Water the plants", "Handle til middag": "Shop for dinner", "Svare på lappen fra skolen": "Answer the school letter", "Skifte på sengene": "Change the beds", "Vaske badet": "Clean the bathroom", "Skifte lyspære på badet": "Change the bathroom bulb", "Pumpe syklene": "Pump up the bikes", "Støvsuge oppe": "Hoover upstairs", "Vaske bilen": "Wash the car", "Tørketrommelen": "The tumble dryer",
    "Stue": "Living room", "Alle lys i stua": "All living room lights", "Leselampe": "Reading light", "Boddør": "Shed door", "Ruter status LED": "Router status LED", "Kjøkken": "Kitchen", "Gang": "Hallway", "Bad": "Bathroom", "Soverom": "Bedroom", "Hage": "Garden", "Kontor": "Office", "Vaskerom": "Laundry", "Toalett": "Toilet", "Hovedsoverom": "Main bedroom", "Taklys": "Ceiling light", "Nattbord": "Bedside", "Pult": "Desk", "Vegglampe": "Wall light", "Hylle": "Shelf", "Benk": "Counter", "Vindu": "Window", "Speil": "Mirror", "Hagelys": "Garden light", "Inngang": "Entrance", "Varmepumpe": "Heat pump", "Gulvvarme": "Floor heating", "Panelovn": "Heater", "Høyttaler": "Speaker", "Kjøkkenradio": "Kitchen radio", "Kveldsmusikk": "Evening music", "Terrassedør": "Patio door", "Ytterdør": "Front door", "Garasjeport": "Garage door", "Rullegardin": "Blind", "Kaffetrakter": "Coffee maker", "Lader": "Charger", "Andre etasje": "Upstairs", "Første etasje": "Downstairs",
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
    "Loppemarked": "Flea market", "Foreldremøte": "Parents' evening", "Kino": "Cinema", "Frisør": "Hairdresser", "Farmor på besøk": "Grandma visiting",
}


DANISH = {
    "Bestille time til bilen": "Bestille tid til bilen", "Vanne plantene": "Vande planterne", "Handle til middag": "Handle til aftensmaden", "Svare på lappen fra skolen": "Svare på sedlen fra skolen", "Skifte på sengene": "Skifte sengetøj", "Vaske badet": "Gøre badeværelset rent", "Skifte lyspære på badet": "Skifte pære på badeværelset", "Pumpe syklene": "Pumpe cyklerne", "Støvsuge oppe": "Støvsuge ovenpå", "Vaske bilen": "Vaske bilen", "Tørketrommelen": "Tørretumbleren",
    "Stue": "Stue", "Alle lys i stua": "Alt lys i stuen", "Leselampe": "Læselampe", "Boddør": "Skurdør", "Ruter status LED": "Router status LED", "Kjøkken": "Køkken", "Gang": "Entré", "Bad": "Bad", "Soverom": "Soveværelse", "Hage": "Have", "Kontor": "Kontor", "Vaskerom": "Bryggers", "Toalett": "Toilet", "Hovedsoverom": "Stort værelse", "Taklys": "Loftslampe", "Nattbord": "Natbord", "Pult": "Skrivebord", "Vegglampe": "Væglampe", "Hylle": "Hylde", "Benk": "Køkkenbord", "Vindu": "Vindue", "Speil": "Spejl", "Hagelys": "Havelys", "Inngang": "Indgang", "Varmepumpe": "Varmepumpe", "Gulvvarme": "Gulvvarme", "Panelovn": "Panelovn", "Høyttaler": "Højttaler", "Kjøkkenradio": "Køkkenradio", "Kveldsmusikk": "Aftenmusik", "Terrassedør": "Terrassedør", "Ytterdør": "Hoveddør", "Garasjeport": "Garageport", "Rullegardin": "Rullegardin", "Kaffetrakter": "Kaffemaskine", "Lader": "Oplader", "Andre etasje": "Første sal", "Første etasje": "Stuen",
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
    "Loppemarked": "Loppemarked", "Foreldremøte": "Forældremøde", "Kino": "Biograf", "Frisør": "Frisør", "Farmor på besøk": "Farmor på besøg",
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
    for name in ("PEOPLE", "MORE", "AWAY", "DISHES", "DINNERS", "WEEK", "ONCE", "OTHER", "STOP", "LINES", "REMEMBER", "TRIPS", "TEXTS", "HOUSE", "WASHING"):
        globals()[name] = tell(globals()[name])


# Egne oppskrifter, skrevet til demoen. Den første hører til torsdagen. Den andre kommer når noen limer inn en lenke.
RECIPES = {"nb": ("""Fiskegrateng
4 porsjoner
Ingredienser
600 g torsk
250 g makaroni
4 gulrøtter
Til sausen:
3 ss smør
4 ss hvetemel
6 dl melk
3 egg
1 ts salt
150 g revet ost
Slik gjør du
Sett ovnen på 200 grader, og kok makaronien i 8 minutter.
Smelt smøret i en kjele og rør inn melet. Spe med melken, litt om gangen, og la sausen småkoke i 5 minutter mens du rører.
Ta kjelen av varmen. Rør inn eggeplommene og salt. Pisk eggehvitene stive og vend dem inn til slutt.
Legg torsk i biter og makaroni i en smurt form, hell over sausen og dryss på ost.
Stek midt i ovnen i 35 minutter, til toppen er gyllen. Server med revne gulrøtter.""", """Tomatpasta med basilikum
4 porsjoner
Ingredienser
400 g pasta
2 bokser hakkede tomater
1 løk
2 fedd hvitløk
2 ss olivenolje
1 bunt basilikum
100 g parmesan
Slik gjør du
Kok pastaen i 10 minutter i godt saltet vann.
Hakk løk og hvitløk, og stek dem blanke i olje.
Ha i tomatene og la sausen småkoke i 10 minutter.
Vend inn pasta og basilikum, og riv over parmesan."""), "en": ("""Fish pie
4 servings
Ingredients
600 g cod
800 g potatoes
4 carrots
For the sauce:
3 tbsp butter
4 tbsp flour
600 ml milk
1 tsp salt
150 g grated cheese
Method
Heat the oven to 200 degrees and boil the potatoes for 20 minutes.
Melt the butter in a pan and stir in the flour. Add the milk a little at a time, and let the sauce simmer for 5 minutes while you stir.
Put the cod in pieces in a dish and pour over the sauce.
Mash the potatoes, spread them on top and sprinkle with cheese.
Bake for 35 minutes, until the top is golden. Serve with grated carrots.""", """Tomato pasta with basil
4 servings
Ingredients
400 g pasta
2 cans chopped tomatoes
1 onion
2 cloves garlic
2 tbsp olive oil
1 bunch basil
100 g parmesan
Method
Boil the pasta for 10 minutes in salted water.
Chop the onion and garlic, and fry them gently in oil.
Add the tomatoes and let the sauce simmer for 10 minutes.
Stir in the pasta and basil, and grate over the parmesan."""), "da": ("""Fiskefrikadeller
4 portioner
Ingredienser
600 g torsk
1 løg
2 æg
4 spsk hvedemel
1 dl mælk
1 tsk salt
3 spsk smør
Til servering:
800 g kartofler
4 gulerødder
Sådan gør du
Kog kartoflerne i 20 minutter.
Hak torsken fint, og rør den med salt, æg, mel, mælk og revet løg.
Lad farsen hvile i 15 minutter på køl.
Form frikadeller med en ske, og steg dem i smør i 4 minutter på hver side.
Servér med kartofler og revne gulerødder.""", """Tomatpasta med basilikum
4 portioner
Ingredienser
400 g pasta
2 dåser hakkede tomater
1 løg
2 fed hvidløg
2 spsk olivenolie
1 bundt basilikum
100 g parmesan
Sådan gør du
Kog pastaen i 10 minutter i letsaltet vand.
Hak løg og hvidløg, og steg dem blanke i olie.
Kom tomaterne i, og lad saucen simre i 10 minutter.
Vend pasta og basilikum i, og riv parmesan over.""")}


# To ekte oppskrifter, så det går an å prøve å lime inn en lenke. Varene er de samme som på siden, stegene er skrevet kort av oss.
LINKS = ({"match": "matprat.no/oppskrifter/familien/spagetti-bolognese", "minutes": 40, "plate": 2, "text": """Spagetti Bolognese
4 porsjoner
Ingredienser
400 g karbonadedeig
2 ss margarin eller olje til steking
1 stk. finhakket gulrot
1 stk. finhakket løk
2 stk. finhakket stilkselleri (stangselleri)
2 ss tomatpuré
1 boks hermetiske tomater
2 dl kjøttbuljong (utblandet)
1 ts salt
0,5 ts pepper
0,25 ts malt muskat
0,5 ts sukker
400 g fullkornspagetti
Slik gjør du
Brun kjøttet i to omganger.
Bland inn grønnsakene, tomatene og buljongen.
La sausen småkoke i 15 minutter, og smak til.
Kok pastaen, og server."""},
         {"match": "meny.no/oppskrifter/fisk/laks-i-form", "minutes": 15, "plate": 3, "text": """Laks i form
4 porsjoner
Ingredienser
750 g laksefilet
fiskekrydder
400 g grønnsaker
1 pose urtesaus til fisk
600 g poteter
litt sitronsaft
Slik gjør du
Varm ovnen til 200 grader, og kok potetene.
Krydre laksen, og legg den i en form.
Ha over grønnsaker og saus.
Stek i 20 minutter, og server med sitron."""})


def plate(n: int) -> str:
    """Et tegnet bilde av maten."""
    if n == 2:
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="710" viewBox="0 0 1000 710"><rect width="1000" height="710" fill="#8fbf9f"/><circle cx="500" cy="355" r="255" fill="#fffdf6"/><circle cx="500" cy="355" r="200" fill="#efe6d2"/>'
                '<g stroke="#eec35a" stroke-width="26" fill="none" stroke-linecap="round"><path d="M340 380c10-150 310-160 322-10 4 130-300 140-300 20 0-100 236-110 240-4"/><path d="M350 420c60 90 240 90 300-10M380 300c50-70 190-80 250-6"/></g>'
                '<path d="M405 350c-10-70 50-96 96-86 60-20 110 30 100 84 16 60-50 92-100 78-60 14-104-30-96-76z" fill="#a5432a"/><g fill="#c65a38"><circle cx="455" cy="325" r="17"/><circle cx="520" cy="305" r="15"/><circle cx="560" cy="355" r="18"/><circle cx="490" cy="375" r="19"/><circle cx="530" cy="400" r="12"/></g><path d="M480 330c10-46 56-46 66-28-10 28-38 42-66 28zM522 342c36-24 66 0 62 18-28 12-52 6-62-18z" fill="#4c9a57"/></svg>')
    if n == 3:
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="710" viewBox="0 0 1000 710"><rect width="1000" height="710" fill="#f2c879"/><rect x="190" y="170" width="620" height="380" rx="80" fill="#2f6f83"/><rect x="222" y="202" width="556" height="316" rx="56" fill="#f7f1df"/>'
                '<g fill="#5fa65a"><circle cx="280" cy="260" r="26"/><circle cx="318" cy="244" r="24"/><circle cx="300" cy="284" r="24"/><circle cx="700" cy="456" r="26"/><circle cx="736" cy="438" r="22"/><circle cx="716" cy="478" r="22"/></g><g fill="#f08a3c"><circle cx="720" cy="262" r="24"/><circle cx="672" cy="246" r="20"/><circle cx="286" cy="464" r="24"/><circle cx="336" cy="482" r="20"/></g>'
                '<g><path d="M330 330c60-60 300-70 370-6 14 50-20 100-70 104-90 10-200 10-270-14-34-20-44-56-30-84z" fill="#f4886a"/><path d="M400 312q30 50 0 104M470 300q32 56 0 126M545 298q32 56 0 128M620 306q26 50 0 114" stroke="#fbc0aa" stroke-width="12" fill="none" stroke-linecap="round"/></g><g><circle cx="520" cy="350" r="46" fill="#ffd94a"/><circle cx="520" cy="350" r="36" fill="#fff0a3"/><path d="M520 316v68M486 350h68M496 326l48 48M544 326l-48 48" stroke="#ffd94a" stroke-width="6"/></g></svg>')
    food = ('<rect x="230" y="190" width="540" height="330" rx="60" fill="#c9693c"/><rect x="262" y="222" width="476" height="266" rx="40" fill="#f3cf7a"/><path d="M290 300q60-50 120 0t120 0 120 0 70 0M290 380q60-50 120 0t120 0 120 0 70 0M300 448q60-40 120 0t120 0 120 0" stroke="#d99a3d" stroke-width="16" fill="none" stroke-linecap="round"/><g fill="#5d9e54"><circle cx="360" cy="342" r="10"/><circle cx="520" cy="420" r="10"/><circle cx="640" cy="340" r="10"/><circle cx="470" cy="262" r="10"/></g>' if n == 0 else
            '<circle cx="500" cy="355" r="250" fill="#fffdf6"/><circle cx="500" cy="355" r="190" fill="#efe6d2"/><path d="M370 360c20-130 240-130 262-6 18 110-250 120-240 18 10-80 190-84 196-2 4 62-140 62-140 6" stroke="#edc65b" stroke-width="30" fill="none" stroke-linecap="round"/><path d="M420 330q80-70 170 6-20 80-100 70-80-10-70-76z" fill="#c8402b"/><path d="M480 320c10-50 60-50 70-30-10 30-40 44-70 30zM520 350c40-30 76 0 70 20-30 14-60 6-70-20z" fill="#3f8a4c"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="710" viewBox="0 0 1000 710"><rect width="1000" height="710" fill="{"#7fb6b0" if n == 0 else "#e9b872"}"/>{food}</svg>'

# Oppgavene til de voksne: hvem, hva, dager fram, hver uke, gjort
ADULT = [("mamma", "Bestille time til bilen", 0, False, False), ("mamma", "Vanne plantene", 0, True, True), (None, "Handle til middag", 0, False, False), ("mamma", "Svare på lappen fra skolen", 2, False, False), ("mamma", "Skifte på sengene", 3, True, False),
         ("pappa", "Vaske badet", 0, True, True), ("pappa", "Skifte lyspære på badet", 0, False, False), ("pappa", "Pumpe syklene", 1, False, False), ("pappa", "Støvsuge oppe", 3, True, False), (None, "Vaske bilen", 4, False, False)]
ADULT_DONE = [(7, 8, 5, "mamma", "Vanne plantene"), (6, 11, 10, "pappa", "Vaske bilen"), (4, 18, 20, "mamma", "Skifte på sengene"), (1, 17, 5, "pappa", "Handle til middag"), (1, 19, 30, "mamma", "Støvsuge oppe")]  # dager siden, klokka, hvem og hva
STANDS = {"sensor.vaskemaskin_effekt": "vaskerom", "sensor.torketrommel_effekt": "vaskerom", "binary_sensor.oppvaskmaskin": "kjokken"}  # rommet maskinen står i
HOUSE = [("sensor.vaskemaskin_effekt", "Vaskemaskin effekt", "2", "W", "power"), ("binary_sensor.oppvaskmaskin", "Oppvaskmaskin", "off", None, "running"), ("sensor.torketrommel_effekt", "Tørketrommel effekt", "0", "W", "power"),
         ("sensor.stue_effekt", "Stua effekt", "140", "W", "power"), ("binary_sensor.kattedo_full", "Kattedoen full", "off", None, "problem"), ("input_boolean.gjester", "Vi får gjester", "off", None, None)]
WASHING = ("Vaskemaskinen", "Henge opp klesvasken", "Heng det pent, så slipper vi å stryke.")
LUNCHBOX = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 520"><rect width="800" height="520" fill="#d9c7a3"/><path d="M0 360h800v160H0z" fill="#b99b6b"/><rect x="190" y="170" width="420" height="240" rx="34" fill="#2f7f8f"/><rect x="214" y="194" width="372" height="192" rx="22" fill="#e9f3f2"/><path d="M400 194v192M214 290h186" stroke="#c4d6d6" stroke-width="8"/>'
            '<path d="M640 120l60 40-40 190-66-14z" fill="#7fb7d8"/><rect x="644" y="96" width="52" height="34" rx="8" transform="rotate(12 670 113)" fill="#e8674b"/></svg>')
ENGLISH.update({"Eksempel": "Example", "Vaskemaskin effekt": "Washing machine power", "Oppvaskmaskin": "Dishwasher", "Tørketrommel effekt": "Tumble dryer power", "Stua effekt": "Living room power", "Kattedoen full": "Litter box full", "Vi får gjester": "Guests are coming",
                "Vaskemaskinen": "The washing machine", "Oppvaskmaskinen": "The dishwasher", "Henge opp klesvasken": "Hang up the washing", "Heng det pent, så slipper vi å stryke.": "Hang it neatly and we won't have to iron."})
DANISH.update({"Eksempel": "Eksempel", "Vaskemaskin effekt": "Vaskemaskine effekt", "Oppvaskmaskin": "Opvaskemaskine", "Tørketrommel effekt": "Tørretumbler effekt", "Stua effekt": "Stuen effekt", "Kattedoen full": "Kattebakken er fuld", "Vi får gjester": "Vi får gæster",
               "Vaskemaskinen": "Vaskemaskinen", "Oppvaskmaskinen": "Opvaskemaskinen", "Henge opp klesvasken": "Hænge vasketøj op", "Heng det pent, så slipper vi å stryke.": "Hæng det pænt, så slipper vi for at stryge."})


def house_things() -> tuple[list[dict], list[dict]]:
    """Områdene og tingene i det oppdiktede huset, slik hub.py leser dem fra Home Assistant."""
    up, down = "Andre etasje", "Første etasje"
    areas = [{"id": i, "name": n, "floor": f, "level": lv, "temperature": t, "humidity": h} for i, n, f, lv, t, h in (
        ("soverom", "Soverom", up, 2, 18, None), ("alex", "Alex", up, 2, 20.5, None), ("sam", "Sam", up, 2, 21, None), ("stue", "Stue", down, 1, 21.5, 34), ("kjokken", "Kjøkken", down, 1, 22, None),
        ("gang", "Gang", down, 1, 19.5, None), ("bad", "Bad", down, 1, 24, 58), ("vaskerom", "Vaskerom", down, 1, 20, None), ("hage", "Hage", "Ute", 0, 9, None))]
    dim, onoff = {"supported_color_modes": ["brightness"]}, {"supported_color_modes": ["onoff"]}

    def x(ident, area, name, state, **a):
        return {"id": ident, "domain": ident.split(".")[0], "area": area, "name": name, "state": state, "attributes": a}
    things = [
        x("light.soverom_tak", "soverom", "Taklys", "off", **dim), x("light.soverom_natt", "soverom", "Nattbord", "off", **dim), x("light.alex_tak", "alex", "Taklys", "off", **dim), x("light.alex_pult", "alex", "Pult", "on", brightness=102, **dim),
        x("light.sam_tak", "sam", "Taklys", "off", **dim), x("light.stue_tak", "stue", "Taklys", "on", brightness=204, **dim), x("light.stue_vegg", "stue", "Vegglampe", "on", brightness=115, supported_color_modes=["color_temp", "xy"], min_color_temp_kelvin=2000, max_color_temp_kelvin=6500, color_temp_kelvin=2700, rgb_color=(255, 176, 96)), x("light.stue_hylle", "stue", "Hylle", "on", **onoff),
        x("light.kjokken_tak", "kjokken", "Taklys", "on", brightness=153, **dim), x("light.kjokken_benk", "kjokken", "Benk", "on", brightness=153, **dim), x("light.kjokken_vindu", "kjokken", "Vindu", "off", **onoff), x("light.gang", "gang", "Taklys", "off", **dim),
        x("light.vaskerom", "vaskerom", "Taklys", "on", **onoff),
        x("light.bad", "bad", "Speil", "on", **onoff), x("light.hage", "hage", "Hagelys", "on", **onoff), x("light.port", "hage", "Inngang", "off", **onoff),
        x("climate.stue", "stue", "Varmepumpe", "heat", temperature=22, current_temperature=21.5, min_temp=10, max_temp=30, target_temp_step=.5, hvac_action="heating"), x("climate.bad", "bad", "Gulvvarme", "heat", temperature=24, current_temperature=24, min_temp=5, max_temp=30, hvac_action="idle"),
        x("climate.sam", "sam", "Panelovn", "heat", temperature=20, current_temperature=21, min_temp=5, max_temp=30, hvac_action="idle"),
        x("media_player.stue", "stue", "Høyttaler", "playing", media_title="Kveldsmusikk", volume_level=.25, supported_features=1 | 4 | 16 | 32), x("media_player.kjokken", "kjokken", "Kjøkkenradio", "idle", supported_features=1 | 4 | 16 | 32 | 16384),
        x("lock.stue", "stue", "Terrassedør", "locked"), x("lock.gang", "gang", "Ytterdør", "locked"), x("cover.garasje", "hage", "Garasjeport", "closed", device_class="garage"), x("cover.soverom", "soverom", "Rullegardin", "open", device_class="shutter"),
        x("binary_sensor.sam", "sam", "Vindu", "on", device_class="window"), x("switch.kaffe", "kjokken", "Kaffetrakter", "off"), x("switch.lader", "gang", "Lader", "off")]
    return areas, things


def adult_things() -> tuple[list[dict], list[dict], list[dict]]:
    """Resten av huset, som bare Hjemmesentral bruker: følere, brytere, kameraer, og det som ikke hører hjemme på et dashbord."""
    def x(ident, area, name, state, kind=None, device=None, **a):
        return {"id": ident, "domain": ident.split(".")[0], "area": area, "name": name, "state": state, "attributes": {"device_class": kind, **a}, "device": device}
    more = [x("sensor.co2", "stue", "CO2", "612", "carbon_dioxide"), x("binary_sensor.stue_bev", "stue", "Bevegelse", "on", "motion"), x("binary_sensor.gang_bev", "gang", "Bevegelse", "off", "motion"), x("binary_sensor.stue_royk", "stue", "Røykvarsler", "off", "smoke"),
            x("binary_sensor.gang_royk", "gang", "Røykvarsler", "off", "smoke"), x("binary_sensor.vann", "bad", "Vannsensor", "off", "moisture"), x("sensor.kjoleskap", "kjokken", "Kjøleskap temperatur", "4.1", "temperature"), x("sensor.stue_temp", "stue", "Temperatur", "21.4", "temperature", "d1"),
            x("light.ruter", "gang", "Ruter status LED", "on", supported_color_modes=["onoff"]), x("light.stue_alle", "stue", "Alle lys i stua", "on", entity_id=["light.stue_tak", "light.stue_vegg", "light.stue_hylle"], supported_color_modes=["brightness"], brightness=150),
            x("media_player.tv", "stue", "TV", "on", "tv", supported_features=1 | 4), x("light.borte", "soverom", "Leselampe", "unavailable", supported_color_modes=["brightness"]), x("binary_sensor.bod", "hage", "Boddør", "on", "door")]
    loose = [x("light.ny", None, "Ny lampe", "off", supported_color_modes=["brightness"]), x("lock.bod", None, "Hengelås bod", "locked")]
    technical = [x("sensor.dor_batteri", "gang", "Dørsensor batteri", "9", "battery", "d9"), x("sensor.vindu_batteri", "sam", "Vindu batteri", "84", "battery", "d8")]
    return more, loose, technical


CAMERAS = [("camera.inngang", "Inngang"), ("camera.hage", "Hagen")]


def camera_picture(n: int) -> str:
    """Et oppdiktet kamerabilde."""
    night = ("#1d2b3f", "#33475f", "#e8eef4") if n else ("#24364d", "#3d5570", "#dfe8ef")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360"><rect width="640" height="360" fill="{night[0]}"/><circle cx="{520 - n * 380}" cy="70" r="26" fill="#f4efda"/><path d="M0 190L120 110L250 190L380 90L520 190L640 130V360H0z" fill="{night[1]}"/><path d="M0 230Q320 200 640 236V360H0z" fill="{night[2]}"/>'
            f'<rect x="{250 + n * 120}" y="140" width="130" height="110" fill="#7c3328"/><path d="M{238 + n * 120} 146l77-52 77 52z" fill="#dfe8ef"/><rect x="{276 + n * 120}" y="176" width="30" height="30" fill="#ffe08a"/><rect x="{330 + n * 120}" y="184" width="32" height="66" fill="#33211c"/></svg>')

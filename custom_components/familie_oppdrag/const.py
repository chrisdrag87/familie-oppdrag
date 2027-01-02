"""Konstanter for Familie-oppdrag."""
DOMAIN = "familie_oppdrag"
VERSION = "0.8.8"
STORAGE_KEY = "familie_oppdrag"
STORAGE_VERSION = 1
HISTORY_DIR = "familie_oppdrag"
EVENT_NAME = "familie_oppdrag_event"
WARN_MINUTES = 10

# Felles for familien (valgene til integrasjonen)
CONF_ADULTS = "adults"
CONF_PARENTS = "parent_user_ids"
CONF_NOTIFY = "notify_services"
CONF_LANGUAGE = "language"  # mangler i oppsett fra før 0.6.0, og de er norske
AUTO = "auto"

# Familietavla (også i valgene)
STORAGE_BOARD = "familie_oppdrag.tavle"
CONF_BOARD = "board"
CONF_CALENDARS = "calendars"
CONF_PRIVATE = "private_calendars"
CONF_WASTE = "waste_calendars"
CONF_WASTE_SENSORS = "waste_sensors"
CONF_WEATHER = "weather"
CONF_SHOPPING = "shopping_list"
CONF_DINNER_TIME = "dinner_time"
CONF_MEALIE = "mealie"  # oppsettet i Mealie-integrasjonen som middagene hentes fra

# Ett barn er én underoppføring av denne typen
SUBENTRY_CHILD = "barn"
FIRST_CHILD = "1"  # det første barnet. Bruker filene og sensornavnene fra før det var flere
CONF_CHILD = "child_name"
CONF_CHILD_NOTIFY = "child_notify_service"
CONF_SCREEN_TIME = "screen_time"

# En skjerm er en underoppføring av denne typen
SUBENTRY_SCREEN = "skjerm"
CONF_NAME = "name"
CONF_KIND = "kind"
CONF_CHILDREN = "children"  # nøklene til barna som bruker skjermen. Tom = alle
CONF_FREE = "free"  # gratistiden kan brukes her
CONF_OWN = "own_automation"  # familien har laget en egen automasjon som stopper skjermen
CONF_DEVICE = "device"
CONF_STOP = "stop_entities"
CONF_REVERSE = "reverse"
CONF_WAKE = "wake"
CONF_GUARD = "guard"

NINTENDO, PS5, PS4, XBOX, APPLETV, TV, PC, MOBILE, OTHER = "nintendo", "ps5", "ps4", "xbox", "appletv", "tv", "pc", "mobil", "annet"
KINDS = {
    NINTENDO: "Nintendo Switch", PS5: "PlayStation 5", PS4: "PlayStation 4", XBOX: "Xbox", APPLETV: "Apple TV", TV: "TV", PC: "PC",
    MOBILE: "Mobil eller nettbrett", OTHER: "Annet",
}
# Disse velges som én enhet, og integrasjonen finner selv det den skal styre. Resten velges som entiteter.
KIND_INTEGRATIONS = {
    NINTENDO: ("nintendo_parental_controls",), PS5: ("mqtt",), PS4: ("ps4", "mqtt"), XBOX: ("xbox",), APPLETV: ("apple_tv",),
}
STOP_DOMAINS = ["switch", "input_boolean", "media_player", "remote", "light", "fan", "button", "input_button", "script", "scene"]

# Før 0.5.0 var skjermene faste. id-ene brukes fortsatt i historikken og sensorene.
LEGACY_SCREENS = {
    "switch": (NINTENDO, "Nintendo Switch"), "ps5": (PS5, "PlayStation 5"), "pc": (PC, "PC"), "iphone": (MOBILE, "iPhone"),
    "appletv": (APPLETV, "Apple TV"),
}
LEGACY_AUTOMATIC = ["switch", "appletv"]
LEGACY_FREE = ["appletv"]

# Reglene til hvert barn: nøkkel -> (minst, mest, trinn, enhet)
MONEY_NUMBERS = {
    "money_day_cap": (0, 1000, 5, "kr"), "money_week_cap": (0, 5000, 10, "kr"), "book_bonus_kr": (0, 1000, 5, "kr"),
}
MONEY_SWITCHES = ("weekend_tasks_give_money",)
TIME_NUMBERS = {
    "free_minutes_weekday": (0, 600, 5, "min"), "free_minutes_weekend": (0, 600, 5, "min"),
    "daily_max_weekday": (0, 900, 5, "min"), "daily_max_weekend": (0, 900, 5, "min"),
    "carryover_max_per_day": (0, 300, 5, "min"), "carryover_bank_max": (0, 600, 5, "min"), "carryover_expiry_days": (1, 31, 1, "dager"),
}
TIME_SWITCHES = ("weekend_tasks_give_minutes",)
RULE_KEYS = (*MONEY_NUMBERS, *MONEY_SWITCHES, *TIME_NUMBERS, *TIME_SWITCHES, CONF_SCREEN_TIME)
CHILD_KEYS = (*RULE_KEYS, CONF_CHILD, CONF_CHILD_NOTIFY)

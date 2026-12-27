"""Konstanter for Familie-oppdrag."""
DOMAIN = "familie_oppdrag"
VERSION = "0.4.1"
STORAGE_KEY = "familie_oppdrag"
STORAGE_VERSION = 1
HISTORY_DIR = "familie_oppdrag"
HISTORY_FILE = "historikk.jsonl"
EVENT_NAME = "familie_oppdrag_event"
CONF_PARENTS = "parent_user_ids"
CONF_NOTIFY = "notify_services"
CONF_CHILD = "child_name"
CONF_ADULTS = "adults"
CONF_CHILD_NOTIFY = "child_notify_service"
CONF_AUTOMATIC = "automatic_devices"
DEFAULT_CHILD = "Barnet"
WARN_MINUTES = 10

DEVICES = {"switch": "Nintendo Switch", "ps5": "PlayStation 5", "pc": "PC", "iphone": "iPhone", "appletv": "Apple TV"}
# Oppsett fra før 0.4.0 har ikke valgt hvilke enheter huset stopper selv. De beholder det som gjaldt da.
LEGACY_AUTOMATIC = ["switch", "appletv"]
# Regler som kan endres i valgene til integrasjonen: nøkkel -> (minst, mest, trinn, enhet)
RULE_NUMBERS = {
    "free_minutes_weekday": (0, 600, 5, "min"), "free_minutes_weekend": (0, 600, 5, "min"),
    "daily_max_weekday": (0, 900, 5, "min"), "daily_max_weekend": (0, 900, 5, "min"),
    "money_day_cap": (0, 1000, 5, "kr"), "money_week_cap": (0, 5000, 10, "kr"), "book_bonus_kr": (0, 1000, 5, "kr"),
    "carryover_max_per_day": (0, 300, 5, "min"), "carryover_bank_max": (0, 600, 5, "min"), "carryover_expiry_days": (1, 31, 1, "dager"),
}
RULE_SWITCHES = ("weekend_tasks_give_minutes", "weekend_tasks_give_money")
RULE_LISTS = ("devices", "free_devices")
RULE_KEYS = (*RULE_NUMBERS, *RULE_SWITCHES, *RULE_LISTS)

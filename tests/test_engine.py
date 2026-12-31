import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "familie_oppdrag"))
from datetime import datetime, timedelta, timezone
import pytest
from functools import partial
from zoneinfo import ZoneInfo

from engine import Engine as Motor, EngineError

Engine = partial(Motor, tz=ZoneInfo("Europe/Oslo"))

UTC = timezone.utc
TUE = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)      # tirsdag 11:00 Oslo
SAT = datetime(2026, 12, 5, 10, 0, tzinfo=UTC)

def do(e, now, tid, sid):
    e.submit_task(now, sid, tid)
    return e.approve_task(now, sid, "pappa")

def test_start_weekday():
    s = Engine().summary(TUE)
    assert s["remaining_minutes"] == 20 and s["kr_week_total"] == 0

def test_approve_gives_minutes_and_money():
    e = Engine(); ev = do(e, TUE, "matpakke", "a")
    assert ev["minutes"] == 10 and ev["kr_paid"] == 5
    s = e.summary(TUE)
    assert s["remaining_minutes"] == 30 and s["kr_today"] == 5

def test_no_reward_before_approval():
    e = Engine(); e.submit_task(TUE, "a", "matpakke")
    assert e.summary(TUE)["remaining_minutes"] == 20 and e.summary(TUE)["kr_today"] == 0

def test_day_cap_20kr_still_gives_minutes():
    e = Engine()
    ids = ["matpakke", "matboks", "dekke_bord", "re_seng", "sopla"]
    evs = [do(e, TUE, t, "s" + t) for t in ids]
    assert [x["kr_paid"] for x in evs] == [5, 5, 5, 5, 0]
    assert evs[-1]["minutes"] == 15
    assert e.summary(TUE)["kr_today"] == 20

def test_week_cap_100():
    e = Engine(); total = 0
    for i in range(5):
        day = datetime(2026, 11, 30 + i, 10, 0, tzinfo=UTC) if i == 0 else datetime(2026, 12, i, 10, 0, tzinfo=UTC)
        for t in ["matpakke", "matboks", "dekke_bord", "re_seng", "sopla"]:
            total += do(e, day, t, f"{i}{t}")["kr_paid"]
    assert total == 100
    assert e.summary(datetime(2026, 12, 4, 12, 0, tzinfo=UTC))["kr_week_total"] == 100

def test_double_approval_blocked():
    e = Engine(); e.submit_task(TUE, "a", "matpakke"); e.approve_task(TUE, "a", "pappa")
    with pytest.raises(EngineError) as x: e.approve_task(TUE, "a", "mamma")
    assert x.value.code == "allerede_behandlet"

def test_double_submit_same_sid_idempotent():
    e = Engine(); a = e.submit_task(TUE, "a", "matpakke"); b = e.submit_task(TUE, "a", "matpakke")
    assert a["id"] == b["id"] and len([v for v in e.events if v["type"] == "task_submitted"]) == 1

def test_cannot_submit_same_task_twice_a_day():
    e = Engine(); do(e, TUE, "matpakke", "a")
    with pytest.raises(EngineError): e.submit_task(TUE, "b", "matpakke")

def test_reject_then_resubmit_allowed():
    e = Engine(); e.submit_task(TUE, "a", "matpakke"); e.reject_task(TUE, "a", "mamma", "ikke ferdig")
    e.submit_task(TUE, "b", "matpakke")
    assert e.summary(TUE)["remaining_minutes"] == 20

def test_session_escrow_stop_and_expiry():
    e = Engine(); e.start_session(TUE, "appletv", 15)
    assert e.summary(TUE)["remaining_minutes"] == 5
    with pytest.raises(EngineError): e.start_session(TUE, "appletv", 5)
    t5 = TUE + timedelta(minutes=5)
    e.stop_session(t5)
    assert e.summary(t5)["remaining_minutes"] == 15
    e.start_session(t5, "appletv", 15)
    t_after = t5 + timedelta(minutes=20)
    assert e.summary(t_after)["remaining_minutes"] == 0
    assert e.summary(t_after)["active_session"] is None
    ev = e.tick(t_after)
    assert len(ev) == 1 and ev[0]["used_minutes"] == 15 and e.tick(t_after) == []

def test_cannot_exceed_remaining():
    with pytest.raises(EngineError) as x: Engine().start_session(TUE, "appletv", 25)
    assert x.value.code == "ikke_nok_tid"

def test_max_180_cap():
    e = Engine(settings={"daily_max_weekday": 40})
    for t in ["middag_hjelp", "tomme_oppvask", "handle"]:
        do(e, TUE, t, t)
    assert e.summary(TUE)["allowed_minutes"] == 40 and e.summary(TUE)["remaining_minutes"] == 40

def test_weekend_no_money_but_minutes():
    e = Engine(); ev = do(e, SAT, "matpakke", "a")
    assert ev["kr_paid"] == 0 and ev["minutes"] == 10
    assert e.summary(SAT)["kr_week_total"] == 0

def test_carryover_flow_and_cap():
    e = Engine()
    r = e.request_carryover(TUE, 20)
    with pytest.raises(EngineError): e.request_carryover(TUE, 10)   # venter allerede
    e.decide_carryover(TUE, r["rid"], "pappa", True)
    assert e.summary(TUE)["remaining_minutes"] == 0
    wed = TUE + timedelta(days=1)
    s = e.summary(wed)
    assert s["bank_minutes"] == 20 and s["allowed_minutes"] == 40 and s["remaining_minutes"] == 40

def test_carryover_limits():
    e = Engine(settings={"free_minutes_weekday": 120})
    with pytest.raises(EngineError) as x: e.request_carryover(TUE, 35)
    assert x.value.code == "for_mye"
    r = e.request_carryover(TUE, 30); e.decide_carryover(TUE, r["rid"], "c", True)
    wed = TUE + timedelta(days=1)
    r2 = e.request_carryover(wed, 30); e.decide_carryover(wed, r2["rid"], "c", True)
    thu = wed + timedelta(days=1)
    with pytest.raises(EngineError) as y: e.request_carryover(thu, 5)
    assert y.value.code == "banken_full"

def test_bank_expires_and_is_drawn_fifo():
    e = Engine(); r = e.request_carryover(TUE, 20); e.decide_carryover(TUE, r["rid"], "c", True)
    wed = TUE + timedelta(days=1)
    e.start_session(wed, "appletv", 40)
    e.tick(wed + timedelta(minutes=60))
    thu = TUE + timedelta(days=2)
    assert e.summary(thu)["bank_minutes"] == 0 and e.summary(thu)["remaining_minutes"] == 20
    e2 = Engine(); r = e2.request_carryover(TUE, 20); e2.decide_carryover(TUE, r["rid"], "c", True)
    later = TUE + timedelta(days=9)
    assert e2.summary(later)["bank_minutes"] == 0

def test_book_bonus_outside_cap_and_duplicates():
    e = Engine()
    b = e.submit_book(TUE, "Ronja Røverdatter"); e.decide_book(TUE, b["bid"], "c", True)
    s = e.summary(TUE); assert s["kr_week_books"] == 50 and s["remaining_minutes"] == 20
    b2 = e.submit_book(TUE, "ronja  røverdatter!")
    assert b2["duplicate"] is True
    with pytest.raises(EngineError) as x: e.decide_book(TUE, b2["bid"], "c", True)
    assert x.value.code == "duplikat"
    e.decide_book(TUE, b2["bid"], "c", True, override=True)
    assert e.summary(TUE)["kr_week_books"] == 100

def test_payout():
    e = Engine(); do(e, TUE, "matpakke", "a")
    ev = e.mark_payout(TUE, "pappa"); assert ev["amount"] == 5
    with pytest.raises(EngineError): e.mark_payout(TUE, "pappa")

def test_local_day_boundary_winter():
    e = Engine()
    late = datetime(2026, 12, 1, 22, 30, tzinfo=UTC)    # 23:30 Oslo, tirsdag
    after = datetime(2026, 12, 1, 23, 30, tzinfo=UTC)   # 00:30 Oslo, onsdag
    do(e, late, "matpakke", "a")
    assert e.summary(late)["kr_today"] == 5 and e.summary(after)["kr_today"] == 0

def test_dst_week_boundary_is_local_monday():
    e = Engine()
    sun_night = datetime(2026, 10, 25, 22, 30, tzinfo=UTC)  # søndag natt, DST-slutt i Oslo (23:30 lokal CET)
    assert e.week_start(e.local_date(sun_night)).isoformat() == "2026-10-19"

def test_event_log_is_append_only_and_replayable():
    e = Engine(); do(e, TUE, "matpakke", "a"); do(e, TUE, "matboks", "b")
    snap = e.summary(TUE)
    e2 = Engine(tasks=e.tasks, events=list(e.events))
    assert e2.summary(TUE) == snap

def test_task_admin():
    e = Engine(); e.upsert_task(TUE, {"name": "Vanne blomster", "minutes": 5, "kr": 2}, "mamma")
    assert "vanne_blomster" in e.tasks
    e.upsert_task(TUE, {"id": "vanne_blomster", "name": "Vanne blomster", "active": False}, "mamma")
    assert all(t["id"] != "vanne_blomster" for t in e.task_list(TUE))
    e.delete_task(TUE, "vanne_blomster", "mamma"); assert "vanne_blomster" not in e.tasks


def test_reset_clears_everything_but_keeps_log():
    e = Engine(); do(e, TUE, "matpakke", "a"); e.submit_task(TUE, "b", "re_seng")
    e.start_session(TUE, "appletv", 15)
    n = len(e.events)
    e.reset_all(TUE, "pappa")
    s = e.summary(TUE)
    assert s["remaining_minutes"] == 20 and s["kr_week_total"] == 0 and s["active_session"] is None
    assert e.submissions(TUE, "venter") == []
    assert len(e.events) == n + 1          # loggen beholdes, kun én ny hendelse

def test_after_reset_new_work_counts_and_tasks_can_be_redone():
    e = Engine(); do(e, TUE, "matpakke", "a"); e.reset_all(TUE, "pappa")
    ev = do(e, TUE + timedelta(minutes=1), "matpakke", "c")
    assert ev["kr_paid"] == 5
    assert e.summary(TUE + timedelta(minutes=1))["kr_today"] == 5


def test_free_minutes_any_whole_number():
    e = Engine(); ev = e.start_session(TUE, "appletv", 7)
    assert ev["minutes"] == 7
    e2 = Engine()
    with pytest.raises(EngineError) as x: e2.start_session(TUE, "appletv", 0)
    assert x.value.code == "ugyldig_tid"


def test_bonus_adds_time_beyond_daily_max_and_validates():
    e = Engine()
    before = e.summary(TUE)["remaining_minutes"]
    e.grant_bonus(TUE, 30, "hjalp til", "pappa")
    s = e.summary(TUE)
    assert s["bonus_minutes"] == 30 and s["remaining_minutes"] == before + 30
    for bad in (0, 3, 7, 125):
        with pytest.raises(EngineError):
            e.grant_bonus(TUE, bad, "", "pappa")


def test_bonus_only_counts_today_and_reset_clears():
    e = Engine()
    e.grant_bonus(TUE, 20, "", "pappa")
    assert e.summary(TUE + timedelta(days=1))["bonus_minutes"] == 0
    e.reset_all(TUE, "pappa")
    assert e.summary(TUE)["bonus_minutes"] == 0


def test_bonus_can_be_used_in_session():
    e = Engine()
    rem = e.summary(TUE)["remaining_minutes"]
    e.grant_bonus(TUE, 15, "", "pappa")
    e.start_session(TUE, "appletv", rem + 15)


def test_gratistid_kun_appletv():
    e = Engine()
    s = e.summary(TUE)
    assert s["remaining_minutes"] == 20 and s["free_left_minutes"] == 20
    assert s["remaining_by_device"]["appletv"] == 20 and s["remaining_by_device"]["ps5"] == 0
    with pytest.raises(EngineError) as ex:
        e.start_session(TUE, "ps5", 10)
    assert ex.value.code == "gratis_kun_appletv"
    e.start_session(TUE, "appletv", 20)


def test_opptjent_tid_gjelder_ps5():
    e = Engine()
    do(e, TUE, "middag_hjelp", "a")          # +20 min opptjent
    s = e.summary(TUE)
    assert s["remaining_minutes"] == 40
    assert s["remaining_by_device"]["ps5"] == 20 and s["remaining_by_device"]["appletv"] == 40
    e.start_session(TUE, "ps5", 20)


def test_gratis_brukt_pa_appletv_trekker_ikke_fra_ps5():
    e = Engine()
    do(e, TUE, "middag_hjelp", "a")
    e.start_session(TUE, "appletv", 20)
    s = e.summary(TUE + timedelta(minutes=21))
    assert s["remaining_minutes"] == 20 and s["free_left_minutes"] == 0
    assert s["remaining_by_device"]["ps5"] == 20


# ---------- uten skjermtid ----------
def test_uten_skjermtid_gir_oppdrag_bare_penger():
    e = Engine(settings={"screen_time": False})
    e.submit_task(TUE, "a", "tomme_oppvask")
    ev = e.approve_task(TUE, "a", "pappa")
    assert ev["minutes"] == 0 and ev["kr_paid"] == 5
    s = e.summary(TUE)
    assert s["earned_minutes"] == 0 and s["screen_time"] is False


def test_uten_skjermtid_er_okter_sparing_og_bonus_stengt():
    e = Engine(settings={"screen_time": False})
    for call in (lambda: e.start_session(TUE, "appletv", 5), lambda: e.request_carryover(TUE, 5), lambda: e.grant_bonus(TUE, 15, "", "pappa")):
        with pytest.raises(EngineError) as x:
            call()
        assert x.value.code == "uten_skjermtid"


def test_skjermtid_kan_slas_pa_senere():
    e = Engine(settings={"screen_time": False})
    e.submit_task(TUE, "a", "matpakke")
    e.approve_task(TUE, "a", "pappa")
    later = Engine(tasks=e.tasks, settings={"screen_time": True}, events=e.events)
    assert later.summary(TUE)["remaining_minutes"] == 20  # bare gratistiden, ikke minutter fra før


def test_the_day_follows_the_home_and_not_oslo():
    """En familie i New York får ny dag ved midnatt hos seg, og ikke klokka 18."""
    e = Motor(tz=ZoneInfo("America/New_York"), settings={"timezone": "Europe/Oslo"})  # gamle lagrede valg skal ikke telle
    assert "timezone" not in e.settings
    before, after = datetime(2026, 12, 2, 4, 30, tzinfo=UTC), datetime(2026, 12, 2, 5, 30, tzinfo=UTC)  # 23:30 og 00:30 i New York
    evening = datetime(2026, 12, 1, 23, 30, tzinfo=UTC)  # 18:30 i New York, og onsdag i Oslo
    do(e, evening, "matpakke", "a")
    assert e.summary(before)["kr_today"] == 5 and e.summary(after)["kr_today"] == 0
    assert e.local_date(datetime(2026, 12, 5, 2, 0, tzinfo=UTC)).weekday() == 4  # fortsatt fredag, ikke helg

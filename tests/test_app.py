import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DIETCOACH_DATA", str(tmp_path))
    from dietcoach import ai, db, server

    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    monkeypatch.setattr(db, "PHOTO_DIR", tmp_path / "photos")
    calls = []

    def fake_meal(context, photo, on_numbers=None):
        calls.append((context, photo))
        scale = 0.5 if context.get("correction") else 1
        out = {"is_food": True, "title_zh": "雞腿便當", "title_en": "Chicken bento",
                "confidence": "medium", "assumptions_zh": "", "assumptions_en": "",
                "advice_zh": "不錯", "advice_en": "Nice",
                "items": [
                    {"name_zh": "白飯", "name_en": "Rice", "portion_zh": "1碗", "portion_en": "1 bowl",
                     "grams": 200, "kcal": 260 * scale, "carbs_g": 57 * scale, "protein_g": 5, "fat_g": 0.5},
                    {"name_zh": "雞腿", "name_en": "Chicken leg", "portion_zh": "1支", "portion_en": "1",
                     "grams": 150, "kcal": 300, "carbs_g": 0, "protein_g": 30, "fat_g": 20}]}
        if on_numbers:
            on_numbers({k: v for k, v in out.items() if k not in ("assumptions_zh", "assumptions_en", "advice_zh", "advice_en")})
        return out

    monkeypatch.setattr(ai, "analyze_meal", fake_meal)
    monkeypatch.setattr(ai, "review_day", lambda ctx: {
        k: (["a"] if v["type"] == "array" else "x") for k, v in ai.REVIEW_SCHEMA["properties"].items()})
    monkeypatch.setattr(ai, "review_week", lambda ctx: calls.append((ctx, None)) or {
        k: (["a"] if v["type"] == "array" else "x") for k, v in ai.WEEK_SCHEMA["properties"].items()})

    def fake_suggest(context, menu):
        calls.append((context, menu))
        assert menu is None or menu.exists()
        return {"intro_zh": "還剩不少", "intro_en": "Plenty left", "options": [
            {"name_zh": "雞胸沙拉", "name_en": "Chicken salad", "portion_zh": "1盒", "portion_en": "1 box",
             "kcal": 300, "carbs_g": 10, "protein_g": 35, "fat_g": 12, "why_zh": "補蛋白質", "why_en": "Protein"}]}

    monkeypatch.setattr(ai, "suggest_next", fake_suggest)
    # run jobs inline so the tests are deterministic
    monkeypatch.setattr(server.pool, "submit", lambda fn, *a: fn(*a))
    with TestClient(server.app) as c:
        c.calls = calls
        yield c


def jpeg():
    buf = io.BytesIO()
    Image.new("RGB", (64, 48), "orange").save(buf, "JPEG")
    return buf.getvalue()


PROFILE = dict(sex="male", birth_year=1996, height_cm=175, weight_kg=72, activity="light",
               goal="lose", conditions="", preferences="")


def test_targets_math():
    from dietcoach.nutrition import targets
    t = targets(PROFILE, 2026)
    # Mifflin: 720 + 1093.75 - 150 + 5 = 1668.75; x1.375 = 2294.5; x0.8 = 1835.6
    assert t["bmr"] == 1669 and t["tdee"] == 2295 and t["kcal"] == 1840
    assert t["protein_g"] == round(72 * 2.2)
    assert t["fat_g"] == round(1840 * 0.25 / 9)
    assert abs(t["carbs_g"] * 4 + t["protein_g"] * 4 + t["fat_g"] * 9 - t["kcal"]) < 12

    maint = targets({**PROFILE, "goal": "maintain"}, 2026)
    assert maint["protein_g"] == round(72 * 1.8)
    assert maint["fat_g"] == round(maint["kcal"] * 0.28 / 9)

    gain = targets({**PROFILE, "goal": "gain"}, 2026)
    assert gain["protein_g"] == round(72 * 2.0)
    assert gain["fat_g"] == round(gain["kcal"] * 0.28 / 9)

    assert targets(None, 2026) is None
    floor = targets({**PROFILE, "sex": "female", "weight_kg": 40, "height_cm": 150, "activity": "sedentary"}, 2026)
    assert floor["kcal"] == 1200


def test_profile_roundtrip(client):
    assert client.get("/api/profile").json() == {"profile": None, "targets": None}
    r = client.put("/api/profile", json=PROFILE)
    assert r.status_code == 200 and r.json()["targets"]["kcal"] > 1000
    assert client.put("/api/profile", json={**PROFILE, "height_cm": 5}).status_code == 422


def test_meal_flow(client):
    r = client.post("/api/meals", data={"eaten_at": "2026-11-16T12:30", "meal_type": "lunch", "note": "少飯"},
                    files={"photo": ("m.jpg", jpeg(), "image/jpeg")})
    assert r.status_code == 201
    meal = client.get(f"/api/meals/{r.json()['id']}").json()
    assert meal["status"] == "done" and meal["kcal"] == 560 and meal["protein_g"] == 35
    assert client.get(meal["thumb_url"]).status_code == 200
    ctx, photo = client.calls[-1]
    assert ctx["note"] == "少飯" and photo.exists() and ctx["eaten_today_before_this_meal"]["kcal"] == 0

    day = client.get("/api/day/2026-11-16").json()
    assert day["totals"]["kcal"] == 560 and len(day["meals"]) == 1 and day["review"] is None

    r = client.post(f"/api/meals/{meal['id']}/reanalyze", json={"correction": "half the rice"})
    assert r.status_code == 200
    ctx, _ = client.calls[-1]
    assert ctx["correction"] == "half the rice" and ctx["previous_estimate"]["items"]
    assert client.get("/api/day/2026-11-16").json()["totals"]["kcal"] == 430

    assert client.post("/api/day/2026-11-16/review", json={}).status_code == 202
    assert client.get("/api/day/2026-11-16").json()["review"]["status"] == "done"

    t = client.get("/api/trend", params={"end": "2026-11-16", "days": 7}).json()
    assert len(t["days"]) == 7 and t["days"][-1]["kcal"] == 430 and t["days"][0]["meals"] == 0

    assert client.delete(f"/api/meals/{meal['id']}").status_code == 204
    assert client.get(meal["thumb_url"]).status_code == 404
    assert client.get("/api/day/2026-11-16").json()["meals"] == []


def test_meal_validation(client):
    post = lambda **d: client.post("/api/meals", data={"eaten_at": "2026-11-16T08:00", "meal_type": "snack", **d})
    assert post().status_code == 400                      # neither photo nor note
    assert post(note="一杯無糖豆漿").status_code == 201      # text only is fine
    assert post(note="x", eaten_at="yesterday").status_code == 400
    bad = client.post("/api/meals", data={"eaten_at": "2026-11-16T08:00", "meal_type": "snack"},
                      files={"photo": ("m.jpg", b"not an image", "image/jpeg")})
    assert bad.status_code == 400
    assert client.get("/api/day/nope").status_code == 400
    assert client.get("/photos/..%2Fdietcoach.db").status_code == 404
    assert client.post("/api/day/2026-01-01/review", json={}).status_code == 400


def test_ai_failure_is_retryable(client, monkeypatch):
    from dietcoach import ai
    def boom(ctx, photo, on_numbers=None):
        raise ai.AIError("timeout")
    monkeypatch.setattr(ai, "analyze_meal", boom)
    r = client.post("/api/meals", data={"eaten_at": "2026-11-16T08:00", "meal_type": "snack", "note": "tea"})
    meal = client.get(f"/api/meals/{r.json()['id']}").json()
    assert meal["status"] == "error" and meal["error"] == "timeout"
    assert client.get("/api/day/2026-11-16").json()["totals"]["kcal"] == 0


def add_meal(client, when="2026-11-16T12:30", **extra):
    r = client.post("/api/meals", data={"eaten_at": when, "meal_type": "lunch", "note": "便當", **extra})
    assert r.status_code == 201
    return client.get(f"/api/meals/{r.json()['id']}").json()


def test_repeat_and_favorites(client):
    r = client.post("/api/meals", data={"eaten_at": "2026-11-16T12:30", "meal_type": "lunch"},
                    files={"photo": ("m.jpg", jpeg(), "image/jpeg")})
    meal = client.get(f"/api/meals/{r.json()['id']}").json()
    assert meal["favorite"] is False and client.get("/api/favorites").json()["meals"] == []
    assert client.patch(f"/api/meals/{meal['id']}", json={"favorite": True}).json()["favorite"] is True
    assert [m["id"] for m in client.get("/api/favorites").json()["meals"]] == [meal["id"]]

    n = len(client.calls)
    r = client.post(f"/api/meals/{meal['id']}/repeat", json={"eaten_at": "2026-11-17T08:10", "meal_type": "breakfast"})
    assert r.status_code == 201 and len(client.calls) == n          # no AI call
    again = r.json()
    assert again["status"] == "done" and again["kcal"] == 560 and again["day"] == "2026-11-17"
    assert again["meal_type"] == "breakfast" and again["favorite"] is False
    assert again["result"]["advice_en"] == "" and again["result"]["items"] == meal["result"]["items"]
    # its own photo copy: deleting the original leaves the repeat intact
    assert again["thumb_url"] != meal["thumb_url"]
    assert client.delete(f"/api/meals/{meal['id']}").status_code == 204
    assert client.get(again["thumb_url"]).status_code == 200
    assert client.get("/api/day/2026-11-17").json()["totals"]["kcal"] == 560
    assert client.post("/api/meals/999/repeat", json={"eaten_at": "2026-11-17T08:10"}).status_code == 404


def test_edit_meal(client):
    meal = add_meal(client)
    url = f"/api/meals/{meal['id']}"
    # half the rice: its numbers halve, the chicken is untouched, totals follow
    out = client.patch(url, json={"items": [{"index": 0, "grams": 100}, {"index": 1, "grams": 150}]}).json()
    rice, chicken = out["result"]["items"]
    assert rice["grams"] == 100 and rice["kcal"] == 130 and rice["carbs_g"] == 28.5 and rice["portion_en"] == ""
    assert chicken == meal["result"]["items"][1] and out["kcal"] == 430 and out["result"]["edited"] is True
    # dropping an item
    out = client.patch(url, json={"items": [{"index": 1, "grams": 150}]}).json()
    assert len(out["result"]["items"]) == 1 and out["kcal"] == 300 and out["protein_g"] == 30
    # moving it to another day and meal
    out = client.patch(url, json={"eaten_at": "2026-11-15T19:00", "meal_type": "dinner"}).json()
    assert out["day"] == "2026-11-15" and out["meal_type"] == "dinner" and out["kcal"] == 300
    assert client.get("/api/day/2026-11-16").json()["meals"] == []
    assert client.get("/api/day/2026-11-15").json()["totals"]["kcal"] == 300
    for bad in ([], [{"index": 5, "grams": 10}], [{"index": 0, "grams": 0}],
                [{"index": 0, "grams": 10}, {"index": 0, "grams": 20}]):
        assert client.patch(url, json={"items": bad}).status_code == 400
    assert client.patch(url, json={"eaten_at": "nope"}).status_code == 400


def test_label_mode(client):
    assert client.post("/api/meals", data={"eaten_at": "2026-11-16T15:00", "meal_type": "snack",
                                           "note": "半包", "kind": "label"}).status_code == 400
    r = client.post("/api/meals", data={"eaten_at": "2026-11-16T15:00", "meal_type": "snack", "note": "半包", "kind": "label"},
                    files={"photo": ("m.jpg", jpeg(), "image/jpeg")})
    assert r.status_code == 201 and r.json()["kind"] == "label"
    assert client.calls[-1][0]["photo_kind"] == "nutrition_label"
    add_meal(client)
    assert "photo_kind" not in client.calls[-1][0]


def test_suggest(client):
    from datetime import date

    from dietcoach.nutrition import targets

    client.put("/api/profile", json=PROFILE)
    expected_targets = targets(PROFILE, date.today().year)
    assert expected_targets is not None
    add_meal(client)
    r = client.post("/api/day/2026-11-16/suggest", data={"now": "2026-11-16T17:00", "request": "在超商"},
                    files={"photo": ("menu.jpg", jpeg(), "image/jpeg")})
    assert r.status_code == 202
    ctx, menu = client.calls[-1]
    assert ctx["remaining"]["kcal"] == expected_targets["kcal"] - 560 and ctx["request"] == "在超商" and ctx["has_menu_photo"]
    assert len(ctx["meals_today"]) == 1 and not menu.exists()      # the menu photo is not kept
    s = client.get("/api/day/2026-11-16").json()["suggestion"]
    assert s["status"] == "done" and s["result"]["options"][0]["protein_g"] == 35 and s["result"]["meals_at"] == 1
    assert client.post("/api/day/2026-11-16/suggest", data={}).status_code == 202   # no photo, no request


def test_week_review(client):
    assert client.post("/api/week/2026-11-16/review").status_code == 400    # nothing logged
    add_meal(client, "2026-11-12T12:00")
    add_meal(client, "2026-11-16T12:00")
    add_meal(client, "2026-11-05T12:00")
    assert client.post("/api/week/2026-11-16/review").status_code == 202
    ctx, _ = client.calls[-1]
    assert [d["day"] for d in ctx["days"]] == [f"2026-11-{n}" for n in range(10, 17)]
    assert ctx["days"][0] == {"day": "2026-11-10", "weekday": "Tuesday", "logged": False}
    assert ctx["days"][2]["totals"]["kcal"] == 560 and len(ctx["days"][6]["meals"]) == 1
    assert ctx["previous_week"] == {"days_logged": 1, "avg_kcal": 560, "avg_carbs_g": 57, "avg_protein_g": 35, "avg_fat_g": 20}
    # still shown for the following days, until a newer one replaces it
    week = client.get("/api/week/2026-11-18").json()["week"]
    assert week["end"] == "2026-11-16" and week["status"] == "done" and week["result"]["patterns_en"] == ["a"]
    assert client.get("/api/trend", params={"end": "2026-11-18"}).json()["week"]["end"] == "2026-11-16"
    assert client.get("/api/week/2026-11-23").json()["week"] is None


def test_weight_check_math():
    from datetime import date, timedelta

    from dietcoach.nutrition import targets, weight_check
    today = date(2026, 11, 17)
    tg = targets(PROFILE, 2026)
    log = lambda *pts: [{"day": (today - timedelta(days=ago)).isoformat(), "kg": kg} for ago, kg in pts]

    assert weight_check(None, None, [], {}, today) is None
    assert weight_check(PROFILE, tg, log((3, 72), (0, 72)), {}, today)["status"] == "need_data"
    assert weight_check(PROFILE, tg, log((40, 75), (3, 72), (0, 72)), {}, today)["status"] == "need_data"  # 40 days ago is out of the window

    # goal is to lose; -0.35 kg/week is inside the band
    ok = weight_check(PROFILE, tg, log((20, 73), (10, 72.5), (0, 72)), {}, today)
    assert ok["status"] == "on_track" and ok["kg_per_week"] == -0.35

    diary = lambda kcal, days=21: {d["day"]: {"kcal": kcal} for d in log(*[(i, 0) for i in range(days)])}
    # flat weight on a fat-loss goal while eating to target: lower it, in steps of 50, at most 200
    flat = weight_check(PROFILE, tg, log((20, 72), (10, 72), (0, 72)), diary(1850), today)
    assert flat["status"] == "adjust" and flat["delta"] == -200 and flat["new_kcal"] == 1640
    # the step is sized to the gap: a muscle-gain goal with flat weight is a smaller miss
    bulk = {**PROFILE, "goal": "gain"}
    small = weight_check(bulk, targets(bulk, 2026), log((20, 72), (10, 72), (0, 72)), diary(2500), today)
    assert small["status"] == "adjust" and small["delta"] == 200 and small["aim_kg_per_week"] == 0.18
    # with a thin diary there is no telling whether the target is to blame
    thin = weight_check(PROFILE, tg, log((20, 72), (10, 72), (0, 72)), diary(1850, 5), today)
    assert thin["status"] == "need_diary" and thin["logged_days"] == 5 and thin["window_days"] == 21
    # and if the diary shows the target was not being met, the target stays
    assert weight_check(PROFILE, tg, log((20, 72), (10, 72), (0, 72)), diary(2300), today)["status"] == "over_target"
    # losing too fast: raise it
    fast = weight_check(PROFILE, tg, log((20, 75), (10, 73.5), (0, 72)), diary(1850), today)
    assert fast["status"] == "adjust" and fast["delta"] == 200
    # an accepted adjustment restarts the clock
    applied = {**PROFILE, "kcal_adjust": -200, "kcal_adjust_day": (today - timedelta(days=5)).isoformat()}
    assert targets(applied, 2026)["kcal"] == 1640 and targets(applied, 2026)["kcal_adjust"] == -200
    assert weight_check(applied, targets(applied, 2026), log((20, 72), (10, 72), (0, 72)), {}, today)["status"] == "need_data"


def test_weight_and_adjust_api(client):
    assert client.post("/api/weight", json={"kg": 71}).status_code == 409
    client.put("/api/profile", json=PROFILE)
    out = client.post("/api/weight", json={"kg": 71.4}).json()
    assert out["profile"]["weight_kg"] == 71.4 and out["weights"][-1]["kg"] == 71.4
    assert out["check"]["status"] == "need_data" and out["check"]["weigh_ins"] == 1
    base = out["targets"]["kcal"]
    out = client.post("/api/targets/adjust", json={"delta": -150}).json()
    assert out["targets"]["kcal"] == base - 150 and out["targets"]["kcal_adjust"] == -150
    # saving the form keeps the correction; changing the goal drops it
    saved = client.put("/api/profile", json={**PROFILE, "weight_kg": 71.4, "preferences": "素"}).json()
    assert saved["targets"]["kcal_adjust"] == -150
    assert client.put("/api/profile", json={**PROFILE, "goal": "maintain"}).json()["targets"]["kcal_adjust"] == 0
    client.post("/api/targets/adjust", json={"delta": 200})
    assert client.post("/api/targets/adjust", json={"reset": True}).json()["targets"]["kcal_adjust"] == 0
    assert client.post("/api/targets/adjust", json={"delta": 250}).status_code == 422


def test_migrates_an_older_diary(tmp_path, monkeypatch):
    import sqlite3

    from dietcoach import db
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    monkeypatch.setattr(db, "PHOTO_DIR", tmp_path / "photos")
    con = sqlite3.connect(tmp_path / "dietcoach.db")
    con.execute("CREATE TABLE meals (id INTEGER PRIMARY KEY AUTOINCREMENT, day TEXT NOT NULL, eaten_at TEXT NOT NULL, "
                "meal_type TEXT NOT NULL, note TEXT NOT NULL DEFAULT '', photo TEXT, status TEXT NOT NULL, error TEXT, "
                "result TEXT, kcal REAL NOT NULL DEFAULT 0, carbs_g REAL NOT NULL DEFAULT 0, "
                "protein_g REAL NOT NULL DEFAULT 0, fat_g REAL NOT NULL DEFAULT 0, "
                "created_at TEXT NOT NULL DEFAULT (datetime('now')))")
    con.execute("INSERT INTO meals(day, eaten_at, meal_type, status) VALUES ('2026-11-16', '2026-11-16T08:00', 'snack', 'error')")
    con.commit()
    con.close()
    db.init()
    db.init()
    meal = db.meal_dict(db.meals_for_day("2026-11-16")[0])
    assert meal["favorite"] is False and meal["kind"] == "meal"


def test_numbers_show_before_the_advice(client, monkeypatch):
    from dietcoach import ai, db
    seen = {}

    def slow(ctx, photo, on_numbers=None):
        early = {"is_food": True, "title_zh": "茶", "title_en": "Tea", "confidence": "high", "items": [
            {"name_zh": "紅茶", "name_en": "Black tea", "portion_zh": "1杯", "portion_en": "1 cup",
             "grams": 500, "kcal": 200, "carbs_g": 50, "protein_g": 0, "fat_g": 0}]}
        on_numbers(early)
        seen["mid"] = [db.meal_dict(r) for r in db.meals_for_day("2026-11-16")], db.day_totals("2026-11-16")
        return {**early, "assumptions_zh": "全糖", "assumptions_en": "Full sugar",
                "advice_zh": "改無糖", "advice_en": "Go sugar-free"}

    monkeypatch.setattr(ai, "analyze_meal", slow)
    r = client.post("/api/meals", data={"eaten_at": "2026-11-16T15:00", "meal_type": "snack", "note": "tea"})
    (mid,), totals = seen["mid"]
    assert mid["status"] == "done" and mid["result"]["pending"] and mid["kcal"] == 200
    assert totals["kcal"] == 200
    meal = client.get(f"/api/meals/{r.json()['id']}").json()
    assert "pending" not in meal["result"] and meal["result"]["advice_en"] == "Go sugar-free"


def test_failed_advice_keeps_early_numbers(client, monkeypatch):
    from dietcoach import ai

    def half(ctx, photo, on_numbers=None):
        on_numbers({"is_food": True, "title_zh": "茶", "title_en": "Tea", "confidence": "high", "items": [
            {"name_zh": "紅茶", "name_en": "Tea", "portion_zh": "", "portion_en": "", "grams": 500,
             "kcal": 200, "carbs_g": 50, "protein_g": 0, "fat_g": 0}]})
        raise ai.AIError("timeout")

    monkeypatch.setattr(ai, "analyze_meal", half)
    r = client.post("/api/meals", data={"eaten_at": "2026-11-16T15:00", "meal_type": "snack", "note": "tea"})
    meal = client.get(f"/api/meals/{r.json()['id']}").json()
    assert meal["status"] == "done" and meal["kcal"] == 200 and "pending" not in meal["result"]


def test_partial_json_prefix():
    from dietcoach import ai
    text = '{"is_food": true, "title_zh": "茶", "items": [{"kcal": 1}], "confidence": "low", "assumptions_zh": "全'
    assert ai._prefix_object(text, ai.MEAL_EARLY_MARKER) == {
        "is_food": True, "title_zh": "茶", "items": [{"kcal": 1}], "confidence": "low"}
    assert ai._prefix_object('{"is_food": true, "items": [{"kc', ai.MEAL_EARLY_MARKER) is None
    assert ai._parse_object('```json\n{"a": 1}\n```') == {"a": 1}


def test_shared_multi_photo_meal(client):
    files = [("photos", (f"d{i}.jpg", jpeg(), "image/jpeg")) for i in range(3)]
    r = client.post(
        "/api/meals",
        data={"eaten_at": "2026-11-16T19:00", "meal_type": "dinner", "note": "4人熱炒", "shared_by": "4"},
        files=files,
    )
    assert r.status_code == 201
    meal = client.get(f"/api/meals/{r.json()['id']}").json()
    assert meal["status"] == "done" and meal["shared_by"] == 4
    assert len(meal["photo_urls"]) == 3 and len(meal["thumb_urls"]) == 3
    assert meal["photo_url"] == meal["photo_urls"][0]
    for url in meal["photo_urls"] + meal["thumb_urls"]:
        assert client.get(url).status_code == 200

    ctx, photos = client.calls[-1]
    assert ctx["photo_count"] == 3 and ctx["shared_by"] == 4
    assert isinstance(photos, list) and len(photos) == 3 and all(p.exists() for p in photos)

    # Repeating a multi-photo shared meal copies all photos and preserves shared_by
    rep = client.post(f"/api/meals/{meal['id']}/repeat", json={"eaten_at": "2026-11-17T19:00"}).json()
    assert rep["shared_by"] == 4 and len(rep["photo_urls"]) == 3
    assert set(rep["photo_urls"]).isdisjoint(set(meal["photo_urls"]))

    # Deleting original removes all 3 original photos without touching the repeat
    assert client.delete(f"/api/meals/{meal['id']}").status_code == 204
    for url in meal["photo_urls"]:
        assert client.get(url).status_code == 404
    for url in rep["photo_urls"]:
        assert client.get(url).status_code == 200

    # Too many photos for one meal -> 400
    too_many = [("photos", (f"x{i}.jpg", jpeg(), "image/jpeg")) for i in range(11)]
    assert client.post("/api/meals", data={"eaten_at": "2026-11-16T19:00", "meal_type": "dinner"}, files=too_many).status_code == 400


def test_merge_existing_meals(client):
    r1 = client.post("/api/meals", data={"eaten_at": "2026-11-16T18:20", "meal_type": "dinner", "note": "前菜"},
                     files={"photo": ("a.jpg", jpeg(), "image/jpeg")})
    r2 = client.post("/api/meals", data={"eaten_at": "2026-11-16T18:40", "meal_type": "dinner", "note": "主菜"},
                     files={"photo": ("b.jpg", jpeg(), "image/jpeg")})
    m1, m2 = r1.json(), r2.json()
    res = client.post("/api/meals/merge", json={"meal_ids": [m2["id"], m1["id"]], "shared_by": 4, "note": "4人印度聚餐"})
    assert res.status_code == 200
    merged = client.get(f"/api/meals/{res.json()['id']}").json()
    assert merged["id"] == m1["id"] and merged["shared_by"] == 4 and merged["note"] == "4人印度聚餐"
    assert len(merged["photo_urls"]) == 2
    for u in merged["photo_urls"]:
        assert client.get(u).status_code == 200
    # Second meal removed, only 1 meal remains on the day
    assert client.get(f"/api/meals/{m2['id']}").status_code == 404
    assert len(client.get("/api/day/2026-11-16").json()["meals"]) == 1
    ctx, photos = client.calls[-1]
    assert ctx["photo_count"] == 2 and ctx["shared_by"] == 4 and len(photos) == 2


def test_agy_backend_default_and_command(tmp_path, monkeypatch):
    import json
    import subprocess

    from dietcoach import ai, db

    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    monkeypatch.setattr(ai, "MODEL", "gemini-4-neon-medium")
    monkeypatch.setattr(ai, "BACKEND", "")
    assert ai._backend() == "agy"

    monkeypatch.setattr(ai, "MODEL", "sonnet")
    assert ai._backend() == "claude"
    monkeypatch.setattr(ai, "BACKEND", "agy")
    assert ai._backend() == "agy"

    monkeypatch.setattr(ai, "MODEL", "gemini-4-neon-medium")
    monkeypatch.setattr(ai, "_agy_bin", lambda: "/fake/agy")
    photo = tmp_path / "photos" / "meal.jpg"
    photo.parent.mkdir(parents=True)
    photo.write_bytes(jpeg())

    captured = {}

    def fake_run(cmd, **kwargs):
        captured["cmd"] = cmd
        captured["cwd"] = kwargs["cwd"]
        out = {"status": "SUCCESS", "structured_output": {"is_food": True, "title_zh": "便當", "items": []}}
        return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(out), stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    res = ai.analyze_meal({"note": "test"}, photo)
    assert res["title_zh"] == "便當"
    cmd = captured["cmd"]
    assert cmd[0] == "/fake/agy"
    assert "--model" in cmd and cmd[cmd.index("--model") + 1] == "gemini-4-neon-medium"
    assert "--add-dir" in cmd and cmd[cmd.index("--add-dir") + 1] == str(photo.parent.resolve())
    assert str(photo.resolve()) in cmd[-1]


def test_save_photo_fast_path_and_normalization(client):
    # Clean <=1568px RGB JPEG without EXIF takes the zero-reencode fast path
    clean = jpeg()
    r = client.post("/api/meals", data={"eaten_at": "2026-11-16T12:00", "meal_type": "lunch"},
                    files={"photo": ("clean.jpg", clean, "image/jpeg")})
    assert r.status_code == 201
    meal = r.json()
    assert client.get(meal["photo_url"]).content == clean
    assert client.get(meal["thumb_url"]).status_code == 200

    # Oversized PNG gets normalized to <=1568px JPEG
    buf = io.BytesIO()
    Image.new("RGBA", (2000, 1000), (255, 0, 0, 255)).save(buf, "PNG")
    r2 = client.post("/api/meals", data={"eaten_at": "2026-11-16T12:10", "meal_type": "lunch"},
                     files={"photo": ("big.png", buf.getvalue(), "image/png")})
    assert r2.status_code == 201
    saved = Image.open(io.BytesIO(client.get(r2.json()["photo_url"]).content))
    assert saved.format == "JPEG" and max(saved.size) == 1568

    # Truncated JPEG is still rejected as unreadable
    bad = client.post("/api/meals", data={"eaten_at": "2026-11-16T12:20", "meal_type": "lunch"},
                      files={"photo": ("trunc.jpg", clean[: len(clean) // 2], "image/jpeg")})
    assert bad.status_code == 400

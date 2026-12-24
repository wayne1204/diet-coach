"""dietcoach/db.py against real SQLite files: migration, recovery, concurrency, rollback."""

import json
import os
import sqlite3
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from typing import get_args

import pytest

DAY = "2026-11-16"
AT = f"{DAY}T12:30"
TOTALS = {"kcal": 560.5, "carbs_g": 57.0, "protein_g": 35.0, "fat_g": 20.5}
RESULT = {"is_food": True, "title_zh": "雞腿便當", "items": []}

# The first release's schema, frozen here on purpose: do not derive it from db.py.
V0_SCHEMA = """
CREATE TABLE profile (id INTEGER PRIMARY KEY CHECK (id = 1), json TEXT NOT NULL,
  updated_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE weight_log (day TEXT PRIMARY KEY, kg REAL NOT NULL);
CREATE TABLE meals (
  id INTEGER PRIMARY KEY AUTOINCREMENT, day TEXT NOT NULL, eaten_at TEXT NOT NULL, meal_type TEXT NOT NULL,
  note TEXT NOT NULL DEFAULT '', photo TEXT, status TEXT NOT NULL, error TEXT, result TEXT,
  kcal REAL NOT NULL DEFAULT 0, carbs_g REAL NOT NULL DEFAULT 0, protein_g REAL NOT NULL DEFAULT 0,
  fat_g REAL NOT NULL DEFAULT 0, created_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE INDEX meals_day ON meals(day);
CREATE TABLE day_reviews (day TEXT PRIMARY KEY, status TEXT NOT NULL, error TEXT, result TEXT,
  updated_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE ai_notes (key TEXT PRIMARY KEY, status TEXT NOT NULL, error TEXT, result TEXT,
  updated_at TEXT NOT NULL DEFAULT (datetime('now')));
"""
V0_ROWS = """
INSERT INTO profile VALUES (1, '{"weight_kg": 72, "preferences": "素"}', '2026-11-01 00:00:00');
INSERT INTO weight_log VALUES ('2026-11-01', 72.5), ('2026-11-08', 72.0);
INSERT INTO meals VALUES
  (3, '2026-11-16', '2026-11-16T08:00', 'breakfast', '豆漿', 'aaa', 'done', NULL,
   '{"title_zh":"豆漿"}', 120.5, 10.1, 9.2, 4.3, '2026-11-16 00:00:00'),
  (5, '2026-11-16', '2026-11-16T12:00', 'lunch', '', NULL, 'error', 'timeout', NULL, 0, 0, 0, 0, '2026-11-16 04:00:00'),
  (9, '2026-11-17', '2026-11-17T12:00', 'lunch', 'x', 'bbb', 'done', NULL,
   '{"title_zh":"茶"}', 200, 50, 0, 0, '2026-11-17 04:00:00');
INSERT INTO day_reviews VALUES ('2026-11-16', 'done', NULL, '{"summary":"好"}', '2026-11-16 12:00:00');
INSERT INTO ai_notes VALUES ('week:2026-11-16', 'error', 'timeout', '{"a":1}', '2026-11-16 12:00:00');
"""
LATER_COLUMNS = (
    "ALTER TABLE meals ADD COLUMN favorite INTEGER NOT NULL DEFAULT 0",
    "ALTER TABLE meals ADD COLUMN kind TEXT NOT NULL DEFAULT 'meal'",
    "ALTER TABLE meals ADD COLUMN extra_photos TEXT",
    "ALTER TABLE meals ADD COLUMN shared_by INTEGER NOT NULL DEFAULT 1",
)
TABLES = ("profile", "weight_log", "meals", "day_reviews", "ai_notes")


def raw(db):
    con = sqlite3.connect(db.DATA_DIR / "dietcoach.db", isolation_level=None)
    con.row_factory = sqlite3.Row
    return closing(con)


def write_v0(db, *extra_sql):
    with raw(db) as con:
        con.execute("PRAGMA journal_mode=WAL")
        con.executescript(V0_SCHEMA + V0_ROWS)
        for sql in extra_sql:
            con.execute(sql)


def dump(db):
    with raw(db) as con:
        return {t: [dict(r) for r in con.execute(f"SELECT * FROM {t} ORDER BY 1")] for t in TABLES}


def scalar(db, sql):
    with raw(db) as con:
        return con.execute(sql).fetchone()[0]


def add(db, **kw):
    return db.add_meal(**{"day": DAY, "eaten_at": AT, "meal_type": "lunch", "note": "", "photo": None, **kw})


def add_done(db, **kw):
    args = {"day": DAY, "eaten_at": AT, "meal_type": "lunch", "note": "", "photo": None, "kind": "meal"}
    return db.add_done_meal(**{**args, "result": RESULT, "totals": TOTALS, **kw})


# -------------------------------------------------------------- isolation
def test_the_suite_never_points_at_the_live_diary():
    from dietcoach import db

    live = Path(db.__file__).resolve().parent.parent / "data"
    assert db.DATA_DIR.resolve() != live and live not in db.DATA_DIR.resolve().parents


def test_data_dir_comes_from_the_environment(tmp_path):
    root = Path(__file__).resolve().parent.parent
    code = "from dietcoach import db; db.init(); print(db.DATA_DIR)"
    env = {**os.environ, "DIETCOACH_DATA": str(tmp_path / "d")}
    out = subprocess.run([sys.executable, "-c", code], cwd=root, env=env, capture_output=True, text=True, check=True)
    assert out.stdout.strip() == str(tmp_path / "d") and (tmp_path / "d" / "dietcoach.db").is_file()


# -------------------------------------------------------------- migration
@pytest.mark.parametrize("applied", range(len(LATER_COLUMNS) + 1))
def test_migrates_every_unversioned_diary_without_data_loss(diary, applied):
    """From the first release (0 later columns) through the last unversioned one (all 4)."""
    write_v0(diary, *LATER_COLUMNS[:applied])
    before = dump(diary)
    diary.init()
    after = dump(diary)

    added = {"favorite": 0, "kind": "meal", "extra_photos": None, "shared_by": 1}
    before["meals"] = [{**row, **added} for row in before["meals"]]
    assert after == before
    assert scalar(diary, "PRAGMA user_version") == len(diary.MIGRATIONS)
    assert scalar(diary, "PRAGMA integrity_check") == "ok"

    diary.init()
    assert dump(diary) == before
    assert add(diary) == 10  # ids carry on after the highest ever used
    assert diary.day_totals(DAY) == {"kcal": 120.5, "carbs_g": 10.1, "protein_g": 9.2, "fat_g": 4.3, "meals": 1}


def test_values_in_later_columns_survive(diary):
    write_v0(
        diary,
        *LATER_COLUMNS,
        "UPDATE meals SET favorite=1, kind='label', extra_photos='[\"c\"]', shared_by=4 WHERE id=3",
    )
    diary.init()
    meal = diary.meal_dict(diary.get_meal_row(3))
    assert (meal["favorite"], meal["kind"], meal["shared_by"]) == (True, "label", 4)
    assert meal["photo_urls"] == ["/photos/aaa.jpg", "/photos/c.jpg"]


def test_a_migrated_diary_has_the_same_schema_as_a_new_one(diary, tmp_path, monkeypatch):
    def shape():
        with raw(diary) as con:
            columns = {t: [tuple(r)[1:] for r in con.execute(f"PRAGMA table_info({t})")] for t in TABLES}
            triggers = [r[0] for r in con.execute("SELECT sql FROM sqlite_master WHERE type='trigger' ORDER BY name")]
        return columns, triggers

    write_v0(diary)
    diary.init()
    migrated = shape()
    monkeypatch.setattr(diary, "DATA_DIR", tmp_path / "new")
    diary.init()
    assert shape() == migrated and migrated[1]


def test_a_failed_migration_changes_nothing_and_can_be_retried(diary, monkeypatch):
    write_v0(diary, "UPDATE meals SET status='analyzing' WHERE id=5")
    before = dump(diary)
    good = diary.MIGRATIONS

    def fails_half_way(con):
        con.execute("DELETE FROM meals")
        raise sqlite3.OperationalError("disk full")

    monkeypatch.setattr(diary, "MIGRATIONS", (*good, fails_half_way))
    with pytest.raises(sqlite3.OperationalError, match="disk full"):
        diary.init()
    assert dump(diary) == before and scalar(diary, "PRAGMA user_version") == 0

    monkeypatch.setattr(diary, "MIGRATIONS", good)
    diary.init()
    assert len(dump(diary)["meals"]) == 3


def test_a_diary_from_a_newer_release_is_refused_untouched(diary):
    diary.init()
    add(diary)
    with raw(diary) as con:
        con.execute("PRAGMA user_version = 99")
    before = dump(diary)
    with pytest.raises(RuntimeError, match="version 99"):
        diary.init()
    assert dump(diary) == before


def test_a_damaged_diary_is_refused_before_any_write(diary):
    """An emptied index: every statement init() runs still succeeds, so only the check can see it."""
    write_v0(diary)
    path = diary.DATA_DIR / "dietcoach.db"
    page = scalar(diary, "SELECT rootpage FROM sqlite_master WHERE name='meals_day'")
    size = scalar(diary, "PRAGMA page_size")
    data = bytearray(path.read_bytes())
    empty_index_leaf = b"\x0a" + bytes(4) + size.to_bytes(2, "big") + b"\x00"
    data[(page - 1) * size : page * size] = empty_index_leaf.ljust(size, b"\x00")
    path.write_bytes(data)
    with pytest.raises(sqlite3.DatabaseError, match="integrity check"):
        diary.init()
    assert path.read_bytes() == data


def test_concurrent_starts_migrate_once(diary):
    write_v0(diary)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda _: diary.init(), range(4)))
    assert scalar(diary, "PRAGMA user_version") == len(diary.MIGRATIONS) and len(dump(diary)["meals"]) == 3


# --------------------------------------------------------- crash recovery
def test_init_recovers_from_a_crash(diary):
    diary.init()
    stuck = add(diary)
    early = add(diary)
    diary.finish_meal_if_analyzing(early, {**RESULT, "pending": True}, TOTALS)
    done = add_done(diary)
    diary.set_review(DAY, "done", {"old": "text"})
    diary.set_review(DAY, "analyzing")
    diary.set_note(f"week:{DAY}", "analyzing")
    done_before = dict(diary.get_meal_row(done))

    diary.init()
    row = diary.get_meal_row(stuck)
    assert (row["status"], row["error"]) == ("error", "interrupted")
    row = diary.get_meal_row(early)
    assert row["status"] == "done" and row["kcal"] == 560.5 and json.loads(row["result"]) == RESULT
    assert dict(diary.get_meal_row(done)) == done_before
    assert diary.get_review(DAY) == {"status": "error", "error": "interrupted", "result": {"old": "text"}}
    assert diary.get_note(f"week:{DAY}")["status"] == "error"


# ------------------------------------------------- connections, rollback, WAL
def test_connect_rolls_back_closes_and_enforces_foreign_keys(diary):
    diary.init()
    kept = add(diary)
    with pytest.raises(KeyError), diary.connect() as con:
        assert con.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert con.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        con.execute("DELETE FROM meals")
        raise KeyError
    assert diary.get_meal_row(kept) is not None
    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        con.execute("SELECT 1")
    add(diary)  # no lock left behind


def test_save_profile_is_all_or_nothing(diary):
    diary.init()
    diary.save_profile({"weight_kg": 72}, DAY)
    with pytest.raises(KeyError):
        diary.save_profile({"no_weight": True}, DAY)
    assert diary.get_profile() == {"weight_kg": 72} and diary.weight_history() == [{"day": DAY, "kg": 72.0}]


def test_readers_are_not_blocked_by_an_open_write(diary):
    diary.init()
    meal = add_done(diary)
    with diary.connect() as writer:
        writer.execute("BEGIN IMMEDIATE")
        writer.execute("UPDATE meals SET kcal=1 WHERE id=?", (meal,))
        with ThreadPoolExecutor(1) as pool:
            assert pool.submit(diary.day_totals, DAY).result(timeout=5)["kcal"] == 560.5
    assert diary.day_totals(DAY)["kcal"] == 1


def test_concurrent_writers_lose_nothing_and_readers_see_whole_meals(diary, monkeypatch):
    # SQLite's write lock is not fair: nonstop writers on a busy machine can starve one past 15 s.
    monkeypatch.setattr(diary, "BUSY_TIMEOUT_S", 120.0)
    diary.init()
    per_thread, writers = 15, 4  # as many writers as server.py has workers
    stop, torn = threading.Event(), []

    def write(_):
        for _ in range(per_thread):
            meal = add(diary)
            diary.finish_meal(meal, RESULT, {"kcal": 100, "carbs_g": 10, "protein_g": 5, "fat_g": 1})

    def read():
        while not stop.is_set():
            t = diary.day_totals(DAY)
            if (t["kcal"], t["carbs_g"], t["fat_g"]) != (100 * t["meals"], 10 * t["meals"], t["meals"]):
                torn.append(t)

    reader = threading.Thread(target=read)
    reader.start()
    try:
        with ThreadPoolExecutor(writers) as pool:
            list(pool.map(write, range(writers)))
    finally:
        stop.set()
        reader.join()
    assert not torn and diary.day_totals(DAY)["meals"] == per_thread * writers


# ------------------------------------------------------------ write checks
@pytest.mark.parametrize("bad", [-0.1, float("nan"), float("inf")])
@pytest.mark.parametrize("macro", list(TOTALS))
def test_bad_macros_are_refused(diary, macro, bad):
    diary.init()
    meal = add(diary)
    before = dump(diary)
    totals = {**TOTALS, macro: bad}
    for write in (
        lambda: diary.finish_meal(meal, RESULT, totals),
        lambda: diary.finish_meal_if_analyzing(meal, RESULT, totals),
        lambda: add_done(diary, totals=totals),
    ):
        with pytest.raises(ValueError, match=macro):
            write()
    assert dump(diary) == before


@pytest.mark.parametrize("bad", [{"shared_by": 0}, {"shared_by": -2}, {"kind": "drink"}])
def test_bad_shared_by_and_kind_are_refused(diary, bad):
    diary.init()
    for insert in (add, add_done):
        with pytest.raises(ValueError):
            insert(diary, **bad)
    assert dump(diary)["meals"] == []


def test_notes_accept_only_known_statuses_and_tables(diary):
    diary.init()
    for write in (diary.set_note, diary.set_review):
        with pytest.raises(ValueError, match="status"):
            write(DAY, "finished")
    with pytest.raises(ValueError, match="table"):
        diary._read("meals", "1")
    with pytest.raises(ValueError, match="table"):
        diary._write("profile; DROP", "1", "done", None, None)
    assert set(diary.NOTE_KEY_COLUMN) == set(get_args(diary.NoteTable))


@pytest.mark.parametrize(
    "assignment",
    ["status='finished'", "kind='drink'", "shared_by=0", "kcal=-1", "carbs_g=-1", "protein_g=-1", "fat_g=-1"],
)
def test_the_database_itself_refuses_bad_meals(diary, assignment):
    diary.init()
    add_done(diary)
    column, value = assignment.split("=")
    columns = {"day": "'d'", "eaten_at": "'t'", "meal_type": "'m'", "status": "'done'", column: value}
    with raw(diary) as con:
        with pytest.raises(sqlite3.IntegrityError, match="invalid meals row"):
            con.execute(f"UPDATE meals SET {assignment}")
        with pytest.raises(sqlite3.IntegrityError, match="invalid meals row"):
            con.execute(f"INSERT INTO meals({', '.join(columns)}) VALUES ({', '.join(columns.values())})")


def test_the_database_accepts_exactly_the_typed_values(diary):
    """The guards' SQL is frozen history; this fails if a Literal grows without a new migration."""
    diary.init()
    meal = add(diary)
    with raw(diary) as con:
        for status in get_args(diary.Status):
            con.execute("UPDATE meals SET status=? WHERE id=?", (status, meal))
            for table, key in diary.NOTE_KEY_COLUMN.items():
                con.execute(f"INSERT INTO {table}({key}, status) VALUES (?, ?)", (status, status))
        for kind in get_args(diary.MealKind):
            con.execute("UPDATE meals SET kind=? WHERE id=?", (kind, meal))
        for table, key in diary.NOTE_KEY_COLUMN.items():
            with pytest.raises(sqlite3.IntegrityError, match=f"invalid {table} row"):
                con.execute(f"INSERT INTO {table}({key}, status) VALUES ('x', 'finished')")


def test_an_odd_legacy_row_is_kept_and_stays_editable(diary):
    write_v0(diary, *LATER_COLUMNS, "UPDATE meals SET kcal=-5, shared_by=0 WHERE id=3")
    diary.init()
    diary.update_meal(3, {"favorite": 1, "meal_type": "snack"})
    row = diary.get_meal_row(3)
    assert (row["kcal"], row["shared_by"], row["favorite"], row["meal_type"]) == (-5, 0, 1, "snack")


def test_early_numbers_never_touch_a_settled_meal(diary):
    diary.init()
    failed = add(diary)
    diary.fail_meal(failed, "timeout")
    done = add_done(diary)
    before = dump(diary)
    for meal in (failed, done):
        diary.finish_meal_if_analyzing(meal, {"late": True}, {**TOTALS, "kcal": 1})
    assert dump(diary) == before


# ------------------------------------------------------------------ merging
@pytest.fixture()
def pair(diary):
    diary.init()
    keep = add_done(diary, photo="a", extra_photos=["b"])
    return diary, keep, add_done(diary, photo="c")


def merge(db, keep, drop, stems, shared_by=2):
    db.merge_meals(keep, drop, stems[0], stems[1:], shared_by, "dinner", "together")


def test_merge(pair):
    db, keep, drop = pair
    merge(db, keep, [drop], ["a", "b", "c"])
    row = db.get_meal_row(keep)
    assert db.get_meal_row(drop) is None and db.meal_photo_stems(row) == ["a", "b", "c"]
    assert (row["status"], row["kcal"], row["shared_by"], row["result"]) == ("analyzing", 0, 2, None)


@pytest.mark.parametrize("case", ["keep in drops", "photo lost", "kept meal gone", "bad shared_by"])
def test_a_refused_merge_changes_nothing(pair, case):
    db, keep, drop = pair
    args = {
        "keep in drops": (keep, [drop, keep], ["a", "b", "c"]),
        "photo lost": (keep, [drop], ["a", "b"]),
        "kept meal gone": (999, [drop], ["c"]),
        "bad shared_by": (keep, [drop], ["a", "b", "c"], 0),
    }[case]
    before = dump(db)
    with pytest.raises(ValueError):
        merge(db, *args)
    assert dump(db) == before


def test_a_merge_that_fails_half_way_rolls_back(pair):
    db, keep, drop = pair
    with raw(db) as con:
        con.execute("CREATE TRIGGER t BEFORE DELETE ON meals BEGIN SELECT RAISE(ABORT, 'no deletes'); END")
    before = dump(db)
    with pytest.raises(sqlite3.IntegrityError, match="no deletes"):
        merge(db, keep, [drop], ["a", "b", "c"])
    assert dump(db) == before

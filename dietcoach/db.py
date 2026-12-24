"""SQLite storage. One short-lived connection per call; WAL so the analysis
worker threads and the request handlers never block each other for long."""

from __future__ import annotations

import json
import math
import os
import sqlite3
from collections.abc import Callable, Generator, Mapping, Sequence
from contextlib import contextmanager, suppress
from dataclasses import astuple, dataclass
from pathlib import Path
from typing import Any, Literal, cast, get_args

DATA_DIR = Path(os.environ.get("DIETCOACH_DATA", Path(__file__).resolve().parent.parent / "data"))
PHOTO_DIR = DATA_DIR / "photos"
BUSY_TIMEOUT_S = 15.0

Status = Literal["analyzing", "done", "error"]
MealKind = Literal["meal", "label"]
NoteTable = Literal["day_reviews", "ai_notes"]
JsonDict = dict[str, Any]

# The only tables `_read`/`_write` may name in SQL, each with its key column.
NOTE_KEY_COLUMN: dict[NoteTable, str] = {"day_reviews": "day", "ai_notes": "key"}
EDITABLE_MEAL_COLUMNS = ("day", "eaten_at", "meal_type", "favorite")
MACROS = ("kcal", "carbs_g", "protein_g", "fat_g")


@dataclass(frozen=True)
class Macros:
    """A meal's numbers, in the column order of MACROS; every one finite and >= 0."""

    kcal: float
    carbs_g: float
    protein_g: float
    fat_g: float

    def __post_init__(self) -> None:
        for name, value in zip(MACROS, astuple(self), strict=True):
            if not (math.isfinite(value) and value >= 0):
                raise ValueError(f"{name} must be a finite number >= 0, got {value!r}")

    @classmethod
    def parse(cls, totals: Mapping[str, float]) -> Macros:
        return cls(*(totals[k] for k in MACROS))


def _check_member(what: str, value: str, literal: object) -> None:
    allowed = get_args(literal)
    if value not in allowed:
        raise ValueError(f"{what} must be one of {allowed}, got {value!r}")


def _check_shared_by(shared_by: int) -> None:
    if shared_by < 1:
        raise ValueError(f"shared_by must be >= 1, got {shared_by!r}")


# ------------------------------------------------------- schema and migrations
# Migrations are history: never edit one that has shipped, append a new one.
BASE_SCHEMA = (
    """CREATE TABLE IF NOT EXISTS profile (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  json TEXT NOT NULL,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
)""",
    """CREATE TABLE IF NOT EXISTS weight_log (
  day TEXT PRIMARY KEY,
  kg REAL NOT NULL
)""",
    """CREATE TABLE IF NOT EXISTS meals (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  day TEXT NOT NULL,
  eaten_at TEXT NOT NULL,
  meal_type TEXT NOT NULL,
  note TEXT NOT NULL DEFAULT '',
  photo TEXT,
  status TEXT NOT NULL,
  error TEXT,
  result TEXT,
  kcal REAL NOT NULL DEFAULT 0,
  carbs_g REAL NOT NULL DEFAULT 0,
  protein_g REAL NOT NULL DEFAULT 0,
  fat_g REAL NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
)""",
    "CREATE INDEX IF NOT EXISTS meals_day ON meals(day)",
    """CREATE TABLE IF NOT EXISTS day_reviews (
  day TEXT PRIMARY KEY,
  status TEXT NOT NULL,
  error TEXT,
  result TEXT,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
)""",
    """CREATE TABLE IF NOT EXISTS ai_notes (
  key TEXT PRIMARY KEY,
  status TEXT NOT NULL,
  error TEXT,
  result TEXT,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
)""",
)

# Columns added to `meals` before the schema was versioned.
MEAL_COLUMNS = {
    "favorite": "INTEGER NOT NULL DEFAULT 0",
    "kind": "TEXT NOT NULL DEFAULT 'meal'",
    "extra_photos": "TEXT",
    "shared_by": "INTEGER NOT NULL DEFAULT 1",
}

# (table, columns, condition every written row must meet). Triggers rather than
# CHECK constraints: SQLite can only add a CHECK by rebuilding the table, while a
# trigger leaves existing rows alone and an older release can still open the file.
WRITE_GUARDS = (
    ("meals", ("status",), "NEW.status IN ('analyzing', 'done', 'error')"),
    ("meals", ("kind",), "NEW.kind IN ('meal', 'label')"),
    ("meals", ("shared_by",), "NEW.shared_by >= 1"),
    ("meals", MACROS, "min(NEW.kcal, NEW.carbs_g, NEW.protein_g, NEW.fat_g) >= 0"),
    ("day_reviews", ("status",), "NEW.status IN ('analyzing', 'done', 'error')"),
    ("ai_notes", ("status",), "NEW.status IN ('analyzing', 'done', 'error')"),
)


def _migrate_to_1(con: sqlite3.Connection) -> None:
    """Bring any unversioned diary, or an empty file, to the last unversioned schema."""
    for statement in BASE_SCHEMA:
        con.execute(statement)
    have = {r["name"] for r in con.execute("PRAGMA table_info(meals)")}
    for name, decl in MEAL_COLUMNS.items():
        if name not in have:
            con.execute(f"ALTER TABLE meals ADD COLUMN {name} {decl}")


def _migrate_to_2(con: sqlite3.Connection) -> None:
    """Have the database itself refuse rows that break the invariants."""
    for table, columns, condition in WRITE_GUARDS:
        for event, suffix in (("INSERT", "insert"), (f"UPDATE OF {', '.join(columns)}", "update")):
            con.execute(
                f"CREATE TRIGGER IF NOT EXISTS {table}_{columns[0]}_{suffix} BEFORE {event} ON {table} "
                f"WHEN NOT ({condition}) "
                f"BEGIN SELECT RAISE(ABORT, 'invalid {table} row: {', '.join(columns)}'); END"
            )


MIGRATIONS: tuple[Callable[[sqlite3.Connection], None], ...] = (_migrate_to_1, _migrate_to_2)


def _migrate(con: sqlite3.Connection) -> None:
    version = con.execute("PRAGMA user_version").fetchone()[0]
    if version > len(MIGRATIONS):
        raise RuntimeError(f"diary schema is version {version}; this release knows up to {len(MIGRATIONS)}")
    for number, step in enumerate(MIGRATIONS[version:], start=version + 1):
        step(con)
        con.execute(f"PRAGMA user_version = {number}")


def _check_integrity(con: sqlite3.Connection) -> None:
    problems = [r[0] for r in con.execute("PRAGMA integrity_check")]
    if problems != ["ok"]:
        raise sqlite3.DatabaseError(f"diary failed its integrity check: {'; '.join(problems[:5])}")


def _recover_interrupted_jobs(con: sqlite3.Connection) -> None:
    # A job that was mid-flight when the server stopped will never finish;
    # surface it as retryable rather than leaving a spinner forever.
    for table in ("meals", *NOTE_KEY_COLUMN):
        con.execute(f"UPDATE {table} SET status='error', error='interrupted' WHERE status='analyzing'")
    # Numbers shown early whose advice never arrived: they stand as they are.
    con.execute(
        "UPDATE meals SET result=json_remove(result, '$.pending') "
        "WHERE status='done' AND json_extract(result, '$.pending')"
    )


@contextmanager
def connect() -> Generator[sqlite3.Connection]:
    """Commit on success, roll back on any exception, and always close."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DATA_DIR / "dietcoach.db", timeout=BUSY_TIMEOUT_S)
    try:
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("PRAGMA foreign_keys=ON")
        yield con
        con.commit()
    except BaseException:
        con.rollback()
        raise
    finally:
        con.close()


def init() -> None:
    """Check, migrate and recover the diary: all of it in one transaction, or none."""
    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    with connect() as con:
        _check_integrity(con)
        con.execute("BEGIN IMMEDIATE")
        _migrate(con)
        _recover_interrupted_jobs(con)


# ---------------------------------------------------------------- profile
def get_profile() -> JsonDict | None:
    with connect() as con:
        row = con.execute("SELECT json FROM profile WHERE id=1").fetchone()
    return json.loads(row["json"]) if row else None


def save_profile(profile: JsonDict, day: str | None = None) -> None:
    """Store the profile; with `day`, also record its weight as that day's weigh-in."""
    with connect() as con:
        con.execute(
            "INSERT INTO profile(id, json) VALUES (1, ?) "
            "ON CONFLICT(id) DO UPDATE SET json=excluded.json, updated_at=datetime('now')",
            (json.dumps(profile, ensure_ascii=False),),
        )
        if day:
            con.execute(
                "INSERT INTO weight_log(day, kg) VALUES (?, ?) ON CONFLICT(day) DO UPDATE SET kg=excluded.kg",
                (day, profile["weight_kg"]),
            )


def weight_history(limit: int = 12) -> list[JsonDict]:
    with connect() as con:
        rows = con.execute("SELECT day, kg FROM weight_log ORDER BY day DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in reversed(rows)]


# ------------------------------------------------------------------ meals
def meal_photo_stems(row: sqlite3.Row) -> list[str]:
    stems: list[str] = []
    if row["photo"]:
        stems.append(row["photo"])
    if row["extra_photos"]:
        with suppress(ValueError):
            extra: Any = json.loads(row["extra_photos"])
            if isinstance(extra, list):
                stems.extend(str(s) for s in cast(list[Any], extra) if s)
    return stems


def meal_dict(row: sqlite3.Row) -> JsonDict:
    d: JsonDict = dict(row)
    stems = meal_photo_stems(row)
    d["result"] = json.loads(d["result"]) if d["result"] else None
    d.pop("photo", None)
    d.pop("extra_photos", None)
    d["photo_url"] = f"/photos/{stems[0]}.jpg" if stems else None
    d["thumb_url"] = f"/photos/{stems[0]}_t.jpg" if stems else None
    d["photo_urls"] = [f"/photos/{s}.jpg" for s in stems]
    d["thumb_urls"] = [f"/photos/{s}_t.jpg" for s in stems]
    d["shared_by"] = int(d.get("shared_by") or 1)
    d.pop("created_at", None)
    d["favorite"] = bool(d["favorite"])
    return d


def _stems_json(stems: Sequence[str] | None) -> str | None:
    return json.dumps(stems) if stems else None


def _inserted_id(cur: sqlite3.Cursor) -> int:
    if cur.lastrowid is None:
        raise RuntimeError("the insert reported no row id")
    return cur.lastrowid


def add_meal(
    day: str,
    eaten_at: str,
    meal_type: str,
    note: str,
    photo: str | None,
    kind: MealKind = "meal",
    extra_photos: list[str] | None = None,
    shared_by: int = 1,
) -> int:
    _check_member("kind", kind, MealKind)
    _check_shared_by(shared_by)
    with connect() as con:
        cur = con.execute(
            "INSERT INTO meals(day, eaten_at, meal_type, note, photo, extra_photos, shared_by, kind, status) "
            "VALUES (?,?,?,?,?,?,?,?, 'analyzing')",
            (day, eaten_at, meal_type, note, photo, _stems_json(extra_photos), shared_by, kind),
        )
        return _inserted_id(cur)


def add_done_meal(
    day: str,
    eaten_at: str,
    meal_type: str,
    note: str,
    photo: str | None,
    kind: MealKind,
    result: JsonDict,
    totals: Mapping[str, float],
    extra_photos: list[str] | None = None,
    shared_by: int = 1,
) -> int:
    """Insert a meal whose numbers are already known (a repeat of an earlier one)."""
    _check_member("kind", kind, MealKind)
    _check_shared_by(shared_by)
    macros = Macros.parse(totals)
    with connect() as con:
        cur = con.execute(
            "INSERT INTO meals(day, eaten_at, meal_type, note, photo, extra_photos, shared_by, kind, status, result, "
            "kcal, carbs_g, protein_g, fat_g) VALUES (?,?,?,?,?,?,?,?, 'done', ?,?,?,?,?)",
            (
                day,
                eaten_at,
                meal_type,
                note,
                photo,
                _stems_json(extra_photos),
                shared_by,
                kind,
                json.dumps(result, ensure_ascii=False),
                *astuple(macros),
            ),
        )
        return _inserted_id(cur)


def update_meal(meal_id: int, fields: JsonDict) -> None:
    cols = [k for k in EDITABLE_MEAL_COLUMNS if k in fields]
    if not cols:
        return
    with connect() as con:
        con.execute(
            f"UPDATE meals SET {', '.join(f'{k}=?' for k in cols)} WHERE id=?", (*(fields[k] for k in cols), meal_id)
        )


def favorites() -> list[sqlite3.Row]:
    with connect() as con:
        return con.execute(
            "SELECT * FROM meals WHERE favorite=1 AND status='done' ORDER BY eaten_at DESC, id DESC LIMIT 40"
        ).fetchall()


def meals_between(start: str, end: str) -> list[sqlite3.Row]:
    with connect() as con:
        return con.execute(
            "SELECT * FROM meals WHERE status='done' AND day BETWEEN ? AND ? ORDER BY eaten_at, id",
            (start, end),
        ).fetchall()


def get_meal_row(meal_id: int) -> sqlite3.Row | None:
    with connect() as con:
        return con.execute("SELECT * FROM meals WHERE id=?", (meal_id,)).fetchone()


def meals_for_day(day: str) -> list[sqlite3.Row]:
    with connect() as con:
        return con.execute("SELECT * FROM meals WHERE day=? ORDER BY eaten_at, id", (day,)).fetchall()


def set_meal_analyzing(meal_id: int) -> None:
    with connect() as con:
        con.execute("UPDATE meals SET status='analyzing', error=NULL WHERE id=?", (meal_id,))


def _store_result(meal_id: int, result: JsonDict, totals: Mapping[str, float], condition: str = "") -> None:
    macros = Macros.parse(totals)
    with connect() as con:
        con.execute(
            "UPDATE meals SET status='done', error=NULL, result=?, kcal=?, carbs_g=?, protein_g=?, fat_g=? "
            f"WHERE id=? {condition}",
            (json.dumps(result, ensure_ascii=False), *astuple(macros), meal_id),
        )


def finish_meal(meal_id: int, result: JsonDict, totals: Mapping[str, float]) -> None:
    _store_result(meal_id, result, totals)


def finish_meal_if_analyzing(meal_id: int, result: JsonDict, totals: Mapping[str, float]) -> None:
    """Early numbers: written only while the meal is still being analysed."""
    _store_result(meal_id, result, totals, "AND status='analyzing'")


def fail_meal(meal_id: int, error: str) -> None:
    with connect() as con:
        con.execute("UPDATE meals SET status='error', error=? WHERE id=?", (error[:500], meal_id))


def delete_meal(meal_id: int) -> list[str]:
    """Delete the row; return all photo stems so the caller can remove the files."""
    with connect() as con:
        con.execute("BEGIN IMMEDIATE")
        row = con.execute("SELECT photo, extra_photos FROM meals WHERE id=?", (meal_id,)).fetchone()
        con.execute("DELETE FROM meals WHERE id=?", (meal_id,))
    return meal_photo_stems(row) if row else []


def merge_meals(
    keep_id: int,
    drop_ids: list[int],
    photo: str | None,
    extra_photos: list[str],
    shared_by: int,
    meal_type: str,
    note: str,
) -> None:
    """Combine multiple meals into `keep_id` in one transaction; photo files stay on disk.

    Refuses, changing nothing, if that would lose the kept meal or any merged meal's photo."""
    if keep_id in drop_ids:
        raise ValueError(f"meal {keep_id} cannot be both kept and dropped")
    _check_shared_by(shared_by)
    marks = ",".join("?" for _ in drop_ids)
    with connect() as con:
        con.execute("BEGIN IMMEDIATE")
        rows = con.execute(
            f"SELECT id, photo, extra_photos FROM meals WHERE id IN (?{',' if marks else ''}{marks})",
            (keep_id, *drop_ids),
        ).fetchall()
        if keep_id not in {r["id"] for r in rows}:
            raise ValueError(f"meal {keep_id} no longer exists")
        lost = {stem for r in rows for stem in meal_photo_stems(r)} - {photo, *extra_photos}
        if lost:
            raise ValueError(f"merging into meal {keep_id} would drop photos {sorted(lost)}")
        con.execute(
            "UPDATE meals SET photo=?, extra_photos=?, shared_by=?, meal_type=?, note=?, kind='meal', "
            "status='analyzing', error=NULL, result=NULL, kcal=0, carbs_g=0, protein_g=0, fat_g=0 WHERE id=?",
            (photo, _stems_json(extra_photos), shared_by, meal_type, note, keep_id),
        )
        con.execute(f"DELETE FROM meals WHERE id IN ({marks})", drop_ids)


def _rounded_totals(row: sqlite3.Row) -> JsonDict:
    return {**{k: round(row[k], 1) for k in MACROS}, "meals": row["meals"]}


def day_totals(day: str, exclude_id: int | None = None) -> JsonDict:
    with connect() as con:
        row = con.execute(
            "SELECT COALESCE(SUM(kcal),0) kcal, COALESCE(SUM(carbs_g),0) carbs_g, "
            "COALESCE(SUM(protein_g),0) protein_g, COALESCE(SUM(fat_g),0) fat_g, COUNT(*) meals "
            "FROM meals WHERE day=? AND status='done' AND id IS NOT ?",
            (day, exclude_id),
        ).fetchone()
    return _rounded_totals(row)


def totals_by_day(start: str, end: str) -> dict[str, JsonDict]:
    with connect() as con:
        rows = con.execute(
            "SELECT day, SUM(kcal) kcal, SUM(carbs_g) carbs_g, SUM(protein_g) protein_g, "
            "SUM(fat_g) fat_g, COUNT(*) meals FROM meals "
            "WHERE status='done' AND day BETWEEN ? AND ? GROUP BY day",
            (start, end),
        ).fetchall()
    return {r["day"]: _rounded_totals(r) for r in rows}


# ------------------------------------------- day reviews and other AI notes
# day_reviews is keyed by day; ai_notes by "<kind>:<day>" (week reviews, next-meal ideas).
def _key_column(table: NoteTable) -> str:
    _check_member("table", table, NoteTable)
    return NOTE_KEY_COLUMN[table]


def _read(table: NoteTable, key: str) -> JsonDict | None:
    col = _key_column(table)
    with connect() as con:
        row = con.execute(f"SELECT status, error, result FROM {table} WHERE {col}=?", (key,)).fetchone()
    if not row:
        return None
    return {
        "status": row["status"],
        "error": row["error"],
        "result": json.loads(row["result"]) if row["result"] else None,
    }


def _write(table: NoteTable, key: str, status: Status, result: JsonDict | None, error: str | None) -> None:
    col = _key_column(table)
    _check_member("status", status, Status)
    with connect() as con:
        if status == "analyzing":
            # Keep the previous text on screen while the new one is written.
            con.execute(
                f"INSERT INTO {table}({col}, status) VALUES (?, 'analyzing') "
                f"ON CONFLICT({col}) DO UPDATE SET status='analyzing', error=NULL, updated_at=datetime('now')",
                (key,),
            )
        else:
            con.execute(
                f"INSERT INTO {table}({col}, status, error, result) VALUES (?,?,?,?) "
                f"ON CONFLICT({col}) DO UPDATE SET status=excluded.status, error=excluded.error, "
                f"result=COALESCE(excluded.result, {table}.result), updated_at=datetime('now')",
                (
                    key,
                    status,
                    error[:500] if error else None,
                    json.dumps(result, ensure_ascii=False) if result else None,
                ),
            )


def get_review(day: str) -> JsonDict | None:
    return _read("day_reviews", day)


def set_review(day: str, status: Status, result: JsonDict | None = None, error: str | None = None) -> None:
    _write("day_reviews", day, status, result, error)


def get_note(key: str) -> JsonDict | None:
    return _read("ai_notes", key)


def set_note(key: str, status: Status, result: JsonDict | None = None, error: str | None = None) -> None:
    _write("ai_notes", key, status, result, error)


def latest_note_key(lo: str, hi: str) -> str | None:
    """The greatest key in [lo, hi]; keys end in an ISO date, so that is the most recent."""
    with connect() as con:
        row = con.execute("SELECT MAX(key) k FROM ai_notes WHERE key BETWEEN ? AND ?", (lo, hi)).fetchone()
    return row["k"]

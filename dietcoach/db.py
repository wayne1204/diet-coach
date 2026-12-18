"""SQLite storage. One short-lived connection per call; WAL so the analysis
worker threads and the request handlers never block each other for long."""
from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DATA_DIR = Path(os.environ.get("DIETCOACH_DATA", Path(__file__).resolve().parent.parent / "data"))
PHOTO_DIR = DATA_DIR / "photos"

SCHEMA = """
CREATE TABLE IF NOT EXISTS profile (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  json TEXT NOT NULL,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS weight_log (
  day TEXT PRIMARY KEY,
  kg REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS meals (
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
);
CREATE INDEX IF NOT EXISTS meals_day ON meals(day);
CREATE TABLE IF NOT EXISTS day_reviews (
  day TEXT PRIMARY KEY,
  status TEXT NOT NULL,
  error TEXT,
  result TEXT,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS ai_notes (
  key TEXT PRIMARY KEY,
  status TEXT NOT NULL,
  error TEXT,
  result TEXT,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

# Columns added after the first release; applied to an existing diary on start.
MEAL_COLUMNS = {
    "favorite": "INTEGER NOT NULL DEFAULT 0",
    "kind": "TEXT NOT NULL DEFAULT 'meal'",
    "extra_photos": "TEXT",
    "shared_by": "INTEGER NOT NULL DEFAULT 1",
}


@contextmanager
def connect():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DATA_DIR / "dietcoach.db", timeout=15)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    try:
        yield con
        con.commit()
    finally:
        con.close()


def init() -> None:
    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    with connect() as con:
        con.executescript(SCHEMA)
        have = {r["name"] for r in con.execute("PRAGMA table_info(meals)")}
        for name, decl in MEAL_COLUMNS.items():
            if name not in have:
                con.execute(f"ALTER TABLE meals ADD COLUMN {name} {decl}")
        # A job that was mid-flight when the server stopped will never finish;
        # surface it as retryable rather than leaving a spinner forever.
        msg = "interrupted"
        con.execute("UPDATE meals SET status='error', error=? WHERE status='analyzing'", (msg,))
        # Numbers shown early whose advice never arrived: they stand as they are.
        con.execute("UPDATE meals SET result=json_remove(result, '$.pending') "
                    "WHERE status='done' AND json_extract(result, '$.pending')")
        con.execute("UPDATE day_reviews SET status='error', error=? WHERE status='analyzing'", (msg,))
        con.execute("UPDATE ai_notes SET status='error', error=? WHERE status='analyzing'", (msg,))


# ---------------------------------------------------------------- profile
def get_profile() -> dict | None:
    with connect() as con:
        row = con.execute("SELECT json FROM profile WHERE id=1").fetchone()
    return json.loads(row["json"]) if row else None


def save_profile(profile: dict, day: str | None = None) -> None:
    """Store the profile; with `day`, also record its weight as that day's weigh-in."""
    with connect() as con:
        con.execute(
            "INSERT INTO profile(id, json) VALUES (1, ?) "
            "ON CONFLICT(id) DO UPDATE SET json=excluded.json, updated_at=datetime('now')",
            (json.dumps(profile, ensure_ascii=False),),
        )
        if day:
            con.execute(
                "INSERT INTO weight_log(day, kg) VALUES (?, ?) "
                "ON CONFLICT(day) DO UPDATE SET kg=excluded.kg",
                (day, profile["weight_kg"]),
            )


def weight_history(limit: int = 12) -> list[dict]:
    with connect() as con:
        rows = con.execute("SELECT day, kg FROM weight_log ORDER BY day DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in reversed(rows)]


# ------------------------------------------------------------------ meals
def meal_photo_stems(row: sqlite3.Row) -> list[str]:
    stems: list[str] = []
    if row["photo"]:
        stems.append(row["photo"])
    raw = row["extra_photos"] if "extra_photos" in row.keys() else None
    if raw:
        try:
            extra = json.loads(raw)
            if isinstance(extra, list):
                stems.extend(str(s) for s in extra if s)
        except ValueError:
            pass
    return stems


def meal_dict(row: sqlite3.Row) -> dict:
    d = dict(row)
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


def add_meal(day: str, eaten_at: str, meal_type: str, note: str, photo: str | None, kind: str = "meal",
             extra_photos: list[str] | None = None, shared_by: int = 1) -> int:
    extra = json.dumps(extra_photos) if extra_photos else None
    with connect() as con:
        cur = con.execute(
            "INSERT INTO meals(day, eaten_at, meal_type, note, photo, extra_photos, shared_by, kind, status) "
            "VALUES (?,?,?,?,?,?,?,?, 'analyzing')",
            (day, eaten_at, meal_type, note, photo, extra, max(1, int(shared_by or 1)), kind),
        )
        return cur.lastrowid


def add_done_meal(day: str, eaten_at: str, meal_type: str, note: str, photo: str | None,
                  kind: str, result: dict, totals: dict,
                  extra_photos: list[str] | None = None, shared_by: int = 1) -> int:
    """Insert a meal whose numbers are already known (a repeat of an earlier one)."""
    extra = json.dumps(extra_photos) if extra_photos else None
    with connect() as con:
        cur = con.execute(
            "INSERT INTO meals(day, eaten_at, meal_type, note, photo, extra_photos, shared_by, kind, status, result, "
            "kcal, carbs_g, protein_g, fat_g) VALUES (?,?,?,?,?,?,?,?, 'done', ?,?,?,?,?)",
            (day, eaten_at, meal_type, note, photo, extra, max(1, int(shared_by or 1)), kind,
             json.dumps(result, ensure_ascii=False),
             totals["kcal"], totals["carbs_g"], totals["protein_g"], totals["fat_g"]),
        )
        return cur.lastrowid


def update_meal(meal_id: int, fields: dict) -> None:
    allowed = {"day", "eaten_at", "meal_type", "favorite"}
    cols = [k for k in fields if k in allowed]
    if not cols:
        return
    with connect() as con:
        con.execute(f"UPDATE meals SET {', '.join(f'{k}=?' for k in cols)} WHERE id=?",
                    (*(fields[k] for k in cols), meal_id))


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


def finish_meal(meal_id: int, result: dict, totals: dict) -> None:
    with connect() as con:
        con.execute(
            "UPDATE meals SET status='done', error=NULL, result=?, kcal=?, carbs_g=?, protein_g=?, fat_g=? WHERE id=?",
            (json.dumps(result, ensure_ascii=False), totals["kcal"], totals["carbs_g"],
             totals["protein_g"], totals["fat_g"], meal_id),
        )


def finish_meal_if_analyzing(meal_id: int, result: dict, totals: dict) -> None:
    """Early numbers: written only while the meal is still being analysed."""
    with connect() as con:
        con.execute(
            "UPDATE meals SET status='done', error=NULL, result=?, kcal=?, carbs_g=?, protein_g=?, fat_g=? "
            "WHERE id=? AND status='analyzing'",
            (json.dumps(result, ensure_ascii=False), totals["kcal"], totals["carbs_g"],
             totals["protein_g"], totals["fat_g"], meal_id),
        )


def fail_meal(meal_id: int, error: str) -> None:
    with connect() as con:
        con.execute("UPDATE meals SET status='error', error=? WHERE id=?", (error[:500], meal_id))


def delete_meal(meal_id: int) -> list[str]:
    """Delete the row; return all photo stems so the caller can remove the files."""
    with connect() as con:
        row = con.execute("SELECT photo, extra_photos FROM meals WHERE id=?", (meal_id,)).fetchone()
        con.execute("DELETE FROM meals WHERE id=?", (meal_id,))
    return meal_photo_stems(row) if row else []


def merge_meals(keep_id: int, drop_ids: list[int], photo: str | None, extra_photos: list[str],
                shared_by: int, meal_type: str, note: str) -> None:
    """Combine multiple meals into `keep_id` in one transaction; photo files stay on disk."""
    extra = json.dumps(extra_photos) if extra_photos else None
    with connect() as con:
        con.execute(
            "UPDATE meals SET photo=?, extra_photos=?, shared_by=?, meal_type=?, note=?, kind='meal', "
            "status='analyzing', error=NULL, result=NULL, kcal=0, carbs_g=0, protein_g=0, fat_g=0 WHERE id=?",
            (photo, extra, max(1, int(shared_by or 1)), meal_type, note, keep_id),
        )
        if drop_ids:
            marks = ",".join("?" for _ in drop_ids)
            con.execute(f"DELETE FROM meals WHERE id IN ({marks})", tuple(drop_ids))


def day_totals(day: str, exclude_id: int | None = None) -> dict:
    with connect() as con:
        row = con.execute(
            "SELECT COALESCE(SUM(kcal),0) kcal, COALESCE(SUM(carbs_g),0) carbs_g, "
            "COALESCE(SUM(protein_g),0) protein_g, COALESCE(SUM(fat_g),0) fat_g, COUNT(*) meals "
            "FROM meals WHERE day=? AND status='done' AND id IS NOT ?",
            (day, exclude_id),
        ).fetchone()
    return {k: (round(row[k], 1) if k != "meals" else row[k]) for k in row.keys()}


def totals_by_day(start: str, end: str) -> dict[str, dict]:
    with connect() as con:
        rows = con.execute(
            "SELECT day, SUM(kcal) kcal, SUM(carbs_g) carbs_g, SUM(protein_g) protein_g, "
            "SUM(fat_g) fat_g, COUNT(*) meals FROM meals "
            "WHERE status='done' AND day BETWEEN ? AND ? GROUP BY day",
            (start, end),
        ).fetchall()
    return {r["day"]: {k: (round(r[k], 1) if k != "meals" else r[k]) for k in r.keys() if k != "day"} for r in rows}


# ------------------------------------------- day reviews and other AI notes
# day_reviews is keyed by day; ai_notes by "<kind>:<day>" (week reviews, next-meal ideas).
def _read(table: str, col: str, key: str) -> dict | None:
    with connect() as con:
        row = con.execute(f"SELECT status, error, result FROM {table} WHERE {col}=?", (key,)).fetchone()
    if not row:
        return None
    return {"status": row["status"], "error": row["error"],
            "result": json.loads(row["result"]) if row["result"] else None}


def _write(table: str, col: str, key: str, status: str, result: dict | None, error: str | None) -> None:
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
                (key, status, error[:500] if error else None,
                 json.dumps(result, ensure_ascii=False) if result else None),
            )


def get_review(day: str) -> dict | None:
    return _read("day_reviews", "day", day)


def set_review(day: str, status: str, result: dict | None = None, error: str | None = None) -> None:
    _write("day_reviews", "day", day, status, result, error)


def get_note(key: str) -> dict | None:
    return _read("ai_notes", "key", key)


def set_note(key: str, status: str, result: dict | None = None, error: str | None = None) -> None:
    _write("ai_notes", "key", key, status, result, error)


def latest_note_key(lo: str, hi: str) -> str | None:
    """The greatest key in [lo, hi]; keys end in an ISO date, so that is the most recent."""
    with connect() as con:
        row = con.execute("SELECT MAX(key) k FROM ai_notes WHERE key BETWEEN ? AND ?", (lo, hi)).fetchone()
    return row["k"]

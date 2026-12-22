"""HTTP API + static UI. Analysis runs in a small thread pool; the browser
polls the meal row, so a phone that locks mid-analysis loses nothing."""
from __future__ import annotations

import asyncio
import io
import json
import re
import shutil
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps, UnidentifiedImageError
from pydantic import BaseModel, Field

from . import ai, db, nutrition

STATIC = Path(__file__).resolve().parent.parent / "static"
MAX_UPLOAD = 20 * 1024 * 1024
MAX_MEAL_PHOTOS = 10
DAY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MACROS = ("kcal", "carbs_g", "protein_g", "fat_g")
MealType = Literal["breakfast", "lunch", "dinner", "snack"]
# Kept out of what the AI sees: bookkeeping for the weight-trend correction.
PROFILE_PRIVATE = ("birth_year", "kcal_adjust", "kcal_adjust_day")

pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="analysis")


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init()
    yield


app = FastAPI(title="Diet Coach", lifespan=lifespan, docs_url=None, redoc_url=None)


# ------------------------------------------------------------------ helpers
def check_day(day: str) -> str:
    if not DAY_RE.match(day):
        raise HTTPException(400, "bad date")
    try:
        date.fromisoformat(day)
    except ValueError:
        raise HTTPException(400, "bad date") from None
    return day


def current_targets() -> dict | None:
    return nutrition.targets(db.get_profile(), date.today().year)


def profile_for_ai() -> dict | None:
    profile = db.get_profile()
    if not profile:
        return None
    out = {k: v for k, v in profile.items() if k not in PROFILE_PRIVATE and v not in (None, "")}
    out["age"] = date.today().year - profile["birth_year"]
    return out


def parse_when(eaten_at: str) -> datetime:
    try:
        return datetime.fromisoformat(eaten_at).replace(tzinfo=None)
    except ValueError:
        raise HTTPException(400, "bad eaten_at") from None


async def read_upload(photo: UploadFile | None) -> bytes | None:
    if photo is None or not photo.filename:
        return None
    raw = await photo.read(MAX_UPLOAD + 1)
    if len(raw) > MAX_UPLOAD:
        raise HTTPException(413, "photo too large")
    return raw


def open_image(raw: bytes) -> Image.Image:
    try:
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(400, "unreadable image") from None
    img.thumbnail((1568, 1568))
    return img


def save_photo(raw: bytes) -> str:
    """Normalise an upload to an upright JPEG plus a thumbnail; return the file stem."""
    stem = uuid.uuid4().hex
    try:
        with Image.open(io.BytesIO(raw)) as src:
            # Browser-shrunk canvas JPEGs are already upright RGB <= 1568px with no EXIF.
            # Validate by decoding the thumbnail (with libjpeg DCT draft) and avoid re-encoding the full image.
            if (
                src.format == "JPEG"
                and src.mode == "RGB"
                and max(src.size) <= 1568
                and not src.getexif()
            ):
                src.draft("RGB", (480, 480))
                src.thumbnail((480, 480))
                (db.PHOTO_DIR / f"{stem}.jpg").write_bytes(raw)
                src.save(db.PHOTO_DIR / f"{stem}_t.jpg", "JPEG", quality=80)
                return stem
            img = ImageOps.exif_transpose(src).convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(400, "unreadable image") from None
    img.thumbnail((1568, 1568))
    img.save(db.PHOTO_DIR / f"{stem}.jpg", "JPEG", quality=82)
    img.thumbnail((480, 480))
    img.save(db.PHOTO_DIR / f"{stem}_t.jpg", "JPEG", quality=80)
    return stem


def save_temp_photo(raw: bytes, dest: Path) -> None:
    open_image(raw).save(dest, "JPEG", quality=85)


def copy_photo(stem: str | None) -> str | None:
    """Give a repeated meal its own copy, so deleting either meal leaves the other's photo."""
    if not stem or not (db.PHOTO_DIR / f"{stem}.jpg").is_file():
        return None
    new = uuid.uuid4().hex
    for suffix in ("", "_t"):
        src = db.PHOTO_DIR / f"{stem}{suffix}.jpg"
        if src.is_file():
            shutil.copyfile(src, db.PHOTO_DIR / f"{new}{suffix}.jpg")
    return new


def clean_text(raw: dict, schema: dict) -> dict:
    """Coerce a flat reply of strings and string lists to the schema, with length caps."""
    out = {}
    for k, spec in schema["properties"].items():
        v = raw.get(k)
        if spec["type"] == "array":
            out[k] = [str(x)[:300] for x in (v if isinstance(v, list) else [])][:4]
        else:
            out[k] = str(v or "")[:1200]
    return out


def clamp_num(v) -> float:
    try:
        return round(min(max(float(v or 0), 0), 20000), 1)
    except (TypeError, ValueError):
        return 0.0


def clean_result(raw: dict) -> tuple[dict, dict]:
    """Clamp the model's numbers and total them here, so the stored totals
    always equal the sum of the items the user can see."""
    items = []
    for item in (raw.get("items") or [])[:20]:
        clean = {k: str(item.get(k) or "")[:120] for k in ("name_zh", "name_en", "portion_zh", "portion_en")}
        for k in ("grams", *MACROS):
            clean[k] = clamp_num(item.get(k))
        items.append(clean)
    result = {k: str(raw.get(k) or "")[:1500] for k in
              ("title_zh", "title_en", "assumptions_zh", "assumptions_en", "advice_zh", "advice_en")}
    result["is_food"] = bool(raw.get("is_food")) and bool(items)
    result["confidence"] = raw.get("confidence") if raw.get("confidence") in ("low", "medium", "high") else "low"
    result["items"] = items if result["is_food"] else []
    totals = {k: round(sum(i[k] for i in result["items"]), 1) for k in MACROS}
    return result, totals


# --------------------------------------------------------------- background
TEXT_KEYS = ("assumptions_zh", "assumptions_en", "advice_zh", "advice_en")


def stored_result(row) -> dict | None:
    return json.loads(row["result"]) if row is not None and row["status"] == "done" and row["result"] else None


def show_numbers(meal_id: int, early: dict) -> None:
    """The items and totals arrived before the advice: show them now, marked pending."""
    result, totals = clean_result(early)
    if not result["is_food"]:
        return  # nothing to show early; wait for the full answer
    result["pending"] = True
    db.finish_meal_if_analyzing(meal_id, result, totals)


def settle_meal(meal_id: int, result: dict, totals: dict) -> None:
    row = db.get_meal_row(meal_id)
    if row is None:  # deleted meanwhile
        return
    shown = stored_result(row)
    if shown and shown.get("pending") and shown.get("edited"):
        # The person changed the early numbers by hand: keep their items, add the text.
        shown.update({k: result[k] for k in TEXT_KEYS})
        shown.pop("pending")
        db.finish_meal(meal_id, shown, {k: row[k] for k in MACROS})
    else:
        db.finish_meal(meal_id, result, totals)


def fail_meal_analysis(meal_id: int, error: str) -> None:
    row = db.get_meal_row(meal_id)
    shown = stored_result(row)
    if shown and shown.get("pending"):  # the numbers made it; only the advice is missing
        shown.pop("pending")
        db.finish_meal(meal_id, shown, {k: row[k] for k in MACROS})
    else:
        db.fail_meal(meal_id, error)


def run_meal_analysis(meal_id: int, correction: str = "") -> None:
    try:
        row = db.get_meal_row(meal_id)
        if row is None:
            return
        consumed = db.day_totals(row["day"], exclude_id=meal_id)
        stems = db.meal_photo_stems(row)
        photos = [db.PHOTO_DIR / f"{s}.jpg" for s in stems]
        shared_by = int(row["shared_by"] or 1)
        context = {
            "eaten_at": row["eaten_at"],
            "meal_type": row["meal_type"],
            "note": row["note"] or None,
            "has_photo": bool(photos),
            **({"photo_count": len(photos)} if len(photos) > 1 else {}),
            **({"shared_by": shared_by} if shared_by > 1 else {}),
            **({"photo_kind": "nutrition_label"} if row["kind"] == "label" else {}),
            "person": profile_for_ai() or "no profile yet: give general advice",
            "daily_targets": current_targets(),
            "eaten_today_before_this_meal": consumed,
        }
        if correction and row["result"]:
            previous = db.meal_dict(row)["result"]
            previous.pop("pending", None)
            context["previous_estimate"] = previous
            context["correction"] = correction
        photo_arg = photos[0] if len(photos) == 1 else (photos if photos else None)
        raw = ai.analyze_meal(context, photo_arg, on_numbers=lambda early: show_numbers(meal_id, early))
        settle_meal(meal_id, *clean_result(raw))
    except ai.AIError as exc:
        fail_meal_analysis(meal_id, str(exc))
    except Exception as exc:  # a worker thread must never die silently
        fail_meal_analysis(meal_id, f"{type(exc).__name__}: {exc}")


def run_day_review(day: str, now: str) -> None:
    try:
        meals = []
        for row in db.meals_for_day(day):
            if row["status"] != "done":
                continue
            m = db.meal_dict(row)
            meals.append({
                "time": m["eaten_at"][11:16], "type": m["meal_type"],
                "title": m["result"]["title_en"],
                "items": [f'{i["name_zh"]} / {i["name_en"]} ({i["portion_en"]})' for i in m["result"]["items"]],
                **{k: m[k] for k in MACROS},
            })
        start = (date.fromisoformat(day) - timedelta(days=7)).isoformat()
        prev_end = (date.fromisoformat(day) - timedelta(days=1)).isoformat()
        context = {
            "day": day,
            "now": now,
            "person": profile_for_ai() or "no profile yet: give general advice",
            "daily_targets": current_targets(),
            "totals": db.day_totals(day),
            "meals": meals,
            "previous_7_days_logged_totals": db.totals_by_day(start, prev_end),
            "weight_log_kg": db.weight_history(),
        }
        db.set_review(day, "done", result=clean_text(ai.review_day(context), ai.REVIEW_SCHEMA))
    except ai.AIError as exc:
        db.set_review(day, "error", error=str(exc))
    except Exception as exc:
        db.set_review(day, "error", error=f"{type(exc).__name__}: {exc}")


def meal_brief(row) -> dict:
    m = db.meal_dict(row)
    return {"time": m["eaten_at"][11:16], "type": m["meal_type"],
            "title": f'{m["result"]["title_zh"]} / {m["result"]["title_en"]}',
            **{k: m[k] for k in MACROS}}


def run_suggest(day: str, now: str, request: str, menu: Path | None) -> None:
    key = f"suggest:{day}"
    try:
        targets, totals = current_targets(), db.day_totals(day)
        start = (date.fromisoformat(day) - timedelta(days=14)).isoformat()
        prev_end = (date.fromisoformat(day) - timedelta(days=1)).isoformat()
        recent = {db.meal_dict(r)["result"]["title_zh"] for r in db.meals_between(start, prev_end)}
        context = {
            "now": now,
            "person": profile_for_ai() or "no profile yet: give general advice",
            "daily_targets": targets,
            "eaten_today": totals,
            "remaining": {k: round(targets[k] - totals[k]) for k in MACROS} if targets else None,
            "meals_today": [meal_brief(r) for r in db.meals_for_day(day) if r["status"] == "done"],
            "recently_eaten": sorted(t for t in recent if t)[:30],
            "request": request or None,
            "has_menu_photo": menu is not None,
        }
        raw = ai.suggest_next(context, menu)
        options = []
        for o in (raw.get("options") or [])[:4]:
            clean = {k: str(o.get(k) or "")[:300] for k in
                     ("name_zh", "name_en", "portion_zh", "portion_en", "why_zh", "why_en")}
            clean.update({k: clamp_num(o.get(k)) for k in MACROS})
            options.append(clean)
        if not options:
            raise ai.AIError("no suggestions came back")
        db.set_note(key, "done", result={
            "intro_zh": str(raw.get("intro_zh") or "")[:600], "intro_en": str(raw.get("intro_en") or "")[:600],
            "options": options, "meals_at": totals["meals"]})
    except ai.AIError as exc:
        db.set_note(key, "error", error=str(exc))
    except Exception as exc:
        db.set_note(key, "error", error=f"{type(exc).__name__}: {exc}")
    finally:
        if menu is not None:
            menu.unlink(missing_ok=True)


def week_span(end: str) -> tuple[date, date]:
    last = date.fromisoformat(end)
    return last - timedelta(days=6), last


def run_week_review(end: str) -> None:
    key = f"week:{end}"
    try:
        first, last = week_span(end)
        totals = db.totals_by_day(first.isoformat(), last.isoformat())
        meals: dict[str, list] = {}
        for row in db.meals_between(first.isoformat(), last.isoformat()):
            meals.setdefault(row["day"], []).append(meal_brief(row))
        days = []
        for i in range(7):
            d = first + timedelta(days=i)
            iso = d.isoformat()
            days.append({"day": iso, "weekday": d.strftime("%A"),
                         **({"totals": totals[iso], "meals": meals.get(iso, [])} if iso in totals
                            else {"logged": False})})
        before = db.totals_by_day((first - timedelta(days=7)).isoformat(), (first - timedelta(days=1)).isoformat())
        previous = None
        if before:
            previous = {"days_logged": len(before),
                        **{f"avg_{k}": round(sum(d[k] for d in before.values()) / len(before)) for k in MACROS}}
        context = {
            "week": f"{first.isoformat()} to {last.isoformat()}",
            "person": profile_for_ai() or "no profile yet: give general advice",
            "daily_targets": current_targets(),
            "days": days,
            "previous_week": previous,
            "weight_log_kg": db.weight_history(),
        }
        db.set_note(key, "done", result=clean_text(ai.review_week(context), ai.WEEK_SCHEMA))
    except ai.AIError as exc:
        db.set_note(key, "error", error=str(exc))
    except Exception as exc:
        db.set_note(key, "error", error=f"{type(exc).__name__}: {exc}")


def latest_week(end: str) -> dict | None:
    """The most recent week review ending within the 7 days up to `end`."""
    first, last = week_span(end)
    key = db.latest_note_key(f"week:{first.isoformat()}", f"week:{last.isoformat()}")
    if not key:
        return None
    return {"end": key[5:], **db.get_note(key)}


def weight_state() -> dict:
    today = date.today()
    profile = db.get_profile()
    weights = db.weight_history(60)
    intake = db.totals_by_day((today - timedelta(days=nutrition.WINDOW_DAYS)).isoformat(), today.isoformat())
    return {"weights": weights[-8:],
            "check": nutrition.weight_check(profile, current_targets(), weights, intake, today)}


# ---------------------------------------------------------------------- API
class Profile(BaseModel):
    sex: Literal["male", "female"]
    birth_year: int = Field(ge=1900, le=2100)
    height_cm: float = Field(ge=80, le=250)
    weight_kg: float = Field(ge=20, le=350)
    body_fat_pct: float | None = Field(default=None, ge=3, le=70)
    activity: Literal["sedentary", "light", "moderate", "active"]
    goal: Literal["lose", "maintain", "gain"]
    conditions: str = Field(default="", max_length=600)
    preferences: str = Field(default="", max_length=600)


@app.get("/api/profile")
def read_profile():
    return {"profile": db.get_profile(), "targets": current_targets()}


@app.put("/api/profile")
def write_profile(profile: Profile):
    if profile.birth_year > date.today().year:
        raise HTTPException(422, "birth year is in the future")
    new, old = profile.model_dump(), db.get_profile()
    # The trend correction belongs to one goal and activity level; a change to either starts over.
    if old and (old["goal"], old["activity"]) == (new["goal"], new["activity"]):
        new.update({k: old[k] for k in ("kcal_adjust", "kcal_adjust_day") if k in old})
    db.save_profile(new, date.today().isoformat())
    return read_profile()


class WeighIn(BaseModel):
    kg: float = Field(ge=20, le=350)


@app.get("/api/weight")
def read_weight():
    return weight_state()


@app.post("/api/weight")
def log_weight(body: WeighIn):
    profile = db.get_profile()
    if not profile:
        raise HTTPException(409, "no profile yet")
    profile["weight_kg"] = body.kg
    db.save_profile(profile, date.today().isoformat())
    return {**read_profile(), **weight_state()}


class Adjust(BaseModel):
    delta: int = Field(default=0, ge=-nutrition.MAX_STEP, le=nutrition.MAX_STEP)
    reset: bool = False


@app.post("/api/targets/adjust")
def adjust_targets(body: Adjust):
    profile = db.get_profile()
    if not profile:
        raise HTTPException(409, "no profile yet")
    total = 0 if body.reset else int(profile.get("kcal_adjust") or 0) + body.delta
    profile["kcal_adjust"] = max(-nutrition.MAX_ADJUST, min(nutrition.MAX_ADJUST, total))
    profile["kcal_adjust_day"] = date.today().isoformat()
    db.save_profile(profile)
    return {**read_profile(), **weight_state()}


@app.get("/api/day/{day}")
def read_day(day: str):
    check_day(day)
    return {
        "day": day,
        "targets": current_targets(),
        "totals": db.day_totals(day),
        "meals": [db.meal_dict(r) for r in db.meals_for_day(day)],
        "review": db.get_review(day),
        "suggestion": db.get_note(f"suggest:{day}"),
    }


@app.post("/api/meals", status_code=201)
async def create_meal(
    eaten_at: str = Form(...),
    meal_type: MealType = Form(...),
    note: str = Form("", max_length=600),
    kind: Literal["meal", "label"] = Form("meal"),
    shared_by: int = Form(1, ge=1, le=20),
    photo: UploadFile | None = File(None),
    photos: list[UploadFile] | None = File(None),
):
    when = parse_when(eaten_at)
    note = note.strip()
    uploads: list[UploadFile] = []
    if photo is not None and photo.filename:
        uploads.append(photo)
    if photos:
        uploads.extend(p for p in photos if p is not None and p.filename)
    if len(uploads) > MAX_MEAL_PHOTOS:
        raise HTTPException(400, f"at most {MAX_MEAL_PHOTOS} photos per meal")
    raws = [raw for u in uploads if (raw := await read_upload(u)) is not None]
    if not raws and kind == "label":
        raise HTTPException(400, "a photo of the label is required")
    if not raws and not note:
        raise HTTPException(400, "a photo or a description is required")
    stems = list(await asyncio.gather(*(asyncio.to_thread(save_photo, r) for r in raws))) if raws else []
    cover, extra = (stems[0], stems[1:]) if stems else (None, [])
    meal_id = db.add_meal(when.date().isoformat(), when.isoformat(timespec="minutes"), meal_type, note,
                          cover, kind, extra_photos=extra, shared_by=shared_by)
    pool.submit(run_meal_analysis, meal_id)
    return db.meal_dict(db.get_meal_row(meal_id))


@app.get("/api/meals/{meal_id}")
def read_meal(meal_id: int):
    row = db.get_meal_row(meal_id)
    if row is None:
        raise HTTPException(404, "no such meal")
    return db.meal_dict(row)


@app.get("/api/favorites")
def favorites():
    return {"meals": [db.meal_dict(r) for r in db.favorites()]}


class Repeat(BaseModel):
    eaten_at: str = Field(max_length=40)
    meal_type: MealType | None = None


@app.post("/api/meals/{meal_id}/repeat", status_code=201)
def repeat_meal(meal_id: int, body: Repeat):
    """Log an earlier meal again from its stored numbers: no AI call, so it is instant."""
    row = db.get_meal_row(meal_id)
    if row is None:
        raise HTTPException(404, "no such meal")
    result = json.loads(row["result"]) if row["status"] == "done" and row["result"] else None
    if not result or not result["is_food"]:
        raise HTTPException(409, "nothing to repeat")
    when = parse_when(body.eaten_at)
    # The advice was written for the day it was first eaten.
    result.update(advice_zh="", advice_en="", repeated=True)
    result.pop("pending", None)
    copied = [c for s in db.meal_photo_stems(row) if (c := copy_photo(s))]
    cover, extra = (copied[0], copied[1:]) if copied else (None, [])
    new_id = db.add_done_meal(
        when.date().isoformat(), when.isoformat(timespec="minutes"), body.meal_type or row["meal_type"],
        row["note"], cover, row["kind"], result, {k: row[k] for k in MACROS},
        extra_photos=extra, shared_by=int(row["shared_by"] or 1))
    return db.meal_dict(db.get_meal_row(new_id))


class ItemEdit(BaseModel):
    index: int = Field(ge=0, le=50)
    grams: float = Field(ge=0, le=20000)


class MealEdit(BaseModel):
    eaten_at: str | None = Field(default=None, max_length=40)
    meal_type: MealType | None = None
    favorite: bool | None = None
    items: list[ItemEdit] | None = Field(default=None, max_length=20)


@app.patch("/api/meals/{meal_id}")
def edit_meal(meal_id: int, body: MealEdit):
    """Hand edits. `items` lists the items to keep with their new weights; an
    item's energy and macros scale with its weight, and items left out are dropped."""
    row = db.get_meal_row(meal_id)
    if row is None:
        raise HTTPException(404, "no such meal")
    fields: dict = {}
    if body.eaten_at is not None:
        when = parse_when(body.eaten_at)
        fields.update(day=when.date().isoformat(), eaten_at=when.isoformat(timespec="minutes"))
    if body.meal_type is not None:
        fields["meal_type"] = body.meal_type
    if body.favorite is not None:
        fields["favorite"] = int(body.favorite)
    if body.items is not None:
        result = json.loads(row["result"]) if row["status"] == "done" and row["result"] else None
        if not result or not result["is_food"]:
            raise HTTPException(409, "nothing to edit")
        old = result["items"]
        picked = [e.index for e in body.items]
        if not picked or len(set(picked)) != len(picked) or max(picked) >= len(old):
            raise HTTPException(400, "bad items")
        items = []
        for e in body.items:
            item = dict(old[e.index])
            if abs(e.grams - item["grams"]) > 0.05:
                if e.grams <= 0:
                    raise HTTPException(400, "bad grams")
                if item["grams"] > 0:
                    k = e.grams / item["grams"]
                    item.update({m: round(item[m] * k, 1) for m in MACROS})
                    item["portion_zh"] = item["portion_en"] = ""  # "1 bowl" no longer holds
                item["grams"] = round(e.grams, 1)
            items.append(item)
        if items != old:
            result.update(items=items, edited=True)
            db.finish_meal(meal_id, result, {m: round(sum(i[m] for i in items), 1) for m in MACROS})
    db.update_meal(meal_id, fields)
    return db.meal_dict(db.get_meal_row(meal_id))


class Reanalyze(BaseModel):
    correction: str = Field(default="", max_length=600)


@app.post("/api/meals/{meal_id}/reanalyze")
def reanalyze_meal(meal_id: int, body: Reanalyze):
    row = db.get_meal_row(meal_id)
    if row is None:
        raise HTTPException(404, "no such meal")
    if row["status"] == "analyzing" or (stored_result(row) or {}).get("pending"):
        raise HTTPException(409, "already analyzing")
    db.set_meal_analyzing(meal_id)
    pool.submit(run_meal_analysis, meal_id, body.correction.strip())
    return db.meal_dict(db.get_meal_row(meal_id))


@app.delete("/api/meals/{meal_id}", status_code=204)
def remove_meal(meal_id: int):
    if db.get_meal_row(meal_id) is None:
        raise HTTPException(404, "no such meal")
    for stem in db.delete_meal(meal_id):
        for suffix in ("", "_t"):
            (db.PHOTO_DIR / f"{stem}{suffix}.jpg").unlink(missing_ok=True)


class MergeMeals(BaseModel):
    meal_ids: list[int] = Field(min_length=2, max_length=10)
    shared_by: int = Field(default=1, ge=1, le=20)
    note: str = Field(default="", max_length=600)
    meal_type: MealType | None = None


@app.post("/api/meals/merge")
def merge_meals_api(body: MergeMeals):
    ids = list(dict.fromkeys(body.meal_ids))
    if len(ids) < 2:
        raise HTTPException(400, "select at least two meals")
    rows = [db.get_meal_row(mid) for mid in ids]
    if any(r is None for r in rows):
        raise HTTPException(404, "no such meal")
    if any(r["status"] == "analyzing" for r in rows):
        raise HTTPException(409, "a selected meal is still analyzing")
    rows.sort(key=lambda r: (r["eaten_at"], r["id"]))
    stems: list[str] = []
    for r in rows:
        stems.extend(db.meal_photo_stems(r))
    if len(stems) > MAX_MEAL_PHOTOS:
        raise HTTPException(400, f"at most {MAX_MEAL_PHOTOS} photos per meal")
    parts = [r["note"].strip() or (json.loads(r["result"]).get("title_zh", "") if r["result"] else "") for r in rows]
    note = body.note.strip() or "；".join(p for p in parts if p)[:600]
    if not stems and not note:
        raise HTTPException(400, "a photo or a description is required")
    keep, drop = rows[0], rows[1:]
    cover, extra = (stems[0], stems[1:]) if stems else (None, [])
    db.merge_meals(
        keep["id"], [r["id"] for r in drop], cover, extra,
        shared_by=body.shared_by, meal_type=body.meal_type or keep["meal_type"], note=note,
    )
    pool.submit(run_meal_analysis, keep["id"])
    return db.meal_dict(db.get_meal_row(keep["id"]))


class ReviewRequest(BaseModel):
    now: str = Field(default="", max_length=40)


@app.post("/api/day/{day}/review", status_code=202)
def start_review(day: str, body: ReviewRequest):
    check_day(day)
    if db.day_totals(day)["meals"] == 0:
        raise HTTPException(400, "no analysed meals on this day")
    review = db.get_review(day)
    if review and review["status"] == "analyzing":
        raise HTTPException(409, "already reviewing")
    db.set_review(day, "analyzing")
    pool.submit(run_day_review, day, body.now or datetime.now().isoformat(timespec="minutes"))
    return db.get_review(day)


@app.post("/api/day/{day}/suggest", status_code=202)
async def start_suggest(
    day: str,
    now: str = Form("", max_length=40),
    request: str = Form("", max_length=300),
    photo: UploadFile | None = File(None),
):
    check_day(day)
    key = f"suggest:{day}"
    note = db.get_note(key)
    if note and note["status"] == "analyzing":
        raise HTTPException(409, "already thinking")
    raw = await read_upload(photo)
    menu = None
    if raw is not None:  # the menu is only needed for this one call
        tmp = db.DATA_DIR / "tmp"
        tmp.mkdir(parents=True, exist_ok=True)
        menu = tmp / f"{uuid.uuid4().hex}.jpg"
        await asyncio.to_thread(save_temp_photo, raw, menu)
    db.set_note(key, "analyzing")
    pool.submit(run_suggest, day, now or datetime.now().isoformat(timespec="minutes"), request.strip(), menu)
    return db.get_note(key)


@app.get("/api/week/{end}")
def read_week(end: str):
    check_day(end)
    return {"week": latest_week(end)}


@app.post("/api/week/{end}/review", status_code=202)
def start_week_review(end: str):
    check_day(end)
    first, last = week_span(end)
    if not db.totals_by_day(first.isoformat(), last.isoformat()):
        raise HTTPException(400, "no analysed meals in this week")
    key = f"week:{end}"
    note = db.get_note(key)
    if note and note["status"] == "analyzing":
        raise HTTPException(409, "already reviewing")
    db.set_note(key, "analyzing")
    pool.submit(run_week_review, end)
    return {"week": latest_week(end)}


@app.get("/api/trend")
def trend(end: str, days: int = 7):
    check_day(end)
    days = min(max(days, 1), 90)
    last = date.fromisoformat(end)
    first = last - timedelta(days=days - 1)
    logged = db.totals_by_day(first.isoformat(), last.isoformat())
    empty = {"kcal": 0, "carbs_g": 0, "protein_g": 0, "fat_g": 0, "meals": 0}
    series = [{"day": d, **logged.get(d, empty)}
              for d in ((first + timedelta(days=i)).isoformat() for i in range(days))]
    return {"targets": current_targets(), "days": series, "weights": db.weight_history(60), "week": latest_week(end)}


@app.get("/photos/{name}")
def photo(name: str):
    if not re.fullmatch(r"[0-9a-f]{32}(_t)?\.jpg", name):
        raise HTTPException(404)
    path = db.PHOTO_DIR / name
    if not path.is_file():
        raise HTTPException(404)
    return FileResponse(path, headers={"Cache-Control": "private, max-age=31536000, immutable"})


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})


app.mount("/", StaticFiles(directory=STATIC), name="static")

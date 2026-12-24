"""Daily energy and macro targets from a body profile.

Generic sports-nutrition arithmetic, not a prescription: the AI advice layer
gets the user's stated conditions and is told to flag where these defaults
would not suit them (e.g. protein with kidney disease).
"""
from __future__ import annotations

from datetime import date, timedelta

ACTIVITY = {"sedentary": 1.2, "light": 1.375, "moderate": 1.55, "active": 1.725}
GOAL_ENERGY = {"lose": 0.80, "maintain": 1.00, "gain": 1.10}
# Higher protein in a deficit protects lean mass; maintain/gain sit in the 1.8–2.0 g/kg band.
GOAL_PROTEIN_G_PER_KG = {"lose": 2.2, "maintain": 1.8, "gain": 2.0}
GOAL_FAT_SHARE = {"lose": 0.25, "maintain": 0.28, "gain": 0.28}
MIN_KCAL = {"male": 1500, "female": 1200}


def targets(profile: dict | None, year: int) -> dict | None:
    if not profile:
        return None
    sex, kg, cm = profile["sex"], float(profile["weight_kg"]), float(profile["height_cm"])
    age = max(year - int(profile["birth_year"]), 0)
    body_fat = profile.get("body_fat_pct")

    if body_fat:  # Katch-McArdle: better than Mifflin when lean mass is known
        bmr = 370 + 21.6 * kg * (1 - body_fat / 100)
    else:  # Mifflin-St Jeor
        bmr = 10 * kg + 6.25 * cm - 5 * age + (5 if sex == "male" else -161)

    tdee = bmr * ACTIVITY[profile["activity"]]
    formula = round(max(tdee * GOAL_ENERGY[profile["goal"]], MIN_KCAL[sex]) / 10) * 10
    # kcal_adjust is the correction the user accepted from their own weight trend.
    kcal = max(formula + int(profile.get("kcal_adjust") or 0), MIN_KCAL[sex])

    # Protein per kg overshoots at high body weight; cap the reference weight
    # at the weight this height would have at BMI 25.
    m = cm / 100
    bmi = kg / (m * m)
    ref_kg = min(kg, 25 * m * m)
    protein = ref_kg * GOAL_PROTEIN_G_PER_KG[profile["goal"]]
    fat = kcal * GOAL_FAT_SHARE[profile["goal"]] / 9
    carbs = max((kcal - protein * 4 - fat * 9) / 4, 0)

    return {
        "age": age,
        "bmi": round(bmi, 1),
        "bmr": round(bmr),
        "tdee": round(tdee),
        "kcal": kcal,
        "kcal_adjust": kcal - formula,
        "carbs_g": round(carbs),
        "protein_g": round(protein),
        "fat_g": round(fat),
    }


# ------------------------------------------------------------ weight check
KCAL_PER_KG = 7700          # energy in a kilogram of body weight change
WINDOW_DAYS = 28
MIN_WEIGH_INS, MIN_SPAN_DAYS = 3, 14
MAX_STEP, MAX_ADJUST = 200, 600
# Per goal: acceptable weekly change as % of body weight (low, high), and the rate to aim for.
GOAL_RATE = {"lose": (-1.0, -0.25, -0.5), "maintain": (-0.25, 0.25, 0.0), "gain": (0.1, 0.5, 0.25)}


def weight_check(profile: dict | None, tg: dict | None, weights: list[dict],
                 intake: dict[str, dict], today: date) -> dict | None:
    """Compare the weigh-in trend with the goal and say whether the energy target should move.

    Only weigh-ins since the last accepted adjustment count, so one trend is
    never used to move the target twice.
    """
    if not profile or not tg:
        return None
    start = today - timedelta(days=WINDOW_DAYS)
    if profile.get("kcal_adjust_day"):
        start = max(start, date.fromisoformat(profile["kcal_adjust_day"]))
    pts = [(date.fromisoformat(w["day"]), float(w["kg"])) for w in weights]
    pts = sorted(p for p in pts if start <= p[0] <= today)
    span = (pts[-1][0] - pts[0][0]).days if pts else 0
    out = {"status": "need_data", "weigh_ins": len(pts), "span_days": span,
           "need_weigh_ins": MIN_WEIGH_INS, "need_days": MIN_SPAN_DAYS}
    if len(pts) < MIN_WEIGH_INS or span < MIN_SPAN_DAYS:
        return out

    xs = [(d - pts[0][0]).days for d, _ in pts]
    ys = [kg for _, kg in pts]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / sum((x - mx) ** 2 for x in xs)
    per_week, kg = slope * 7, ys[-1]
    pct = per_week / kg * 100
    low, high, aim = GOAL_RATE[profile["goal"]]
    out.update(from_kg=ys[0], to_kg=kg, kg_per_week=round(per_week, 2),
               aim_kg_per_week=round(aim / 100 * kg, 2), goal=profile["goal"])
    if low <= pct <= high:
        out["status"] = "on_track"
        return out

    # Off the goal. Whether the target is to blame depends on what was eaten:
    # with a thin diary there is no telling, and if intake was itself off the
    # target, that explains the miss and the target should stay.
    days = [(pts[0][0] + timedelta(days=i)).isoformat() for i in range((today - pts[0][0]).days + 1)]
    logged = [intake[d]["kcal"] for d in days if d in intake]
    out.update(logged_days=len(logged), window_days=len(days))
    if len(logged) < len(days) / 2:
        out["status"] = "need_diary"
        return out
    avg = sum(logged) / len(logged)
    out["avg_kcal"] = round(avg)
    if pct > high and avg > tg["kcal"] * 1.1:
        out["status"] = "over_target"
        return out
    if pct < low and avg < tg["kcal"] * 0.9:
        out["status"] = "under_target"
        return out

    step = (aim - pct) / 100 * kg * KCAL_PER_KG / 7
    step = round(max(-MAX_STEP, min(MAX_STEP, step)) / 50) * 50
    current = tg["kcal_adjust"]
    step = max(-MAX_ADJUST, min(MAX_ADJUST, current + step)) - current
    new_kcal = max(tg["kcal"] + step, MIN_KCAL[profile["sex"]])
    step = new_kcal - tg["kcal"]
    if step == 0:
        out["status"] = "on_track"
        return out
    out.update(status="adjust", delta=step, new_kcal=new_kcal)
    return out

"""Random sequences of diary operations, checked after every step against a plain dict model."""

import json
import math
import tempfile
from typing import get_args

import pytest
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, initialize, invariant, rule, run_state_machine_as_test

from dietcoach import db

DAYS = ("2026-11-15", "2026-11-16", "2026-11-17")
MACROS = ("kcal", "carbs_g", "protein_g", "fat_g")
ZERO = dict.fromkeys(MACROS, 0)

days = st.sampled_from(DAYS)
kinds = st.sampled_from(get_args(db.MealKind))
shares = st.integers(1, 20)
# One decimal, like everything server.py stores.
totals = st.fixed_dictionaries({k: st.integers(0, 200_000).map(lambda n: n / 10) for k in MACROS})
bad_numbers = st.one_of(st.floats(max_value=0, exclude_max=True), st.just(math.nan), st.just(math.inf))
photo_counts = st.integers(0, 3)
pick = st.integers(0, 99)


class DiaryMachine(RuleBasedStateMachine):
    """`self.meals` maps id -> the columns the diary should hold for that meal."""

    def __init__(self):
        super().__init__()
        self.meals: dict[int, dict] = {}
        self.deleted: list[int] = []
        self.stems = 0

    @initialize(day=days, n=photo_counts)
    def start(self, day, n):
        db.init()
        self.add_meal(day=day, kind="meal", shared_by=1, n=n)

    # ---- helpers
    def new_stems(self, n):
        self.stems += n
        return [f"s{i}" for i in range(self.stems - n, self.stems)]

    def any_id(self, n):
        """Usually a live meal; one time in ten, one deleted or never created."""
        ids = [*self.meals] if self.meals and n < 90 else [*self.deleted[-2:], 10**9]
        return ids[n % len(ids)]

    def expect(self, meal_id, **changes):
        if meal_id in self.meals:
            self.meals[meal_id].update(changes)

    # ---- rules
    @rule(day=days, kind=kinds, shared_by=shares, n=photo_counts)
    def add_meal(self, day, kind, shared_by, n):
        stems = self.new_stems(n)
        cover, extra = (stems[0], stems[1:]) if stems else (None, None)
        meal_id = db.add_meal(day, f"{day}T12:00", "lunch", "", cover, kind, extra, shared_by)
        assert meal_id not in self.meals and meal_id not in self.deleted
        self.meals[meal_id] = {"day": day, "kind": kind, "shared_by": shared_by, "stems": stems}
        self.expect(meal_id, status="analyzing", result=None, favorite=0, **ZERO)

    @rule(day=days, kind=kinds, shared_by=shares, n=photo_counts, numbers=totals)
    def add_done_meal(self, day, kind, shared_by, n, numbers):
        stems = self.new_stems(n)
        cover, extra = (stems[0], stems[1:]) if stems else (None, None)
        meal_id = db.add_done_meal(
            day, f"{day}T12:00", "lunch", "", cover, kind, {"repeated": True}, numbers, extra, shared_by
        )
        assert meal_id not in self.meals and meal_id not in self.deleted
        self.meals[meal_id] = {"day": day, "kind": kind, "shared_by": shared_by, "stems": stems}
        self.expect(meal_id, status="done", result={"repeated": True}, favorite=0, **numbers)

    @rule(n=pick)
    def reanalyze(self, n):
        meal_id = self.any_id(n)
        db.set_meal_analyzing(meal_id)
        self.expect(meal_id, status="analyzing")

    @rule(n=pick, numbers=totals)
    def finish_meal(self, n, numbers):
        meal_id = self.any_id(n)
        db.finish_meal(meal_id, {"final": True}, numbers)
        self.expect(meal_id, status="done", result={"final": True}, **numbers)

    @rule(n=pick, numbers=totals, in_flight=st.booleans())
    def finish_meal_if_analyzing(self, n, numbers, in_flight):
        analyzing = [i for i, m in self.meals.items() if m["status"] == "analyzing"]
        meal_id = analyzing[n % len(analyzing)] if in_flight and analyzing else self.any_id(n)
        before = db.get_meal_row(meal_id)
        db.finish_meal_if_analyzing(meal_id, {"early": True, "pending": True}, numbers)
        if before is not None and before["status"] in ("done", "error"):
            assert dict(db.get_meal_row(meal_id)) == dict(before)
        else:
            self.expect(meal_id, status="done", result={"early": True, "pending": True}, **numbers)

    @rule(n=pick)
    def fail_meal(self, n):
        meal_id = self.any_id(n)
        db.fail_meal(meal_id, "x" * 600)
        self.expect(meal_id, status="error")

    @rule(n=pick, fields=st.fixed_dictionaries({}, optional={"day": days, "favorite": st.integers(0, 1)}))
    def update_meal(self, n, fields):
        meal_id = self.any_id(n)
        db.update_meal(meal_id, {**fields, "status": "done", "kcal": -1, "id": 1})  # not editable: ignored
        self.expect(meal_id, **fields)

    @rule(keep=pick, drops=st.lists(pick, max_size=3), shared_by=shares, forget_photo=st.booleans())
    def merge_meals(self, keep, drops, shared_by, forget_photo):
        keep_id, drop_ids = self.any_id(keep), [self.any_id(n) for n in drops]
        merged = [i for i in dict.fromkeys([keep_id, *drop_ids]) if i in self.meals]
        stems = [s for i in merged for s in self.meals[i]["stems"]]
        given = stems[:-1] if forget_photo else stems
        cover, extra = (given[0], given[1:]) if given else (None, [])

        def merge():
            db.merge_meals(keep_id, drop_ids, cover, extra, shared_by, "dinner", "")

        if keep_id in drop_ids or keep_id not in self.meals or given != stems:
            with pytest.raises(ValueError):
                merge()
            return  # the model is unchanged, so the invariants check the diary is too
        merge()
        assert db.get_meal_row(keep_id) is not None
        for i in merged[1:]:
            del self.meals[i]
            self.deleted.append(i)
        self.expect(keep_id, status="analyzing", result=None, kind="meal", shared_by=shared_by, stems=stems, **ZERO)

    @rule(n=pick)
    def delete_meal(self, n):
        meal_id = self.any_id(n)
        gone = self.meals.pop(meal_id, None)
        assert db.delete_meal(meal_id) == (gone["stems"] if gone else [])
        if gone:
            self.deleted.append(meal_id)

    @rule()
    def restart(self):
        db.init()
        for meal in self.meals.values():
            if meal["status"] == "analyzing":
                meal["status"] = "error"
            elif meal["status"] == "done":
                meal["result"] = {k: v for k, v in meal["result"].items() if k != "pending"}

    @rule(n=pick, numbers=totals, macro=st.sampled_from(MACROS), bad=bad_numbers, shared_by=st.integers(-3, 0))
    def refused_writes(self, n, numbers, macro, bad, shared_by):
        meal_id, broken = self.any_id(n), {**numbers, macro: bad}
        for write in (
            lambda: db.finish_meal(meal_id, {}, broken),
            lambda: db.finish_meal_if_analyzing(meal_id, {}, broken),
            lambda: db.add_done_meal(DAYS[0], "", "lunch", "", None, "meal", {}, broken),
            lambda: db.add_done_meal(DAYS[0], "", "lunch", "", None, "meal", {}, numbers, None, shared_by),
            lambda: db.add_meal(DAYS[0], "", "lunch", "", None, "meal", None, shared_by),
        ):
            with pytest.raises(ValueError):
                write()

    # ---- invariants
    @invariant()
    def diary_matches_the_model(self):
        with db.connect() as con:
            rows = con.execute("SELECT * FROM meals").fetchall()
        actual = {
            r["id"]: {
                **{k: r[k] for k in ("day", "kind", "shared_by", "status", "favorite", *MACROS)},
                "stems": db.meal_photo_stems(r),
                "result": json.loads(r["result"]) if r["result"] else None,
            }
            for r in rows
        }
        assert actual == self.meals

    @invariant()
    def every_row_is_valid(self):
        with db.connect() as con:
            for r in con.execute("SELECT * FROM meals"):
                assert r["status"] in ("analyzing", "done", "error")
                assert r["kind"] in ("meal", "label")
                assert isinstance(r["shared_by"], int) and r["shared_by"] >= 1
                assert all(math.isfinite(r[k]) and r[k] >= 0 for k in MACROS)
                assert r["error"] is None or len(r["error"]) <= 500

    @invariant()
    def totals_agree(self):
        for day in DAYS:
            done = [r for r in db.meals_for_day(day) if r["status"] == "done"]
            summed = {**{k: round(math.fsum(r[k] for r in done), 1) for k in MACROS}, "meals": len(done)}
            assert db.day_totals(day) == summed
            assert db.totals_by_day(day, day) == ({day: summed} if done else {})


def test_diary_state_machine(tmp_path, monkeypatch):
    class Machine(DiaryMachine):
        def __init__(self):
            super().__init__()
            root = type(db.DATA_DIR)(tempfile.mkdtemp(dir=tmp_path))  # a fresh diary for each example
            monkeypatch.setattr(db, "DATA_DIR", root)
            monkeypatch.setattr(db, "PHOTO_DIR", root / "photos")

    run_state_machine_as_test(Machine)

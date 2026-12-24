"""Every test runs against a throwaway diary, never the one in data/."""

import os
import tempfile

import pytest
from hypothesis import settings

# Set before anything imports dietcoach.db, which reads it once: even a test that
# forgets the `diary` fixture then lands in a scratch directory.
_scratch = tempfile.TemporaryDirectory(prefix="dietcoach-tests-")
os.environ["DIETCOACH_DATA"] = _scratch.name

settings.register_profile("default_ci", max_examples=50, stateful_step_count=30, deadline=None, derandomize=True)
settings.register_profile("deep", max_examples=1000, stateful_step_count=60, deadline=None)
settings.load_profile(os.environ.get("HYPOTHESIS_PROFILE", "default_ci"))


@pytest.fixture()
def diary(tmp_path, monkeypatch):
    """The db module pointed at an empty tmp_path; the test calls init() itself."""
    from dietcoach import db

    monkeypatch.setenv("DIETCOACH_DATA", str(tmp_path))
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    monkeypatch.setattr(db, "PHOTO_DIR", tmp_path / "photos")
    return db

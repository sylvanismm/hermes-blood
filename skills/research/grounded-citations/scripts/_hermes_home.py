"""Where hermes keeps its data: HERMES_BLOOD_HOME, or hermes-blood in LOCALAPPDATA."""

import os
from pathlib import Path


def get_hermes_home() -> Path:
    val = os.environ.get("HERMES_BLOOD_HOME", "").strip()
    return Path(val) if val else Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "hermes-blood"

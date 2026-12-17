import json
import os
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def lil_home() -> Path:
    """Documents/LIL, or LIL_HOME if set (used by tests and custom set-ups)."""
    env = os.environ.get("LIL_HOME")
    return Path(env) if env else Path.home() / "Documents" / "LIL"


def load(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))

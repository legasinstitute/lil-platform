import json
import os
from importlib import resources
from pathlib import Path


def lil_home() -> Path:
    """Documents/LIL, or LIL_HOME if set (used by tests and custom set-ups)."""
    env = os.environ.get("LIL_HOME")
    return Path(env) if env else Path.home() / "Documents" / "LIL"


def data_bytes(name: str) -> bytes:
    """Bundled data file; works from source and from inside lil-check.pyz."""
    return resources.files("lilcheck").joinpath("data", name).read_bytes()


def load(name: str):
    return json.loads(data_bytes(name).decode("utf-8"))

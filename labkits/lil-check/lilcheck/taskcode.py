"""Task codes: proof that a lab check passed on this learner's machine.

The learner's lab key comes from their LIL account (my.legasinstitute.com, any course page). `lil-check login KEY`
stores it in the LIL folder. When a check passes, lil-check prints a task code made from the lab key and the check name.
The learner pastes it into the Task step in Moodle; the portal recomputes it from the same lab key to confirm.
The same function lives in portal/students/labkeys.py; tests on both sides use the same example."""
import base64
import hashlib
import hmac
import re

from .paths import lil_home

KEY_RE = re.compile(r"^[A-Z2-7]{4}(-[A-Z2-7]{4}){3}$")


def normalise_key(text):
    k = re.sub(r"[^A-Z2-7]", "", (text or "").upper())
    return "-".join(k[i:i + 4] for i in range(0, 16, 4)) if len(k) == 16 else None


def task_code(lab_key, check):
    mac = hmac.new((normalise_key(lab_key) or "").replace("-", "").encode(), f"lil-task:{check}".encode(), hashlib.sha256).digest()
    c = base64.b32encode(mac).decode()[:10]
    return f"TASK-{c[:5]}-{c[5:]}"


def key_file():
    return lil_home() / ".lab-key"


def saved_key():
    try:
        return normalise_key(key_file().read_text(encoding="utf-8"))
    except OSError:
        return None


def login(text):
    k = normalise_key(text)
    if not k:
        return "That is not a lab key. Copy it from any course page in your LIL account: four groups of four letters and digits."
    lil_home().mkdir(parents=True, exist_ok=True)
    key_file().write_text(k + "\n", encoding="utf-8")
    return f"Lab key saved. When a lab passes, lil-check prints your task code."


def footer(check):
    k = saved_key()
    if not k:
        return ("Task code: not shown yet. Save your lab key once (it is on every course page in your LIL account):\n"
                "  lil-check login XXXX-XXXX-XXXX-XXXX")
    return f"Task code: {task_code(k, check)}\nPaste it into this Mission's Task step in your course."

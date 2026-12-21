"""Lab keys and task codes. Same task_code as labkits/lil-check/lilcheck/taskcode.py (shared test example)."""
import base64
import hashlib
import hmac
import re

from django.conf import settings


def _norm(text):
    k = re.sub(r"[^A-Z2-7]", "", (text or "").upper())
    return k if len(k) == 16 else ""


def lab_key(student):
    secret = hashlib.sha256(("lil-lab-key:" + settings.SECRET_KEY).encode()).digest()
    raw = base64.b32encode(hmac.new(secret, student.student_number.encode(), hashlib.sha256).digest()).decode()[:16]
    return "-".join(raw[i:i + 4] for i in range(0, 16, 4))


def task_code(key, check):
    mac = hmac.new(_norm(key).encode(), f"lil-task:{check}".encode(), hashlib.sha256).digest()
    c = base64.b32encode(mac).decode()[:10]
    return f"TASK-{c[:5]}-{c[5:]}"


def verify(student, check, code):
    given = re.sub(r"[^A-Z2-7]", "", (code or "").upper().replace("TASK", ""))
    want = task_code(lab_key(student), check).replace("TASK-", "").replace("-", "")
    return hmac.compare_digest(given, want)

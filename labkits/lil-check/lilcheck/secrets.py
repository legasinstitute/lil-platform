"""Find values that look like secrets in files a learner submits. Reports file and line, never the value."""
import re

PATTERNS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("BitLocker-style recovery key", re.compile(r"\b\d{6}(?:-\d{6}){7}\b")),
    ("password or PIN value", re.compile(r"(?i)\b(password|passwd|passphrase|pin|pwd)\b\s*[:=]\s*\S{4,}")),
    ("API key or token", re.compile(r"\b(?:ghp_|github_pat_|sk-|xox[bp]-|AKIA)[A-Za-z0-9_\-]{10,}")),
    ("long secret-looking string", re.compile(r"\b[A-Za-z0-9+/_\-]{40,}={0,2}\b")),
]
_HASH_LINE = re.compile(r"(?i)sha-?256|checksum|hash")
_HEX64 = re.compile(r"^[0-9a-fA-F]{64}$")


def scan_text(text):
    """Yield (line_number, kind) for suspicious lines."""
    for n, line in enumerate(text.splitlines(), 1):
        for kind, rx in PATTERNS:
            m = rx.search(line)
            if not m:
                continue
            if kind == "long secret-looking string" and (_HEX64.match(m.group(0)) and _HASH_LINE.search(line) or "/" in m.group(0) and "http" in line):
                continue  # published checksums and URLs are expected
            if kind == "password or PIN value" and re.search(r"(?i)[:=]\s*(yes|no|on|off|not-supported|\"\"|''|none|n/a)\b", line):
                continue  # baseline answers such as "password_manager: yes"
            yield n, kind
            break


def scan_files(paths):
    hits = []
    for p in paths:
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        hits += [(p.name, n, k) for n, k in scan_text(text)]
    return hits

"""The second factor: passkeys (WebAuthn), an authenticator app (TOTP, RFC 6238) as the other way in, and recovery codes.

Cloudflare Access proves the email address first. This proves the person again: at each new session, and within the last
ten minutes before a risky action (perms.require).
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import struct
import time
from datetime import timedelta
from urllib.parse import quote, urlsplit

import webauthn
from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from webauthn.helpers import base64url_to_bytes, bytes_to_base64url
from webauthn.helpers.structs import (AuthenticatorSelectionCriteria, PublicKeyCredentialDescriptor, ResidentKeyRequirement,
                                      UserVerificationRequirement)

from . import crypto, mailer
from .models import Authenticator, Person, RecoveryCode

MAX_FAILS, LOCK_MINUTES, CHALLENGE_SECONDS = 5, 15, 300


# ---------- the page or form the person was on ----------
def remember(request, page: str):
    """Keep what the person was doing, so that it can be finished after the check instead of typed again."""
    request.session["reauth_next"] = page if request.method == "POST" else request.get_full_path()
    request.session.pop("resume", None)
    if request.method == "POST" and not request.FILES:
        data = {k: v for k, v in request.POST.lists() if k != "csrfmiddlewaretoken"}
        if len(json.dumps(data)) < 60_000:
            request.session["resume"] = {"path": request.path, "data": data, "at": time.time()}


def resume(request):
    """The unfinished form, once. None when there is none or it is old."""
    r = request.session.pop("resume", None)
    return r if r and time.time() - r["at"] < 900 else None


def confirmed(request):
    request.session["mfa_at"] = timezone.now().timestamp()
    request.session.cycle_key()  # a session id from before the check is worth nothing after it


def session_ok(request) -> bool:
    at = request.session.get("mfa_at")
    return bool(at) and timezone.now().timestamp() - float(at) < settings.MFA_SESSION_SECONDS


# ---------- too many wrong tries ----------
def locked(person) -> bool:
    return bool(person.mfa_locked_until and person.mfa_locked_until > timezone.now())


def failed(person) -> bool:
    """Count a wrong try. True when it locks the person out for a while."""
    Person.objects.filter(pk=person.pk).update(mfa_fails=F("mfa_fails") + 1)
    person.refresh_from_db(fields=["mfa_fails"])
    if person.mfa_fails < MAX_FAILS:
        return False
    person.mfa_fails, person.mfa_locked_until = 0, timezone.now() + timedelta(minutes=LOCK_MINUTES)
    person.save(update_fields=["mfa_fails", "mfa_locked_until"])
    mailer.queue(person.email, "LIL Console: too many wrong codes",
                 f"Hello {person.name},\n\nSomeone who has your email code entered {MAX_FAILS} wrong security codes in the LIL Console. "
                 f"New tries are blocked for {LOCK_MINUTES} minutes.\n\nIf this was not you, change the password of your email account now and tell an Owner.")
    return True


def cleared(person):
    if person.mfa_fails or person.mfa_locked_until:
        Person.objects.filter(pk=person.pk).update(mfa_fails=0, mfa_locked_until=None)


# ---------- passkeys ----------
def _site():
    u = urlsplit(settings.CONSOLE_URL)
    return u.hostname, f"{u.scheme}://{u.netloc}"


def _new_challenge(request, use: str) -> bytes:
    c = secrets.token_bytes(32)
    request.session["passkey"] = {"c": bytes_to_base64url(c), "at": time.time(), "use": use}
    return c


def _challenge(request, use: str) -> bytes | None:
    p = request.session.pop("passkey", None)  # one try for each challenge
    return base64url_to_bytes(p["c"]) if p and p["use"] == use and time.time() - p["at"] < CHALLENGE_SECONDS else None


def _known(person):
    return [PublicKeyCredentialDescriptor(id=base64url_to_bytes(a.credential_id)) for a in person.authenticators.filter(kind="passkey")]


def register_options(request, person) -> str:
    return webauthn.options_to_json(webauthn.generate_registration_options(
        rp_id=_site()[0], rp_name="LIL Console", user_name=person.email, user_display_name=person.name,
        user_id=hashlib.sha256(f"lil-console:{person.pk}".encode()).digest(), challenge=_new_challenge(request, "register"),
        authenticator_selection=AuthenticatorSelectionCriteria(resident_key=ResidentKeyRequirement.PREFERRED,
                                                               user_verification=UserVerificationRequirement.PREFERRED),
        exclude_credentials=_known(person)))


def register_finish(request, person, credential: dict, label: str) -> Authenticator | None:
    challenge = _challenge(request, "register")
    if not challenge:
        return None
    host, origin = _site()
    try:
        v = webauthn.verify_registration_response(credential=credential, expected_challenge=challenge, expected_rp_id=host, expected_origin=origin)
    except Exception:  # noqa: BLE001 - whatever is wrong with it, it is not a passkey for this site
        return None
    cid = bytes_to_base64url(v.credential_id)
    if Authenticator.objects.filter(kind="passkey", credential_id=cid).exists():
        return None
    return Authenticator.objects.create(person=person, kind="passkey", label=label[:80] or "Passkey", credential_id=cid,
                                        public_key=bytes_to_base64url(v.credential_public_key), counter=v.sign_count)


def check_options(request, person) -> str:
    return webauthn.options_to_json(webauthn.generate_authentication_options(
        rp_id=_site()[0], challenge=_new_challenge(request, "check"), allow_credentials=_known(person)))


def check_finish(request, person, credential: dict) -> bool:
    challenge = _challenge(request, "check")
    a = person.authenticators.filter(kind="passkey", credential_id=str(credential.get("id", ""))).first()
    if not challenge or not a:
        return False
    host, origin = _site()
    try:
        v = webauthn.verify_authentication_response(
            credential=credential, expected_challenge=challenge, expected_rp_id=host, expected_origin=origin,
            credential_public_key=base64url_to_bytes(a.public_key), credential_current_sign_count=a.counter)
    except Exception:  # noqa: BLE001
        return False
    a.counter, a.last_used_at = v.new_sign_count, timezone.now()
    a.save(update_fields=["counter", "last_used_at"])
    return True


# ---------- authenticator app ----------
def new_app_secret() -> str:
    return base64.b32encode(secrets.token_bytes(20)).decode()


def app_uri(person, secret: str) -> str:
    return f"otpauth://totp/{quote('LIL Console:' + person.email)}?secret={secret}&issuer={quote('LIL Console')}"


def code_at(secret: str, step: int) -> str:
    mac = hmac.new(base64.b32decode(secret), struct.pack(">Q", step), hashlib.sha1).digest()
    o = mac[-1] & 15
    return f"{(struct.unpack('>I', mac[o:o + 4])[0] & 0x7FFFFFFF) % 1_000_000:06d}"


def matching_step(secret: str, code: str, after: int = 0) -> int:
    """The time step this code belongs to, allowing 30 seconds either way, or 0. A code never works twice."""
    now = int(time.time()) // 30
    code = "".join(c for c in code if c.isascii() and c.isdigit())
    return next((s for s in (now, now - 1, now + 1) if s > after and hmac.compare_digest(code_at(secret, s), code)), 0)


def app_ok(person, code: str) -> bool:
    with transaction.atomic():
        for a in person.authenticators.select_for_update().filter(kind="app"):
            step = matching_step(crypto.unseal(a.secret), code, a.counter)
            if step:
                a.counter, a.last_used_at = step, timezone.now()
                a.save(update_fields=["counter", "last_used_at"])
                return True
    return False


# ---------- recovery codes ----------
def _plain(code: str) -> str:
    return "".join(c for c in code.lower() if c.isalnum())


def new_recovery_codes(person) -> list[str]:
    alphabet = "abcdefghjkmnpqrstuvwxyz23456789"  # no letters that look like numbers
    codes = ["-".join("".join(secrets.choice(alphabet) for _ in range(5)) for _ in range(2)) for _ in range(10)]
    with transaction.atomic():
        person.recovery_codes.all().delete()
        RecoveryCode.objects.bulk_create([RecoveryCode(person=person, digest=crypto.digest(_plain(c))) for c in codes])
    return codes


def recovery_ok(person, code: str) -> bool:
    return RecoveryCode.objects.filter(person=person, digest=crypto.digest(_plain(code)), used_at__isnull=True).update(used_at=timezone.now()) == 1


def reset(person):
    person.authenticators.all().delete()
    person.recovery_codes.all().delete()
    Person.objects.filter(pk=person.pk).update(mfa_fails=0, mfa_locked_until=None)


def tell(person, what: str):
    mailer.queue(person.email, f"LIL Console: {what}",
                 f"Hello {person.name},\n\nThis happened on your LIL Console account: {what}.\n\n"
                 "If it was not you, change the password of your email account now and tell an Owner.")

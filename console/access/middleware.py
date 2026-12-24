"""Console request plumbing.

Cloudflare Access is the Console's authenticator: it verifies the signed `Cf-Access-Jwt-Assertion`
it sets (email one-time PIN against the allow-list), and the Console logs the matching Person straight
in — there is no second login. The person's permissions in the Console then decide what they can do.
"""
from __future__ import annotations

import json
import time
import urllib.request

from django.conf import settings
from django.contrib.auth import get_user_model, login
from django.shortcuts import render
from django.utils import timezone

from .models import Person

_MODEL_BACKEND = "django.contrib.auth.backends.ModelBackend"
_jwks_cache = {"keys": None, "at": 0.0}


def _jwks(team_domain):
    now = time.time()
    if not _jwks_cache["keys"] or now - _jwks_cache["at"] > 3600:
        url = f"https://{team_domain}/cdn-cgi/access/certs"
        with urllib.request.urlopen(url, timeout=5) as r:  # noqa: S310 (fixed Cloudflare host)
            _jwks_cache["keys"] = json.loads(r.read())
            _jwks_cache["at"] = now
    return _jwks_cache["keys"]


def verified_cf_email(request) -> str | None:
    """The email Cloudflare Access authenticated, or None.

    In production the signed JWT is verified (audience + issuer + signature). When JWT verification is
    off (tests/local), the plain forwarded header is trusted instead — never do that in production.
    """
    if not settings.CF_ACCESS_VERIFY_JWT:
        return (request.META.get("HTTP_CF_ACCESS_AUTHENTICATED_USER_EMAIL", "") or "").lower() or None
    token = request.META.get("HTTP_CF_ACCESS_JWT_ASSERTION", "")
    if not token:
        return None
    try:
        import jwt
        header = jwt.get_unverified_header(token)
        keys = _jwks(settings.CF_ACCESS_TEAM_DOMAIN).get("keys", [])
        key = next((k for k in keys if k.get("kid") == header.get("kid")), None)
        if not key:
            return None
        pub = jwt.algorithms.RSAAlgorithm.from_jwk(json.dumps(key))
        claims = jwt.decode(token, pub, algorithms=["RS256"], audience=settings.CF_ACCESS_AUD,
                            issuer=f"https://{settings.CF_ACCESS_TEAM_DOMAIN}")
        return (claims.get("email", "") or "").lower() or None
    except Exception:  # noqa: BLE001 — any verification failure means not authenticated
        return None


class CloudflareAccessGate:
    """The authenticator. Verifies Cloudflare Access, then logs the matching Person in."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == "/healthz":
            return self.get_response(request)
        if not settings.REQUIRE_CF_ACCESS:
            return self.get_response(request)  # local/dev: OIDC path handles auth

        email = verified_cf_email(request)
        if not email:
            return render(request, "console/denied.html",
                          {"reason": "Cloudflare Access did not authenticate this request."}, status=403)
        person = Person.objects.filter(email__iexact=email, suspended_at__isnull=True).first()
        if not person:
            return render(request, "console/denied.html", {"reason": f"{email} is not a Console user.",
                          "email": email}, status=403)

        if not (request.user.is_authenticated and getattr(request.user, "email", "").lower() == email):
            User = get_user_model()
            user, _ = User.objects.get_or_create(username=email, defaults={"email": email})
            if user.email != email:
                user.email = email
                user.save(update_fields=["email"])
            if person.user_id != user.id:
                person.user = user
                person.save(update_fields=["user"])
            login(request, user, backend=_MODEL_BACKEND)
            request.session["oidc_login_at"] = timezone.now().timestamp()
        request.cf_email = email
        return self.get_response(request)


class AttachPerson:
    """Put the signed-in Person on the request."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.person = None
        if request.user.is_authenticated:
            p = Person.objects.filter(user=request.user).first() \
                or Person.objects.filter(email__iexact=request.user.email).first()
            request.person = p
            if p:
                if "oidc_login_at" not in request.session:
                    request.session["oidc_login_at"] = timezone.now().timestamp()
                Person.objects.filter(pk=p.pk).update(last_seen_at=timezone.now())
        return self.get_response(request)


class SecurityHeaders:
    CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
           "font-src 'self'; form-action 'self' https://*.cloudflareaccess.com; frame-ancestors 'none'; base-uri 'self'; object-src 'none'")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("Content-Security-Policy", self.CSP)
        response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
        response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        response["Cache-Control"] = "no-store"
        return response

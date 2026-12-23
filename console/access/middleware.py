"""Console request plumbing: the Cloudflare Access gate, attaching request.person, and headers."""
from __future__ import annotations

from django.conf import settings
from django.http import HttpResponseForbidden
from django.utils import timezone

from .models import Person


class CloudflareAccessGate:
    """Outer gate. In production, Cloudflare Access authenticates the email and forwards it in the
    `Cf-Access-Authenticated-User-Email` header; the app trusts that header only when it arrives from
    Cloudflare (the tunnel), and requires it to match a Person. Disabled in tests and when no team is
    configured (local/dev), where authentik OIDC is the only gate.
    """

    HEADER = "HTTP_CF_ACCESS_AUTHENTICATED_USER_EMAIL"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # The health probe runs inside the private network without Cloudflare in front of it.
        if request.path == "/healthz":
            return self.get_response(request)
        if settings.REQUIRE_CF_ACCESS:
            email = request.META.get(self.HEADER, "").lower()
            if not email or not Person.objects.filter(email__iexact=email, suspended_at__isnull=True).exists():
                return HttpResponseForbidden("Access denied.")
            request.cf_email = email
        return self.get_response(request)


class AttachPerson:
    """Put the signed-in Person on the request, and stamp sign-in time for the re-auth window."""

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
           "font-src 'self'; form-action 'self' https://id.legasinstitute.com; "
           "frame-ancestors 'none'; base-uri 'self'; object-src 'none'")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("Content-Security-Policy", self.CSP)
        response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
        response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        response["Cache-Control"] = "no-store"  # the whole Console shows personal data
        return response

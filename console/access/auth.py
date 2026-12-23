"""Console sign-in through the LIL account (OIDC). A Console user must already be a Person.

Being able to authenticate is not enough: only emails with a Person record (created by an invite)
get in. Cloudflare Access is the outer gate; this is the inner one.
"""
from django.utils import timezone
from mozilla_django_oidc.auth import OIDCAuthenticationBackend

from .models import Person


class ConsoleOIDCBackend(OIDCAuthenticationBackend):
    def filter_users_by_claims(self, claims):
        sub = claims.get("sub")
        return self.UserModel.objects.filter(username=sub) if sub else self.UserModel.objects.none()

    def verify_claims(self, claims):
        # Must have a sub, an email, AND an active Person record for that email.
        email = (claims.get("email") or "").lower()
        if not claims.get("sub") or not email:
            return False
        p = Person.objects.filter(email__iexact=email).first()
        return bool(p and p.active)

    def _link(self, user, claims):
        email = (claims.get("email") or "").lower()
        user.email = email
        user.is_staff = False
        user.is_superuser = False
        user.save()
        p = Person.objects.filter(email__iexact=email).first()
        if p and p.user_id != user.id:
            p.user = user
            p.last_seen_at = timezone.now()
            p.save(update_fields=["user", "last_seen_at"])
        return user

    def create_user(self, claims):
        user = self.UserModel.objects.create_user(username=claims["sub"], email=claims.get("email", ""))
        return self._link(user, claims)

    def update_user(self, user, claims):
        return self._link(user, claims)

"""Sign-in through the LIL account (OpenID Connect). Users are matched by the account's stable subject id."""
from django.conf import settings
from mozilla_django_oidc.auth import OIDCAuthenticationBackend

from .models import Student


def _flags(claims):
    groups = set(claims.get("groups") or [])
    staff = any(g.startswith(settings.STAFF_GROUP_PREFIX) and g != settings.LEARNER_GROUP for g in groups)
    admin = bool(groups & settings.ADMIN_GROUPS)
    return staff or admin, admin


class LilOIDCBackend(OIDCAuthenticationBackend):
    def filter_users_by_claims(self, claims):
        sub = claims.get("sub")
        if not sub:
            return self.UserModel.objects.none()
        return self.UserModel.objects.filter(username=sub)

    def verify_claims(self, claims):
        return bool(claims.get("sub")) and bool(claims.get("email"))

    def _apply(self, user, claims):
        user.email = claims.get("email", "")
        user.is_staff, user.is_superuser = _flags(claims)
        user.save()
        if user.is_staff and not user.is_superuser:
            from django.contrib.auth.models import Permission

            codenames = ["view_student", "change_student", "view_document", "change_document", "view_enrolment", "view_auditevent"]
            user.user_permissions.set(Permission.objects.filter(content_type__app_label="students", codename__in=codenames))
        student, created = Student.objects.get_or_create(user=user, defaults={"sub": claims["sub"]})
        if created and not student.first_name:
            parts = (claims.get("name") or "").split()
            if parts:
                student.first_name = parts[0]
                student.last_name = " ".join(parts[1:]) if len(parts) > 1 else ""
                student.save()
        return user

    def create_user(self, claims):
        user = self.UserModel.objects.create_user(username=claims["sub"], email=claims.get("email", ""))
        return self._apply(user, claims)

    def update_user(self, user, claims):
        return self._apply(user, claims)

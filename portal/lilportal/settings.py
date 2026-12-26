"""LIL learner portal settings. Every secret comes from the environment (deploy/.env on the server)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def env(name, default=None, required=False):
    value = os.environ.get(name, default)
    if required and not value:
        raise RuntimeError(f"{name} must be set")
    return value


TESTING = env("PORTAL_TESTING") == "1"
BUILD = env("PORTAL_BUILD") == "1"  # image build (collectstatic): no secrets needed, production static storage
RELAXED = TESTING or BUILD
DEBUG = env("PORTAL_DEBUG") == "1"
SECRET_KEY = env("PORTAL_SECRET_KEY", "test-only-not-secret" if RELAXED else None, required=True)

PORTAL_URL = env("PORTAL_URL", "https://my.legasinstitute.com").rstrip("/")
LEARN_URL = env("LEARN_URL", "https://learn.legasinstitute.com").rstrip("/")
IDP_URL = env("IDP_URL", "https://id.legasinstitute.com").rstrip("/")
SITE_URL = env("SITE_URL", "https://legasinstitute.com").rstrip("/")
ALLOWED_HOSTS = [h for h in env("PORTAL_HOSTS", "my.legasinstitute.com,localhost,127.0.0.1,portal").split(",") if h]
CSRF_TRUSTED_ORIGINS = [PORTAL_URL]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "mozilla_django_oidc",
    "students",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "students.middleware.SecurityHeaders",
]

ROOT_URLCONF = "lilportal.urls"
WSGI_APPLICATION = "lilportal.wsgi.application"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "students.context.links",
            ]
        },
    }
]

if TESTING or env("PORTAL_DB_HOST") is None:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "test.sqlite3"}}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "HOST": env("PORTAL_DB_HOST"),
            "NAME": env("PORTAL_DB_NAME", "portal"),
            "USER": env("PORTAL_DB_USER", "portal"),
            "PASSWORD": env("PORTAL_DB_PASS", required=True),
            "CONN_MAX_AGE": 60,
        }
    }
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = []  # no passwords here: sign-in is only through the LIL account (authentik)
AUTHENTICATION_BACKENDS = ["students.auth.LilOIDCBackend"]
LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/"

# OpenID Connect with the LIL account (authentik application "lil-portal")
OIDC_RP_CLIENT_ID = env("PORTAL_OIDC_CLIENT_ID", "lil-portal")
OIDC_RP_CLIENT_SECRET = env("PORTAL_OIDC_SECRET", "test" if RELAXED else None, required=True)
OIDC_RP_SIGN_ALGO = "RS256"
OIDC_RP_SCOPES = "openid email profile"
_app = f"{IDP_URL}/application/o"
OIDC_OP_AUTHORIZATION_ENDPOINT = f"{_app}/authorize/"
OIDC_OP_TOKEN_ENDPOINT = f"{_app}/token/"
OIDC_OP_USER_ENDPOINT = f"{_app}/userinfo/"
OIDC_OP_JWKS_ENDPOINT = f"{_app}/lil-portal/jwks/"
OIDC_OP_LOGOUT_ENDPOINT = f"{_app}/lil-portal/end-session/"
OIDC_USE_PKCE = True
OIDC_STORE_ID_TOKEN = True
OIDC_RENEW_ID_TOKEN_EXPIRY_SECONDS = 3600
OIDC_AUTHENTICATION_CALLBACK_URL = "oidc_authentication_callback"
ALLOW_LOGOUT_GET_METHOD = False

# Groups that may use the staff admin (every lil-* group except learners); passkeys are enforced by authentik.
STAFF_GROUP_PREFIX = "lil-"
LEARNER_GROUP = "lil-learner"
ADMIN_GROUPS = {"lil-admin", "authentik Admins"}

# Moodle asks the portal whether a learner finished onboarding (server-to-server, inside Docker only).
INTERNAL_KEY = env("PORTAL_INTERNAL_KEY", "test-internal" if RELAXED else None, required=True)

# Email (Brevo SMTP) for Console-driven broadcasts. In tests Django uses the in-memory backend.
EMAIL_HOST = env("SMTP_HOST", "")
EMAIL_HOST_USER = env("SMTP_LOGIN", "")
EMAIL_HOST_PASSWORD = env("SMTP_KEY", "")
EMAIL_PORT = int(env("SMTP_PORT", "587"))
EMAIL_USE_TLS = env("SMTP_USE_TLS", "1") == "1"
EMAIL_TIMEOUT = 15
MOODLE_INTERNAL_URL = env("MOODLE_INTERNAL_URL", "")  # http://moodle inside Docker: files and marks of handed-in work
MOODLE_WWWROOT = env("MOODLE_WWWROOT", "https://learn.legasinstitute.com")
MAIL_PER_RUN = int(env("MAIL_PER_RUN", "20"))         # queued emails sent each minute
MAIL_DAILY_LIMIT = int(env("MAIL_DAILY_LIMIT", "200"))  # the free Brevo plan allows 300 a day; sign-in mail needs the rest
DEFAULT_FROM_EMAIL = env("MAIL_FROM", "noreply@legasinstitute.com")

# Moodle auto-enrolment (best-effort). Dry/no-op until the token is set. Off in tests by default.
MOODLE_WS_URL = env("MOODLE_WS_URL", "https://learn.legasinstitute.com")
MOODLE_WS_TOKEN = env("MOODLE_WS_TOKEN", "")
MOODLE_AUTOENROL = env("MOODLE_AUTOENROL", "0" if TESTING else "1") == "1"
if TESTING:
    EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
elif EMAIL_HOST:
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Uploaded documents: encrypted with this key (Fernet), stored outside the web root.
FILE_KEY = env("PORTAL_FILE_KEY", "" if not TESTING else None)
MEDIA_ROOT = Path(env("PORTAL_MEDIA", str(BASE_DIR / "media")))
DOC_MAX_BYTES = 10 * 1024 * 1024
DOC_MAX_COUNT = 12
DATA_UPLOAD_MAX_MEMORY_SIZE = DOC_MAX_BYTES + 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = DOC_MAX_BYTES + 1024 * 1024

COURSES_FILE = Path(env("PORTAL_COURSES", str(BASE_DIR / "courses.json")))

LANGUAGE_CODE = "en"
TIME_ZONE = "UTC"
USE_I18N = False
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage" if not TESTING else "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

# Cookies and transport. Cloudflare terminates TLS and cloudflared forwards plain HTTP with X-Forwarded-Proto.
SECURE = not TESTING and env("PORTAL_INSECURE") != "1"
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = SECURE
CSRF_COOKIE_SECURE = SECURE
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 14 * 24 * 3600  # signed in for 14 days of inactivity; every visit extends it
SESSION_SAVE_EVERY_REQUEST = True
SESSION_COOKIE_NAME = "lil_portal"
SITE_ORIGINS = {SITE_URL, SITE_URL.replace("https://", "https://www.")}
CSRF_COOKIE_NAME = "lil_portal_csrf"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
SECURE_HSTS_SECONDS = 31536000 if SECURE else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = True  # every LIL host is HTTPS-only behind Cloudflare
SECURE_SSL_REDIRECT = SECURE
SECURE_REDIRECT_EXEMPT = [r"^healthz$", r"^internal/"]  # plain HTTP inside Docker only
SILENCED_SYSTEM_CHECKS = ["security.W021"]  # HSTS preload list: a decision for the domain owner, not this app
X_FRAME_OPTIONS = "DENY"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
    "loggers": {"students": {"handlers": ["console"], "level": "INFO", "propagate": False}},
}

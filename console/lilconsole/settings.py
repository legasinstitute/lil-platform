"""LIL Console settings. Every secret comes from the environment (deploy/ops/.env on lil-ops)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def env(name, default=None, required=False):
    value = os.environ.get(name, default)
    if required and not value:
        raise RuntimeError(f"{name} must be set")
    return value


TESTING = env("CONSOLE_TESTING") == "1"
BUILD = env("CONSOLE_BUILD") == "1"
RELAXED = TESTING or BUILD
DEBUG = env("CONSOLE_DEBUG") == "1"
SECRET_KEY = env("CONSOLE_SECRET_KEY", "test-only-not-secret" if RELAXED else None, required=True)

CONSOLE_URL = env("CONSOLE_URL", "https://console.legasinstitute.com").rstrip("/")
IDP_URL = env("IDP_URL", "https://id.legasinstitute.com").rstrip("/")
ALLOWED_HOSTS = [h for h in env("CONSOLE_HOSTS", "console.legasinstitute.com,localhost,127.0.0.1,console").split(",") if h]
CSRF_TRUSTED_ORIGINS = [CONSOLE_URL]

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "mozilla_django_oidc",
    "access",
]

CACHES = {"default": {"BACKEND": "django.core.cache.backends.dummy.DummyCache" if TESTING else "django.core.cache.backends.locmem.LocMemCache"}}

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "access.middleware.SecurityHeaders",
    "access.middleware.CloudflareAccessGate",
    "access.middleware.AttachPerson",
    "access.middleware.SecondFactor",
]

ROOT_URLCONF = "lilconsole.urls"
WSGI_APPLICATION = "lilconsole.wsgi.application"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
        "access.context.nav",
    ]},
}]

if TESTING or env("CONSOLE_DB_HOST") is None:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "test.sqlite3"}}
else:
    DATABASES = {"default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": env("CONSOLE_DB_HOST"), "NAME": env("CONSOLE_DB_NAME", "console"),
        "USER": env("CONSOLE_DB_USER", "console"), "PASSWORD": env("CONSOLE_DB_PASS", required=True),
        "CONN_MAX_AGE": 60,
    }}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = []
AUTHENTICATION_BACKENDS = ["django.contrib.auth.backends.ModelBackend", "access.auth.ConsoleOIDCBackend"]
LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/goodbye/"

OIDC_RP_CLIENT_ID = env("CONSOLE_OIDC_CLIENT_ID", "lil-console")
OIDC_RP_CLIENT_SECRET = env("CONSOLE_OIDC_SECRET", "test" if RELAXED else None, required=True)
OIDC_RP_SIGN_ALGO = "RS256"
OIDC_RP_SCOPES = "openid email profile"
_app = f"{IDP_URL}/application/o"
OIDC_OP_AUTHORIZATION_ENDPOINT = f"{_app}/authorize/"
OIDC_OP_TOKEN_ENDPOINT = f"{_app}/token/"
OIDC_OP_USER_ENDPOINT = f"{_app}/userinfo/"
OIDC_OP_JWKS_ENDPOINT = f"{_app}/lil-console/jwks/"
OIDC_OP_LOGOUT_ENDPOINT = f"{_app}/lil-console/end-session/"
OIDC_USE_PKCE = True
OIDC_STORE_ID_TOKEN = True
OIDC_AUTHENTICATION_CALLBACK_URL = "oidc_authentication_callback"
ALLOW_LOGOUT_GET_METHOD = False

# High-risk actions need re-authentication within this window.
REAUTH_WINDOW_SECONDS = int(env("CONSOLE_REAUTH_WINDOW", "600"))
# A passkey or authenticator app is always needed in production. Only tests and local work can go without.
REQUIRE_MFA = not RELAXED or env("CONSOLE_REQUIRE_MFA") == "1"
MFA_SESSION_SECONDS = 12 * 3600

# Email (invitations and security notices): the same account that the status page uses.
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend" if env("SMTP_KEY") and not RELAXED else "django.core.mail.backends.locmem.EmailBackend"
EMAIL_READY = RELAXED or bool(env("SMTP_KEY"))
EMAIL_HOST, EMAIL_PORT, EMAIL_USE_TLS, EMAIL_TIMEOUT = env("SMTP_HOST", "smtp-relay.brevo.com"), 587, True, 15
EMAIL_HOST_USER, EMAIL_HOST_PASSWORD = env("SMTP_LOGIN", ""), env("SMTP_KEY", "")
DEFAULT_FROM_EMAIL = env("CONSOLE_MAIL_FROM", "LIL Console <noreply@legasinstitute.com>")

# The status monitor on the same server: live service and backup states.
GATUS_URL = env("GATUS_URL", "")

# Cloudflare Access gate: on in production, off in tests/local (OIDC is then the only gate).
REQUIRE_CF_ACCESS = env("CONSOLE_REQUIRE_CF_ACCESS", "0") == "1"
# Cloudflare Access is the authenticator. Verify its signed JWT in production.
CF_ACCESS_TEAM_DOMAIN = env("CF_ACCESS_TEAM_DOMAIN", "broken-waterfall-094e.cloudflareaccess.com")
CF_ACCESS_AUD = env("CF_ACCESS_AUD", "37ac6628390d21e993f621f7b3405d016eadd534e5306dc8a178491e395a0575")
CF_ACCESS_VERIFY_JWT = env("CF_ACCESS_VERIFY_JWT", "1" if REQUIRE_CF_ACCESS else "0") == "1" and not TESTING

# Adapters: dry-run everywhere except production with ADAPTERS_LIVE=1.
ADAPTERS_DRY_RUN = env("CONSOLE_ADAPTERS_LIVE", "0") != "1"
# Cloudflare Access sync (keep the allow-list in step with Console people).
CF_API_TOKEN = env("CF_API_TOKEN", "")
CF_ACCOUNT_ID = env("CF_ACCOUNT_ID", "387db0ffd1e418e5c3ff12bcf771dbb5")
CF_ACCESS_APP_ID = env("CF_ACCESS_APP_ID", "7f0adb33-c55d-4c6c-bf61-07c9cb3bc888")
CF_ACCESS_POLICY_ID = env("CF_ACCESS_POLICY_ID", "6bfab06a-bf73-485e-be60-b46b215877c3")

# Live link to the learning server's portal over the private network (ADR 0004).
LEARN_PRIVATE_IP = env("LEARN_PRIVATE_IP", "")
PORTAL_INTERNAL_PORT = env("PORTAL_INTERNAL_PORT", "8000")
PORTAL_INTERNAL_URL = (f"http://{LEARN_PRIVATE_IP}:{PORTAL_INTERNAL_PORT}" if LEARN_PRIVATE_IP
                       else env("PORTAL_INTERNAL_URL", ""))
PORTAL_INTERNAL_KEY = env("PORTAL_INTERNAL_KEY", "")
PORTAL_INTERNAL_TIMEOUT = int(env("PORTAL_INTERNAL_TIMEOUT", "8"))

SESSION_COOKIE_SECURE = not RELAXED
CSRF_COOKIE_SECURE = not RELAXED
SESSION_COOKIE_NAME = "lilconsole_sessionid"
SESSION_COOKIE_HTTPONLY = True
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
X_FRAME_OPTIONS = "DENY"
SECURE = not RELAXED  # production: HTTPS-only behind the Cloudflare Tunnel
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
SECURE_HSTS_SECONDS = 31536000 if SECURE else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_SSL_REDIRECT = SECURE
SECURE_REDIRECT_EXEMPT = [r"^healthz$"]  # plain HTTP inside Docker only (health probe)
SILENCED_SYSTEM_CHECKS = ["security.W021"]  # HSTS preload: a decision for the domain owner, not this app

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
_static_backend = ("django.contrib.staticfiles.storage.StaticFilesStorage" if TESTING
                   else "whitenoise.storage.CompressedManifestStaticFilesStorage")
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": _static_backend},
}
CATALOGUE_PATH = env("CONSOLE_CATALOGUE", "/app/catalogue.yaml")

USE_TZ = True
TIME_ZONE = "UTC"
LANGUAGE_CODE = "en"

# Without this Django keeps server errors to itself when DEBUG is off, and a failure leaves no trace.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
}

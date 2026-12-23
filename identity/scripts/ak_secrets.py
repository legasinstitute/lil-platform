# Run on the server inside the authentik worker:  ak shell -c "$(cat identity/scripts/ak_secrets.py)"
# Applies the values that must never be in the repository (they come from GitHub secrets via the server .env):
#  - the Moodle OIDC client secret and grant types
#  - the Google sign-in source (created only when GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET are set)
# Prints one status line; never prints a secret.
import os
import time

from authentik.core.models import Source
from authentik.flows.models import Flow
from authentik.providers.oauth2.models import OAuth2Provider
from authentik.sources.oauth.models import OAuthSource, OAuthSourcePropertyMapping
from authentik.stages.identification.models import IdentificationStage

status = []
provider = None
for _ in range(30):
    provider = OAuth2Provider.objects.filter(name="lil-moodle").first()
    if provider:
        break
    time.sleep(5)
secret = os.environ.get("MOODLE_OIDC_SECRET", "")
if provider and secret:
    provider.client_secret = secret
    provider.grant_types = ["authorization_code", "refresh_token"]
    provider.save()
status.append("sso-provider=" + ("ok" if provider and secret and provider.client_secret == secret else "NOT SET"))

portal = None
for _ in range(30):
    portal = OAuth2Provider.objects.filter(name="lil-portal").first()
    if portal:
        break
    time.sleep(5)
psecret = os.environ.get("PORTAL_OIDC_SECRET", "")
if portal and psecret:
    portal.client_secret = psecret
    portal.grant_types = ["authorization_code", "refresh_token"]
    portal.save()
status.append("portal-sso=" + ("ok" if portal and psecret and portal.client_secret == psecret else "NOT SET"))

console = None
for _ in range(30):
    console = OAuth2Provider.objects.filter(name="lil-console").first()
    if console:
        break
    time.sleep(5)
csecret = os.environ.get("CONSOLE_OIDC_SECRET", "")
if console and csecret:
    console.client_secret = csecret
    console.grant_types = ["authorization_code", "refresh_token"]
    console.save()
    status.append("console-sso=ok")
elif console:
    status.append("console-sso=NOT SET (no CONSOLE_OIDC_SECRET)")
# else: the console blueprint hasn't been applied yet; nothing to set.

gid, gsecret = os.environ.get("GOOGLE_CLIENT_ID", ""), os.environ.get("GOOGLE_CLIENT_SECRET", "")
ident = IdentificationStage.objects.filter(name="default-authentication-identification").first()
enroll = None
for _ in range(30):
    enroll = Flow.objects.filter(slug="lil-google-enrollment").first()
    if enroll:
        break
    time.sleep(5)
if gid and gsecret and enroll:
    src, _ = OAuthSource.objects.update_or_create(
        slug="google",
        defaults={
            "name": "Google",
            "provider_type": "google",
            "consumer_key": gid,
            "consumer_secret": gsecret,
            "enabled": True,
            "promoted": True,
            "user_matching_mode": "email_deny",
            "user_path_template": "lil/learners",
            "authentication_flow": Flow.objects.filter(slug="default-source-authentication").first(),
            "enrollment_flow": enroll,
        },
    )
    mapping = OAuthSourcePropertyMapping.objects.filter(name="lil-google-username").first()
    if mapping:
        src.user_property_mappings.add(mapping)
    if ident:
        ident.sources.add(src)
    status.append("google=on")
else:
    # Not configured: make sure no half-configured button is shown.
    for src in OAuthSource.objects.filter(slug="google"):
        src.enabled = False
        src.save()
    status.append("google=off (" + ("no client id/secret" if not (gid and gsecret) else "enrollment flow missing") + ")")

if ident:
    status.append("signup-link=" + str(bool(ident.enrollment_flow)))
    status.append("recovery-link=" + str(bool(ident.recovery_flow)))
# Sign-in policy bindings, all in one transaction (see identity/blueprints/45-lil-login-hardening.yaml).
from django.db import transaction
from authentik.flows.models import FlowStageBinding
from authentik.policies.expression.models import ExpressionPolicy
from authentik.policies.models import PolicyBinding
from authentik.policies.reputation.models import ReputationPolicy
from authentik.stages.authenticator_validate.models import AuthenticatorValidateStage


def bind(target, policy, negate):
    PolicyBinding.objects.update_or_create(target=target, policy=policy, defaults={"order": 0, "negate": negate, "enabled": True})


for _ in range(30):
    staff = ExpressionPolicy.objects.filter(name="lil-is-staff").first()
    activate = ExpressionPolicy.objects.filter(name="lil-signup-activate").first()
    rep = ReputationPolicy.objects.filter(name="lil-signin-reputation").first()
    if staff and activate and rep:
        break
    time.sleep(5)
login = Flow.objects.filter(slug="default-authentication-flow").first()
staff_stage = AuthenticatorValidateStage.objects.filter(name="lil-staff-mfa").first()
default_mfa = FlowStageBinding.objects.filter(target=login, stage__name="default-authentication-mfa-validation").first() if login else None
if login and staff and staff_stage and default_mfa:
    with transaction.atomic():
        default_mfa.evaluate_on_plan = False
        default_mfa.re_evaluate_policies = True
        default_mfa.save()
        bind(default_mfa, staff, True)
        sb, _ = FlowStageBinding.objects.update_or_create(
            target=login, stage=staff_stage, defaults={"order": 31, "evaluate_on_plan": False, "re_evaluate_policies": True})
        bind(sb, staff, False)
    status.append("staff-passkey=on")
else:
    status.append("staff-passkey=NOT SET")
if login and rep:
    bind(login, rep, True)  # negated: the policy matches bad actors
    status.append("lockout=on")
signup = Flow.objects.filter(slug="lil-learner-signup").first()
act = FlowStageBinding.objects.filter(target=signup, stage__name="lil-learner-signup-activate").first() if signup else None
if act and activate:
    bind(act, activate, False)
    status.append("signup-code=on")
else:
    status.append("signup-code=NOT SET")
print("identity: " + " ".join(status))

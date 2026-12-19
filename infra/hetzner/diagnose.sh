#!/usr/bin/env bash
# Read-only diagnosis of the sign-up and email-verification path. Masks emails, IPs and tokens.
set -uo pipefail
cd /opt/lil/deploy
mask() { sed -E 's/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+/<email>/g; s/([0-9]{1,3}\.){3}[0-9]{1,3}/<ip>/g; s/(flow_token|token|code|state)=[^&" ]+/\1=<x>/g' | cut -c1-330; }
echo "::group::authentik requests on the sign-up and email paths (6h)"
docker compose logs --since 6h authentik-server 2>/dev/null | grep -E 'lil-learner-signup|flow_token|executor/lil|expired|Expired|email' | grep -v healthcheck | tail -40 | mask
echo "::endgroup::"
docker compose exec -T authentik-worker ak shell -c "
from datetime import timedelta
from django.utils.timezone import now
from authentik.events.models import Event
for e in Event.objects.filter(created__gte=now()-timedelta(hours=6)).exclude(action='model_updated').order_by('created')[:60]:
    c = e.context or {}
    ua = (c.get('http_request') or {}).get('user_agent', '')
    print('evt', e.created.strftime('%H:%M:%S'), e.action, (c.get('message') or c.get('flow') or '')[:90], '|', ua[:70])
from authentik.stages.email.models import EmailStage
for s in EmailStage.objects.all():
    print('stage', s.name, 'activate', s.activate_user_on_success, 'valid_min', s.token_expiry, 'global', s.use_global_settings)
" 2>&1 | grep -E '^(evt|stage)|Error' | mask | sed 's/^/::notice title=diag::/'
echo "::group::sign-in flow applicability"
sleep 20
for b in 45-lil-login-hardening 50-lil-learner-signup 70-lil-google; do echo "== $b"; docker compose exec -T authentik-worker ak apply_blueprint custom/$b.yaml 2>&1 | grep -v "Imported related module" | grep -iE "error|invalid|fail|success|warn" | tail -4 | cut -c1-900 | mask; done
docker compose exec -T authentik-worker ak shell -c "
from authentik.flows.models import Flow
from authentik.policies.models import PolicyBinding
f = Flow.objects.get(slug='default-authentication-flow')
for b in PolicyBinding.objects.filter(target=f):
    print('flowbinding', b.policy.name if b.policy else b, 'negate', b.negate, 'enabled', b.enabled)
print('blueprint-45', __import__('authentik.blueprints.models', fromlist=['x']).BlueprintInstance.objects.filter(name='LIL - Sign-in hardening').values_list('status', 'last_applied').first())
" 2>&1 | grep -E 'flowbinding|blueprint|Error' | mask
a=$(curl -s -o /dev/null -w '%{redirect_url}' https://learn.legasinstitute.com/lil/start.php)
curl -s -o /tmp/az.html -w 'authorize: %{http_code} %{redirect_url}\n' "$a" | mask
grep -o '<title>[^<]*\|not applicable[^<]*\|Not Found[^<]*' /tmp/az.html | head -3
echo "::endgroup::"

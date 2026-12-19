#!/usr/bin/env bash
# Read-only diagnosis of the sign-in flow configuration. Prints no personal data.
set -uo pipefail
cd /opt/lil/deploy
docker compose exec -T authentik-worker ak shell -c "
from authentik.flows.models import Flow, FlowStageBinding
from authentik.policies.models import PolicyBinding
from authentik.stages.authenticator_validate.models import AuthenticatorValidateStage
f = Flow.objects.get(slug='default-authentication-flow')
for b in FlowStageBinding.objects.filter(target=f).order_by('order'):
    pols = [(p.policy.name if p.policy else str(p.group or p.user), 'neg' if p.negate else 'pos') for p in PolicyBinding.objects.filter(target=b)]
    print('diag binding', b.order, b.stage.name, type(b.stage).__name__, 'plan', b.evaluate_on_plan, 'reeval', b.re_evaluate_policies, pols)
for s in AuthenticatorValidateStage.objects.all():
    print('diag validate', s.name, s.device_classes, s.not_configured_action, [c.name for c in s.configuration_stages.all()])
" 2>&1 | grep -E '^diag|Error' | sed 's/^/::notice title=diag::/'

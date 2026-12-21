#!/usr/bin/env bash
# Throwaway learner for the production smoke test.
#   create <username>   (password on stdin)   -> makes an active LIL learner account
#   delete <username>                         -> removes it from authentik, the portal and Moodle
set -euo pipefail
cd /opt/lil/deploy
action=$1; user=$2
[[ "$user" =~ ^smoke[0-9a-f]{8}$ ]] || { echo "refusing: not a smoke-test username"; exit 1; }
email="$user@smoke-test.legasinstitute.com"
if [ "$action" = task ]; then
  # Task step end to end: the portal makes this learner's code for the first checked Digital Essentials task,
  # Moodle receives a wrong code then the right one, and reports the grade and completion.
  out=$(docker compose exec -T -e E="$email" portal python3 manage.py shell -c "
import os
from students import catalogue, labkeys
from students.models import Student
s = Student.objects.get(user__email=os.environ['E'])
t = next(k for k in catalogue._data()['tasks'] if k.startswith('digital-essentials-'))
print('TASKLINE', t, labkeys.task_code(labkeys.lab_key(s), catalogue.task_check(t)))" 2>&1 | grep '^TASKLINE')
  read -r _ task code <<< "$out"
  docker compose exec -T -u www-data moodle php /var/www/moodle/admin/cli/lil_task_selftest.php --email="$email" --task="$task" --code="$code"
  exit 0
fi
if [ "$action" = create ]; then
  IFS= read -r pw
  docker compose exec -T -e U="$user" -e E="$email" -e P="$pw" authentik-worker ak shell -c "
import os
from authentik.core.models import Group, User
u = User.objects.create(username=os.environ['U'], email=os.environ['E'], name='Smoke Test', path='lil/learners', type='external', is_active=True)
u.set_password(os.environ['P']); u.save(); u.groups.add(Group.objects.get(name='lil-learner'))
print('smoke user created')" 2>&1 | grep -E 'smoke user|Error' || true
else
  docker compose exec -T -e U="$user" authentik-worker ak shell -c "
import os
from authentik.core.models import User
print('authentik deleted', User.objects.filter(username=os.environ['U']).delete()[0])" 2>&1 | grep -E 'deleted|Error' || true
  docker compose exec -T -e E="$email" portal python3 manage.py shell -c "
import os
from django.contrib.auth import get_user_model
print('portal deleted', get_user_model().objects.filter(email=os.environ['E']).delete()[0])" 2>&1 | tail -1
  docker compose exec -T -u www-data -e E="$email" moodle php -r '
define("CLI_SCRIPT", true); require "/var/www/moodle/config.php"; require_once $CFG->dirroot."/user/lib.php";
$n = 0; foreach ($DB->get_records("user", ["email" => getenv("E"), "deleted" => 0]) as $u) { delete_user($u); $n++; }
echo "moodle deleted $n\n";' 2>&1 | tail -1
fi

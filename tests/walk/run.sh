#!/bin/bash
# starts both apps on fresh databases
W=$(cd "$(dirname "$0")" && pwd); L=$(cd "$W/../.." && pwd); for f in /tmp/p1.pid /tmp/p2.pid; do [ -f $f ] && kill $(cat $f) 2>/dev/null; done; sleep 1
rm -f $L/portal/test.sqlite3 $L/console/test.sqlite3; mkdir -p $L/portal/students/static/portal; cp $L/site/src/styles.css $L/site/src/theme.js $L/portal/students/static/portal/ 2>/dev/null
export PORTAL_TESTING=1 CONSOLE_TESTING=1 PORTAL_MEDIA=/tmp/portal-media PORTAL_FILE_KEY=$(python3 -c "from cryptography.fernet import Fernet;print(Fernet.generate_key().decode())")
export PORTAL_URL=http://127.0.0.1:8101 CONSOLE_URL=http://127.0.0.1:8102 PORTAL_INTERNAL_KEY=k MOODLE_INTERNAL_URL=http://127.0.0.1:8103 CONSOLE_ADAPTERS_LIVE=1 PORTAL_INTERNAL_URL=http://127.0.0.1:8101 PORTAL_DEBUG=${DEBUG:-0} CONSOLE_DEBUG=${DEBUG:-0}
(cd $L/portal && python3 manage.py migrate -v 0 && python3 $W/seed_portal.py)
(cd $L/console && python3 manage.py migrate -v 0 && python3 manage.py seed_roles 2>/dev/null; python3 $W/seed_console.py)
(cd $L/portal && { nohup python3 manage.py runserver 127.0.0.1:8101 --insecure --noreload > /tmp/portal.log 2>&1 & echo $! > /tmp/p1.pid; })
(cd $L/console && { nohup python3 manage.py runserver 127.0.0.1:8102 --insecure --noreload > /tmp/console.log 2>&1 & echo $! > /tmp/p2.pid; })
sleep 4; curl -s -o /dev/null -w "portal %{http_code}\n" http://127.0.0.1:8101/healthz; curl -s -o /dev/null -w "console %{http_code}\n" http://127.0.0.1:8102/healthz

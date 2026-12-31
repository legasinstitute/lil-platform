# Local walk through every page

Starts the portal (127.0.0.1:8101) and the Console (127.0.0.1:8102) on fresh SQLite databases with made-up people, then opens every page and uses every form in a real browser. Nothing here touches the live site.

1. `pip install -r portal/requirements.txt -r console/requirements.txt playwright` and have Google Chrome installed.
2. `cd tests/walk && python3 fakemoodle.py &` (port 8103; the marking steps need it)
3. `bash run.sh` (stops an earlier run by its pid files, seeds, starts both apps; logs in `/tmp/portal.log` and `/tmp/console.log`)
4. `python3 walk.py` opens every page as each kind of user, desktop and phone. `python3 act2.py` uses every form. `python3 off.py` checks the Console while the portal is off (stop the portal first).

Do not commit `portal/courses.json` or `portal/students/static/portal/styles.css`: they are made during the run.
`act2.py` was written for the Console that is live today. The rebuilt Console (see `docs/handover/CONSOLE-REBUILD.md`) needs new steps.

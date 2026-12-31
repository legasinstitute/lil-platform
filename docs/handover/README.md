# Handover: start here

Written 31 December 2026 for a new Claude (or any engineer) taking over LIL with no memory of earlier work. Read in this order:

1. This page: what LIL is, how the owner works, how to work safely.
2. [STATUS.md](STATUS.md): every feature and button, and whether it really works.
3. [CONSOLE-REBUILD.md](CONSOLE-REBUILD.md): the job that is half done, on branch `feat/console-real-actions`.
4. [TASKS.md](TASKS.md): everything left before and after launch.
5. [DECISIONS.md](DECISIONS.md): what the owner decided, so nobody asks again.
6. [HISTORY.md](HISTORY.md): how it was built, and the faults that taught us something.
7. `docs/adr/`, `console/README.md`, `infra/*/README.md`, `content/_templates/README.md`, and [design/](design/README.md) for the brand.

Founding documents, the owner's first brief, account and server identifiers, and tutor guides are in a separate private pack that the owner holds. Ask for it if it is not connected. **This repository was public on 31 December 2026: never add private material to it.**

## What LIL is

Legas Institute of Learning: a free, online, hands-on technology institute from Freetown, Sierra Leone, run like a real institution. Learners prove ability with real work, not videos and quizzes. All courses play inside one invented company, Kestrel Freight & Logistics (KFL). 25 paths, 29 courses. Digital Foundations (4 courses) comes first for everyone; most technical paths then begin with Computing Core.

Owner: **Bockarie Alfred Semion**, CEO and founder. Sign-off name on content: "Alfred Semion Bockarie". The Claude account used until December 2026 belonged to a friend, so the name "Roland" in old notes is not the owner.

## How the owner wants you to work

- Short messages, plain simple English. No introduction, no recap, no flattery. Be honest about what is not done.
- He has put Claude in charge: act, do not ask about things you can do or decide. Ask only for money, legal matters, and things only he can do.
- Quality bar: enterprise and university level. No placeholders, no mock data, no button that does nothing.
- Standing approval: merge your own pull requests when all checks pass. Never push to `main`.
- Books are written for the learner and complete enough to study alone: `content/_templates/BOOK-STANDARD.md`.
- He signs off content himself. **Never fill in `signoff`.** A rewritten lesson goes back to unsigned.
- Convert uploaded files to Markdown with `markitdown` before reading. Do not re-read the whole repository again and again.
- Never ask for tokens or passwords in chat. Secrets go into GitHub Actions secrets by his own hand.

## How it fits together

| Address | What | Where |
|---|---|---|
| legasinstitute.com | Public site, static, built by `tools/build_site.py` | learning server, nginx |
| my.legasinstitute.com | Learner portal, Django, `portal/` | learning server |
| learn.legasinstitute.com | Moodle 5.3 with the LIL theme, `moodle/`, `deploy/moodle/` | learning server |
| id.legasinstitute.com | Sign-in (authentik), `identity/blueprints/` | learning server |
| console.legasinstitute.com | Staff Console, Django, `console/`, own PostgreSQL | operations server (lil-ops) |
| status.legasinstitute.com | Gatus monitor, `deploy/ops/gatus.yaml` | operations server |

- Both servers are at Hetzner, joined by a private network. No web ports are open: all traffic comes through a Cloudflare Tunnel. Docker Compose on both (`deploy/compose.yml`, `deploy/ops/compose.yml`).
- The Console reads and writes the portal at `/internal/console/*` over the private network with the header `X-LIL-Key`. The portal talks to Moodle at `/lil/work.php` and authentik handles sign-in for portal and Moodle. The Console itself is entered through Cloudflare Access (email code).
- Content lives as plain text in `content/<course>/<week>/<mission>/`: `en.md`, `lab.yaml`, `sources.yaml`, and `check.yaml` or `task.yaml`, some with visuals. Builders in `tools/` make the Moodle bundle, the site, the portal catalogue, books, kits and setup lessons from it.
- `lil-check` (in `labkits/`) checks a learner's lab and prints a code. Pasting it into Moodle marks the task (220 of 851 tasks); the other 631 wait for a tutor.

## How a change reaches the servers

1. Branch, pull request, all checks green, squash merge. A ruleset protects `main` (pull request, linear history, `secrets-scan`, `iac-scan`, `content-check`, `identity-check`).
2. `hetzner-deploy` updates the learning server and then runs a live smoke test. `ops-deploy` updates lil-ops. `stack-test` builds the whole stack in GitHub. Each deploy has its own queue. Path filters in each workflow decide what runs.
3. There is no other way in: a chat session has no SSH. Server changes go through `infra/*/provision.sh` and these workflows; the owner can also open the Hetzner web console.

Weekly jobs: `labs` (runs lesson programs), `link-check` (source links). Nightly: backup 02:15 UTC, second copy, encrypted off-site copy in R2, restore test 04:30 UTC.

## What the new Claude account must connect

1. GitHub, with the Claude app installed on the `legasinstitute` organisation and access to `lil-platform`.
2. Cloudflare connector, signed in with LIL's Cloudflare account (DNS, tunnel, Access).
3. The private pack.
4. On the owner's own computer, the folder `Documents/LIL/Education` (reference notes for writing courses, 28 of 54 domains built on 31 December 2026; its `PROGRESS.md` names the next one). It is for the writer's reference, not for learners.

Names of the GitHub Actions secrets in use: `LIL_DEPLOY`, `HCLOUD_TOKEN`, `BREVO_SMTP_KEY`, `CLOUDFLARE_TUNNEL_TOKEN`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_ENDPOINT`, `MOODLE_WS_TOKEN`. Still to be created by the owner: `CF_API_TOKEN` (see CONSOLE-REBUILD.md). Secrets stay in GitHub, so changing the Claude account does not lose them.

## Before you start: checks

```
python3 tools/validate_content.py
cd portal  && PORTAL_TESTING=1  python3 manage.py test
cd console && CONSOLE_TESTING=1 python3 manage.py test
bash tests/e2e/marking.sh      # needs the full stack, runs in stack-test
```

Then `tests/walk/README.md` for a browser walk through every page and form.

## Working notes that save time

- In Claude Code sessions GitHub's GraphQL is blocked: use `gh api repos/legasinstitute/lil-platform/...`. Merge with `gh api -X PUT repos/legasinstitute/lil-platform/pulls/N/merge -f merge_method=squash`.
- The shell usually cannot open other websites; use a browser tool to check live pages.
- `stack-test` takes 8 to 10 minutes, a full deploy up to an hour when courses are imported.
- Checks do not run on a pull request that has merge conflicts.
- Moodle courses are identified by `shortname`, not `idnumber`.
- The task code logic exists twice and must stay the same: `portal/students/labkeys.py` and `labkits/lil-check/lilcheck/taskcode.py`.

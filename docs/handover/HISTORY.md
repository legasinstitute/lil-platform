# How it was built

| When | Pull requests | What |
|---|---|---|
| 17 to 18 Dec 2026 | 1 to 45 | Repository, sign-in configuration, Moodle theme, first courses (Digital Essentials, Online Safety, Computing Core, Security Operations), Lab Kit and `lil-check`, simulated SOC, Moodle importer |
| 18 to 19 Dec | 46 to 55 | Public site, AI for Everyone, Productivity, IT Support, GRC, Data Analysis, first sign-offs |
| 19 to 23 Dec | 56 to 92 | Live on Hetzner through Cloudflare, portal, Google sign-in, paths, step-by-step lessons, hands-on task step, second server, monitoring, off-site backups, restore test |
| 23 to 25 Dec | 93 to 130 | Certificates and badges, events, tutors, cohorts, help, the Console, announcements, marking, analytics, explainers, orientation lessons |
| 25 to 26 Dec | 131 to 158 | Courses improved, 20 new courses, every path opened |
| 26 Dec | 159 to 173 | Link checker, sign-offs, Networking rebuilt, library, 214 interactive pictures, full functional check of portal and Console, marking end to end |
| 26 to 31 Dec | branch only | Console rebuild, unfinished |

`git log` has the detail of each one.

## Faults worth remembering

- The Console only rehearsed its changes for days, because the switch `CONSOLE_ADAPTERS_LIVE` was never set. A system without its key must refuse and name the key.
- Anyone who could give permissions could take any permission. Now nobody gives more than they hold.
- A second deploy could cancel a waiting one. Each deploy has its own queue, and the newer waits (`infra/ci/wait-for-older-deploy.sh`).
- A second backup on one day listed its own checksum file, so the restore test failed until the next night.
- Task marking failed in production although tests passed, because no real stack test covered it. `tests/e2e/marking.sh` does now.
- A first check for "placeholders" looked at 7 of 29 courses and was reported as if it covered all. Say what a check covered.
- 135 of 1,254 source links were dead when first checked.

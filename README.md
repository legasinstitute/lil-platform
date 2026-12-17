# LIL Platform

The single source for everything that runs Legas Institute of Learning (LIL): servers, identity, the learning system, the LIL Console, the public website, Lab Kits and course content.

Nothing reaches a LIL server or learner unless it passes through this repository: reviewed, scanned and released from here.

## Layout

| Folder | What lives there |
| --- | --- |
| `infra/` | Servers, firewall, DNS, backups and monitoring as code (OpenTofu, Ansible) |
| `identity/` | authentik configuration: roles, groups, sign-in flows, invitations |
| `moodle/` | Moodle 5.3 LTS configuration and the LIL theme (light and dark; English, French strings kept for later) |
| `console/` | The LIL Console: CEO command centre and staff dashboards (Django) |
| `site/` | Public website and certificate verification page |
| `labkits/` | Lab Kit sources, installers, `lil-check`, build and signing scripts |
| `content/` | Course content as plain text, English first (more languages later), imported into Moodle |
| `tools/` | Validators and helper scripts used by CI |
| `docs/` | Architecture decision records and runbooks |
| `policies/` | Pointers to the adopted LIL policies |

## Rules

1. All changes go through a pull request with at least one review. `main` is always deployable.
2. No secrets in the repository, ever. CI scans every push for secrets.
3. Every lesson ships in English with sources and a subject-expert sign-off by the owner (`tools/validate_content.py` enforces it).
4. Pin every dependency and tool version.
5. Decisions that shape the system are recorded in `docs/adr/`.

## Licences

Code: MIT (`LICENSE`). Learning content in `content/`: CC BY-SA 4.0 unless a file says otherwise (`content/LICENSE.md`). The LIL name, monogram and certificate designs are not openly licensed.

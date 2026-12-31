# Working in lil-platform

Instructions for Claude and other agents working in this repository.

- New here, or no memory of earlier work? Read `docs/handover/README.md` first, then the pages it names. Update them when something they say changes.
- The owner is Bockarie Alfred Semion, CEO and founder. Keep messages short and plain, act without asking where you can, and be exact about what is and is not done.
- Read `README.md` and `docs/adr/` before changing structure.
- Work on a branch and open a pull request; never push to `main`.
- Never write secrets, tokens, passwords or real learner data into any file. Use placeholders such as `CHANGE_ME` and document where the real value is stored (GitHub Actions secrets or the server vault).
- Pin versions for every tool, image, action and package.
- Books are for learners who study alone: every lesson must meet `content/_templates/BOOK-STANDARD.md`. Never print a command result that did not come from really running it.
- Course content follows `content/_templates/` exactly; run `python3 tools/validate_content.py` before committing content.
- English only for launch. Do not write new French or other translations until the owner asks; existing French files stay and are checked if present.
- Every course starts with a generated setup mission. When a lab needs a new tool, add it to `labkits/tools.yaml` (install, verify, version) and run `python3 tools/build_setup_missions.py`; CI fails if setup missions are stale.
- The owner signs off content as subject expert. Never fill in `signoff` yourself.
- Brand: follow the LIL design system (teal, coral, sand; Fraunces, Atkinson Hyperlegible, JetBrains Mono). No gradient blobs.
- Keep changes small and reviewable: one concern per pull request.

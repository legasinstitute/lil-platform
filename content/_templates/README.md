# Content templates

Copy `course-id/` to start a course. Every Mission folder needs: `en.md`, `fr.md`, `lab.yaml`, `check.yaml`, `sources.yaml`. Shape of a Mission: Ticket, Concept, Watch it done, Lab, Your variation, Check, Workplace note (Wave 1 Production Pack).

Run `python3 tools/validate_content.py` (drafting) or `python3 tools/validate_content.py --release` (before publishing: also requires expert sign-off).

## Assessments: quiz or hands-on task

Each mission needs **one** assessment:

- `check.yaml` — a short quiz (single/multi/order/short questions).
- `task.yaml` — the **preferred** hands-on graded task: a brief, a deliverable the learner submits, questions about their own work, and a rubric a tutor grades against (pass / revise). A mission may keep both during the move away from quizzes.

Run `python3 tools/validate_content.py` before committing content.

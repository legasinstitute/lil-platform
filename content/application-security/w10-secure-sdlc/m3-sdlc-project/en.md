---
id: m3-sdlc-project
lang: en
title: "Project: a secure-development playbook and remediation"
minutes: 150
outcomes:
  - "Produce a team security playbook."
  - "Apply it in a remediation."
  - "Make security repeatable."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Make our security repeatable

One engineer who does security well is valuable. A *team* that does security well, repeatably, whether or not any particular person is in the room, is what actually protects a product over years. The difference between the two is a **playbook**: a written, shared account of how this team builds securely — the activities at each phase, who owns them, the standards, the gates — so that security is a property of the process, not of whoever happened to review the change.

Your job for this capstone-style project is to produce a secure-development playbook for a team and then *use* it, by taking a real vulnerability through a full remediation that follows the playbook end to end. You will turn everything in this course into something repeatable, and produce portfolio piece #22: a playbook plus a worked remediation that proves it works in practice, not just on paper.

## Before you begin

You need no special tools — this is a documentation-and-application project — though the remediation will involve reading and fixing code, so have the practice app (or a known vulnerable snippet) to hand. Have the whole course available in your mind, especially W10.1 (code review) and W10.2 (the lifecycle), because the playbook is essentially the lifecycle made concrete for one team, and the remediation applies the review and fixing skills.

Think of the playbook's audience: a new engineer joining the team next month who needs to know, without asking, how this team handles security. Everything you write should serve that reader: if a sentence would not help a newcomer build securely on their first week, it does not belong in the playbook.

## Concept

A secure-development playbook is the team's security operating manual. It has four parts, each drawn from the course:

**The lifecycle activities.** For each phase (requirements → operations, W10.2), what security activity this team does, concretely — not "threat model sometimes" but "features crossing a trust boundary get a STRIDE model in design review."

**The standards.** The short, shared rules everyone follows: the secure coding standard, the dependency policy, the secrets policy, the review expectations. These make "secure" checkable rather than a matter of individual memory.

**The ownership.** Who does what — engineers, security champions, the security team — so no activity falls in the gap between "everyone's job" and "no one's job."

**The gates.** The concrete checkpoints where security is enforced: the CI gates (W8), the per-feature definition-of-done (W10.2), the review requirements. A gate is where a standard stops being advice and becomes a requirement.

The playbook also carries the team's short **policies** — the standing rules that are not coding style but operating decisions:

```text
policies (excerpt)
dependency policy : pin + hash all deps; SCA gate on every PR; update weekly
secrets policy    : never in code/config; inject from vault; rotate on exposure
review policy     : every PR needs a security-lens review; High findings block merge
data policy       : collect the minimum; encrypt sensitive-at-rest; log no secrets
```

Then you **apply it** in a remediation, because a playbook that has never been used is untested theory. A remediation takes a real vulnerability and drives it to closure *the way the playbook says to*: confirm and assess it, fix it following the secure coding standard, add a regression test so it cannot return (W8), review the fix, and record what happened. Running a real bug through the playbook both fixes the bug and proves (or exposes gaps in) the process.

The deep value is **repeatability**. A one-off heroic fix protects against one bug once. A playbook-driven remediation protects against that *class* of bug forever, because it ends in a standard, a test, and a process step that catches the next one. The goal of this project is not to fix a bug — you can already do that — but to fix it in a way that makes the team permanently better at that kind of bug.

| Playbook part       | Contains                                          | From  |
|---------------------|---------------------------------------------------|-------|
| Lifecycle activities| The security activity at each SDLC phase          | W10.2 |
| Standards           | Secure coding, dependency, secrets, review rules  | W2–7, W10.1 |
| Ownership           | Who does each activity (eng / champions / sec team)| W10.2 |
| Gates               | CI checks, definition-of-done, review requirements | W8, W10.2 |

| Remediation step    | What you do                                       | From  |
|---------------------|---------------------------------------------------|-------|
| Confirm & assess    | Reproduce; rate severity & exposure               | W8–9  |
| Fix                 | Apply the secure pattern per the coding standard  | W2–6  |
| Prevent regression  | Add a security test that fails if it returns      | W8    |
| Review              | Secure code review of the fix                     | W10.1 |
| Record              | Note root cause + the process change that prevents recurrence | W10.2 |

## Watch it done

Hawa writes the KFL team's playbook, then runs a live IDOR bug through it. First, the **playbook** — compact enough that a new engineer reads it in ten minutes:

```text
KFL Secure-Development Playbook (v1, 2027-01-02)

LIFECYCLE
  requirements : security requirements + abuse cases on every feature
  design       : STRIDE threat model for anything crossing a trust boundary
  implement    : follow the secure coding standard (below)
  review       : every PR reviewed for security (follow-the-input + authz check)
  test         : SAST + SCA + security tests gate every PR; DAST nightly
  deploy       : TLS on; secrets injected; least-privilege service accounts
  operate      : monitor, patch deps weekly, IR plan for incidents

STANDARDS (secure coding)
  1 parameterised queries only        4 validate input / encode output
  2 per-object authz on every handler 5 fail closed on errors
  3 no secrets in code (inject them)  6 deps pass SCA before merge

OWNERSHIP
  engineers: secure coding, security review, threat-thinking
  champions: carry security context on each team; triage findings
  sec team : standards, tooling, hard cases, training

GATES (definition of done)
  [ ] requirements+abuse cases  [ ] threat model if boundary-crossing
  [ ] security review done      [ ] SAST/SCA/tests green
  [ ] deploy config reviewed    [ ] monitoring in place
```

Then she **applies it** to a reported bug: `get_note` returns any note by ID with no ownership check (the IDOR from W10.1). She follows the remediation steps in order. **Confirm & assess:**

```text
confirm: get_note(1, "bob") returns alice's note -> reproduced
assess : any authenticated user reads any note by ID. Severity HIGH
         (confidentiality breach, reachable from normal user input)
```

**Fix**, per standard rule 2 (per-object authz):

```python
def get_note(note_id, user):
    return db.execute("SELECT body FROM notes WHERE id=? AND owner=?",
                      (note_id, user)).fetchall()     # enforce ownership
```

**Prevent regression** — a test that fails if the bug returns (standard + W8):

```python
def test_note_ownership_enforced():
    assert get_note(1, "bob") == []     # bob cannot read alice's note 1
    assert get_note(1, "alice") != []   # owner still can
```

```text
get_note(1,"bob")   -> []        (fixed)
test_note_ownership_enforced -> passes
```

**Review** the fix (W10.1) and **record** the root cause and the *process* change that prevents the whole class:

```text
Remediation record — IDOR in get_note (2027-01-02)
- Root cause: handler fetched by ID without an ownership check
- Fix: added AND owner=?; regression test added
- Review: approved (ownership now enforced)
- PROCESS CHANGE: added "per-object authz on every handler" to the secure
  coding standard (rule 2) and to the review checklist, so the NEXT such
  handler is caught in review, not in production. Champions briefed.
```

To make sure the *process* change is the right one, she runs a quick **root-cause** pass rather than stopping at the symptom:

```text
root-cause ("why?" until it's systemic)
- why did alice's note leak?      handler had no ownership check
- why was there no check?          no standard required one; review didn't look for it
- why didn't review catch it?      "per-object authz" wasn't on the checklist
-> systemic fix: add the rule to the standard AND the review checklist (not just patch)
```

She also records the remediation in a one-line **log** the team keeps, so the pattern of what goes wrong is visible over time:

```text
remediation log
date        class   where            fix + process change
2027-01-02  IDOR    get_note         +owner check; +std rule 2; +review item
```

"The bug is fixed — but more importantly, the *class* of bug is now harder to reintroduce, because the standard names it, the review checklist looks for it, and a test guards this instance. That last step, the process change, is what makes the remediation worth more than a patch. A new engineer can open this playbook and this record and know exactly how we work and why rule 2 exists."

She tracks a few **metrics** so the team can see whether the playbook is working, not just assume it:

```text
playbook health (reviewed monthly)
- median time-to-remediate a High finding:   target < 7 days
- open findings:                              3 (2 accepted+dated, 1 in progress)
- remediations that ended in a process change: 5 of 5  (good)
- features shipped with the security gate met: 12 of 12
```

And she bakes the playbook's expectations into the **definition of done** that every feature must meet to ship, so the process is enforced, not merely documented:

```text
definition of done (security) — enforced at merge/release
[ ] abuse cases written          [ ] threat model (if boundary-crossing)
[ ] secure-coding standard met   [ ] security review approved
[ ] SAST/SCA/tests green         [ ] deploy config reviewed
```

Finally she keeps the playbook *alive* with a short changelog, so its rules visibly grow from real incidents rather than being frozen at v1:

```text
playbook changelog
v1.0  initial: lifecycle, standards, ownership, gates
v1.1  +std rule 2 (per-object authz) after the get_note IDOR remediation
```

## Lab

You will produce a secure-development playbook and apply it in a remediation.

1. **Write the playbook.** Cover the four parts: lifecycle activities (per phase), standards (secure coding + dependency + secrets + review), ownership (who does what), and gates (CI + definition-of-done + review requirements). Keep it concise enough to actually be read.
2. **Pick a real vulnerability.** Use one from the practice app or an earlier week (injection, IDOR, weak crypto, exposed secret, vulnerable dependency).
3. **Remediate by the playbook.** Run the five steps: confirm & assess (severity), fix (per the coding standard), prevent regression (a security test), review (secure review of the fix), record (root cause + the process change that prevents the class).
4. **Close the loop.** Make at least one concrete *process* change — a new standard rule, a new review-checklist item, a new CI gate — that would catch the next bug of this class, and show where you added it.
5. **Write it up.** Commit the playbook and the remediation record together. In your note, explain the difference between fixing a bug and remediating a class of bug, using your example.

**Try it yourself:** before the full project, take any bug you fixed earlier and write just its *process change* — the one rule or gate that would stop the next one like it. That single sentence is the heart of repeatable security, and the rest of the project is built around it.

## Common mistakes

- **A playbook nobody can read.** A forty-page document goes unread and unused. Keep it concise and concrete enough that a new engineer actually uses it.
- **Fixing the bug, not the class.** A patch with no process change protects against one instance; the next one like it still ships. End every remediation in a standard, test, or gate.
- **A playbook with no owners.** Activities with no named owner fall through. Assign each one.
- **Standards that are not gated.** A coding standard nobody enforces is a wish. Tie it to review and CI.
- **Skipping the regression test.** Without it, the same bug can return in the next refactor. Every fix gets a test that fails if it regresses.
- **No root-cause reflection.** "Fixed it" without asking why it happened guarantees it happens again. Record the root cause and the prevention.

## Go deeper

The remediation discipline here is a lightweight version of what mature teams call a **blameless post-incident process**: when something goes wrong, the goal is not to find who to blame but to find the *systemic* change that prevents recurrence. Applied to a code-level vulnerability rather than an outage, it is the same move — fix the instance, then change the system (standard, test, gate, training) so the class is harder to reintroduce. Teams that do this get compounding returns: every bug handled this way permanently raises the floor, so the same mistakes stop recurring and the team's attention moves to novel problems.

A playbook is also how security *knowledge transfers* without depending on individuals. The engineer who deeply understands why per-object authorization matters may leave; the playbook, the standard rule, and the review-checklist item they left behind keep teaching the rule to everyone who joins after. This is why writing things down is not bureaucracy but durability — it is the difference between a team whose security depends on who is currently employed and one whose security is built into how it works. The written artifact outlives the author, which is exactly what you want from a security practice.

Finally, this project is deliberately the shape of real senior application-security work. Much of what a security engineer actually does, day to day, is not finding exotic bugs — it is building the repeatable machinery (standards, gates, playbooks, training, remediation processes) that lets a whole engineering org produce secure software without every line passing through a specialist. Being able to write a playbook and drive a remediation that ends in a process change is a direct demonstration of that capability, which is why it is the right note to end the secure-SDLC week on and a strong piece for any portfolio.

It is worth dwelling on why the *process change* step is the one most teams skip and the one that matters most. Under pressure — a bug is live, a customer is waiting — the natural instinct is to fix the instance and move on, because the fix makes the immediate pain stop. But a fix with no process change leaves the team exactly as likely to write the same bug tomorrow; you have paid the cost of an incident and bought only a single repair. The process change is what converts that cost into an investment: the standard rule, the review-checklist item, the test, the gate that now catches the whole class. It takes an extra ten minutes at the end of a remediation, and it is the difference between a team that fixes the same kinds of bugs forever and a team that retires them one class at a time. A playbook's real purpose is to make that ten-minute step automatic — to build it into "how we handle a vulnerability" so it happens even when everyone is tired and the pressure is on.

Finally, a word on how this scales beyond one team. A good playbook is not only a team's internal manual; it is a template other teams can adopt, adapt, and improve, so that good security practice spreads horizontally across an organisation instead of being re-invented (or not) by each team. The security team's highest-leverage work is often exactly this: maintaining a strong default playbook, helping teams tailor it, and folding the lessons from each team's incidents back into the shared version so everyone benefits from every team's mistakes. That is how an organisation of hundreds of engineers can produce consistently secure software without a security specialist on every pull request — the knowledge lives in shared, evolving playbooks, and the specialists spend their scarce time improving the playbook and handling the genuinely novel. Building and using one well, as you do in this project, is a direct rehearsal of that work.

## Check yourself

1. What is the difference between fixing a bug and remediating a class of bug? **Answer:** Fixing patches one instance; remediating ends in a process change (a standard rule, test, or gate) that makes the whole class harder to reintroduce, so the next one like it is caught too.
2. What four parts make up the playbook? **Answer:** Lifecycle activities (per phase), standards (secure coding/deps/secrets/review), ownership (who does what), and gates (CI, definition-of-done, review requirements).
3. Why does every remediation end in a regression test? **Answer:** So the same vulnerability cannot silently return in a future change — the test fails if the bug is reintroduced.
4. Why write the playbook down rather than rely on knowledgeable people? **Answer:** People leave; a written playbook transfers the knowledge to everyone who joins, making security a property of the process rather than of individuals.
5. Why is the "process change" step the most valuable part of a remediation? **Answer:** It converts a one-time fix into permanent protection against the class, compounding over time so the same mistakes stop recurring.

## Your variation

Take a second vulnerability class you learned this course and add its prevention to your playbook: the standard rule, the review-checklist item, and the CI gate (if any) that would stop it. Commit it with the playbook.

## Workplace note

A secure-development playbook plus a worked remediation is the artifact that demonstrates you can make security *repeatable* — that you think not just about this bug but about the system that produces and catches bugs. This is the work of a security-minded senior engineer or a security team: not heroically finding every flaw, but building the standards, gates, and processes that let an entire organisation produce secure software as a matter of course, and turning each incident into a permanent improvement. The ability to write the playbook, drive a remediation that ends in a process change, and explain why that is worth more than a patch is exactly the judgement that distinguishes someone who *does* security tasks from someone who *owns* an organisation's security posture. It is also, fittingly, where this path's worked projects culminate: you began by fixing single bugs and you end by building the machine that keeps a whole team from writing them — which is the clearest possible evidence that the skills have become a practice rather than a set of facts you once learned. That shift — from knowing security to doing it repeatably, and building the process that makes a whole team do it repeatably — is the whole destination of the path, and the capability this final project is designed to prove.

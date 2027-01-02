---
id: m1b-owasp
lang: en
title: "The OWASP Top 10: the vulnerabilities that matter"
minutes: 120
outcomes:
  - "Explain each OWASP Top 10 (2021) category: what it is, how it happens, its impact."
  - "Recognise each class of vulnerability in real code and descriptions."
  - "Prioritise what to defend by risk to a specific application."
  - "Use the Top 10 as a shared vocabulary and a defence roadmap."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Know the vulnerabilities worth knowing

Most real-world breaches come from a small set of well-known vulnerability classes. Before you dive into fixing each, learn the OWASP Top 10 — what each category is, how it happens, and what it costs when it goes wrong — so you know what you are defending against. Write it up as a reference you will use all course, and rank the categories by how much they would hurt KFL specifically.

## Before you begin

No code to run this mission — the deliverable is a clear written reference and a justified risk ranking. You will read the OWASP Top 10 project and map each category onto the practice KFL app from Mission 1.

```console
$ # the Top 10 is a public standard; this mission turns it into YOUR team's reference
$ ls
attack-surface-map.md        # from m1 — you will map each Top 10 category onto these entry points
```

The one idea to hold: **the OWASP Top 10 is the map of where real breaches actually come from, so it is both your study agenda and your priority list.** Attackers are not endlessly creative; they reuse the same small set of mistakes — broken access control, injection, bad crypto, misconfiguration — in app after app. Learning the ten gives you three things at once: a checklist of what to look for, a shared vocabulary every security team uses, and, once you rank them for *your* app, a defensible order in which to spend finite defensive effort. The rest of this course is, essentially, learning to find and fix each of these categories.

## Concept

The **OWASP Top 10** is the industry's consensus list of the most critical web-application security risks, compiled by the Open Worldwide Application Security Project from real-world data and expert review. The 2021 edition:

| # | Category | How it happens | Impact |
|---|---|---|---|
| A01 | Broken Access Control | missing/incorrect checks on who may do what | users read or change others' data; privilege escalation |
| A02 | Cryptographic Failures | weak/absent crypto, secrets in the clear | sensitive data exposed (passwords, PII, cards) |
| A03 | Injection (SQLi, command, XSS…) | untrusted input mixed into a query/command/page | data theft, code execution, account takeover |
| A04 | Insecure Design | the flaw is in the design, not a bug | whole features are unsafe by construction |
| A05 | Security Misconfiguration | defaults, verbose errors, open settings | exposed admin panels, leaked internals |
| A06 | Vulnerable & Outdated Components | known-CVE libraries/frameworks | attacker uses a public exploit against you |
| A07 | Identification & Authentication Failures | weak login, sessions, password handling | account takeover, credential stuffing |
| A08 | Software & Data Integrity Failures | unverified updates, insecure deserialization, CI/CD tampering | malicious code reaches production |
| A09 | Security Logging & Monitoring Failures | you cannot see or prove an attack | breaches go undetected for months |
| A10 | Server-Side Request Forgery (SSRF) | server fetches an attacker-chosen URL | reach internal systems, cloud metadata |

### Reading the list well

Two things matter more than memorising the order. First, **A01 Broken Access Control is number one** because it is both the most common and among the most damaging — "can this user do this action on this object?" is the question most often left unasked, and you will spend all of Week 4 on it. Second, the categories **overlap and chain**: an injection (A03) may be possible because of insecure design (A04), found because monitoring failed (A09), and made worse because the component was outdated (A06). Real breaches are usually a chain, not a single category.

### From list to priorities

A generic Top 10 is a study guide; a Top 10 *ranked for your app* is a plan. The same category carries different risk depending on what the app holds and does:

```text
category               KFL impact                                  priority
A01 Broken Access Ctl  customers read each other's orders/PII       HIGH
A03 Injection          DB holds customer + payment references       HIGH
A07 Auth failures      account takeover of customer accounts        HIGH
A10 SSRF               app makes few server-side fetches            LOW (for now)
```

Ranking by *actual impact to this app* is how you spend finite defensive effort where it matters, instead of treating all ten as equal.

## Watch it done

Hawa walks the Top 10, and for each gives the plain example and the cost. For A01 she shows an order-lookup that never checks the order belongs to the caller — "change the id in the URL, read someone else's invoice." For A03 she shows the string-built SQL query from Mission 1. For A02 she shows passwords stored as unsalted MD5. "These are not exotic," she says. "They are the same handful of mistakes, over and over, app after app. Learn these ten and you can defend against most of what actually happens." Then she maps each onto the KFL attack-surface map from Mission 1 and ranks them: access control, injection and auth to the top, because of what KFL's database holds.

## Lab

1. **Summarise each OWASP Top 10 (2021) category** clearly in your own words — what it is, how it happens, its impact.
2. **Give a plain example per category**, ideally tied to an entry point on your Mission-1 attack-surface map.
3. **Note which categories apply** to a typical web app like KFL's (most will; say why any do not).
4. **Rank the ten by risk to KFL** and justify your top three.
5. **Commit `owasp-top10-reference.md`** — the summary plus the justified ranking. This is portfolio piece #2.

**Try it yourself:** take your top-ranked category and your lowest-ranked one and write, for each, the single question a code reviewer would ask to detect it (e.g. A01 → "does this handler check that the object belongs to the current user?"). If you cannot reduce a category to a reviewable question, you do not yet understand it well enough to defend against it.

## Common mistakes

- Memorising the order instead of the meaning. The rank is useful context, but being able to *recognise* each category in real code is the skill; the number is not.
- Treating the categories as independent. Real breaches chain several (design + injection + missing monitoring); your reference should note the common chains, not just isolated definitions.
- Ranking by how famous a category is rather than by impact to the app. SSRF is dramatic, but if your app makes almost no server-side fetches it may be low risk for you; rank by what would actually hurt *this* app.
- Copying OWASP's wording. A reference you paraphrased and tied to your own app is one you understand and can use; a copy-paste is neither (and, per the course, you write in your own words).
- Forgetting A09 (logging/monitoring). It is the category that decides whether any of the others are *detected*; teams routinely under-rank it until a breach runs unseen for months.

## Go deeper

The Top 10 is deliberately a *risk* list, not a *vulnerability* list — categories like Insecure Design (A04) and Software/Data Integrity Failures (A08) are about whole classes of weakness and process, not a single bug you can grep for. That is why "fixing the Top 10" is partly engineering (parameterized queries, output encoding) and partly discipline (threat modelling, dependency management, CI/CD integrity, monitoring). A team that treats security as only a list of code bugs will keep shipping A04 and A08.

There is also a companion list worth knowing exists: the **OWASP API Security Top 10**, which re-frames these risks for APIs, where broken object-level authorization (the API form of A01/IDOR) dominates even more heavily. As KFL's app is increasingly API-driven, that list matters as much as the web one — the underlying principle (check authorization on every object access) is identical.

**Think it through:** a colleague says "we are safe from the Top 10 because our web application firewall (WAF) blocks injection and XSS." Why is that wrong? *(A WAF can filter some injection and XSS payloads, but it does nothing for most of the list: it cannot tell whether a perfectly well-formed request is from a user authorized to access that object (A01), whether passwords are stored with weak crypto (A02), whether a dependency has a known CVE (A06), whether the design is unsafe (A04), or whether you are logging attacks (A09). A WAF is one defence-in-depth layer for a couple of categories, not coverage of the Top 10 — believing otherwise is itself a security misconfiguration (A05) of false confidence.)*

## Check yourself

1. Why does the OWASP Top 10 matter to a defender?
2. Which category is ranked #1 in 2021, and why?
3. Why rank the categories for a specific app rather than using the generic order?
4. Why are real breaches usually a chain of categories rather than one?
5. Why can a WAF not make you "safe from the Top 10"?

**Answers.**
1. It is the industry consensus on where real breaches actually come from, so it gives a checklist of what to defend, a shared vocabulary, and (once ranked) a priority order for finite effort.
2. Broken Access Control — it is both the most common and among the most damaging, because the "may this user do this to this object?" check is the one most often missing.
3. Because the same category carries different risk depending on what the app holds and does; ranking by actual impact to this app focuses effort where it would hurt most.
4. Because one weakness usually enables or worsens another (insecure design enables injection, missing monitoring hides it, an outdated component supplies the exploit), so defences must address the chain.
5. Because a WAF filters only some injection/XSS payloads and cannot address access control, crypto storage, vulnerable components, insecure design, or logging — most of the list — so it is one layer, not coverage.

## Your variation

Rank the OWASP Top 10 by how much damage each could do to KFL specifically, and justify your top three with reference to what KFL's app actually holds and does (customer PII, order and payment references, customer logins).

## Workplace note

Knowing the OWASP Top 10 is foundational literacy for application security — it is the map of what actually goes wrong, the shared vocabulary of every security team, and the agenda for everything you will learn to fix in this course. Being able to rank it for a specific app, and reduce each category to a reviewable question, is what turns that literacy into the judgement a team relies on.

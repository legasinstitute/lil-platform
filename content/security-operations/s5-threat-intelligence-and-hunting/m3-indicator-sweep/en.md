---
id: m3-indicator-sweep
lang: en
title: "Indicator sweep"
minutes: 180
outcomes:
  - "Sweep 30 days of proxy and DNS logs for indicators."
  - "Assess each hit: compromise, blocked attempt, or benign."
  - "Record absence of hits as a result."
  - "Never confuse a hit with a compromise — assess with context before concluding."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Have we already been hit?

Before we hunt for new behaviour, answer the obvious question: did any KFL machine talk to GRAIN TIDE's infrastructure in the last 30 days? For every hit, tell me what it *means*. A hit is not a compromise until you have looked — and I want the indicators that produced *no* hits recorded too, with the date range you searched.

## Before you begin

The lab uses the seven GRAIN TIDE indicators from Mission 1 and 30 days of fleet proxy and DNS logs. You sweep with DuckDB and assess each hit in context.

```console
$ duckdb -c "SELECT count(*) FROM read_json_auto('SOC/S5/fleet/proxy.jsonl')"
┌──────────┐
│ count(*) │
│ 1844210  │
└──────────┘
```

The one idea to hold: **a sweep answers "did we touch the enemy's infrastructure?", but a hit is a question, not an answer.** Searching past telemetry for known indicators is fast and routine after any important report — but the value is in the assessment that follows each hit: was the request *allowed* (possible compromise), *blocked* (attempted, stopped), or *benign* (a shared-hosting IP serving ordinary sites)? The same indicator can mean everything on one host and nothing on another, decided entirely by context — what was requested, what came back, what happened next. And a sweep that finds nothing is still a result worth recording, with the date range, because "no hits as of today" is evidence you will want next quarter.

## Concept

A **sweep** (retro-hunt) searches past telemetry for known indicators.

1. **Normalise** the indicators: lowercase domains with no trailing dot; hashes lowercase.
2. **Search** every relevant source: DNS (queries), proxy (domains, IPs), firewall, EDR (hashes).
3. **Gather context** per hit: first and last seen, count, hosts, and — crucially — was the request *allowed or blocked*? What came back? What happened on the host afterwards?
4. **Assess**: compromised, attempted (blocked), or benign (e.g. a shared-hosting IP serving other sites).
5. **Record no-hit indicators**: absence is evidence too, and it has a date.

```sql
-- hits for domain indicators, with context
WITH ioc(v) AS (VALUES ('parcel-status.example'), ('cdn-update.test'), ('kfl-portal-login.example'))
SELECT p.domain, p.host, min(p.time) AS first_seen, max(p.time) AS last_seen,
       count(*) AS n, string_agg(DISTINCT p.action, ',') AS actions
FROM read_json_auto('SOC/S5/fleet/proxy.jsonl') p
JOIN ioc ON p.domain = ioc.v
GROUP BY ALL ORDER BY first_seen;
```

### Shared infrastructure

An IP hosting many sites appears in normal traffic. Look at the **domain** requested: if it is an ordinary site, the hit is benign — which is exactly why the report gave that IP low confidence. The domain, not the IP, is what tells you whether the hit matters.

**Interactive:** 30 days, four indicators. One lights up everywhere and means nothing; one appears twice and means everything.

## Watch it done

Wanjiru's query returns four very different stories:

| Indicator | Finding | Assessment |
|---|---|---|
| `parcel-status.example` | LOS-OPS-07, 12 Sep, **allowed**, then a request for `label.dll`, then thousands of POSTs every few minutes all month | **compromised** |
| `cdn-update.test` | ACC-FIN-03, 19 Sep, one request, **blocked** by the proxy (403) | **attempted, blocked** |
| `192.0.2.150` | many hosts, all for ordinary shopping and news sites | **benign** shared hosting |
| `kfl-portal-login.example` | — | **no hits** (recorded with the date range) |

The sweep query returns the hits with just enough context to start the assessment — and the difference between the three jumps out of the `n` and `actions` columns:

```text
domain                  host         first_seen            n     actions
parcel-status.example   LOS-OPS-07   2027-09-12T09:00:00   3001  allowed   <- compromise
cdn-update.test         ACC-FIN-03   2027-09-19T11:00:00      1  blocked   <- attempted, stopped
kfl-portal-login.example (no hits — recorded with the 14 Aug–13 Sep range)
```

Four identical "hits" in a naive view; four completely different meanings once she reads the context. The compromise is loud only because she looked at what followed the first allowed request.

## Lab

1. Sweep all **seven** indicators across `SOC/S5/fleet/proxy.jsonl` and `dns.jsonl`.
2. Write `SOC/S5/m3/sweep.csv` (`ioc,host,first_seen_utc,last_seen_utc,count,assessment`). For the shared-hosting IP you may summarise in a few rows.
3. Write `SOC/S5/m3/notes.md`: indicators with **no hits**, the date range searched, and the hash (which source would you need to search for it?).
4. Run `lil-check soc-s5-m3`.

**Try it yourself:** run the sweep for the shared-hosting IP alone and look at the *domains* its hits carry. Write the one sentence that explains why dozens of hits on that IP are benign while two hits on `parcel-status.example` are a compromise — the answer is the whole lesson of this mission.

## Common mistakes

- Reporting a hit as a compromise. A connection happened; whether it *matters* depends on allowed/blocked and what followed — assess before you conclude.
- Judging a shared-hosting IP by the IP. Many legitimate sites share an IP; look at the domain requested, not the address, or you will flag the whole company's shopping habits.
- Skipping the "what happened next" step. The first allowed request to `parcel-status.example` is only a lead; the `label.dll` download and the recurring POSTs are what make it a compromise — follow the thread on the host.
- Not recording no-hit indicators. "We searched and found nothing, 14 Aug–13 Sep" is a real result you will want later; silence leaves the next analyst re-doing your work.
- Forgetting the hash. A file-hash indicator cannot be found in proxy/DNS logs at all; note honestly that it needs EDR or a file-inventory source this dataset lacks, rather than implying you searched for it.

## Go deeper

The sweep-then-hunt order is deliberate and worth internalising: a sweep is cheap and answers the urgent question ("are we already in trouble with *this* infrastructure?"), so you do it first and, if it finds a live compromise, you stop and declare an incident before anything else. Only once the known indicators are cleared do you move to hunting (Mission 4), which is slower and looks for the *behaviour* the indicators would miss when the attacker rotates to new infrastructure. Doing them in the other order risks spending a day hunting while an active compromise sits in plain sight in last week's proxy logs.

Recording absence rigorously is a mark of a professional analyst, because security questions recur. "Have we seen GRAIN TIDE?" will be asked again next quarter, and "no hits across proxy and DNS, 14 Aug–13 Sep 2027" is a far more useful answer than a vague "I don't think so" — it has a scope and a date, so next time you only need to search the new window. It is also honest about its limits: a no-hit result for a *hash* against *proxy/DNS* data is meaningless (the data could never contain it), and saying so prevents a false sense of safety.

**Think it through:** your sweep shows LOS-OPS-07 contacted `parcel-status.example` and then downloaded `label.dll`, followed by regular POSTs — a compromise. What do you do in the next 30 minutes? *(This is now an incident, so you apply Section S4: declare it, isolate LOS-OPS-07 with EDR (cutting the attacker off while preserving memory), preserve evidence before anything changes on the host, and begin scoping — which accounts logged on there, what credentials may be exposed, which other hosts it talked to. You do not keep sweeping the remaining indicators first; a confirmed live compromise takes priority over finishing the tidy list.)*

## Check yourself

1. What does a sweep hit actually tell you?
2. How should a blocked request to a known download domain be assessed?
3. Why look at the domain, not the IP, for a shared-hosting indicator?
4. How should indicators with no hits be handled?
5. Why do a sweep before a behavioural hunt?

**Answers.**
1. That a connection to the indicator happened — nothing more; the assessment (compromise / blocked / benign) still requires looking at allowed-vs-blocked and what followed.
2. As an attempted, blocked attack — then check the user and host for anything else, but the block means it did not succeed on that request.
3. Because many legitimate sites share one IP, so the IP alone produces benign hits; the domain requested is what distinguishes GRAIN TIDE's site from ordinary browsing.
4. Recorded with the date range searched (and the source), because absence is a dated result that saves future work and documents your coverage.
5. Because a sweep is fast and answers the urgent "are we already compromised by this infrastructure?"; a live hit there is an incident to act on immediately, before the slower behavioural hunt.

## Your variation

The sweep shows LOS-OPS-07 is compromised. In four sentences, describe what you do in the next 30 minutes, using what you learned in Section S4.

## Workplace note

Sweeps are routine SOC work after every important report, and the skill is entirely in the assessment: saying "compromised", "blocked" or "benign" with evidence, quickly, and never confusing a hit with a compromise. Recording no-hit results with their date range — and being honest that a hash cannot be found in proxy logs — is what makes your "we're clear" trustworthy to the people who act on it.

---
id: m1-black-box-techniques
lang: en
title: "Black-box techniques"
minutes: 150
outcomes:
  - "Use equivalence partitioning and boundary value analysis."
  - "Cover logic with decision tables."
  - "Get strong coverage from few cases."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Design cases, don't guess them

Testing the fee calculator with ten random numbers misses the bugs and wastes time. Use real **test-design techniques** to derive the *right* cases from the rules — the fewest tests that catch the most bugs. Design the fee calculator's test cases properly.

## Concept

**Equivalence partitioning**: split inputs into groups that should behave the same; test one value from each (if 0-5kg is one band, testing 2kg covers the whole band). **Boundary value analysis**: bugs cluster at edges, so test *on and around each boundary* (for a 5kg boundary: 4.99, 5, 5.01). Together these turn infinite inputs into a handful of high-value cases.

**Decision tables** cover combinations of conditions. For a fee with `city`, `urgent` and a weight band, list each combination of conditions and its expected output — so no rule interaction is missed:

| City | Urgent | Weight band | Expected fee |
|---|---|---|---|
| Freetown | no | 0-5 | base |
| Freetown | yes | 0-5 | base x1.5 |
| ... | ... | ... | ... |

**State transition** testing covers things with states (a parcel: received → in transit → delivered) — test valid moves and that invalid ones are rejected. Pick the technique to fit the thing: partitions/boundaries for input ranges, decision tables for combined rules, state transitions for workflows.

## Watch it done

Patrick designs the fee cases: equivalence classes for weight bands (one value each), boundary values around each band edge (just below, on, just above), and a decision table across city x urgent x band. Twenty well-chosen cases instead of a hundred random ones — and they immediately expose an off-by-one at the 5kg boundary.

## Lab

1. For the fee calculator rules, write equivalence classes and the boundary values for weight (and any other ranged input).
2. Build a decision table across the combined conditions (city, urgent, weight band) with the expected fee for each row.
3. Add a state-transition table for parcel status (valid and invalid moves).
4. Put them in `test-cases.md`; note which bug each boundary is guarding against. Commit.

## Your variation

Run your boundary cases against the actual fee calculator (from the Web Development course or a provided build) and record any that fail — designed cases find real bugs.

## Workplace note

Designing cases with equivalence, boundaries and decision tables is the core craft of testing: it is how you get confidence without infinite effort, and it is exactly what interviewers ask you to do on the spot. It separates testers who find bugs from those who hope to.

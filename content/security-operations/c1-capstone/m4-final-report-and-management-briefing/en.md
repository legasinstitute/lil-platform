---
id: m4-final-report-and-management-briefing
lang: en
title: "Final report and management briefing"
minutes: 480
outcomes:
  - "Write a complete incident report for technical and executive readers."
  - "Measure impact, including personal data and notification duties."
  - "Brief management on one page with the decisions they must make."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** The report and the board briefing

Two documents. The final report goes to the CISO, legal, the insurer and the auditors. The briefing goes to the Managing Director and the Nairobi country manager tomorrow morning: one page, no jargon, and the decisions they need to take.

## Guidance

**Final report** (1,500 words or more): Executive summary, Timeline, Scope, Root cause, Impact, Detections, Actions taken, Recommendations, Lessons learned. Use S4's structure, add the cloud part, and measure the data taken (database dump through DNS, and the backups downloaded from S3).

**Impact and duties**: customer names, phone numbers, addresses and shipment history are personal data. Data protection laws in Kenya and other countries where customers live may require notifying a regulator and the people affected within set deadlines. State what you know and recommend legal review; do not give legal conclusions yourself.

**Management briefing** (450 words or fewer): Situation, Impact, What we have done, Decisions needed, Next steps. Decisions are real choices with options and a recommendation (for example: notify customers now or after legal review; keep the portal offline until rebuilt).

Rules: Work alone. You may use course notes, documentation and your own earlier work. AI tools may draft text only under your S6 policy; you must disclose any use and you are accountable for every claim.

## Lab

1. Write `SOC/CAP/report/final-report.md`.
2. Write `SOC/CAP/report/briefing.md`.
3. Run `lil-check soc-cap-m4`, then `lil-check soc-cap-proof` for the whole capstone package.

## Check

Answer the questions in this Mission's check.

## Workplace note

The report and the briefing are the two documents your future employer will most want to see. Write them as if they will be read by a regulator, because one day yours will be.

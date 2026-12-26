---
id: m2-enumeration
lang: en
title: "Enumeration: digging into services"
minutes: 150
outcomes:
  - "Enumerate services for detail."
  - "Find useful information in services."
  - "Build a detailed service picture."
kit: "lil-offensive-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mustapha Sesay
**Subject:** Dig deeper into what you found

Scanning finds the services; enumeration digs into them for the details that reveal weaknesses — users, shares, configurations, versions, banners. Learn to enumerate the services on your lab targets thoroughly, building the detailed picture that vulnerability analysis needs.

## Concept

**Enumeration** goes deeper than scanning: for each discovered service, you extract detailed information — **banners and versions**, **configurations**, **users or accounts**, **shares**, directory structures, and anything the service reveals. This detail is what reveals **specific weaknesses**: a precise software version maps to known vulnerabilities, a misconfiguration is directly exploitable, an exposed user list aids further testing. The skill is being **thorough** (services often reveal more than they should when queried) and **organised** (recording the detail per service). Enumeration against your **lab targets** builds the detailed service picture that the vulnerability-analysis phase turns into findings. It's often where the most useful information in a test comes from — the difference between 'a web server is running' and 'this exact version, with this misconfiguration, exposing this'.

## Watch it done

Mustapha enumerates a service on a lab target: exact version from the banner, a misconfiguration, an exposed listing. 'Scanning said a service is there; enumeration says exactly what and how it's set up,' he says. 'This detail is where the weaknesses show. Thorough enumeration is where a lot of tests are won — and where defenders learn what their services give away.'

## Lab

1. Enumerate the services on a lab target thoroughly (versions, banners, configs, users/shares as applicable).
2. Extract the details that could reveal weaknesses.
3. Build a detailed, organised per-service picture.
4. Commit the enumeration findings.

## Your variation

Note one piece of information a service revealed that it shouldn't have, and what the defender should change.

## Workplace note

Thorough enumeration produces the detailed service picture that vulnerability analysis turns into findings — it's often where a test's most useful information comes from. Doing it well, on your own lab, is a core offensive-security skill with a direct defensive lesson.

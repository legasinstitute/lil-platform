---
id: m2-stix-and-sharing
lang: en
title: "STIX 2.1 and sharing intelligence"
minutes: 180
outcomes:
  - "Describe intelligence as STIX 2.1 objects and relationships."
  - "Write valid STIX indicator patterns and a bundle by hand."
  - "Explain how platforms such as MISP and TAXII servers share intelligence."
  - "Keep a TLP marking attached to every object through sharing."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Machine-readable, please

Copying indicators by hand into each tool does not scale, and it loses the handling label along the way. The ISAC and our platforms speak STIX 2.1. Turn the GRAIN TIDE essentials into a STIX bundle we could import, keep the TLP marking on every object, and be able to read the JSON yourself — because one day an import will silently drop half of it and you will need to know why.

## Before you begin

The lab has you write a STIX 2.1 bundle by hand for the GRAIN TIDE intelligence from Mission 1. You generate UUIDs with Python and validate the JSON structure.

```console
$ python3 -c "import uuid; print(uuid.uuid4())"
7b1f6c2e-0d4a-4e8b-9a51-2f3c8d9e1a10
```

The one idea to hold: **STIX 2.1 is intelligence written so machines can read it — a graph of typed JSON objects linked by relationships — and writing it by hand is what lets you trust (and debug) the automated sharing that runs on it.** A threat actor, the techniques it uses, the indicators that reveal it, and the relationships between them all become objects with stable IDs; a bundle wraps them for transport; TAXII moves them and MISP/OpenCTI store and share them. The craft is precision: a valid indicator pattern (`[domain-name:value = '...']`), a correct `type--uuid` id, UTC timestamps, and — critically — a TLP marking referenced from every object so the handling rule you learned in Mission 1 survives the trip into a machine and out the other side.

## Concept

**STIX 2.1** (Structured Threat Information Expression, an OASIS standard) describes intelligence as JSON objects linked by relationships.

### Objects you need

| Type | Holds |
|---|---|
| threat-actor / intrusion-set | the group |
| attack-pattern | a technique, linked to ATT&CK in `external_references` |
| indicator | a detection pattern, `pattern_type: stix`, `valid_from` |
| malware, tool | the software |
| relationship | `indicates`, `uses`, `attributed-to`… with `source_ref` and `target_ref` |
| sighting | "we saw this indicator here, this many times" |
| marking-definition | TLP and other handling |

Every object has `type`, `id` (`type--` then a UUID v4), `spec_version: "2.1"`, and `created`/`modified` (UTC timestamps ending in `Z`). A **bundle** wraps objects for transport.

### Patterns

```
[domain-name:value = 'cdn-update.test']
[ipv4-addr:value = '198.51.100.77']
[file:hashes.'SHA-256' = '4be17c...d0']
```

An object path, an operator, a quoted value, in square brackets. `ip == 1.2.3.4` and `ipv4:1.2.3.4` are **not** valid STIX.

### An indicator object

```json
{"type": "indicator", "spec_version": "2.1",
 "id": "indicator--0b0f9e6e-6f4a-4b64-9d4e-2a1f6c2b9e11",
 "created": "2027-09-28T10:00:00.000Z", "modified": "2027-09-28T10:00:00.000Z",
 "name": "GRAIN TIDE download domain", "pattern_type": "stix",
 "pattern": "[domain-name:value = 'cdn-update.test']", "valid_from": "2027-09-28T10:00:00.000Z",
 "object_marking_refs": ["marking-definition--<the TLP:AMBER marking id>"]}
```

STIX 2.1 publishes fixed IDs for the older TLP 1.0 markings; TLP 2.0 markings are published by FIRST/OASIS as extension marking-definitions. In this lab, define your own TLP:AMBER marking-definition and reference it from every object.

### Sharing

**TAXII** is the transport protocol (servers, collections) for STIX. **MISP** is a widely used open-source sharing platform that imports/exports STIX; **OpenCTI** is an open-source platform built on STIX. Sharing groups (ISACs, national CERTs) decide what flows where under TLP.

**Interactive:** GRAIN TIDE in STIX. A PDF is for people; STIX is for machines. Build the graph object by object and watch the relationships link them.

## Watch it done

Wanjiru creates the threat-actor, one attack-pattern for T1053.005 with its ATT&CK `external_references`, three indicators, and four relationships (`indicates` from each indicator to the actor, `uses` from the actor to the attack-pattern). She generates UUIDs with Python, validates the JSON, and adds a TLP:AMBER marking-definition referenced from every object. She explains to a colleague why `valid_until` matters for domain indicators: GRAIN TIDE changes them every few weeks, so an indicator with no expiry quietly becomes a false positive on whoever registers the domain next. A relationship and a sighting complete the graph — the first links an indicator to the actor, the second records that KFL itself saw it:

```json
{"type":"relationship","spec_version":"2.1","id":"relationship--<uuid4>",
 "created":"2027-09-28T10:00:00.000Z","modified":"2027-09-28T10:00:00.000Z",
 "relationship_type":"indicates",
 "source_ref":"indicator--0b0f9e6e-...","target_ref":"threat-actor--<uuid4>",
 "object_marking_refs":["marking-definition--<TLP:AMBER>"]}
{"type":"sighting","spec_version":"2.1","id":"sighting--<uuid4>",
 "created":"2027-09-28T10:05:00.000Z","modified":"2027-09-28T10:05:00.000Z",
 "sighting_of_ref":"indicator--0b0f9e6e-...","count":3001,
 "first_seen":"2027-09-12T09:00:00Z","last_seen":"2027-10-01T00:00:00Z",
 "where_sighted_refs":["identity--<kfl>"],
 "object_marking_refs":["marking-definition--<TLP:AMBER>"]}
```

Note the sighting reveals KFL observed the activity, so it carries its own marking and needs approval before it leaves.

## Lab

1. Write `SOC/S5/m2/bundle.json`: a bundle containing the GRAIN TIDE actor, at least one attack-pattern with its ATT&CK ID, at least three indicators, an `indicates` relationship from each indicator to the actor, a `uses` relationship from the actor to the attack-pattern, and a TLP:AMBER marking referenced from every object.
2. Use version-4 UUIDs and UTC timestamps.
3. Run `lil-check soc-s5-m2`.

**Try it yourself:** write one indicator object completely, then hand the raw JSON to a classmate (or paste it into a JSON validator). If it does not parse, or the `pattern` is not a valid STIX pattern, fix it before building the rest — a bundle is all-or-nothing on import, so one malformed object can take the whole thing down, and finding that by reading the JSON is exactly the skill the ticket asks for.

## Common mistakes

- An `id` that is not `type--uuid`. `IOC-0001` or a bare hash is not a STIX id; every object needs `<type>--<uuid v4>`, and relationships break if the ids do not match.
- An invalid pattern. `[ipv4-addr:value = '198.51.100.77']` is valid; `ip == 198.51.100.77` and `ipv4:198.51.100.77` are not — the object-path/operator/quoted-value/brackets shape is mandatory.
- Forgetting the marking on some objects. A TLP marking on the bundle but not on each object means handling is lost the moment an importer splits the bundle; reference the marking from every object.
- No `valid_from`/`valid_until` on volatile indicators. Domains and IPs rotate; an indicator with no expiry outlives the attacker's use of it and fires on the next owner.
- Relationships pointing at the wrong ref. `source_ref` and `target_ref` must be the exact object ids; a typo yields a relationship to nothing, which importers silently drop.

## Go deeper

STIX and TAXII appear in a great many SOC, CTI (cyber threat intelligence) and SOAR job descriptions, and the reason to learn to read and write the JSON *by hand* — even though tools usually generate it — is debugging. When a MISP or OpenCTI import "works" but only half the indicators appear, the cause is almost always a malformed object, a bad relationship ref, or a marking the importer rejected, and the only way to find it is to read the bundle. An analyst who can do that is far more valuable than one who can only click "import" and shrug when it half-fails.

The sighting object is where sharing becomes two-way and where judgement re-enters. A `sighting` records that *you* saw an indicator in *your* environment — which is enormously useful to the sharing group, but also reveals that you were targeted (and possibly hit). So a sighting carries its own sensitivity: you share the fact and the indicator, under an agreed TLP and with management approval, but you strip internal detail (hostnames, user names) that the community does not need and that would expose KFL. That is the Mission 1 handling discipline, now operating on the data you contribute rather than the data you receive.

**Think it through:** you want to add a `sighting` that LOS-OPS-07 contacted `parcel-status.example` (you will confirm it in Mission 3). What does a sighting need, and what does sharing it reveal? *(A sighting needs `sighting_of_ref` (the indicator it confirms), `count`, `first_seen`/`last_seen`, and `where_sighted_refs` (an identity for the observer). Sharing it back to the ISAC reveals that KFL itself observed GRAIN TIDE activity — i.e. that KFL was targeted and possibly compromised — so it needs its own TLP decision and management approval before it leaves, and you would share the indicator and counts, not the internal hostname LOS-OPS-07 or the user behind it.)*

## Check yourself

1. What does a STIX id look like?
2. Which of these is a valid STIX pattern: `[ipv4-addr:value = '198.51.100.77']`, `ip == 198.51.100.77`, or `ipv4:198.51.100.77`?
3. What is TAXII?
4. Why reference the TLP marking from every object, not just the bundle?
5. What extra sensitivity does a `sighting` carry, and why?

**Answers.**
1. `type--uuid` — the object type, two hyphens, then a version-4 UUID (e.g. `indicator--<uuid4>`).
2. `[ipv4-addr:value = '198.51.100.77']` — object path, operator, quoted value, in square brackets.
3. The transport protocol (servers and collections) for moving STIX between parties.
4. Because an importer may split the bundle into individual objects, and an object with no marking loses its handling rule — so the TLP must be attached to each object to survive.
5. It reveals that you observed the activity in your own environment — i.e. that you were targeted/possibly compromised — so it needs its own TLP and management approval and should omit internal detail like hostnames and user names.

## Your variation

Add a `sighting` object recording that LOS-OPS-07 contacted `parcel-status.example`. List the fields a sighting needs, and explain in two sentences what sharing it back to the ISAC reveals about KFL and how you would handle that.

## Workplace note

STIX and TAXII are named in many SOC, CTI and SOAR roles, and being able to read and write the JSON by hand is precisely what lets you debug an import that silently drops half the indicators — the failure that defeats analysts who only know the buttons. Contributing sightings back, correctly marked and stripped of internal detail, is also how a SOC earns its place in a sharing community rather than only taking from it.

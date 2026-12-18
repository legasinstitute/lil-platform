---
id: m2-stix-and-sharing
lang: en
title: "STIX 2.1 and sharing intelligence"
minutes: 180
outcomes:
  - "Describe intelligence as STIX 2.1 objects and relationships."
  - "Write valid STIX indicator patterns and a bundle by hand."
  - "Explain how platforms such as MISP and TAXII servers share intelligence."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Machine-readable, please

Copying indicators by hand into each tool does not scale. The ISAC and our platforms speak STIX 2.1. Turn the GRAIN TIDE essentials into a STIX bundle we could import, and keep the TLP marking on it.

## Concept

**STIX 2.1** (Structured Threat Information Expression, an OASIS standard) describes intelligence as JSON objects linked by relationships.

**Objects you need**

| Type | Holds |
|---|---|
| threat-actor / intrusion-set | the group |
| attack-pattern | a technique, linked to ATT&CK in `external_references` |
| indicator | a detection pattern, `pattern_type: stix`, `valid_from` |
| malware, tool | the software |
| relationship | `indicates`, `uses`, `attributed-to`... with `source_ref` and `target_ref` |
| sighting | "we saw this indicator here, this many times" |
| marking-definition | TLP and other handling |

Every object has `type`, `id` (`type--` followed by a UUID version 4), `spec_version: "2.1"`, `created` and `modified` (UTC timestamps ending in Z). A **bundle** wraps objects for transport.

**Patterns**

```
[domain-name:value = 'cdn-update.test']
[ipv4-addr:value = '198.51.100.77']
[file:hashes.'SHA-256' = '4be17c...d0']
```

**Example indicator**

```json
{"type": "indicator", "spec_version": "2.1", "id": "indicator--0b0f9e6e-6f4a-4b64-9d4e-2a1f6c2b9e11",
 "created": "2027-09-28T10:00:00.000Z", "modified": "2027-09-28T10:00:00.000Z",
 "name": "GRAIN TIDE download domain", "pattern_type": "stix",
 "pattern": "[domain-name:value = 'cdn-update.test']", "valid_from": "2027-09-28T10:00:00.000Z",
 "object_marking_refs": ["marking-definition--<the TLP:AMBER marking id>"]}
```

STIX 2.1 publishes fixed IDs for TLP 1.0 markings; TLP 2.0 markings are published by FIRST and OASIS as extension marking-definitions. In this lab, define your own TLP:AMBER marking-definition and reference it.

**Sharing**: **TAXII** is the transport protocol (servers, collections) for STIX. **MISP** is a widely used open-source sharing platform; it imports and exports STIX. **OpenCTI** is an open-source platform built on STIX. Sharing groups (ISACs, national CERTs) decide what flows where under TLP.

**Generating IDs**: `python -c "import uuid; print(uuid.uuid4())"`.

**Visual:** the graph "GRAIN TIDE in STIX" draws the actor in the middle, indicators linked by `indicates`, techniques by `uses`, and a sighting from KFL.

## Watch it done

Wanjiru creates the actor, one attack-pattern for T1053.005 with its ATT&CK reference, three indicators, and four relationships. She validates the JSON, generates UUIDs with Python, and adds a TLP:AMBER marking-definition referenced from every object. She explains to a colleague why `valid_until` matters for domains: GRAIN TIDE changes them every few weeks.

## Lab

1. Write `SOC/S5/m2/bundle.json`: a bundle with GRAIN TIDE, at least one attack-pattern with its ATT&CK ID, at least three indicators, `indicates` relationships from each indicator to the actor, a `uses` relationship from the actor to the attack-pattern, and a TLP:AMBER marking.
2. Use version 4 UUIDs and UTC timestamps.
3. Run `lil-check soc-s5-m2`.

## Your variation

Add a `sighting` object recording that LOS-OPS-07 contacted `parcel-status.example` (you will confirm it in Mission 3). Which fields does a sighting need, and what does sharing it back to the ISAC reveal about KFL?

## Check

Answer the questions in this Mission's check.

## Workplace note

STIX and TAXII are listed in many SOC, CTI and SOAR job descriptions. Being able to read and write the JSON by hand is what lets you debug an import that silently drops half the indicators.

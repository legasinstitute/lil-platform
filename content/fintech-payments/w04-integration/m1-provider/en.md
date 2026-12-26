---
id: m1-provider
lang: en
title: "Integrating a payment API (test mode)"
minutes: 150
outcomes:
  - "Integrate a payment provider's API."
  - "Create charges in test mode."
  - "Handle the integration safely."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Connect to a real payment provider, safely

Most systems don't process cards directly — they integrate a payment provider. Learn to integrate a provider's API (in test/sandbox mode, with test keys and test cards — never real money), creating a charge end to end, and handling the integration the right way (server-side, test credentials, no real card data).

## Concept

Building card processing yourself is hard and heavily regulated, so systems integrate a **payment provider** (Stripe, and similar) via its API. The right integration: you always work in the provider's **test/sandbox mode** with **test API keys** and the provider's **published test card numbers** (so nothing involves real money or real cards — this is how you develop and how this course works, exclusively); charges and sensitive calls happen **server-side** (your secret key never reaches the browser); and — critically — **real card data never touches your server** (the provider's client-side components collect it and give you a token; you charge the token). You integrate the provider end to end in test mode: set up, create a charge (authorize/capture), and get the result. This is how most real payment integrations work, and doing it correctly in test mode is a directly employable skill.

## Watch it done

Adama integrates the provider in test mode: test keys, a test card number the provider publishes, a server-side charge created and confirmed — all sandbox, no real money anywhere. 'Nobody builds card processing themselves,' she says. 'You integrate a provider — in test mode, with test keys and test cards, server-side, and the real card data never touches your server. That is the correct, safe, employable way, and the only way we work here.'

## Lab

1. Integrate a payment provider's API in test/sandbox mode (test keys).
2. Create a charge end to end using the provider's published test card numbers (authorize/capture).
3. Keep sensitive calls server-side; ensure no real card data touches your server.
4. Commit the integration (test mode only; no secrets in code — use placeholders/env).

## Your variation

Explain why you use the provider's client-side components so that card data never reaches your server, and what that protects.

## Workplace note

Integrating a payment provider correctly — in test mode, server-side, with card data never touching your server — is how most real payment systems are built. It's a directly employable skill, and doing it the right way (test mode, no real card data) is both safe and correct.

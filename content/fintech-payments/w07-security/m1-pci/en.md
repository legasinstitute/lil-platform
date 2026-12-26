---
id: m1-pci
lang: en
title: "Protecting card data: PCI DSS and keeping data out of scope"
minutes: 150
outcomes:
  - "Explain PCI DSS at a practical level."
  - "Keep card data out of your systems."
  - "Use tokenization correctly."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Handle card data by not handling it

The safest way to handle card data is to never touch it. Learn PCI DSS at a practical level, and the modern approach that most systems take: keep card data entirely out of your systems using the provider's tokenization — so a breach of your servers exposes no card data.

## Concept

**PCI DSS** is the security standard for handling card data — and it's onerous, because card data is so sensitive. The practical insight most modern systems use: the best way to comply is to **minimise your scope** by **never storing or even touching raw card data**. The provider's **client-side components collect the card** and return a **token** (a reference you can charge later) — so the raw card number never reaches your server, and a breach of your systems exposes **no card data** (because there's none to steal). You charge and manage payments by **token**, store tokens (not card numbers), and keep your systems out of most PCI scope. This 'don't handle it' approach is how the vast majority of businesses safely accept cards. You implement payment handling that uses tokenization so no card data ever touches your system, and explain the PCI scope reduction it achieves.

## Watch it done

Adama makes the point sharp: 'The securest card data is the card data you never have.' Her integration uses the provider's tokenization: the card is collected client-side, her server only ever sees a token, and she charges the token. 'If my servers are breached, there is no card data to steal — because there never was any. That is how you protect card data: by never touching it. It also keeps you out of most of PCI scope.'

## Lab

1. Explain PCI DSS at a practical level and why minimising scope matters.
2. Implement payment handling that uses tokenization so no raw card data touches your system.
3. Charge and manage by token; store tokens, never card numbers.
4. Commit the implementation and a note on the PCI scope reduction achieved.

## Your variation

Explain why 'a breach exposes no card data because we never store it' is a far stronger position than 'we store card data very securely'.

## Workplace note

Keeping card data entirely out of your systems via tokenization is the modern, correct way to protect it — a breach exposes nothing because there's nothing to steal. Understanding PCI DSS practically and designing for minimal scope is essential, highly-valued payment-security knowledge.

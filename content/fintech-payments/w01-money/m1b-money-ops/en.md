---
id: m1b-money-ops
lang: en
title: "Money operations, rounding and allocation"
minutes: 120
outcomes:
  - "Perform safe money arithmetic."
  - "Apply correct rounding."
  - "Allocate amounts without losing money."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Do money arithmetic that always balances

Money arithmetic has traps — especially division and allocation, where naive code loses or creates fractions of a cent. Learn to add, subtract, multiply and (carefully) divide money correctly, and to allocate an amount into parts that always sum exactly back to the whole.

## Concept

Operations on your money type need care. Addition/subtraction (same currency) and multiplication by a quantity are straightforward with integer minor units. **Division and allocation** are the trap: splitting 10.00 three ways can't be 3.333... each — you must **allocate** so the parts sum **exactly** to the original (e.g. 3.34, 3.33, 3.33), distributing the remainder deliberately rather than rounding each and losing or gaining a cent. This 'penny allocation' problem appears constantly (splitting bills, fees, taxes, interest) and naive rounding causes money to leak. You also apply **consistent rounding rules** where needed. Building these operations so they always balance — nothing lost, nothing created — is core to trustworthy financial code.

## Watch it done

Adama splits 10.00 three ways: naive rounding gives 3.33 each, summing to 9.99 — a lost cent. Her allocator gives 3.34, 3.33, 3.33, summing exactly to 10.00. 'Divide money naively and you leak value, every time, forever,' she says. 'Allocate the remainder deliberately so the parts always sum back to the whole. Money systems must balance to the cent.'

## Lab

1. Implement safe money arithmetic (add, subtract, multiply) on your money type.
2. Implement allocation: split an amount into parts that sum exactly to the original.
3. Apply consistent rounding where division is unavoidable.
4. Commit the operations with tests proving nothing is lost or created.

## Your variation

Show the difference between rounding each part and allocating the remainder, and why only allocation balances.

## Workplace note

Money operations that always balance — especially correct allocation — are essential to financial software. The penny-allocation problem appears everywhere, and getting it right (nothing lost or created) is what keeps a money system trustworthy and auditable.

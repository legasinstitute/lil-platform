---
id: m3-cloud-project
lang: en
title: "Project: design a cloud network for KFL"
minutes: 150
outcomes:
  - "Design a secure, scalable cloud network."
  - "Apply fundamentals to the cloud."
  - "Justify and document the design."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Design KFL's cloud network

Design a secure, scalable cloud network for a KFL service: a VPC with public and private subnets, routing, default-deny security groups, a load balancer for the public service, and secure access to private resources — applying everything you know to a modern cloud architecture, documented and justified.

## Concept

This applies the whole course to the cloud. You design KFL's cloud network: a **VPC** with **public subnets** (load-balanced internet-facing service) and **private subnets** (databases, internal services with no direct internet exposure), **routing** and a **NAT gateway** for private outbound, **security groups** as least-privilege firewalls between tiers, and secure **access** to private resources (bastion or VPN, not public exposure). You justify each choice against security and scalability, and document it as a clear architecture a team could build. It's the same design thinking as your on-prem network — addressing, routing, segmentation, least privilege — expressed in cloud building blocks.

## Watch it done

Aminata designs KFL's cloud network: load balancer and public subnet for the web tier, private subnets for app and database tiers with no public IPs, security groups allowing only tier-to-tier traffic on needed ports, NAT for private outbound, access to private resources only via VPN. She documents and justifies it. 'Same principles, cloud building blocks,' she says. 'Secure, scalable, and clearly the same brain that designed the on-prem network.'

## Lab

1. Design a secure, scalable cloud network for a KFL service (VPC, public/private subnets, routing, NAT).
2. Add a load balancer for the public service and least-privilege security groups between tiers.
3. Provide secure access to private resources (no public exposure of databases/internal services).
4. Document and justify the design against security and scalability; commit it.

## Your variation

Add a one-paragraph comparison of this cloud design to your on-prem KFL network (W5) — what's the same, what the cloud changes.

## Workplace note

Designing a secure, scalable cloud network — applying solid fundamentals to cloud building blocks — is exactly the skill modern infrastructure roles need. It shows you can carry networking competence into the environment where most of it now happens.

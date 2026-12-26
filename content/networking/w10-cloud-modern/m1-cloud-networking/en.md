---
id: m1-cloud-networking
lang: en
title: "Cloud networking: VPCs, subnets and security groups"
minutes: 150
outcomes:
  - "Explain cloud network building blocks."
  - "Map on-prem concepts to cloud."
  - "Design a basic cloud network."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Network in the cloud

Most new infrastructure is in the cloud, and cloud networking is where many of these skills now apply. Learn the cloud building blocks — virtual networks (VPCs), subnets, route tables, gateways, security groups — and see how they map to everything you've learned, by designing a basic cloud network.

## Concept

Cloud networking is your fundamentals, renamed and software-defined. A **VPC** (virtual private cloud) is your private network in the cloud; you divide it into **subnets** (public and private, your W2 addressing), control traffic with **route tables** (W5 routing) and **security groups / network ACLs** (W7 firewalls, default-deny), and connect out via **gateways** (internet, NAT — W7). The concepts are identical; the difference is it's all **software-defined** (config/API, not cables) and managed. Because you understand the fundamentals, cloud networking is learning a new interface to familiar ideas — which is exactly how a strong networker adapts to the cloud era.

## Watch it done

Aminata designs a basic cloud network: a VPC with a public subnet (for internet-facing services) and a private subnet (for databases), route tables sending the private subnet out via NAT, and security groups as default-deny firewalls. 'It's everything you already know,' she says. 'VPC is your network, subnets are subnets, security groups are firewalls. Just software-defined.'

## Lab

1. Explain the cloud networking building blocks (VPC, subnets, route tables, gateways, security groups).
2. Map each to the on-prem concept you've already learned.
3. Design a basic cloud network (public/private subnets, routing, security groups).
4. Commit the design and the mapping.

## Your variation

Note one thing cloud networking makes much easier than on-prem, and one new risk it introduces (e.g. a misconfigured security group exposed to the internet).

## Workplace note

Cloud networking is where a huge share of networking work now happens. Being able to map your solid fundamentals onto cloud building blocks makes you immediately useful in modern, cloud-based organisations.

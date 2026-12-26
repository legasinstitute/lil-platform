---
id: m3-cloud-project
lang: en
title: "Project: design a cloud network for KFL"
minutes: 270
outcomes:
  - "Design a cloud network from business requirements, with cost and failure in view."
  - "Express it as code and verify it before deployment."
  - "Connect it safely to the existing offices."
  - "Defend the design in a review."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** The portal moves to the cloud

The board has approved it. Customers will track deliveries in the portal. It must survive the loss of one building. Finance data must stay out of reach of the internet. The offices must reach it privately. The network budget is 150 US dollars a month to begin with.

Bring me a design I can attack.

## Concept

### From business words to numbers

| They said | You need |
|---|---|
| "always available" | an objective, such as 99.9 percent, and what one hour of outage costs |
| "survive the loss of a building" | two zones, and a tested failover |
| "customers in West Africa" | delay from there, and which parts can be cached near them |
| "secure" | which data, which law, who may see it |
| "150 dollars" | a table with each part's price |

### A reference design to question

- Two availability zones. In each: a public subnet (load balancer, way out), an application subnet, a data subnet.
- Only the load balancer has a public address.
- Groups that name each other: internet to `lb`, `lb` to `app`, `app` to `db`.
- Data subnets have no route to the internet.
- Administration through the provider's session service or the VPN, never through a public SSH port.
- Private endpoints for the provider's storage.
- Flow logs on, with a stated retention time.

This is a standard answer, and it may be too expensive for you. A NAT gateway in each zone alone can take a good part of 150 dollars. What could you do instead? One gateway for both zones is cheaper, but if its zone fails the other zone loses its way out. No gateway at all, with private endpoints for what is needed, may be enough. **The point of the project is to make and defend such choices.**

### Connecting the offices

A site-to-site VPN (often IPsec, managed by the provider) with two tunnels is the usual start. Routes are exchanged by BGP, or entered by hand. Remember: no overlap with 10.20.0.0/16; DNS must work in both directions; and the office firewall matrix needs new lines.

### Verify before you build

Your analyser can test the design today, before any money is spent. In the pipeline: format, validate, your lint rules, reachability tests, a cost estimate, then a person's approval.

## Watch it done

Aminata reviews a trainee's design with four questions, always the same:

1. "**Zone A is gone. Walk me through it.**" (The trainee finds that the only NAT gateway was in zone A.)
2. "**The application server is hacked. What can it reach?**" (Everything on 443 outside. "Could you limit that?")
3. "**What does it cost with no customers at all?**" (More than half of the budget.)
4. "**How will you know that it broke?**"

"He passed," she says, "because he wrote the answers down and changed the design. Nobody passes by having no weaknesses."

## Lab

**1. Requirements** with numbers, assumptions and open questions. Include the law: does customer data have to stay in a certain country or region?

**2. Two candidate designs**: one that puts cost first and one that puts resilience first. Compare them on monthly cost (from the provider's public calculator, with date), behaviour when a zone fails, blast radius and effort to run.

**3. Choose**, and write a one-page decision record: context, options, decision, consequences.

**4. Address plan** that fits your week 2 plan and leaves room for a second region.

**5. Code.** Write the network in OpenTofu: VPC, subnets, route tables, gateways, groups, endpoints, flow logs. Use variables for zones and address ranges, and pin the provider version. `tofu validate` and `tofu plan` need no spending if you do not apply. Never put credentials in the repository.

**6. Verify.** Produce a `design.json` for `vpc.py` from your design, with at least fifteen reachability tests, of which half or more must be *blocked*. Run your lint rules. Put all of it in GitHub Actions.

**7. Hybrid connection.** Describe the tunnel, routes in both directions, DNS in both directions, new matrix lines, and what works when the tunnel is down.

**8. Operations.** Six alarms, two dashboards, the cost alarm, and a runbook for "zone A has failed".

**9. Design review.** Present in ten minutes. Two reviewers ask Aminata's four questions and two of their own. Write the review down, change the design, and mark what changed.

## Common mistakes

- Copying a reference architecture without its price.
- "Multi-zone" machines with a single-zone database.
- Forgetting traffic charges between zones.
- Opening the database to the office range "because the VPN is private". The office has infected laptops too.
- Clicking changes in the console after writing the code. The next apply will undo them, or worse.

## Go deeper

**Availability of a chain.** If a request needs the balancer (99.99 percent), an application pair (99.99) and a database (99.95), the most you can promise is the product, about 99.93 percent. That is some 30 minutes a month before your own mistakes. Adding parts in a row lowers it. Adding *independent* parts in parallel raises it.

**Landing zones.** Larger organisations separate accounts for production, test, security and shared services, with a central network between them. The account is the strongest blast-radius border a cloud offers. Even a small company should separate production from everything else from the first day.

**Leaving.** Decide what it would take to move to another provider. Traffic out is charged, managed services differ, addresses change. You need not avoid all of this. You must know it.

**Think it through:** the director asks for a second region "to be safe". What do you answer? (What are you protecting against, how much data may be lost, and how quickly must it return? A second region doubles much of the cost and makes the data problem hard. Tested backups in another region often meet the real need.)

## Check yourself

1. One NAT gateway serves two zones. Its zone fails. What still works?
2. Three parts in a row, each 99.9 percent. What is the total?

**Answers.** 1: incoming service through the balancer in the other zone; outgoing calls from private machines fail. 2: about 99.7 percent.

## Your variation

Design the same network on a second provider and list what does not translate one to one.

## Workplace note

Decision records are the most undervalued habit in our field. In two years nobody will remember why there is only one gateway. The record will, and it will save the next engineer a week.

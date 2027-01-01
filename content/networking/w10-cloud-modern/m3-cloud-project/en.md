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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** The portal moves to the cloud

The board approved it. Customers will track deliveries in the portal. It must survive the loss of one building. Finance data must stay out of reach of the internet. The offices must reach it privately. The network budget is 150 US dollars a month to begin with.

Bring me a design I can attack.

## Before you begin

This is the week-ten capstone. It uses `vpc.py` from m1 to verify the design, your week-2 address plan, and the office firewall matrix from week 7. No cloud account is required — everything is verified as data before a cent is spent.

```console
$ mkdir -p ~/lil/net/w10-project && cd ~/lil/net/w10-project
$ ls vpc.py >/dev/null 2>&1 && echo "vpc.py present" || echo "bring vpc.py from w10-m1"
```

The one idea to hold: **a cloud design is a set of defended trade-offs, verified as data before anything is built.** The reference architecture (two zones, three tiers, private data subnets) is the easy part; the project is making it survive the loss of a building *and* fit 150 dollars — and a NAT gateway per zone alone can eat most of that. So you will write two candidate designs, price them from the provider's calculator, verify both with `vpc.py` before spending anything, and defend your choice against four questions that every good reviewer asks. "Nobody passes by having no weaknesses," Aminata says; you pass by writing the weaknesses down and changing the design.

## Concept

### From business words to numbers

| They said | You need |
|---|---|
| "always available" | an objective (e.g. 99.9%) and the cost of one hour down |
| "survive loss of a building" | two zones, and a *tested* failover |
| "customers in West Africa" | delay from there, and what can be cached near them |
| "secure" | which data, which law, who may see it |
| "150 dollars" | a table pricing each part |

### A reference design to question

- Two availability zones; in each a public subnet (load balancer, egress), an app subnet, a data subnet.
- Only the load balancer has a public address.
- Groups that name each other: internet→`lb`, `lb`→`app`, `app`→`db`.
- Data subnets have no route to the internet.
- Administration via the provider's session service or the VPN, never a public SSH port.
- Private endpoints for the provider's storage; flow logs on, with a stated retention.

This is standard, and may be too expensive: a NAT gateway in each zone can take a large slice of 150 dollars. Alternatives — one shared gateway (cheaper, but its zone failing strands the other), or none, using private endpoints — are exactly the choices the project is about.

### Connecting the offices

A site-to-site VPN (often IPsec, provider-managed) with two tunnels is the usual start; routes exchanged by BGP or entered by hand. No overlap with `10.20.0.0/16`; DNS must work both ways; and the office firewall matrix gains new lines.

### Verify before you build

`vpc.py` can test the design today, before money is spent. In the pipeline: format → validate → your lint rules → reachability tests → cost estimate → a person's approval.

## Watch it done

Aminata reviews a trainee's design with four questions, always the same:

1. "**Zone A is gone. Walk me through it.**" (The only NAT gateway was in zone A.)
2. "**The app server is hacked. What can it reach?**" (Everything on 443 outbound — "could you limit that?")
3. "**What does it cost with no customers at all?**" (More than half the budget.)
4. "**How will you know it broke?**"

"He passed — because he wrote the answers down and changed the design. Nobody passes by having no weaknesses."

## Lab

### Part A. Requirements and two designs

1. **Requirements** with numbers, assumptions and open questions, including the law: must customer data stay in a certain country or region?
2. **Two candidate designs** — one cost-first, one resilience-first. Price each from the provider's public calculator (with the date) in a table:

```text
part                     cost-first   resilience-first
NAT gateway(s)           1 shared     2 (one per zone)
load balancer            1            2
public IPv4 addresses    1            2
cross-zone traffic       low          higher
estimate (USD/month)     ~95          ~170  (over budget!)
```

### Part B. Express and verify as data

3. **Write a `design.json`** for `vpc.py` that captures your chosen design, with at least fifteen reachability tests, half or more of them `blocked`:

```json
{"subnets": {"public-a": {"cidr":"10.30.0.0/24","routes":"public","acl":"open"},
             "data-a":   {"cidr":"10.30.20.0/24","routes":"local","acl":"data"}},
 "tests": [{"from":"41.223.0.9","to":"db1","port":5432,"want":"blocked"}]}
```

```console
$ python3 vpc.py design.json
ok   41.223.0.9   -> db1           5432  blocked: data-a has no path from the internet
```

4. **Write the network as code** (OpenTofu), with variables for zones and address ranges and a pinned provider version. `tofu validate`/`plan` cost nothing if you never `apply`:

```hcl
variable "zones" { type = list(string) }
resource "aws_subnet" "data" {
  for_each = toset(var.zones)
  vpc_id            = aws_vpc.kfl.id
  availability_zone = each.value
  cidr_block        = cidrsubnet(var.vpc_cidr, 4, index(var.zones, each.value) + 2)
}
```

5. **Add a danger check** to the pipeline (from m1's idea):

```python
# lint: a data subnet must never have a default route
for name, s in D["subnets"].items():
    if name.startswith("data") and "0.0.0.0/0" in D["route_tables"][s["routes"]]:
        raise SystemExit(f"FAIL {name} has a default route")
```

Run format, validate, lint, `vpc.py`, and a cost estimate in GitHub Actions. **Try it yourself:** break your design on purpose (give a data subnet a default route) and confirm the pipeline fails *before* any deploy step.

### Part C. Hybrid, operations, review

6. **Hybrid connection.** Describe the tunnel, routes both ways, DNS both ways, the new office-matrix lines, and what works when the tunnel is down.
7. **Operations.** Six alarms, two dashboards, a cost alarm, and a runbook for "zone A has failed".
8. **Design review.** Present in ten minutes; two reviewers ask Aminata's four questions and two of their own; write the review down, change the design, and mark what changed.

## Common mistakes

- Copying a reference architecture without its price.
- "Multi-zone" machines with a single-zone database.
- Forgetting cross-zone traffic charges.
- Opening the database to the office range "because the VPN is private" — offices have infected laptops too.
- Clicking changes in the console after writing the code — the next `apply` undoes them, or worse.

## Go deeper

**Availability of a chain.** If a request needs the balancer (99.99%), an app pair (99.99%) and a database (99.95%), the most you can promise is the product — about 99.93%, some 30 minutes a month before your own mistakes. Parts in series lower it; *independent* parts in parallel raise it.

**Landing zones.** Larger organisations separate accounts for production, test, security and shared services, with a central network between them — the account is the strongest blast-radius border a cloud offers. Even a small company should separate production from everything else from day one.

**Leaving.** Decide what moving to another provider would take — egress is charged, managed services differ, addresses change. You need not avoid all of it; you must know it.

**Think it through:** the director asks for a second *region* "to be safe". Your answer? *(Against what, how much data may be lost, and how fast must it return? A second region roughly doubles cost and makes the data-consistency problem hard; tested backups in another region often meet the real need for far less.)*

## Check yourself

1. One NAT gateway serves two zones; its zone fails. What still works?
2. Three parts in series, each 99.9%. What is the combined availability?
3. Your budget is 150 USD/month and the resilience-first design estimates 170. Name two honest ways to fit the budget and what each gives up.
4. `vpc.py` passes all fifteen tests but you have not run `tofu apply`. Is the design "verified"?
5. Why verify the design as data (vpc.py + lint) rather than build it and test reachability in the cloud?

**Answers.**
1. Incoming service through the load balancer in the *other* zone still works; outbound calls from private machines in the surviving zone fail, because their only NAT gateway was in the dead zone.
2. ≈99.7% (0.999³) — about two hours a month; series multiplies, so each added dependency lowers the ceiling.
3. One shared NAT gateway instead of two (saves cost, but its zone failing strands the other zone's egress); or no NAT gateway with private endpoints for the few services needed (saves cost, but anything needing arbitrary internet egress breaks). Each trades resilience or flexibility for money, and the choice must be recorded.
4. The *reachability and rules* are verified against your model; the real deployment is not (provider quirks, quotas, drift). It is the strongest check you can do before spending, not proof the built system matches.
5. Data verification is free, instant, and catches the dangerous cases (internet→database) for *all* inputs before any resource exists; cloud testing costs money, risks opening a port "to test", and only checks the cases you happened to try.

## Your variation

Design the same network on a second provider and list what does not translate one-to-one (subnet/zone model, security-group semantics, egress pricing, managed-service names) — the real cost of "we could always move".

## Workplace note

Decision records are the most undervalued habit in our field. In two years nobody will remember why there is only one gateway; the record will, and it will save the next engineer a week — and a reviewer who sees "here is the weakness and why we accepted it" trusts the whole design more, not less.

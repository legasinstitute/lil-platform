---
id: m1-dns
lang: en
title: "DNS: how names become addresses"
minutes: 150
outcomes:
  - "Trace a lookup from the root to the answer and name who does what."
  - "Read a DNS answer, including flags, record types and time-to-live."
  - "Tell NXDOMAIN, SERVFAIL, REFUSED and silence apart."
  - "Plan a DNS change so that nobody notices."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** "The site is down" (it is not)

We moved the public site to a new server last night. This morning half of our customers see the new one, some see the old one, and one branch sees nothing at all. The web team says it is DNS. For once they are right.

Learn how the answer travels, who remembers it and for how long. Then write the plan we should have had.

## Concept

### A distributed database run by people who do not know each other

No single server knows all names. The tree starts at the **root** (written as a dot), then the **top-level domains** such as `com` and `sl`, then domains such as `legasinstitute.com`, then names inside them. Each level only knows who is responsible for the next. This handing over is called **delegation**.

### Who does what

- Your program asks the **stub resolver**, a small part of your operating system.
- It asks a **recursive resolver**: your company's, your provider's, or a public one such as 1.1.1.1 or 9.9.9.9. This one does the work.
- The recursive resolver asks the root, then the top-level domain, then the domain's own **authoritative** servers, following each referral.
- It remembers every answer for its **time-to-live**, and gives you the result.

Two kinds of server, two jobs. Authoritative servers *hold* the truth. Recursive ones *fetch and remember* it. One server should not do both for the public.

### Records you will use every week

| Type | Holds | Watch out for |
|---|---|---|
| A, AAAA | IPv4, IPv6 address | clients usually try IPv6 first, so a wrong AAAA breaks some users only |
| CNAME | "this name is another name" | not allowed at the top of a domain, nor beside other records |
| MX | where mail goes, with a priority | must point to a name, never to an address or CNAME |
| NS | which servers are authoritative | listed at the parent and in the domain; they must agree |
| TXT | free text | SPF, DKIM and DMARC for email live here |
| PTR | address to name | needed for mail servers; controlled by the owner of the *address* |
| SOA | details of the zone | holds the time for remembering "no such name" |
| CAA | who may issue certificates | a cheap security gain |

### Four kinds of "no"

| Answer | Meaning | Look at |
|---|---|---|
| NXDOMAIN | the name does not exist | spelling, or the record was never created |
| NOERROR with no records | the name exists, but not this type | asking for AAAA when only A exists |
| SERVFAIL | the resolver tried and failed | authoritative servers down, or DNSSEC broken |
| REFUSED | this server will not answer *you* | wrong server, access rules |
| silence | nothing came back | firewall, wrong address, server down |

### Time-to-live is a promise you made earlier

A TTL of 86,400 lets the whole world keep the old answer for a day after you change it. You cannot recall it. So the plan for any change is: lower the TTL, **wait for the old TTL to pass**, make the change, check, and raise it again. "DNS propagation" is a misleading phrase. Nothing spreads. Old copies expire.

## Watch it done

Aminata asks the question with her own program, 36 bytes sent and 52 received:

```text
$ python3 dnsq.py portal.kfl.example 10.20.1.2
36 bytes asked, 52 received, NOERROR, authoritative=True, truncated=False
portal.kfl.example.               0 A     10.20.2.20

$ python3 dnsq.py nothere.kfl.example 10.20.1.2
37 bytes asked, 37 received, NXDOMAIN, authoritative=False, truncated=False
```

"A question and its answer, one packet each way, no handshake. That is why DNS uses UDP. The answer is 16 bytes longer: a 2-byte pointer to the name, then type, class, TTL and length, and 4 bytes of address."

For the ticket she compares what different resolvers *remember*: the old address with 41,000 seconds left at one provider, the new address at another. "Not broken. Obeying the TTL of one day that we set ourselves." And the branch that sees nothing? Its machines ask for AAAA first and get the *old* IPv6 address, which nobody changed.

## Lab

**1. Follow the delegation** with `dig +trace legasinstitute.com`. For each step write who answered and what they knew. (If your provider intercepts DNS, the trace fails: note it, and try from another network.)

**2. Build a resolver's voice.** This program writes a DNS question byte by byte and reads the answer.

Save this as `dnsq.py`:

```python
# file: dnsq.py
"""Ask a DNS question by hand. Usage: python3 dnsq.py NAME SERVER [A|AAAA|MX|TXT|NS]"""
import random, socket, struct, sys
TYPES = {"A": 1, "NS": 2, "CNAME": 5, "SOA": 6, "MX": 15, "TXT": 16, "AAAA": 28}; NAMES = {v: k for k, v in TYPES.items()}
CODES = {0: "NOERROR", 2: "SERVFAIL", 3: "NXDOMAIN", 5: "REFUSED"}

def question(name, qtype):
    qid = random.randrange(65536)
    head = struct.pack("!6H", qid, 0x0100, 1, 0, 0, 0)          # flags 0x0100: please recurse for me
    labels = b"".join(bytes([len(p)]) + p.encode() for p in name.rstrip(".").split(".")) + b"\0"
    return qid, head + labels + struct.pack("!2H", TYPES[qtype], 1)

def read_name(msg, i):
    out, end = [], None
    while msg[i]:
        if msg[i] >= 0xC0:                                      # a pointer to a name seen earlier
            end = end or i + 2; i = (msg[i] & 0x3F) << 8 | msg[i + 1]; continue
        out.append(msg[i + 1:i + 1 + msg[i]].decode()); i += 1 + msg[i]
    return ".".join(out) + ".", end or i + 1

def ask(name, server, qtype="A"):
    qid, msg = question(name, qtype)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(3); s.sendto(msg, (server, 53)); ans, _ = s.recvfrom(4096)
    rid, flags, qd, an, ns, ar = struct.unpack("!6H", ans[:12]); assert rid == qid, "answer to someone else's question"
    print(f"{len(msg)} bytes asked, {len(ans)} received, {CODES.get(flags & 15, flags & 15)}, authoritative={bool(flags & 0x0400)}, truncated={bool(flags & 0x0200)}")
    _, i = read_name(ans, 12); i += 4
    for _ in range(an):
        owner, i = read_name(ans, i); t, _, ttl, n = struct.unpack("!2HIH", ans[i:i + 10]); i += 10; d = ans[i:i + n]
        text = {1: lambda: ".".join(map(str, d)), 28: lambda: socket.inet_ntop(socket.AF_INET6, d), 16: lambda: d[1:].decode(),
                15: lambda: f"{struct.unpack('!H', d[:2])[0]} {read_name(ans, i + 2)[0]}"}.get(t, lambda: read_name(ans, i)[0])()
        print(f"{owner:28} {ttl:6} {NAMES.get(t, t):5} {text}"); i += n

if __name__ == "__main__": ask(*sys.argv[1:])
```

Test it: `python3 dnsq.py example.com 1.1.1.1 A`, then `MX` and `TXT` for a domain you know. Compare each with `dig`. Then find in the code: where "please recurse for me" is set, how a name is written as lengths and letters, and what the `0xC0` test is for.

**3. Watch a cache count down.** Ask the same public resolver for the same name three times, ten seconds apart. The TTL falls. Ask the authoritative server directly (`dig NS` finds it): the TTL is always full. That difference tells you which kind of server you are talking to.

**4. Collect the four kinds of no.** Produce NXDOMAIN, an empty NOERROR, REFUSED (ask an authoritative server about a domain it does not hold) and silence (ask an address with no server). Record the exact output of each.

**5. Audit a real domain** that you own or that belongs to your school: A, AAAA, MX, NS, TXT and CAA. Is there more than one name server, in different networks? Are there SPF and DMARC records? Write three improvements in order.

**6. Write the migration plan** for the ticket: exact steps with times, starting two days before, including IPv6, mail, checks from several resolvers, and how to go back.

## Common mistakes

- Testing a change only from your own machine, whose cache you have just cleared.
- Forgetting the AAAA record.
- Forgetting the final dot in zone files, which creates `www.kfl.example.kfl.example`.
- Looking a name up *before* creating it. "No such name" is remembered too, for the time in the SOA record.
- Using `ping` to test DNS. Use a tool that shows which server answered and what it said.

## Go deeper

**DNSSEC** signs records so that a resolver can detect forged answers. The signature chain runs from the root through each parent. It protects *truth*, not privacy. Its failure mode is severe: an expired signature makes the whole domain vanish for everyone whose resolver checks, with SERVFAIL. If `dig +cd name` works and `dig name` does not, DNSSEC validation is the cause.

**DNS over HTTPS and over TLS** encrypt the question between you and the resolver. This helps users on hostile networks and removes visibility from company security teams, so an organisation needs a deliberate policy. **Response size** matters as well: answers that do not fit are marked truncated and asked again over TCP. A firewall that allows only UDP 53 therefore breaks *some* names, in a way that is hard to find.

**Think it through:** attackers send small DNS questions with a false source address and the large answers hit the victim. How do you make sure that your server is not used? (Answer recursive questions only for your own networks, limit the rate of identical answers, and ask your provider to block false source addresses.)

## Check yourself

1. You lower a TTL from 86,400 to 300 at noon on Monday. When is it safe to change the address?
2. `dig` says SERVFAIL at your resolver and works at another. Name two causes.
3. Why can you not put a CNAME at `kfl.example` itself?

**Answers.** 1: noon on Tuesday, when every copy with the old TTL has expired. 2: your resolver checks DNSSEC and the domain's signatures are broken; your resolver cannot reach the authoritative servers. 3: a CNAME cannot live beside other records, and the top of a domain must have SOA and NS.

## Your variation

Add support for `+trace` to `dnsq.py`: start at a root server with recursion off, read the referral in the authority section, and follow it. You will have written the heart of a recursive resolver.

## Workplace note

Write the TTL into every change plan. The engineer who lowers it two days early looks boring and never appears in the incident report.

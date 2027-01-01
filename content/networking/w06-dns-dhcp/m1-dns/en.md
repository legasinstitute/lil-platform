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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** "The site is down" (it is not)

We moved the public site to a new server last night. This morning half our customers see the new one, some see the old one, and one branch sees nothing at all. The web team says it is DNS. For once they are right.

Learn how the answer travels, who remembers it and for how long. Then write the migration plan we *should* have had, so this never happens again.

## Before you begin

You need Python 3 and a DNS tool — `dig` (from `dnsutils`/`bind9-dnsutils`). The hands-on service lab uses `dnsmasq`, installed in the next lesson.

```console
$ mkdir -p ~/lil/net/w06-dns && cd ~/lil/net/w06-dns
$ command -v dig python3 >/dev/null && echo "tools present"
tools present
```

The one idea to hold: **DNS does not "propagate" — old answers expire.** Nothing is pushed out when you change a record; every resolver that asked earlier keeps its cached answer until the time-to-live *you set* runs out. The ticket's split-brain ("half see the new site, some the old") is not a bug, it is caches obeying a one-day TTL you chose. So the whole craft of a safe DNS change is timing against that clock: lower the TTL, wait for the old one to drain, change, verify, raise it again. Learn who caches and for how long, and the mystery dissolves.

## Concept

### A distributed database run by people who do not know each other

No single server knows all names. The tree starts at the **root** (written as a bare dot), then the **top-level domains** (`com`, `sl`), then domains (`legasinstitute.com`), then names inside them. Each level knows only who is responsible for the next — this handing-over is **delegation**.

### Who does what

- Your program asks the **stub resolver**, a small part of your operating system.
- It asks a **recursive resolver** — your company's, your provider's, or a public one such as 1.1.1.1 or 9.9.9.9 — which does the real work.
- The recursive resolver asks the root, then the top-level domain, then the domain's **authoritative** servers, following each referral down.
- It caches every answer for its TTL and hands you the result.

Two kinds of server, two jobs: **authoritative** servers *hold* the truth; **recursive** servers *fetch and remember* it. One server should not do both for the public — mixing them is a common, dangerous misconfiguration.

### Records you will use every week

| Type | Holds | Watch out for |
|---|---|---|
| A, AAAA | IPv4, IPv6 address | clients often try IPv6 first, so a wrong AAAA breaks *some* users only |
| CNAME | "this name is another name" | not allowed at a domain's top, nor beside other records |
| MX | where mail goes, with a priority | must point to a name, never an address or CNAME |
| NS | which servers are authoritative | listed at parent *and* in the domain; they must agree |
| TXT | free text | SPF, DKIM, DMARC for email live here |
| PTR | address → name | needed for mail servers; owned by the *address* holder |
| SOA | zone details | holds how long "no such name" is remembered |
| CAA | who may issue TLS certificates | a cheap security win |

### Four (really five) kinds of "no"

| Answer | Meaning | Look at |
|---|---|---|
| NXDOMAIN | the name does not exist | spelling, or the record was never created |
| NOERROR, no records | the name exists, but not this type | asking AAAA when only A exists |
| SERVFAIL | the resolver tried and failed | authoritative servers down, or DNSSEC broken |
| REFUSED | this server will not answer *you* | wrong server, or access rules |
| silence | nothing came back | firewall, wrong address, server down |

### Time-to-live is a promise you made earlier

A TTL of 86,400 lets the whole world keep the old answer for a day after you change it — and you cannot recall it. So the plan for any change is: **lower the TTL, wait for the old TTL to pass, change, verify, raise it again.** "Propagation" is a misleading word; nothing spreads, old copies simply expire on the schedule you set.

## Watch it done

Aminata asks the question with her own program — 36 bytes out, 52 back:

```console
$ python3 dnsq.py portal.kfl.example 10.20.1.2
36 bytes asked, 52 received, NOERROR, authoritative=True, truncated=False
portal.kfl.example.               0 A     10.20.2.20
$ python3 dnsq.py nothere.kfl.example 10.20.1.2
37 bytes asked, 37 received, NXDOMAIN, authoritative=False, truncated=False
```

"A question and its answer, one packet each way, no handshake — that is why DNS uses UDP. The answer is 16 bytes longer: a 2-byte pointer back to the name, then type, class, TTL, length, and four bytes of address." For the ticket she compares what different resolvers *remember* — the old address with 41,000 seconds left at one provider, the new one at another. "Not broken. Obeying the one-day TTL we set ourselves." And the branch that sees nothing? Its machines ask AAAA first and get the *old* IPv6 address nobody thought to change.

## Lab

### Part A. Follow and build

1. **Follow the delegation** with `dig +trace legasinstitute.com`. For each step write who answered and what they knew. (If your provider intercepts DNS the trace fails — note it and try from another network.)
2. Build a resolver's voice. This program writes a DNS question byte by byte and reads the answer, so nothing about the wire format stays mysterious.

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

Test it against a public resolver and compare with `dig`:

```console
$ python3 dnsq.py example.com 1.1.1.1 A
```

Then try `MX` and `TXT` for a domain you know. In the code, find three things: where "please recurse for me" is set (the `0x0100` flag), how a name becomes lengths-and-letters, and what the `0xC0` test does (name compression).

### Part B. Caches, and the four kinds of no

3. **Watch a cache count down.** Ask one public resolver for the same name three times, ten seconds apart — the TTL falls. Ask the authoritative server directly (`dig NS` finds it) — the TTL is always full. That difference tells you which kind of server you are talking to. **Try it yourself:** predict the TTL you will see on the third query if the first showed 280 and they are 10 s apart, then check.
4. **Collect the four kinds of "no".** Produce NXDOMAIN, an empty NOERROR (ask AAAA for a name with only A), REFUSED (ask an authoritative server about a domain it does not hold), and silence (ask an address with no server). Record the exact output of each with `dnsq.py` or `dig`.

### Part C. Audit and plan

5. **Audit a real domain** you own or your school's: A, AAAA, MX, NS, TXT, CAA. Is there more than one name server, in different networks? Are SPF and DMARC present? Write three improvements in priority order.
6. **Write the migration plan** for the ticket: exact steps with times, starting two days before, covering IPv6, mail, checks from several resolvers, and a rollback.

## Common mistakes

- Testing a change only from your own machine, whose cache you just cleared — the rest of the world still holds the old answer.
- Forgetting the AAAA record, so IPv6-first clients silently get the old address.
- Forgetting the trailing dot in zone files, creating `www.kfl.example.kfl.example`.
- Looking a name up *before* creating it — "no such name" is cached too, for the SOA's negative-TTL.
- Using `ping` to test DNS. Use a tool that shows which server answered and what it said.

## Go deeper

**DNSSEC** signs records so a resolver can detect forgeries; the signature chain runs from the root through each parent. It protects *truth*, not privacy, and its failure mode is severe: an expired signature makes the whole domain vanish (SERVFAIL) for everyone whose resolver validates. If `dig +cd name` works and `dig name` does not, DNSSEC validation is the cause.

**DNS over HTTPS/TLS** encrypts the question between you and the resolver — helpful on hostile networks, and a deliberate policy question for companies because it removes visibility from security teams. **Response size** matters too: answers that do not fit are marked truncated and retried over TCP, so a firewall allowing only UDP 53 breaks *some* names in a way that is maddening to find.

**Think it through:** attackers send small DNS questions with a forged source address, and the large answers flood the victim. How do you ensure your server is not used as the weapon? *(Answer recursive queries only for your own networks, rate-limit identical answers, and ask your provider to block spoofed source addresses — the amplifier only works if your server answers strangers.)*

## Check yourself

1. You lower a TTL from 86,400 to 300 at noon Monday. When is it safe to change the address?
2. `dig` says SERVFAIL at your resolver and works at another. Name two causes.
3. Why can you not put a CNAME at `kfl.example` itself?
4. Half your users see the new site and half the old, right after a change. Bug or expected — and what one number governs how long it lasts?
5. A firewall allows UDP port 53 but blocks TCP 53. Which lookups break, and why only some?

**Answers.**
1. Noon Tuesday — once every copy cached under the old 86,400 TTL has expired (a full day after the last time it could have been fetched with the old TTL).
2. Your resolver validates DNSSEC and the domain's signatures are broken; or your resolver cannot reach the authoritative servers (the other resolver may have a cached answer or a different path).
3. A CNAME cannot coexist with other records, and a domain's top must carry SOA and NS records — so a CNAME there is illegal.
4. Expected — caches are obeying the record's TTL. The split lasts until the old TTL drains; lowering the TTL *before* the change shortens it.
5. Large answers (and zone transfers) break: a reply too big for UDP is marked truncated and retried over TCP 53, which the firewall blocks. Small answers fit in UDP and work, which is why the failure looks random.

## Your variation

Add `+trace` to `dnsq.py`: start at a root server with recursion *off*, read the referral in the authority section, and follow it down. You will have written the heart of a recursive resolver — and understood every packet a resolver sends.

## Workplace note

Write the TTL into every change plan. The engineer who lowers it two days early looks boring, is never in the incident report, and is the one asked to run the next migration.

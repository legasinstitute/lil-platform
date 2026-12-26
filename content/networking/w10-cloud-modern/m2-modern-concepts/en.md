---
id: m2-modern-concepts
lang: en
title: "Modern networking: load balancing, SDN and zero trust"
minutes: 180
outcomes:
  - "Build a load balancer with health checks and measure a failure."
  - "Choose between layer 4 and layer 7, and between balancing methods."
  - "Explain software-defined networking, overlays and Kubernetes networking."
  - "Judge zero trust claims critically."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Three servers, one address, no drama

On delivery days the portal needs more than one server. When one fails, nobody should notice. Two vendors are coming next week. One will say "software-defined" and the other "zero trust", many times. I want you to know what the words mean before they arrive.

## Concept

### What a load balancer does

It holds one address, accepts connections and passes each to one of several servers. It checks the servers and stops using a sick one. It gives you capacity, resilience and a way to update servers one at a time during the day.

| | Layer 4 | Layer 7 |
|---|---|---|
| Sees | addresses and ports | the whole request: path, headers, cookies |
| Can | pass anything, very fast | route `/api` elsewhere, retry, end TLS, add protection |
| Cannot | understand the content | handle traffic it cannot decode |

### Choosing a server

- **Round robin**: in turn. Good when requests cost the same.
- **Least connections**: to the least busy. Better when some requests are long.
- **Hash**: the same client or key always goes to the same server. Needed for caches. When a server is added, plain `hash mod n` moves nearly every key. **Consistent hashing** moves only about 1 in *n*.

If a server keeps users' sessions in its own memory, losing it logs them out. Keep state outside, in a shared store, and any server can serve anyone.

### Health checks decide everything

A check that asks "is the port open?" passes while the application returns errors. A check that tests the database fails on *all* servers at once when the database hiccups, and removes the whole site. A good check says: "this server can do *its own* job."

### Software-defined networking

A traditional switch contains both the hands (forwarding, the **data plane**) and the brain (deciding, the **control plane**). SDN takes the brain out and puts it in software that sees the whole network and programs every device. Clouds work this way. So do overlays such as VXLAN with EVPN, and Kubernetes, where each pod gets an address and any pod can reach any other until **network policies** say otherwise. That default surprises many people.

### Zero trust, without the marketing

The idea is sound: *being inside the network proves nothing*. Verify every request by identity, device state and context, give the least access, and assume that a break-in has already happened. It is a design principle with a public definition, NIST SP 800-207. It is not a product, and no box "makes you zero trust". You have already built pieces of it: default deny, access by role, short blast radius and evidence.

## Watch it done

```text
== 30 requests, all servers healthy
 10 web1; 10 web2; 10 web3;

== web2 dies: requests during and after
 15 web1; 15 web3;
 15 web1; 15 web3;
```

"I killed web2 and sent thirty requests at once, before the health check could notice," says Aminata. "Not one error. Why? Because the balancer tried web2, was refused, and tried another: `option redispatch` with `retries 2`. The *check* saves the later requests, the *retry* saves the first ones. You need both. And be careful: a retry is safe for reading a page. For 'pay this invoice' it may pay twice."

## Lab

**1. Install and run:** `sudo apt install haproxy`, then `sudo systemctl disable --now haproxy`, because we start our own copy.

Save this as `lb-lab.sh`:

```bash
# file: lb-lab.sh
# Three web servers behind one address, with health checks. Usage: bash lb-lab.sh up|down
source ./lab.sh
clean; [ "${1:-up}" = down ] && exit 0
switch sw; for h in lb user web1 web2 web3; do node $h; wire $h eth0 sw $h; port sw $h; done
addr lb eth0 10.20.8.2/24; addr user eth0 10.20.8.50/24
for i in 1 2 3; do addr web$i eth0 10.20.8.1$i/24
  run web$i python3 -c "
import http.server as h
class H(h.BaseHTTPRequestHandler):
    def do_GET(s): s.send_response(200); s.send_header('Content-Length','5'); s.end_headers(); s.wfile.write(b'web$i\n')
    def log_message(s,*a): pass
h.ThreadingHTTPServer(('',80),H).serve_forever()" >/dev/null 2>&1 & done
cat > /tmp/kfl-haproxy.cfg <<'C'
global
  maxconn 2000
defaults
  mode http
  timeout connect 1s
  timeout client 5s
  timeout server 5s
  option redispatch
  retries 2
frontend www
  bind 10.20.8.2:80
  default_backend pool
backend pool
  balance roundrobin
  option httpchk GET /healthz
  default-server check inter 500ms fall 2 rise 2
  server web1 10.20.8.11:80
  server web2 10.20.8.12:80
  server web3 10.20.8.13:80
C
run lb haproxy -c -f /tmp/kfl-haproxy.cfg >/dev/null 2>&1; run lb haproxy -D -f /tmp/kfl-haproxy.cfg >/dev/null 2>&1; sleep 2
hits() { for i in $(seq "$1"); do run user curl -s -m 3 http://10.20.8.2/ || echo error; done | sort | uniq -c | tr -s ' ' | tr '\n' ';'; echo; }
say "30 requests, all servers healthy"; hits 30
say "web2 dies: requests during and after"; ip netns pids ${P}web2 | xargs kill; hits 30; sleep 2; hits 30
```

**2. Read the configuration** and explain each line of `defaults` and `backend`.

**3. Measure the failure.** Send requests continuously (ten each second) with a time stamp and result. Kill a server by stopping the process, then in a second run by *dropping* its packets with a firewall rule. Compare errors and the slowest request. Why is silence worse than refusal?

**4. Tune.** Change `inter`, `fall` and `timeout connect`. Make a table of detection time against extra checks sent. State your choice.

**5. A lying health check.** Make one server answer its health check with 200 and every other request with 500. Watch a third of the users suffer while everything is "green". Fix it with a better check, or with `observe layer7`.

**6. Compare methods.** Make one server ten times slower. Compare `roundrobin` with `leastconn` by median and 95th percentile.

**7. Update without interruption.** Take a server out gracefully (state `drain` through HAProxy's admin socket), replace it, and put it back while requests continue. Show zero errors.

**8. The balancer itself.** It is now the single point of failure. Describe two ways to remove that: a pair that shares an address by VRRP (keepalived), and several balancers behind DNS or anycast.

**9. Prepare for the vendors.** Write six questions that separate substance from slogans, for example: "Which decision does your product make for each request, from which data, and what happens when it cannot decide?"

## Common mistakes

- Balancing across servers that all depend on one database and calling it "highly available".
- Losing the client's address. Servers see only the balancer, so logs and limits are useless. Pass it in the `X-Forwarded-For` header, and trust that header only from the balancer.
- Unlimited retries. When everything is slow, retries multiply the load and finish the job. Limit them to a small share of traffic.
- One long time-out everywhere.

## Go deeper

**The power of two choices.** Picking the least busy of *all* servers needs perfect, current information. Picking *two at random* and taking the less busy one needs almost none, and is nearly as good. With one random choice, the fullest of *n* servers gets about `log n / log log n` more than average. With two, only about `log log n`. This surprising result (Azar and others; Mitzenmacher) is used in many real load balancers.

**eBPF** lets safe, checked programs run inside the Linux kernel at the point where packets arrive. It is behind fast load balancers, modern Kubernetes networking and detailed observation without changes to applications. It is a valuable skill to learn next.

**Think it through:** at 80 percent load on three servers, one fails. What happens to the others? (3 x 80 = 240 percent of work for two servers is 120 percent each. They fail as well: a cascade. For one failure to be harmless, normal load must stay below 66 percent, or the system must refuse the extra work cleanly.)

## Check yourself

1. With four servers and tolerance for one failure, what is the highest safe normal load?
2. Why can a health check that queries the database be dangerous?

**Answers.** 1: 75 percent. 2: one database problem marks all servers sick at once and turns slowness into a total outage.

## Your variation

Write a small load balancer of your own in Python for TCP, with round robin and a health check. Compare its throughput with HAProxy and explain the gap.

## Workplace note

In vendor meetings, ask for the failure case. Good engineers on the other side light up. Slogans go quiet.

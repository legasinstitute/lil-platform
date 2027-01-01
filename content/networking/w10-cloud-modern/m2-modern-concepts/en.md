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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Three servers, one address, no drama

On delivery days the portal needs more than one server, and when one fails nobody should notice. Two vendors visit next week — one will say "software-defined" and the other "zero trust" many times. I want you to know what the words mean before they arrive, and to have measured a failover with your own stopwatch.

## Before you begin

You need root, the `lab.sh` library, and HAProxy (`sudo apt install haproxy`, then `sudo systemctl disable --now haproxy` so it does not clash with the lab's own copy).

```console
$ mkdir -p ~/lil/net/w10-cloud && cd ~/lil/net/w10-cloud
$ ls lab.sh >/dev/null 2>&1 && echo "lab.sh present" || echo "copy lab.sh from w04"
$ command -v haproxy curl >/dev/null && echo "tools present" || echo "run: sudo apt install haproxy"
```

The one idea to hold: **a load balancer needs both a health check and a retry, and the health check must test the server's own job.** The check catches a sick server *before* the next request; the retry (`option redispatch`) saves the request already in flight to a server that just died. A check that only asks "is the port open?" passes while the app returns errors; a check that queries the shared database fails on *all* servers at once and takes the whole site down. You will kill a server under load and measure zero errors, then build a "lying" health check and watch a third of users suffer while the dashboard stays green — the difference between availability you can claim and availability you have.

## Concept

### What a load balancer does

It holds one address, accepts connections, and hands each to one of several servers; it checks them and stops using a sick one. That buys capacity, resilience, and the ability to update servers one at a time during the day.

| | Layer 4 | Layer 7 |
|---|---|---|
| Sees | addresses and ports | the whole request: path, headers, cookies |
| Can | pass anything, very fast | route `/api` elsewhere, retry, terminate TLS, add protection |
| Cannot | understand content | handle traffic it cannot decode |

### Choosing a server

| Method | Sends to | Best when |
|---|---|---|
| round robin | each in turn | requests cost about the same |
| least connections | the least busy | some requests are long |
| hash | the same key always to the same server | caches need stickiness |

Plain `hash mod n` moves nearly every key when a server is added; **consistent hashing** moves only about 1 in *n*. And if a server keeps session state in its own memory, losing it logs those users out — keep state in a shared store so any server can serve anyone.

### Health checks decide everything

| Check | Fails to catch / over-reacts |
|---|---|
| "is the port open?" | passes while the app returns 500s |
| "can I reach the database?" | marks *all* servers sick on one DB hiccup → whole site down |
| "can this server do its own job?" | just right |

### Software-defined networking

A traditional switch holds both the hands (forwarding — the **data plane**) and the brain (deciding — the **control plane**). SDN lifts the brain into software that sees the whole network and programs every device. Clouds work this way; so do VXLAN+EVPN overlays and Kubernetes, where every pod gets an address and any pod may reach any other until **network policies** say otherwise — a default that surprises many.

### Zero trust, without the marketing

The idea is sound: *being inside the network proves nothing.* Verify each request by identity, device state and context; grant least access; assume a break-in already happened. It is a design principle with a public definition (NIST SP 800-207), not a product — no box "makes you zero trust". You have already built pieces: default deny, access by role, small blast radius, evidence.

## Watch it done

```text
== 30 requests, all servers healthy
 10 web1; 10 web2; 10 web3;

== web2 dies: requests during and after
 15 web1; 15 web3;
 15 web1; 15 web3;
```

"I killed web2 and fired thirty requests at once, before the health check could notice," says Aminata, "and not one error. The balancer tried web2, was refused, and retried another — `option redispatch` with `retries 2`. The *check* saves the later requests, the *retry* saves the first. You need both. And beware: a retry is safe for reading a page; for 'pay this invoice' it may pay twice."

## Lab

### Part A. Build it

1. Type the lab. Three tiny web servers sit behind one HAProxy address with health checks and retries; it sends 30 requests healthy, kills a server, and sends 30 more.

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

2. **Read the config** and explain each line of `defaults` and `backend`.

### Part B. Measure and mislead

3. **Measure the failure.** Send requests continuously (ten a second) with a timestamp; kill a server by *stopping* the process, then in a second run by *dropping* its packets with a firewall rule. Compare errors and the slowest request, and say why silence is worse than refusal. **Try it yourself:** predict, before the packet-drop run, whether the slowest request gets worse than in the process-kill run, and by roughly how much (hint: `timeout connect`).
4. **A lying health check.** Make one server answer `/healthz` with 200 but every other request with 500; watch a third of users suffer while all is "green"; fix it with a check that exercises the real path, or `observe layer7`.

### Part C. Tune, update, remove the single point

5. **Compare methods.** Make one server ten times slower and compare `roundrobin` with `leastconn` by median and 95th percentile.
6. **Update without interruption.** Drain a server through HAProxy's admin socket, "replace" it, and put it back while requests continue — show zero errors.
7. **The balancer itself** is now the single point of failure; describe two fixes: a VRRP pair sharing an address (keepalived), and several balancers behind DNS or anycast.
8. **Prepare for the vendors.** Write six questions that separate substance from slogans, e.g. "which decision does your product make per request, from which data, and what happens when it cannot decide?"

## Common mistakes

- Balancing across servers that all depend on one database and calling it "highly available".
- Losing the client's address — servers then see only the balancer; pass it in `X-Forwarded-For` and trust that header only from the balancer.
- Unlimited retries — when everything is slow, retries multiply load and finish the job; cap them.
- One long timeout everywhere.

## Go deeper

**The power of two choices.** Picking the least-busy of *all* servers needs perfect current information; picking *two at random* and taking the less busy needs almost none and is nearly as good. With one random choice the fullest of *n* servers runs about `log n / log log n` above average; with two, only about `log log n`. This result (Azar; Mitzenmacher) is used in many real balancers.

**eBPF** runs safe, verified programs inside the kernel where packets arrive — behind fast load balancers, modern Kubernetes networking, and deep observation without touching applications. A valuable next skill.

**Think it through:** at 80% load on three servers, one fails. What happens? *(3×80% = 240% of work for two servers = 120% each — they fail too: a cascade. For one failure to be harmless, normal load must stay below ~66%, or the system must shed the extra work cleanly.)*

## Check yourself

1. With four servers and tolerance for one failure, what is the highest safe normal load?
2. Why can a health check that queries the database be dangerous?
3. Thirty requests hit the pool the instant web2 dies and none error. Which two settings made that possible, and what does each cover?
4. A layer-7 balancer must add protections and route by URL path, but the traffic is end-to-end encrypted to the servers. What must it do first, and what is the cost?
5. A retry is enabled and a user reports being charged twice. What went wrong, and for which requests is a retry unsafe?

**Answers.**
1. 75% — losing one of four leaves three to carry the load, and 4×75% = 300% = 100% each on the survivors.
2. One database hiccup fails the check on *every* server at once, so the balancer removes them all and a brief slowness becomes a total outage. Check each server's own job, not a shared dependency.
3. `option redispatch` with `retries 2` (retry a failed connection on another server — saves requests already in flight) and the health check `inter/fall` (removes the dead server before *future* requests). The retry covers the in-flight ones, the check the later ones.
4. Terminate TLS at the balancer (decrypt, inspect/route, re-encrypt to the server). The cost is that the balancer now holds the keys and sees the plaintext — a bigger trusted component and a richer target.
5. A non-idempotent request (a payment) was retried after the first attempt had actually succeeded but its reply was lost. Retries are safe for idempotent reads (GET), unsafe for actions that change state unless they carry an idempotency key.

## Your variation

Write a small TCP load balancer in Python with round robin and a health check, then compare its throughput with HAProxy and explain the gap (connection handling, buffering, kernel vs user space).

## Workplace note

In vendor meetings, ask for the failure case — "what happens when it cannot decide?" Good engineers on the other side light up; slogans go quiet. That one question is worth more than a feature list.

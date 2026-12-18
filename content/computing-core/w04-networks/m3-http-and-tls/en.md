---
id: m3-http-and-tls
lang: en
title: "HTTP and TLS"
minutes: 150
outcomes:
  - "Read HTTP requests and responses: methods, status codes, headers."
  - "Explain how TLS protects a connection and what a certificate proves."
  - "Inspect requests and certificates with curl and a browser, and read a Wireshark capture."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Courier API errors and a certificate warning

Two things today. The courier integration is getting errors back from the courier's API and I need to know which ones. And a customer says our customer portal shows "Your connection is not private". Learn how web traffic works, then investigate both.

## Concept

**HTTP** is how browsers and apps talk to web servers. A **request** has a method, a path, headers and sometimes a body; the **response** has a status code, headers and a body.

```
GET /api/shipments/KFL-1042 HTTP/1.1
Host: api.courier.example
Authorization: Bearer <token>
Accept: application/json

HTTP/1.1 200 OK
Content-Type: application/json
{"id":"KFL-1042","status":"in_transit"}
```

**Methods:** GET (read), POST (create), PUT/PATCH (update), DELETE.
**Status codes:** 2xx success (200 OK, 201 Created); 3xx redirect (301, 302); 4xx client error (400 bad request, 401 not authenticated, 403 forbidden, 404 not found, 429 too many requests); 5xx server error (500, 502 bad gateway, 503 unavailable, 504 timeout).

**TLS** (the S in HTTPS) protects the connection:

- **Encryption**: nobody on the path can read or change the traffic.
- **Authentication**: the server presents a **certificate** for its name, signed by a **certificate authority** your device trusts. Your browser checks the name matches, the date is valid, and the chain leads to a trusted root.

Common certificate warnings: **expired** certificate, **name mismatch** (certificate for `www.kfl.example` used on `portal.kfl.example`), **self-signed** or untrusted chain, or the device's clock is wrong. Free automated certificates (Let's Encrypt) expire every 90 days, so renewal must be automatic.

**Tools**

```bash
curl -I https://www.kfl.example                 # headers only
curl -v https://api.courier.example/health      # full exchange including TLS handshake details
curl -s https://api.example/x | python3 -m json.tool
openssl s_client -connect portal.kfl.example:443 -servername portal.kfl.example </dev/null | openssl x509 -noout -subject -dates -issuer
```

**Wireshark** captures packets on the network. With TLS you see the handshake (including the server name, SNI) but not the encrypted content.

**Visual:** the step-through "A packet from Freetown to Rotterdam" follows a tracking request from a KFL laptop through DNS, TCP and TLS handshakes, across routers and undersea cables, to a courier server in the Netherlands and back.

## Watch it done

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://api.courier.example/v2/shipments   # 401
curl -s -H "Authorization: Bearer $COURIER_TOKEN" -o /dev/null -w "%{http_code}\n" https://api.courier.example/v2/shipments   # 429
```

401 without a token, 429 with: the integration is sending too many requests. The courier's documentation allows 60 per minute; the logs show bursts of 300. Then:

```bash
echo | openssl s_client -connect portal.kfl.example:443 -servername portal.kfl.example 2>/dev/null | openssl x509 -noout -dates -subject
```

`notAfter` is yesterday: the certificate expired because automatic renewal failed after a server change. He renews it and adds a monitoring check that warns 14 days before expiry.

## Lab

1. Use `curl -I` and `curl -v` on three public HTTPS sites; record status codes, three headers and the TLS version in `CC/W04/http-notes.md`.
2. Check the certificate of two sites with your browser (padlock > certificate) and with `openssl s_client`: subject, issuer, expiry.
3. Open `CC/W04/kfl-visit.pcapng` (Lab Kit; a synthetic capture of a laptop visiting the KFL website) in Wireshark. Find: the DNS query and answer, the TCP handshake, the TLS Client Hello and its server name, and the first HTTP request that was sent unencrypted to port 80 and redirected. Record frame numbers in `CC/W04/pcap-notes.md`, one finding per line.
4. Match the 12 API responses in `CC/W04/api-responses.txt` to their meaning and the right action.
5. Run `lil-check cc-w04-m3`.

## Your variation

A colleague says "the site has a padlock, so it is safe to enter my password". Explain in two sentences what the padlock proves and what it does not.

## Check

Answer the questions in this Mission's check.

## Workplace note

Expired certificates cause real outages at large companies every year; certificate monitoring and automated renewal are standard. API integrations must handle 4xx and 5xx responses, respect rate limits (429) and retry carefully. Never put API tokens in scripts or tickets: use environment variables or a secrets store, as in the example.

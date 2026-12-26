---
id: m1-web-server
lang: en
title: "Run a web server"
minutes: 150
outcomes:
  - "Install and configure a web server."
  - "Serve a site and reverse-proxy an app."
  - "Secure it with TLS."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Serve something real

Serve real traffic: install and configure a web server (nginx), serve a site, reverse-proxy an application, and secure it with TLS — the single most common thing a Linux server does.

## Concept

A **web server** (nginx is the common choice) serves static files and, crucially, acts as a **reverse proxy** in front of applications — handling connections, TLS, and routing to the app behind it. You configure a **server block** (what to serve, on which name/port), proxy to a backend app, and add **TLS** (HTTPS) so traffic is encrypted (Let's Encrypt makes certificates free and automatable). This is the bread-and-butter of Linux servers: almost every web application sits behind a web server/reverse proxy doing exactly this. Getting it right — serving, proxying, TLS — is a core, constantly-used admin skill.

## Watch it done

Sorie configures nginx: a server block serving the KFL app by reverse-proxying to it, with TLS so it's HTTPS. He loads it in a browser — served, proxied, encrypted. 'Almost every web app on Linux sits behind nginx doing this,' he says. 'Serve, proxy, TLS. Learn it once and you'll use it forever.'

## Lab

1. Install and configure nginx; serve a site (a server block).
2. Reverse-proxy an application behind it.
3. Secure it with TLS (HTTPS).
4. Commit the config and verify serving, proxying and TLS all work.

## Your variation

Add a redirect from HTTP to HTTPS and explain why you never want to serve the app over plain HTTP.

## Workplace note

Running a web server as a reverse proxy with TLS is one of the most common and useful things a Linux admin does — nearly every web application depends on it. It's a core, directly employable skill.

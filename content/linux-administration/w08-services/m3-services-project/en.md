---
id: m3-services-project
lang: en
title: "Project: deploy KFL's application stack on a server"
minutes: 180
outcomes:
  - "Deploy a full app stack on one server."
  - "Secure, serve and log it properly."
  - "Document operations."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Deploy a real stack end to end

Deploy KFL's full application stack on a server as a real admin would: the app running as a supervised service, behind nginx with TLS, with its database secured, logs managed, and the whole thing documented so the team can operate it. A real server running a real stack.

## Concept

This integrates the course so far into a running production-style stack on one server: the **application** as a hardened systemd service (W3), **nginx** reverse-proxying it with **TLS** (W8.1), the **database** secured (W8.2), **users/permissions** least-privilege (W2), **logs** rotated (W8.2), **storage** sensibly laid out (W5), and **access** locked down (W6). You verify the whole stack works end to end (a request reaches the app over HTTPS and the app reaches the database), and you document operations (how to deploy, restart, check health, read logs). This is what 'running a real service on a Linux server' actually means.

## Watch it done

Sorie deploys the KFL stack: app as a systemd service, nginx+TLS in front, PostgreSQL secured behind, logs rotated, access locked down. A browser request flows over HTTPS to the app to the database and back. He writes the ops doc. 'Every piece from the course, running together as a real server,' he says. 'This is the job.'

## Lab

1. Deploy KFL's app stack on a server: app as a supervised service, nginx+TLS front, secured database, managed logs, least-privilege access.
2. Verify the whole stack end to end (HTTPS request -> app -> database -> response).
3. Document operations (deploy, restart, health check, read logs).
4. Commit the configs and operations doc.

## Your variation

Add a 'health check' command that confirms every layer is up (service, nginx, database, TLS) in one run — the admin's first move each morning.

## Workplace note

Deploying and running a full application stack securely on a Linux server — app, web server, TLS, database, logs, access — is the core competency of a Linux administrator. Doing it to a documented, operable standard is exactly what the role is.

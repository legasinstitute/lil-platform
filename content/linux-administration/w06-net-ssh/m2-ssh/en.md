---
id: m2-ssh
lang: en
title: "SSH: secure remote administration"
minutes: 150
outcomes:
  - "Use SSH keys securely."
  - "Harden the SSH server."
  - "Administer remotely and safely."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Administer servers securely over SSH

SSH is how you administer servers, and a prime target for attackers. Learn to use SSH properly — key-based authentication (not passwords), a hardened server config, and safe remote administration — so remote access is both convenient and secure.

## Concept

**SSH** gives you a secure encrypted shell on a remote server. The right way: **key-based authentication** (a key pair — you never send a password; the private key stays on your machine, protected), and a **hardened sshd config** (disable password auth and root login, so brute-force attacks can't work; key-only is dramatically more secure). You also use SSH well: config files for hosts, agent forwarding carefully, and understanding that an exposed, password-authenticated SSH is one of the most attacked things on the internet. Securing SSH correctly is one of the highest-value hardening steps on any server.

## Watch it done

Sorie sets up key-based SSH, then hardens sshd: password authentication off, root login off. He shows the server's auth log full of blocked brute-force attempts that now simply can't succeed. 'SSH is the front door and attackers hammer it constantly,' he says. 'Keys only, no root, no passwords — and the brute-forcing is just noise.'

## Lab

1. Set up SSH key-based authentication to a server (generate keypair, install public key).
2. Harden sshd: disable password authentication and root login.
3. Confirm key-only access works and password/root login is refused.
4. Commit the hardened config and a note on why each setting matters.

## Your variation

Look at the server's auth log for failed login attempts and explain why disabling password auth neutralises them.

## Workplace note

Securing SSH — keys only, no root, no passwords — is one of the single highest-value security actions on any server, because SSH is a constant attack target. It's essential, daily, and often the first thing a security audit checks.

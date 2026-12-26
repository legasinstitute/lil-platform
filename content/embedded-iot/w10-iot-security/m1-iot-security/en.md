---
id: m1-iot-security
lang: en
title: "Why IoT security is hard, and the essentials"
minutes: 150
outcomes:
  - "Explain IoT-specific security challenges."
  - "Apply essential IoT device security."
  - "Secure device credentials and communication."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Secure the devices everyone forgets to secure

IoT devices are notoriously insecure — and because they're physical, connected and numerous, insecure devices cause real harm. Learn why IoT security is uniquely hard, and the essentials: securing credentials, communication and the device itself, so your devices aren't the weak link.

## Concept

IoT security is **uniquely hard**: devices are **constrained** (limited power for strong crypto), **physical** (an attacker may have the device in hand), **numerous and long-lived** (deployed in huge numbers, rarely updated), and often built with security as an afterthought — which is why insecure IoT devices are a massive real-world problem (botnets of hijacked devices, spying, physical harm). The essentials every IoT device needs: **secure credentials** (no default/hardcoded passwords — a top cause of mass compromise; unique, changeable credentials, not in the code — W7), **secure communication** (encrypt data in transit — TLS/secure MQTT — so it can't be read or tampered with), **authentication** (the device proves who it is to the backend, and vice versa, so rogue devices/servers can't join), and **not trusting the network**. You apply these essentials to a device — securing its credentials and communication — so it's not the weak link that insecure IoT so often is.

## Watch it done

Alusine is blunt about the record: 'IoT devices are infamous for being insecure — default passwords, unencrypted data, never updated. They get hijacked into botnets by the million.' He secures his device: no hardcoded or default credentials, encrypted communication to the backend, and device authentication. 'Constrained, physical, numerous — IoT security is hard. But the essentials — real credentials, encrypted comms, authentication — stop your device being the weak link.'

## Lab

1. Explain why IoT security is uniquely hard (constrained, physical, numerous, long-lived, afterthought).
2. Secure a device's credentials (no default/hardcoded; unique, changeable, out of code).
3. Secure its communication (encryption in transit; device/backend authentication).
4. Commit the secured device and a note on IoT security essentials.

## Your variation

Explain why default/hardcoded passwords are such a catastrophic IoT problem, with what they enable at scale.

## Workplace note

IoT security — securing credentials, communication and authentication despite the unique challenges — is essential because insecure devices cause real, large-scale harm. Applying the essentials so a device isn't the weak link is a crucial, often-neglected skill.

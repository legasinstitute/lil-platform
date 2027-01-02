---
id: m2-supply-chain
lang: en
title: "Supply-chain security and SBOM"
minutes: 120
outcomes:
  - "Explain supply-chain risk."
  - "Produce and use an SBOM."
  - "Apply supply-chain defences."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Secure the whole supply chain

Last lesson you hunted *known-vulnerable* dependencies. But a dependency can harm you even when no advisory exists for it — if the package itself is malicious, if an attacker slips code into it, or if our build pulls the wrong thing. That is the broader problem of **software supply-chain security**: everything between a package's author and the code running in our production, and all the places an attacker can interpose.

Your job here is to understand those risks, to produce and use a **Software Bill of Materials** (SBOM) — a complete, machine-readable inventory of what is actually in our app — and to apply the key defences: pinning with integrity hashes, verifying what we install, using trusted sources, and minimising what we pull in. By the end you will generate a real SBOM for a practice app and apply the defences.

This lesson builds directly on the last one. Where W7.1 asked "is any version I use known-vulnerable?", this lesson asks the harder questions underneath it: "do I even know everything I ship, and can I trust that what installs is what I intended?" The two together — patch the known flaws, and secure the chain that delivers everything — are what "dependency security" actually means in practice.

## Before you begin

You need the tools from W7.1, in particular `cyclonedx-py`, plus `pip`. Confirm:

```bash
cyclonedx-py --version
pip --version
```

You should have a pinned `requirements.txt` to work from. You do not need a registry account or any paid service; everything here uses standard, free tooling and runs locally. Keep last lesson's scratch folder — you will turn its requirements into an SBOM and then into a hash-pinned, verifiable install.

## Concept

Supply-chain security asks a bigger question than "are my versions patched?" It asks: **is the code I am about to run actually the code I think it is, from who I think it is, unchanged?** Attacks on the chain do not need a CVE in a legitimate library; they poison the chain itself.

The main threats:

- **Compromised or malicious packages.** An attacker publishes a package that contains malware, or takes over a real maintainer's account and pushes a bad release of a trusted library.
- **Typosquatting.** A package named almost like a popular one (`python-dateutil` vs a look-alike) that you install by a typo, and which runs attacker code on install.
- **Dependency confusion.** An attacker publishes a public package with the same name as one of your *internal* packages and a higher version, and your installer grabs the public (malicious) one.
- **Build / CI tampering.** The source is fine, but the build pipeline is compromised and injects code between source and artifact — the attack that hit several high-profile vendors.

The defences form a chain of their own, and the first of them is *knowing what you have*. You cannot defend an inventory you do not possess.

These are not hypothetical risks. The pattern has played out repeatedly in recent years: a build pipeline for a widely-trusted product was compromised so that its *signed, official* updates carried attacker code to thousands of downstream organisations; a tiny, ubiquitous open-source library was sabotaged by someone who gained the maintainer's trust, shipping malware inside a routine release that flowed into countless apps; coordinated typosquatting campaigns have planted hundreds of look-alike packages on public registries, waiting for a developer's typo. In every case the *application code* was fine and the *direct dependency list* looked reasonable — the compromise rode in through the chain. That is the mental shift this lesson asks for: stop picturing "a bug in a library" and start picturing "an adversary anywhere between the author and my running process," because that is the threat model supply-chain security actually defends against.

**SBOM — Software Bill of Materials.** An SBOM is a complete, machine-readable list of every component in your software, with versions (and ideally hashes and licences). The name is borrowed deliberately from manufacturing, where a bill of materials lists every physical part in a product so a recall can find exactly which units contain a faulty component. Software's version is the same idea: when a component is found to be dangerous, the SBOM tells you instantly which of your products contain it and which version. The two standard formats are **CycloneDX** and **SPDX**. An SBOM is the backbone of supply-chain security: when a new vulnerability or a malicious-package advisory drops, the first question is "are we affected?", and an SBOM answers it in seconds instead of days of frantic grepping through build logs. It is also increasingly required by customers and, in some sectors, by regulation — so producing one is fast becoming table stakes for selling software at all.

| Defence                         | Stops / limits                        | How                                       |
|---------------------------------|---------------------------------------|-------------------------------------------|
| Produce an SBOM                 | "Are we affected?" uncertainty        | CycloneDX/SPDX inventory of all components|
| Pin exact versions              | Surprise/unreviewed upgrades          | `pkg==1.2.3`, not `pkg>=1`                |
| Pin with integrity hashes       | Tampered/swapped artifacts            | `--hash=sha256:…` + `--require-hashes`    |
| Use trusted registries          | Typosquats, rogue mirrors             | Official index; verify package names      |
| Namespace/internal-first        | Dependency confusion                  | Private index priority; scoped names      |
| Minimise dependencies           | Whole categories of the above         | Fewer packages = smaller attack surface   |
| Verify provenance / signatures  | Compromised releases, build tampering | Signed releases, provenance attestation   |

| SBOM format                     | Maintained by    | Notes                                     |
|---------------------------------|------------------|-------------------------------------------|
| CycloneDX                       | OWASP            | Security-focused; easy tooling            |
| SPDX                            | Linux Foundation | Licence- and compliance-focused; ISO std  |

## Watch it done

Hawa starts where defence starts — with an inventory. She generates a CycloneDX SBOM from the app's pinned requirements:

```bash
cyclonedx-py requirements requirements.txt > sbom.json
```

```python
import json
d = json.load(open("sbom.json"))
print("format:", d["bomFormat"], d["specVersion"])
print("components:", [c["name"] + "@" + c["version"] for c in d["components"]])
```

```text
format: CycloneDX 1.6
components: ['jinja2@3.1.6', 'markupsafe@3.0.2']
```

"Now I have a machine-readable list of exactly what is in the app," she says. "When the next advisory lands, I grep this file instead of guessing. This is the artifact customers and auditors ask for, and it is the input to automated monitoring."

Next she hardens *how* the app installs, so that what arrives is provably what she expects. She pins with integrity hashes and tells pip to refuse anything that does not match:

```text
# requirements.txt with an integrity hash (truncated)
jinja2==3.1.6 --hash=sha256:0137fb05990d35f1275a587e...
```

```bash
# pip refuses to install anything whose hash does not match
pip install --require-hashes -r requirements.txt
```

"With `--require-hashes`, if a package on the index has been swapped or tampered with, the hash will not match and the install fails. The hash nails down not just the version but the exact bytes. This is the single strongest defence against a tampered artifact." She shows the failure so the class sees what protection looks like when it fires:

```bash
# a requirements file whose hash does not match the real package
pip install --require-hashes -r tampered.txt
```

```text
ERROR: THESE PACKAGES DO NOT MATCH THE HASHES FROM THE REQUIREMENTS FILE.
If you have updated the package versions, please update the hashes.
Otherwise, examine the package contents carefully; someone may have tampered with them.
```

"That error is the whole point — pip refused to install bytes that did not match what I pinned. A swapped artifact stops here instead of running in production." She also shows the typosquat and confusion traps in plain terms:

```text
# Typosquat: one of these is real, one could be an attacker's look-alike.
pip install python-dateutil      # the real one
pip install python-dateutils     # a look-alike name — check before you type

# Dependency confusion: a public package named like your internal one,
# with a higher version, can be grabbed instead of yours. Pin the source.
```

"Most supply-chain compromises begin with installing the wrong thing from the wrong place," she says. "Verify the package name against the official source, and configure your installer so internal names resolve to your private index first." Finally she states the cheapest defence of all:

```text
# The dependency you don't add is the supply-chain risk you don't have.
# Before adding a package, ask: do we need it, or is it a few lines we can own?
```

"Inventory everything with an SBOM, pin and hash so the exact bytes are verified, install only from trusted sources with names checked, and keep the dependency list as small as the app allows. That is supply-chain defence."

## Lab

You will produce an SBOM and harden the practice app's supply chain.

1. **Generate an SBOM.** Produce a CycloneDX SBOM from the app's pinned dependencies (`cyclonedx-py requirements requirements.txt`). Confirm it lists every component with a version. Commit it as `sbom.json`.
2. **Pin with hashes.** Add integrity hashes to the requirements and verify a clean install with `pip install --require-hashes`. Show the install succeeding, and (optionally) failing when a hash is wrong.
3. **Check sources and names.** Confirm every direct dependency name matches the real package on the official index (guard against typosquats), and note how the app would defend against dependency confusion (private-index priority / scoped names).
4. **Minimise.** Identify at least one dependency the app could drop or replace with a few lines of owned code, and explain the supply-chain benefit of removing it.
5. **Document and commit.** Write a short supply-chain note: the SBOM, the hashing, the source/name checks, and the minimisation. In your note, explain in your own words why an SBOM is the backbone of supply-chain security.

**Try it yourself:** generate the SBOM for your scratch `requirements.txt`, open the JSON, and find the `components` array. Seeing your dependencies as a concrete, machine-readable list is the moment supply-chain security stops being abstract.

## Common mistakes

- **No inventory.** Without an SBOM, "are we affected by X?" takes days and guesswork. Generate one and keep it current.
- **Pinning versions but not hashes.** A pinned version still trusts whatever bytes the index serves under that version. Hashes nail the bytes.
- **Installing by memory.** A single typo in a package name can install an attacker's look-alike. Verify names against the official source.
- **Ignoring dependency confusion.** Public-by-default resolution can grab a malicious public package over your internal one. Configure source priority.
- **Hoarding dependencies.** Every package added is attack surface added. The smallest dependency list you can ship is the safest.
- **Treating the SBOM as a one-off.** It must be regenerated as dependencies change, or it lies about what you ship.

## Go deeper

**Provenance and signing** close the last gap: even a correctly-named, hash-pinned package could have been built from compromised infrastructure. Efforts like **Sigstore** (signing releases) and **SLSA** (provenance attestations describing how an artifact was built) let you verify not just *what* a package is but *where it came from and how it was made*. Adoption is growing across major registries; expect verifying provenance to become as routine as checking a hash.

The high-profile supply-chain incidents of recent years — a poisoned build pipeline shipping malware inside a trusted product's updates, a widely-used small library sabotaged by its own maintainer, coordinated typosquat campaigns on public registries — all share a shape: the *source* looked fine, but the *chain* was compromised. That is exactly why defences focus on the chain (inventory, integrity, provenance, minimisation) rather than only on the code's own bugs.

An SBOM is most powerful when it is automated and consumed, not filed away. Generated on every build, stored with the artifact, and fed into a monitor that alerts when a new advisory touches a listed component, it becomes a live early-warning system. On its own, a stale SBOM in a drawer helps no one — the value is in keeping it current and wiring it to action. Querying one is trivial once you have it, which is exactly why it answers "are we affected?" so fast:

```python
import json
bom = json.load(open("sbom.json"))
print("component count:", len(bom["components"]))
hit = [c["name"] for c in bom["components"] if c["name"].lower() == "jinja2"]
print("uses jinja2?", bool(hit))
```

```text
component count: 3
uses jinja2? True
```

**Defending against dependency confusion** is a configuration, not a hope. You tell the installer to resolve internal names from your private index first and never to silently fall back to the public one for a name it should own:

```ini
# pip.conf — internal names resolve from the private index, not the public one
[global]
index-url = https://pypi.internal.example/simple
extra-index-url = https://pypi.org/simple
```

The public registry is still available for genuinely public packages, but an attacker's public look-alike of your internal `acme-auth` cannot outrank the real one. The same idea appears as scoped names (`@acme/auth`) in the Node ecosystem.

The two SBOM standards overlap in purpose and differ in emphasis: **CycloneDX** (OWASP) is security-first and has the lightest tooling for vulnerability workflows, while **SPDX** (Linux Foundation, an ISO standard) leans toward licence and compliance needs. Either satisfies "we can produce an SBOM"; pick the one your consumers ask for, and know that tools can convert between them. In practice many teams generate CycloneDX for their own security tooling and export SPDX when a customer or compliance process demands it, treating the format as an output detail rather than a decision to agonise over. What matters is that the inventory exists, is accurate, and regenerates automatically; the serialisation format is the easy part.

A final principle ties the defences together: **the cheapest, most reliable supply-chain defence is a dependency you never added.** Every package you pull in brings its own maintainers, its own release process, its own transitive tree, and its own attack surface — and you inherit all of it. Before adding a library, it is worth asking whether you need the whole thing or only a few lines you could write and own yourself; whether the package is actively maintained by people with a track record; and whether its own dependency tree is modest or sprawling. None of this means reinventing wheels that deserve to be dependencies — a crypto library or a web framework is exactly the kind of thing you should *not* write yourself. It means being deliberate, because each dependency is a standing trust relationship with strangers, renewed on every install, and the ones you decline are the supply-chain incidents you will never have to respond to.

## Check yourself

1. What is an SBOM and why does it matter? **Answer:** A machine-readable inventory of every component in your software (CycloneDX/SPDX); it lets you answer "are we affected by this advisory?" instantly and is the backbone of supply-chain security.
2. You pin exact versions. Why also add hashes? **Answer:** A version still trusts whatever bytes the index serves; a hash verifies the exact bytes, defeating a tampered or swapped artifact.
3. What is dependency confusion? **Answer:** An attacker publishes a public package named like your internal one with a higher version, and the installer grabs the malicious public package unless source priority is configured.
4. Why does minimising dependencies improve supply-chain security? **Answer:** Every package is attack surface; fewer dependencies mean fewer chances for a malicious, typosquatted, or compromised component.
5. Name one defence against installing a typosquatted package. **Answer:** Verify the package name against the official registry before installing (and use hashes/trusted sources) rather than typing from memory.

## Your variation

Pick one supply-chain threat from the Concept (compromised package, typosquat, dependency confusion, or build tampering) and write a short paragraph describing how it could reach the practice app and which defence from the table best blocks it. Commit it with your SBOM.

## Workplace note

Supply-chain security has moved from a niche concern to a board-level and regulatory one, precisely because some of the most damaging incidents on record came not from bugs in a company's own code but from the chain that delivered its dependencies. Governments now publish supply-chain guidance, major customers send supply-chain questionnaires before they will buy, and "can you produce an SBOM?" increasingly appears in procurement contracts. An engineer who treats the supply chain as part of the product — inventoried, verified, and minimised — rather than as someone else's problem is meeting a bar that the whole industry has, in the space of a few years, decided is mandatory. An engineer who can generate and maintain an SBOM, pin and hash dependencies for verifiable installs, reason about typosquatting and dependency confusion, and argue for a smaller dependency footprint is practising the discipline that those incidents made mandatory. The SBOM you produce here is the exact artifact customers, auditors, and incident responders will ask you for, and knowing how to generate and defend it is now a baseline professional skill rather than a specialist one.

---
id: m1-build-a-release
lang: en
title: "Build a signed release"
minutes: 180
outcomes:
  - "Configure an app id, name, icon and version."
  - "Build a signed release artifact."
  - "Keep signing keys and secrets safe."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Turn the project into an installable app

So far you have run debug builds. Produce a proper **signed release** of the driver app: a real application id, name, icon and version, built and signed so it can be installed and (later) published. Keep the signing key secret — losing it or leaking it is a serious problem.

## Concept

A release build is configured and signed:

- **Identity**: set the `applicationId` (e.g. `com.kfl.driver`), the app name, and an **icon** (`flutter_launcher_icons`). Set the **version** (`version: 1.0.0+1` in `pubspec.yaml` — name + build number).
- **Signing**: Android release builds are signed with a **keystore**. Generate one (`keytool`), reference it from `key.properties`, and configure `build.gradle` to use it. **Never commit the keystore or `key.properties`** — add them to `.gitignore`; document their location (CI secrets / a secure vault) as `CHANGE_ME`. Losing the key means you can never update the app under the same listing; leaking it lets others ship fake updates.
- **Build**: `flutter build appbundle --release` (for the Play Store) or `flutter build apk --release` (direct install). Install the release on a device and sanity-check it.

## Watch it done

Zainab sets the application id, name, version and a launcher icon. She generates a keystore (stored outside the repo), wires `key.properties` (git-ignored) and `build.gradle`, and builds a signed app bundle and a split APK. She installs the APK on a phone — it runs as a real, signed app. The keystore and properties never touch Git; `.gitignore` and a `key.properties.example` of `CHANGE_ME` document them.

## Lab

1. Set a real `applicationId`, app name, launcher icon, and a version in `pubspec.yaml`.
2. Generate a keystore (store it securely, outside the repo). Wire release signing via a git-ignored `key.properties` and `build.gradle`; commit a `key.properties.example` with placeholders.
3. Build a signed `--release` APK (and/or app bundle). Install and run it on a device.
4. Confirm the keystore and `key.properties` are git-ignored. Commit (config only, no secrets).

## Your variation

Add a simple build flavor or a `--dart-define` for the API base URL so debug builds point at a test server and release builds at production, without hard-coding either.

## Workplace note

Signing and release configuration is where secrets most often leak and where an un-updatable app is created by losing a key. A developer who configures a clean signed release and guards the keystore properly is trusted to own an app's path to users.

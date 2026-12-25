---
id: m1-phone-settings-and-permissions
lang: en
title: "Phone settings and app permissions"
minutes: 120
outcomes:
  - "Lock a phone properly: screen lock, SIM PIN, updates, find-my-device."
  - "Review and reduce app permissions on Android and iPhone."
  - "Remove apps that are unused, unknown or over-privileged."
kit: "lil-online-safety@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ibrahim Sesay
**Subject:** The torch app that wanted the microphone

A driver showed me his phone: a "torch" app with access to his contacts, location and microphone, a "battery saver" from outside the app store, no screen lock, and updates switched off "to save data". Our drivers' phones hold mobile money, WhatsApp and customer numbers. Please build the phone checklist we will go through with each driver.

## Concept

**Lock the phone**

- **Screen lock**: a 6-digit PIN or longer (not a pattern that leaves a smudge, not `123456` or a birth year), plus fingerprint or face for convenience. Auto-lock after 30 seconds to 1 minute.
- **SIM PIN** (Week 1): stops someone moving your SIM into another phone to receive your codes.
- **Updates on**: system updates fix security holes. On data-limited plans, allow updates over Wi-Fi rather than turning them off.
- **Find my device**: Google Find My Device (Android) or Find My (iPhone), so a lost phone can be located, locked or wiped (Week 4).

**Permissions** decide what each app can reach: location, camera, microphone, contacts, photos, SMS, files, phone calls. Malicious and data-hungry apps ask for far more than they need.

- Ask: *does this app need this to do its job?* A torch needs the camera's light, not your contacts. A map needs location only while you use it.
- Choose **"Only while using the app"** for location where possible, and **approximate** location unless precise is needed.
- Be most careful with: **SMS** (can read your codes), **Accessibility** (can read and control the screen, a favourite of banking malware), **Device admin**, and **Install unknown apps**.

Where to look (names vary by phone maker and version):

- Android: **Settings > Security & privacy > Privacy > Permission manager**, and **Privacy dashboard** for what was used recently. **Settings > Apps > Special app access** for Accessibility and Install unknown apps.
- iPhone: **Settings > Privacy & Security** (each permission type lists the apps using it), and **Safety Check** to review sharing quickly.

**Install only from the official store** (Google Play, App Store) and check the publisher, number of downloads and reviews. "APK" files sent by WhatsApp or downloaded from websites are a main route for Android malware.

**Visual:** the step-through "What an app can see" switches permissions on one at a time for a sample app and shows what data becomes reachable.

## Watch it done

Ibrahim checks the driver's Android phone together with him:

1. **Settings > Security & privacy**: sets a 6-digit PIN and adds a fingerprint; screen timeout 30 seconds.
2. **Permission manager > Microphone**: the torch app has access. He opens the app's permissions and denies everything; then uninstalls it, because the phone's built-in torch does the job.
3. **Special app access > Install unknown apps**: WhatsApp and the browser were allowed. He turns both off.
4. **Special app access > Accessibility**: the "battery saver" has accessibility access. That is a serious warning sign; he removes the app and recommends a check with IT.
5. Turns on automatic system updates over Wi-Fi and Find My Device.

## Lab

Use your own phone. Record answers only, never PINs. The Lab Kit gives you `OS/W03/phone-checklist.yaml` (Android and iPhone versions).

1. Work through the checklist: screen lock, auto-lock time, SIM PIN, updates, find-my-device, install-unknown-apps off.
2. Review permissions for location, microphone, camera, contacts, SMS and accessibility. For each, list apps that should not have it, and change them.
3. Uninstall at least two apps you do not use or do not trust. Record which and why.
4. Run `lil-check os-w03-m1`. It checks the checklist is complete and scans for any PIN-like values.

## Your variation

A driver says: "I don't need a screen lock, nobody touches my phone." Write two or three sentences that would change his mind, using mobile money as the example.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: lock your phone to the standard, review every app's permissions and revoke what an app does not need (especially SMS, Accessibility, location), and remove over-privileged or unknown apps.

## Workplace note

Companies that let staff use personal phones for work email often require a screen lock, encryption and up-to-date software through mobile device management (MDM), and can wipe only the work data if the phone is lost. The checklist you used is a simple version of those rules.

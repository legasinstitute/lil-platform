---
id: m1-camera-and-files
lang: en
title: "Camera and files (proof of delivery)"
minutes: 180
outcomes:
  - "Request runtime permissions correctly."
  - "Capture or pick a photo and store it."
  - "Handle permission denial gracefully."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Proof of delivery photos

Drivers must snap a photo as proof when they deliver a parcel. Add camera capture: ask permission the right way, take or pick a photo, save it against the delivery, and show it. Handle the driver saying no to the permission. Photos must work offline too — they are files on the device until sync.

## Concept

Device features need **runtime permissions** (camera, storage, location). Ask only when needed, explain why first, and handle refusal:

```dart
final status = await Permission.camera.request();
if (!status.isGranted) { /* show why it's needed; offer to open settings */ return; }
```

Capture a photo with `image_picker` (`ImageSource.camera`) or `camera` for a custom UI. Save the file to the app's documents directory (`path_provider`) and store its **path** against the delivery in your database (not the bytes in the row). Show it with `Image.file(...)`. Because it is a local file, proof-of-delivery works with no signal; the file uploads during sync later.

Declare the permissions in `AndroidManifest.xml` (and iOS `Info.plist` with a usage string explaining why) — stores reject apps that ask without explanation.

## Watch it done

Zainab adds `image_picker`, `permission_handler` and `path_provider`. On "Add proof", she requests camera permission (with a short rationale), captures a photo, saves it to the documents directory, stores the path on the delivery, and shows it on the details screen. She denies the permission once to confirm the app explains and offers settings rather than crashing.

## Lab

1. Add camera capture to the delivery details: request camera permission with a rationale, capture (or pick) a photo, save the file via `path_provider`, store its path on the delivery.
2. Show the saved photo on the details screen. Handle permission denial with a clear message and an "open settings" option.
3. Declare permissions in the Android manifest (and iOS plist usage strings). Test capture, display, and a denied permission. Commit.

## Your variation

Compress the photo before saving (smaller file for cheaper sync on limited data) and show its size; limit stored images to a sensible resolution.

## Workplace note

Permissions done right — asked in context, explained, and handled when refused — are both a store requirement and a trust issue. A developer who captures, stores and displays media correctly (and keeps it working offline) can build the capture features most field apps need.

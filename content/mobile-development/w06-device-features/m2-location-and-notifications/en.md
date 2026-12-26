---
id: m2-location-and-notifications
lang: en
title: "Location and notifications"
minutes: 180
outcomes:
  - "Get the device's location with permission."
  - "Show local notifications."
  - "Use device features responsibly and sparingly."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Where was it delivered, and remind the driver

Two more field features: capture the GPS location when a parcel is marked delivered (stored with the delivery), and show a local notification reminding the driver of their next stop. Ask location permission properly, and be sparing — GPS and notifications drain battery and annoy if overused.

## Concept

**Location**: request permission (`Permission.location`), then read a position with `geolocator`. Ask for the **coarsest** accuracy that does the job and read it **once** at the moment of delivery — not continuous tracking (battery, privacy). Store latitude/longitude with the delivery.

```dart
if (await Permission.location.request().isGranted) {
  final pos = await Geolocator.getCurrentPosition();
  store.setDeliveredAt(id, pos.latitude, pos.longitude);
}
```

**Local notifications** (`flutter_local_notifications`): schedule a reminder on the device (no server needed), e.g. "Next stop: 12 Circular Road". Respect the OS notification permission (Android 13+ asks). Keep them few and useful.

**Responsibility**: only collect location tied to a clear purpose (proof of where delivered), store it no more than needed, and never track drivers continuously. Being sparing with battery and data is a feature on cheap phones.

## Watch it done

Zainab requests location permission and, when a parcel is marked delivered, captures the position once and stores it — shown on the details screen. She schedules a local notification for the next stop. She tests on the emulator (mock location) and a phone, and confirms declining location still lets the driver mark delivered (location optional, not a blocker).

## Lab

1. On "mark delivered", request location permission and capture the position once with `geolocator`; store lat/long on the delivery and show it.
2. Add a local notification (`flutter_local_notifications`) reminding of the next stop; handle the notification permission.
3. Make location optional: declining it must not block marking delivered. Test both features; test with permission denied. Commit.

## Your variation

Show the delivered location as a simple map pin (a lightweight map package or a static map image) on the details screen.

## Workplace note

Location and notifications are powerful and easy to abuse. A developer who asks permission clearly, reads location once for a stated purpose, keeps notifications sparing, and never blocks core work when a permission is refused builds apps that respect users' batteries, data and privacy — increasingly a legal as well as ethical requirement.

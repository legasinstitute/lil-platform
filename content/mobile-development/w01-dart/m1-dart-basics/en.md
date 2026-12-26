---
id: m1-dart-basics
lang: en
title: "Dart basics"
minutes: 150
outcomes:
  - "Declare variables with the right types and null safety."
  - "Write functions and use collections."
  - "Run Dart and read its errors."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay, Mobile Lead (Freetown)
**Subject:** Learn the language first

Flutter apps are written in **Dart**. Before we touch screens, get fluent in the language by writing the driver app's core logic as plain Dart: work out a delivery's status label and a day's delivery count from data. No UI yet — just correct Dart you can run and test.

## Concept

**Dart** is a typed language that compiles to fast native code for phones. Variables have types; prefer `final` (set once) over `var`:

```dart
final String city = 'Bo';
final int parcels = 8;
double fee = 50.0;
```

**Null safety** is central: a type cannot hold `null` unless you add `?`. `String name` must have a value; `String? note` may be null. This stops the crash that plagues mobile apps — the null dereference.

**Functions** and **collections**:

```dart
String statusLabel(String code) =>
  switch (code) { 'rx' => 'Received', 'tr' => 'In transit', 'dl' => 'Delivered', _ => 'Unknown' };

final cities = <String>['Freetown', 'Bo', 'Kenema'];     // a List
final counts = <String, int>{'Bo': 3, 'Freetown': 2};    // a Map
final total = [50, 70, 80].fold(0, (sum, f) => sum + f);  // 200
```

Run Dart with `dart run file.dart`. Read the analyzer's errors in your editor — they catch mistakes before the app runs.

## Watch it done

Zainab writes `logic.dart` with `statusLabel`, a `List` of deliveries (each a `Map`), and functions to count them per city and total the fees. `dart run logic.dart` prints the results. She adds a `String?` note field and the analyzer forces her to handle the null case before using it — a crash prevented at write time.

## Lab

1. Create `logic.dart`. Write `statusLabel(String code)` returning a readable label (use a `switch`).
2. Make a `List` of at least six deliveries as `Map`s (id, city, status, fee). Write functions for per-city counts and total fees.
3. Add a nullable field (e.g. `String? note`) and handle the null case safely.
4. `dart run logic.dart`; check the numbers by hand. Commit (`git init`).

## Your variation

Write a `Delivery` as a `record` or class with typed fields instead of a `Map`, and rewrite one function to use it — you will see why typed data beats loose maps.

## Workplace note

Dart's null safety is one of the biggest reasons Flutter apps crash less. A developer who leans on the type system and the analyzer — rather than fighting them — writes mobile code that is stable on real users' phones.

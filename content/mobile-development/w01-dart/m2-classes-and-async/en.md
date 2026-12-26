---
id: m2-classes-and-async
lang: en
title: "Classes, async and null safety"
minutes: 150
outcomes:
  - "Model data with classes and immutability."
  - "Use async/await and Futures."
  - "Parse and produce JSON in Dart."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** A proper Delivery model

Loose maps will not scale. Model a `Delivery` as a class with typed fields, give it JSON conversion (the API speaks JSON), and learn `async`/`await` — everything on a phone that touches storage or the network is asynchronous. This model is the backbone of the whole app.

## Concept

A **class** models a thing with typed fields and behaviour:

```dart
class Delivery {
  final String id;
  final String city;
  final String status;
  const Delivery({required this.id, required this.city, required this.status});

  Delivery copyWith({String? status}) =>
    Delivery(id: id, city: city, status: status ?? this.status);   // immutable update

  factory Delivery.fromJson(Map<String, dynamic> j) =>
    Delivery(id: j['id'], city: j['city'], status: j['status']);
  Map<String, dynamic> toJson() => {'id': id, 'city': city, 'status': status};
}
```

Prefer **immutable** models (`final` fields, `copyWith` to make a changed copy) — they make state predictable. **Async**: a `Future<T>` is a value that arrives later; `await` waits for it inside an `async` function:

```dart
Future<String> loadNote() async {
  await Future.delayed(Duration(seconds: 1));   // stands in for storage/network
  return 'arrived';
}
```

Anything slow (disk, network) returns a `Future`; `await` it and handle errors with `try/catch`.

## Watch it done

Zainab writes the `Delivery` class with `fromJson`/`toJson` and `copyWith`. She parses a JSON string into a `List<Delivery>` and back. She writes an `async` function that "loads" deliveries after a delay and `await`s it in `main`, wrapping it in `try/catch`. Typed, immutable, async-ready — the shape every Flutter app uses.

## Lab

1. Write a `Delivery` class: `final` typed fields, a `const` constructor, `fromJson`/`toJson`, and `copyWith`.
2. Parse a JSON array string into `List<Delivery>` (use `dart:convert`'s `jsonDecode`) and serialise one back with `jsonEncode`.
3. Write an `async` function returning a `Future<List<Delivery>>` after a delay; `await` it in `main` with `try/catch`.
4. `dart run`; commit.

## Your variation

Add a `DeliveryStatus` `enum` and use it instead of a raw string for `status`, converting to/from JSON strings — safer than free-text statuses.

## Workplace note

A clean, immutable, JSON-ready model and comfort with async/await are the two things every Flutter feature is built on. Getting them right here means the UI weeks are about layout, not fighting your data.

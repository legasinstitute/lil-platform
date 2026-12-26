---
id: m3-dart-logic-project
lang: en
title: "Project: the delivery logic library"
minutes: 180
outcomes:
  - "Organise Dart code into a small library."
  - "Validate inputs and handle errors."
  - "Unit-test pure Dart logic."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Package the logic and test it

Turn your Dart into a small, tested **logic library** the app will depend on: the `Delivery` model, status transitions (a parcel can go received → in transit → delivered, not backwards), and the day's summary. Validate the rules and write Dart unit tests. This is your first portfolio piece and the foundation of the app.

## Concept

A Dart **package** keeps related code together with its tests. `dart create -t package delivery_logic` scaffolds one: `lib/` for code, `test/` for tests, `pubspec.yaml` for dependencies.

**Validate the rules.** A status can only move forward:

```dart
Delivery advance(Delivery d, String to) {
  const order = ['received', 'in_transit', 'delivered'];
  if (order.indexOf(to) <= order.indexOf(d.status)) {
    throw ArgumentError('cannot move ${d.status} -> $to');
  }
  return d.copyWith(status: to);
}
```

**Test** with the `test` package (`dart test`):

```dart
test('advances received to in_transit', () {
  final d = Delivery(id: '1', city: 'Bo', status: 'received');
  expect(advance(d, 'in_transit').status, 'in_transit');
});
test('refuses to go backwards', () {
  final d = Delivery(id: '1', city: 'Bo', status: 'delivered');
  expect(() => advance(d, 'received'), throwsArgumentError);
});
```

Test the normal path, the boundaries, and the errors — same discipline as any language.

## Watch it done

Zainab scaffolds `delivery_logic`, puts the model and `advance` and `daySummary` in `lib/`, and writes ~8 tests covering each valid transition, an illegal backward move, and the summary totals. `dart test` → all green. She breaks a rule; a test goes red and names it; she fixes it.

## Lab

1. `dart create -t package delivery_logic`. Put `Delivery`, `advance` (forward-only, throws on illegal moves) and `daySummary` in `lib/`.
2. Write `test/` with at least eight tests: each valid transition, an illegal backward move (`throwsArgumentError`), unknown status, and the day summary numbers.
3. `dart test`; make it green. Break a rule to see a red test, then fix it.
4. Commit the package.

## Your variation

Add a `totalFeesByCity` function returning a `Map<String,num>` and test it against a fixed delivery list with exact expected values.

## Workplace note

A tested logic package, separate from the UI, is what lets a mobile team change screens freely without breaking the rules underneath. "The rules are in a tested library" is a sign of a developer who builds things that last.

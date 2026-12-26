---
id: m1-unit-and-widget-tests
lang: en
title: "Unit and widget tests"
minutes: 180
outcomes:
  - "Write Dart unit tests for logic."
  - "Write widget tests for UI behaviour."
  - "Run the test suite with one command."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Stop testing by tapping

The app is big enough that manual tapping misses regressions. Add real tests: **unit tests** for your logic (status rules, sync queue) and **widget tests** that the screens behave (the list shows deliveries, marking delivered updates the UI). One command, a second to run, confidence to change code.

## Concept

Flutter uses the `flutter_test` framework. **Unit tests** check pure Dart (your week-1 rules are already tested; extend to the store):

```dart
test('advancing updates the store', () {
  final store = DeliveryStore()..load([Delivery(id:'1', city:'Bo', status:'received')]);
  store.advanceDelivery('1', 'in_transit');
  expect(store.items.first.status, 'in_transit');
});
```

**Widget tests** render a widget in a test harness and assert what the user sees/does:

```dart
testWidgets('shows deliveries and marks delivered', (tester) async {
  await tester.pumpWidget(testApp(withDeliveries: [...]));
  expect(find.text('KFL-1'), findsOneWidget);
  await tester.tap(find.byKey(const Key('deliver-KFL-1')));
  await tester.pump();
  expect(find.text('Delivered'), findsOneWidget);
});
```

`pumpWidget` builds the UI, `find` locates widgets, `tester.tap` interacts, `pump` rebuilds. Give widgets you test stable `Key`s. Run everything with `flutter test`.

## Watch it done

Zainab adds store unit tests and a widget test for the list: it finds the delivery rows, taps a "Deliver" button (found by `Key`), pumps, and asserts the status chip now reads Delivered. `flutter test` runs unit + widget tests in a couple of seconds. She breaks the advance rule; a unit test and the widget test both go red, naming the break.

## Lab

1. Write unit tests for the store (advance updates one item; filter works; illegal move is handled).
2. Write a widget test: the list renders the deliveries, and tapping "Deliver" updates the shown status. Add `Key`s where needed.
3. Put everything behind `flutter test`; make it green. Break a rule to see red, then fix. Commit.

## Your variation

Add a widget test for the add-delivery form: submitting with an empty city shows the validation error and does not add a delivery.

## Workplace note

Unit tests for logic and widget tests for UI behaviour are the everyday safety net of Flutter development. A developer who tests behaviour (what the user sees), not internals, and runs it all with `flutter test`, can change a growing app without breaking yesterday's work.

---
id: m2-integration-tests
lang: en
title: "Integration tests"
minutes: 180
outcomes:
  - "Test a full user flow on a device/emulator."
  - "Test offline and sync behaviour."
  - "Automate a critical journey."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Test the whole deliver journey

Unit and widget tests check pieces; now test a **whole flow** running on a real device or emulator: open the app, deliver a parcel (status + proof), and confirm it shows delivered and is queued. Automate the one journey that must never break. Bonus: test that it works offline.

## Concept

**Integration tests** (`integration_test` package) drive the real app on a device/emulator end to end, like a user:

```dart
testWidgets('deliver a parcel end to end', (tester) async {
  app.main();
  await tester.pumpAndSettle();
  await tester.tap(find.byKey(const Key('open-KFL-1')));
  await tester.pumpAndSettle();
  await tester.tap(find.byKey(const Key('deliver')));
  await tester.pumpAndSettle();
  expect(find.text('Delivered'), findsOneWidget);
});
```

Run on a device: `flutter test integration_test`. These are slower and closer to reality than widget tests — so reserve them for the few **critical journeys** (deliver a parcel, sync after offline), not everything (the test pyramid: many unit, some widget, few integration). To test offline behaviour, drive the flow with the app's "offline mode" or a fake API that fails, and assert the change is queued and the UI stays usable.

## Watch it done

Zainab writes an integration test for the deliver journey and runs it on the emulator: it opens a delivery, taps deliver, and asserts the Delivered state. She adds one that simulates offline (fake failing API), delivers, and asserts the item is queued and the app did not error. Two slow but real tests guarding the journeys that matter most.

## Lab

1. Add `integration_test`. Write an end-to-end test for the deliver journey (open → deliver → shows delivered). Add the `Key`s it needs.
2. Write one that exercises offline (a fake failing API or offline mode): deliver, assert it is queued and the UI stays usable.
3. Run on a device/emulator (`flutter test integration_test`); make them pass. Commit.

## Your variation

Automate the sync journey: start offline with queued changes, "go online" (restore the fake API), trigger sync, and assert the queue empties.

## Workplace note

Integration tests on the critical journeys — especially the offline and sync paths unique to our app — catch the breaks that lose a driver's work. A developer who guards those few journeys with real end-to-end tests ships updates without fear of regressing the thing that matters most.

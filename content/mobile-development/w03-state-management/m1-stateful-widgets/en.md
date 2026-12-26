---
id: m1-stateful-widgets
lang: en
title: "Stateful widgets and setState"
minutes: 180
outcomes:
  - "Hold changing data in a StatefulWidget."
  - "Update the UI with setState."
  - "Know what belongs in state and what does not."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Let the driver change a status

The list just displays data. Let the driver tap a delivery and mark it "in transit" or "delivered", and see the list update immediately. That means **state**: data that changes while the app runs and must redraw the UI. Start with Flutter's built-in `setState`.

## Concept

A `StatelessWidget` never changes itself. A **`StatefulWidget`** holds mutable **state** and rebuilds when it changes:

```dart
class DeliveriesPage extends StatefulWidget {
  const DeliveriesPage({super.key});
  @override
  State<DeliveriesPage> createState() => _DeliveriesPageState();
}
class _DeliveriesPageState extends State<DeliveriesPage> {
  List<Delivery> _deliveries = seedDeliveries;

  void _advance(Delivery d, String to) {
    setState(() {                              // tell Flutter to rebuild
      _deliveries = _deliveries
        .map((x) => x.id == d.id ? x.copyWith(status: to) : x)
        .toList();
    });
  }
  @override
  Widget build(BuildContext context) => /* ListView of tiles with an onTap calling _advance */;
}
```

`setState` marks the widget dirty so `build` runs again with the new data. Keep state **immutable-in, new-out** (make a new list with `copyWith`) so changes are predictable. Put in state only what changes and affects the UI; keep pure logic in your week-1 library.

## Watch it done

Zainab converts the deliveries page to a `StatefulWidget`, holds the list in `_deliveries`, and adds an `_advance` that uses her tested `advance` rule inside `setState`. Tapping a tile's "mark delivered" updates that one delivery and the list redraws instantly — and an illegal move still throws, caught and shown as a snackbar.

## Lab

1. Convert the deliveries page to a `StatefulWidget` holding the list in state.
2. Add an action on each tile (a button or menu) to advance its status, calling your week-1 `advance` rule inside `setState`; rebuild the list with a new list (`copyWith`).
3. Catch an illegal transition and show a `SnackBar` instead of crashing.
4. Run; change statuses; watch the list update. Commit.

## Your variation

Add a filter (All / In transit / Delivered) held in state; changing it re-filters the shown list through `setState` without touching the underlying data.

## Workplace note

`setState` is the foundation every other state solution builds on. Knowing exactly what belongs in state, keeping it immutable, and reusing tested logic inside the setter is what keeps a growing app's UI correct.

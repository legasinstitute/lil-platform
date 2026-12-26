---
id: m2-app-wide-state
lang: en
title: "App-wide state"
minutes: 180
outcomes:
  - "Share state across screens with a state solution."
  - "Separate UI from state logic."
  - "Rebuild only what needs rebuilding."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** One source of truth for deliveries

Now the list screen, the details screen and the profile count all need the same deliveries, and they drift when each keeps its own copy. Move deliveries into **app-wide state** so every screen reads one source and updates together. Use a standard, simple solution (Provider or Riverpod).

## Concept

`setState` is local to one widget. For data many screens share, lift it into a **state holder** the whole app can read. A common, beginner-friendly choice is **Provider** (or Riverpod). The shape is always the same: a class holds the state and exposes methods to change it; it notifies listeners; widgets that depend on it rebuild.

```dart
class DeliveryStore extends ChangeNotifier {
  List<Delivery> _items = seedDeliveries;
  List<Delivery> get items => List.unmodifiable(_items);
  void advanceDelivery(String id, String to) {
    _items = _items.map((d) => d.id == id ? advance(d, to) : d).toList();
    notifyListeners();                    // tell listening widgets to rebuild
  }
}
```

Provide it above the screens (`ChangeNotifierProvider`), read it where needed (`context.watch<DeliveryStore>().items`), and call its methods to change state. Now the list, the details and the profile count all reflect the same data, and only widgets that `watch` it rebuild.

## Watch it done

Zainab adds Provider, wraps the app in a `ChangeNotifierProvider<DeliveryStore>`, and has the list and the profile-count read from it. Advancing a delivery on the details screen updates the store; the list and the count both update because they watch the same store. One source of truth, no drift.

## Lab

1. Add Provider (or Riverpod). Create a `DeliveryStore` (`ChangeNotifier`) holding the deliveries and exposing `advanceDelivery` (using your tested rule) and a filter.
2. Provide it above your screens; have the list, the details screen and the profile count all read from it.
3. Change a delivery on one screen; confirm every screen that shows it updates. Commit.

## Your variation

Add a "today's delivered count" derived value exposed by the store (computed from items) and show it in the app bar, updating automatically as statuses change.

## Workplace note

Shared app state with a clear store, UI separated from logic, and only dependent widgets rebuilding is how real Flutter apps stay correct and fast as they grow. Picking a standard solution (Provider/Riverpod) and using it cleanly is a core professional skill.

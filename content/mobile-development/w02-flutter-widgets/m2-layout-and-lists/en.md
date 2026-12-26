---
id: m2-layout-and-lists
lang: en
title: "Layout and lists"
minutes: 180
outcomes:
  - "Lay out UI with Row, Column, Expanded and constraints."
  - "Render a scrolling list from data."
  - "Build a reusable list-item widget."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** The deliveries list

The home screen needs the actual list of today's deliveries — one row per parcel, scrollable, each showing the id, city and status. Drivers may have fifty stops, so it must scroll smoothly. Build it with a `ListView` and a reusable item widget, fed from your `Delivery` model.

## Concept

**Layout**: `Column`/`Row` stack children; `Expanded` makes a child fill the remaining space; `MainAxisAlignment`/`CrossAxisAlignment` position them. Flutter lays out by **constraints** (parent gives size limits, child sizes itself) — understanding that solves most layout puzzles.

**Lists**: never build a long list by hand. `ListView.builder` creates rows lazily as they scroll (so a 1000-item list stays fast):

```dart
ListView.builder(
  itemCount: deliveries.length,
  itemBuilder: (context, i) => DeliveryTile(delivery: deliveries[i]),
);
```

Extract each row into its **own widget** so it is reusable and testable:

```dart
class DeliveryTile extends StatelessWidget {
  final Delivery delivery;
  const DeliveryTile({super.key, required this.delivery});
  @override
  Widget build(BuildContext context) => ListTile(
    title: Text(delivery.id),
    subtitle: Text(delivery.city),
    trailing: Chip(label: Text(delivery.status)),
  );
}
```

## Watch it done

Zainab adds a `List<Delivery>` (from her week-1 logic for now), swaps the welcome card's area for a `ListView.builder`, and builds a `DeliveryTile`. Fifty deliveries scroll smoothly because `builder` only renders what is on screen. She wraps the id and city in a `Row` with `Expanded` so long city names do not overflow.

## Lab

1. Add a `List<Delivery>` to the app (use your model). Replace the body with a `ListView.builder` rendering a `DeliveryTile` per delivery.
2. Build `DeliveryTile` as its own `StatelessWidget` taking a `Delivery`: show id, city and a status `Chip`, laid out so nothing overflows on a narrow screen.
3. Put enough items in the list to scroll; confirm it is smooth. Commit.

## Your variation

Make the whole app scroll well in landscape too: wrap content so it does not overflow when the screen is short, and test by rotating the emulator.

## Workplace note

`ListView.builder` plus a small reusable tile widget is the backbone of almost every mobile app (every feed, inbox and list you have used). Building lists lazily is also the first rule of performance on cheap phones.

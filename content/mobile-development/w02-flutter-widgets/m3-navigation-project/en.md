---
id: m3-navigation-project
lang: en
title: "Project: a multi-screen driver UI"
minutes: 180
outcomes:
  - "Navigate between screens and pass data."
  - "Build a details screen."
  - "Ship a navigable multi-screen app shell."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Tap a delivery, see its details

Make the app navigable: tapping a delivery opens a **details screen** showing everything about that parcel, with a back button. Add a simple bottom navigation between "Today" and "Profile". This is the app's shell — a real, multi-screen UI you can hand around. Portfolio piece.

## Concept

**Navigation** moves between screens (routes). The simplest push/pop:

```dart
Navigator.push(context, MaterialPageRoute(
  builder: (_) => DeliveryDetails(delivery: d),
));   // the back button (or Navigator.pop) returns
```

Pass data by giving the destination widget a constructor argument (`DeliveryDetails(delivery: d)`). For bigger apps, a router package (go_router) manages named routes and deep links; push/pop is enough to start.

**Bottom navigation**: a `Scaffold`'s `bottomNavigationBar` with a `NavigationBar` swaps the body between a few top-level destinations, tracked by a selected index (state — which you will manage properly next week; a `StatefulWidget` with a local index is fine here).

## Watch it done

Zainab makes `DeliveryTile` tappable with an `onTap` that pushes `DeliveryDetails(delivery: delivery)`. The details screen shows id, city, status, fee and any note, with the app bar's automatic back button. She adds a `NavigationBar` with Today and Profile, switching the body on tap. The app now feels like an app — several screens, navigable, data flowing between them.

## Lab

1. Make `DeliveryTile` tappable; on tap, push a `DeliveryDetails` screen that receives the `Delivery` and shows its full information with a back button.
2. Add a bottom `NavigationBar` with at least two destinations (Today = the list, Profile = a simple screen), switching the body on tap.
3. Run on a device; navigate in and out and between tabs. Commit.

## Your variation

Add a confirmation when the back button is pressed from a details screen you have "edited" (a dialog: Discard / Keep editing) — the pattern for protecting unsaved work.

## Workplace note

Multi-screen navigation with data passed between screens is the structure of every real app. A navigable shell — list to details and back, plus top-level tabs — is exactly the kind of thing to demo: it shows you can structure an app, not just a single screen.

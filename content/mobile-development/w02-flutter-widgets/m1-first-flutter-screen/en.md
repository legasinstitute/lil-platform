---
id: m1-first-flutter-screen
lang: en
title: "Your first Flutter screen"
minutes: 180
outcomes:
  - "Create and run a Flutter app on a device/emulator."
  - "Compose a UI from widgets."
  - "Use Material components and text styles."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** The driver's home screen

Time for a real screen. Create a Flutter app and build the driver's home screen: an app bar with the driver's name, and a welcome card with today's delivery count. Run it on an emulator or a real phone. Everything in Flutter is a **widget** — you will build the whole UI by composing them.

## Concept

Create an app: `flutter create kfl_driver`; run with `flutter run` (pick an emulator or connected phone). The UI is a tree of **widgets**. A `StatelessWidget` describes UI that does not change by itself:

```dart
class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('KFL Driver')),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: const [
                Text('Welcome, Musa', style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
                SizedBox(height: 8),
                Text('You have 6 deliveries today'),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
```

`Scaffold` gives the page structure (app bar, body); `Column`/`Row` stack children; `Padding`, `SizedBox`, `Card`, `Text` are the everyday building blocks. **Hot reload** (`r` in the terminal, or save in the editor) updates the running app in under a second — the thing that makes Flutter fast to build in.

## Watch it done

Zainab runs `flutter create`, replaces the demo `MyHomePage` with her `HomeScreen`, and `flutter run` shows it on the emulator. She changes the welcome text and the count, hits save — hot reload updates instantly without losing the app's place. A real screen, on a real device, in minutes.

## Lab

1. `flutter create kfl_driver`; run it on an emulator or a connected phone (enable USB debugging).
2. Build a `HomeScreen` `StatelessWidget`: a `Scaffold` with an `AppBar` titled for KFL, and a body with a `Card` showing the driver's name and today's delivery count, laid out with `Column`/`Padding`.
3. Use hot reload to change text and see it update. Commit (add a `.gitignore` for build output; Flutter's template includes one).

## Your variation

Add a `FloatingActionButton` to the `Scaffold` with a refresh icon (it need not do anything yet) and a `bottomNavigationBar` stub with two items.

## Workplace note

Composing screens from widgets and using hot reload are the daily rhythm of Flutter work. A developer who is fluent with `Scaffold`, `Column`/`Row` and the Material widgets ships UI quickly — and hot reload means they iterate in seconds, not minutes.

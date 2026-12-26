---
id: m1-call-an-api
lang: en
title: "Call an API"
minutes: 180
outcomes:
  - "Make HTTP requests and parse JSON responses."
  - "Handle loading, success and error states."
  - "Map API JSON to your models."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Talk to the KFL server

The driver app needs to fetch the day's deliveries from KFL's API (the one from the Web Development course, or a stand-in). Make the HTTP call, parse the JSON into your `Delivery` models, and handle the three states every network call has: loading, success, and failure. Remember our users' networks are slow and flaky.

## Concept

Use the `http` package (or `dio`) for requests:

```dart
Future<List<Delivery>> fetchDeliveries() async {
  final res = await http.get(Uri.parse('$base/parcels'))
      .timeout(const Duration(seconds: 15));
  if (res.statusCode != 200) throw Exception('server ${res.statusCode}');
  final list = jsonDecode(res.body) as List;
  return list.map((j) => Delivery.fromJson(j)).toList();
}
```

Always handle **three UI states**: a loading spinner while awaiting, the data on success, and a clear, retryable error on failure (wrong status, timeout, no network). Set a **timeout** so a dead network does not hang the app forever. Never assume `200` — check it. Keep the API key / base URL out of the code (a config), and never log secrets.

In the UI, drive these states from your store (loading/data/error fields) so the screen shows the right thing.

## Watch it done

Zainab writes an `ApiClient.fetchDeliveries()` with a timeout and status check, mapping JSON to `Delivery`. The store gets `loading`, `error` and `items`. The list screen shows a spinner, then the deliveries, or an error row with a Retry button. She throttles the emulator network to slow and kills it: loading, then a clean error with retry — no hang, no crash.

## Lab

1. Add `http`. Write an API client that fetches deliveries, with a timeout and a status-code check, mapping JSON to `Delivery`.
2. Give the store loading/error/data states; drive the list screen from them (spinner, data, or error-with-retry).
3. Test: success, a slow network, and no network (DevTools/emulator). Confirm a clear error and a working retry each time. Commit.

## Your variation

Add a pull-to-refresh (`RefreshIndicator`) on the list that re-fetches, so a driver can manually refresh when they regain signal.

## Workplace note

Every networked app lives or dies by how it handles loading and failure, not the happy path. A developer who always shows loading, checks status, sets timeouts and offers retry builds apps that feel solid even on the worst networks — exactly where ours run.

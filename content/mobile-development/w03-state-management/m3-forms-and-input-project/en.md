---
id: m3-forms-and-input-project
lang: en
title: "Project: capture and edit (forms)"
minutes: 180
outcomes:
  - "Build forms with validation."
  - "Edit and add records through the UI."
  - "Ship an app that changes real data with confidence."
kit: "lil-mobile-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Zainab Turay
**Subject:** Add a delivery and record a note

Drivers need to add an ad-hoc delivery and record a note on a stop. Build a **form** with validation (id and city required, weight a positive number) that adds to the store, and an edit form for the note. Validate input so bad data never enters. This completes the interactive app shell before we add storage. Portfolio piece.

## Concept

Flutter forms use a `Form` with a `GlobalKey<FormState>` and `TextFormField`s that **validate**:

```dart
final _formKey = GlobalKey<FormState>();
TextFormField(
  decoration: const InputDecoration(labelText: 'City'),
  validator: (v) => (v == null || v.isEmpty) ? 'City is required' : null,
  onSaved: (v) => _city = v!,
);
// on submit:
if (_formKey.currentState!.validate()) {
  _formKey.currentState!.save();
  context.read<DeliveryStore>().addDelivery(Delivery(id: _id, city: _city, status: 'received'));
}
```

Each field's `validator` returns an error string or `null`; `validate()` runs them all and shows messages. Use the right **keyboard** (`keyboardType: TextInputType.number` for weight) and parse/validate numbers. Confirm success (a `SnackBar`) and clear or pop the form.

## Watch it done

Zainab builds an "Add delivery" screen: a `Form` with required id and city and a numeric weight validated as a positive number. On valid submit it adds to the store and pops back to the list, which already shows the new delivery (shared state). A note-edit form updates the selected delivery's note via `copyWith`. Bad input is blocked with inline messages.

## Lab

1. Build an "Add delivery" `Form`: validated id (required), city (required), weight (required, positive number with the number keyboard). On valid submit, add to the store and return to the list.
2. Build a note-edit form on the details screen that updates that delivery's note through the store.
3. Try invalid input and confirm it is blocked with clear messages; confirm the list updates on success. Commit.

## Your variation

Disable the submit button until the form is valid, and show a loading state on it while the "save" runs (an `async` gap you will replace with real storage next week).

## Workplace note

Forms with validation are where apps most often let bad data in — or frustrate users with unclear errors. A developer who validates every field, uses the right keyboard, and confirms success builds apps people can actually complete tasks in.

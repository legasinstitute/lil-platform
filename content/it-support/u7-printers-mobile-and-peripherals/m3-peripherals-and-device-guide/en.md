---
id: m3-peripherals-and-device-guide
lang: en
title: "Peripherals and the device support guide (module proof)"
minutes: 240
outcomes:
  - "Diagnose audio, video, dock and USB problems."
  - "Check the simple things first."
  - "Write a device support guide."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Headsets, projectors and docks

Six peripheral tickets (`peripheral-tickets.csv`) and no guide for any of it. Diagnose them, then write our device support guide: this is your module proof.

## Concept

**Peripherals** cause many small, urgent tickets (a meeting starts in two minutes).
- `default_audio_device`: sound or microphone on the wrong device. Fix: Settings > Sound, and inside the meeting app's own settings.
- `projector_input`: projector on the wrong input, or laptop not extending. Fix: projector source button; Windows+P (Duplicate or Extend).
- `dock_firmware`: flicker, disconnects, monitors not detected with a known vendor fix. Fix: update dock firmware and the laptop's dock drivers.
- `usb_power`: devices drop when others start; unpowered hubs. Fix: powered hub or direct ports.
- `bluetooth_pairing`: wireless device paired to an old computer. Fix: pair again (or the USB receiver).
- `cable`: bent pins, loose plugs. Fix: replace the cable.

**Guide sections**: Printers, Mobile devices, Audio and video, Docks and monitors, When to escalate (vendor warranty, hardware faults).

**Interactive:** Meeting in two minutes. 14:58. Projector dark, no sound, camera black. Three checks in the right order.

## Watch it done

Ama takes D1: headset plugged in, audio from laptop speakers. In Sound settings the output is still Speakers; she selects the headset and sets it in Teams too: default_audio_device.

## Lab: module proof

1. Read `ITS/M7/peripheral-tickets.csv`.
2. Write `ITS/M7/peripheral-diagnosis.csv` (`id,cause`): `default_audio_device`, `projector_input`, `dock_firmware`, `usb_power`, `bluetooth_pairing`, `cable`.
3. Write `ITS/M7/device-guide.md` (300+ words) with sections: Printers, Mobile devices, Audio and video, Docks and monitors, When to escalate.
4. Run `lil-check its-m7-m3`, then submit for tutor review.

## Your variation

Connect your laptop to a second screen or TV and try Windows+P (or macOS Displays). Note each mode.

## Check

Answer the questions in this Mission's check.

## Workplace note

Being able to rescue a meeting in two minutes builds enormous goodwill with managers and customers.

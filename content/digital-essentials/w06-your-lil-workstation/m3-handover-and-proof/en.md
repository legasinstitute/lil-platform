---
id: m3-handover-and-proof
lang: en
title: "Handover and proof"
minutes: 180
outcomes:
  - "Write a workstation build record another technician could follow and audit."
  - "Back up the workstation's important data and test a restore (Week 2)."
  - "Present the finished workstation in a short recorded demo for your LIL portfolio."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---


## Ticket

**From:** Mariama Kamara
**Subject:** Handing over the Bo laptop

Tomorrow the laptop goes to Bo and IT signs it off. They want three things: a build record showing exactly how it was set up, proof the backup works, and a short video walkthrough so the depot manager knows what he is getting. After that, it is his.

## Concept

**If it is not written down, it did not happen.** In the trade this is the **as-built record** (or build/handover document), and producing one is part of finishing any professional job — the same discipline as a runbook or a change record. A **build record** lets someone else check your work, repeat it on the next machine, and fix problems later. The final line, **sign-off**, is an acceptance step: the person who built it and the person who checked it both put their name to it, which is how a handover becomes accountable. It contains:

1. **Identity:** device model, serial number (from Week 1), OS and version, owner, date.
2. **Software:** every installed program with version and source (Mission 1).
3. **Security baseline:** each setting and its state (Mission 2), with no secrets.
4. **Data and backup:** where files are saved, backup method, last tested restore (Week 2).
5. **Accounts:** which accounts exist and their type (administrator or standard), no passwords.
6. **Known issues and exceptions:** anything that does not meet the standard, why, and what would fix it.
7. **Sign-off:** who built it, who checked it, date.

**A demo proves it works.** A three-minute screen recording that shows the machine meeting the record is stronger evidence than any claim. Show, do not tell: open the settings, run the check, restore the file.

**Your portfolio.** Every LIL course ends with proof you can show an employer. This build record and video are your first portfolio items: they show you can set up and document a workplace computer to a standard.

**Visual:** the step-through "From ticket to handover" recaps the course on one timeline: Week 1 hardware record, Week 2 files and backup, Week 3 research log, Week 4 communication, Week 5 documents and data, Week 6 build and security, ending in the handover pack.

## Watch it done

Mariama reviews a build record written by a previous trainee and finds three problems: "antivirus: yes" with no product named, a recovery key pasted into the record (she removes it, rotates the key, and records the incident), and no restore test. She shows how each line should read and how she would check it on the machine in under a minute.

Then she records a demo with OBS Studio (free on Windows and Ubuntu): she introduces the machine, opens the firewall and encryption settings, runs `lil-check doctor`, deletes and restores a test file from backup, and closes with the known exceptions. Three minutes, no music, clear voice.

## Lab

1. Write your LIL Workstation build record using the template `W06/build-record.md`. Fill every section. No secrets.
2. Back up your `Documents/LIL` folder using a method from Week 2, delete a test file, restore it, and record the result.
3. Run `lil-check w06-final`. It checks the record against your machine and lists any mismatch. Fix the machine or the record until it passes.
4. Record a demo of 3 minutes or less: machine identity, software list, three security settings, the restore, and one known exception. Keep personal information, passwords and private files out of view.
5. Write a 100-word portfolio summary: what you built, to what standard, and what you learned.
6. Export the build record as PDF (Week 5) and submit the PDF, the video and the summary as your course project. A tutor reviews it against the course rubric.

## Your variation

The Kenema depot laptop cannot be encrypted because its Windows edition does not support it. Write the "known exceptions" entry for its build record: the gap, the risk, the temporary control, and the fix.

## Check

Answer the questions in this Mission's check, then the course final check.

## Task

Complete the graded task: produce the full as-built record for your LIL Workstation (identity, software, security baseline, data/backup with a tested restore, accounts, known issues, sign-off) and a short recorded demo proving it meets the record — your first portfolio piece.

## Workplace note

IT teams call this an "asset build sheet" or "configuration record", and it feeds the asset register you met in Week 1. In audited companies, a device without a record is treated as unmanaged and may be blocked from the network. Short, honest demos are also how technicians hand over work to clients and managers: practise them, because you will do this in every later LIL course.

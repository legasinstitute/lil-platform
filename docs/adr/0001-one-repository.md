# ADR 0001: One repository for the whole platform

Date: 2026-12-17. Status: accepted.

Decision: servers, identity, Moodle, the Console, the website, Lab Kits and course content all live in `legasinstitute/lil-platform`.

Why: one place to review, scan, version and release; a small team cannot police many repositories. Content as plain text gets the same review and history as code.

Consequences: CI must stay fast by running only the jobs a change touches; access is granted per folder through CODEOWNERS as the team grows.

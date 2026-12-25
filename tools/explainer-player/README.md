# 3D step-through explainer player

A single self-contained player that renders a mission's `explainer.yaml` as an interactive 3D
step-through — no per-lesson code. Authors declare a small scene of primitives (box, sphere,
cylinder, cone, plane) and a list of steps (caption + which objects to show/highlight, optional
camera). See `content/_templates/.../explainer.yaml`.

- `template.html` — the player shell. `__EXPLAINER_JSON__` and `__TITLE__` are filled by the build.
- `tools/build_explainers.py` — turns every `content/**/explainer.yaml` into a standalone
  `build/explainers/<course>/<module>.html` the lesson can embed or link.

three.js loads from jsdelivr. Pointer-drag to orbit; Back/Next to walk the steps.

**Status:** schema, validator and build are wired and tested. Visual QA of the player in a browser
is pending owner review before embedding into live lessons.

# Interactive lessons (explainers)

An explainer is a small picture that a learner steps through. It shows one idea with one real KFL case, and
ends with two or three questions. It sits inside the lesson on the learning platform and also has its own page
at `legasinstitute.com/explainers/<course>/<week>-<lesson>.html`.

You write data, not code. One player (`site/explainers/player.js`, `player.css`) draws every explainer, so a
fix or a design change reaches all of them.

## Add one

1. Write `visuals/<name>.yaml` in the lesson folder (one file per lesson).
2. Put this line in `en.md`, at the end of the Concept section: `**Interactive:** <title>. <one sentence>.`
3. Check and look at it:

```bash
python3 tools/build_explainers.py --check
python3 tools/build_site.py                       # writes site/dist/explainers/
python3 tests/e2e/explainers.py site/dist --shots /tmp/shots <lesson name>
```

`build_moodle_bundle.py` puts the picture into the Moodle page after the `**Interactive:**` line, and the course
book links to it.

## The file

| Key | What it is |
|---|---|
| `title`, `sub` | the idea, and one line that sets the scene |
| `learn` | 3 to 5 short lines. They are ticked off as the learner goes on |
| `nodes` | pictures with labels: `id: icon label`. `cols` sets how many stand in a row |
| `links` | dashed lines between nodes: `[[a, b], ...]` |
| `docs` | text panels: `title`, `lines`, `mono: true` for code, `look: good` or `poor` |
| `tables` | `title`, `cols`, `rows` |
| `unit`, `max` | unit and full length for bars |
| `steps` | 4 to 9 steps |
| `try` | 2 or 3 questions: `q`, answers `a`, index of the right one `c`, why `w` |

In a step: `t` title and `b` text (up to 420 characters); `on`, `ok`, `bad` mark nodes, line or row numbers, a piece
of a line, `panel!3`, `table!B2`, `table!C` or a bar; `go: [from, to, text, ok]` sends something along a line; `say`
gives a node a speech bubble; `set` changes a label; `m` fills the tiles; `show` picks panels; `bars` and `bt` draw a
bar chart.

Icons are listed at the top of `site/explainers/player.js`.

## What makes a good one

- **One idea and one case.** Real names, real numbers, a mistake that really happens.
- **Every step changes the picture.** If only the text changes, join two steps.
- **Explain why**, not only what. Say what goes wrong when you skip it.
- **Do not give away the lab.** Use other numbers than the graded task.
- **Plain words and short sentences.** Many learners read English as a second or third language.
- **Numbers must be right.** Work them out, do not estimate.

## House style

Warm paper, bold ink outlines, flat fills in teal, coral, sand and gold, no gradients. Fraunces, Atkinson
Hyperlegible, JetBrains Mono. The player also takes care of the keyboard, screen readers, phones, reduced motion, a
text version, and a message if the picture cannot load. Colour is never the only sign: right and wrong also carry a mark.

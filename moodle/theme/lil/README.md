# theme_lil

The Legas Institute of Learning theme for Moodle 5.3 LTS. A child of Boost, so Boost's layouts, templates and the core light, dark and automatic colour modes all work; this theme only changes the brand.

What it sets: teal, coral and sand palette from the LIL design system; dark palette with teal-tinted surfaces; Fraunces headings, Atkinson Hyperlegible body, JetBrains Mono code, all self-hosted (no requests to font CDNs); coral focus ring; strip-weave band under the top bar; the `lil-workplace-note` callout used by course content; reduced-motion support. English and French strings.

Contrast checked at 4.5:1 or better for body text, links and buttons in both modes.

## Install

`pix/logo.svg` is set as the site logo and compact logo by Ansible (Appearance → Logos). Copy this folder to `public/theme/lil` in the Moodle 5.3 tree (Ansible does this in F1), visit Site administration → Notifications, then select LIL under Appearance → Themes. Enable "Colour mode" in Boost settings so learners can choose light, dark or automatic.

## Check locally

    php tools/compile_theme.php <moodle-checkout> moodle/theme/lil /tmp/lil.css

CI runs the same compile against a pinned Moodle commit (`theme-check` job).

## Licences

Code: GPL v3 or later, as Moodle requires for plugins. Fonts: SIL Open Font License 1.1, licence files in `fonts/`. Logo: LIL brand asset; not for reuse outside LIL.

# site

The public website (legasinstitute.com): home, course catalogue, a page per course, how it works, about, and
certificate verification (opens with the first awards). Static HTML and CSS built from `content/` by
`tools/build_site.py`; no JavaScript, no trackers, no external requests (fonts are self-hosted).

Build: `python3 tools/build_site.py` (output in `site/dist/`, not committed). CI builds it and checks every link.
Hosting: Cloudflare Pages (free). Publishing needs the owner's approval.

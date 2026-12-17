# lil-check

The checker inside every LIL Lab Kit. Python standard library only, works offline, never uploads anything.

    lil-check setup          create Documents/LIL
    lil-check doctor         check this machine against the LIL Workstation minimum
    lil-check seed w02       create practice files for a week (w01, w02, w03, w05, w06)
    lil-check reset w02      move W02 to W02-old and create fresh practice files
    lil-check w02-m1         check a lab (w01-m1, w01-m2, w02-m1, w03-m1, w03-m2, w05-m3, w06-m2, w06-final)

Labs without an automatic check yet print a notice; tutors review those by hand.

Seed specs live with the course content (`content/**/files/*.yaml`). `tools/build_labkit_data.py` converts them to the JSON bundled here; CI fails if they drift. `LIL_HOME` overrides the LIL folder (tests use it).

Tests: `python -m unittest discover -s tests -t .` (CI runs them on Ubuntu and Windows).

Submitted files are scanned for secret-looking values (passwords, recovery keys, tokens); the report names the file and line, never the value.

Not yet: week 4 labs, the three claims-pack images, signed releases, the Windows/Ubuntu installers that bundle Python, and checks for the other labs. See the Production Pack for the order.

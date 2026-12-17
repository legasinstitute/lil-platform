# lil-check

The checker inside every LIL Lab Kit. Python standard library only, works offline, never uploads anything.

    lil-check setup          create Documents/LIL
    lil-check doctor         check this machine against the LIL Workstation minimum
    lil-check seed w02       create practice files for a week (w02, w05)
    lil-check reset w02      move W02 to W02-old and create fresh practice files
    lil-check w02-m1         check a lab (w02-m1, w05-m3 so far)

Labs without an automatic check yet print a notice; tutors review those by hand.

Seed specs live with the course content (`content/**/files/*.yaml`). `tools/build_labkit_data.py` converts them to the JSON bundled here; CI fails if they drift. `LIL_HOME` overrides the LIL folder (tests use it).

Tests: `python -m unittest discover -s tests -t .` (CI runs them on Ubuntu and Windows).

Not yet: signed releases, the Windows/Ubuntu installers that bundle Python, and checks for the other labs. See the Production Pack for the order.

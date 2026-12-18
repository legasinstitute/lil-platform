# lil-check

The checker inside every LIL Lab Kit. Python standard library only, works offline, never uploads anything.

    lil-check setup          create Documents/LIL
    lil-check doctor         check this machine against the LIL Workstation minimum
    lil-check seed w02       create practice files for a week (w01 to w06; os-w01 to os-w04; cc-w01 to cc-w10; soc-s1 to soc-s6, soc-cap, soc-res)
    lil-check reset w02      move W02 to W02-old and create fresh practice files
    lil-check sigma-test RULE --positive P.jsonl --negative N.jsonl   test a Sigma rule (or --all REPO)
    lil-check setup-check COURSE   check a course's tools are installed
    lil-check soc-view FILE [--id N] [--contains TEXT]   read JSONL security events
    lil-check soc-tree FILE GUID   Sysmon process tree from a ProcessGuid
    lil-check soc-s3-m1 ... soc-s3-m4, soc-s3-proof   S3 detection engineering checks
    lil-check soc-s4-m1 ... soc-s4-m4, soc-s4-proof   S4 triage and incident handling checks
    lil-check soc-s5-m1 ... soc-s5-m4, soc-s5-proof   S5 threat intelligence and hunting checks
    lil-check soc-s6-m1 ... soc-s6-m3, soc-s6-proof   S6 AI in the SOC checks
    lil-check soc-cap-m1 ... soc-cap-m5, soc-cap-proof   Security Operations capstone checks
    lil-check soc-res-w1 ... soc-res-w4, soc-res-proof   Enterprise Residency (simulated KFL SOC) checks
    lil-check ai-w01-m1 ... ai-w04-m3   AI for Everyone checks; lil-check ai-bigram   the tiny text generator (week 1)
    lil-check of-w01-m1 ... of-w06-m3   Productivity and Office Skills checks (reads .odt, .ods, .odp and .ott files)
    lil-check its-m1-m1 ... its-m8-m2, its-cap-m1, its-cap-m2   IT Support checks; lil-check its-sysinfo   summary of this computer (U2)
    lil-check grc-g1-m1 ... grc-g9-m3, grc-cap-m1, grc-cap-m2   GRC and Privacy checks
    lil-check da-d1-m1 ... da-d10-m2, da-cap-m1, da-cap-m2   Data Analysis checks (runs your SQL files against a fresh copy of kfl.db)
    lil-check busy           practice: keep one CPU core busy (--memory adds 500 MB)
    lil-check api            practice courier API on 127.0.0.1:8765 (token printed at start)
    lil-check vulnapp        practice vulnerable app on 127.0.0.1:8766 (Computing Core week 9)
    lil-check w02-m1         check a lab (w01-m1, w01-m2, w02-m1, w03-m1, w03-m2, w04-m1, w04-m2, w04-m3, w05-m3, w06-m2, w06-final; os-w01-m1 to os-w04-project; 16 Computing Core checks such as cc-w03-m3, cc-w08-m2, cc-w09-m4)

Labs without an automatic check yet print a notice; tutors review those by hand.

Seed specs live with the course content (`content/**/files/*.yaml`). `tools/build_labkit_data.py` converts them to the JSON bundled here; CI fails if they drift. `LIL_HOME` overrides the LIL folder (tests use it).

Tests: `python -m unittest discover -s tests -t .` (CI runs them on Ubuntu and Windows).

Submitted files are scanned for secret-looking values (passwords, recovery keys, tokens); the report names the file and line, never the value.

Not yet: the three claims-pack images. Installers: see `labkits/installers/`.

Answer keys are bundled so learners get instant feedback; they are formative. Graded projects are always reviewed by a tutor.

Practice services listen on 127.0.0.1 only. Computing Core data is generated deterministically, so checks recompute answers from the same seed. Not yet in this version: the week 1 dashboard images (text readings instead) and the week 4 packet capture (on the course page).
Computing Core checks run learner code (fee.py, report.sh, vulnapp.py) in a separate process with a time limit, against generated practice data in a temporary folder. Module 1 proof and the capstone are tutor-reviewed; their automatic pre-checks come in a later version.

Third-party code: `lilcheck/_vendor/yaml` is PyYAML 6.0.2's pure-Python parser (MIT licence included), vendored so the Sigma tester needs no installs. The Sigma tester is a teaching tool; it supports common modifiers and conditions, not correlation rules.
Security Operations S1/S2 data (about 95 MB once seeded) is generated on the learner's machine from fixed seeds, so the download stays small. The S2 packet captures are on the course page in this version.

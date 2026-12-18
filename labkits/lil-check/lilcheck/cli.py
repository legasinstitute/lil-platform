"""lil-check command line."""
import argparse
import sys

from . import __version__, doctor, seeds
from .checks import CHECKS
from .online_safety import CHECKS as OS_CHECKS, SEEDS as OS_SEEDS
from . import cc_lab
from .cc_checks import CHECKS as CC_CHECKS

ALL_SEEDS = {**seeds.SEEDS, **OS_SEEDS, **cc_lab.SEEDS}
ALL_CHECKS = {**CHECKS, **OS_CHECKS, **CC_CHECKS}
from .paths import lil_home

PLANNED = "This check is not in this Lab Kit version yet. Your tutor reviews this Mission by hand."


def run_check(name) -> int:
    fn = ALL_CHECKS.get(name)
    if fn is None:
        print(PLANNED)
        return 0
    rep = fn()
    print(rep.render())
    return 0 if rep.passed else 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="lil-check", description="LIL Lab Kit checker (offline).")
    p.add_argument("--version", action="version", version=f"lil-check {__version__}")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("setup", help="create your LIL folder")
    sub.add_parser("doctor", help="check this machine against the LIL minimum")
    s = sub.add_parser("seed", help="create practice files for a week")
    s.add_argument("lab", choices=sorted(ALL_SEEDS))
    sc = sub.add_parser("setup-check", help="check the tools a course needs are installed")
    sc.add_argument("course", help="digital-essentials, online-safety, computing-core or security-operations")
    b = sub.add_parser("busy", help="practice: keep one CPU core busy for 60 seconds")
    b.add_argument("--memory", action="store_true", help="also hold about 500 MB of memory")
    sub.add_parser("api", help="practice courier API on 127.0.0.1:8765")
    sub.add_parser("vulnapp", help="practice vulnerable app on 127.0.0.1:8766 (runs your CC/W09/vulnapp.py)")
    rs = sub.add_parser("reset", help="move a week's folder to <week>-old and create fresh practice files")
    rs.add_argument("lab", choices=sorted(ALL_SEEDS))
    p.epilog = "To check a lab: lil-check <lab>, for example lil-check w02-m1 or lil-check os-w01-m1."
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and not argv[0].startswith("-") and argv[0] not in sub.choices:
        return run_check(argv[0])
    a = p.parse_args(argv)

    if a.cmd == "setup":
        lil_home().mkdir(parents=True, exist_ok=True)
        print(f"Your LIL folder: {lil_home()}")
        return 0
    if a.cmd == "doctor":
        rep = doctor.run()
        print(rep.render())
        return 0 if rep.passed else 1
    if a.cmd == "seed":
        print(ALL_SEEDS[a.lab]())
        return 0
    if a.cmd == "setup-check":
        from .setup_check import run as setup_run
        rep = setup_run(a.course)
        print(rep.render())
        return 0 if rep.passed else 1
    if a.cmd == "busy":
        return cc_lab.busy(memory=a.memory)
    if a.cmd == "api":
        cc_lab.serve_api()
        return 0
    if a.cmd == "vulnapp":
        import runpy
        app = cc_lab.week(9) / "vulnapp.py"
        if not app.exists():
            print("Run: lil-check seed cc-w09")
            return 1
        runpy.run_path(str(app), run_name="__main__")
        return 0
    if a.cmd == "reset":
        print(seeds.reset(a.lab) if a.lab in seeds.SEEDS else "Reset is available for Digital Essentials weeks; for Online Safety, rename the OS week folder and seed again.")
        return 0
    p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())

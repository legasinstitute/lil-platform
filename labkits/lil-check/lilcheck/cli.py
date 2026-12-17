"""lil-check command line."""
import argparse
import sys

from . import __version__, doctor, seeds
from .checks import CHECKS
from .paths import lil_home

PLANNED = "This check is not in this Lab Kit version yet. Your tutor reviews this Mission by hand."


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="lil-check", description="LIL Lab Kit checker (offline).")
    p.add_argument("--version", action="version", version=f"lil-check {__version__}")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("setup", help="create your LIL folder")
    sub.add_parser("doctor", help="check this machine against the LIL minimum")
    s = sub.add_parser("seed", help="create practice files for a week")
    s.add_argument("lab", choices=sorted(seeds.SEEDS))
    rs = sub.add_parser("reset", help="move a week's folder to <week>-old and create fresh practice files")
    rs.add_argument("lab", choices=sorted(seeds.SEEDS))
    p.add_argument("check", nargs="?", help="a lab check such as w02-m1")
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
        print(seeds.SEEDS[a.lab]())
        return 0
    if a.cmd == "reset":
        print(seeds.reset(a.lab))
        return 0
    if a.check:
        fn = CHECKS.get(a.check)
        if fn is None:
            print(PLANNED)
            return 0
        rep = fn()
        print(rep.render())
        return 0 if rep.passed else 1
    p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())

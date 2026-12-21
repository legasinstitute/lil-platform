"""lil-check command line."""
import argparse
import sys

from . import __version__, doctor, seeds
from .checks import CHECKS
from .online_safety import CHECKS as OS_CHECKS, SEEDS as OS_SEEDS
from . import cc_lab
from .cc_checks import CHECKS as CC_CHECKS
from . import soc_lab
from . import ai_everyone, data_analysis, grc, it_support, it_support2, office

ALL_SEEDS = {**seeds.SEEDS, **OS_SEEDS, **cc_lab.SEEDS, **soc_lab.SEEDS, **ai_everyone.SEEDS, **office.SEEDS, **it_support.SEEDS, **it_support2.SEEDS, **grc.SEEDS, **data_analysis.SEEDS}
ALL_CHECKS = {**CHECKS, **OS_CHECKS, **CC_CHECKS, **soc_lab.CHECKS, **ai_everyone.CHECKS, **office.CHECKS, **it_support.CHECKS, **it_support2.CHECKS, **grc.CHECKS, **data_analysis.CHECKS}
from .paths import lil_home

PLANNED = "This check is not in this Lab Kit version yet. Your tutor reviews this Mission by hand."


def run_check(name) -> int:
    fn = ALL_CHECKS.get(name)
    if fn is None:
        print(PLANNED)
        return 0
    rep = fn()
    print(rep.render())
    if rep.passed:
        from .taskcode import footer
        print("\n" + footer(name))
    return 0 if rep.passed else 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="lil-check", description="LIL Lab Kit checker (offline).")
    p.add_argument("--version", action="version", version=f"lil-check {__version__}")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("setup", help="create your LIL folder")
    sub.add_parser("doctor", help="check this machine against the LIL minimum")
    lg = sub.add_parser("login", help="save your lab key (from your LIL account) so passed labs give a task code")
    lg.add_argument("key")
    s = sub.add_parser("seed", help="create practice files for a week")
    s.add_argument("lab", choices=sorted(ALL_SEEDS))
    sc = sub.add_parser("setup-check", help="check the tools a course needs are installed")
    sc.add_argument("course", help="digital-essentials, online-safety, computing-core or security-operations")
    st = sub.add_parser("sigma-test", help="test Sigma rules against JSONL events")
    st.add_argument("rule", nargs="?", help="rule file (.yml)")
    st.add_argument("--positive", help="JSONL events the rule must match")
    st.add_argument("--negative", help="JSONL events the rule must not match")
    st.add_argument("--all", metavar="REPO", help="test every rules/**/*.yml with tests/<rule>/positive.jsonl and negative.jsonl")
    sv = sub.add_parser("soc-view", help="print JSONL events as readable lines")
    sv.add_argument("file")
    sv.add_argument("--id", type=int, help="only this EventID")
    sv.add_argument("--contains", help="only lines containing this text")
    sv.add_argument("--limit", type=int, default=50)
    stree = sub.add_parser("soc-tree", help="print a Sysmon process tree from a ProcessGuid")
    stree.add_argument("file")
    stree.add_argument("guid")
    b = sub.add_parser("busy", help="practice: keep one CPU core busy for 60 seconds")
    b.add_argument("--memory", action="store_true", help="also hold about 500 MB of memory")
    sub.add_parser("api", help="practice courier API on 127.0.0.1:8765")
    sub.add_parser("vulnapp", help="practice vulnerable app on 127.0.0.1:8766 (runs your CC/W09/vulnapp.py)")
    rs = sub.add_parser("reset", help="move a week's folder to <week>-old and create fresh practice files")
    rs.add_argument("lab", choices=sorted(ALL_SEEDS))
    p.epilog = "To check a lab: lil-check <lab>, for example lil-check w02-m1 or lil-check os-w01-m1."
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "ai-bigram":
        return ai_everyone.bigram_cli(argv[1:])
    if argv and argv[0] == "its-sysinfo":
        return it_support.sysinfo_cli(argv[1:])
    if argv and not argv[0].startswith("-") and argv[0] not in sub.choices:
        return run_check(argv[0])
    a = p.parse_args(argv)

    if a.cmd == "setup":
        lil_home().mkdir(parents=True, exist_ok=True)
        print(f"Your LIL folder: {lil_home()}")
        return 0
    if a.cmd == "login":
        from .taskcode import login
        msg = login(a.key)
        print(msg)
        return 0 if msg.startswith("Lab key saved") else 2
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
    if a.cmd == "sigma-test":
        from pathlib import Path
        from . import sigma
        jobs = []
        if a.all:
            repo = Path(a.all)
            for rule in sorted(repo.glob("rules/**/*.yml")):
                t = repo / "tests" / rule.stem
                jobs.append((rule, t / "positive.jsonl", t / "negative.jsonl"))
        elif a.rule:
            jobs.append((Path(a.rule), Path(a.positive) if a.positive else None, Path(a.negative) if a.negative else None))
        else:
            print("Give a rule file, or --all REPO")
            return 2
        failed = 0
        for rule, pos, neg in jobs:
            try:
                for p in (pos, neg):
                    if p is not None and not p.exists():
                        raise sigma.SigmaError(f"missing test file {p}")
                lines, ok = sigma.test(rule, pos, neg)
            except (sigma.SigmaError, OSError) as e:
                lines, ok = [f"Rule: {rule}", f"  ERROR  {e}", "  Result: NOT YET"], False
            print("\n".join(lines))
            failed += not ok
        print(f"\n{len(jobs) - failed}/{len(jobs)} rule(s) passed")
        return 1 if failed else 0
    if a.cmd == "soc-view":
        return soc_lab.view(a.file, a.id, a.contains, a.limit)
    if a.cmd == "soc-tree":
        return soc_lab.tree(a.file, a.guid)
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

class Report:
    """Collects pass/fail lines and prints them plainly."""

    def __init__(self, title: str):
        self.title = title
        self.items = []

    def check(self, ok: bool, text: str, hint: str = ""):
        self.items.append((bool(ok), text, hint))
        return ok

    def info(self, text: str):
        self.items.append((None, text, ""))

    @property
    def passed(self) -> bool:
        return all(ok is not False for ok, _, _ in self.items)

    def render(self) -> str:
        lines = [self.title, ""]
        for ok, text, hint in self.items:
            mark = "  info" if ok is None else ("  PASS" if ok else "  FAIL")
            lines.append(f"{mark}  {text}")
            if hint and ok is False:
                lines.append(f"        how to fix: {hint}")
        done = sum(1 for ok, _, _ in self.items if ok)
        total = sum(1 for ok, _, _ in self.items if ok is not None)
        lines += ["", f"Result: {'PASSED' if self.passed else 'NOT YET'} ({done}/{total} checks)"]
        return "\n".join(lines)

#!/usr/bin/env python3
"""Build LIL Lab Kit packages into dist/.

Usage: build_labkit.py [--python-embed path/to/python-X.Y.Z-embed-amd64.zip]

Outputs:
  dist/lil-check.pyz                       the checker as one file (needs Python 3.10+)
  dist/lil-labkit-<v>-ubuntu.tar.gz         pyz + install.sh (uses the system python3)
  dist/lil-labkit-<v>-windows-x64.zip       pyz inside Python's official embeddable package + install.cmd/ps1
  dist/SHA256SUMS                           hashes of the packages
Each package also contains its own SHA256SUMS and kit.json, checked by the installer.
"""
import hashlib
import io
import json
import shutil
import sys
import tarfile
import zipapp
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "labkits/lil-check"
INST = ROOT / "labkits/installers"
DIST = ROOT / "dist"
FIXED = (2026, 1, 1, 0, 0, 0)


def version():
    for line in (SRC / "lilcheck/__init__.py").read_text().splitlines():
        if line.startswith("__version__"):
            return line.split('"')[1]
    raise SystemExit("no version")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_pyz() -> bytes:
    stage = DIST / "pyz-src"
    shutil.rmtree(stage, ignore_errors=True)
    shutil.copytree(SRC / "lilcheck", stage / "lilcheck", ignore=shutil.ignore_patterns("__pycache__"))
    out = DIST / "lil-check.pyz"
    zipapp.create_archive(stage, out, main="lilcheck.cli:main")
    shutil.rmtree(stage)
    return out.read_bytes()


def sums(files: dict) -> bytes:
    return "".join(f"{sha(d)}  {n}\n" for n, d in sorted(files.items()) if "/" not in n).encode()


def kit_json(v, pyz, target):
    return json.dumps({"name": "lil-labkit", "version": v, "target": target, "lil-check.pyz": sha(pyz)}, indent=1).encode()


def ubuntu(v, pyz):
    files = {"lil-check.pyz": pyz, "kit.json": kit_json(v, pyz, "ubuntu"),
             "install.sh": (INST / "install.sh").read_bytes()}
    files["SHA256SUMS"] = sums(files)
    out = DIST / f"lil-labkit-{v}-ubuntu.tar.gz"
    top = f"lil-labkit-{v}"
    with tarfile.open(out, "w:gz") as t:
        for name, data in sorted(files.items()):
            info = tarfile.TarInfo(f"{top}/{name}")
            info.size, info.mtime = len(data), 1767225600
            info.mode = 0o755 if name == "install.sh" else 0o644
            t.addfile(info, io.BytesIO(data))
    return out


def windows(v, pyz, embed: Path):
    py = {}
    with zipfile.ZipFile(embed) as z:
        for n in z.namelist():
            if not n.endswith("/"):
                py[n] = z.read(n)
    pth = [n for n in py if n.endswith("._pth")]
    if len(pth) != 1:
        raise SystemExit("embeddable package has no single ._pth file")
    # The embeddable Python only searches paths listed in its ._pth file: add the checker.
    py[pth[0]] = py[pth[0]].rstrip(b"\r\n") + b"\r\nlil-check.pyz\r\n"
    py["lil-check.pyz"] = pyz
    files = {"kit.json": kit_json(v, pyz, "windows-x64"),
             "install.ps1": (INST / "install.ps1").read_bytes(),
             "install.cmd": (INST / "install.cmd").read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"),
             "lil-check.cmd": (INST / "lil-check.cmd").read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")}
    files["SHA256SUMS"] = sums(files)
    out = DIST / f"lil-labkit-{v}-windows-x64.zip"
    top = f"lil-labkit-{v}"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(files.items()) + sorted((f"python/{n}", d) for n, d in py.items()):
            z.writestr(zipfile.ZipInfo(f"{top}/{name}", date_time=FIXED), data, zipfile.ZIP_DEFLATED)
    return out


def main():
    args = sys.argv[1:]
    embed = Path(args[args.index("--python-embed") + 1]) if "--python-embed" in args else None
    shutil.rmtree(DIST, ignore_errors=True)
    DIST.mkdir()
    v = version()
    pyz = build_pyz()
    outs = [DIST / "lil-check.pyz", ubuntu(v, pyz)]
    if embed:
        outs.append(windows(v, pyz, embed))
    (DIST / "SHA256SUMS").write_text("".join(f"{sha(p.read_bytes())}  {p.name}\n" for p in outs))
    for p in outs:
        print(f"{p.name}  {p.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())

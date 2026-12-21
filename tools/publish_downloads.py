#!/usr/bin/env python3
"""Prepare Lab Kit files for https://legasinstitute.com/downloads/.

Copies each versioned package, adds stable "latest" names that course instructions link to
(lil-labkit-windows-x64.zip, lil-labkit-ubuntu.tar.gz), and writes SHA256SUMS and downloads.json
(used by tools/build_site.py for the Set up page).
Usage: publish_downloads.py <dist dir> <output dir>
"""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(src, dst):
    src, dst = Path(src), Path(dst)
    dst.mkdir(parents=True, exist_ok=True)
    files, version = [], None
    for p in sorted(src.glob("lil-labkit-*")):
        m = re.match(r"lil-labkit-([0-9.]+)-(windows-x64\.zip|ubuntu\.tar\.gz)$", p.name)
        if not m:
            continue
        version, tail = m.group(1), m.group(2)
        kind = tail.split(".")[0]
        stable = f"lil-labkit-{tail}"
        shutil.copy(p, dst / p.name)
        shutil.copy(p, dst / stable)
        files.append({"kind": kind, "name": stable, "versioned": p.name, "sha256": sha(p),
                      "size_mb": round(p.stat().st_size / 1e6, 1)})
    if len(files) != 2:
        sys.exit(f"expected a Windows and a Linux kit in {src}, found {[f['name'] for f in files]}")
    (dst / "SHA256SUMS").write_text("".join(f"{f['sha256']}  {n}\n" for f in files for n in (f["name"], f["versioned"])))
    (dst / "downloads.json").write_text(json.dumps({"version": version, "files": files}, indent=1))
    print(f"downloads ready: Lab Kit {version}: " + ", ".join(f"{f['name']} {f['size_mb']} MB" for f in files))


if __name__ == "__main__":
    main(*sys.argv[1:3])

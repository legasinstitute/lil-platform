"""Machine report against the LIL Workstation minimum (Digital Essentials week 1)."""
import ctypes
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys

from .paths import lil_home
from .report import Report

MIN_RAM_GB = 4
MIN_FREE_GB = 20


def ram_bytes():
    system = platform.system()
    try:
        if system == "Linux":
            with open("/proc/meminfo") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        return int(line.split()[1]) * 1024
        if system == "Windows":
            class MEMSTATUS(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            m = MEMSTATUS()
            m.dwLength = ctypes.sizeof(MEMSTATUS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.ullTotalPhys
        if system == "Darwin":
            return int(subprocess.check_output(["sysctl", "-n", "hw.memsize"]).strip())
    except Exception:
        return None
    return None


def kit_integrity():
    """(ok, message). Compares the installed checker with the hash recorded in kit.json at build time."""
    here = Path(__file__).resolve()
    pyz = next((p for p in here.parents if p.suffix == ".pyz"), None)
    if pyz is None:
        return None, "Kit check: running from source, not an installed kit."
    for d in (pyz.parent, pyz.parent.parent):
        kit = d / "kit.json"
        if kit.is_file():
            meta = json.loads(kit.read_text(encoding="utf-8"))
            ok = hashlib.sha256(pyz.read_bytes()).hexdigest() == meta.get("lil-check.pyz")
            return ok, f"Kit files intact (lil-labkit {meta.get('version')}, {meta.get('target')})"
    return False, "Kit files intact (kit.json not found)"


def run() -> Report:
    r = Report("LIL Workstation doctor")
    r.info(f"System: {platform.system()} {platform.release()} ({platform.machine()})")
    r.info(f"Python: {sys.version.split()[0]}")
    ram = ram_bytes()
    if ram is None:
        r.info("Memory: could not be read on this system; check it by hand (week 1).")
    else:
        gb = ram / 1024 ** 3
        # Machines sold as 4 GB report slightly less once firmware reserves memory.
        r.check(gb >= MIN_RAM_GB * 0.9, f"Memory {gb:.1f} GB (minimum {MIN_RAM_GB} GB)",
                "add memory or use another machine; see week 1, mission 1")
    home = lil_home()
    target = home if home.exists() else home.parent if home.parent.exists() else home.anchor or "/"
    free = shutil.disk_usage(target).free / 1024 ** 3
    r.check(free >= MIN_FREE_GB, f"Free disk space {free:.0f} GB (minimum {MIN_FREE_GB} GB)",
            "delete or move large files, then empty the Recycle Bin or Trash")
    r.check(home.exists(), f"LIL folder exists: {home}", "run: lil-check setup")
    ok, msg = kit_integrity()
    if ok is None:
        r.info(msg)
    else:
        r.check(ok, msg, "reinstall the Lab Kit downloaded from LIL")
    return r

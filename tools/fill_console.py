#!/usr/bin/env python3
"""Run the commands that a lesson prints, as an ordinary user, and put the real output under them.

Usage (as root): sudo python3 tools/fill_console.py LESSON_DIR [...] [--check]
The commands run in the clean machine of tools/lab_machine.sh, never on your own computer.

In en.md, a ```console block holds what a learner sees: lines that start with "$ " are typed, lines that start with "> "
continue the command above, everything else is output and is replaced. All blocks of the lessons given share one login
session in order, like a learner who works through the chapter. A block that starts with ```console example is left
alone: use it for programs that need a keyboard (nano, less, man) and say in the text what the learner should see.

Files that the lesson says to save (see tools/test_labs.py) are NOT written for you: the lesson must show the learner how
to make them, so a missing step shows up here as an error. --check runs everything and changes nothing.
A command that is meant to fail ends with "   # fails" (or "   # differs" for diff): the comment stays in the book. Any other failure stops the run.
"""
import argparse
import fcntl
import os
import pty
import re
import select
import struct
import subprocess
import sys
import termios
import time
from pathlib import Path

BLOCK = re.compile(r"(?ms)^```console[ ]*\n(.*?)^```[ ]*$")
SAVE = re.compile(r"(?ms)^Save this as `([^`\n]+)`:\n\n```\w*\n(.*?)^```\s*?$")
END = "__LIL_END__"



class Shell:
    def __init__(self, pid, user):
        enter = ["nsenter", "-t", str(pid), "-a"]
        make = (f"id {user} >/dev/null 2>&1 || {{ useradd -m -s /bin/bash -c 'Ama Kamara' -G sudo,adm {user}; "
                f"echo '{user} ALL=(ALL) NOPASSWD:ALL' >> /etc/sudoers; }}")
        subprocess.run(enter + ["sh", "-c", make], check=True)
        # A real terminal, so that ls makes columns and the shell has the aliases and messages a learner sees.
        self.fd, slave = pty.openpty()
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 90, 0, 0))
        env = ["env", "-i", "TERM=dumb", "PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"]
        self.p = subprocess.Popen(enter + env + ["su", "-l", user, "-s", "/bin/bash"], stdin=slave, stdout=slave, stderr=slave, start_new_session=True)
        os.close(slave)
        self.buf = ""
        self.send("stty -echo -onlcr; PS1= PS2= PROMPT_COMMAND=; bind 'set enable-bracketed-paste off' 2>/dev/null; set +o emacs; "
                  "export LANG=C.UTF-8 PAGER=cat GIT_PAGER=cat SYSTEMD_PAGER=cat; unset LS_COLORS; __s() { return $1; }; echo READY$((1+1))")
        self.until("READY2\n")

    def send(self, text):
        os.write(self.fd, (text + "\n").encode())

    def until(self, mark, seconds=120):
        end = time.time() + seconds
        while mark not in self.buf:
            if not select.select([self.fd], [], [], max(0, end - time.time()))[0]:
                sys.exit(f"no answer for {seconds} seconds. Last output:\n{self.buf[-2000:]}")
            self.buf += os.read(self.fd, 65536).decode("utf-8", "replace").replace("\r", "")
        out, _, self.buf = self.buf.partition(mark)
        return out

    def run(self, cmd):
        """Type a command. Returns what it printed and its exit status. $? is given back to the next command."""
        # One group, so that the shell has read the end mark before the command starts. Otherwise ssh would swallow it.
        self.send("{ " + cmd + f"\n}}; __r=$?; printf '{END}%s\\n' $__r; __s $__r")
        out = self.until(END)
        status = self.until("\n")
        return out, int(status)


def commands(text):
    cur = []
    for line in text.splitlines():
        if line.startswith("$ "):
            if cur:
                yield cur
            cur = [line]
        elif cur and line.startswith("> ") or line == ">" and cur:
            cur.append(line)
    if cur:
        yield cur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lessons", nargs="+")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--user", default="ama")
    a = ap.parse_args()
    sh, bad, n = Shell(subprocess.run([str(Path(__file__).with_name("lab_machine.sh")), "up"], check=True, capture_output=True, text=True).stdout.strip(), a.user), [], 0
    for d in a.lessons:
        f = Path(d) / "en.md"
        text = f.read_text(encoding="utf-8")
        pos, out = 0, []
        events = sorted([(m.start(), "run", m) for m in BLOCK.finditer(text)] + [(m.start(), "save", m) for m in SAVE.finditer(text)], key=lambda e: e[0])
        for _, kind, m in events:
            if kind == "save":           # the learner types this in an editor, in the folder they are in
                sh.run(f"mkdir -p \"$(dirname '{m[1]}')\"; command cat > '{m[1]}' <<'LIL_FILE_END'\n{m[2]}LIL_FILE_END")
                continue
            new = []
            for c in commands(m[1]):
                typed = "\n".join(x[2:] for x in c)
                got, status = sh.run(typed)
                n += 1
                if (status != 0) != bool(re.search(r"#\s*(fails|differs)\s*$", c[-1])):
                    bad.append(f"{f}: status {status}: {typed}\n{got}")
                new.append("\n".join(c) + "\n" + "".join(x.expandtabs(8).rstrip() + "\n" for x in got.splitlines()))
            out += [text[pos:m.start()], "```console\n", "".join(new), "```"]
            pos = m.end()
        if not a.check:
            f.write_text("".join(out) + text[pos:], encoding="utf-8")
    print(f"{n} commands run, {len(bad)} unexpected results")
    if bad:
        sys.exit("\n".join(bad))


if __name__ == "__main__":
    main()

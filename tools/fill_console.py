#!/usr/bin/env python3
"""Run the commands that a lesson prints, as an ordinary user, and put the real output under them.

Usage (as root): sudo python3 tools/fill_console.py LESSON_DIR [...] [--check]
The commands run on the clean virtual machine of tools/lab_vm.sh, never on your own computer. A lesson may contain
"$ sudo reboot": the machine really starts again. --container uses the quicker tools/lab_machine.sh instead.

In en.md, a ```console block holds what a learner sees: lines that start with "$ " are typed, lines that start with "> "
continue the command above, everything else is output and is replaced. All blocks of the lessons given share one login
session in order, like a learner who works through the chapter. A block that starts with ```console example is left
alone: use it for programs that need a keyboard (nano, less, man) and say in the text what the learner should see.

A file that the lesson introduces with "Save this as `NAME`:" is written into the current folder, as a learner does in an editor. --check runs everything and changes nothing.
A command that does not end within LAB_LIMIT seconds (1500) is interrupted, and the run goes on. The file is saved after each block.
A command that is meant to fail ends with "   # fails" (or "   # differs" for diff): the comment stays in the book. Any other failure stops the run.
"""
import argparse
import codecs
import os
import pty
import re
import select
import socket
import subprocess
import sys
import time
from pathlib import Path

REBOOT = re.compile(r"(?:^|; )sudo (systemctl )?reboot$|sysrq-trigger$")
BLOCK = re.compile(r"(?ms)^```console[ ]*\n(.*?)^```[ ]*$")
SAVE = re.compile(r"(?ms)^Save this as `([^`\n]+)`:\n\n```\w*\n(.*?)^```\s*?$")
END = "__LIL_END__"
LIMIT = int(os.environ.get("LAB_LIMIT", "1500"))      # seconds for one command; installing all updates takes a while
COLOUR = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")



class Shell:
    """A terminal in which ama is signed in on a freshly started machine."""

    def __init__(self, vm):
        self.vm, self.buf, self.decode = vm, "", codecs.getincrementaldecoder("utf-8")("replace").decode
        tool = str(Path(__file__).with_name("lab_vm.sh" if vm else "lab_machine.sh"))
        where = subprocess.run([tool, "up"], check=True, capture_output=True, text=True).stdout.strip().splitlines()[-1]
        if vm:
            self.sock = socket.socket(socket.AF_UNIX)
            self.sock.connect(where)
            self.fd = self.sock.fileno()
            self.until("ama@kfl-lab01:~$ ", 400)
            time.sleep(45)      # let the machine finish starting, so that load and processor show only the lesson
        else:
            self.container(where)
        self.prepare()

    def container(self, pid, user="ama"):
        enter = ["nsenter", "-t", pid, "-a"]
        make = (f"id {user} >/dev/null 2>&1 || {{ useradd -m -s /bin/bash -c 'Ama Kamara' -G sudo,adm {user}; "
                f"echo '{user} ALL=(ALL) NOPASSWD:ALL' >> /etc/sudoers; }}")
        subprocess.run(enter + ["sh", "-c", make], check=True)
        # A real terminal, so that ls makes columns and the shell has the aliases and messages a learner sees.
        self.fd, slave = pty.openpty()
        env = ["env", "-i", "TERM=dumb", "PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"]
        self.p = subprocess.Popen(enter + env + ["su", "-l", user, "-s", "/bin/bash"], stdin=slave, stdout=slave, stderr=slave, start_new_session=True)
        os.close(slave)

    def prepare(self):
        # A machine that has just started may answer late, or start the sign-in once more. So ask until it answers.
        for _ in range(6):
            self.send("stty -echo -onlcr cols 90 rows 50; PS1= PS2= PROMPT_COMMAND=; bind 'set enable-bracketed-paste off' 2>/dev/null; set +o emacs; "
                      "export LANG=C.UTF-8 PAGER=cat GIT_PAGER=cat SYSTEMD_PAGER=cat; unset LS_COLORS; __s() { return $1; }; echo READY$((1+1))")
            if self.until("READY2\n", 40, must=False) is not None:
                time.sleep(1)
                self.send("echo CLEAN$((1+1))")
                self.until("CLEAN2\n")
                return
        sys.exit(f"the machine does not answer:\n{self.buf[-1000:]}")

    def reboot(self, cmd):
        """The machine starts again, and the learner signs in again: an empty shell in the home folder."""
        if not self.vm:
            sys.exit("A lesson with a reboot needs the full machine: leave out --container.")
        self.send(cmd)
        self.until("ama@kfl-lab01:~$ ", 400)
        time.sleep(20)
        self.prepare()

    def send(self, text):
        os.write(self.fd, (text + "\n").encode())

    def until(self, mark, seconds=300, must=True):
        end = time.time() + seconds
        while mark not in self.buf:
            if not select.select([self.fd], [], [], max(0, end - time.time()))[0]:
                if not must:
                    return None
                sys.exit(f"no answer for {seconds} seconds. Last output:\n{self.buf[-2000:]}")
            self.buf += self.decode(os.read(self.fd, 65536))
        out, _, self.buf = self.buf.partition(mark)
        return out

    def run(self, cmd):
        """Type a command. Returns what it printed and its exit status. $? is given back to the next command."""
        # One group, so that the shell has read the end mark before the command starts. Otherwise ssh would swallow it.
        self.send("{ " + cmd + f"\n}}; __r=$?; printf '{END}%s\\n' $__r; __s $__r")
        out = self.until(END, LIMIT, must=False)
        if out is None:                 # it hangs, probably at a question: end it like a learner would, and go on
            out, self.buf = self.buf, ""
            os.write(self.fd, b"\x03")
            time.sleep(3)
            self.send(f"\nprintf '{END}%s\\n' 130")
            self.until(END)
            self.until("\n")
            return COLOUR.sub("", out) + f"(no end after {LIMIT} seconds)\n", 130
        status = self.until("\n")
        out = COLOUR.sub("", out)
        return "".join(on_screen(x) + "\n" for x in out.removesuffix("\n").split("\n")) if "\r" in out else out, int(status)


def on_screen(line):
    """What is left of a line that wrote over itself, for example a progress counter in per cent."""
    seen = []
    for part in line.split("\r"):
        seen[:len(part)] = part
    return "".join(seen).rstrip()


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
    ap.add_argument("--progress", action="store_true", help="say what is being run")
    ap.add_argument("--container", action="store_true", help="quicker, but without a kernel, disks and limits of its own")
    a = ap.parse_args()
    sh, bad, n = Shell(not a.container), [], 0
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
                if REBOOT.search(typed):
                    sh.reboot(typed)
                    n += 1
                    new.append(c[0] + "\n")
                    continue
                if a.progress:
                    print(time.strftime("%H:%M:%S"), typed[:110].replace("\n", " "), file=sys.stderr, flush=True)
                got, status = sh.run(typed)
                n += 1
                if (status != 0) != bool(re.search(r"#\s*(fails|differs)\s*$", c[-1])):
                    bad.append(f"{f}: status {status}: {typed}\n{got}")
                new.append("\n".join(c) + "\n" + "".join(x.expandtabs(8).rstrip() + "\n" for x in got.splitlines()))
            out += [text[pos:m.start()], "```console\n", "".join(new), "```"]
            pos = m.end()
            if not a.check:              # after each block, so that a run that breaks off is not lost
                f.write_text("".join(out) + text[pos:], encoding="utf-8")
        if not a.check:
            f.write_text("".join(out) + text[pos:], encoding="utf-8")
    print(f"{n} commands run, {len(bad)} unexpected results")
    if bad:
        sys.exit("\n".join(bad))


if __name__ == "__main__":
    main()

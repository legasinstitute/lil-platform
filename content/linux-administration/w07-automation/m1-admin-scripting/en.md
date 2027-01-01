---
id: m1-admin-scripting
lang: en
title: "Scripting for administration"
minutes: 480
outcomes:
  - "Write scripts that stop at the right moment, clean up after themselves and say clearly what went wrong."
  - "Handle options, input and file names with spaces without surprises."
  - "Make a script safe to run twice, and safe to run twice at the same time."
  - "Test a script automatically, the bad cases first."
  - "Build two finished tools: people from a list, and a cleaner that never deletes the wrong thing."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** The script that worked for two years

For two years a small script cleaned up our export folder every night. On Tuesday somebody renamed the folder. The script changed into a folder that no longer existed, did not notice, stayed where it was, and deleted everything there. "There" was the home folder of the backup.

I have attached it. It has three lines:

```bash
cd /srv/export
rm -rf *
echo "cleaned"
```

It wrote "cleaned" into the log, in good order.

Nobody was careless. The script did exactly what it said. I want you to learn how to write scripts that may run alone at night, when nobody is watching: scripts that **stop** when something is strange, and that tell the truth.

## Before you begin

You need the chapters before this one. You have written many scripts already; now you learn what makes them reliable. Work in six sittings of about eighty minutes.

```console
$ mkdir -p ~/lil/linux/w07/scripts && cd ~/lil/linux/w07/scripts
$ bash --version | head -1; shellcheck --version | sed -n 2p
GNU bash, version 5.2.21(1)-release (x86_64-pc-linux-gnu)
version: 0.9.0
```

If `shellcheck` is missing: `sudo apt install shellcheck`.

## Concept

### 1. A new colleague on the night shift

Imagine that you give the work to a person who does **exactly** what you write, never asks, and is alone in the building. What must be on the paper?

| On the paper | In the script |
|---|---|
| "If the door is locked, go home. Do not climb through the window." | stop at the first fault |
| "Look first whether you are in the right building." | check the conditions |
| "Write down what you did, and when." | log |
| "If somebody else is already working on it, leave." | a lock |
| "Take your tools with you when you go, even if you stop halfway." | clean up with `trap` |
| "Tell the boss whether it worked." | exit status |

Six sentences. The three-line script has none of them.

### 2. Three kinds of ending

| Status | Means | Who listens |
|---|---|---|
| 0 | everything done | cron, systemd, other scripts, monitoring |
| 1 | it did not work, or a person must look | the same |
| 2 | you used me wrongly | whoever typed it |

A script that says "0" although something failed **lies**, and everything that relies on it lies with it.

### 3. Say it in the right channel

| Channel | For | Goes to |
|---|---|---|
| standard output | the result | the next program, a file |
| standard error (`>&2`) | complaints, progress | the screen, the log |
| the journal (`logger`) | what happened, for later | `journalctl` |

So `report.sh > report.txt` gives a clean file, and the complaints still reach your eyes.

## Watch it done

Sorie takes the three lines and lets the accident happen again, in a sandbox:

```console
$ mkdir -p sandbox/export sandbox/backup && touch sandbox/export/{a,b}.csv sandbox/backup/{monday,tuesday}.tar
$ printf 'cd %s/sandbox/exports\nrm -rf -- *\necho "cleaned"\n' "$PWD" > night.sh
$ (cd sandbox/backup && bash ../../night.sh); echo "status $?"; ls sandbox/backup
../../night.sh: line 1: cd: /home/ama/lil/linux/w07/scripts/sandbox/exports: No such file or directory
cleaned
status 0
```

"The folder is called `export`, and the script says `exports`. `cd` complained, and the script went on **in the wrong place**. And the status is 0. Now one line at the top:"

```console
$ touch sandbox/backup/{monday,tuesday}.tar; sed -i '1i set -euo pipefail' night.sh
$ (cd sandbox/backup && bash ../../night.sh); echo "status $?"; ls sandbox/backup
../../night.sh: line 2: cd: /home/ama/lil/linux/w07/scripts/sandbox/exports: No such file or directory
status 1
monday.tar  tuesday.tar
```

"It stopped at `cd`, and the backup lives. One line. But I am not satisfied. Why does it change the folder at all? If I **name** what I want to delete, I cannot be in the wrong place:"

```console
$ printf 'set -euo pipefail\ndir=${1:?which folder?}\n[ -d "$dir" ] || { echo "no folder $dir" >&2; exit 1; }\nfind "$dir" -mindepth 1 -maxdepth 1 -name "*.csv" -print -delete\n' > night2.sh
$ bash night2.sh sandbox/exports; echo "status $?"; bash night2.sh sandbox/export; echo "status $?"; bash night2.sh   # fails
no folder sandbox/exports
status 1
sandbox/export/a.csv
sandbox/export/b.csv
status 0
night2.sh: line 2: 1: which folder?
```

"No `cd`, no `*`, only files that look like exports, and it **says** what it deletes. That is the difference between a script that works and one that I let run at night."

## Lab

### Part A. Stop at the right moment (sitting 1)

**A1. The three words at the top.**

```console
$ printf 'false\necho "I go on"\n' > t1.sh; bash t1.sh; bash -e t1.sh; echo "status $?"
I go on
status 1
$ printf 'echo "deleting /srv/$FOLDRE/tmp"\n' > t2.sh; bash t2.sh; bash -u t2.sh; echo "status $?"
deleting /srv//tmp
t2.sh: line 1: FOLDRE: unbound variable
status 1
$ printf 'cat no-such-file | wc -l\necho "status $?"\n' > t3.sh; bash t3.sh; bash -o pipefail t3.sh
cat: no-such-file: No such file or directory
0
status 0
cat: no-such-file: No such file or directory
0
status 1
```

| Word | Prevents |
|---|---|
| `-e` | going on after a fault |
| `-u` | an empty name because of a typing mistake. Imagine `rm -r "$FOLDRE/"` |
| `-o pipefail` | hiding a fault in the middle of a pipe |

All three together: `set -euo pipefail`, line two of every script.

**A2. Where `-e` does not help.** It is a seat belt and not a driver. In these places it is **switched off**, on purpose:

```console
$ cat > t4.sh <<'END'
> set -euo pipefail
> work() { echo "step 1"; false; echo "step 2 although step 1 failed"; }
> if work; then echo "the function says: fine"; fi
> work || true
> local_trap() { local x=$(false); echo "after local: still alive"; }
> local_trap
> x=$(false); echo "never reached"
> END
$ bash t4.sh; echo "status $?"
step 1
step 2 although step 1 failed
the function says: fine
step 1
step 2 although step 1 failed
after local: still alive
status 1
```

| Place | What happens | Do |
|---|---|---|
| inside `if`, `while`, `&&`, `\|\|` | `-e` sleeps, also in the function that is called there | check the important steps yourself: `step \|\| return 1` |
| `local x=$(command)` | the status of `local` counts, and it is 0 | two lines: `local x; x=$(command)` |
| a pipe with `head` or `grep -q` at the end | the writer is cut off, `pipefail` sees a fault | `grep -c`, or read everything |

**A3. Say who, what, where.** Compare the two messages at three in the night:

```console
$ cat > say.sh <<'END'
> #!/usr/bin/env bash
> set -euo pipefail
> me=$(basename "$0")
> die()  { echo "$me: $*" >&2; exit 1; }
> note() { echo "$(date +%T) $*" >&2; }
> conf=${1:?"usage: $me CONFIG-FILE"}
> [ -r "$conf" ] || die "cannot read the settings $conf. Is the path right? Who am I: $(id -un)"
> note "settings from $conf"
> END
$ bash say.sh /etc/kfl/nothing.conf   # fails
say.sh: cannot read the settings /etc/kfl/nothing.conf. Is the path right? Who am I: ama
$ bash say.sh   # fails
say.sh: line 6: 1: usage: say.sh CONFIG-FILE
$ bash say.sh /etc/hostname
17:00:46 settings from /etc/hostname
```

A good message says **what** was wanted, **what** is missing, and **what to do next**.

**A4. The line on which it broke.** For long scripts:

```console
$ printf '%s\n' '#!/usr/bin/env bash' 'set -Eeuo pipefail' "trap 'echo \"stopped in line \$LINENO: \$BASH_COMMAND\" >&2' ERR" 'echo one' 'cp /no/such/file /tmp/' 'echo two' > t5.sh; bash t5.sh   # fails
one
cp: cannot stat '/no/such/file': No such file or directory
stopped in line 5: cp /no/such/file /tmp/
```

`ERR` is called at every fault that `-e` sees. The large `-E` takes it into functions as well. For searching: `bash -x script` prints each line before it is done.

**Try it yourself, round 1.** What does each of these print, and with which status does it end? Decide first, then type.

1. `bash -euc 'x=5; [ "$x" -gt 9 ] && echo large; echo done'`
2. `bash -euc 'count=$(grep -c root /no/file); echo "$count"'`
3. `bash -euc '((n=0)); echo here'`

**Answers.**

```console
$ bash -euc 'x=5; [ "$x" -gt 9 ] && echo large; echo done'; echo "status $?"
done
status 0
$ bash -euc 'count=$(grep -c root /no/file); echo "$count"'; echo "status $?"
grep: /no/file: No such file or directory
status 2
$ bash -euc '((n=0)); echo here'; echo "status $?"
status 1
```

1: `done`, 0. The left side of `&&` may fail. (But if this line were the **last** one, the script would end with 1!) 2: it stops. 3: it stops, although nothing is wrong: `((...))` counts a result of 0 as "false". Write `n=0`, or `n=$((n + 1))`. This one has cost many people an evening.

### Part B. What comes in (sitting 2)

**B1. File names are wild.** Spaces, dashes, stars, even line breaks are allowed:

```console
$ mkdir -p wild && touch "wild/price list.txt" "wild/-rf" "wild/a*b" $'wild/two\nlines'
$ for f in $(ls wild); do echo "[$f]"; done
[-rf]
[a*b]
[price]
[list.txt]
[two]
[lines]
$ for f in wild/*; do echo "[$f]"; done
[wild/-rf]
[wild/a*b]
[wild/price list.txt]
[wild/two
lines]
$ find wild -type f -print0 | while IFS= read -r -d '' f; do printf '%q\n' "$f"; done
wild/a\*b
wild/-rf
wild/price\ list.txt
$'wild/two\nlines'
```

Four files, and the first loop sees six pieces. Three rules, and you are safe for ever:

1. **Quotes round every `$`:** `"$f"`.
2. **Never loop over `ls`.** Use `for f in folder/*`, or `find ... -print0` with `read -d ''`.
3. `--` before names from outside: `rm -- "$f"`. Then `-rf` is a name and not an option.

**B2. Lists belong into arrays.**

```console
$ files=("price list.txt" "stock.csv"); files+=("new one.txt"); echo "${#files[@]} files"; printf '<%s>\n' "${files[@]}"
3 files
<price list.txt>
<stock.csv>
<new one.txt>
$ options=(--human-readable --max-depth=0); [ -t 1 ] && options+=(--total); du "${options[@]}" wild | tail -1
4.0K    total
```

`"${files[@]}"`, with quotes and `@`, gives each piece as one word, whatever is inside.

**B3. Options, as with every other command.**

Save this as `greet.sh`:

```bash
#!/usr/bin/env bash
# file: greet.sh
# Shows how options are read.
# Usage: greet.sh [-n TIMES] [-u] [--dry-run] NAME...
set -euo pipefail
usage() { sed -n '4s/^# //p' "$0" >&2; exit 2; }
times=1 upper=no dry=no
while [ $# -gt 0 ]; do
  case $1 in
    -n) [ $# -ge 2 ] || usage; times=$2; shift 2 ;;
    -u) upper=yes; shift ;;
    --dry-run) dry=yes; shift ;;
    -h|--help) usage ;;
    --) shift; break ;;
    -*) echo "unknown option: $1" >&2; usage ;;
    *) break ;;
  esac
done
[ $# -gt 0 ] || usage
[[ $times =~ ^[1-9][0-9]?$ ]] || { echo "-n wants a number from 1 to 99, not '$times'" >&2; exit 2; }
for name in "$@"; do
  for ((i = 0; i < times; i++)); do
    text="Good morning, $name"
    [ "$upper" = no ] || text=${text^^}
    if [ "$dry" = yes ]; then echo "would say: $text"; else echo "$text"; fi
  done
done
```

```console
$ shellcheck greet.sh && bash greet.sh -n 2 "Ama Kamara" Musa; bash greet.sh -u --dry-run Fatu
Good morning, Ama Kamara
Good morning, Ama Kamara
Good morning, Musa
Good morning, Musa
would say: GOOD MORNING, FATU
$ bash greet.sh -n many Ama; echo "status $?"; bash greet.sh --loud Ama; echo "status $?"
-n wants a number from 1 to 99, not 'many'
status 2
unknown option: --loud
Usage: greet.sh [-n TIMES] [-u] [--dry-run] NAME...
status 2
```

**B4. Never trust what comes in.** What do you allow? Say it with a pattern, and refuse the rest:

```console
$ ok_name() { [[ $1 =~ ^[a-z][a-z0-9-]{1,30}$ ]]; }
$ for n in ama 'x; rm -rf /' Ama ../etc a; do ok_name "$n" && echo "yes: $n" || echo "no:  $n"; done
yes: ama
no:  x; rm -rf /
no:  Ama
no:  ../etc
no:  a
$ under() { case $(realpath -m -- "$1") in "$(realpath -m -- "$2")"/*) return 0 ;; *) return 1 ;; esac; }
$ under sandbox/export/a.csv sandbox && echo inside; under sandbox/../../../etc/passwd sandbox || echo "outside!"
inside
outside!
```

`realpath -m` untangles `..` and links. Use it for every path that somebody else gives you. **Never `eval`** with something from outside.

**B5. Read a table.** `IFS` is the separator, `-r` leaves backslashes alone:

```console
$ printf 'name;group;until\nama;sales;2027-12-31\nmusa;stock;\n\n# holiday\nfatu;sales;2027-06-30' > people.csv
$ tail -n +2 people.csv | while IFS=';' read -r name group until || [ -n "$name" ]; do case $name in ''|\#*) continue ;; esac; echo "$name -> $group, until ${until:-open end}"; done
ama -> sales, until 2027-12-31
musa -> stock, until open end
fatu -> sales, until 2027-06-30
```

`|| [ -n "$name" ]` also takes the last line if its end is missing, as here with `fatu`. Without it she would be forgotten, and nobody would know why.

**Try it yourself, round 2.** Write `count-lines.sh [-e ENDING] FOLDER`: for each file with this ending (without the option: `txt`) it prints the number of lines and the name, and at the end the sum. It must work for `wild`, must refuse a folder that does not exist, and must say "nothing found" with status 1 if there is no such file.

**One good answer:**

Save this as `count-lines.sh`:

```bash
#!/usr/bin/env bash
# file: count-lines.sh
# Usage: count-lines.sh [-e ENDING] FOLDER
set -euo pipefail
ending=txt
if [ "${1:-}" = -e ]; then ending=${2:?"-e wants an ending"}; shift 2; fi
dir=${1:?"usage: count-lines.sh [-e ENDING] FOLDER"}
[ -d "$dir" ] || { echo "no folder: $dir" >&2; exit 2; }
sum=0 found=0
while IFS= read -r -d '' f; do
  n=$(wc -l < "$f"); sum=$((sum + n)); found=$((found + 1))
  printf '%6d  %q\n' "$n" "$f"
done < <(find "$dir" -type f -name "*.$ending" -print0 | sort -z)
[ "$found" -gt 0 ] || { echo "nothing found: *.$ending in $dir" >&2; exit 1; }
printf '%6d  in %d file(s)\n' "$sum" "$found"
```

```console
$ shellcheck count-lines.sh && printf 'one\ntwo\n' > "wild/price list.txt"; bash count-lines.sh wild; bash count-lines.sh -e csv .
     2  wild/price\ list.txt
     2  in 1 file(s)
     5  ./people.csv
     5  in 1 file(s)
$ bash count-lines.sh -e doc wild; echo "status $?"; bash count-lines.sh nowhere; echo "status $?"
nothing found: *.doc in wild
status 1
no folder: nowhere
status 2
```

Look at `done < <(find ...)`. If you write `find ... | while`, the loop runs in a shell of its own, and `sum` is 0 at the end. A classic.

*A good place to stop.*

### Part C. Alone at night (sitting 3)

**C1. Clean up, whatever happens.**

```console
$ cat > tidy.sh <<'END'
> #!/usr/bin/env bash
> set -euo pipefail
> work=$(mktemp -d /tmp/kfl.XXXXXX)
> trap 'rm -rf "$work"; echo "cleaned up $work" >&2' EXIT
> echo "half done" > "$work/part"
> sleep "${1:-0}"
> false
> END
$ bash tidy.sh   # fails
cleaned up /tmp/kfl.rCh0gj
$ bash tidy.sh 30 & sleep 1; kill $!; wait; ls -d /tmp/kfl.* 2>&1   # fails
[1] 349
cleaned up /tmp/kfl.A8T1Es
ls: cannot access '/tmp/kfl.*': No such file or directory
```

`trap ... EXIT` runs at the end, after a fault, and after `kill`. Only `kill -9` and a power cut get past it. `mktemp` gives a name that nobody can guess: a fixed name such as `/tmp/export` can be prepared by somebody else.

**C2. Half files.** Others read while you write. So write beside it, and change the name at the end:

```console
$ (for i in 1 2 3 4; do echo "line $i"; sleep 0.3; done > slow.txt) & sleep 0.7; echo "a reader sees $(wc -l < slow.txt) lines"; wait
[1] 355
a reader sees 3 lines
$ (for i in 1 2 3 4; do echo "line $i"; sleep 0.3; done > slow.txt.new && mv slow.txt.new slow.txt) & sleep 0.7; echo "a reader sees $(wc -l < slow.txt) lines"; wait
[1] 363
a reader sees 4 lines
```

`mv` on the same disk is one single step. The reader sees the old file or the new one, and never half of it.

**C3. Only once at a time.** The nightly job takes longer than usual, and the next one starts:

```console
$ cat > once.sh <<'END'
> #!/usr/bin/env bash
> set -euo pipefail
> exec 9> /tmp/once.lock
> flock -n 9 || { echo "another one is already working" >&2; exit 1; }
> echo "working"; sleep 2; echo "finished"
> END
$ bash once.sh & sleep 0.5; bash once.sh; echo "second: status $?"; wait
[1] 372
working
another one is already working
second: status 1
finished
$ bash once.sh
working
finished
```

`flock` holds the lock as long as the program lives. If it dies, the lock is free. That is why it is better than a file "I am running", which is left lying about after a power cut. `flock -w 60` waits for up to a minute.

**C4. Try again, but not for ever.** Networks have hiccups:

```console
$ cat > retry.sh <<'END'
> # retry TIMES COMMAND...     waits 1, 2, 4, 8 ... seconds between the attempts
> retry() {
>   local max=$1 n=1 pause=1; shift
>   until "$@"; do
>     if [ "$n" -ge "$max" ]; then echo "failed $n times: $*" >&2; return 1; fi
>     echo "attempt $n failed, waiting $pause s" >&2; sleep "$pause"; n=$((n + 1)); pause=$((pause * 2))
>   done
> }
> END
$ . ./retry.sh; echo 0 > tries; flaky() { local n; n=$(($(cat tries) + 1)); echo $n > tries; [ $n -ge 3 ]; }
$ retry 5 flaky && echo "worked at attempt $(cat tries)"; retry 2 false   # fails
attempt 1 failed, waiting 1 s
attempt 2 failed, waiting 2 s
worked at attempt 3
attempt 1 failed, waiting 1 s
failed 2 times: false
$ timeout 1 sleep 10; echo "status $?"
status 124
```

And a limit for everything that can hang: `timeout 30 curl ...`. 124 means "the time was up".

**C5. Look first.** A script that deletes or changes things gets `--dry-run`. The best place for it is **one** function, through which every change goes:

```console
$ dry=yes; run() { if [ "$dry" = yes ]; then printf 'would: %s\n' "$*"; else "$@"; fi; }; run rm "wild/-rf"; ls wild | head -2
would: rm wild/-rf
-rf
a*b
```

**Try it yourself, round 3.** Take the script `night2.sh` from the beginning. Give it all six sentences of the concept: stop, conditions, a log, a lock, cleaning up, status. Add `--dry-run`. Fifteen lines are enough.

**One good answer:**

Save this as `night3.sh`:

```bash
#!/usr/bin/env bash
# file: night3.sh
# Deletes exports (*.csv) that are older than DAYS.   Usage: night3.sh [--dry-run] FOLDER DAYS
set -euo pipefail
dry=no; if [ "${1:-}" = --dry-run ]; then dry=yes; shift; fi
dir=${1:?"usage: night3.sh [--dry-run] FOLDER DAYS"} days=${2:?"how many days?"}
[[ $days =~ ^[1-9][0-9]*$ ]] || { echo "days: a number from 1 on, not '$days'" >&2; exit 2; }
[ -d "$dir" ] || { echo "no folder: $dir" >&2; exit 1; }
exec 9> "/tmp/night3.$(id -u).lock"; flock -n 9 || { echo "already running" >&2; exit 1; }
list=$(mktemp); trap 'rm -f "$list"' EXIT
find "$dir" -maxdepth 1 -type f -name '*.csv' -mtime "+$((days - 1))" -print0 > "$list"
n=$(tr -dc '\0' < "$list" | wc -c)
if [ "$dry" = yes ]; then xargs -0 -r printf 'would delete: %s\n' < "$list"; else xargs -0 -r rm -- < "$list"; fi
logger -t night3 "$dir: $n file(s) older than $days days, dry=$dry"
echo "$n file(s)"
```

```console
$ shellcheck night3.sh && touch sandbox/export/new.csv && touch -d '10 days ago' "sandbox/export/old one.csv"
$ bash night3.sh --dry-run sandbox/export 7; bash night3.sh sandbox/export 7; ls sandbox/export; bash night3.sh sandbox/export 0; echo "status $?"
would delete: sandbox/export/old one.csv
1 file(s)
1 file(s)
new.csv
days: a number from 1 on, not '0'
status 2
$ sudo journalctl -t night3 -o cat --no-pager
sandbox/export: 1 file(s) older than 7 days, dry=yes
sandbox/export: 1 file(s) older than 7 days, dry=no
```

*A good place to stop.*

### Part D. A script that proves itself (sitting 4)

You would not drive a car whose brakes were never tested. A test for a script is a script, too.

**D1. The smallest test kit of the world.**

Save this as `testkit.sh`:

```bash
# file: testkit.sh
# A tiny kit for tests. In a test file:  . ./testkit.sh;  test_... functions;  run_tests
t_dir=""
expect()         { if [ "$1" = "$2" ]; then return 0; fi; printf '      wanted: %s\n      got:    %s\n' "$1" "$2"; return 1; }
expect_status()  { local want=$1 got=0; shift; "$@" > "$t_dir/out" 2> "$t_dir/err" || got=$?; expect "status $want" "status $got"; }
expect_text()    { if grep -F -- "$1" "$t_dir/out" "$t_dir/err" > /dev/null; then return 0; fi; printf '      not found: %s\n      in: %s\n' "$1" "$(cat "$t_dir/out" "$t_dir/err")"; return 1; }
expect_file()    { if [ -e "$1" ]; then return 0; fi; echo "      missing: $1"; return 1; }
expect_no_file() { if [ ! -e "$1" ]; then return 0; fi; echo "      should be gone: $1"; return 1; }
run_tests() {
  local t good=0 bad=0
  for t in $(declare -F | awk '$3 ~ /^test_/ {print $3}'); do
    t_dir=$(mktemp -d)                         # every test gets a fresh folder and a shell of its own
    if ( set -e; "$t" ); then echo "good  ${t#test_}"; good=$((good + 1)); else echo "BAD   ${t#test_}"; bad=$((bad + 1)); fi
    rm -rf "$t_dir"
  done
  echo "----"; echo "$good good, $bad bad"; [ "$bad" = 0 ]
}
```

**There is one trap, and you know it from A2:** `if ( set -e; "$t" )`. Inside `if`, `-e` sleeps! So in the tests each check needs its own `|| return 1`, or a chain with `&&`. We use the chain.

**D2. Tests for `night3.sh`.** The bad cases first:

Save this as `test-night3.sh`:

```bash
#!/usr/bin/env bash
# file: test-night3.sh
. ./testkit.sh
new() { touch -- "$t_dir/$1"; }
old() { touch -d '30 days ago' -- "$t_dir/$1"; }
test_refuses_missing_folder()   { expect_status 1 bash night3.sh "$t_dir/nothing" 7 && expect_text "no folder"; }
test_refuses_zero_days()        { expect_status 2 bash night3.sh "$t_dir" 0; }
test_refuses_words_as_days()    { expect_status 2 bash night3.sh "$t_dir" seven; }
test_says_how_to_use_it()       { expect_status 1 bash night3.sh && expect_text "usage"; }
test_deletes_old_keeps_new()    { old a.csv; new b.csv; expect_status 0 bash night3.sh "$t_dir" 7 && expect_no_file "$t_dir/a.csv" && expect_file "$t_dir/b.csv"; }
test_leaves_other_files()       { old prices.txt; old backup.tar; expect_status 0 bash night3.sh "$t_dir" 7 && expect_file "$t_dir/prices.txt" && expect_file "$t_dir/backup.tar"; }
test_names_with_spaces()        { old "old list.csv"; old "-rf.csv"; expect_status 0 bash night3.sh "$t_dir" 7 && expect_no_file "$t_dir/old list.csv" && expect_no_file "$t_dir/-rf.csv"; }
test_dry_run_deletes_nothing()  { old a.csv; expect_status 0 bash night3.sh --dry-run "$t_dir" 7 && expect_text "would delete" && expect_file "$t_dir/a.csv"; }
test_does_not_go_deeper()       { mkdir "$t_dir/keep"; old keep/a.csv; expect_status 0 bash night3.sh "$t_dir" 7 && expect_file "$t_dir/keep/a.csv"; }
test_twice_is_fine()            { old a.csv; expect_status 0 bash night3.sh "$t_dir" 7 && expect_status 0 bash night3.sh "$t_dir" 7 && expect_text "0 file(s)"; }
run_tests
```

```console
$ shellcheck -x -s bash -e SC1091,SC2329,SC2317 testkit.sh test-night3.sh && bash test-night3.sh
good  deletes_old_keeps_new
good  does_not_go_deeper
good  dry_run_deletes_nothing
good  leaves_other_files
good  names_with_spaces
good  refuses_missing_folder
good  refuses_words_as_days
good  refuses_zero_days
good  says_how_to_use_it
good  twice_is_fine
----
10 good, 0 bad
```

**D3. Is the test awake?** Break the script on purpose, and see whether anybody shouts:

```console
$ cp night3.sh good.sh; sed -i "s/ -name '\*.csv'//" night3.sh; bash test-night3.sh | grep -A3 -E 'BAD|bad'; cp good.sh night3.sh
BAD   leaves_other_files
good  names_with_spaces
good  refuses_missing_folder
good  refuses_words_as_days
--
9 good, 1 bad
$ sed -i 's/ -maxdepth 1//' night3.sh; bash test-night3.sh | grep -E 'BAD|bad'; mv good.sh night3.sh; bash test-night3.sh | tail -1
BAD   does_not_go_deeper
9 good, 1 bad
10 good, 0 bad
```

Two dangerous mistakes, both found in a second. From now on you may **change** this script without fear. That is the real value of tests: not that it works today, but that you dare to touch it tomorrow.

## Project 1: people from a list (sitting 5)

On Monday nine new people begin. Sorie sends a table. The script has to survive tables that were made by people: spaces, empty lines, mistakes, Windows line ends.

Save this as `people.sh`:

```bash
#!/usr/bin/env bash
# file: people.sh
# Creates and updates accounts from a table:  name;full name;groups with commas;until (YYYY-MM-DD or empty)
# Usage: sudo people.sh [--dry-run] TABLE
# Exit status: 0 done, 1 the table has mistakes (nothing was changed) or a step failed, 2 wrong use
set -euo pipefail
export LC_ALL=C.UTF-8
me=$(basename "$0")
die() { echo "$me: $*" >&2; exit "${code:-1}"; }
dry=no; if [ "${1:-}" = --dry-run ]; then dry=yes; shift; fi
[ $# = 1 ] || code=2 die "usage: sudo $me [--dry-run] TABLE"
[ -r "$1" ] || code=2 die "cannot read $1"
[ "$(id -u)" = 0 ] || code=2 die "please run with sudo"
exec 9> /run/kfl-people.lock; flock -n 9 || die "somebody else is running it"

# 1. Read and check everything. Not one account is touched before the whole table is good.
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
line=0 mistakes=0
wrong() { echo "line $line: $*" >&2; mistakes=$((mistakes + 1)); }
trim()  { local s=$1; s=${s#"${s%%[![:space:]]*}"}; printf '%s' "${s%"${s##*[![:space:]]}"}"; }
while IFS=';' read -r name full groups until rest || [ -n "$name" ]; do
  line=$((line + 1))
  name=$(trim "$name"); full=$(trim "${full:-}"); groups=$(trim "${groups:-}"); until=$(trim "${until:-}")
  case $name in ''|\#*|name) continue ;; esac
  [ -z "${rest:-}" ] || wrong "too many columns"
  [[ $name =~ ^[a-z][a-z0-9-]{1,30}$ ]] || wrong "'$name' is no good name (small letters, digits, -)"
  [ -n "$full" ] || wrong "$name has no full name"
  case $full in *:*) wrong "a colon is not allowed in '$full'" ;; esac
  for g in ${groups//,/ }; do getent group "$g" > /dev/null || wrong "there is no group '$g'"; done
  if [ -n "$until" ] && ! { [[ $until =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] && date -d "$until" > /dev/null 2>&1; }; then wrong "'$until' is not a date"; fi
  uid=$(id -u "$name" 2> /dev/null || true)
  if [ -n "$uid" ] && [ "$uid" -lt 1000 ]; then wrong "$name belongs to the system"; fi
  if grep -x -- "$name" "$work/names" > /dev/null 2>&1; then wrong "$name stands there twice"; fi
  echo "$name" >> "$work/names"
  printf '%s;%s;%s;%s\n' "$name" "$full" "$groups" "$until" >> "$work/good"
done < <(tr -d '\r' < "$1")
[ "$mistakes" = 0 ] || die "$mistakes mistake(s), nothing was changed"
[ -s "$work/good" ] || die "nobody in the table"

# 2. Do it. Each step looks first, so a second run changes nothing.
n=0
do_it() { local text=$1; shift; n=$((n + 1)); if [ "$dry" = yes ]; then echo "would: $text"; else echo "$text"; "$@"; logger -t kfl-people -- "$text"; fi; }
while IFS=';' read -r name full groups until; do
  if ! id "$name" > /dev/null 2>&1; then
    do_it "$name: new account for $full" useradd -m -s /bin/bash -c "$full" "$name"
    if [ "$dry" = yes ]; then continue; fi
  elif [ "$(getent passwd "$name" | cut -d: -f5)" != "$full" ]; then do_it "$name: full name $full" usermod -c "$full" "$name"; fi
  for g in ${groups//,/ }; do
    if ! id -nG "$name" | tr ' ' '\n' | grep -x -- "$g" > /dev/null; then do_it "$name: into group $g" usermod -aG "$g" "$name"; fi
  done
  want=${until:+$(( $(date -u -d "$until" +%s) / 86400 ))}
  if [ "$(getent shadow "$name" | cut -d: -f8)" != "$want" ]; then do_it "$name: until ${until:-open end}" chage -E "${want:--1}" "$name"; fi
done < "$work/good"
echo "$(wc -l < "$work/good") people, $n change(s)$([ "$dry" = no ] || echo " would be made")"
```

**Read part 1 again.** It is longer than part 2. That is normal: in good scripts most lines are checks. And note the order: **first everything is checked, then something is done.** A script that stops at line 7 of the table has already made six accounts, and nobody knows which.

```console
$ shellcheck people.sh && sudo groupadd -f sales && sudo groupadd -f stock
$ printf 'name;full name;groups;until\n ama-s ; Ama Sesay ;sales;2027-12-31\r\n\n# on holiday\nmusa-k;Musa Koroma;sales,stock;\nfatu-b;Fatu Bangura;stock;2027-06-30' > monday.csv
$ printf 'Joe;Joe;sales;\nroot;Root;;\nama-s;;nogroup1;2027-02-30\nama-s;Ama;;\n' > bad.csv
$ sudo bash people.sh bad.csv   # fails
line 1: 'Joe' is no good name (small letters, digits, -)
line 2: root belongs to the system
line 3: ama-s has no full name
line 3: there is no group 'nogroup1'
line 3: '2027-02-30' is not a date
line 4: ama-s stands there twice
people.sh: 6 mistake(s), nothing was changed
$ sudo bash people.sh --dry-run monday.csv; sudo bash people.sh monday.csv; sudo bash people.sh monday.csv
would: ama-s: new account for Ama Sesay
would: musa-k: new account for Musa Koroma
would: fatu-b: new account for Fatu Bangura
3 people, 3 change(s) would be made
ama-s: new account for Ama Sesay
ama-s: into group sales
ama-s: until 2027-12-31
musa-k: new account for Musa Koroma
musa-k: into group sales
musa-k: into group stock
fatu-b: new account for Fatu Bangura
fatu-b: into group stock
fatu-b: until 2027-06-30
3 people, 9 change(s)
3 people, 0 change(s)
$ getent passwd ama-s; id -nG musa-k; sudo chage -l fatu-b | grep '^Account'
ama-s:x:1001:1003:Ama Sesay:/home/ama-s:/bin/bash
musa-k sales stock
Account expires                                         : Jun 30, 2027
```

Six mistakes in four lines, all named at once, and nothing changed. Then a good table in spite of spaces, empty lines and a Windows line end. And on the second run: 0 changes.

## Project 2, on your own: the careful cleaner (sitting 6)

The script from the ticket, but one that you would trust. `cleaner.sh [--dry-run] RULES`. The rules stand in a table:

```text
# folder            pattern    older than   at least keep
/srv/export         *.csv      14           0
/srv/backup         *.tar      30           5
```

It must

1. refuse folders that are not below `/srv` or `/var/log/kfl`, also when somebody writes `/srv/../etc`
2. **always keep the newest N files** of a pattern, however old they are. If no backup has been made for two months, the old ones are the most precious thing that you have
3. say how much space was won, for each rule, and write it into the journal
4. go on with the next rule if one fails, and end with status 1
5. have a lock, `--dry-run`, and at least twelve tests, the bad cases first

For the tests it needs another allowed folder. Give it with a variable, `CLEANER_ROOTS`. Plan three hours. Write the tests **before** the script: they are the list of your promises.

## Solution

Save this as `cleaner.sh`:

```bash
#!/usr/bin/env bash
# file: cleaner.sh
# Deletes old files by rules:  FOLDER  PATTERN  OLDER-THAN-DAYS  KEEP-AT-LEAST
# Usage: cleaner.sh [--dry-run] RULES
# Exit status: 0 all rules done, 1 at least one rule failed, 2 wrong use
set -uo pipefail                                # no -e: one bad rule must not stop the others. So we check each step
roots=${CLEANER_ROOTS:-/srv:/var/log/kfl}
dry=no; if [ "${1:-}" = --dry-run ]; then dry=yes; shift; fi
[ $# = 1 ] && [ -r "$1" ] || { sed -n '4s/^# //p' "$0" >&2; exit 2; }
exec 9> "/tmp/cleaner.$(id -u).lock"; flock -n 9 || { echo "already running" >&2; exit 1; }
list=$(mktemp) || exit 1; trap 'rm -f "$list"' EXIT
failed=0

allowed() {
  local real r; real=$(realpath -e -- "$1" 2> /dev/null) || return 1
  IFS=: read -r -a all <<< "$roots"
  for r in "${all[@]}"; do case $real in "$(realpath -m -- "$r")"/*) return 0 ;; esac; done
  return 1
}

rule() {
  local dir=$1 pattern=$2 days=$3 keep=$4 n=0 bytes=0 i=0 when size file limit
  [ -d "$dir" ] || { echo "$dir: no such folder" >&2; return 1; }
  allowed "$dir" || { echo "$dir: not below $roots, refused" >&2; return 1; }
  [[ $days =~ ^[1-9][0-9]*$ && $keep =~ ^[0-9]+$ ]] || { echo "$dir: '$days' and '$keep' must be numbers" >&2; return 1; }
  case $pattern in '*'|'.*'|*/*) echo "$dir: the pattern '$pattern' is too wide" >&2; return 1 ;; esac
  limit=$(( $(date +%s) - days * 86400 ))
  # Newest first. The first KEEP are never touched, whatever their age.
  find "$dir" -maxdepth 1 -type f -name "$pattern" -printf '%T@ %s %p\0' | sort -z -rn > "$list" || return 1
  while IFS= read -r -d '' line; do
    i=$((i + 1)); when=${line%%[. ]*}; line=${line#* }; size=${line%% *}; file=${line#* }
    if [ "$i" -le "$keep" ] || [ "$when" -gt "$limit" ]; then continue; fi
    if [ "$dry" = yes ]; then echo "would delete: $file"; elif ! rm -- "$file"; then return 1; fi
    n=$((n + 1)); bytes=$((bytes + size))
  done < "$list"
  echo "$dir $pattern: $n of $i file(s), $(numfmt --to=iec "$bytes")$([ "$dry" = no ] || echo ' would be') won"
  [ "$dry" = yes ] || logger -t kfl-cleaner -- "$dir $pattern: $n of $i files, $bytes bytes"
}

while read -r dir pattern days keep more || [ -n "$dir" ]; do
  case $dir in ''|\#*) continue ;; esac
  if [ -n "$more" ] || [ -z "$keep" ]; then echo "$dir: a rule has four columns" >&2; failed=1; continue; fi
  rule "$dir" "$pattern" "$days" "$keep" || failed=1
done < "$1"
exit "$failed"
```

Save this as `test-cleaner.sh`:

```bash
#!/usr/bin/env bash
# file: test-cleaner.sh
. ./testkit.sh
file()  { mkdir -p "$(dirname "$t_dir/srv/$2")"; echo data > "$t_dir/srv/$2"; touch -d "$1 days ago" -- "$t_dir/srv/$2"; }
clean() { printf '%s\n' "$RULES" > "$t_dir/rules"; CLEANER_ROOTS="$t_dir/srv" bash cleaner.sh "$@" "$t_dir/rules"; }
gone()  { expect_no_file "$t_dir/srv/$1"; }
here()  { expect_file "$t_dir/srv/$1"; }
test_01_refuses_etc()             { mkdir "$t_dir/srv"; RULES='/etc *.conf 1 0' expect_status 1 clean && expect_text refused && expect_file /etc/hosts; }
test_02_refuses_dots()            { file 90 x/a.csv; mkdir "$t_dir/other"; touch -d '90 days ago' "$t_dir/other/a.csv"; RULES="$t_dir/srv/../other *.csv 1 0" expect_status 1 clean && expect_file "$t_dir/other/a.csv"; }
test_03_refuses_link_to_outside() { mkdir -p "$t_dir/srv" "$t_dir/other"; touch -d '90 days ago' "$t_dir/other/a.csv"; ln -s "$t_dir/other" "$t_dir/srv/link"; RULES="$t_dir/srv/link *.csv 1 0" expect_status 1 clean && expect_file "$t_dir/other/a.csv"; }
test_04_refuses_the_root_itself() { file 90 a.csv; RULES="$t_dir/srv *.csv 1 0" expect_status 1 clean && here a.csv; }
test_05_refuses_star()            { file 90 x/a.csv; RULES="$t_dir/srv/x * 1 0" expect_status 1 clean && here x/a.csv; }
test_06_refuses_words()           { file 90 x/a.csv; RULES="$t_dir/srv/x *.csv many 0" expect_status 1 clean && here x/a.csv; }
test_07_refuses_three_columns()   { file 90 x/a.csv; RULES="$t_dir/srv/x *.csv 1" expect_status 1 clean && here x/a.csv; }
test_08_old_goes_new_stays()      { file 90 x/a.csv; file 1 x/b.csv; RULES="$t_dir/srv/x *.csv 14 0" expect_status 0 clean && gone x/a.csv && here x/b.csv; }
test_09_keeps_the_newest_n()      { for d in 60 70 80 90; do file $d x/$d.tar; done; RULES="$t_dir/srv/x *.tar 30 2" expect_status 0 clean && here x/60.tar && here x/70.tar && gone x/80.tar && gone x/90.tar; }
test_10_other_patterns_stay()     { file 90 x/a.txt; RULES="$t_dir/srv/x *.csv 1 0" expect_status 0 clean && here x/a.txt; }
test_11_wild_names()              { file 90 "x/old list.csv"; file 90 "x/-rf.csv"; file 90 $'x/two\nlines.csv'; RULES="$t_dir/srv/x *.csv 1 0" expect_status 0 clean && expect_text "3 of 3" && gone "x/old list.csv"; }
test_12_dry_run()                 { file 90 x/a.csv; RULES="$t_dir/srv/x *.csv 1 0" expect_status 0 clean --dry-run && expect_text "would delete" && here x/a.csv; }
test_13_goes_on_after_a_fault()   { file 90 x/a.csv; RULES="$t_dir/srv/missing *.csv 1 0
$t_dir/srv/x *.csv 1 0" expect_status 1 clean && gone x/a.csv; }
test_14_twice()                   { file 90 x/a.csv; RULES="$t_dir/srv/x *.csv 1 0"; export RULES; expect_status 0 clean && expect_status 0 clean && expect_text "0 of 0"; }
run_tests
```

```console
$ shellcheck -x -s bash -e SC1091,SC2015,SC2030,SC2031,SC2317,SC2329 cleaner.sh test-cleaner.sh && bash test-cleaner.sh
good  01_refuses_etc
good  02_refuses_dots
good  03_refuses_link_to_outside
good  04_refuses_the_root_itself
good  05_refuses_star
good  06_refuses_words
good  07_refuses_three_columns
good  08_old_goes_new_stays
good  09_keeps_the_newest_n
good  10_other_patterns_stay
good  11_wild_names
good  12_dry_run
good  13_goes_on_after_a_fault
good  14_twice
----
14 good, 0 bad
$ sed 's/\[ "\$i" -le "\$keep" \] || //' cleaner.sh > broken.sh; cp cleaner.sh keep.sh; cp broken.sh cleaner.sh; bash test-cleaner.sh | grep -E 'BAD|bad'; mv keep.sh cleaner.sh; rm broken.sh
BAD   09_keeps_the_newest_n
13 good, 1 bad
```

**Compare with yours.** Tests 2, 3 and 4 are the ones that people forget: the way out over `..`, a link that leads outside, and the root folder itself. Does your cleaner stand them?

## Hand in

```console
$ rm -rf sandbox wild t?.sh slow.txt tries tidy.sh once.sh say.sh night.sh night2.sh bad.csv people.csv; for u in ama-s musa-k fatu-b; do sudo userdel -r $u 2>/dev/null; done
$ printf '%s\n' '# Scripts that may run alone' '' '| File | For | Tests |' '|---|---|---|' '| `people.sh` | accounts from a table | by hand, see monday.csv |' '| `cleaner.sh` | old files, by rules | `test-cleaner.sh` (14) |' '| `night3.sh` | the small one | `test-night3.sh` (10) |' '| `testkit.sh`, `retry.sh` | bricks | |' '' 'Every script: stops at a fault, checks first, has a lock, says the truth in its exit status.' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add -A && git commit -qm "Scripts that may run alone: people, cleaner, tests" && git ls-files
README.md
cleaner.sh
count-lines.sh
greet.sh
monday.csv
night3.sh
people.sh
retry.sh
test-cleaner.sh
test-night3.sh
testkit.sh
```

Also write tests for `people.sh`, at least five, for the part that checks the table. *Hint: `--dry-run` and `sudo` are enough, no account needs to be made.*

## Common mistakes

| You see | Why | Do |
|---|---|---|
| the variable is empty after the loop | the loop ran behind a pipe, in a shell of its own | `done < <(command)` |
| `unbound variable` in a line that was fine | `-u`, and an argument is missing | `${1:-}` or `${1:?usage}` |
| the script stops without a word | `-e` met a harmless `grep` without a hit | `grep ... \|\| true`, or `if grep` |
| works by hand, not at night | other `PATH`, other folder, no terminal | full paths, no `cd`, next lesson |
| `[: too many arguments` | no quotes round a variable with spaces | `"$x"`, or `[[ ]]` |
| `Argument list too long` | too many files for one line | `find ... -print0 \| xargs -0` |
| a file with Windows ends: `$'\r': command not found` | it was edited on Windows | `tr -d '\r'`, or `dos2unix` |
| two of them at the same time | no lock | `flock` |

## Go deeper

**When is Bash no longer right?** Bash is unbeaten at starting programs and connecting them. As soon as you need numbers with decimals, nested data, JSON, or more than about 200 lines, take Python. The six sentences of the concept stay the same there: `try`, checks, `logging`, a lock, `with` for cleaning up, `sys.exit`.

**`[ ]` or `[[ ]]`?** `[[ ]]` belongs to Bash: it does not split words, and knows patterns with `=~`. `[ ]` works in every shell. In scripts with `#!/bin/sh` only `[ ]` is allowed. Check with `shellcheck -s sh`.

**`bats`.** Our test kit has 20 lines, so that you understand it. In companies you will often find `bats-core`, which does the same with more comfort. If you can write tests with ours, you can use `bats` in ten minutes.

**ShellCheck in the pipeline.** The tests and `shellcheck` can run by themselves at every `git push`. The course about cloud and DevOps shows it. A script that nobody can push without its tests has a different life.

## Check yourself

1. What do `-e`, `-u` and `pipefail` do? Name one place where `-e` does not help.
2. Why is `for f in $(ls)` wrong?
3. When does a `trap ... EXIT` run, and when not?
4. Why `mv` at the end, and not writing into the target directly?
5. What is better about `flock` than a file "running"?
6. Why does `people.sh` check the whole table first?
7. Why must the cleaner keep the newest N files, even if they are old?
8. How do you find out whether your tests are any good?

**Answers.** 1: stop at a fault, at an unknown name, at a fault in a pipe; inside `if` and `||` (A1, A2). 2: names with spaces are torn apart (B1). 3: at the end, after a fault, after `kill`; not after `kill -9` or a power cut (C1). 4: nobody ever sees half a file (C2). 5: it disappears with the program (C3). 6: otherwise it stops halfway, and nobody knows what was done (project 1). 7: if no new ones are made, the old ones are all that you have (project 2). 8: break the script on purpose (D3).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** Give `cleaner.sh` the option `--quiet`: it only speaks when something was deleted or failed. *Hint: a function `say`.*
- **Medium.** `people.sh --leave NAME`: end the sessions, lock the account, pack the home folder into `/srv/left/NAME-DATE.tar.gz`, and only then remove it. *Hint: the order matters. When is it too late to go back?*
- **Hard.** Write `cleaner.sh` once more in Python, and let **the same** `test-cleaner.sh` judge it. *Hint: `CLEANER=${CLEANER:-"bash cleaner.sh"}` in the test file. Tests that look only from outside do not care about the language.*

## Quick reference

```bash
#!/usr/bin/env bash
# What it does, in one sentence.
# Usage: name.sh [--dry-run] FOLDER
# Exit status: 0 done, 1 failed, 2 wrong use
set -euo pipefail
dir=${1:?"usage: name.sh FOLDER"}
[ -d "$dir" ] || { echo "no folder: $dir" >&2; exit 1; }
exec 9> /run/lock/name.lock; flock -n 9 || { echo "already running" >&2; exit 1; }
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
```

| I want | Way |
|---|---|
| all files, safely | `find ... -print0 \| while IFS= read -r -d '' f` |
| a list | `a=(); a+=("$x"); "${a[@]}"` |
| a value or a default | `${x:-default}`, or stop: `${x:?message}` |
| write without half files | `> file.new && mv file.new file` |
| a time limit | `timeout 30 command` |
| look at each step | `bash -x script` |
| find mistakes before running | `shellcheck script` |
| into the journal | `logger -t name "text"` |

## Workplace note

At work nobody will ever praise you for a script that did **not** delete anything. That is the nature of this craft: good work is invisible. But there is one moment in which it shows. A colleague must change your script, two years later, and you are on holiday. He opens it, reads four lines at the top, starts the tests, changes one line, starts the tests again, and goes home on time. That is what professional means.

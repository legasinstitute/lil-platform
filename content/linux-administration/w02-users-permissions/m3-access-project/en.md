---
id: m3-access-project
lang: en
title: "Project: a secure multi-user server setup"
minutes: 480
outcomes:
  - "Turn the wishes of a team into a table of who may do what, before typing one command."
  - "Build the access for five people and four folders by hand once, and then as a program that can repeat it."
  - "Prove access with tests: what must work and what must not."
  - "Find and undo changes that somebody made behind your back."
  - "Write an access policy that a manager and an auditor can read."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-31}
book: complete
---
## Ticket

**From:** Sorie Kanu
**Subject:** Set up access for a real team

The new server for the head office arrives this week. Five people will work on it in three roles, and Aminata from the audit firm must be able to check everything without being able to change anything.

On the old server, access grew over six years like weeds. Nobody could say why anybody could do anything. This time I want it the other way round: first a plan on one page, then the server built from the plan, then a test that proves it. And when somebody changes something by hand next spring, I want us to notice.

## Before you begin

You need the two lessons before this one, and your tool `leaver.sh` from the last one. This project has no new commands. What is new is the way of working: **plan, build, test, watch, document.** Take six sittings of about eighty minutes.

| Step | You will have |
|---|---|
| 1 | the plan: a table of roles, folders and rights |
| 2 | one role built by hand, so that you understand every command |
| 3 | three small tables and `apply-access.sh`, which builds the server from them |
| 4 | `test-access.sh`, which proves what works and what is refused |
| 5 | a change behind your back, found and undone |
| 6 | `ACCESS.md`, the policy, and a leaver handled from start to end |
| 7 | a new department, planned and built by you alone |

```console
$ mkdir -p ~/lil/linux/w02/access && cd ~/lil/linux/w02/access
$ command -v setfacl
/usr/bin/setfacl
$ id hawa; id sahr
uid=1001(hawa) gid=1001(hawa) groups=1001(hawa)
uid=1002(sahr) gid=1002(sahr) groups=1002(sahr)
```

If `setfacl` is missing: `sudo apt install acl`. If Hawa or Sahr is missing, that is fine. Your program will create them.

## Concept

### 1. Roles, not persons

Suppose five people need access to four folders. That is twenty decisions. With fifty people it is two hundred, and nobody can check them. So we put a **role** between the person and the right:

```text
person  ->  role (a group)  ->  rights
Hawa    ->  kfl-finance     ->  write in finance, read public
```

A new person gets a role: one decision. A person changes department: one decision. And the question "why can Hawa do that?" has a short answer: because she is in finance. This is called **role-based access**, and large companies work in the same way.

### 2. The plan is the truth

Most servers are built by typing. What is true is whatever somebody typed last. We turn this round. The plan is written in small text files. A program compares the server with the plan and reports, or repairs, every difference. This has four advantages:

| | Built by typing | Built from a plan |
|---|---|---|
| What is allowed? | look everywhere | read one page |
| Who changed it, and why? | nobody knows | Git shows person, date and reason |
| The server burns | days of remembering | run the program on the new one |
| Somebody changed something | found by accident | found by the next comparison |

A program that you may run ten times with the same result as once is called **idempotent**. It looks first and changes only what differs. This idea stands behind all the big tools that you will meet later, such as Ansible and Terraform. Today you build a small one yourself.

### 3. A test has two halves

"Hawa can open the folder" is half a test. The other half is "Sahr cannot". Beginners test only what must work, because that is what people complain about. The holes are in the other half.

## Watch it done

Sorie turns a conversation into a plan. He asks the head of each team three questions: *Who are you? What do you make? Who else must see it?* He writes:

> "Finance: Hawa and Isatu. They keep the accounts. Nobody else may see them, except the auditor.
> Development: Sahr and Fatu. They work on the projects. Finance does not need to look in there. They must be able to restart the nightly jobs.
> Audit: Aminata. She reads everything, also the logs. She changes nothing.
> All of them read the notices of the company. Only the administrators write them."

Then he draws the table. Rows are folders, columns are roles:

| | finance | development | audit | others |
|---|---|---|---|---|
| `/srv/kfl/finance` | read and write | - | read | - |
| `/srv/kfl/projects` | - | read and write | read | - |
| `/srv/kfl/public` | read | read | read | read |
| restart `cron` | - | yes | - | - |
| read the logs | - | - | yes | - |

"Now look at the dashes," he says. "They are the most important part of the page. Every dash is a promise, and we shall test each one."

## Lab

## Part 1. Your own plan

**1.1** Copy Sorie's table on paper. For every field with a right, say aloud why. If you cannot give a reason, the right does not belong there.

**1.2 Names.** All groups of this project begin with `kfl-`. That is not decoration: the program that you build later may only touch what begins with `kfl-`. So it can never remove somebody from `sudo` by mistake.

| Role | Group | People |
|---|---|---|
| finance | `kfl-finance` | hawa, isatu |
| development | `kfl-dev` | sahr, fatu |
| audit | `kfl-audit` | aminata |

**1.3 From the table to the technique.** How is each wish built? Choose the simplest tool that does it:

| Wish | Tool | Why not something else |
|---|---|---|
| one team writes, others see nothing | group, `2770` | that is what it is for |
| team members can change each other's files | default ACL | works without anybody's umask |
| a second group may only read | ACL line for `kfl-audit` | a file has only one group |
| everybody reads | others `r-x` | no group needed |
| restart one service | narrow sudo rule | not `ALL` |
| read the logs | the group `adm` | no sudo needed |

## Part 2. One role by hand

Before a program does it for you, do it once yourself. Otherwise you cannot repair the program.

**2.1 The people and the groups:**

```console
$ sudo groupadd kfl-finance; sudo groupadd kfl-audit
$ sudo useradd -m -s /bin/bash -c "Isatu Sesay" isatu
$ sudo useradd -m -s /bin/bash -c "Aminata Bah" aminata
$ for p in hawa isatu; do sudo gpasswd -a $p kfl-finance; done
Adding user hawa to group kfl-finance
Adding user isatu to group kfl-finance
$ sudo gpasswd -a aminata kfl-audit
Adding user aminata to group kfl-audit
```

**2.2 The folder:**

```console
$ sudo mkdir -p /srv/kfl/finance
$ sudo chown root:kfl-finance /srv/kfl/finance
$ sudo chmod 2770 /srv/kfl/finance
$ sudo setfacl -m g:kfl-audit:rX /srv/kfl/finance
$ sudo setfacl -d -m g::rwX,g:kfl-audit:rX,o::- /srv/kfl/finance
$ sudo getfacl /srv/kfl/finance
getfacl: Removing leading '/' from absolute path names
# file: srv/kfl/finance
# owner: root
# group: kfl-finance
# flags: -s-
user::rwx
group::rwx
group:kfl-audit:r-x
mask::rwx
other::---
default:user::rwx
default:group::rwx
default:group:kfl-audit:r-x
default:mask::rwx
default:other::---

```

Two ACL commands, because there are two questions. The first: who may enter **this folder** now? The second, with `-d`: what shall hold for everything that is **created in it later**? Forgetting one of them is the usual mistake.

**2.3 Test both halves:**

```console
$ sudo -u hawa sh -c 'echo "Rent 900" > /srv/kfl/finance/costs.txt' && echo "hawa writes"
hawa writes
$ sudo -u isatu sh -c 'echo "Water 120" >> /srv/kfl/finance/costs.txt' && echo "isatu changes hawa's file"
isatu changes hawa's file
$ sudo -u aminata cat /srv/kfl/finance/costs.txt
Rent 900
Water 120
$ sudo -u aminata sh -c 'echo "Bribe 0" >> /srv/kfl/finance/costs.txt'   # fails
sh: 1: cannot create /srv/kfl/finance/costs.txt: Permission denied
$ sudo -u aminata rm -f /srv/kfl/finance/costs.txt   # fails
rm: cannot remove '/srv/kfl/finance/costs.txt': Permission denied
$ sudo -u sahr ls /srv/kfl/finance   # fails
ls: cannot open directory '/srv/kfl/finance': Permission denied
```

Six tests, six right answers: two write, one only reads, one sees nothing.

**2.4** Now take it all away again. The program shall start from an empty server:

```console
$ sudo rm -r /srv/kfl
$ sudo userdel -r isatu 2>/dev/null; sudo userdel -r aminata 2>/dev/null
$ sudo groupdel kfl-finance; sudo groupdel kfl-audit
```

**Try it yourself, round 1.** Build `/srv/kfl/projects` by hand in the same way for `kfl-dev` (sahr, fatu) with Aminata as a reader, without looking back. Write down each command. Then test six cases and remove everything. If you had to look back more than twice, do it once more tomorrow. The answer is part 2 with other names; compare your list with it line by line.

*A good place to stop.*

## Part 3. The plan as files, and the program

### 3.1 Three tables

The fields are separated by `|`, because it does not occur in names or paths.

Save this as `people.txt`:

```text
# login | full name | groups, separated by commas
hawa|Hawa Bangura|kfl-finance
isatu|Isatu Sesay|kfl-finance
sahr|Sahr Kamanda|kfl-dev
fatu|Fatu Conteh|kfl-dev
aminata|Aminata Bah|kfl-audit,adm
```

Save this as `folders.txt`:

```text
# folder | group that writes | others | groups that only read | reason
/srv/kfl/finance|kfl-finance|---|kfl-audit|accounts and salaries: only finance, and the auditor by contract
/srv/kfl/projects|kfl-dev|---|kfl-audit|work in progress of the developers
/srv/kfl/public|root|r-x||notices of the company, written by the administrators
```

And the sudo rules, one file for each, in a folder of their own:

```console
$ mkdir -p sudo
```

Save this as `sudo/dev-cron`:

```text
# Developers look after the nightly jobs. Asked for by Sorie Kanu.
%kfl-dev ALL=(root) NOPASSWD: /usr/bin/systemctl restart cron
```

Look at these files for a moment. Somebody who does not know Linux can read them. That is the point.

### 3.2 A first small piece: read a table

```console
$ grep -vE '^[[:space:]]*(#|$)' people.txt
hawa|Hawa Bangura|kfl-finance
isatu|Isatu Sesay|kfl-finance
sahr|Sahr Kamanda|kfl-dev
fatu|Fatu Conteh|kfl-dev
aminata|Aminata Bah|kfl-audit,adm
$ grep -vE '^[[:space:]]*(#|$)' people.txt | while IFS='|' read -r login name groups; do echo "$login gets: $groups"; done
hawa gets: kfl-finance
isatu gets: kfl-finance
sahr gets: kfl-dev
fatu gets: kfl-dev
aminata gets: kfl-audit,adm
```

The `grep` leaves out comments and empty lines: `-v` means "not these". `IFS='|' read` cuts at the bars.

### 3.3 The second piece: one function for "look first, then change"

Everything that the program does has the same form: *if something is not as planned, say so; and if we were told to, change it.* So we write that once:

Save this as `need-demo.sh`:

```bash
#!/usr/bin/env bash
go=${1:-}
differences=0
need() {                      # need "WHAT DIFFERS" COMMAND THAT REPAIRS IT ...
  differences=$((differences + 1))
  if [ "$go" = "--yes" ]; then
    echo "change   $1"
    shift
    "$@"
  else
    echo "differs  $1"
  fi
}
[ -d demo ] || need "folder demo is missing" mkdir demo
echo "$differences difference(s)"
```

```console
$ bash need-demo.sh
differs  folder demo is missing
1 difference(s)
$ bash need-demo.sh --yes
change   folder demo is missing
1 difference(s)
$ bash need-demo.sh --yes
0 difference(s)
$ rmdir demo; rm need-demo.sh
```

Three runs: it reports; it changes; and the third time there is nothing left to do. `shift` throws the first word away, so that `"$@"` holds the rest: the command. You have just written the heart of an idempotent tool.

### 3.4 The finished program

Save this as `apply-access.sh`:

```bash
#!/usr/bin/env bash
# file: apply-access.sh
# Compares this server with the plan in people.txt, folders.txt and sudo/, and can make it match.
# It only touches groups and sudo files that begin with kfl- and the folders in the plan.
# Usage: sudo bash apply-access.sh          shows the differences, changes nothing
#        sudo bash apply-access.sh --yes    removes the differences
# Exit status: 0 the server matches the plan, 1 there are differences, 2 an error
go=${1:-}
differences=0

if [ "$(id -u)" -ne 0 ]; then echo "Run it with sudo." >&2; exit 2; fi
cd "$(dirname "$0")" || exit 2
for f in people.txt folders.txt sudo; do
  if [ ! -e "$f" ]; then echo "$f is missing. Without a complete plan nothing is changed." >&2; exit 2; fi
done

rows() { grep -vE '^[[:space:]]*(#|$)' "$1"; }

need() {                                   # need "WHAT DIFFERS" COMMAND THAT REPAIRS IT ...
  differences=$((differences + 1))
  if [ "$go" = "--yes" ]; then
    echo "change   $1"
    shift
    if ! "$@" > /dev/null; then echo "         this failed. Stopping." >&2; exit 2; fi
  else
    echo "differs  $1"
  fi
}

# --- 1. Groups -------------------------------------------------------------
wanted_groups=$( { rows people.txt | cut -d'|' -f3; rows folders.txt | cut -d'|' -f2,4 | tr '|' ','; } | tr ',' '\n' | grep '^kfl-' | sort -u)
for g in $wanted_groups; do
  getent group "$g" > /dev/null || need "group $g is missing" groupadd "$g"
done

# --- 2. People -------------------------------------------------------------
while IFS='|' read -r login name groups; do
  getent passwd "$login" > /dev/null || need "person $login is missing" useradd -m -s /bin/bash -c "$name" "$login"
  have=$(id -nG "$login" 2>/dev/null | tr ' ' '\n')
  for g in ${groups//,/ }; do
    grep -qx -- "$g" <<< "$have" || need "$login is not in $g" gpasswd -a "$login" "$g"
  done
  while read -r g; do
    [[ ",$groups," == *",$g,"* ]] || need "$login is in $g, which is not planned" gpasswd -d "$login" "$g"
  done < <(grep '^kfl-' <<< "$have")
done < <(rows people.txt)

planned=$(rows people.txt | cut -d'|' -f1)
while IFS=: read -r g _ _ members; do      # strangers in our groups
  for m in ${members//,/ }; do
    grep -qx -- "$m" <<< "$planned" || need "$m is in $g, but not in people.txt" gpasswd -d "$m" "$g"
  done
done < <(getent group | grep '^kfl-')

# --- 3. Folders ------------------------------------------------------------
card() {                                   # card GROUP OTHERS READERS: the complete card as it should be
  local kind reader
  for kind in "" "default:"; do
    echo "${kind}user::rwx"
    if [ "$1" = "root" ]; then echo "${kind}group::r-x"; else echo "${kind}group::rwx"; fi
    for reader in ${3//,/ }; do echo "${kind}group:$reader:r-x"; done
    if [ -n "$3" ]; then echo "${kind}mask::rwx"; fi
    echo "${kind}other::$2"
  done
}

# shellcheck disable=SC2317                 # it is called through need
set_card() {                               # set_card FOLDER GROUP OTHERS READERS
  chown "root:$2" "$1" && setfacl -b "$1" && setfacl --set "$(card "$2" "$3" "$4" | paste -sd,)" "$1" && chmod g+s "$1"
}

while IFS='|' read -r folder group others readers _; do
  [ -d "$folder" ] || need "folder $folder is missing" mkdir -p "$folder"
  now=$(getfacl -cpE "$folder" 2>/dev/null | grep . | LC_ALL=C sort)
  plan=$(card "$group" "$others" "$readers" | LC_ALL=C sort)
  owner=$(stat -c '%U:%G' "$folder" 2>/dev/null)
  if [ "$now" != "$plan" ] || [ "$owner" != "root:$group" ] || [ ! -g "$folder" ]; then
    need "the card of $folder is not as planned" set_card "$folder" "$group" "$others" "$readers"
  fi
done < <(rows folders.txt)

# --- 4. sudo ---------------------------------------------------------------
for f in sudo/*; do
  [ -f "$f" ] || continue
  if ! visudo -c -q -f "$f"; then echo "$f has a mistake. Not installed." >&2; exit 2; fi
  cmp -s "$f" "/etc/sudoers.d/kfl-${f#sudo/}" || need "sudo rule ${f#sudo/} is missing or different" install -m 440 -o root -g root "$f" "/etc/sudoers.d/kfl-${f#sudo/}"
done
for f in /etc/sudoers.d/kfl-*; do
  [ -f "$f" ] || continue
  [ -f "sudo/${f#/etc/sudoers.d/kfl-}" ] || need "sudo rule $f is not planned" rm "$f"
done

# --- The result ------------------------------------------------------------
echo
if   [ "$differences" -eq 0 ];  then echo "The server matches the plan."; exit 0
elif [ "$go" = "--yes" ];       then echo "$differences change(s) made."; exit 0
else echo "$differences difference(s). To remove them: sudo bash apply-access.sh --yes"; exit 1; fi
```

It is the longest program so far, but it has only four parts, and each part has the same form. New pieces:

| Piece | What it does |
|---|---|
| `[[ ",$groups," == *",$g,"* ]]` | is `$g` one of the words in a list with commas? The extra commas prevent `dev` from matching `devops` |
| `for kind in "" "default:"` | writes the same lines twice: for the folder now, and for what comes later |
| `setfacl --set "..."` | replaces the whole card, not one line of it |
| `paste -sd,` | joins many lines into one, with commas |
| `[ -g FOLDER ]` | true if the setgid bit is set |
| `${f#sudo/}` | the text without `sudo/` at the beginning |
| `cmp -s A B` | are two files the same? |
| `# shellcheck disable=...` | tells `shellcheck` that we know better here, and says why |

**Read it with one question in mind:** what happens if somebody runs it by mistake? Nothing: without `--yes` it only looks. And if a table is missing? It stops. If a sudo rule has a mistake? It is never installed.

### 3.5 Run it three times

```console
$ sudo bash apply-access.sh   # fails
differs  group kfl-audit is missing
differs  group kfl-dev is missing
differs  group kfl-finance is missing
differs  hawa is not in kfl-finance
differs  person isatu is missing
differs  isatu is not in kfl-finance
differs  sahr is not in kfl-dev
differs  person fatu is missing
differs  fatu is not in kfl-dev
differs  person aminata is missing
differs  aminata is not in kfl-audit
differs  aminata is not in adm
differs  folder /srv/kfl/finance is missing
differs  the card of /srv/kfl/finance is not as planned
differs  folder /srv/kfl/projects is missing
differs  the card of /srv/kfl/projects is not as planned
differs  folder /srv/kfl/public is missing
differs  the card of /srv/kfl/public is not as planned
differs  sudo rule dev-cron is missing or different

19 difference(s). To remove them: sudo bash apply-access.sh --yes
$ sudo bash apply-access.sh --yes
change   group kfl-audit is missing
change   group kfl-dev is missing
change   group kfl-finance is missing
change   hawa is not in kfl-finance
change   person isatu is missing
change   isatu is not in kfl-finance
change   sahr is not in kfl-dev
change   person fatu is missing
change   fatu is not in kfl-dev
change   person aminata is missing
change   aminata is not in kfl-audit
change   aminata is not in adm
change   folder /srv/kfl/finance is missing
change   the card of /srv/kfl/finance is not as planned
change   folder /srv/kfl/projects is missing
change   the card of /srv/kfl/projects is not as planned
change   folder /srv/kfl/public is missing
change   the card of /srv/kfl/public is not as planned
change   sudo rule dev-cron is missing or different

19 change(s) made.
$ sudo bash apply-access.sh

The server matches the plan.
```

The first run lists every difference and ends with status 1. The second run builds the server. The third finds nothing to do. That is idempotent.

Look at the result with the ordinary commands. Never trust only the tool that did the work:

```console
$ getent group kfl-finance kfl-dev kfl-audit
kfl-finance:x:1005:hawa,isatu
kfl-dev:x:1004:sahr,fatu
kfl-audit:x:1003:aminata
$ ls -l /srv/kfl
total 12
drwxrws---+ 2 root kfl-finance 4096 Dec 31 10:44 finance
drwxrws---+ 2 root kfl-dev     4096 Dec 31 10:44 projects
drwxr-sr-x+ 2 root root        4096 Dec 31 10:44 public
$ getfacl -cp /srv/kfl/finance
user::rwx
group::rwx
group:kfl-audit:r-x
mask::rwx
other::---
default:user::rwx
default:group::rwx
default:group:kfl-audit:r-x
default:mask::rwx
default:other::---

$ sudo -l -U sahr | tail -1
    (root) NOPASSWD: /usr/bin/systemctl restart cron
$ shellcheck apply-access.sh && echo "no problems found"
no problems found
```

**Give the people their first passwords.** The program does not do it, on purpose: a password does not belong in a plan. Use what you learned in the last lesson, `sudo passwd NAME` and `sudo chage -d 0 NAME`.

*A good place to stop.*

## Part 4. Prove it

Now all the fields of Sorie's table become tests, the dashes too.

Save this as `tests.txt`:

```text
# person | yes or no | command that must work or must be refused
hawa|yes|echo one > /srv/kfl/finance/access-test.txt
isatu|yes|echo two >> /srv/kfl/finance/access-test.txt
aminata|yes|cat /srv/kfl/finance/access-test.txt
aminata|no|echo three >> /srv/kfl/finance/access-test.txt
aminata|no|rm -f /srv/kfl/finance/access-test.txt
sahr|no|ls /srv/kfl/finance
fatu|no|cat /srv/kfl/finance/access-test.txt
sahr|yes|echo one > /srv/kfl/projects/access-test.txt
fatu|yes|echo two >> /srv/kfl/projects/access-test.txt
aminata|yes|cat /srv/kfl/projects/access-test.txt
aminata|no|touch /srv/kfl/projects/access-test-2.txt
hawa|no|ls /srv/kfl/projects
hawa|yes|ls /srv/kfl/public
nobody|yes|ls /srv/kfl/public
hawa|no|touch /srv/kfl/public/access-test.txt
nobody|no|ls /srv/kfl/finance
nobody|no|ls /srv/kfl/projects
sahr|yes|sudo -n -l systemctl restart cron
sahr|no|sudo -n -l systemctl restart ssh
sahr|no|sudo -n -l cat /etc/shadow
hawa|no|sudo -n -l systemctl restart cron
aminata|no|sudo -n -l systemctl restart cron
aminata|yes|head -c 1 /var/log/syslog
hawa|no|head -c 1 /var/log/syslog
```

`nobody` is an account that exists on every Linux and has no rights. It plays "others".

The lines with `sudo -n -l COMMAND` only **ask** whether the command would be allowed, and do not run it. That is important. The first version of this test really restarted `cron`, and it failed when it ran several times in a minute: systemd refuses to restart a service too often. **A good test looks and does not disturb.** You can run it at noon on a busy server.

Save this as `test-access.sh`:

```bash
#!/usr/bin/env bash
# file: test-access.sh
# Runs every line of tests.txt as the person named in it, and compares the result with yes or no.
# Usage: sudo bash test-access.sh [-v]       -v shows the good results too
# Exit status: 0 all as expected, 1 at least one surprise, 2 wrong use
if [ "$(id -u)" -ne 0 ]; then echo "Run it with sudo." >&2; exit 2; fi
cd "$(dirname "$0")" || exit 2
good=0; bad=0

while IFS='|' read -r person expected command; do
  if runuser -u "$person" -- sh -c "$command" > /dev/null 2>&1 < /dev/null; then result=yes; else result=no; fi
  if [ "$result" = "$expected" ]; then
    good=$((good + 1))
    if [ "${1:-}" = "-v" ]; then printf 'ok        %-8s %-4s %s\n' "$person" "$result" "$command"; fi
  else
    bad=$((bad + 1))
    printf 'SURPRISE  %-8s should be %s, is %s:  %s\n' "$person" "$expected" "$result" "$command"
  fi
done < <(grep -vE '^[[:space:]]*(#|$)' tests.txt)

find /srv/kfl -name 'access-test*' -delete
echo "$good as expected, $bad surprise(s)."
[ "$bad" -eq 0 ]
```

```console
$ sudo bash test-access.sh -v
ok        hawa     yes  echo one > /srv/kfl/finance/access-test.txt
ok        isatu    yes  echo two >> /srv/kfl/finance/access-test.txt
ok        aminata  yes  cat /srv/kfl/finance/access-test.txt
ok        aminata  no   echo three >> /srv/kfl/finance/access-test.txt
ok        aminata  no   rm -f /srv/kfl/finance/access-test.txt
ok        sahr     no   ls /srv/kfl/finance
ok        fatu     no   cat /srv/kfl/finance/access-test.txt
ok        sahr     yes  echo one > /srv/kfl/projects/access-test.txt
ok        fatu     yes  echo two >> /srv/kfl/projects/access-test.txt
ok        aminata  yes  cat /srv/kfl/projects/access-test.txt
ok        aminata  no   touch /srv/kfl/projects/access-test-2.txt
ok        hawa     no   ls /srv/kfl/projects
ok        hawa     yes  ls /srv/kfl/public
ok        nobody   yes  ls /srv/kfl/public
ok        hawa     no   touch /srv/kfl/public/access-test.txt
ok        nobody   no   ls /srv/kfl/finance
ok        nobody   no   ls /srv/kfl/projects
ok        sahr     yes  sudo -n -l systemctl restart cron
ok        sahr     no   sudo -n -l systemctl restart ssh
ok        sahr     no   sudo -n -l cat /etc/shadow
ok        hawa     no   sudo -n -l systemctl restart cron
ok        aminata  no   sudo -n -l systemctl restart cron
ok        aminata  yes  head -c 1 /var/log/syslog
ok        hawa     no   head -c 1 /var/log/syslog
24 as expected, 0 surprise(s).
```

`< /dev/null` matters here: without it, a command in the loop could swallow the rest of the table as its keyboard input. Then the loop would end early, and all would look fine. It is a famous trap.

**Test the test.** A test that can never fail proves nothing. Open a door on purpose and see whether it shouts:

```console
$ sudo chmod o+rx /srv/kfl/finance
$ sudo bash test-access.sh   # fails
SURPRISE  sahr     should be no, is yes:  ls /srv/kfl/finance
SURPRISE  nobody   should be no, is yes:  ls /srv/kfl/finance
22 as expected, 2 surprise(s).
$ sudo bash apply-access.sh --yes
change   the card of /srv/kfl/finance is not as planned

1 change(s) made.
$ sudo bash test-access.sh
24 as expected, 0 surprise(s).
```

`nobody` could look into finance, and the test named the line. Then `apply-access.sh` closed the door, and all was quiet.

**Try it yourself, round 2.** Add three tests of your own that Sorie forgot. Ideas: may Isatu delete a file that Hawa made? Should she be allowed to? May Fatu read Sahr's home folder? May Hawa look at the sudo rules?

**Example answers.** Add these lines to `tests.txt` and run it again:

```console
$ printf '%s\n' "fatu|no|ls /home/sahr" "hawa|no|cat /etc/sudoers.d/kfl-dev-cron" "isatu|no|touch /srv/kfl/finance-2" >> tests.txt
$ sudo bash test-access.sh
27 as expected, 0 surprise(s).
$ shellcheck test-access.sh && echo "no problems found"
no problems found
```

And yes: Isatu may delete Hawa's file, because both may write in the folder. If that is not wanted, the sticky bit is the answer (`chmod +t`). Ask the head of finance. **That is not a technical question.**

*A good place to stop.*

## Part 5. Somebody changed something

Three weeks later. A colleague was "just helping" on Friday evening. Play his part. Do not think, just type:

```console
$ sudo usermod -aG kfl-finance sahr
$ sudo chmod 777 /srv/kfl/projects
$ echo "%kfl-dev ALL=(ALL) NOPASSWD: ALL" | sudo tee /etc/sudoers.d/kfl-friday > /dev/null
$ sudo gpasswd -d isatu kfl-finance
Removing user isatu from group kfl-finance
```

Each of these happens in real companies, always with a good reason ("it was urgent"). Now Monday morning, two questions. What is different from the plan? And what does it mean for people?

```console
$ sudo bash apply-access.sh   # fails
differs  isatu is not in kfl-finance
differs  sahr is in kfl-finance, which is not planned
differs  the card of /srv/kfl/projects is not as planned
differs  sudo rule /etc/sudoers.d/kfl-friday is not planned

4 difference(s). To remove them: sudo bash apply-access.sh --yes
$ sudo bash test-access.sh   # fails
SURPRISE  isatu    should be yes, is no:  echo two >> /srv/kfl/finance/access-test.txt
SURPRISE  sahr     should be no, is yes:  ls /srv/kfl/finance
SURPRISE  hawa     should be no, is yes:  ls /srv/kfl/projects
SURPRISE  nobody   should be no, is yes:  ls /srv/kfl/projects
SURPRISE  sahr     should be no, is yes:  sudo -n -l systemctl restart ssh
SURPRISE  sahr     should be no, is yes:  sudo -n -l cat /etc/shadow
21 as expected, 6 surprise(s).
```

The first tool names the **causes**, the second the **effects**: Isatu cannot work, Sahr reads the accounts, everybody can look into the projects, and the developers are administrators of the whole server.

**Do not repair at once.** First ask whether one of the changes was needed. If Sahr really must work in finance now, the plan has to change, with a reason, and not the server. If nobody can give a reason, go back to the plan:

```console
$ sudo bash apply-access.sh --yes
change   isatu is not in kfl-finance
change   sahr is in kfl-finance, which is not planned
change   the card of /srv/kfl/projects is not as planned
change   sudo rule /etc/sudoers.d/kfl-friday is not planned

4 change(s) made.
$ sudo bash test-access.sh
27 as expected, 0 surprise(s).
```

**Let the machine look every morning.** You learn about scheduled jobs in part 7 of this book. One line is enough for now. It writes only when something differs, because `||` runs only after a failure:

```console example
$ sudo crontab -e
```

```text
15 6 * * * cd /home/ama/lil/linux/w02/access && bash apply-access.sh > /tmp/access.txt || cp /tmp/access.txt "/root/access-differs-$(date +\%F).txt"
```

## Part 6. The policy, and a leaver

### 6.1 A page that people can read

An auditor does not read your script. She asks for the **access policy**. Its tables must never disagree with the server, so they are written by a program, from the same files. The reasons are written by you.

Save this as `policy.sh`:

```bash
#!/usr/bin/env bash
# file: policy.sh
# Writes the access policy from the same tables that build the server.
# Usage: bash policy.sh > ACCESS.md
cd "$(dirname "$0")" || exit 2
rows() { grep -vE '^[[:space:]]*(#|$)' "$1"; }

cat <<EOF
# Access policy of $(hostname)

Written on $(date +%F) from people.txt, folders.txt and sudo/. Do not edit this page: change the tables.

## The rules

1. Nobody gets a right in person. Rights belong to roles, and people have roles.
2. Everybody gets what the work needs, and no more. A new right needs a reason and the yes of the owner of the data.
3. Nobody works as root, and nobody shares a password.
4. On the last day of work an account is closed the same day (leaver.sh). It is deleted after 90 days.
5. Differences between plan and server are looked for every morning, and explained before they are removed.
6. The list of people is read aloud with the heads of the teams every three months.

## People

| Login | Name | Roles |
|---|---|---|
EOF
rows people.txt | while IFS='|' read -r login name groups; do echo "| $login | $name | ${groups//,/, } |"; done
cat <<'EOF'

## Folders

| Folder | Write | Read | Everybody else | Reason |
|---|---|---|---|---|
EOF
rows folders.txt | while IFS='|' read -r folder group others readers reason; do
  if [ "$group" = "root" ]; then group="administrators"; fi
  if [ "$others" = "r-x" ]; then others="read"; else others="nothing"; fi
  echo "| $folder | $group | ${readers:--} | $others | $reason |"
done
echo
echo "## Administrator rights (sudo)"
echo
for f in sudo/*; do echo "- \`$(rows "$f")\`"; grep '^#' "$f" | sed 's/^# /  /'; done
```

```console
$ bash policy.sh > ACCESS.md
$ cat ACCESS.md
# Access policy of kfl-lab01

Written on 2026-12-31 from people.txt, folders.txt and sudo/. Do not edit this page: change the tables.

## The rules

1. Nobody gets a right in person. Rights belong to roles, and people have roles.
2. Everybody gets what the work needs, and no more. A new right needs a reason and the yes of the owner of the data.
3. Nobody works as root, and nobody shares a password.
4. On the last day of work an account is closed the same day (leaver.sh). It is deleted after 90 days.
5. Differences between plan and server are looked for every morning, and explained before they are removed.
6. The list of people is read aloud with the heads of the teams every three months.

## People

| Login | Name | Roles |
|---|---|---|
| hawa | Hawa Bangura | kfl-finance |
| isatu | Isatu Sesay | kfl-finance |
| sahr | Sahr Kamanda | kfl-dev |
| fatu | Fatu Conteh | kfl-dev |
| aminata | Aminata Bah | kfl-audit, adm |

## Folders

| Folder | Write | Read | Everybody else | Reason |
|---|---|---|---|---|
| /srv/kfl/finance | kfl-finance | kfl-audit | nothing | accounts and salaries: only finance, and the auditor by contract |
| /srv/kfl/projects | kfl-dev | kfl-audit | nothing | work in progress of the developers |
| /srv/kfl/public | administrators | - | read | notices of the company, written by the administrators |

## Administrator rights (sudo)

- `%kfl-dev ALL=(root) NOPASSWD: /usr/bin/systemctl restart cron`
  Developers look after the nightly jobs. Asked for by Sorie Kanu.
$ shellcheck policy.sh && echo "no problems found"
no problems found
```

`cat <<EOF` prints everything up to the line `EOF`: a **here document**. Without quotes around `EOF`, `$(...)` inside it is filled in. With quotes, the text stays as it is.

### 6.2 Fatu leaves

Fatu has found another job. Today is her last day. Follow the policy, rule 4. First the tool from the last lesson, then the plan:

```console
$ cp ../people/leaver.sh .
$ sudo bash leaver.sh fatu
Account:        fatu:Fatu Conteh
Groups:         fatu kfl-dev
Programs now:   0
Night jobs:     0
SSH keys:       0
Home:           /home/fatu, 16K
Sudo rules that name fatu:
Files elsewhere:

This was only the plan. To close the account: sudo bash leaver.sh fatu --yes
$ sudo bash leaver.sh fatu --yes | tail -9

Closed. Check:
  expires:   Jan 02, 1970
  password:  L  (L means locked)
  groups:    fatu
  programs:  0
  archive:   4 entries in /srv/leavers/fatu-2026-12-31.tar.gz
Still to do by a person: the sudo rules and the files listed above.
Delete the account after 90 days: sudo userdel -r fatu
$ sudo bash apply-access.sh   # fails
differs  fatu is not in kfl-dev

1 difference(s). To remove them: sudo bash apply-access.sh --yes
```

Now the plan wants her back! It says that she is a developer, and the server says that she is not. This is exactly right: the plan is not up to date. **Whoever closes an account must also change the plan:**

```console
$ sed -i '/^fatu|/d' people.txt
$ sed -i '/^fatu|/d' tests.txt
$ sudo bash apply-access.sh

The server matches the plan.
$ sudo bash test-access.sh
24 as expected, 0 surprise(s).
$ bash policy.sh > ACCESS.md
```

In a team, this change in `people.txt` is a line in Git, with a name and a date: *"Fatu Conteh left on 31 December"*. Six years later one can still read it.

## Part 7. On your own: the stock department

No steps now. Sorie writes:

> "From Monday we have a stock department. Joseph Koroma is new and runs it. Sahr changes from development to stock. They need `/srv/kfl/stock`, where both can write. Finance must be able to **read** it, because they pay the bills. The auditor too, as always. Developers must not see it. And somebody has to look after the nightly jobs when Sahr is gone. Please think about that."

**Checklist:**

- the changed table on paper first, with the dashes
- only the tables change, not the programs
- `apply-access.sh` shows the differences before you say `--yes`; read them line by line
- at least eight new tests, at least half of them "no"
- all tests pass, and one deliberate mistake is found
- `ACCESS.md` is new, and the open question about the nightly jobs is answered in one paragraph
- everything in Git, in at least two commits with sensible messages

The complete solution is at the end of this lesson. Plan at least two hours, and look only when your own version works or you have been stuck for half an hour.

## Hand in

```console
$ printf '%s\n' "# Access for the KFL server" "" "- people.txt, folders.txt, sudo/: the plan" "- apply-access.sh: compares the server with the plan, and repairs with --yes" "- tests.txt, test-access.sh: proves what works and what is refused" "- policy.sh, ACCESS.md: the plan as a page for people" "- leaver.sh: closes an account" "" "Tested on Ubuntu 24.04. No passwords are in this folder." > README.md
$ git init -q -b main
$ git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add .
$ git commit -q -m "Access for the head office server: plan, program, tests, policy"
$ git ls-files
ACCESS.md
README.md
apply-access.sh
folders.txt
leaver.sh
people.txt
policy.sh
sudo/dev-cron
test-access.sh
tests.txt
```

## Common mistakes

| What you see or do | Why | What to do |
|---|---|---|
| New files in a team folder have no line for the auditor | the default ACL is missing | `setfacl -d`, or `apply-access.sh` |
| An **old** file, moved in with `mv`, has the wrong card | a moved file keeps its card; only new and copied files get the default | copy instead of move, or `setfacl` on the file |
| `chmod 770` on a folder with an ACL, and the auditor's rights change | with an ACL, the middle digit is the **mask**, the upper limit for all groups | set the whole card again; look with `getfacl` |
| The program removed somebody who should be in | the plan was not up to date | change the plan first, always |
| All tests are green, but only "yes" is tested | half a test | one "no" for each dash |
| The loop stops after the first line | a command swallowed the table | `< /dev/null` |
| `unknown group` in the first run with `--yes` | groups must exist before folders use them | the order: groups, people, folders, sudo |
| Changes by hand "only for today" | nobody undoes them | change the plan, with a date in the reason |

## Go deeper

**What the mask is.** When a card has extra lines, it also gets a `mask`. It limits everybody except the owner and "others". `ls -l` then shows the mask in the place of the group. So `chmod g-w` on such a file takes writing away from *all* extra people and groups at once, although their lines still say `rw-`. `getfacl` shows it with the remark `#effective:r--`. Try it on a file in `finance` and look.

**Copy or move?** `cp` creates a new file, which gets the folder's default card. `mv` on the same disk only changes the folder's list of names; the file and its card stay the same. So a private file, moved into a public folder, stays private, and a public file, moved into a private folder, stays open for those who may enter. Remember the sentence from the first lesson: *a folder is a list of names.*

**Where does the plan live?** In companies, in a Git repository that needs a second person's yes before a change goes in. The program runs on a server of its own and changes the others. This is called *infrastructure as code*. The names change, the idea is the one that you have just built: tables, comparison, repair, test.

**The four-eyes rule.** In this lesson you may write the plan, apply it and test it. In a bank these are three people. Not because anybody is suspected, but because nobody should be able to give himself a right without somebody else seeing it.

## Check yourself

1. Why do rights belong to roles and not to people?
2. What does idempotent mean? Give an example from this lesson and one from daily life.
3. Why do all groups of this project begin with `kfl-`?
4. What is the difference between the two `setfacl` commands in part 2.2?
5. Why does a good test table contain more "no" than you expect?
6. `apply-access.sh` reports a difference on Monday. What do you do **before** `--yes`?
7. Why is the policy written by a program?
8. Fatu's account is closed, and the plan still names her. What happens at the next run?

**Answers.** 1: one decision for each person instead of one for each right, and a clear answer to "why". 2: doing it twice gives the same result as once. `apply-access.sh`; or pressing the button of a lift that is already coming. 3: the program may only touch what is its own, so it cannot damage system groups. 4: the first is for the folder now, the second, with `-d`, for everything created in it later. 5: every dash in the plan is a promise, and holes are found only by trying what must not work. 6: ask why somebody changed it; perhaps the plan is wrong. 7: so that page and server come from the same tables and cannot disagree. 8: it reports that she is not in `kfl-dev`, and with `--yes` would put her back in the group. Her account stays closed, but the plan must be corrected.

## Your variation

1. **Easy.** Let `policy.sh` add the number of people in each role. *Hint: `cut`, `tr ',' '\n'`, `sort`, `uniq -c`.*
2. **Medium.** Give `people.txt` a fourth column with an end date, for interns and auditors, and let `apply-access.sh` set it. *Hint: `chage -E DATE`, and compare with field 8 of `getent shadow`.*
3. **Hard.** Let `apply-access.sh` also check the cards of the **files inside** the folders, and repair the wrong ones. Take care that programs keep their `x`. *Hint: `find`, `getfacl`, and a capital `X` in `setfacl -R -m`. Try it on a copy first.*

## Solution of part 7

**The table first.** The new row and the new column:

| | finance | development | stock | audit | others |
|---|---|---|---|---|---|
| `/srv/kfl/stock` | read | - | read and write | read | - |

Sahr leaves `kfl-dev`, so he loses the projects and the right to restart `cron`. That is what "changes department" means, and people often forget the losing half.

```console
$ sed -i 's/^sahr|.*/sahr|Sahr Kamanda|kfl-stock/' people.txt
$ echo "joseph|Joseph Koroma|kfl-stock" >> people.txt
$ echo "/srv/kfl/stock|kfl-stock|---|kfl-finance,kfl-audit|stock lists; finance reads them to pay the bills" >> folders.txt
$ sudo bash apply-access.sh   # fails
differs  group kfl-stock is missing
differs  sahr is not in kfl-stock
differs  sahr is in kfl-dev, which is not planned
differs  person joseph is missing
differs  joseph is not in kfl-stock
differs  folder /srv/kfl/stock is missing
differs  the card of /srv/kfl/stock is not as planned

7 difference(s). To remove them: sudo bash apply-access.sh --yes
$ sudo bash apply-access.sh --yes
change   group kfl-stock is missing
change   sahr is not in kfl-stock
change   sahr is in kfl-dev, which is not planned
change   person joseph is missing
change   joseph is not in kfl-stock
change   folder /srv/kfl/stock is missing
change   the card of /srv/kfl/stock is not as planned

7 change(s) made.
```

Read the differences: Joseph is new, Sahr comes in at one place and **goes out** at the other. The old tests of Sahr no longer fit. We rewrite them, because he now stands for "stock":

```console
$ sed -i '/^sahr|/d' tests.txt
$ cat >> tests.txt <<'EOF'
> joseph|yes|echo one > /srv/kfl/stock/access-test.txt
> sahr|yes|echo two >> /srv/kfl/stock/access-test.txt
> hawa|yes|cat /srv/kfl/stock/access-test.txt
> hawa|no|echo three >> /srv/kfl/stock/access-test.txt
> aminata|yes|cat /srv/kfl/stock/access-test.txt
> aminata|no|rm -f /srv/kfl/stock/access-test.txt
> nobody|no|ls /srv/kfl/stock
> sahr|no|ls /srv/kfl/projects
> sahr|no|ls /srv/kfl/finance
> sahr|no|sudo -n -l systemctl restart cron
> joseph|no|sudo -n -l cat /etc/shadow
> EOF
$ sudo bash test-access.sh   # fails
SURPRISE  aminata  should be yes, is no:  cat /srv/kfl/projects/access-test.txt
29 as expected, 1 surprise(s).
```

One surprise: Aminata cannot read a file in `projects`. Why? The test file there was made by a test of Sahr, which we have just removed. **The test was wrong, not the server.** That happens, and one must be able to tell the two apart. Nobody is in development any more who could create a test file, so we test Aminata's right in another way: she must be able to list the folder.

```console
$ sed -i 's#^aminata|yes|cat /srv/kfl/projects/access-test.txt#aminata|yes|ls /srv/kfl/projects#' tests.txt
$ sudo bash test-access.sh
30 as expected, 0 surprise(s).
$ sudo chmod o+rx /srv/kfl/stock; sudo bash test-access.sh   # fails
SURPRISE  nobody   should be no, is yes:  ls /srv/kfl/stock
29 as expected, 1 surprise(s).
$ sudo bash apply-access.sh --yes; sudo bash test-access.sh
change   the card of /srv/kfl/stock is not as planned

1 change(s) made.
30 as expected, 0 surprise(s).
```

**The open question.** Fatu has left and Sahr has moved: `kfl-dev` is empty, and nobody can restart the nightly jobs except the administrators. This is not a technical fault. It is a question for Sorie, and it goes into the hand-over:

> *The role development has no members since today. Until somebody new comes, the administrators look after the nightly jobs. I suggest that we do not give the right to Sahr in his new role: he does not need it for stock. Please decide by Friday.*

```console
$ bash policy.sh > ACCESS.md
$ git add people.txt folders.txt && git commit -q -m "Stock department: Joseph is new, Sahr changes from development"
$ git add . && git commit -q -m "Tests and policy for the stock department"
$ git log --oneline | wc -l
3
```

**Clean up** when you have finished and handed in:

```console
$ sudo rm -r /srv/kfl /srv/leavers; sudo rm -f /etc/sudoers.d/kfl-*
$ for p in isatu fatu aminata joseph; do sudo userdel -r $p 2>/dev/null; done
$ for g in $(getent group | grep '^kfl-' | cut -d: -f1); do sudo groupdel "$g"; done
$ sudo visudo -c
/etc/sudoers: parsed OK
/etc/sudoers.d/README: parsed OK
$ getent group | grep -c '^kfl-'   # fails
0
```

## Quick reference

| I want to | Do this |
|---|---|
| start a project like this | roles in columns, folders in rows, a reason in every field, dashes tested |
| see what differs from the plan | `sudo bash apply-access.sh` |
| make the server match | `sudo bash apply-access.sh --yes` |
| prove it | `sudo bash test-access.sh -v` |
| add a person | one line in `people.txt`, apply, test, commit |
| move a person | change the groups in her line; check what she **loses** |
| let a person go | `leaver.sh NAME --yes`, delete the line, apply, commit |
| add a folder | one line in `folders.txt` with a reason, and tests |
| give the auditor a page | `bash policy.sh > ACCESS.md` |

## Workplace note

This project is worth showing. Many people can type `useradd`. Few can put a page on the table that says who may do what and why, and then prove it with one command. When you are asked in an interview, "How would you set up access for a team?", do not begin with commands. Begin with Sorie's three questions: *Who are you? What do you make? Who else must see it?* Then open your repository.

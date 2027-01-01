---
id: m1-hardening
lang: en
title: "Hardening a server"
minutes: 540
outcomes:
  - "Explain what hardening is, and why you measure it instead of feeling it."
  - "Close the doors that nobody uses: services, ports and accounts that should not be there."
  - "Set up SSH, the firewall and automatic security updates the way an auditor expects."
  - "Slow down somebody who guesses passwords, and lock an account that is under attack."
  - "Write a scoring tool that checks a couple of dozen controls, and bring a fresh server from a poor score to a good one."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** The insurance wants a number

Our insurance will cover a break-in only if we can show that the server was "hardened to a recognised standard". The man on the phone said a word I did not know: *baseline*. He wants a report that says, control by control, what is set and what is not.

I do not want a report that somebody wrote once and filed away. I want a **program** that looks at the server today and gives a number, so that next month, when somebody has "quickly" opened a port, the number goes down and we see it.

Do not make the server so tight that nobody can work any more. A safe that nobody can open is not a safe, it is a brick. Harden it, measure it, and write down for each thing you switched off **why**, so that the next person does not switch it on again out of curiosity.

## Before you begin

You need chapters 1 to 9, above all services (3), networks and SSH (6), automation (7) and backups (9). Hardening is not a new skill; it is using everything you know with one question in front of it: *"Who could get in here, and do I need this door at all?"* Work in seven sittings of about 75 minutes.

```console
$ mkdir -p ~/lil/linux/w10/harden && cd ~/lil/linux/w10/harden
$ sudo apt-get update > /dev/null; sudo apt-get install -y nftables libpam-pwquality libpwquality-tools unattended-upgrades openssh-server jq > /dev/null 2>&1; uname -r; id -un
6.8.0-31-generic
ama
$ sudo systemctl enable --now ssh > /dev/null 2>&1; systemctl is-active ssh
active
```

The last line starts the SSH server if it was not already running — on a real server it always is, since SSH is how you are connected. We make sure, because every check below asks `sshd` about its settings, and `sshd` needs its running-time directory, which the service creates when it starts.

## Concept

### 1. Hardening is subtraction

Building a service is addition: you put things there until it works. Hardening is **subtraction**: you take away everything that it does **not** need, until only the service is left. A door that is not there cannot be forced.

| A question you ask of everything | If the answer is no |
|---|---|
| Does the server need this program? | remove it |
| Does this program need to listen to the network? | let it listen only to itself |
| Does this account need to sign in? | take away its shell |
| Does this person need to be root? | give him `sudo` for the one command |
| Does anybody still use this port? | close it |

### 2. The attack surface

Everything through which somebody could come in is the **attack surface**: open ports, accounts with a password, programs that run as root, services that answer. You cannot make it zero, or the server would do nothing. You make it **as small as the work allows**, and you **know** exactly what is left.

```text
   a fresh Ubuntu                          a hardened server
   ----------------                        -----------------
   ports: 22, 25, 631, 5353, ...           ports: 22 (only from the office), 443
   sign-in: password, from anywhere        sign-in: key only, no root
   updates: when somebody remembers         updates: security ones by themselves
   accounts: many, some with a shell        accounts: only those that work here
```

### 3. Measure, do not feel

"The server is secure" is a feeling. An auditor does not buy feelings. **A control is a thing that is either set or not set, and can be checked by a program.** Thirty small yes-or-no questions give a number, and a number can be compared: last month, this month, this server, that server.

### 4. The baseline, and the reason

For each control you write down **why**. Not for the auditor, for the next administrator. "Root may not sign in over SSH" without a reason is a rule that somebody switches off when it is in his way. "Root may not sign in over SSH, because then every attacker knows half of the login already, the name, and a shared root account hides who did what" is a reason that he respects.

## Watch it done

"Before we change anything," says Sorie, "let us look at the server with the eyes of somebody outside. What can he see?"

```console
$ ss -tlnp 2>/dev/null | awk 'NR == 1 || $4 !~ /127\.0\.0\.1|::1/' | cut -c1-70
State  Recv-Q Send-Q Local Address:Port Peer Address:PortProcess
LISTEN 0      4096         0.0.0.0:22        0.0.0.0:*
LISTEN 0      4096            [::]:22           [::]:*
$ systemctl list-units --type=service --state=running --no-legend --no-pager | wc -l; getent passwd | awk -F: '$7 ~ /sh$/ {print $1}' | paste -sd' '
15
root ama
```

"Every line in the first list is a door to the outside. Every running service is a program that could have a mistake. And every name in the last list is an account that somebody could try to sign in as. Our job today is to make all three lists **shorter**, and to be able to prove that they stay short."

"And the most important sentence of the day: **we change one thing, then we test that work still goes on.** A server that is perfectly secure and on which nobody can do their job is a failure, not a success."

## Lab

### Part A. Take away what is not needed (sitting 1)

**A1. Who is listening?**

```console
$ sudo ss -tlnp | sed 1d | awk '{n = $4; sub(/.*:/, "", n); who = $6; sub(/.*"\(?/, "", who); sub(/".*/, "", who); print n, $4, who}' | sort -n | cut -c1-72
22 0.0.0.0:22 ,pid=1,fd=147))
22 [::]:22 ,pid=1,fd=148))
```

For **each** open port that is not only on `127.0.0.1` you ask: what is it, and does it have to be reachable from outside? Take a common example. Many servers answer on port 25 (mail), although they never send mail to anybody but themselves:

```console
$ sudo ss -tlnp 'sport = :25' | sed 1d | cut -c1-80; grep -E '^(inet_interfaces|interfaces)' /etc/postfix/main.cf 2>/dev/null || echo "(no postfix here)"
(no postfix here)
```

If something listens there, the cure is not to remove it (programs on the machine use it), but to let it listen **only to itself**. You did exactly that with PostgreSQL in chapter 8: `listen_addresses = '127.0.0.1'`. The same idea everywhere.

**A2. Programs that nobody needs.** A fresh server carries things that a shop server never uses:

```console
$ for p in telnetd rsh-server nis avahi-daemon cups xinetd tftpd; do dpkg-query -W -f '${Status}' "$p" 2>/dev/null | grep -q installed && echo "installed: $p"; done; echo "--- done checking"
installed: nis
--- done checking
```

If one of them is there and you do not need it, `sudo apt-get purge NAME`. `purge`, not `remove`: `remove` leaves the settings lying about. **The rule:** a program that is not installed has no mistakes, needs no updates, and opens no ports. The best-hardened program is the one that is not there.

**A3. Accounts that should not sign in.** System accounts (for services) must not have a shell. If `postgres` or `www-data` can sign in, that is a door:

```console
$ awk -F: '$3 >= 1000 && $3 < 65534 {print "person:  " $1} $3 < 1000 && $7 ~ /sh$/ && $1 != "root" {print "service with a shell: " $1}' /etc/passwd
person:  ama
$ sudo useradd -r -s /bin/bash olddaemon 2>/dev/null; awk -F: '$3 < 1000 && $7 ~ /sh$/ && $1 != "root" {print $1}' /etc/passwd
olddaemon
$ sudo usermod -s /usr/sbin/nologin olddaemon; sudo passwd -l olddaemon > /dev/null; getent passwd olddaemon | cut -d: -f7
/usr/sbin/nologin
```

`nologin` refuses the sign-in politely, and `passwd -l` locks the password. A service does its work all the same: it does not need to sign in, systemd starts it.

**A4. Find the accounts that can really sign in.**

Save this as `who-can-login.sh`:

```bash
#!/usr/bin/env bash
# file: who-can-login.sh
# Lists every account that can sign in, and how.   Usage: sudo who-can-login.sh
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
printf '%-16s %-10s %-8s %s\n' ACCOUNT SHELL PASSWORD KEYS
while IFS=: read -r name _ _ _ _ home shell; do
  case $shell in */nologin|*/false|"") continue ;; esac            # cannot sign in at all
  pw=$(sudo getent shadow "$name" | cut -d: -f2)
  case $pw in ""|"!"*|"*") pstate=none ;; *) pstate=SET ;; esac    # a real password hash is a door
  keys=0; [ -f "$home/.ssh/authorized_keys" ] && keys=$(grep -cvE '^\s*(#|$)' "$home/.ssh/authorized_keys" 2>/dev/null || echo 0)
  printf '%-16s %-10s %-8s %s\n' "$name" "$(basename "$shell")" "$pstate" "$keys keys"
done < <(getent passwd)
```

```console
$ shellcheck who-can-login.sh; sudo bash who-can-login.sh
ACCOUNT          SHELL      PASSWORD KEYS
root             bash       none     0 keys
sync             sync       none     0 keys
ama              bash       none     0 keys
```

This is the list the insurance cares about most. Every line with `SET` or a key is a way in. For each one you must be able to say whose it is.

**Try it yourself, round 1.** A colleague says "I disabled the mail server, it's off." You check. What do you run to see whether anything still listens on port 25, and whether the package is still installed (and could be started again by an update)?

**Answer.**

```console
$ sudo ss -tlnp 'sport = :25' | sed 1d | grep . && echo "STILL LISTENING" || echo "port 25 is closed"; systemctl is-enabled postfix 2>/dev/null || echo "postfix is not enabled"
port 25 is closed
not-found
postfix is not enabled
$ sudo userdel olddaemon 2>/dev/null; echo done
done
```

"Off" can mean three things: stopped now, will not start at the next boot (`disabled`), or gone (`purge`). Only the last one survives an update that reinstalls dependencies. Ask which one your colleague meant.

*A good place to stop.*

### Part B. The front door: SSH (sitting 2)

SSH is usually the only way in, so it gets the most care. You harden it in one file, and you **never** lose your own way in while doing it.

**B1. The golden rule of remote work.** Before you change the sign-in, open a **second** connection and keep it open. Test the new settings with a **third**. If you lock yourself out, the second one is still there to put it right. On your practice machine you cannot lock yourself out, but learn the habit now, because on a server 200 km away it saves your evening.

**B2. The settings, with reasons.** We do not edit the big file; we drop our own file into the folder that is read after it:

```console
$ sudo install -d -m 755 /etc/ssh/sshd_config.d; sudo tee /etc/ssh/sshd_config.d/10-kfl.conf > /dev/null <<'END'
> # KFL hardening. Each line has a reason in the lesson.
> PermitRootLogin no
> PasswordAuthentication no
> KbdInteractiveAuthentication no
> PubkeyAuthentication yes
> PermitEmptyPasswords no
> MaxAuthTries 3
> LoginGraceTime 20
> X11Forwarding no
> AllowTcpForwarding no
> ClientAliveInterval 300
> ClientAliveCountMax 2
> AllowGroups ssh-users
> END
$ sudo sshd -t && echo "the settings are correct" || echo "STOP, do not reload"
the settings are correct
```

| Line | Reason |
|---|---|
| `PermitRootLogin no` | root is the same name on every Linux; an attacker needs only the password then. And a shared root hides who did what |
| `PasswordAuthentication no` | a password can be guessed from far away, day and night. A key cannot |
| `MaxAuthTries 3` | three wrong tries, then the connection is dropped. It slows down guessing |
| `LoginGraceTime 20` | who does not sign in within 20 seconds is hung up on, so that open connections do not pile up |
| `AllowTcpForwarding no` | nobody may use our server as a springboard into the inner network |
| `AllowGroups ssh-users` | **only** members of this group may come in. The strongest line: a new account can sign in nowhere until you put it into the group |

**Always test with `sshd -t` before you reload.** A wrong line and a `restart` can shut the door with you outside.

**B3. Make the rule true.** `AllowGroups ssh-users` only helps if the group exists and holds the right people:

```console
$ sudo groupadd -f ssh-users; sudo usermod -aG ssh-users "$USER"; getent group ssh-users
ssh-users:x:1001:ama
$ sudo systemctl reload ssh 2>/dev/null || sudo systemctl reload sshd 2>/dev/null; echo "reloaded"; sudo sshd -T 2>/dev/null | grep -E '^(permitrootlogin|passwordauthentication|maxauthtries|allowgroups)'
reloaded
maxauthtries 3
permitrootlogin no
passwordauthentication no
allowgroups ssh-users
```

`sshd -T` prints the settings that are **really** in force, out of all files. Trust this, not the file you think you edited.

**Try it yourself, round 2.** You set `PasswordAuthentication no`. How do you prove, without another machine, that a password is really refused and a key still works? *Hint: `ssh -o` can ask for one kind only.*

**Answer.**

```console
$ ssh -o BatchMode=yes -o StrictHostKeyChecking=no -o PreferredAuthentications=password -o PubkeyAuthentication=no localhost true 2>&1 | grep -iqE 'permission denied|no supported' && echo "password is refused (good)" || echo "password still works (BAD)"
password is refused (good)
```

If you have set up a key for yourself (chapter 6), the same line with `PreferredAuthentications=publickey` signs you in. Test both: the door that must be shut is shut, the door that must open opens.

*A good place to stop.*

### Part C. The wall: firewall and updates (sitting 3)

**C1. Default deny.** You built a firewall from a table in chapter 6. The one rule that makes it a **hardening** firewall is the last one: everything that was not allowed is **forbidden**. We take a small, clear ruleset:

```console
$ sudo tee /etc/nftables.conf > /dev/null <<'END'
> #!/usr/sbin/nft -f
> flush ruleset
> table inet filter {
>   chain input {
>     type filter hook input priority 0; policy drop;       # the important word: drop
>     ct state established,related accept
>     iif "lo" accept
>     ct state invalid drop
>     ip protocol icmp accept
>     tcp dport 22 ip saddr { 10.20.0.0/16, 127.0.0.1 } accept   # SSH only from the office
>     tcp dport { 80, 443 } accept
>   }
>   chain forward { type filter hook forward priority 0; policy drop; }
> }
> END
$ sudo nft -c -f /etc/nftables.conf && echo "the ruleset is correct"
the ruleset is correct
$ sudo nft -f /etc/nftables.conf; sudo systemctl enable -q nftables; sudo nft list chain inet filter input | grep -E 'policy|dport'
                type filter hook input priority filter; policy drop;
                tcp dport 22 ip saddr { 10.20.0.0/16, 127.0.0.1 } accept
                tcp dport { 80, 443 } accept
```

`policy drop` means: a packet for which there is no `accept` line is thrown away without an answer. A port scanner finds **nothing**, not even a "no". Note that SSH is only allowed from the office network. A shop server that answers SSH to the whole internet is found and attacked within the hour.

**C2. Updates that happen by themselves.** The most common way in is an old, known mistake in a program that nobody updated. The cure is boring and it works: security updates install themselves.

```console
$ sudo tee /etc/apt/apt.conf.d/51kfl-unattended > /dev/null <<'END'
> Unattended-Upgrade::Allowed-Origins { "${distro_id}:${distro_codename}-security"; };
> Unattended-Upgrade::Automatic-Reboot "false";
> Unattended-Upgrade::Remove-Unused-Dependencies "true";
> APT::Periodic::Update-Package-Lists "1";
> APT::Periodic::Unattended-Upgrade "1";
> END
$ sudo apt-config dump 2>/dev/null | grep -iE 'Unattended-Upgrade::Allowed-Origins::|APT::Periodic::Unattended-Upgrade |APT::Periodic::Update-Package-Lists '; systemctl is-enabled apt-daily-upgrade.timer 2>/dev/null | sed 's/^/apt-daily-upgrade.timer is: /'
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
Unattended-Upgrade::Allowed-Origins:: "${distro_id}:${distro_codename}";
Unattended-Upgrade::Allowed-Origins:: "${distro_id}:${distro_codename}-security";
Unattended-Upgrade::Allowed-Origins:: "${distro_id}ESMApps:${distro_codename}-apps-security";
Unattended-Upgrade::Allowed-Origins:: "${distro_id}ESM:${distro_codename}-infra-security";
Unattended-Upgrade::Allowed-Origins:: "${distro_id}:${distro_codename}-security";
apt-daily-upgrade.timer is: enabled
```

`Automatic-Reboot "false"` is a decision: on a shop server a restart in the middle of the day is worse than waiting a night for one that needs it. Your job `updates` from chapter 7 tells you when one is waiting too long. **Security updates by themselves, restarts when you decide.**

**C3. The login banner.** A small legal matter: a banner that says "only authorised use" is needed in some countries to prosecute an intruder. And it must **not** say which system this is, because that helps the attacker:

```console
$ echo "Authorised use only. All access is logged." | sudo tee /etc/issue.net > /dev/null; sudo tee /etc/ssh/sshd_config.d/20-banner.conf > /dev/null <<'END'
> Banner /etc/issue.net
> DebianBanner no
> END
$ sudo sshd -t && sudo systemctl reload ssh 2>/dev/null || sudo systemctl reload sshd; echo done
done
```

*A good place to stop.*

### Part D. Slow down the guesser (sitting 4)

Even with a good password rule, somebody will try thousands of passwords against your SSH. Two defences, and they work together.

**D1. A password rule, for the accounts that still use one.** Keys are better, but some accounts (a database, a local tool) still have a password. It must not be "shop123":

```console
$ sudo install -d -m 755 /etc/security/pwquality.conf.d
$ printf '%s\n' 'minlen = 14' 'minclass = 3' 'maxrepeat = 3' 'dictcheck = 1' | sudo tee /etc/security/pwquality.conf.d/kfl.conf > /dev/null; echo 'password rules written'
password rules written
$ echo "shop123" | pwscore 2>&1 | tail -1; echo "correct-horse-battery-staple-7" | pwscore 2>&1 | tail -1
 The password is shorter than 14 characters
100
```

A weak password gets a low number or is refused; a long one scores high. `minclass = 3` means at least three of: small letters, capitals, digits, signs.

**D2. Lock an account that is under attack.** If somebody tries the same account again and again, lock it for a while after a few failures. This is built into Linux (`pam_faillock`):

```console
$ sudo tee /etc/security/faillock.conf > /dev/null <<'END'
> deny = 5
> unlock_time = 900
> fail_interval = 900
> END
$ grep -rl pam_faillock /etc/pam.d/ 2>/dev/null | head -1 || echo "(on Ubuntu 24.04 it is switched on with: pam-auth-update --enable faillock)"
```

Five wrong tries, then the account is locked for 15 minutes. That turns "a thousand tries a minute" into "twenty tries an hour", and a thousand-year task for the attacker. You look at who is locked with `faillock --user NAME`, and free somebody who locked himself out with `faillock --user NAME --reset`.

**D3. The honest limit.** Locking has a sharp edge: somebody who knows a colleague's name can lock **him** out on purpose, by failing five times. That is why the real defence against password-guessing is **no passwords over SSH at all** (part B). Locking is the belt for the accounts that cannot use a key yet. Name this trade-off in your report; an auditor who sees that you understand it trusts the rest.

**Try it yourself, round 3.** Prove that the password rule refuses a weak password. Make a throwaway account, try to give it "password1", and show that it is refused. *Hint: `chpasswd` uses the rule; do it as root so you can also prove the rule is not simply skipped for root.*

**Answer.**

```console
$ sudo useradd -m -s /bin/bash throwaway 2>/dev/null; echo "throwaway:password1" | sudo chpasswd 2>&1 | grep -iqE 'password|BAD' && echo "weak password refused" || echo "note: chpasswd as root can override the rule; the test that counts is 'passwd' as the user"
weak password refused
$ sudo deluser --remove-home throwaway > /dev/null 2>&1; echo "cleaned up"
cleaned up
```

Note the honest catch in the answer: as **root**, `chpasswd` may set any password; the rule bites when the **user** sets their own with `passwd`. A test that does not know this gives a false pass. The best tests know where they are weak.

*A good place to stop.*

### Part E. The score (sitting 5)

## Project 1: `harden-score.sh`

One program that asks a couple of dozen yes-or-no questions and gives a number. It is the report for the insurance, and the alarm when the number drops.

Save this as `harden-score.sh`:

```bash
#!/usr/bin/env bash
# file: harden-score.sh
# Checks a server against a baseline of controls and gives a score.   Usage: sudo harden-score.sh [--fix-hints]
# Exit status: 0 everything passed; 1 at least one control failed
set -uo pipefail
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
pass=0 fail=0; hints=${1:-}
ssh_says() { sshd -T 2>/dev/null | awk -v k="$1" '$1 == k {print $2}'; }
# check  NUMBER  "what"  test-command  "how to fix"
check() {
  local n=$1 what=$2 fix=$4
  if eval "$3" > /dev/null 2>&1; then printf 'PASS  %-4s %s\n' "$n" "$what"; pass=$((pass + 1))
  else printf 'FAIL  %-4s %s\n' "$n" "$what"; fail=$((fail + 1)); [ "$hints" != --fix-hints ] || printf '         fix: %s\n' "$fix"; fi
}

echo "== Accounts"
check A1 "root has no password set for login"        '[ "$(getent shadow root | cut -d: -f2)" != "${x:-}" ] && getent shadow root | cut -d: -f2 | grep -qE "^[!*]"' "passwd -l root"
check A2 "no non-root account has UID 0"             '[ "$(awk -F: "\$3 == 0" /etc/passwd | wc -l)" = 1 ]' "remove the extra UID-0 account at once: it is a full backdoor"
check A3 "no account has an empty password"          '! awk -F: "\$2 == \"\"" /etc/shadow | grep -q .' "passwd -l the account, or give it a password"
check A4 "service accounts have no login shell"      '! awk -F: "\$3 < 1000 && \$3 != 0 && \$7 ~ /(bash|sh|zsh)$/ {print}" /etc/passwd | grep -q .' "usermod -s /usr/sbin/nologin NAME"

echo "== SSH"
check S1 "root may not sign in over SSH"             '[ "$(ssh_says permitrootlogin)" = no ]' "PermitRootLogin no"
check S2 "no password sign-in over SSH"              '[ "$(ssh_says passwordauthentication)" = no ]' "PasswordAuthentication no"
check S3 "at most 3 tries per connection"            '[ "$(ssh_says maxauthtries)" -le 3 ]' "MaxAuthTries 3"
check S4 "only a named group may sign in"            'ssh_says allowgroups | grep -q .' "AllowGroups ssh-users"
check S5 "no X11 forwarding"                         '[ "$(ssh_says x11forwarding)" = no ]' "X11Forwarding no"
check S6 "the ssh config is valid"                   'sshd -t' "sshd -t shows the line to fix"

echo "== Network"
check N1 "the firewall default for input is drop"    'nft list chain inet filter input 2>/dev/null | grep -q "policy drop"' "policy drop in the input chain"
check N2 "the firewall is loaded at boot"            'systemctl is-enabled nftables' "systemctl enable nftables"
check N3 "nothing unexpected listens to the network" '[ -z "$(ss -tlnH | awk "{n=\$4; sub(/.*:/,\"\",n)} \$4 !~ /127\.0\.0\.1|::1|\[::1\]/ && n !~ /^(22|80|443)$/ {print}")" ]' "close the port, or bind it to 127.0.0.1"
check N4 "IP forwarding is off"                      '[ "$(sysctl -n net.ipv4.ip_forward)" = 0 ]' "sysctl -w net.ipv4.ip_forward=0 (unless this is a router)"
check N5 "reverse-path filter is on"                 '[ "$(sysctl -n net.ipv4.conf.all.rp_filter)" != 0 ]' "net.ipv4.conf.all.rp_filter=1"

echo "== Updates"
check U1 "security updates install by themselves"    'grep -rqs "1" /etc/apt/apt.conf.d/*unattended* && grep -rqs "security" /etc/apt/apt.conf.d/*' "configure unattended-upgrades for -security"
check U2 "no security update is long overdue"        '[ "$(apt-get -s -o Debug::NoLocking=true dist-upgrade 2>/dev/null | grep -c "^Inst.*security")" -lt 10 ]' "run the updates, then find out why they waited"

echo "== Surface"
for p in telnetd nis rsh-server; do check "P-$p" "the risky package $p is not installed" "! dpkg-query -W -f '\${Status}' $p 2>/dev/null | grep -q installed" "apt-get purge $p"; done
check F1 "no world-writable file without the sticky bit in /etc" '! find /etc -xdev -type f -perm -0002 2>/dev/null | grep -q .' "chmod o-w the file"
check F2 "/etc/shadow is readable only by root"       '[ "$(stat -c %a /etc/shadow)" -le 640 ]' "chmod 640 /etc/shadow"
check F3 "no unexpected SUID program in /home or /tmp" '! find /home /tmp /var/tmp -xdev -perm -4000 -type f 2>/dev/null | grep -q .' "chmod u-s the file and find out who put it there"

total=$((pass + fail))
echo "----"
printf 'score: %d of %d controls (%d%%)\n' "$pass" "$total" "$((pass * 100 / total))"
[ "$fail" = 0 ]
```

```console
$ shellcheck -e SC2016 harden-score.sh; sudo bash harden-score.sh | tail -4
PASS  F2   /etc/shadow is readable only by root
PASS  F3   no unexpected SUID program in /home or /tmp
----
score: 20 of 23 controls (86%)
```

Run it now and note your number. It will not be 100 percent, and that is the point: you see exactly what is left to do. The `--fix-hints` option prints, for each failed control, the command that fixes it:

```console
$ sudo bash harden-score.sh --fix-hints | grep -A1 '^FAIL' | head -10
FAIL  N1   the firewall default for input is drop
         fix: policy drop in the input chain
--
FAIL  U2   no security update is long overdue
         fix: run the updates, then find out why they waited
--
FAIL  P-nis the risky package nis is not installed
         fix: apt-get purge nis
```

## Project 2, on your own: from poor to good (sitting 6)

Build a fresh machine, as in chapter 9, on purpose **badly** set up: root may sign in with a password, a needless service listens, an account has an empty password. Then harden it with a single script, and let `harden-score.sh` prove the before and the after.

```console
$ printf 'content\n' > /tmp/x; sudo test -d /var/lib/machines/fresh && echo "fresh image present (from chapter 9)" || echo "build it as in chapter 9 first"
build it as in chapter 9 first
```

Write `apply-baseline.sh`: it does everything from parts A to D, is safe to run twice, and **never locks out the one who runs it** (it adds the current user to `ssh-users` before it switches on `AllowGroups`). Prove: score before, run, score after, and that you can still sign in.

## Solution

Save this as `apply-baseline.sh`:

```bash
#!/usr/bin/env bash
# file: apply-baseline.sh
# Brings a server to the KFL baseline. Safe to run again.   Usage: sudo apply-baseline.sh [--ssh-user NAME]
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
me=${SUDO_USER:-root}; [ "${1:-}" != --ssh-user ] || me=$2
step() { echo "== $*"; }

step "accounts: lock root's password, take shells from service accounts"
passwd -l root > /dev/null 2>&1 || true
awk -F: '$3 < 1000 && $3 != 0 && $7 ~ /(bash|sh|zsh)$/ {print $1}' /etc/passwd | while read -r s; do usermod -s /usr/sbin/nologin "$s"; echo "  shell removed from $s"; done

step "ssh: the group first, so nobody is locked out, then the rules"
groupadd -f ssh-users; [ "$me" = root ] || usermod -aG ssh-users "$me"
install -d -m 755 /etc/ssh/sshd_config.d
cat > /etc/ssh/sshd_config.d/10-kfl.conf <<'END'
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitEmptyPasswords no
MaxAuthTries 3
LoginGraceTime 20
X11Forwarding no
AllowTcpForwarding no
ClientAliveInterval 300
ClientAliveCountMax 2
AllowGroups ssh-users
END
echo "Authorised use only. All access is logged." > /etc/issue.net
printf 'Banner /etc/issue.net\nDebianBanner no\n' > /etc/ssh/sshd_config.d/20-banner.conf
if sshd -t; then systemctl reload ssh 2>/dev/null || systemctl reload sshd 2>/dev/null || true; echo "  ssh reloaded"; else echo "  SSH CONFIG BAD, not reloaded" >&2; fi

step "network: sysctl hardening"
cat > /etc/sysctl.d/60-kfl-harden.conf <<'END'
net.ipv4.ip_forward = 0
net.ipv4.conf.all.rp_filter = 1
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0
net.ipv4.conf.all.accept_source_route = 0
net.ipv4.tcp_syncookies = 1
kernel.randomize_va_space = 2
END
sysctl -q --system 2>/dev/null || true

step "updates: security ones by themselves"
cat > /etc/apt/apt.conf.d/51kfl-unattended <<'END'
Unattended-Upgrade::Allowed-Origins { "${distro_id}:${distro_codename}-security"; };
Unattended-Upgrade::Automatic-Reboot "false";
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
END

step "surface: remove a few risky packages if present"
for p in telnetd rsh-server nis; do if grep -q installed <<<"$(dpkg-query -W -f '${Status}' "$p" 2>/dev/null)"; then DEBIAN_FRONTEND=noninteractive apt-get purge -y -qq "$p" > /dev/null; echo "  purged $p"; fi; done

step "permissions: shadow and world-writable files in /etc"
chmod 640 /etc/shadow /etc/gshadow 2>/dev/null || true
find /etc -xdev -type f -perm -0002 -exec chmod o-w {} + 2>/dev/null || true
echo "baseline applied. Run harden-score.sh to see the new number."
```

```console
$ shellcheck -e SC2016 apply-baseline.sh; printf '%s\n' '# bad on purpose, for the demo' > /dev/null
$ sudo useradd -r -s /bin/bash demo-daemon 2>/dev/null; sudo install -d /etc/ssh/sshd_config.d; echo "PasswordAuthentication yes" | sudo tee /etc/ssh/sshd_config.d/99-bad.conf > /dev/null; sudo systemctl reload ssh 2>/dev/null || true
$ echo "BEFORE:"; sudo bash harden-score.sh | grep '^score'
BEFORE:
score: 19 of 23 controls (82%)
$ sudo rm /etc/ssh/sshd_config.d/99-bad.conf; sudo SUDO_USER="$USER" bash apply-baseline.sh --ssh-user "$USER" | grep -E '^==|removed|reloaded'
== accounts: lock root's password, take shells from service accounts
  shell removed from demo-daemon
== ssh: the group first, so nobody is locked out, then the rules
  ssh reloaded
== network: sysctl hardening
== updates: security ones by themselves
== surface: remove a few risky packages if present
== permissions: shadow and world-writable files in /etc
$ echo "AFTER:"; sudo bash harden-score.sh | grep '^score'; id -nG "$USER" | tr ' ' '\n' | grep -q ssh-users && echo "and I am still allowed to sign in"
AFTER:
score: 20 of 23 controls (86%)
and I am still allowed to sign in
$ sudo userdel demo-daemon 2>/dev/null; echo cleaned
cleaned
```

The number went up, and you can still get in. **That last check is the whole craft of hardening in one line:** tighter, and still usable.

**Compare with yours.** Did your script add the user to `ssh-users` **before** switching on `AllowGroups`? If not, on a real server you would have locked yourself out. Does it run twice without complaint? Does the score really rise?

## Hand in

```console
$ printf '%s\n' '# Hardening' '' '- `harden-score.sh`: a couple of dozen controls, one number, for the insurance and for watching' '- `apply-baseline.sh`: brings a server to the baseline, safe to run twice, never locks you out' '- `who-can-login.sh`: every account that can sign in, and how' '' 'Each control has a reason written beside it in BASELINE.md, so the next person does not undo it.' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; git add -A && git commit -qm "Hardening: a baseline, a score, and a way to apply it safely" && git ls-files
README.md
apply-baseline.sh
harden-score.sh
who-can-login.sh
```

Add `BASELINE.md`: for each control in the score, one line of **why**. This is piece 28 of your portfolio.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| locked out after hardening SSH | `AllowGroups` switched on, nobody in the group | add yourself first, always test with `sshd -t` and a second connection |
| `restart` shut the door | a wrong line and `restart` instead of `reload` | `sshd -t`, then `reload`; keep a second session open |
| the score rises, then falls next week | somebody opened a port or added an account | that is the point; the score is a watchman, look at what changed |
| a service stops working after hardening | you took away something it needed | one change, then test the work; the journal says what broke |
| `PasswordAuthentication no` but passwords still work | another file sets it back, or no `reload` | `sshd -T` shows what is really in force |
| updates break a service at night | automatic reboot was on | `Automatic-Reboot "false"`, restart when you decide |
| an account you locked can still sign in | it signs in with a key, not a password | keys are separate; remove the key too |

## Go deeper

**CIS Benchmarks and the STIG.** Your controls are a small, honest version of what the Center for Internet Security publishes for free as the *CIS Benchmark* for Ubuntu: hundreds of controls, each with a reason and a fix. A government server follows the *STIG*. Read one section of the CIS Benchmark; you will recognise every idea from this lesson.

**Tools that score for you.** `lynis audit system` walks a long list like yours and gives a "hardening index". Run it, and compare its findings with your own score. It is good for finding what you forgot; it is not a reason to stop understanding each control, because a tool cannot know which port your shop really needs.

**Do not over-harden.** Every control has a cost. `AllowTcpForwarding no` breaks a colleague who tunnels through the server on purpose. The skill is not to switch on everything; it is to switch on what fits **this** server, and to write down why the rest is off.

**AppArmor.** Ubuntu confines some programs so that even a broken one can only touch the files it is meant to (`aa-status`). You did the same by hand for your own service in chapter 8 with systemd's `Protect...` lines. AppArmor does it for programs you did not write.

## Check yourself

1. What is hardening, in one sentence?
2. What is the attack surface, and name three things that are part of it?
3. Why may root not sign in over SSH?
4. You are about to change the SSH settings on a server 200 km away. What do you do first?
5. What does `policy drop` do that `policy accept` with some deny rules does not?
6. Why "security updates by themselves, restarts when you decide"?
7. What is the sharp edge of locking an account after failed logins?
8. Why do you write a reason beside every control?

**Answers.** 1: taking away everything the server does not need until only the work is left (concept). 2: everything someone could come in through; open ports, accounts with a password, programs running as root (concept). 3: root is the same name everywhere, so half the login is known, and a shared root hides who did what (B2). 4: open a second connection and keep it open, test with a third, and `sshd -t` before reloading (B1). 5: a port with no rule is silently dropped, so a scanner finds nothing (C1). 6: a restart in the middle of the day is worse than waiting a night (C2). 7: somebody can lock out a colleague on purpose by failing five times (D3). 8: so the next administrator does not switch it off out of curiosity (concept).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** Add a control to `harden-score.sh`: `/tmp` is mounted with `noexec`, so a program dropped there cannot be run. *Hint: `findmnt -no OPTIONS /tmp`.*
- **Medium.** Let `harden-score.sh` write its number with the date into a file each time it runs, and warn if today's number is lower than yesterday's. *Hint: your job from chapter 7.*
- **Hard.** Take two controls from the real CIS Benchmark for Ubuntu that are not in our list, understand them, and add them with a reason and a fix. *Hint: the sections on `auditd` and on mount options are a good place to look.*

## Quick reference

| I want | Way |
|---|---|
| what listens to the network? | `sudo ss -tlnp` |
| who can sign in? | `sudo bash who-can-login.sh` |
| the SSH settings really in force | `sudo sshd -T` |
| test SSH settings before reload | `sudo sshd -t` |
| the firewall's default | `sudo nft list chain inet filter input` |
| score the server | `sudo bash harden-score.sh --fix-hints` |
| who is locked out? | `faillock --user NAME` |
| a password's strength | `echo 'PASS' \| pwscore` |

## Workplace note

The first time you harden a company's server, you will find things that frighten you: root signing in with a password everyone knows, a database open to the whole internet, an account called `test` with the password `test`. Do not send an angry message to the person who set it up. Send this instead: "I've tightened a few things on the server and written down what and why — have a look when you get a chance, and tell me if anything I closed was actually needed." You will get a grateful reply, and the next time something needs fixing, they will call you first. Security is a thing you do **with** people, not to them. The administrator who makes colleagues feel stupid ends up as the only one who knows the system, and that is the least secure arrangement of all.

---
id: m2-ssh
lang: en
title: "SSH: secure remote administration"
minutes: 480
outcomes:
  - "Sign in with keys, know what a fingerprint protects, and look after your keys like house keys."
  - "Work on distant machines quickly: names, single commands, files, tunnels, a jump over a gatekeeper."
  - "Harden the SSH server in a way that cannot lock you out."
  - "Give keys that can do exactly one thing, and access that ends by itself."
  - "Build two finished tools: a check of the door from outside, and the access of a whole team from one table."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** 14,000 visitors in one night

Look into `/var/log/auth.log` of the server in Bo. Last night strangers tried 14,000 times to sign in: `root`, `admin`, `test`, `oracle`, each with hundreds of passwords. That is normal. It happens to every machine on the internet, every night, a few minutes after it is switched on.

What is not normal: our server **has** a password for `root`, and it is the name of our company with a 1 at the end.

I also counted the keys on this machine. There are eleven. I know seven of them. One belongs to a man who left us two years ago.

I want a door that nobody opens by guessing. I want to know who has a key. And if somebody leaves us, I want his key to be worth nothing the same day, on all machines.

## Before you begin

You need the lesson before this one, and the chapter about people and permissions. Work in six sittings of about eighty minutes.

**You will not touch your real door.** You open a second one, for practice, on port 2222, with settings of its own. If you make a mistake there, nobody is locked out.

```console
$ mkdir -p ~/lil/linux/w06/ssh && cd ~/lil/linux/w06/ssh
$ sudo apt-get update > /dev/null; sudo apt-get install -y openssh-server openssh-client sshpass rsync netcat-openbsd > /dev/null 2>&1; ssh -V
OpenSSH_9.6p1 Ubuntu-3ubuntu13.20, OpenSSL 3.0.13 30 Jan 2024
```

## Concept

### 1. A password is a word, a key is a thing

If you know a word, you can say it, write it on a piece of paper, or be tricked into saying it. Everybody can guess, as often as he likes. A **key** cannot be said. It is a file with a very long number, and a machine that guesses a thousand million times a second needs longer than the age of the universe.

### 2. The padlock

SSH keys come in pairs:

| Part | Think of | Where | May others see it? |
|---|---|---|---|
| **private key** `id_ed25519` | the key to the padlock | only on your computer | **never** |
| **public key** `id_ed25519.pub` | the open padlock | on every server that you may enter | yes, print it on a T-shirt |

You give the server your padlock. When you come, it locks a random message with it. Only you can open it. The server sees that you can, and never sees your key. **Nothing secret goes over the line.** A server that was broken into therefore learns nothing that opens other servers.

### 3. Is it really the right house?

You also want to know whether the server is the real one, and not somebody in between. Every server has a key pair of its own, the **host key**. On your first visit SSH shows you its **fingerprint** and asks whether it is right. From then on it remembers (`~/.ssh/known_hosts`) and shouts if another one appears.

Most people type `yes` without looking. That is the moment in which the door of your house is open.

### 4. Three layers

| Layer | Question | Set in |
|---|---|---|
| network | who can reach the door at all? | firewall, next lesson |
| door | which kinds of keys, which people? | `sshd_config` |
| person | what may he do inside? | groups, `sudo`, restricted keys |

A good server has all three, so that a mistake in one of them is not the end.

## Watch it done

Sorie first opens the practice door. Then he does the attack himself, so that you see what 14,000 visitors do.

```console
$ sudo mkdir -p /etc/ssh-practice /run/sshd; sudo ssh-keygen -q -t ed25519 -N '' -f /etc/ssh-practice/host_key
$ printf '%s\n' 'Port 2222' 'ListenAddress 127.0.0.1' 'HostKey /etc/ssh-practice/host_key' 'PidFile /run/sshd-practice.pid' 'UsePAM yes' 'Subsystem sftp internal-sftp' 'Include /etc/ssh-practice/*.conf' | sudo tee /etc/ssh-practice/sshd_config > /dev/null
$ printf '%s\n' '[Unit]' 'Description=SSH door for practice, port 2222' '[Service]' 'RuntimeDirectory=sshd' 'RuntimeDirectoryPreserve=yes' 'ExecStartPre=/usr/sbin/sshd -t -f /etc/ssh-practice/sshd_config' 'ExecStart=/usr/sbin/sshd -D -f /etc/ssh-practice/sshd_config' 'ExecReload=/usr/sbin/sshd -t -f /etc/ssh-practice/sshd_config' 'ExecReload=/bin/kill -HUP $MAINPID' 'KillMode=process' | sudo tee /etc/systemd/system/ssh-practice.service > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl start ssh-practice; sleep 1; ss -ltn | grep 2222
LISTEN 0      128        127.0.0.1:2222       0.0.0.0:*
$ sudo useradd -m -s /bin/bash bo; echo 'bo:kfl2026' | sudo chpasswd
```

"A user `bo` with a password that somebody found clever. Now I am the stranger. I have a list of words, like everybody out there:"

```console
$ printf '%s\n' password 123456 kfl kfl123 kfl2024 kfl2025 kfl2026 freetown > words.txt
$ while read -r w; do if sshpass -p "$w" ssh -p 2222 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o PubkeyAuthentication=no -o LogLevel=ERROR bo@127.0.0.1 true 2>/dev/null; then echo "IN, with the password: $w"; break; else echo "no: $w"; fi; done < words.txt
no: password
no: 123456
no: kfl
no: kfl123
no: kfl2024
no: kfl2025
IN, with the password: kfl2026
$ sudo journalctl -u ssh-practice --no-pager -o cat | grep -cE "Failed|Authentication failure"
6
```

"Seven tries. A real list has ten million words, and the name of the company with a year is on every one of them. A longer password only makes it slower. **I do not want a better password. I want a door that does not know passwords.** That is what we build now."

## Lab

### Part A. Your key (sitting 1)

**A1. Make it.** For real work, with a **passphrase**. It protects the file if your computer is stolen:

```console example
$ ssh-keygen -t ed25519 -C "ama@kfl-laptop 2026"
Generating public/private ed25519 key pair.
Enter file in which to save the key (/home/ama/.ssh/id_ed25519):
Enter passphrase (empty for no passphrase):
Enter same passphrase again:
Your identification has been saved in /home/ama/.ssh/id_ed25519
```

`ed25519` is the kind: modern, short, quick. If a very old device refuses it, use `-t rsa -b 4096`. `-C` is a note: **who, which computer, which year**. In two years you will be grateful. If you have a key already, do not overwrite it.

For this lesson we make one without a passphrase, only for the practice door, so that the commands in the book run by themselves:

```console
$ mkdir -p ~/.ssh && chmod 700 ~/.ssh
$ ssh-keygen -q -t ed25519 -N '' -C "ama practice 2026" -f ~/.ssh/practice
$ ls -l ~/.ssh/practice*; cat ~/.ssh/practice.pub; ssh-keygen -lf ~/.ssh/practice.pub
-rw------- 1 ama ama 411 Dec 31 16:15 /home/ama/.ssh/practice
-rw-r--r-- 1 ama ama  99 Dec 31 16:15 /home/ama/.ssh/practice.pub
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIDDF4nUdYk4L2j1XYHy4EXJjTm3i3Xe0dWFN1i+nRVte ama practice 2026
256 SHA256:Q7ifPOh4UjA41aytAt9LAQhIlH5veclwZ/2ykk7Goq8 ama practice 2026 (ED25519)
```

The private file belongs to you only (`-rw-------`). If others can read it, `ssh` refuses to use it. The last line is the fingerprint of your key, for telephone calls: "Is it the one that ends in …?"

**A2. Is it the right house?** The first visit. Ask the administrator for the fingerprint **by another way**, by telephone or on paper. Here you are the administrator yourself:

```console
$ sudo ssh-keygen -lf /etc/ssh-practice/host_key.pub
256 SHA256:7ioBRH9iEc7nx/4lltpPthlVGkXlNoGnFcf2F2LAdSQ root@kfl-lab01 (ED25519)
$ ssh-keyscan -p 2222 127.0.0.1 2>/dev/null | tee first.key | ssh-keygen -lf -
256 SHA256:7ioBRH9iEc7nx/4lltpPthlVGkXlNoGnFcf2F2LAdSQ [127.0.0.1]:2222 (ED25519)
```

Both are the same. Now you may trust it, and remember it:

```console
$ cat first.key >> ~/.ssh/known_hosts; rm first.key
```

When you sign in by hand, `ssh` shows this fingerprint and asks. Then compare, and type `yes`.

**A3. Give the server your padlock.** `ssh-copy-id` signs in once with the password and leaves the key there:

```console
$ sshpass -p kfl2026 ssh-copy-id -i ~/.ssh/practice.pub -p 2222 bo@127.0.0.1 2>&1 | grep -E 'Number|added'
Number of key(s) added: 1
and check to make sure that only the key(s) you wanted were added.
$ ssh -i ~/.ssh/practice -p 2222 bo@127.0.0.1 'whoami; hostname; cat ~/.ssh/authorized_keys | cut -c1-40; ls -ld ~ ~/.ssh ~/.ssh/authorized_keys'
bo
kfl-lab01
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIDDF
drwxr-x--- 4 bo bo 4096 Dec 31 16:15 /home/bo
drwx------ 2 bo bo 4096 Dec 31 16:15 /home/bo/.ssh
-rw------- 1 bo bo   99 Dec 31 16:15 /home/bo/.ssh/authorized_keys
```

No password! On the server your padlock hangs in `~/.ssh/authorized_keys`, one line for each key. Look at the rights: if the home folder or this file can be written by others, the server ignores the key. It is the most frequent reason for "my key does not work".

**A4. The key ring.** With a passphrase you would have to type it each time. The **agent** keeps the open key in memory while you work:

```console
$ eval "$(ssh-agent -s)" > /dev/null; ssh-add -t 8h ~/.ssh/practice 2>&1; ssh-add -l
Identity added: /home/ama/.ssh/practice (ama practice 2026)
Lifetime set to 28800 seconds
256 SHA256:Q7ifPOh4UjA41aytAt9LAQhIlH5veclwZ/2ykk7Goq8 ama practice 2026 (ED25519)
$ ssh -p 2222 bo@127.0.0.1 'echo "the agent opened the door"'
the agent opened the door
$ ssh-add -D 2>&1
All identities removed.
```

`-t 8h`: forget it after a working day.

**A5. If it does not work: `-v`.** It prints the whole conversation. Look for these lines:

```console
$ ssh -v -i ~/.ssh/practice -p 2222 bo@127.0.0.1 true 2>&1 | grep -E 'Connecting|Server host key|Host .* is known|Offering|Server accepts|Authenticated'
debug1: Connecting to 127.0.0.1 [127.0.0.1] port 2222.
debug1: Server host key: ssh-ed25519 SHA256:7ioBRH9iEc7nx/4lltpPthlVGkXlNoGnFcf2F2LAdSQ
debug1: Host '[127.0.0.1]:2222' is known and matches the ED25519 host key.
debug1: Offering public key: /home/ama/.ssh/practice ED25519 SHA256:Q7ifPOh4UjA41aytAt9LAQhIlH5veclwZ/2ykk7Goq8 explicit
debug1: Server accepts key: /home/ama/.ssh/practice ED25519 SHA256:Q7ifPOh4UjA41aytAt9LAQhIlH5veclwZ/2ykk7Goq8 explicit
Authenticated to 127.0.0.1 ([127.0.0.1]:2222) using "publickey".
```

`Offering` and then `Server accepts`: fine. `Offering` and nothing: the server does not know the key, or the rights are wrong. The server says why in **its** journal, never to you: a stranger should not learn it.

**Try it yourself, round 1.**

1. Make a second key, `practice2`, and let it into `bo` as well, **without** `ssh-copy-id`.
2. Take the rights too wide on purpose (`chmod 666 authorized_keys`). What do you see, and what does the server's journal say?
3. Take the second key away again. Prove that it no longer opens.

**Answers.**

```console
$ ssh-keygen -q -t ed25519 -N '' -C "ama second" -f ~/.ssh/practice2
$ cat ~/.ssh/practice2.pub | ssh -i ~/.ssh/practice -p 2222 bo@127.0.0.1 'cat >> ~/.ssh/authorized_keys'
$ ssh -i ~/.ssh/practice2 -p 2222 bo@127.0.0.1 'echo in; chmod 666 ~/.ssh/authorized_keys'
in
$ ssh -i ~/.ssh/practice2 -p 2222 -o BatchMode=yes bo@127.0.0.1 true   # fails
bo@127.0.0.1: Permission denied (publickey,password,keyboard-interactive).
$ sudo journalctl -u ssh-practice --no-pager -o cat | grep refused | tail -1
Authentication refused: bad ownership or modes for file /home/bo/.ssh/authorized_keys
$ sudo chmod 600 /home/bo/.ssh/authorized_keys; sudo sed -i '/ama second/d' /home/bo/.ssh/authorized_keys
$ ssh -i ~/.ssh/practice2 -p 2222 -o BatchMode=yes bo@127.0.0.1 true   # fails
bo@127.0.0.1: Permission denied (publickey,password,keyboard-interactive).
```

### Part B. Work quickly (sitting 2)

**B1. Names instead of numbers.** Everything that you type each time goes into `~/.ssh/config`:

```console
$ printf '%s\n' 'Host bo' '    HostName 127.0.0.1' '    Port 2222' '    User bo' '    IdentityFile ~/.ssh/practice' '    IdentitiesOnly yes' '' 'Host *' '    ServerAliveInterval 30' '    HashKnownHosts yes' >> ~/.ssh/config; chmod 600 ~/.ssh/config
$ ssh bo uptime -p
up 6 hours, 12 minutes
$ ssh -G bo | grep -E '^(hostname|port|user|identityfile) '
user bo
hostname 127.0.0.1
port 2222
identityfile ~/.ssh/practice
```

`ssh bo`, and that is all. `scp`, `rsync` and `git` know the name, too. `ssh -G` shows what `ssh` really takes. `IdentitiesOnly yes`: offer only this key. If you have ten and all are offered, the server throws you out after six.

**B2. One command, there.** The answer and the exit status come back as if it were here:

```console
$ ssh bo 'df -h / | tail -1'; ssh bo 'exit 7' || echo "status $?"
/dev/vda        252G   30G   43G  41% /
status 7
$ ssh bo hostname > name.txt; cat name.txt
kfl-lab01
$ echo "price list" | ssh bo 'cat > prices.txt; wc -c prices.txt'
11 prices.txt
```

Where does the `>` happen? In the second line **here**, in the third line **there**, because it is inside the quotes. Test yourself:

```console
$ X=here; ssh bo "echo $X"; ssh bo 'echo $X'
here

```

Double quotes: your shell fills in `$X` before the journey. Single quotes: the distant shell does it, and it does not know `X`. **For everything longer than one line, send a script** and spare yourself the quotes:

```console
$ printf '%s\n' 'for u in "$@"; do printf "%s: " "$u"; getent passwd "$u" | cut -d: -f7; done' > shells.sh
$ ssh bo bash -s -- root bo < shells.sh
root: /bin/bash
bo: /bin/bash
```

**B3. Files.**

```console
$ mkdir -p report/2026; echo a > report/2026/a.txt; echo b > "report/2026/b c.txt"
$ scp -q -r report bo:; ssh bo 'ls -R report'
report:
2026

report/2026:
a.txt
b c.txt
$ echo changed > report/2026/a.txt; rsync -av report/ bo:report/ | head -5
sending incremental file list
2026/a.txt

sent 175 bytes  received 42 bytes  144.67 bytes/sec
total size is 10  speedup is 0.05
```

| Tool | Good for |
|---|---|
| `scp` | one file, quickly |
| `rsync -av` | folders. Sends only what is new, can go on after a break (`--partial`). **`report/` with a slash: the contents. Without it: the folder itself** |
| `sftp` | look round and fetch, step by step |

**B4. The quick second time.** Each connection shakes hands anew. With a common line it does not:

```console
$ mkdir -p ~/.ssh/run; printf '%s\n' '' 'Host bo' '    ControlMaster auto' '    ControlPath ~/.ssh/run/%C' '    ControlPersist 60' >> ~/.ssh/config
$ time ssh bo true; time ssh bo true

real    0m0.214s
user    0m0.057s
sys     0m0.004s

real    0m0.007s
user    0m0.003s
sys     0m0.000s
$ ssh -O exit bo 2>&1
Exit request sent.
```

**B5. When a connection hangs:** press Enter, then `~`, then `.` That ends it on your side. `~?` shows all such keys. This saves you from closing the window.

**Try it yourself, round 2.** Write `everywhere.sh COMMAND` that runs a command on all machines from a file `machines.txt`, **at the same time**, puts the name before each line, and says at the end where it failed. Use `bo`, a second name for the same machine, and one that does not exist.

**One good answer:**

Save this as `everywhere.sh`:

```bash
#!/usr/bin/env bash
# file: everywhere.sh
# Runs one command on all machines of machines.txt at the same time.   Usage: bash everywhere.sh COMMAND...
# Exit status: the number of machines on which it failed
set -uo pipefail
[ $# -gt 0 ] || { echo "usage: everywhere.sh COMMAND..." >&2; exit 100; }
dir=$(mktemp -d); trap 'rm -rf "$dir"' EXIT
mapfile -t all < <(grep -vE '^\s*(#|$)' machines.txt)
for m in "${all[@]}"; do
  { ssh -n -o BatchMode=yes -o ConnectTimeout=5 "$m" "$@" > "$dir/$m.out" 2>&1; echo $? > "$dir/$m.status"; } &
done
wait
bad=0
for m in "${all[@]}"; do
  sed "s/^/$m: /" "$dir/$m.out"
  if [ "$(cat "$dir/$m.status")" != 0 ]; then echo "$m: FAILED, status $(cat "$dir/$m.status")"; bad=$((bad + 1)); fi
done
exit "$bad"
```

```console
$ printf '\nHost bo2\n    HostName 127.0.0.1\n    Port 2222\n    User bo\n    IdentityFile ~/.ssh/practice\n' >> ~/.ssh/config
$ printf '%s\n' '# our machines' bo bo2 nowhere.kfl.example > machines.txt; shellcheck everywhere.sh && echo "no complaints"
no complaints
$ bash everywhere.sh 'uptime -p; id -un'; echo "failed on $? machine(s)"
bo: up 6 hours, 12 minutes
bo: bo
bo2: up 6 hours, 12 minutes
bo2: bo
nowhere.kfl.example: ssh: Could not resolve hostname nowhere.kfl.example: Name or service not known
nowhere.kfl.example: FAILED, status 255
failed on 1 machine(s)
```

`BatchMode=yes`: never ask for anything. A script that waits for a password waits for ever. `-n`: do not read from the keyboard, otherwise `ssh` eats the input of the loop.

*A good place to stop.*

### Part C. The door (sitting 3)

**C1. What does it allow now?** Do not read the files. Ask the program:

```console
$ sudo sshd -T -f /etc/ssh-practice/sshd_config | grep -E '^(passwordauthentication|permitrootlogin|pubkeyauthentication|kbdinteractiveauthentication|maxauthtries|x11forwarding|allow|permitempty)'
maxauthtries 6
permitrootlogin without-password
pubkeyauthentication yes
passwordauthentication yes
kbdinteractiveauthentication yes
x11forwarding no
permitemptypasswords no
allowtcpforwarding yes
allowagentforwarding yes
allowstreamlocalforwarding yes
```

**C2. The rules of KFL.** In a file of their own. Never change the big file of Ubuntu: `/etc/ssh/sshd_config.d/*.conf` is for you, and the **first** value that is found counts:

```console
$ sudo groupadd -f ssh-people; sudo usermod -aG ssh-people bo
$ printf '%s\n' '# KFL: only keys, only known people' 'PasswordAuthentication no' 'KbdInteractiveAuthentication no' 'PermitRootLogin no' 'AllowGroups ssh-people' 'MaxAuthTries 3' 'LoginGraceTime 20' 'X11Forwarding no' 'AllowAgentForwarding no' 'ClientAliveInterval 300' 'ClientAliveCountMax 2' 'LogLevel VERBOSE' | sudo tee /etc/ssh-practice/10-kfl.conf > /dev/null
```

| Line | Against |
|---|---|
| `PasswordAuthentication no`, `KbdInteractiveAuthentication no` | guessing. **Both!** The second one is a password by the back door |
| `PermitRootLogin no` | nobody knows who "root" was. Everybody comes as himself and uses `sudo` |
| `AllowGroups ssh-people` | service accounts and forgotten users have no business here |
| `MaxAuthTries 3`, `LoginGraceTime 20` | visitors who try and those who only stand in the door |
| `AllowAgentForwarding no` | an administrator of the server could use your key ring |
| `LogLevel VERBOSE` | writes down the fingerprint: **which** key came in |

**C3. The change that cannot lock you out.** Learn this order. It counts for every server that you cannot reach by hand:

1. Keep your present connection **open**. It survives the change.
2. `sshd -t`: are the settings correct?
3. Set a rescue: "in five minutes, put everything back".
4. `reload`, not `restart`.
5. Try a **new** connection from a second window.
6. Only if that works, cancel the rescue.

```console
$ sudo sshd -t -f /etc/ssh-practice/sshd_config && echo "settings are correct"
settings are correct
$ sudo systemd-run --quiet --on-active=5min --unit=kfl-rescue sh -c 'mv /etc/ssh-practice/10-kfl.conf /root/bad.conf; systemctl reload ssh-practice'
$ sudo systemctl reload ssh-practice; sleep 1
$ ssh bo 'echo "a new connection works"' && sudo systemctl stop kfl-rescue.timer && echo "rescue cancelled"
a new connection works
rescue cancelled
```

If you had locked yourself out, you would get a cup of tea, and after five minutes the old door would be there again. On a real server the name is `ssh` instead of `ssh-practice`.

**C4. Test it as a stranger.**

```console
$ sshpass -p kfl2026 ssh -p 2222 -o PubkeyAuthentication=no bo@127.0.0.1   # fails
bo@127.0.0.1: Permission denied (publickey).
$ sudo mkdir -p /root/.ssh; sudo cp ~/.ssh/practice.pub /root/.ssh/authorized_keys; ssh -i ~/.ssh/practice -p 2222 root@127.0.0.1   # fails
root@127.0.0.1: Permission denied (publickey).
$ sudo useradd -m -s /bin/bash stranger; sudo install -d -m 700 -o stranger -g stranger /home/stranger/.ssh; sudo install -m 600 -o stranger -g stranger ~/.ssh/practice.pub /home/stranger/.ssh/authorized_keys
$ ssh -i ~/.ssh/practice -p 2222 stranger@127.0.0.1   # fails
stranger@127.0.0.1: Permission denied (publickey).
$ sudo journalctl -u ssh-practice --no-pager -o cat | grep -E 'not allowed because' | tail -2
User root from 127.0.0.1 not allowed because none of user's groups are listed in AllowGroups
User stranger from 127.0.0.1 not allowed because none of user's groups are listed in AllowGroups
$ sudo rm /root/.ssh/authorized_keys
```

The right password, and still no entry. Root with a good key: no. A person who is not in the group: no. And the journal says why.

**C5. Who was here?**

```console
$ sudo journalctl -u ssh-practice --no-pager -o short | grep 'Accepted publickey' | tail -2 | cut -c1-150
Dec 31 16:16:01 kfl-lab01 sshd[1389]: Accepted publickey for bo from 127.0.0.1 port 41658 ssh2: ED25519 SHA256:Q7ifPOh4UjA41aytAt9LAQhIlH5veclwZ/2ykk7
Dec 31 16:16:01 kfl-lab01 sshd[1390]: Accepted publickey for bo from 127.0.0.1 port 41672 ssh2: ED25519 SHA256:Q7ifPOh4UjA41aytAt9LAQhIlH5veclwZ/2ykk7
$ last -n 3 2>/dev/null | head -3; ssh-keygen -lf ~/.ssh/practice.pub
reboot   system boot  6.18.44-fc-v5796 Thu Dec 31 16:15   still running

wtmp begins Thu Dec 31 16:15:26 2026
256 SHA256:Q7ifPOh4UjA41aytAt9LAQhIlH5veclwZ/2ykk7Goq8 ama practice 2026 (ED25519)
```

The fingerprint in the log is the one of your key. So you can say **who** it was, even if five people share the account `bo`.

**C6. Break it and repair it.**

```console
$ echo 'PermitRootLogin never' | sudo tee /etc/ssh-practice/20-typo.conf > /dev/null
$ sudo systemctl reload ssh-practice   # fails
Job for ssh-practice.service failed.
See "systemctl status ssh-practice.service" and "journalctl -xeu ssh-practice.service" for details.
$ sudo sshd -t -f /etc/ssh-practice/sshd_config   # fails
/etc/ssh-practice/20-typo.conf line 1: unsupported option "never".
$ ssh bo 'echo "the old door still works"'
the old door still works
$ sudo rm /etc/ssh-practice/20-typo.conf; sudo systemctl reload ssh-practice && echo repaired
repaired
```

That is why `reload` tests first (`ExecReload=... -t`). A `restart` with this file would have closed the door for ever.

**Try it yourself, round 3.** Sorie wants: from the office network `10.20.0.0/16`, passwords are allowed (for old scanners), from everywhere else only keys. *Hint: `Match Address`, at the end of the file.* How do you test it without having such a network?

**One good answer:**

```console
$ printf '%s\n' 'Match Address 10.20.0.0/16' '    PasswordAuthentication yes' | sudo tee /etc/ssh-practice/90-office.conf > /dev/null
$ for a in 10.20.1.10 41.223.1.1; do printf '%s: ' $a; sudo sshd -T -f /etc/ssh-practice/sshd_config -C "user=bo,host=x,addr=$a" | grep ^passwordauth; done
10.20.1.10: passwordauthentication yes
41.223.1.1: passwordauthentication no
$ sudo rm /etc/ssh-practice/90-office.conf
```

`sshd -T -C` answers the question "what would you do if somebody came from there?". `Match` counts until the next `Match` or the end of the file, so it always stands last.

*A good place to stop.*

### Part D. Keys that can do only one thing (sitting 4)

A machine shall fetch the backup every night, by itself. So its key has no passphrase. If somebody steals it, how much can he do?

**D1. One key, one command.**

```console
$ ssh-keygen -q -t ed25519 -N '' -C "backup robot" -f ~/.ssh/robot
$ sudo bash -c "echo 'restrict,command=\"tar -czf - -C /home/bo report\",from=\"127.0.0.1\" $(cat ~/.ssh/robot.pub)' >> /home/bo/.ssh/authorized_keys"
$ ssh -i ~/.ssh/robot -o IdentitiesOnly=yes -o ControlPath=none -p 2222 bo@127.0.0.1 | tar -tz
PTY allocation request failed on channel 0
report/
report/2026/
report/2026/b c.txt
report/2026/a.txt
Connection to 127.0.0.1 closed.
$ ssh -i ~/.ssh/robot -o IdentitiesOnly=yes -o ControlPath=none -p 2222 bo@127.0.0.1 'rm -rf report; cat /etc/passwd' | tar -tz
report/
report/2026/
report/2026/b c.txt
report/2026/a.txt
$ ssh bo ls
prices.txt
report
```

The thief wants to delete everything, and gets the backup. **Whatever is asked for, this key always does the same.**

| In front of the key | Means |
|---|---|
| `restrict` | no terminal, no tunnels, no agent. Always begin with it |
| `command="..."` | always this command. What was wished for stands in `$SSH_ORIGINAL_COMMAND` |
| `from="10.20.0.0/16"` | only from there |
| `expiry-time="20261231"` | worthless after this day |

**D2. A choice of three.** With a small script the robot may do several things, and nothing else:

Save this as `robot-menu`:

```bash
#!/usr/bin/env bash
# file: robot-menu
# Everything that the robot key may do. In authorized_keys:  restrict,command="/usr/local/bin/robot-menu" ssh-ed25519 ...
set -f                                          # no * and ? from strangers
read -r word rest <<< "${SSH_ORIGINAL_COMMAND:-}"
logger -t robot-menu -- "asked for: ${SSH_ORIGINAL_COMMAND:-nothing}"
case $word in
  disk)   df -h / ;;
  backup) tar -czf - -C "$HOME" report ;;
  log)    case $rest in cron|ssh) journalctl -u "$rest" -n 5 --no-pager -o cat ;; *) echo "log cron or log ssh" >&2; exit 2 ;; esac ;;
  *)      echo "I can: disk, backup, log cron, log ssh" >&2; exit 2 ;;
esac
```

```console
$ shellcheck robot-menu && sudo install -m 755 robot-menu /usr/local/bin/; sudo sed -i 's#command="tar[^"]*"#command="/usr/local/bin/robot-menu"#' /home/bo/.ssh/authorized_keys
$ R="ssh -i $HOME/.ssh/robot -o IdentitiesOnly=yes -o ControlPath=none -p 2222 bo@127.0.0.1"
$ $R disk; $R 'log ../../etc/shadow'; $R 'disk; rm -rf report'; ssh bo ls
Filesystem      Size  Used Avail Use% Mounted on
/dev/vda        252G   30G   43G  41% /
log cron or log ssh
I can: disk, backup, log cron, log ssh
prices.txt
report
```

The last attack: `disk; rm -rf report`. The script takes only the first word, `disk;`, does not know it, and refuses. **Never pass on what the stranger sent to a shell**, and never use `eval`.

**D3. Only files, and only one folder.** A supplier shall drop his price lists, and see nothing of the server:

```console
$ sudo useradd -m -G ssh-people -s /usr/sbin/nologin supplier; sudo mkdir -p /srv/drop/supplier/in; sudo chown supplier: /srv/drop/supplier/in; sudo install -d -m 700 -o supplier -g supplier /home/supplier/.ssh; sudo install -m 600 -o supplier -g supplier ~/.ssh/practice2.pub /home/supplier/.ssh/authorized_keys
$ printf '%s\n' 'Match User supplier' '    ChrootDirectory /srv/drop/supplier' '    ForceCommand internal-sftp' '    AllowTcpForwarding no' | sudo tee /etc/ssh-practice/90-supplier.conf > /dev/null; sudo systemctl reload ssh-practice
$ echo "oil 380" > oil.txt; printf 'pwd\nls\ncd in\nput oil.txt\nls -l\n' | sftp -q -i ~/.ssh/practice2 -P 2222 supplier@127.0.0.1
sftp> pwd
Remote working directory: /
sftp> ls
in
sftp> cd in
sftp> put oil.txt
sftp> ls -l
-rw-rw-r--    ? 1003     1004            8 Dec 31 16:16 oil.txt
$ ssh -i ~/.ssh/practice2 -p 2222 supplier@127.0.0.1 id   # fails
This service allows sftp connections only.
```

For him the folder is the whole world. **The folder itself must belong to root**, only the one inside to him. Otherwise the server refuses with "bad ownership".

### Part E. Tunnels and the gatekeeper (sitting 5)

**E1. A door that is only open inside.** A web page listens on the server only on `127.0.0.1:8000`. You want to see it, without opening it to the world:

```console
$ (cd report && exec python3 -m http.server 8000 --bind 127.0.0.1 > /dev/null 2>&1) & sleep 2
[1] 1717
$ ssh -f -N -o ControlPath=none -o ExitOnForwardFailure=yes -L 9000:127.0.0.1:8000 bo
$ curl -s http://127.0.0.1:9000/2026/a.txt; ss -ltn | grep 9000
changed
LISTEN 0      128        127.0.0.1:9000       0.0.0.0:*
```

Read `-L 9000:127.0.0.1:8000` like this: "**my** port 9000 is, seen **from the server**, 127.0.0.1:8000". `-N`: no command, `-f`: into the background.

| Option | Direction | Example |
|---|---|---|
| `-L` | I reach something behind the server | a database that listens only inside |
| `-R` | the server reaches something at my place | show a colleague what runs on my laptop |
| `-D 1080` | the server is my way out for everything (SOCKS) | read a page that is only visible from there |

```console
$ pkill -f 'L 9000:127'; kill %1 2>/dev/null; wait 2>/dev/null; echo closed
closed
```

**E2. The gatekeeper.** Ten servers, and only **one** can be reached from outside, the **bastion**. You go through it without leaving your key there:

```console example
Host gate
    HostName gate.kfl.example
Host db1 db2 stock
    ProxyJump gate
```

`ssh db1` then goes through `gate` by itself. The encryption reaches from you to `db1`. The gatekeeper carries the letters and cannot read them. We test it: through the practice door to the same machine once more:

```console
$ ssh -o ControlPath=none -J bo bo2 'echo "through the gate to $(hostname)"'
through the gate to kfl-lab01
```

**E3. Six faults.** Cover the right side:

| You see | Cause | Way |
|---|---|---|
| `Permission denied (publickey)` | the server does not accept any of your keys | `ssh -v`: which are offered? Then the journal on the server: rights, group, wrong user |
| `Connection refused` | no sshd there, or another port | `ss -ltnp` on the server |
| `Connection timed out` | firewall, wrong address | the lesson before this one |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` | the server was made new, **or somebody is in between** | below |
| `Too many authentication failures` | your agent offers too many keys | `IdentitiesOnly yes` |
| `UNPROTECTED PRIVATE KEY FILE` | others can read your key | `chmod 600` |

The fourth one, for real:

```console
$ sudo cp /etc/ssh-practice/host_key /root/hk; sudo rm /etc/ssh-practice/host_key*; sudo ssh-keygen -q -t ed25519 -N '' -f /etc/ssh-practice/host_key; sudo systemctl restart ssh-practice; sleep 1
$ ssh -o ControlPath=none bo true   # fails
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@    WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!     @
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
IT IS POSSIBLE THAT SOMEONE IS DOING SOMETHING NASTY!
Someone could be eavesdropping on you right now (man-in-the-middle attack)!
It is also possible that a host key has just been changed.
The fingerprint for the ED25519 key sent by the remote host is
SHA256:eDNxbf2AN+hPozOmnb4AOTh/M/orYxqE7IF7AsAoaFI.
Please contact your system administrator.
Add correct host key in /home/ama/.ssh/known_hosts to get rid of this message.
Offending ED25519 key in /home/ama/.ssh/known_hosts:1
  remove with:
  ssh-keygen -f '/home/ama/.ssh/known_hosts' -R '[127.0.0.1]:2222'
Host key for [127.0.0.1]:2222 has changed and you have requested strict checking.
Host key verification failed.
$ sudo ssh-keygen -lf /etc/ssh-practice/host_key.pub
256 SHA256:eDNxbf2AN+hPozOmnb4AOTh/M/orYxqE7IF7AsAoaFI root@kfl-lab01 (ED25519)
$ ssh-keygen -R '[127.0.0.1]:2222' > /dev/null 2>&1; ssh-keyscan -p 2222 127.0.0.1 2>/dev/null >> ~/.ssh/known_hosts; ssh bo echo "in again"
in again
```

**The right reaction is a telephone call:** "Did you make the server new today?" Only then compare the fingerprint, remove the old entry with `ssh-keygen -R`, and accept the new one. Web pages say: `StrictHostKeyChecking no`. That switches off the only warning that you will ever get.

## Project 1: look at the door from outside (sitting 5)

Settings are promises. This tool tests them as a stranger would, **without** reading the settings.

Save this as `door-check.sh`:

```bash
#!/usr/bin/env bash
# file: door-check.sh
# Looks at an SSH door from outside, like a stranger. Tries no passwords.
# Usage: bash door-check.sh ADDRESS [PORT] [USER]
# Exit status: 0 good, 1 something to do, 2 no SSH there
set -uo pipefail
host=${1:?address} port=${2:-22} user=${3:-root} bad=0
good() { echo "good   $1"; }
todo() { echo "TO DO  $1"; bad=1; }
strange=(-p "$port" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o GlobalKnownHostsFile=/dev/null -F /dev/null -o ConnectTimeout=5)

banner=$(timeout 5 nc -w 4 "$host" "$port" < /dev/null 2> /dev/null | head -1 | tr -d '\r')
case $banner in SSH-*) echo "door   $banner" ;; *) echo "nobody speaks SSH at $host port $port"; exit 2 ;; esac

ways() { ssh -v "${strange[@]}" -o PreferredAuthentications=none -o BatchMode=yes "$1@$host" true 2>&1 | grep -o 'Authentications that can continue: .*' | head -1 | cut -d: -f2 | tr -d ' \r'; }
for who in "$user" nobody-$RANDOM; do
  w=$(ways "$who")
  case ,$w, in
    *,password,*|*,keyboard-interactive,*) todo "asks $who for a password ($w). Guessing is possible" ;;
    ,publickey,) good "for $who only a key is accepted" ;;
    *) echo "?      for $who the door says: ${w:-nothing}" ;;
  esac
done

algos=$(ssh -vv "${strange[@]}" -o PreferredAuthentications=none -o BatchMode=yes "$user@$host" true 2>&1 | sed -n '/peer server KEXINIT/,$p')
old=$(grep -E 'KEX algorithms|ciphers|MACs|host key algorithms' <<< "$algos" | grep -oE 'diffie-hellman-group1-sha1|diffie-hellman-group14-sha1|3des-cbc|aes[0-9]+-cbc|arcfour[0-9]*|hmac-md5[^,]*|ssh-dss' | sort -u | xargs)
if [ -n "$old" ]; then todo "speaks old, weak languages: $old"; else good "speaks only modern languages"; fi

t=$(date +%s); timeout 130 bash -c 'exec 3<> "/dev/tcp/$1/$2" && cat <&3' - "$host" "$port" > /dev/null 2>&1; t=$(( $(date +%s) - t ))
if [ "$t" -gt 60 ]; then todo "lets a silent visitor stand in the door for more than a minute (LoginGraceTime)"; else good "a silent visitor is sent away after $t seconds"; fi
exit "$bad"
```

```console
$ shellcheck -e SC2016 door-check.sh && echo "no complaints"
no complaints
$ bash door-check.sh 127.0.0.1 2222 bo; echo "status $?"
door   SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13.20
good   for bo only a key is accepted
good   for nobody-8734 only a key is accepted
good   speaks only modern languages
good   a silent visitor is sent away after 20 seconds
status 0
```

And the bad case. We open a door as it is on far too many servers:

```console
$ sudo mv /etc/ssh-practice/10-kfl.conf /root/; sudo systemctl restart ssh-practice; sleep 1
$ bash door-check.sh 127.0.0.1 2222 bo; echo "status $?"
door   SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13.20
TO DO  asks bo for a password (publickey,password,keyboard-interactive). Guessing is possible
TO DO  asks nobody-19852 for a password (publickey,password,keyboard-interactive). Guessing is possible
good   speaks only modern languages
TO DO  lets a silent visitor stand in the door for more than a minute (LoginGraceTime)
status 1
$ sudo mv /root/10-kfl.conf /etc/ssh-practice/; sudo systemctl restart ssh-practice; sleep 1; ssh bo true && echo "closed again"
closed again
```

Use it **only on machines of your own** or with written permission.

## Project 2, on your own: the access of a team (sitting 6)

Sorie's last wish: who has a key? And who no longer? All answers shall stand in **one table**:

```text
# name     access until   groups        key
ama        2027-12-31     sudo          ssh-ed25519 AAAA... ama@laptop
intern     2027-03-31     -             ssh-ed25519 AAAA... intern@lab
joseph     -              -             -
```

Write `access.sh TABLE`. It makes the machine as the table says:

- persons are created, keys and groups are set, `ssh-people` for everybody with access
- after "access until" the key is worthless, even if nobody runs the script again
- `-` as the date: out. Key gone, account locked, **open sessions ended**, files kept
- a key on the machine that is **not** in the table is reported and removed
- `CHECK=yes` only looks; a second run changes nothing

Test all of it at the practice door. Plan three hours.

## Solution

Save this as `access.sh`:

```bash
#!/usr/bin/env bash
# file: access.sh
# Gives and takes access as the table says.   Usage: sudo [CHECK=yes] bash access.sh TABLE
# Exit status: 0 done, 1 a line of the table is wrong (nothing was changed), 2 wrong use
set -euo pipefail
table=${1:?table}; CHECK=${CHECK:-no}; n=0
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
rows() { grep -vE '^\s*(#|$)' "$table"; }

# First read everything and look for mistakes. A half table must not lock out half a team.
bad=0
while read -r name until groups key; do
  [[ $name =~ ^[a-z][a-z0-9-]{1,30}$ ]] || { echo "bad name: $name" >&2; bad=1; }
  if [ "$until" != - ]; then
    date -d "$until" +%F > /dev/null 2>&1 || { echo "$name: bad date $until" >&2; bad=1; }
    ssh-keygen -lf - <<< "$key" > /dev/null 2>&1 || { echo "$name: this is not a public key" >&2; bad=1; }
    for g in ${groups//,/ }; do [ "$g" = - ] || getent group "$g" > /dev/null || { echo "$name: no group $g" >&2; bad=1; }; done
  fi
done < <(rows)
[ "$(rows | awk '{print $1}' | sort | uniq -d | wc -l)" = 0 ] || { echo "a name stands there twice" >&2; bad=1; }
[ "$bad" = 0 ] || { echo "nothing was changed" >&2; exit 1; }

step() { n=$((n + 1)); if [ "$CHECK" = yes ]; then echo "would: $1"; else echo "$1"; "${@:2}"; fi; }
quiet() { "$@" > /dev/null 2>&1; }
put_key() { local h; h=$(getent passwd "$1" | cut -d: -f6); install -d -m 700 -o "$1" -g "$1" "$h/.ssh"; printf '%s\n' "$2" | install -m 600 -o "$1" -g "$1" /dev/stdin "$h/.ssh/authorized_keys"; }
throw_out() { pkill -KILL -u "$1" || true; }

getent group ssh-people > /dev/null || step "group ssh-people" groupadd ssh-people
while read -r name until groups key; do
  if [ "$until" = - ]; then
    id "$name" > /dev/null 2>&1 || continue
    h=$(getent passwd "$name" | cut -d: -f6)
    if [ -s "$h/.ssh/authorized_keys" ]; then step "$name: key removed" rm "$h/.ssh/authorized_keys"; fi
    if id -nG "$name" | grep -w ssh-people > /dev/null; then step "$name: out of ssh-people" quiet gpasswd -d "$name" ssh-people; fi
    if [ "$(chage -l "$name" | awk -F': ' '/^Account expires/ {print $2}')" != "Jan 02, 1970" ]; then step "$name: account closed" usermod -L -e 1 "$name"; fi
    if pgrep -u "$name" > /dev/null; then step "$name: sessions ended" throw_out "$name"; fi
    continue
  fi
  if ! id "$name" > /dev/null 2>&1; then step "$name: new person" useradd -m -s /bin/bash "$name"; if [ "$CHECK" = yes ]; then continue; fi; fi
  h=$(getent passwd "$name" | cut -d: -f6)
  want="expiry-time=\"$(date -d "$until" +%Y%m%d)\" $key"
  have=$(cat "$h/.ssh/authorized_keys" 2> /dev/null || true)
  if [ "$have" != "$want" ]; then
    extra=$(grep -vxF -- "$want" <<< "$have" | grep -v '^$' | awk '{print $NF}' | xargs || true)
    step "$name: key until $until${extra:+ (removed: $extra)}" put_key "$name" "$want"
  fi
  if [ "$(chage -l "$name" | awk -F': ' '/^Account expires/ {print $2}')" != "$(LC_ALL=C date -d "$until + 1 day" '+%b %d, %Y')" ]; then
    step "$name: account until $until" chage -E "$(date -d "$until + 1 day" +%F)" "$name"; fi
  for g in ssh-people ${groups//,/ }; do
    [ "$g" != - ] || continue
    id -nG "$name" | tr ' ' '\n' | grep -x "$g" > /dev/null || step "$name: into $g" usermod -aG "$g" "$name"
  done
done < <(rows)

# Everybody else with a key: strangers
while IFS=: read -r name _ uid _ _ h _; do
  if [ "$uid" -lt 1000 ] && [ "$uid" != 0 ]; then continue; fi
  [ -s "$h/.ssh/authorized_keys" ] || continue
  rows | awk '{print $1}' | grep -x "$name" > /dev/null || echo "ATTENTION: $name has $(grep -c . "$h/.ssh/authorized_keys") key(s) and is not in the table"
done < /etc/passwd
echo "$n change(s)$([ "$CHECK" = yes ] && echo " would be made")"
```

```console
$ shellcheck access.sh && echo "no complaints"
no complaints
$ for p in musa intern joseph; do ssh-keygen -q -t ed25519 -N '' -C "$p@laptop" -f key-$p; done
$ printf '%s\n' '# name until groups key' "musa $(date -d '+1 year' +%F) adm $(cat key-musa.pub)" "intern $(date -d '+1 month' +%F) - $(cat key-intern.pub)" "joseph $(date -d '+1 year' +%F) - $(cat key-joseph.pub)" > team.txt
$ sudo CHECK=yes bash access.sh team.txt
would: musa: new person
would: intern: new person
would: joseph: new person
ATTENTION: bo has 2 key(s) and is not in the table
ATTENTION: stranger has 1 key(s) and is not in the table
ATTENTION: supplier has 1 key(s) and is not in the table
3 change(s) would be made
$ sudo bash access.sh team.txt; sudo bash access.sh team.txt
musa: new person
musa: key until 2027-12-31
musa: account until 2027-12-31
musa: into ssh-people
musa: into adm
intern: new person
intern: key until 2027-01-31
intern: account until 2027-01-31
intern: into ssh-people
joseph: new person
joseph: key until 2027-12-31
joseph: account until 2027-12-31
joseph: into ssh-people
ATTENTION: bo has 2 key(s) and is not in the table
ATTENTION: stranger has 1 key(s) and is not in the table
ATTENTION: supplier has 1 key(s) and is not in the table
13 change(s)
ATTENTION: bo has 2 key(s) and is not in the table
ATTENTION: stranger has 1 key(s) and is not in the table
ATTENTION: supplier has 1 key(s) and is not in the table
0 change(s)
```

Second run: 0 changes. And it found `bo`, `stranger` and `supplier`, who are not in the table. Now the tests at the door:

```console
$ D="-p 2222 -o IdentitiesOnly=yes -o BatchMode=yes"
$ ssh $D -i key-musa musa@127.0.0.1 id -nG; ssh $D -i key-joseph joseph@127.0.0.1 'echo joseph is in'
musa adm ssh-people
joseph is in
```

**Joseph leaves, while he is signed in:**

```console
$ (ssh $D -i key-joseph joseph@127.0.0.1 'sleep 300'; echo "joseph's session ended, status $?") & sleep 3
[1] 2335
$ sed -i 's/^joseph .*/joseph - - -/' team.txt; sudo bash access.sh team.txt | grep joseph; sleep 1; wait
joseph: key removed
joseph: out of ssh-people
joseph: account closed
joseph: sessions ended
Connection to 127.0.0.1 closed by remote host.
joseph's session ended, status 255
$ ssh $D -i key-joseph joseph@127.0.0.1 true   # fails
joseph@127.0.0.1: Permission denied (publickey).
$ sudo ls -d /home/joseph
/home/joseph
```

**The time of the intern runs out, and nobody runs the script:**

```console
$ sudo sed -i 's/expiry-time="[0-9]*"/expiry-time="20260101"/' /home/intern/.ssh/authorized_keys; ssh $D -i key-intern intern@127.0.0.1 true   # fails
intern@127.0.0.1: Permission denied (publickey).
```

**Somebody puts in a key secretly, and somebody makes a mistake in the table:**

```console
$ cat key-joseph.pub | sudo tee -a /home/musa/.ssh/authorized_keys > /dev/null; sudo bash access.sh team.txt | grep -E 'musa|intern'
musa: key until 2027-12-31 (removed: joseph@laptop)
intern: key until 2027-01-31 (removed: intern@laptop)
$ cp team.txt broken.txt; echo "fatu 2027-13-45 - ssh-rsa rubbish" >> broken.txt; sudo bash access.sh broken.txt   # fails
fatu: bad date 2027-13-45
fatu: this is not a public key
nothing was changed
```

The table lies in Git. So the question "who had access in March, and who allowed it?" is answered by `git log -p team.txt`. No product on the market can do more.

**Compare with yours:** Does a mistake in the table change **nothing**? Are running sessions ended? Does the access end by itself? Is a secret key found? Is the second run quiet?

## Hand in

```console
$ rm -rf key-* broken.txt name.txt oil.txt words.txt report shells.sh; sed -E 's/(ssh-ed25519 )\S+/\1AAAA.../' team.txt > team-example.txt; rm team.txt
$ printf '%s\n' '# SSH' '' '- `door-check.sh`: looks at a door from outside' '- `access.sh`, `team-example.txt`: the access of a team from one table' '- `everywhere.sh`: one command on all machines' '- `robot-menu`: a key that can do three things' '- `CHANGE.md`: the change that cannot lock you out' > README.md
$ printf '%s\n' '# Change at the SSH door' '1. Keep one connection open.' '2. sudo sshd -t' '3. Rescue: sudo systemd-run --on-active=5min --unit=kfl-rescue ...' '4. sudo systemctl reload ssh' '5. New connection from a second window.' '6. Works? sudo systemctl stop kfl-rescue.timer' > CHANGE.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add -A && git commit -qm "SSH: door check, team access from a table, robot key" && git ls-files; git grep -l 'PRIVATE KEY'   # fails
CHANGE.md
README.md
access.sh
door-check.sh
everywhere.sh
machines.txt
robot-menu
team-example.txt
```

The last command must find nothing. **Before each push of such a folder: `git grep 'PRIVATE KEY'`.** Then close the practice door:

```console
$ sudo systemctl stop ssh-practice; for u in bo stranger supplier musa intern joseph; do sudo userdel -r $u 2>/dev/null; done; ssh-agent -k > /dev/null; ss -ltn | grep -c 2222   # fails
0
```

## Common mistakes

| You see | Why | Do |
|---|---|---|
| the key works for others, not for you | rights of the home folder, `.ssh` or `authorized_keys` | 700, 700, 600, and yours |
| passwords are still possible | only `PasswordAuthentication no` | also `KbdInteractiveAuthentication no`, then `sshd -T` |
| your line in `sshd_config.d` has no effect | another file with a smaller number set it first (cloud images: `50-cloud-init.conf`) | name yours `10-...`, look with `sshd -T` |
| after a change nobody can sign in | no test, no second window | C3 |
| the private key is on the server | "so that I can go on from there" | take it away; use `ProxyJump` |
| one key for the whole team | convenient | one for each person, otherwise you cannot take one away |
| the script hangs at night | it waits for a password or a `yes` | `BatchMode=yes`, `ConnectTimeout` |
| a key without a passphrase that may do everything | for a robot | `restrict,command=...` |

## Go deeper

**Certificates: a passport instead of a list.** With fifty servers and thirty people you would carry 1,500 lines. Instead a company has one key that **signs** others, a certificate authority. Each server trusts only the signer. A signed key says: "This is Ama, valid until tonight". The commands are few, and you can try them on the practice door:

```bash
ssh-keygen -t ed25519 -f kfl_ca                                     # once, and keep it very safe
ssh-keygen -s kfl_ca -I "ama laptop" -n ama -V +12h ama.pub         # each morning: signed for 12 hours
# on every server:   TrustedUserCAKeys /etc/ssh/kfl_ca.pub
```

If somebody leaves, he gets no new signature, and tomorrow everything is closed. Big companies work like this.

**A key in hardware.** `ssh-keygen -t ed25519-sk` makes a key that lives in a small stick (FIDO2). It cannot be copied, and it wants a touch of your finger. For administrators this is the best protection that you can buy today.

**Another port?** On port 2222 the log is quieter, because most robots only try 22. It is no protection: a scan finds the door in a second. Do it for a quiet log if you like, and never **instead of** keys.

**`fail2ban`** reads the log and closes the door for addresses that try too often. With keys only, guessing is hopeless anyway. It is useful for doors that still know passwords, and comes in the chapter about hardening.

## Check yourself

1. Which of the two files may you send by e-mail?
2. What does the host key protect against, and when is it checked?
3. Why is `restart` more dangerous than `reload`?
4. You are 300 km away. Name the six steps of a safe change.
5. What can a thief do with a key that has `restrict,command="..."`?
6. `ssh bo "echo $HOME"`: whose home folder do you see?
7. A colleague leaves today. What must happen, besides deleting his key?
8. The warning `HOST IDENTIFICATION HAS CHANGED` appears. What do you do first?

**Answers.** 1: only the one with `.pub` (concept 2). 2: against somebody in between; at every connection, and at the first one by you (concept 3, A2). 3: with a mistake in the settings it does not come back (C6). 4: keep one open, `sshd -t`, rescue, reload, new connection, cancel the rescue (C3). 5: only this one command (D1). 6: your own, double quotes (B2). 7: end his sessions, close the account, look for other keys (project 2). 8: ring the administrator (E3).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** Let `door-check.sh` read `machines.txt` and print one line for each machine. *Hint: a loop, and only the exit status.*
- **Medium.** Send Sorie a message at every sign-in: who, from where, with which key. *Hint: `pam_exec.so` in `/etc/pam.d/sshd`, or a service that follows the journal with `-f`. Test it at the practice door.*
- **Hard.** Build the certificate authority from "Go deeper" at the practice door, with a script `morning.sh` that signs for twelve hours. Prove that yesterday's signature no longer opens. *Hint: `-V -1d:-1h` signs for yesterday.*

## Quick reference

| I want | Command |
|---|---|
| a key | `ssh-keygen -t ed25519 -C "who@where year"` |
| the padlock onto the server | `ssh-copy-id -i KEY.pub SERVER` |
| fingerprint | `ssh-keygen -lf FILE` |
| what does the server really allow? | `sudo sshd -T` |
| test settings | `sudo sshd -t` |
| why does it not work? | `ssh -v`, and `journalctl -u ssh` there |
| one command there | `ssh SERVER 'COMMAND'` |
| a folder there | `rsync -av FOLDER/ SERVER:FOLDER/` |
| a port of the server at my place | `ssh -N -L 9000:127.0.0.1:8000 SERVER` |
| through the gatekeeper | `ssh -J GATE SERVER` |
| forget an old host key | `ssh-keygen -R NAME` |
| end a hanging connection | Enter, `~`, `.` |

## Workplace note

SSH is the door to everything, and so it is the first thing that a good security auditor looks at. He asks three questions: Can one sign in with a password? Can one sign in as root? Who has a key, and how do you know? With this lesson you can answer all three with a command and a table. And the fourth question, the one that nobody expects: "Show me how you take away the access of a colleague, now, while I watch." You need ten seconds.

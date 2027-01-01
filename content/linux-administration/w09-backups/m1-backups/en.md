---
id: m1-backups
lang: en
title: "Backups that you can rely on"
minutes: 540
outcomes:
  - "Decide what must be saved, how often, for how long and in how many places, and give reasons."
  - "Make backups in three ways: archives, snapshots with hard links, and an encrypted store without duplicates."
  - "Save a database so that it is consistent, and show why a copy of its folder is not."
  - "Put a second copy into a place where even an attacker with all rights on the server cannot destroy it."
  - "Bring back one file, one table and a whole folder, and prove by checksums that they are the same."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** What happened to our neighbours

You know the wholesaler across the road. On Monday morning all of their files had strange names, and on each screen stood a demand for money.

They had backups. Every night, on a second disk, and in addition on a network drive. The attackers had been in the server for three weeks. On Sunday night they first deleted the backups and then encrypted everything.

Fourteen years of accounts. They have closed.

I do not want to hear from you "we have backups". I want to hear three sentences from you: **I have brought this file back yesterday. There is a copy that even I cannot delete from here. And this is how many hours of work we lose at most.**

## Before you begin

You need chapters 5 (disks), 6 (SSH), 7 (timers) and 8 (database). Work in seven sittings of about 75 minutes.

```console
$ mkdir -p ~/lil/linux/w09/backup && cd ~/lil/linux/w09/backup
$ sudo apt-get update > /dev/null; sudo apt-get install -y borgbackup rsync postgresql openssh-server jq > /dev/null 2>&1; borg --version; rsync --version | head -1
borg 1.2.8
rsync  version 3.2.8  protocol version 31
```

## Concept

### 1. A backup is not a copy. It is a way back

Nobody needs backups. What people need is **getting something back**. That sounds like a play on words, but it changes everything: you do not begin with "how do I save?" but with "what will have been lost, who will need it, and how quickly?"

### 2. Five disasters, and who helps

| Disaster | A second disk in the server | A copy on another machine | A copy that the server cannot delete | A copy in another town |
|---|---|---|---|---|
| a disk dies | helps | helps | helps | helps |
| somebody deletes a file, noticed at once | only if it is no mirror | helps | helps | helps |
| deleted, noticed **after three weeks** | only with old versions | only with old versions | with old versions | with old versions |
| thieves, fire, water | no | if it is not in the same room | the same | **helps** |
| an attacker with all rights | no | **no**, if the server can write there | **helps** | the same |

The last line is what our neighbours had not thought of.

### 3. The rule 3-2-1-1-0

| Number | Means | With us |
|---|---|---|
| **3** | copies of the data (the original counts) | server, disk, vault |
| **2** | different kinds of storage | disk of the server, other machine |
| **1** | in another place | the vault in Bo |
| **1** | that cannot be changed from the server | the vault only takes, it never deletes |
| **0** | errors in the last test of restoring | that is what most people forget |

### 4. A mirror is not a backup

RAID, a synchronised folder, a replicated database: all of them pass on a mistake in the same second. They keep the work going when a disk dies. They do not bring back anything that was deleted.

## Watch it done

"A shop has two files that belong together," says Sorie. "The cash box and the bank. Together there are always 1000 in them. Every tenth of a second somebody carries money from one to the other:"

```console
$ mkdir live copy; echo 500 > live/cash; echo 500 > live/bank
$ carry() { while [ -d live ]; do a=$(cat live/cash); b=$(cat live/bank); m=$((RANDOM % 41 - 20)); echo $((a - m)) > live/cash; echo $((b + m)) > live/bank; sleep 0.1; done 2>/dev/null; }; carry &
[1] 3460
$ for i in 1 2 3; do cp live/cash copy/; sleep 1; cp live/bank copy/; echo "backup $i: $(cat copy/cash) + $(cat copy/bank) = $(( $(cat copy/cash) + $(cat copy/bank) ))"; done
backup 1: 500 + 509 = 1009
backup 2: 491 + 543 = 1034
backup 3: 457 + 588 = 1045
```

"I have copied both files without a single error. Each one by itself is perfect. And **together they are wrong**, because a second passed between the two. A database consists of hundreds of such files, and copying them takes minutes. So never copy the folder of a running database. Ask the **database** for a copy. Or take a photograph of everything at one instant, as in chapter 5."

```console
$ rm -r live copy; sleep 1
```

"And the neighbours' second mistake," he goes on, "I will show you at the end of the day. For that we play burglars."

## Lab

### Part A. What must be saved? (sitting 1)

**A1. Four baskets.**

| Basket | Examples | Backup? |
|---|---|---|
| **can never be made again** | sales, photos, contracts, the database | yes, in all places |
| **can be made again, with a lot of work** | `/etc`, keys, own scripts | yes. Better still in Git and `deploy.sh` |
| **comes from the internet** | packages, `/usr` | no, but the **list** of packages |
| **is made anew by itself** | caches, `/tmp`, `/proc`, thumbnails | no |

Practice data, a small company:

```console
$ sudo install -d -o "$USER" /srv/shop /srv/shop/{receipts,contracts,cache}; for i in $(seq -w 200); do head -c $((RANDOM % 40000 + 20000)) /dev/urandom > /srv/shop/receipts/r-$i.jpg; done
$ for n in Kabala Kono Pujehun; do for i in $(seq 300); do echo "Contract with the shop in $n, paragraph $i"; done > /srv/shop/contracts/$n.txt; done; head -c 20M /dev/urandom > /srv/shop/cache/thumbs.bin; ln -s contracts/Kono.txt /srv/shop/newest; chmod 600 /srv/shop/contracts/Kono.txt; du -sh /srv/shop
28M     /srv/shop
$ sudo -u postgres createdb shopdb; sudo -u postgres psql -q -d shopdb -c "CREATE TABLE sale (id serial PRIMARY KEY, at timestamptz DEFAULT now(), what text, bags int);" -c "INSERT INTO sale (what, bags) SELECT (ARRAY['rice','beans','oil'])[1 + n % 3], 1 + n % 7 FROM generate_series(1, 50000) n;" -c "CREATE TABLE customer (id serial PRIMARY KEY, name text); INSERT INTO customer (name) VALUES ('Hawa'), ('Musa'), ('Fatu');"
```

**A2. Find what everybody forgets.** Which files on this machine did **not** come out of a package, and are not made anew by themselves?

Save this as `own-files.sh`:

```bash
#!/usr/bin/env bash
# file: own-files.sh
# What on this machine is ours? Changed settings, and files that no package knows.   Usage: sudo own-files.sh
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
echo "== settings of packages that somebody changed"
dpkg --verify 2> /dev/null | awk '$2 == "c" && $1 !~ /missing/ {print "  " $3}' || true
echo "== files in /etc, /opt, /usr/local that no package knows (without what the system makes itself)"
known=$(mktemp); trap 'rm -f "$known"' EXIT; cat /var/lib/dpkg/info/*.list /var/lib/dpkg/info/*.conffiles 2> /dev/null | sort -u > "$known"
find /etc /opt /usr/local -xdev -type f -not -path '/etc/ssl/certs/*' -not -path '/etc/alternatives/*' -not -path '/etc/rc*.d/*' -not -name '*.dpkg-*' 2> /dev/null | sort | comm -23 - "$known" | sed 's/^/  /'
echo "== large folders with data"
du -xm -d2 /srv /home /var/lib 2> /dev/null | sort -rn | awk '$1 > 5 && !/\/(apt|dpkg|plocate|snapd|systemd)/ {printf "  %5d MB  %s\n", $1, $2}' | head -8
echo "== packages that a person asked for: $(apt-mark showmanual | wc -l) (the list belongs into the backup)"
```

```console
$ shellcheck own-files.sh; sudo bash own-files.sh | awk '/^==/ {print; n = 0; next} ++n <= 6'
== settings of packages that somebody changed
  /etc/initramfs-tools/update-initramfs.conf
  /etc/sudoers
  /etc/initramfs-tools/initramfs.conf
== files in /etc, /opt, /usr/local that no package knows (without what the system makes itself)
  /etc/.pwd.lock
  /etc/.updated
  /etc/apparmor.d/local/ubuntu_pro_apt_news
  /etc/apparmor.d/local/usr.bin.man
  /etc/apparmor.d/local/usr.sbin.rsyslogd
  /etc/apt/apt.conf.d/02autoremove-postgresql
== large folders with data
    236 MB  /var/lib
     61 MB  /var/lib/postgresql/16
     61 MB  /var/lib/postgresql
     28 MB  /srv/shop
     28 MB  /srv
     21 MB  /srv/shop/cache
== packages that a person asked for: 204 (the list belongs into the backup)
```

On a real server this list is a surprise each time: a script in `/usr/local/bin` that nobody remembers, a key in `/etc/ssl`, a database that somebody "only wanted to try".

**A3. How much may be lost, and how long may it take?** Two numbers, and it is not you who decides them but the people who work with the data:

| Question | Name | Example |
|---|---|---|
| "How many hours of work may you lose?" | RPO | "The sales of one hour we can write down again from the receipts." |
| "How long can you work without it?" | RTO | "Until noon on paper. After that we send the people home." |

An RPO of one hour means: **a backup every hour.** Each night is not enough. The next lesson is about these two numbers.

*A good place to stop.*

### Part B. By hand: `tar` (sitting 2)

**B1. Everything, and only what is new.** `tar` can keep a book about what it has seen:

```console
$ mkdir -p store; tar -C /srv --exclude=shop/cache -g store/book -czf store/0-full.tar.gz shop; cp store/book store/book.0; ls -lh store | awk 'NR > 1 {print $5, $9}'
7.2M 0-full.tar.gz
2.5K book
2.5K book.0
$ echo "new paragraph" >> /srv/shop/contracts/Kono.txt; rm /srv/shop/receipts/r-007.jpg; sleep 1; tar -C /srv --exclude=shop/cache -g store/book -czf store/1-new.tar.gz shop; ls -lh store/1-new.tar.gz | awk '{print $5}'; tar -tzf store/1-new.tar.gz | grep -v '/$'
1.6K
shop/contracts/Kono.txt
```

The second archive holds one single file. But it knows as well that `r-007.jpg` is gone:

```console
$ mkdir back; tar -C back -g /dev/null -xzf store/0-full.tar.gz; ls back/shop/receipts | wc -l; tar -C back -g /dev/null -xzf store/1-new.tar.gz; ls back/shop/receipts | wc -l; tail -1 back/shop/contracts/Kono.txt; stat -c '%a %n' back/shop/contracts/Kono.txt; readlink back/shop/newest
200
199
new paragraph
600 back/shop/contracts/Kono.txt
contracts/Kono.txt
```

Rights and links are there as well. **The price:** to come back you need the full one **and all** of the small ones, in the right order. If the third of ten is damaged, seven are worthless.

**B2. Is the archive good?** Three tests, each one stronger than the one before:

```console
$ gzip -t store/0-full.tar.gz && echo "1. can be unpacked"; tar -tzf store/0-full.tar.gz > /dev/null && echo "2. the list can be read"; tar -C /srv -dzf store/0-full.tar.gz 2>&1 | head -3
1. can be unpacked
2. the list can be read
shop: Contents differ
shop/receipts: Contents differ
shop/contracts/Kono.txt: Mod time differs
```

The third one, `-d`, compares with the originals: it finds the contract that was changed since, and the receipt that was deleted. **Only that is a test of the contents.**

**Try it yourself, round 1.** Somebody deletes `contracts/` completely. Bring back **only** `Pujehun.txt` from the full archive, into a folder of your own first, look at it, and only then put it back. Why not directly into `/srv/shop`?

**Answer.** Because the archive could be older than what has been written since then. First look, then put back:

```console
$ rm -r /srv/shop/contracts back; mkdir look; tar -C look -xzf store/0-full.tar.gz shop/contracts/Pujehun.txt; wc -l look/shop/contracts/Pujehun.txt; tar -C /srv -xzf store/0-full.tar.gz shop/contracts; ls /srv/shop/contracts; rm -r look
300 look/shop/contracts/Pujehun.txt
Kabala.txt  Kono.txt  Pujehun.txt
```

*A good place to stop.*

### Part C. A photograph for each day: `rsync` (sitting 3)

**C1. Seven days that cost hardly more than one.** A hard link is a second name for the same file (chapter 1). `rsync --link-dest` uses it: what did not change is not copied, it only gets another name.

Save this as `days.sh`:

```bash
#!/usr/bin/env bash
# file: days.sh
# A complete folder for each run, but unchanged files take no space.   Usage: days.sh FROM TO [HOW-MANY]
set -euo pipefail
from=${1:?"usage: days.sh FROM TO [HOW-MANY]"} to=${2:?"where to?"} keep=${3:-7}
[ -d "$from" ] || { echo "no folder $from" >&2; exit 1; }
[ -n "$(ls -A "$from")" ] || { echo "$from is EMPTY. I will not save that over the good ones" >&2; exit 1; }
mkdir -p "$to"; now=$to/$(date +%Y-%m-%d_%H%M%S)
last=$(find "$to" -mindepth 1 -maxdepth 1 -type d -name '20*' | sort | tail -1)
rsync -aHAX --delete --exclude=/cache ${last:+--link-dest="$(realpath "$last")"} "$from/" "$now.part/"
mv "$now.part" "$now"                              # only a finished one gets a real name
find "$to" -mindepth 1 -maxdepth 1 -type d -name '20*' ! -name '*.part' | sort | head -n "-$keep" | while IFS= read -r old; do rm -rf "$old"; done
echo "$now: $(find "$now" -type f | wc -l) files, $(find "$now" -type f -links 1 | wc -l) of them new"
```

```console
$ shellcheck days.sh; for i in 1 2 3; do bash days.sh /srv/shop store/days; echo "change $i" >> /srv/shop/contracts/Kabala.txt; sleep 1; done
store/days/2026-12-31_182659: 202 files, 202 of them new
store/days/2026-12-31_182700: 202 files, 1 of them new
store/days/2026-12-31_182701: 202 files, 1 of them new
$ du -sh store/days; du -sh --apparent-size -l store/days; ls store/days | wc -l
7.7M    store/days
22M     store/days
3
```

Three complete folders, each one can be opened with every file manager, and together they take hardly more than one. The second number is what three ordinary copies would need. **The next thing is the reason why people love this:**

```console
$ for d in store/days/*; do echo "$(basename "$d"): $(tail -1 "$d/contracts/Kabala.txt")"; done
2026-12-31_182659: Contract with the shop in Kabala, paragraph 300
2026-12-31_182700: change 1
2026-12-31_182701: change 2
```

**C2. The trap of `--delete`.** A mirror with `--delete` into **one** folder is no backup: on the night after the accident it deletes the good copy, too. And with an empty source it deletes everything. That is why `days.sh` refuses an empty folder:

```console
$ mkdir empty; bash days.sh empty store/days; echo "status $?"; rmdir empty
empty is EMPTY. I will not save that over the good ones
status 1
```

When does that happen in real life? When the disk with the data was not mounted this morning.

**C3. The weak point.** All days stand on the same disk, open and readable for everybody who gets hold of it. And because of the hard links, a file that is damaged on the disk is damaged in **all** days. Good for "please give me yesterday's version". Not enough for "the building has burnt down".

*A good place to stop.*

### Part D. The store without duplicates: `borg` (sitting 4)

**D1. What is different?** Borg cuts each file into pieces, and saves each piece only **once**, however often it occurs. It encrypts everything **before** it leaves the machine. And each backup is complete by itself, there is no chain.

```console
$ export BORG_REPO=$PWD/store/borg BORG_PASSPHRASE='practice only 2027'; borg init -e repokey-blake2; borg key export :: borg-key.txt; head -2 borg-key.txt | cut -c1-40

By default repositories initialized with this version will produce security
errors if written to with an older version (up to and including Borg 1.0.8).

If you want to use these older versions, you can disable the check by running:
borg upgrade --disable-tam /home/ama/lil/linux/w09/backup/store/borg

See https://borgbackup.readthedocs.io/en/stable/changes.html#pre-1-0-9-manifest-spoofing-vulnerability for details about the security implications.

IMPORTANT: you will need both KEY AND PASSPHRASE to access this repo!
If you used a repokey mode, the key is stored in the repo, but you should back it up separately.
Use "borg key export" to export the key, optionally in printable format.
Write down the passphrase. Store both at safe place(s).

BORG_KEY 271b569a9fa16575b5a3a0b2b0e5813
hqlhbGdvcml0aG2mc2hhMjU2pGRhdGHaAZ4E0mzm
```

**Stop here for a moment.** Without this passphrase **and** the key nobody in the world can open the store, you included. So both belong into a place that is **not** on this server: printed out in the safe, and in the password manager of the company. Many people have perfect, encrypted backups of a dead server, and the passphrase was on the dead server.

```console
$ borg create --stats --exclude '*/cache' ::'shop-{now:%H%M%S}' /srv/shop 2>&1 | grep -E 'Number|This archive|All archives'; sleep 1
Number of files: 202
This archive:                7.45 MB              7.42 MB              7.42 MB
All archives:                7.45 MB              7.42 MB              7.43 MB
$ head -c 30000 /dev/urandom > /srv/shop/receipts/r-201.jpg; cp /srv/shop/receipts/r-001.jpg /srv/shop/receipts/twin.jpg; borg create --stats --exclude '*/cache' ::'shop-{now:%H%M%S}' /srv/shop 2>&1 | grep -E 'This archive|All archives'
This archive:                7.50 MB              7.47 MB             30.59 kB
All archives:               14.95 MB             14.89 MB              7.48 MB
```

Read the last column, `Deduplicated size`: the second backup is complete, and it needed only the space of the new receipt. The twin cost nothing, because all of its pieces were there already.

**D2. Look, compare, bring back.**

```console
$ borg list; A=$(borg list --short | head -1); B=$(borg list --short | tail -1); borg diff "::$A" "$B"
shop-182702                          Thu, 2026-12-31 18:27:02 [91f4915bd9683baa4cf535b67d23482f5df093ee9eae47171b072f317b2391bc]
shop-182704                          Thu, 2026-12-31 18:27:04 [b90d2787f683a4a44fb85b7f537cc9f2ef046ac371ad52923d3883bb63af84a2]
[ctime: Thu, 2026-12-31 18:26:57 -> Thu, 2026-12-31 18:27:03] [mtime: Thu, 2026-12-31 18:26:57 -> Thu, 2026-12-31 18:27:03] srv/shop/receipts
added      30.00 kB srv/shop/receipts/r-201.jpg
added      22.58 kB srv/shop/receipts/twin.jpg
$ mkdir back && cd back && borg extract "::$A" srv/shop/contracts/Kono.txt && wc -l srv/shop/contracts/Kono.txt && cd .. && rm -r back; borg extract --stdout "::$A" srv/shop/contracts/Kabala.txt | tail -1
300 srv/shop/contracts/Kono.txt
change 3
```

`borg extract` always writes into the folder where you stand. That is on purpose: you never overwrite anything by accident.

**D3. How long do you keep them?**

```console
$ for i in $(seq 0 60); do borg create --timestamp "$(date -u -d "$i days ago 02:00" +%FT%T)" ::"past-$(date -d "$i days ago" +%F)" /srv/shop/contracts; done; borg list --short | wc -l
63
$ borg prune --list --glob-archives 'past-*' --keep-daily 7 --keep-weekly 4 --keep-monthly 6 2>&1 | grep -v Pruning | awk '{print $1, $2, $3, $4, $5}'; borg compact; borg list --short | wc -l
Keeping archive (rule: daily #1):
Keeping archive (rule: daily #2):
Keeping archive (rule: daily #3):
Keeping archive (rule: daily #4):
Keeping archive (rule: daily #5):
Keeping archive (rule: daily #6):
Keeping archive (rule: daily #7):
Keeping archive (rule: weekly #1):
Keeping archive (rule: weekly #2):
Keeping archive (rule: weekly #3):
Keeping archive (rule: monthly #1):
Keeping archive (rule: weekly #4):
Keeping archive (rule: monthly[oldest] #2):
15
```

Seven days, four weeks, six months: **close together where mistakes are noticed quickly, far apart further back.** Of 61, about a dozen are left.

**D4. Is everything still good?** Disks forget. Silently, and at a place that you do not look at:

```console
$ borg check --verify-data && echo "every piece was read, and is right"
every piece was read, and is right
$ f=$(find store/borg/data -type f -size +100k | sort | head -1); cp "$f" /tmp/good-piece; printf 'X' | dd of="$f" bs=1 seek=70000 conv=notrunc status=none; borg check --verify-data 2>&1 | grep -iE 'integrity|error|corrupt' | head -2 | cut -c1-110; cp /tmp/good-piece "$f"; borg check && echo "good again"
Data integrity error: Segment entry checksum mismatch [segment 2, offset 51524]
Finished full repository check, errors found.
good again
```

One single byte, in the middle of megabytes, and it was found. A `tar` on an old disk would only have told you on the day on which you need it.

**Try it yourself, round 2.** `r-042.jpg` was overwritten two hours ago, and nobody knows with what. How do you find out in which backups the good one is, without unpacking all of them? *Hint: `borg list ::ARCHIVE PATH --format`.*

**Answer.** Ask for the checksum of this one file in each backup:

```console
$ echo rubbish > /srv/shop/receipts/r-042.jpg; borg create ::'shop-{now:%H%M%S}' /srv/shop --exclude '*/cache'; for a in $(borg list --short --glob-archives 'shop-*'); do echo "$a $(borg list "::$a" srv/shop/receipts/r-042.jpg --format '{sha256} {size}{NL}' | cut -c1-12,65-)"; done
shop-182702 aa8bd2274d69 29906
shop-182704 aa8bd2274d69 29906
shop-182723 7be1d7fb6d52 8
$ (cd / && borg extract "::$A" srv/shop/receipts/r-042.jpg); stat -c %s /srv/shop/receipts/r-042.jpg
29906
```

*A good place to stop.*

### Part E. The vault (sitting 5)

**E1. A second machine that only takes.** We make it on the same computer, as a user of its own with a door of its own. For your scripts it makes no difference whether `vault@127.0.0.1` or `vault@bo.kfl.example`.

```console
$ sudo useradd -m -s /bin/bash vault; ssh-keygen -q -t ed25519 -N '' -C "backup of shop server" -f ~/.ssh/to-vault
$ sudo -u vault mkdir -p -m 700 /home/vault/.ssh /home/vault/shop
$ echo "command=\"borg serve --append-only --restrict-to-path /home/vault/shop\",restrict $(cat ~/.ssh/to-vault.pub)" | sudo -u vault tee /home/vault/.ssh/authorized_keys > /dev/null; sudo systemctl start ssh; ssh-keyscan 127.0.0.1 2>/dev/null >> ~/.ssh/known_hosts
$ export BORG_RSH="ssh -i $HOME/.ssh/to-vault -o UserKnownHostsFile=$HOME/.ssh/known_hosts"; V=ssh://vault@127.0.0.1/home/vault/shop/repo; borg init -e repokey-blake2 "$V" 2>/dev/null; for i in 1 2 3; do borg create --exclude '*/cache' "$V::day-$i" /srv/shop; done; borg list --short "$V"
day-1
day-2
day-3
```

Read the line with `command=` slowly. Whoever has this key can do **nothing** but talk to `borg serve`. No shell, no copying, no other folder. (`UserKnownHostsFile` is there because the backup will run as root later, and root would look for the known machines in his own home.) And `--append-only` means: the store only grows.

```console
$ ssh -i ~/.ssh/to-vault vault@127.0.0.1 'rm -rf /home/vault/shop' < /dev/null 2>&1 | head -c 60 | tr -cd '[:print:]'; echo; sudo ls /home/vault/shop/repo | head -3
usage: borg [-V] [-h] [--critical] [--error] [--warning] [--
README
config
data
```

**E2. Now we are the burglar.** He has taken over the server completely. He has the key, he has the passphrase, he knows `borg`. He does exactly what was done to our neighbours:

```console
$ ATTACK=$(date -u +%FT%T); sleep 1; borg delete "$V" day-1 day-2 day-3; borg compact "$V"; echo "left in the vault: $(borg list --short "$V" | wc -l)"
left in the vault: 0
$ rm -rf store/borg; for f in /srv/shop/receipts/r-00*.jpg; do openssl enc -aes-256-ctr -pbkdf2 -pass pass:evil -in "$f" -out "$f.locked" && rm "$f"; done; ls /srv/shop/receipts | head -3
r-001.jpg.locked
r-002.jpg.locked
r-003.jpg.locked
```

Local store: gone. Files: encrypted. Vault: **0 backups**. That looks like the end. The burglar believes it, too, and leaves.

**E3. The way back.** `--append-only` did not forbid the deletion. It only **wrote down** that something is to be deleted, and kept the pieces. Now the administrator goes to the vault, **in person or by another way than from the infected server**, and turns the book back to the last good page:

```console
$ sudo cat /home/vault/shop/repo/transactions
transaction 5, UTC time 2026-12-31T18:27:27.261137
transaction 9, UTC time 2026-12-31T18:27:28.158057
transaction 13, UTC time 2026-12-31T18:27:29.054681
transaction 17, UTC time 2026-12-31T18:27:32.478515
transaction 20, UTC time 2026-12-31T18:27:33.260888
```

One line for each change, with a number and the time. Everything after the last good number goes away. Which was the last good one? **Do not count lines, go by the time.** I had simply taken the line before the last one at first. The store came back, and it was empty: the burglar had left two lines, one for deleting and one for `compact`. In real life you know the time from the logs of the server, and you try several numbers on a copy, until `borg list` shows what you expect.

Save this as `turn-back.sh`:

```bash
#!/usr/bin/env bash
# file: turn-back.sh
# Runs ON THE VAULT. Turns an append-only borg store back to an earlier transaction.   Usage: turn-back.sh STORE NUMBER
# Work on a COPY of the store until you are sure.
set -euo pipefail
store=${1:?"usage: turn-back.sh STORE NUMBER"} last=${2:?"which transaction was the last good one?"}
[[ $last =~ ^[0-9]+$ ]] || { echo "a number, please" >&2; exit 2; }
grep -q "^transaction $last," "$store/transactions" || { echo "there is no transaction $last" >&2; exit 1; }
[ ! -e "$store/lock.exclusive" ] || { echo "somebody is using the store" >&2; exit 1; }
rm -f "$store"/index.* "$store"/hints.* "$store"/integrity.*                 # borg makes them anew
find "$store/data" -type f -name '[0-9]*' -printf '%f %p\n' | awk -v last="$last" '$1 > last' | sort -n | cut -d' ' -f2- | while IFS= read -r f; do rm "$f"; echo "removed page $(basename "$f")"; done
```

```console
$ shellcheck turn-back.sh; echo "the attack began at $ATTACK"; G=$(sudo awk -F '[ ,]+' -v attack="$ATTACK" '$5 < attack {last = $2} END {print last}' /home/vault/shop/repo/transactions); echo "last good one: $G"
the attack began at 2026-12-31T18:27:30
last good one: 13
$ sudo -u vault cp -r /home/vault/shop/repo /home/vault/copy; sudo cp turn-back.sh /home/vault/; sudo -u vault bash /home/vault/turn-back.sh /home/vault/copy "$G"
removed page 14
removed page 15
removed page 16
removed page 17
removed page 18
removed page 19
removed page 20
$ sudo -u vault env BORG_PASSPHRASE="$BORG_PASSPHRASE" BORG_RELOCATED_REPO_ACCESS_IS_OK=yes BORG_UNKNOWN_UNENCRYPTED_REPO_ACCESS_IS_OK=yes borg list --short /home/vault/copy
day-1
day-2
day-3
```

**All three are back.** If the wholesaler across the road had had this one line in `authorized_keys`, the shop would still be there.

```console
$ sudo -u vault sh -c "cd /home/vault && rm -rf shop/repo && mv copy shop/repo"; export BORG_RELOCATED_REPO_ACCESS_IS_OK=yes; borg list "$V" 2>&1 | tail -1 | cut -c1-120; rm -r ~/.config/borg/security ~/.cache/borg; (cd / && borg extract "$V::day-3" srv/shop/receipts); rm /srv/shop/receipts/*.locked; ls /srv/shop/receipts | wc -l; borg check "$V" && echo "the vault is good"
Cache, or information obtained from the security directory is newer than repository - this is either an attack or unsafe
201
the vault is good
```

The first line is a surprise: Borg on the server refuses. "This is either an attack or unsafe." It has written down that it has already seen a **newer** state of this store, and somebody has turned back the clock. It is right! That is exactly what we did. Since we know why, we let it forget. If you ever see this message **without** having done anything yourself, call somebody.

**The price:** the vault can never delete by itself what is too old, because the server is not allowed to. So `borg prune` and `borg compact` run **on the vault**, by the administrator, after a look at `borg list`: does everything look as it should? Once a month is enough.

*A good place to stop.*

## Project 1: one backup for everything (sitting 6)

Now everything together: the database asked in the right way, the files, the list of packages, two places, an examination, and a true answer at the end.

Save this as `kfl-backup.conf`:

```bash
# file: kfl-backup.conf
NAME=shopserver
DATABASES="shopdb"
FOLDERS="/etc /srv/shop /usr/local"
EXCLUDE="*/cache *.tmp"
STORES="$HOME/backup-disk/borg ssh://vault@127.0.0.1/home/vault/shop/repo"
KEEP="--keep-hourly 24 --keep-daily 14 --keep-weekly 8 --keep-monthly 12"
LEAST_FILES=100                      # fewer than that, and something is wrong with the source
```

Save this as `kfl-backup`:

```bash
#!/usr/bin/env bash
# file: kfl-backup
# Saves databases, folders and the list of packages into all stores, and examines the result.
# Usage: sudo kfl-backup SETTINGS         the passphrase is expected in BORG_PASSCOMMAND or BORG_PASSPHRASE
# Exit status: 0 all stores have a new, examined backup; 1 at least one has not; 2 wrong use
set -uo pipefail
[ $# = 1 ] && [ -r "$1" ] || { sed -n '4s/^# //p' "$0" >&2; exit 2; }
# shellcheck source=/dev/null
. "$1"
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
exec 9> /run/kfl-backup.lock; flock -n 9 || { echo "a backup is still running" >&2; exit 1; }
work=$(mktemp -d /var/tmp/kfl-backup.XXXXXX); chmod 700 "$work"; trap 'rm -rf "$work"' EXIT
bad=0; ok() { echo "ok    $*"; }; no() { echo "BAD   $*"; bad=$((bad + 1)); }

# 1. Ask the databases. pg_dump sees everything as it was at ONE instant, while people go on working
pg() { (cd / && runuser -u postgres -- "$@"); }
for d in $DATABASES; do
  if pg pg_dump -Fc "$d" > "$work/$d.dump" && pg_restore -l "$work/$d.dump" > /dev/null; then ok "database $d, $(numfmt --to=iec "$(stat -c %s "$work/$d.dump")")"; else no "database $d"; rm -f "$work/$d.dump"; fi
done
pg pg_dumpall --globals-only > "$work/roles.sql" || no "the roles of the database"
apt-mark showmanual > "$work/packages.txt"
{ date -Is; uname -a; lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINTS; cat /etc/fstab; } > "$work/machine.txt"

# 2. Is there something to save at all?
here=(); for f in $FOLDERS; do if [ -d "$f" ]; then here+=("$f"); else no "$f does not exist"; fi; done
n=$(find "${here[@]}" -type f 2> /dev/null | wc -l)
[ "$n" -ge "$LEAST_FILES" ] || { no "only $n files. Is a disk not mounted? I save nothing"; exit 1; }

# 3. Into each store. If one fails, the others still get theirs
no_glob=(); set -f; for e in $EXCLUDE; do no_glob+=(--exclude "$e"); done; set +f
archive=$NAME-$(date +%Y-%m-%dT%H%M%S)
for store in $STORES; do
  borg create --compression zstd,6 --exclude-caches "${no_glob[@]}" "$store::$archive" "${here[@]}" "$work" 2> "$work/said"; s=$?
  if [ "$s" -gt 1 ]; then no "$store: $(grep -v '^Remote: *$' "$work/said" | tail -1)"; continue; fi       # 1 = a file changed while it was read
  # 4. Examine: one random file and each database must come out again, and be the same
  probe=$(find "${here[@]}" -type f -size +0 -size -5M -not -path '*/cache/*' -mmin +2 2> /dev/null | shuf -n 1)
  if [ "$(borg extract --stdout "$store::$archive" "${probe#/}" 2> /dev/null | sha256sum)" != "$(sha256sum < "$probe")" ]; then no "$store: $probe comes back changed"; continue; fi
  for d in $DATABASES; do
    if [ -e "$work/$d.dump" ] && [ "$(borg extract --stdout "$store::$archive" "${work#/}/$d.dump" 2> /dev/null | sha256sum)" != "$(sha256sum < "$work/$d.dump")" ]; then no "$store: the database $d comes back changed"; continue 2; fi; done
  case $store in ssh://*) ;; *) borg prune --glob-archives "$NAME-*" $KEEP "$store" && borg compact "$store" ;; esac     # the vault tidies up by itself
  ok "$store::$archive, tested with $probe"
done
exit $((bad > 0))
```

```console
$ shellcheck -e SC2015,SC2086 kfl-backup; mkdir -p ~/backup-disk; borg init -e repokey-blake2 ~/backup-disk/borg 2>/dev/null; sudo --preserve-env=BORG_PASSPHRASE,BORG_RSH,HOME,BORG_RELOCATED_REPO_ACCESS_IS_OK bash kfl-backup kfl-backup.conf
ok    database shopdb, 185K
ok    /home/ama/backup-disk/borg::shopserver-2026-12-31T182738, tested with /etc/udev/iocost.conf
ok    ssh://vault@127.0.0.1/home/vault/shop/repo::shopserver-2026-12-31T182738, tested with /etc/ethertypes
```

And now the faults. **For each one say first what should happen:** a store that cannot be reached, a missing database, an empty source.

```console
$ b() { sudo --preserve-env=BORG_PASSPHRASE,BORG_RSH,HOME,BORG_RELOCATED_REPO_ACCESS_IS_OK bash kfl-backup "$1"; echo "status $?"; }
$ sed 's/@127.0.0.1/@127.0.0.9:2299/; s/"shopdb"/"shopdb nosuchdb"/' kfl-backup.conf > broken.conf; b broken.conf 2>&1 | cut -c1-150
ok    database shopdb, 185K
pg_dump: error: connection to server on socket "/var/run/postgresql/.s.PGSQL.5432" failed: FATAL:  database "nosuchdb" does not exist
BAD   database nosuchdb
ok    /home/ama/backup-disk/borg::shopserver-2026-12-31T182744, tested with /etc/cron.daily/apt-compat
BAD   ssh://vault@127.0.0.9:2299/home/vault/shop/repo: Connection closed by remote host. Is borg working on the server?
status 1
$ mkdir -p /tmp/nothing; sed 's|^FOLDERS=.*|FOLDERS="/tmp/nothing"|' kfl-backup.conf > empty.conf; b empty.conf; rm -r /tmp/nothing broken.conf empty.conf
ok    database shopdb, 185K
BAD   only 0 files. Is a disk not mounted? I save nothing
status 1
```

The vault could not be reached, and **the local store still got its backup**. The status is 1 all the same. That is what your job book from chapter 7 needs.

**On the server** the passphrase does not stand in the environment but in a file that only root can read, and `borg` gets it with `BORG_PASSCOMMAND="cat /etc/kfl-backup/passphrase"`. The timer comes from chapter 7: every hour, `late: 3`.

## Project 2, on your own: the examination in bringing back (sitting 7)

A backup without a test is a hope. Write `restore-exam.sh`, which carries out four examinations and **measures the time** of each one:

1. **One file:** 20 random files from the newest backup, compared with the original. Differences are only allowed if the original is **newer** than the backup.
2. **One table:** somebody has emptied the table `customer`. Bring back only this one, without touching the 50,000 sales, among which there are new ones since the backup.
3. **The whole database:** into a new database `exam`, compare the number of rows of each table.
4. **Everything:** the whole backup into an empty folder; compare the number of files and the size with `borg info`.

At the end there is a report with times, and the status is 1 if one examination failed. Choose the store with an argument: the vault must pass, too! Plan three hours.

Then write `PLAN.md` for a **school** in Kabala: 40 GB of data, no internet connection worth mentioning, one server, a secretary who is careful but not technical, and two USB disks. How do 3-2-1-1-0 look there? At least one page, with a calculation, and with the sentences that you say to the secretary.

## Solution

Save this as `restore-exam.sh`:

```bash
#!/usr/bin/env bash
# file: restore-exam.sh
# Four examinations: does the backup bring back what we need, and how fast?   Usage: sudo restore-exam.sh STORE DATABASE TABLE
set -uo pipefail
store=${1:-} db=${2:-} table=${3:-}
[ -n "$table" ] && [ "$(id -u)" = 0 ] || { sed -n '3s/.*Usage: //p' "$0" >&2; exit 2; }
room=$(mktemp -d /var/tmp/exam.XXXXXX); chmod 755 "$room"; bad=0
pg() { (cd / && runuser -u postgres -- "$@"); }
sql() { pg psql -X -q -At "$@"; }
trap 'rm -rf "$room"; pg dropdb --if-exists exam > /dev/null 2>&1' EXIT
begin() { t=$(date +%s%N); }
result() { printf '%-5s %-52s %6.1f s\n' "$1" "$2" "$(( ($(date +%s%N) - t) / 100000000 ))e-1"; [ "$1" = good ] || bad=$((bad + 1)); }

newest=$(borg list --short --last 1 "$store") && [ -n "$newest" ] || { echo "BAD   there is no backup in $store"; exit 1; }
when=$(borg info --json "$store::$newest" | jq -r '.archives[0].start'); age=$(( ($(date +%s) - $(date -d "$when" +%s)) / 60 ))
echo "$store::$newest, $age minutes old"

begin; wrong=0 newer=0
while IFS= read -r f; do
  if [ ! -e "/$f" ]; then newer=$((newer + 1)); continue; fi
  if [ "$(borg extract --stdout "$store::$newest" "$f" 2> /dev/null | sha256sum)" != "$(sha256sum < "/$f")" ]; then
    if [ "$(stat -c %Y "/$f")" -gt "$(date -d "$when" +%s)" ]; then newer=$((newer + 1)); else wrong=$((wrong + 1)); echo "      changed without a reason: /$f"; fi; fi
done < <(borg list "$store::$newest" --format '{type}{path}{NL}' | grep '^-' | cut -c2- | grep -v '^var/tmp/' | shuf -n 20)
if [ "$wrong" = 0 ]; then result good "1. twenty random files ($newer changed since then)"; else result BAD "1. $wrong of twenty files are wrong"; fi

begin; dump=$(borg list "$store::$newest" --format '{path}{NL}' | grep "/$db.dump$")
borg extract --stdout "$store::$newest" "$dump" > "$room/db.dump"; chmod 644 "$room/db.dump"
others=$(sql -d "$db" -c "SELECT count(*) FROM sale"); want=$(pg pg_restore -a -t "$table" -f - "$room/db.dump" | awk '/^COPY/ {on = 1; next} /^\\\.$/ {on = 0} on {n++} END {print n + 0}')
if sql -d "$db" -v ON_ERROR_STOP=1 -c "TRUNCATE $table" && pg pg_restore -a -1 -t "$table" -d "$db" "$room/db.dump" && [ "$(sql -d "$db" -c "SELECT count(*) FROM $table")" = "$want" ] && [ "$(sql -d "$db" -c "SELECT count(*) FROM sale")" = "$others" ]
then result good "2. only the table $table: $want rows, sales untouched"; else result BAD "2. the table $table"; fi

begin; pg dropdb --if-exists exam 2> /dev/null; pg createdb exam && pg pg_restore -1 -d exam "$room/db.dump"; less=0
for x in $(sql -d "$db" -c "SELECT relname FROM pg_stat_user_tables ORDER BY 1"); do
  a=$(sql -d "$db" -c "SELECT count(*) FROM $x"); b=$(sql -d exam -c "SELECT count(*) FROM $x" 2> /dev/null || echo 0); echo "      $x: $b in the backup, $a today"; [ "$b" -gt 0 ] || less=1; done
if [ "$less" = 0 ]; then result good "3. the whole database $db"; else result BAD "3. the whole database $db"; fi

begin; want=$(borg info --json "$store::$newest" | jq .archives[0].stats.nfiles); mkdir "$room/all"
(cd "$room/all" && borg extract "$store::$newest") ; got=$(find "$room/all" -type f | wc -l)
if [ "$got" -ge "$want" ]; then result good "4. everything: $got files, $(du -sh "$room/all" | cut -f1)"; else result BAD "4. everything: $got of $want files"; fi
[ "$bad" = 0 ] && echo "The way back works. You lose at most what is newer than $age minutes."
exit $((bad > 0))
```

```console
$ shellcheck -e SC2015 restore-exam.sh; sudo -u postgres psql -q -d shopdb -c "INSERT INTO sale (what, bags) SELECT 'new since the backup', 1 FROM generate_series(1, 25);" -c "DELETE FROM customer;"
$ x() { sudo --preserve-env=BORG_PASSPHRASE,BORG_RSH,HOME,BORG_RELOCATED_REPO_ACCESS_IS_OK bash restore-exam.sh "$1" shopdb customer; echo "status $?"; }; x ~/backup-disk/borg
/home/ama/backup-disk/borg::shopserver-2026-12-31T182744, 0 minutes old
good  1. twenty random files (0 changed since then)           7.6 s
good  2. only the table customer: 3 rows, sales untouched     0.8 s
      customer: 3 in the backup, 3 today
      sale: 50000 in the backup, 50025 today
good  3. the whole database shopdb                            0.6 s
good  4. everything: 574 files, 12M                           0.9 s
The way back works. You lose at most what is newer than 0 minutes.
status 0
$ x "$V" | grep -v '^      '; sudo -u postgres psql -At -d shopdb -c "SELECT string_agg(name, ', ') FROM customer;" -c "SELECT count(*) FROM sale;"
ssh://vault@127.0.0.1/home/vault/shop/repo::shopserver-2026-12-31T182738, 0 minutes old
good  1. twenty random files (0 changed since then)          20.0 s
good  2. only the table customer: 3 rows, sales untouched     2.1 s
good  3. the whole database shopdb                            0.6 s
good  4. everything: 574 files, 12M                           2.3 s
The way back works. You lose at most what is newer than 0 minutes.
status 0
Hawa, Musa, Fatu
50025
```

The three customers are back, and the 25 new sales are **still there**. If you had brought back the whole database, they would be lost. **The smallest way back that helps is always the best one.**

**The plan for the school.** The core of a good answer:

| Point | Decision | Reason |
|---|---|---|
| 3 copies | server, disk A, disk B | |
| 2 kinds | built-in disk, USB disk | |
| 1 elsewhere | **one of the two disks is always at the headmistress's home** | fire and thieves take whatever is in the room |
| 1 not changeable | the disk at home is **unplugged**. That is the best protection from attackers that exists, and it costs nothing | |
| 0 errors | on the first Monday of the month the exam runs from the disk that has just come back | |
| Encryption | yes, `borg`. The disk travels by motorbike taxi | the passphrase is in the safe of the school **and** with the education office |
| How long | 40 GB the first time at about 80 MB/s: 40,000 / 80 = 500 seconds, so **8 minutes**. With an old USB 2 port (30 MB/s) 22 minutes. After that only what is new, one minute | so it can run while the secretary drinks her tea |
| RPO | one day for a dead disk (each evening). **One week** for fire, because the disks are swapped on Fridays | this must be said openly, and the headmistress must agree |

And the sentences for the secretary, on a card beside the server:

> Every Friday, when the lamp on the black disk is **not** blinking: pull it out. Put it into the bag for Mrs Kamara. She gives you the red one. Plug it in. If the screen shows a green tick within ten minutes, everything is good. If it shows anything else, or if you forgot it: that is no tragedy. Call 076 000 000. **Never** plug in both disks at the same time.

The last sentence is the most important one. If both are plugged in, one burglar, one lightning strike or one virus takes all three copies.

**Compare with yours.** Did you calculate how long it takes? Did you think of the passphrase? Did you say honestly how much is lost in a fire?

## Hand in

```console
$ rm -rf store borg-key.txt; printf '%s\n' 'borg-key.txt' '*passphrase*' > .gitignore; printf '%s\n' '# Backups' '' '- `kfl-backup`, `kfl-backup.conf`: databases, folders, packages into two stores, examined at once' '- `restore-exam.sh`: four ways back, with times' '- `turn-back.sh`: on the vault, after an attack' '- `days.sh`: a folder for each day' '- `own-files.sh`: what is ours on this machine?' '- `PLAN.md`: a school without internet' '' '**Passphrase and key: in the safe, and in the password manager. Not here.**' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; git add -A && git commit -qm "Backups: two stores, vault, four ways back" && git ls-files
.gitignore
README.md
days.sh
kfl-backup
kfl-backup.conf
own-files.sh
restore-exam.sh
turn-back.sh
```

Add `PLAN.md` and `ATTACK.md`: half a page in your own words on what the burglar did, why the vault survived, and what would have happened **without** `--append-only`. This is piece 25 of your portfolio.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| the backup is good, the database in it is not | the folder was copied | `pg_dump`, or a snapshot |
| `Failed to create/acquire the lock` | another run, or a run that was killed | look whether one is running. Only then `borg break-lock` |
| the backup of a dead server cannot be opened | the passphrase was on the server | safe, password manager |
| the disk of the backups is full | nothing is ever deleted, or `compact` is missing | `prune` **and** `compact` |
| the restored files belong to the wrong user | unpacked without root | `sudo` |
| the backup has been running into an empty folder | the disk was not mounted | check with `findmnt` before you write |
| all is well for a year, then the test fails | nobody tested | `restore-exam.sh`, each week |

## Go deeper

**Restic, Kopia, Duplicity.** Restic is a sister of Borg. It can also save directly into cloud storage (S3), and there "object lock" takes the role of `--append-only`. What you learnt here applies there word for word.

**Pull instead of push.** The vault can also **fetch** the data itself. Then the server has no key to the vault at all. But the vault has a key to the server, and must be protected all the better.

**Every minute.** For a database `pg_dump` each hour may not be enough. PostgreSQL can send its book (the WAL) to the vault continuously, and then you can go back to **any second**. You will do that in the next lesson.

**What the law says.** Backups contain personal data. If a customer demands that he be deleted, he still stands in old backups. Usual answer: "He will be gone when the last old backup is gone, in 12 months, and until then nobody works with them." That must be written down.

## Check yourself

1. Two files were copied without an error, and the backup is wrong all the same. How can that be?
2. What do the five numbers in 3-2-1-1-0 mean?
3. Why is a RAID mirror not a backup?
4. How can seven complete days take hardly more space than one?
5. What did the burglar delete in the vault, and why was it still there?
6. Where must the passphrase be, and where must it not be?
7. Why do you bring back a table and not the whole database?
8. Why does `kfl-backup` test a random file, and not always the same one?

**Answers.** 1: time passed between the two (watch). 2: copies, kinds, elsewhere, unchangeable, errors in the test (concept). 3: it passes on mistakes at once (concept). 4: hard links, or pieces that are saved only once (C1, D1). 5: only the entry; append-only writes down the wish and keeps the pieces (E3). 6: safe and password manager; not only on the server (D1). 7: everything newer than the backup would be lost (project 2). 8: with time all of them get their turn (project 1).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** `days.sh` shall refuse if the target is on the same disk as the source. *Hint: `stat -c %d`.*
- **Medium.** Let `kfl-backup` compare the size of each dump with the last one, and warn if it is less than half. *Hint: your job from chapter 7 already does that.*
- **Hard.** Write the monthly job of the vault: `borg list`, count the archives of the last 30 days, refuse to tidy up if there are fewer than expected or if one is suddenly much larger (**encrypted files cannot be compressed and are all new**), and only then `prune` and `compact`. *Hint: `borg info --json`, `deduplicated_size`. A jump by a factor of ten is the best early warning of an attack that there is.*

## Quick reference

| I want | Way |
|---|---|
| a new store | `borg init -e repokey-blake2 STORE`, then `borg key export` |
| save | `borg create STORE::NAME FOLDERS` |
| what is in it? | `borg list STORE`, `borg list STORE::NAME` |
| one file back | `borg extract STORE::NAME path/without/slash` (into this folder) |
| what is different? | `borg diff STORE::A B` |
| tidy up | `borg prune --keep-daily 7 ... STORE && borg compact STORE` |
| is everything readable? | `borg check --verify-data STORE` |
| save a database | `pg_dump -Fc NAME > NAME.dump` |
| one table back | `pg_restore -a -1 -t TABLE -d NAME NAME.dump` |

## Workplace note

Once a month, without announcing it, ask a colleague: "Which file would you hate to lose most?" Then bring back yesterday's version of exactly this file, and put it on his desk. It takes you two minutes. For him it is the moment in which he begins to trust you. And you know something that hardly anybody in your profession knows for certain: that it works.

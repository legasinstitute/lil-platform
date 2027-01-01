---
id: m2-recovery
lang: en
title: "Disaster recovery"
minutes: 540
outcomes:
  - "Explain RPO and RTO to a person who has never heard of them, and measure both instead of guessing."
  - "Rebuild a dead server on another machine, from code and backup, with a stopwatch."
  - "Save a database continuously, and go back to any second."
  - "Undo a wrong command without losing what was done after it."
  - "Build a second server that takes over in under a minute, and prevent both from believing that they are the first."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** Two questions from the board

The board has read about the wholesaler across the road. Yesterday they asked me two questions, and I could not answer them:

1. "If our server burns down tonight: **when** can the shops sell again?"
2. "And **how many** of today's sales will be gone?"

I said: "It should be quick, and hardly anything." The chairwoman, who is a doctor, looked at me and said: "Mr Kanu, if I say to a patient *it should be quick*, he asks for another doctor."

I need two numbers. Not estimated. Measured. That means that somebody has to kill a server, and I would like that to be you, today, and not fate, in the rainy season.

## Before you begin

You need lesson 1 of this chapter, the database (chapter 8) and `fresh.sh` from chapter 4. Work in seven sittings of about 75 minutes. Your machine plays two parts today: it is the **vault** in Freetown, and in it runs the **server in Bo**, which will not survive this day.

```console
$ mkdir -p ~/lil/linux/w09/recovery/{repo,vault} && cd ~/lil/linux/w09/recovery
$ sudo apt-get update > /dev/null; sudo apt-get install -y postgresql-client systemd-container mmdebstrap nftables jq shellcheck > /dev/null 2>&1; psql --version
psql (PostgreSQL) 16.16 (Ubuntu 16.16-0ubuntu0.24.04.1)
$ sudo test -d /var/lib/machines/fresh || sudo mmdebstrap --variant=apt --components=main,universe --include=systemd,systemd-sysv,dbus,libpam-systemd,ca-certificates,apt-utils noble /var/lib/machines/fresh 2> /tmp/fresh.log; sudo ls /var/lib/machines
fresh
$ printf '%s\n' 'deb http://archive.ubuntu.com/ubuntu noble main universe' 'deb http://archive.ubuntu.com/ubuntu noble-updates main universe' 'deb http://security.ubuntu.com/ubuntu noble-security main universe' | sudo tee /var/lib/machines/fresh/etc/apt/sources.list > /dev/null
```

`fresh.sh` from chapter 4, so that you have it at hand:

Save this as `fresh.sh`:

```bash
#!/usr/bin/env bash
# file: fresh.sh
# A fresh Ubuntu for tests, inside this machine, with an address of its own.
# Usage: sudo bash fresh.sh new NAME [FOLDER]    a new empty machine; FOLDER is visible inside as /repo (read only)
#        sudo bash fresh.sh run NAME COMMAND...  do something in it, as root
#        sudo bash fresh.sh address NAME         its address, for curl and ssh
#        sudo bash fresh.sh restart NAME         restart it
#        sudo bash fresh.sh end NAME             switch it off and throw it away
set -euo pipefail
base=/var/lib/machines
number() { cat "$base/$1.number"; }
wait_for() {                                   # until its systemd says that everything has been started
  local state
  for _ in $(seq 120); do
    state=$(systemd-run -q -M "$1" --pipe --wait --collect systemctl is-system-running 2> /dev/null || true)
    case $state in running|degraded) return 0 ;; esac
    sleep 1
  done
  echo "the machine $1 does not come up: journalctl -u test-$1" >&2; return 1
}
cable() {                                      # a cable from this machine to the new one, and a way out to the internet
  local n; n=$(number "$1")
  ip netns add "kfl-$1"
  ip link add "kfl$n" type veth peer name eth0 netns "kfl-$1"
  ip addr add "10.20.$n.1/24" dev "kfl$n"; ip link set "kfl$n" up
  ip netns exec "kfl-$1" sh -c "ip link set lo up; ip addr add 10.20.$n.2/24 dev eth0; ip link set eth0 up; ip route add default via 10.20.$n.1"
  [ "$(cat /proc/sys/net/ipv4/ip_forward)" = 1 ] || sysctl -qw net.ipv4.ip_forward=1
  nft 'add table ip kfl_fresh; flush table ip kfl_fresh; add chain ip kfl_fresh out { type nat hook postrouting priority 100; }; add rule ip kfl_fresh out ip saddr 10.20.128.0/17 oifname != "kfl*" masquerade'
}
start() {
  local args=()
  if [ -f "$base/$1.folder" ]; then args+=(--bind-ro="$(cat "$base/$1.folder"):/repo"); fi
  systemctl reset-failed "test-$1" 2> /dev/null || true
  cable "$1"
  systemd-run -q --unit="test-$1" -p KillMode=mixed -p Delegate=yes \
    systemd-nspawn -q --keep-unit --boot --machine="$1" --directory="$base/$1" --resolv-conf=off --timezone=off \
    --network-namespace-path="/run/netns/kfl-$1" --capability=CAP_NET_ADMIN "${args[@]}"
  wait_for "$1"
}
off() { systemctl stop "test-$1" 2> /dev/null || true; ip netns del "kfl-$1" 2> /dev/null || true; }
[ $# -ge 2 ] || { sed -n '3,9s/^# //p' "$0"; exit 2; }
what=$1 name=$2; shift 2
case $what in
  new)
    if [ -d "$base/$name" ]; then echo "$name exists already" >&2; exit 1; fi
    cp -a --reflink=auto "$base/fresh" "$base/$name"
    for n in $(seq 200 250); do grep -qsx "$n" "$base"/*.number || break; done; echo "$n" > "$base/$name.number"
    if [ $# -gt 0 ]; then readlink -f "$1" > "$base/$name.folder"; fi
    echo "$name" > "$base/$name/etc/hostname"; printf '127.0.0.1 localhost\n127.0.1.1 %s\n' "$name" > "$base/$name/etc/hosts"
    dns=/run/systemd/resolve/resolv.conf; [ -f $dns ] || dns=/etc/resolv.conf
    rm -f "$base/$name/etc/resolv.conf"; cp -L "$dns" "$base/$name/etc/resolv.conf"
    start "$name"; echo "$name is ready" ;;
  run)     systemd-run -q -M "$name" --pipe --wait --collect --setenv=TERM=dumb -- "$@" ;;
  address) echo "10.20.$(number "$name").2" ;;
  restart) off "$name"; start "$name"; echo "$name was restarted" ;;
  end)     off "$name"; rm -rf --one-file-system "${base:?}/${name:?}" "$base/$name.folder" "$base/$name.number"; echo "$name is gone" ;;
  *) echo "unknown: $what" >&2; exit 2 ;;
esac
```

## Concept

### 1. Two numbers on one line

```text
      last backup            DISASTER                                running again
           |                     |                                         |
  ---------+---------------------+-----------------------------------------+-------> time
           |<------ RPO -------->|<----------------- RTO ----------------->|
              work that is lost              time without the server
```

| Number | Question | Depends on |
|---|---|---|
| **RPO** | How much work may be lost? | **how often** you save |
| **RTO** | How long may it take? | **how quickly you can build**, and whether you have practised |

### 2. What costs what

| Way | RPO | RTO | Cost |
|---|---|---|---|
| dump each night | up to 24 hours | hours | nearly nothing |
| dump each hour | up to 1 hour | hours | little |
| continuous (the book of the database goes to the vault) | seconds | half an hour | a little work |
| a second server that listens in | seconds | a minute | a second server, and more care |

**It is not true that everybody needs the last line.** The question to the board is: "One hour without the server costs you how much?" If the answer is 200,000 Leones and a second server costs 3 million a year, the board can decide for itself.

### 3. Where do the hours go?

People think of copying the data. That is the shortest part. In real accidents the time goes like this:

1. **noticing** (nobody looks before eight)
2. **deciding** ("perhaps it will come back?")
3. finding: who has the password, where is the instruction?
4. a machine
5. building
6. data
7. examining
8. switching over

One to three take longer than all the rest together, and they cost no money at all. They only cost **a sheet of paper and an exercise**.

## Watch it done

Sorie builds the server in Bo. From a folder, not by hand, as you have learnt:

Save this as `repo/setup.sh`:

```bash
#!/usr/bin/env bash
# file: repo/setup.sh
# Makes an empty Ubuntu into the shop server. Runs INSIDE the new machine.   Expects the passwords in /root/secrets
set -euo pipefail
# shellcheck source=/dev/null
. /root/secrets                                  # APP=... VAULT=...
step() { echo "   $(date +%T) $*"; }
if ! command -v pg_lsclusters > /dev/null; then
  apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends postgresql > /tmp/apt.txt 2>&1 || { tail -3 /tmp/apt.txt; exit 1; }; step "PostgreSQL installed"; fi
cat > /etc/postgresql/16/main/conf.d/kfl.conf << 'END'
listen_addresses = '*'
wal_level = replica
max_wal_senders = 5
max_replication_slots = 5
max_slot_wal_keep_size = 2GB        # if the vault is away for long: rather a gap in the vault than a full disk here
hot_standby = on
END
grep -q 'kfl rules' /etc/postgresql/16/main/pg_hba.conf || cat >> /etc/postgresql/16/main/pg_hba.conf << 'END'
# kfl rules
host shop        shop_app 10.20.0.0/16 scram-sha-256
host replication vault    10.20.0.0/16 scram-sha-256
host postgres    vault    10.20.0.0/16 scram-sha-256
END
systemctl restart postgresql@16-main
sql() { (cd / && runuser -u postgres -- psql -X -q -At -v ON_ERROR_STOP=1 "$@"); }
sql << SQL
DO \$\$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'shop_app') THEN CREATE ROLE shop_app LOGIN; END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'vault') THEN CREATE ROLE vault LOGIN REPLICATION; END IF;
END \$\$;
ALTER ROLE shop_app PASSWORD '$APP'; ALTER ROLE vault PASSWORD '$VAULT'; GRANT pg_monitor TO vault;
SQL
if [ "$(sql -c "SELECT count(*) FROM pg_database WHERE datname = 'shop'")" = 0 ]; then
  sql -c "CREATE DATABASE shop"
  sql -d shop -c "CREATE TABLE sale (id bigserial PRIMARY KEY, at timestamptz NOT NULL DEFAULT clock_timestamp(), what text NOT NULL, bags int NOT NULL); GRANT SELECT, INSERT, UPDATE, DELETE ON sale TO shop_app; GRANT USAGE, SELECT ON SEQUENCE sale_id_seq TO shop_app"
  sql -d shop -c "INSERT INTO sale (at, what, bags) SELECT now() - (n || ' minutes')::interval, (ARRAY['rice','beans','oil'])[1 + n % 3], 1 + n % 5 FROM generate_series(1, 100000) n"
fi
step "database ready, $(sql -d shop -c 'SELECT count(*) FROM sale') sales"
```

And the cash desks. They sell all the time, and **they write down every receipt that the server has confirmed**. That is the trick of this whole lesson: afterwards you can count what was lost.

Save this as `desks.sh`:

```bash
#!/usr/bin/env bash
# file: desks.sh
# The cash desks: sell all the time, and write each CONFIRMED receipt into receipts.txt.  Usage: desks.sh start | stop | lost
set -uo pipefail
cd "$(dirname "$0")" || exit
# shellcheck source=/dev/null
. secrets/bo; export PGPASSWORD=$APP PGCONNECT_TIMEOUT=2
ask() { psql -X -q -At -h "$(cat address)" -U shop_app -d shop "$@"; }      # the file "address" is our telephone book (DNS)
case ${1:-} in
  start)
    rm -f STOP; : >> receipts.txt
    (while [ ! -e STOP ]; do
       if id=$(ask -c "INSERT INTO sale (what, bags) VALUES ('rice', 1) RETURNING id" 2> /dev/null) && [ -n "$id" ]; then echo "$id $(date +%s.%N)" >> receipts.txt; else echo "x $(date +%s.%N)" >> receipts.txt; fi
       sleep 0.2; done) > /dev/null 2>&1 & echo "the desks are open" ;;
  stop) touch STOP; sleep 1; echo "the desks are closed: $(grep -vc '^x' receipts.txt) receipts" ;;
  lost)      # which confirmed receipts does the server not know any more? And how long was it closed?
    ask -c "SELECT id FROM sale WHERE bags = 1 AND what = 'rice'" | sort > /tmp/known.txt
    grep -v '^x' receipts.txt | cut -d' ' -f1 | sort | comm -23 - /tmp/known.txt | wc -l | sed 's/$/ confirmed sale(s) are lost/'
    awk '$1 == "x" {if (!a) a = $2} $1 != "x" && a {if ($2 - a > m) m = $2 - a; a = 0} END {printf "longest time without the server: %d seconds\n", m}' receipts.txt ;;
  *) echo "start | stop | lost" >&2; exit 2 ;;
esac
```

```console
$ shellcheck fresh.sh repo/setup.sh desks.sh; mkdir -m 700 secrets; (umask 077; printf 'APP=%s\nVAULT=%s\n' "$(openssl rand -hex 12)" "$(openssl rand -hex 12)" > secrets/bo); chmod +x ./*.sh
$ build() { sudo ./fresh.sh new "$1" repo > /dev/null && sudo ./fresh.sh run "$1" sh -c 'umask 077; cat > /root/secrets' < secrets/bo && sudo ./fresh.sh run "$1" bash /repo/setup.sh; }
$ time build bo; sudo ./fresh.sh address bo | tee address; ./desks.sh start; sleep 5; tail -2 receipts.txt
   18:55:17 PostgreSQL installed
   18:55:19 database ready, 100000 sales

real    0m21.877s
user    0m0.045s
sys     0m0.137s
10.20.200.2
the desks are open
100020 1798743324.656865683
100021 1798743324.900591390
$ bury() { local n; n=$(sudo cat "/var/lib/machines/$1.number"); sudo ./fresh.sh end "$1"; echo "$n" | sudo tee "/var/lib/machines/dead-$1.number" > /dev/null; }
```

(The last line is for later: `bury` destroys a machine and makes sure that its **address is not given to the next one**. When I tried this lesson for the first time, the new server got the address of the dead one. The cash desks found it at once and sold 90 bags into a machine that was only half built, and was emptied a minute later. A new server must not be reachable for anybody before it has been examined.)

"There is the shop. It lives, it sells, and in front of me lies the list of receipts. Now I have time until somebody pulls the plug. Let us see what that means if we only do what most people do."

## Lab

### Part A. The first death: with a dump (sitting 1)

**A1. The hourly backup.** The vault fetches it, the server knows nothing about the vault:

```console
$ dump() { PGPASSWORD=$(. secrets/bo; echo "$APP") pg_dump -h "$(cat address)" -U shop_app -Fc shop > vault/shop.dump.part && mv vault/shop.dump.part vault/shop.dump; }; dump; ls -lh vault | awk 'NR > 1 {print $5, $9}'; pg_restore -l vault/shop.dump | grep -E 'DATA|SEQUENCE SET'; sleep 20
459K shop.dump
3395; 0 16389 TABLE DATA public sale postgres
3405; 0 0 SEQUENCE SET public sale_id_seq postgres
```

The twenty seconds stand for the hour until the next backup. And now:

```console
$ bury bo
bo is gone
```

This is no simulation. The machine is **gone**, with its disk. Start the clock, and do it by hand, in peace. What is the first step?

**A2. By hand.**

```console
$ build bo2; sudo ./fresh.sh run bo2 runuser -u postgres -- psql -q -d shop -c 'TRUNCATE sale'
   18:56:03 PostgreSQL installed
   18:56:06 database ready, 100000 sales
$ sudo ./fresh.sh run bo2 runuser -u postgres -- pg_restore -a -d shop < vault/shop.dump; sudo ./fresh.sh run bo2 runuser -u postgres -- psql -q -At -F ' ' -d shop -c "SELECT max(id), (SELECT last_value FROM sale_id_seq) FROM sale;"
100021 100021
$ sudo ./fresh.sh address bo2 > address; sleep 3; ./desks.sh stop; ./desks.sh lost
the desks are closed: 111 receipts
79 confirmed sale(s) are lost
longest time without the server: 22 seconds
```

There are your two numbers, measured for the first time: so many sales are lost, and for so long nothing went. **RPO and RTO are not a promise. They are a measurement.** And the longer the time since the last dump, the larger the first number: with a dump each night it would be the whole day.

**A receipt was confirmed and has disappeared.** The customer has it in his pocket. That is worse than if the machine had said "please wait".

And why did we look at the last two numbers, the highest receipt and the counter? They must agree. The dump has brought back both (`SEQUENCE SET`). If you ever bring back **only the rows** of a table, the counter stands still, and the next sale gets a number that exists already.

*A good place to stop.*

### Part B. Continuously (sitting 2)

**B1. The book.** Before PostgreSQL changes anything, it writes it into its book, the WAL (write-ahead log). After a power cut it reads the last pages and knows what was going on. The idea is so simple that one could have it oneself: **if the vault gets a copy of each page of this book, it can do the same.** Two parts belong together:

| Part | Is | How often |
|---|---|---|
| base backup | a photograph of the whole folder of the database, taken while it runs | once a day or a week |
| WAL | every change since then, in files of 16 MB | **all the time** |

```text
   base (Sunday) ----- WAL ----- WAL ----- WAL ----- WAL ----> now
                                       ^
                         back to exactly this second
```

**B2. The vault listens in.**

```console
$ export PGPASSFILE=$PWD/secrets/vault.pgpass; (. secrets/bo; umask 077; echo "*:5432:*:vault:$VAULT" > secrets/vault.pgpass); v() { psql -X -At -h "$(cat address)" -U vault -d postgres "$@"; }
$ mkdir -p vault/wal; pg_receivewal -h "$(cat address)" -U vault -D vault/wal --slot kfl_vault --create-slot --if-not-exists
$ pg_receivewal -h "$(cat address)" -U vault -D vault/wal --slot kfl_vault --synchronous > vault/wal.log 2>&1 & sleep 2; time pg_basebackup -h "$(cat address)" -U vault -D vault/base -X none -c fast -l "first photograph" 2>&1 | grep -v NOTICE; du -sh vault/base; ls vault/wal
[1] 12708

real    0m0.366s
user    0m0.034s
sys     0m0.067s
39M     vault/base
000000010000000000000003  000000010000000000000004
```

`pg_receivewal` is like a listener who is on the phone all the time and takes notes. `--slot` is a bookmark on the server: it does not throw away any page that the vault has not got yet. (With a limit: `max_slot_wal_keep_size` in `setup.sh`. **A forgotten bookmark has already filled the disk of many a server.**)

**B3. Is he listening?**

```console
$ ./desks.sh start; sleep 3; v -F ' ' -c "SELECT client_addr, state, pg_wal_lsn_diff(sent_lsn, flush_lsn) AS bytes_behind FROM pg_stat_replication;" -c "SELECT slot_name, active, wal_status FROM pg_replication_slots;"; ls -l vault/wal | awk 'NR > 1 {print $5, $9}' | tail -2
the desks are open
10.20.201.1 streaming 0
kfl_vault t reserved
16777216 000000010000000000000004
16777216 000000010000000000000005.partial
```

The file with `.partial` at the end is the page that is being written at this moment. **Watch this line in your monitoring:** if `active` is `f`, nobody is listening, and your RPO grows with every minute without anybody noticing.

*A good place to stop.*

### Part C. "I only wanted to correct one sale" (sitting 3)

**C1. The most frequent disaster is not fire.** It is a human being with a keyboard. Musa wants to correct one sale, and forgets the `WHERE`:

```console
$ sleep 2; NOW=$(v -c "SELECT now();"); echo "$NOW"; sleep 2
2026-12-31 18:56:19.540145+00
$ PGPASSWORD=$(. secrets/bo; echo "$APP") psql -X -h "$(cat address)" -U shop_app -d shop -c "UPDATE sale SET what = 'beans', bags = 99;"; sleep 4
UPDATE 100058
```

100,000 sales are wrong. **And the shops go on selling.** Meanwhile dozens of right, new sales have been added. If you bring back the whole server to the state of before, they are gone. So: **do not touch the server.** Bring up the past **beside** it, and fetch only what you need.

**C2. The past, on a machine of its own.** A tool that you will need several times today:

Save this as `past.sh`:

```bash
#!/usr/bin/env bash
# file: past.sh
# Brings base backup and WAL into a machine, and lets the database read up to a certain time.
# Usage: past.sh MACHINE "2027-01-31 14:05:00+00" | end         (the machine must have been built with setup.sh)
set -euo pipefail
cd "$(dirname "$0")"
machine=${1:?"usage: past.sh MACHINE TIME|end"} time=${2:?"up to when? or: end"}
in_() { sudo ./fresh.sh run "$machine" "$@"; }
data=/var/lib/postgresql/16/main wal=/var/lib/postgresql/wal-in
in_ systemctl stop postgresql@16-main
in_ sh -c "rm -rf $data $wal; install -d -m 700 -o postgres -g postgres $data $wal"
tar -C vault/base -c . | in_ tar -x -C $data
# (tar may say 1 here: the newest page is being written at this very moment. That is all right)
{ tar -C vault/wal -c . 2> /dev/null || [ $? = 1 ]; } | in_ tar -x -C $wal
{ echo "restore_command = 'cp $wal/%f %p 2> /dev/null || cp $wal/%f.partial %p'"
  echo "recovery_target_action = 'promote'"
  [ "$time" = end ] || echo "recovery_target_time = '$time'"; } | in_ sh -c "cat > /etc/postgresql/16/main/conf.d/past.conf; touch $data/recovery.signal; chown -R postgres:postgres $data $wal"
in_ systemctl start postgresql@16-main
for _ in $(seq 120); do [ "$(in_ runuser -u postgres -- psql -At -c 'SELECT pg_is_in_recovery()' 2> /dev/null || true)" = f ] && break; sleep 1; done
in_ rm /etc/postgresql/16/main/conf.d/past.conf
echo "$machine stands at: $(in_ runuser -u postgres -- psql -At -d shop -c 'SELECT max(at) FROM sale')"
```

```console
$ shellcheck past.sh; chmod +x past.sh; build look > /dev/null; ./past.sh look "$NOW"
look stands at: 2026-12-31 18:56:19.379437+00
$ look() { sudo ./fresh.sh run look runuser -u postgres -- "$@"; }; look psql -At -F ' ' -d shop -c "SELECT what, count(*) FROM sale GROUP BY 1 ORDER BY 1;"
beans 33334
oil 33333
rice 33383
```

There it stands, the world of before the mistake, to the second. `restore_command` is the only clever line in the script: the database asks for one page after the other, and the script puts it on the table.

**C3. Only fetch what is needed.** The right values from the past into the present, for exactly those sales that existed at that time. The new ones stay untouched:

```console
$ look psql -q -d shop -c "COPY (SELECT id, what, bags FROM sale) TO STDOUT" > right.txt; wc -l < right.txt
100050
$ (echo 'BEGIN; CREATE TEMP TABLE was (id bigint, what text, bags int); COPY was FROM STDIN;'; cat right.txt; echo '\.'; echo "UPDATE sale s SET what = w.what, bags = w.bags FROM was w WHERE s.id = w.id AND (s.what, s.bags) IS DISTINCT FROM (w.what, w.bags); COMMIT;") > repair.sql; PGPASSWORD=$(. secrets/bo; echo "$APP") psql -X -v ON_ERROR_STOP=1 -h "$(cat address)" -U shop_app -d shop < repair.sql
BEGIN
CREATE TABLE
COPY 100050
UPDATE 100050
COMMIT
$ ./desks.sh stop; PGPASSWORD=$(. secrets/bo; echo "$APP") psql -X -At -F ' ' -h "$(cat address)" -U shop_app -d shop -c "SELECT what, count(*) FROM sale GROUP BY 1 ORDER BY 1;" -c "SELECT count(*) FROM sale WHERE bags = 99;"
the desks are closed: 269 receipts
beans 33342
oil 33333
rice 33515
8
```

Perhaps a few sales are left with 99. These are the ones that were made in the seconds **between** your `NOW` and Musa's mistake: they are not in the past that you fetched, but his command caught them. **How would you find the exact second of the mistake?** From the log of the database, if it writes down changes (`log_statement = 'mod'`), or by trying: the state one second later, until the wrong values appear. A machine of the past costs two minutes. You may have as many as you like.

```console
$ sudo ./fresh.sh end look; rm right.txt repair.sql
look is gone
```

*A good place to stop.*

### Part D. The second death (sitting 4)

The same as in part A. But this time the vault has been listening:

```console
$ rm -rf vault/base; pg_basebackup -h "$(cat address)" -U vault -D vault/base -X none -c fast 2>&1 | grep -v NOTICE; rm -f receipts.txt; ./desks.sh start; sleep 15; bury bo2
the desks are open
bo2 is gone
$ sleep 1; build bo3; ./past.sh bo3 end; sudo ./fresh.sh address bo3 > address; sleep 3; ./desks.sh stop; ./desks.sh lost
   18:57:59 PostgreSQL installed
   18:58:03 database ready, 100000 sales
bo3 stands at: 2026-12-31 18:57:25.164786+00
the desks are closed: 65 receipts
0 confirmed sale(s) are lost
longest time without the server: 42 seconds
```

Compare with part A. The time is similar, but the first number is **zero**, or at most one. Not because the backup was made later, but because it never stopped.

**Why "at most one"?** Between the confirmation to the cash desk and the note in the vault there is a fraction of a millisecond. If you need a guaranteed zero, the server must **wait** for the vault before it confirms (`synchronous_standby_names`). The price: each sale takes longer, and if the vault is gone, **nobody can sell any more**. That is a decision for the board, and not for you.

**Try it yourself, round 1.** Your vault has been listening for three months, and the disk is filling up. What may you delete, and what not? *Hint: which WAL file does the oldest base backup that you want to keep need first?*

**Answer.** Everything that is older than the start of the oldest base. It stands in the base itself, and the names of the files are numbers in order. (On a machine with the PostgreSQL server there is a ready-made tool for it, `pg_archivecleanup`.)

```console
$ grep 'START WAL' vault/base/backup_label; F=$(sed -n 's/.*file \([0-9A-F]*\)).*/\1/p' vault/base/backup_label); ls vault/wal
START WAL LOCATION: 0/9000028 (file 000000010000000000000009)
000000010000000000000003  000000010000000000000006  000000010000000000000009
000000010000000000000004  000000010000000000000007  00000001000000000000000A.partial
000000010000000000000005  000000010000000000000008
$ for w in vault/wal/0*; do n=$(basename "$w"); if [[ ${n%%.*} < $F ]]; then rm "$w"; echo "not needed any more: $n"; fi; done
not needed any more: 000000010000000000000003
not needed any more: 000000010000000000000004
not needed any more: 000000010000000000000005
not needed any more: 000000010000000000000006
not needed any more: 000000010000000000000007
not needed any more: 000000010000000000000008
```

If only **one** file in the middle is missing, everything behind it is worthless. So never delete by date, and never by hand.

*A good place to stop.*

## Project 1: one command, with a stopwatch (sitting 5)

At three in the night nobody types what you typed in part D. Write `recover.sh`: it does everything, measures each step, examines the result **before** it switches over, and prints the two numbers for the board.

Save this as `recover.sh`:

```bash
#!/usr/bin/env bash
# file: recover.sh
# Builds a new server from code and vault, examines it, and switches over.   Usage: recover.sh NEW-NAME [TIME]
# Exit status: 0 the new one is working; 1 it is not, nothing was switched over
set -euo pipefail
cd "$(dirname "$0")"
new=${1:?"usage: recover.sh NEW-NAME [TIME]"} time=${2:-end} start=$(date +%s) last=$(date +%s) table=""
step() { local now; now=$(date +%s); table+=$(printf '%-28s %4d s' "$1" $((now - last)))$'\n'; echo "== $1: $((now - last)) s"; last=$now; }
fail() { echo "NOT switched over: $*" >&2; exit 1; }
trap 'echo "stopped in line $LINENO. Nothing was switched over" >&2' ERR
. secrets/bo; export PGPASSFILE=$PWD/secrets/vault.pgpass PGCONNECT_TIMEOUT=3

# Is the old one really dead? Two servers that both sell are worse than none
old=$(cat address)
if pg_isready -q -h "$old" -t 3; then [ "${SURE:-}" = yes ] || fail "$old is still answering! If you know what you are doing: SURE=yes $0 $*"; fi
for f in vault/base/backup_label repo/setup.sh; do [ -s "$f" ] || fail "$f is missing"; done
newest=$(find vault/wal -type f -printf '%T@\n' | sort -n | tail -1); echo "the vault heard the last page $(( $(date +%s) - ${newest%.*} )) s ago"
step "looking, deciding"

sudo ./fresh.sh new "$new" repo > /dev/null;                                              step "a machine"
sudo ./fresh.sh run "$new" sh -c 'umask 077; cat > /root/secrets' < secrets/bo
sudo ./fresh.sh run "$new" bash /repo/setup.sh > /tmp/build.txt || fail "$(tail -2 /tmp/build.txt)"; step "building it from code"
./past.sh "$new" "$time";                                                                 step "bringing back the data"

address=$(sudo ./fresh.sh address "$new")
ask() { PGPASSWORD=$APP psql -X -q -At -h "$address" -U shop_app -d shop "$@"; }
n=$(ask -c "SELECT count(*) FROM sale") || fail "it does not answer"
[ "$n" -gt 1000 ] || fail "only $n sales. That cannot be right"
probe=$(ask -c "BEGIN; INSERT INTO sale (what, bags) VALUES ('probe', 1) RETURNING id; ROLLBACK") || fail "it does not take a sale"
[ "$probe" -gt "$(ask -c 'SELECT max(id) FROM sale')" ] || fail "the numbers of the receipts are not right"
echo "examined: $n sales, the newest from $(ask -c 'SELECT max(at) FROM sale')";          step "examining"

echo "$address" > address;                                                                step "switching over"
echo; echo "$table"; echo "all together: $(( $(date +%s) - start )) s.    The old address was $old, the new one is $address"
echo "NOW: tell the vault to listen to the new one (listen.sh), and make a new base backup"
```

Save this as `listen.sh`:

```bash
#!/usr/bin/env bash
# file: listen.sh
# Lets the vault listen to the server that stands in the file "address", with a new base backup.   Usage: listen.sh
set -euo pipefail
cd "$(dirname "$0")"; export PGPASSFILE=$PWD/secrets/vault.pgpass
pkill -f 'pg_receivewal .*--slot kfl_vault' || true; sleep 1
keep=vault/before-$(date +%H%M%S); if [ -d vault/base ]; then mkdir "$keep"; mv vault/base vault/wal "$keep/"; fi      # the old ones stay until the new ones are good
mkdir -p vault/wal
pg_receivewal -h "$(cat address)" -U vault -D vault/wal --slot kfl_vault --create-slot --if-not-exists
nohup pg_receivewal -h "$(cat address)" -U vault -D vault/wal --slot kfl_vault --synchronous > vault/wal.log 2>&1 < /dev/null &
sleep 2; pg_basebackup -h "$(cat address)" -U vault -D vault/base -X none -c fast 2>&1 | grep -v NOTICE || true
[ -s vault/base/backup_label ] && pgrep -f 'pg_receivewal .*--slot kfl_vault' > /dev/null && echo "the vault is listening to $(cat address)"
```

```console
$ shellcheck -e SC1091,SC2024 recover.sh listen.sh; chmod +x recover.sh listen.sh; ./listen.sh; rm -f receipts.txt; ./desks.sh start; sleep 5; ./recover.sh bo4   # fails
the vault is listening to 10.20.202.2
the desks are open
NOT switched over: 10.20.202.2 is still answering! If you know what you are doing: SURE=yes ./recover.sh bo4
$ bury bo3; ./recover.sh bo4 | tail -11; sleep 3; ./desks.sh stop; ./desks.sh lost
bo3 is gone
== switching over: 0 s

looking, deciding               0 s
a machine                       1 s
building it from code          27 s
bringing back the data          5 s
examining                       0 s
switching over                  0 s

all together: 33 s.    The old address was 10.20.202.2, the new one is 10.20.203.2
NOW: tell the vault to listen to the new one (listen.sh), and make a new base backup
the desks are closed: 29 receipts
0 confirmed sale(s) are lost
longest time without the server: 39 seconds
```

The first call **refused**, because the old server was still alive. That is no nuisance, it is the most important line in the script. You will see in part 7 why.

**Now you can answer the chairwoman.** Take the table, add honestly what no script can do (noticing: 15 minutes; deciding: 10; fetching a new computer: 2 hours if there is none in the cupboard), and write **one** sentence: "Three hours, and we lose no confirmed sale. If we put a spare computer in the cupboard, one hour."

## Project 2: the sheet of paper (sitting 6)

The script lies on a server. Where does the script lie when the server is gone? Write `PLAN.md`, print it out, and put it into a drawer. It must answer these questions, on **two pages**:

Save this as `PLAN.md`:

```text
# If the server in Bo is gone                                      Version 3, 31 December 2026. On paper: safe, Sorie's home, shop in Bo

## Who decides?      Sorie, 076 000 000. If he does not answer within 10 minutes: Fatu, 077 000 000. After that: you.
The sentence is: "I am declaring a disaster." From then on nobody discusses whether it will perhaps come back.

## In the first 10 minutes
1. Does it really not answer? From TWO places (your phone without WLAN counts as the second).
2. Is the power on? Is the internet there? Ask Bo on the phone.
3. Shops: "Please write on paper from now on. We will tell you by ______." Give a time, even if it is a guess.
4. ONE person writes down the time and each step. That is not a side job.

## The order
| | System | Why in this place | Who | Expected |
|---|---|---|---|---|
| 1 | names (DNS), sign-in | nothing works without them | Fatu | 15 min |
| 2 | database of the shops | the shops stand still | Ama | 10 min with recover.sh |
| 3 | stock page | needs 2 | Ama | 5 min with deploy.sh |
| 4 | files, mail | annoying, but nobody stands still | Musa | the next day |

## What you need, and where it is
| | Where | Who can get at it |
|---|---|---|
| code, scripts | Git, and on the USB stick in the safe | all three |
| passphrase and key of the backups | envelope in the safe; password manager | Sorie, Fatu |
| a machine | the grey computer in the cupboard. Or: account at the provider, card in the safe | Ama |
| this plan | you are holding it in your hand | |

## Commands         ./recover.sh NAME        then ./listen.sh        then the shops one after the other, Bo first

## When it is over
Tell the shops which receipts have to be entered again (from ______ to ______). Then sleep. The next day: what did we learn?

## Practised on      | 31 Dec 2026 | Ama | 94 s from the command, 0 sales lost |   Next time: 31 March, with Musa, without help
```

The last line is the one that counts. **A plan that nobody has practised is a story.** And let somebody else do the exercise. You know where everything is, that is precisely why you are the wrong person to test it.

## Project 3, on your own: less than a minute (sitting 7)

The board has calculated. An hour without the server costs more than a second machine. The new numbers: **RTO one minute, RPO nearly zero.** For that the second server must not be built after the disaster, but must stand there already, and know everything.

1. Build a machine `twin` that listens to the first one **all the time** and can be read (a *standby*). *Hint: `pg_basebackup -R` writes everything that a standby needs, together with a slot of its own.*
2. Write `twin.sh status`: is it listening, how far behind is it, may it take over?
3. Write `twin.sh takeover`: makes the twin the first one, and switches over. **Beforehand it must make sure that the old one cannot come back and go on selling.** Think: what happens if only the cable between the two was unplugged, and both are alive?
4. Measure with the cash desks. Then do it again, but this time the old one is **not** dead: only its network is gone for a while.

Plan three hours. The second question of number 3 is the hardest one in this chapter. Large companies have failed at it.

## Solution

Save this as `twin.sh`:

```bash
#!/usr/bin/env bash
# file: twin.sh
# A second server that listens in, and takes over.   Usage: twin.sh make | status | takeover       names: first and twin stand in the file "pair"
set -euo pipefail
cd "$(dirname "$0")"; export PGPASSFILE=$PWD/secrets/vault.pgpass PGCONNECT_TIMEOUT=2
read -r first twin < pair
in_() { local m=$1; shift; sudo ./fresh.sh run "$m" "$@"; }
one() { psql -X -q -At -h "$1" -U vault -d postgres -c "$2" 2> /dev/null; }
A=$(sudo ./fresh.sh address "$first" 2> /dev/null || cat address)
case ${1:-} in
  make)
    sudo ./fresh.sh new "$twin" repo > /dev/null; in_ "$twin" sh -c 'umask 077; cat > /root/secrets' < secrets/bo; in_ "$twin" bash /repo/setup.sh > /dev/null
    in_ "$twin" systemctl stop postgresql@16-main
    in_ "$twin" sh -c "rm -rf /var/lib/postgresql/16/main; umask 077; echo '*:5432:*:vault:$(sed -n 's/^VAULT=//p' secrets/bo)' > /var/lib/postgresql/.pgpass; chown postgres:postgres /var/lib/postgresql/.pgpass"
    # -R: write down whom to listen to. -C -S: a bookmark of its own on the first server
    in_ "$twin" runuser -u postgres -- pg_basebackup -h "$A" -U vault -D /var/lib/postgresql/16/main -R -C -S kfl_twin -X stream -c fast
    in_ "$twin" systemctl start postgresql@16-main; echo "$twin listens to $first" ;;
  status)
    B=$(sudo ./fresh.sh address "$twin")
    if [ "$(one "$A" 'SELECT pg_is_in_recovery()')" = f ]; then echo "$first ($A) is the first one"; else echo "$first ($A) does NOT answer"; fi
    case $(one "$B" 'SELECT pg_is_in_recovery()') in
      t) echo "$twin ($B) listens in, it is $(one "$A" "SELECT pg_wal_lsn_diff(sent_lsn, replay_lsn) FROM pg_stat_replication WHERE application_name LIKE '%main'" || echo '?') bytes behind; last heard $(one "$B" "SELECT coalesce(round(extract(epoch FROM now() - pg_last_xact_replay_timestamp()))::text, '?')") s ago" ;;
      f) echo "$twin ($B) is a first one ITSELF. If $first is that, too: DANGER" ;;
      *) echo "$twin does not answer. There is no twin at the moment!"; exit 1 ;; esac ;;
  takeover)
    B=$(sudo ./fresh.sh address "$twin"); t=$(date +%s%N)
    [ "$(one "$B" 'SELECT pg_is_in_recovery()')" = t ] || { echo "$twin is not listening, it cannot take over" >&2; exit 1; }
    for i in 1 2 3; do if pg_isready -q -h "$A" -t 2; then [ "${SURE:-}" = yes ] || { echo "$first answers. No takeover. (planned? SURE=yes)" >&2; exit 1; }; fi; sleep 1; : "$i"; done
    # FENCE FIRST. We cannot see whether the first one is dead or only cannot be reached. So we make sure that it is dead:
    # here by switching off the machine from outside. In real life: the power socket, the console of the provider, the switch port.
    # Pull the plug, do not ask politely: a server that cannot reach its twin takes a minute to shut down in good order.
    sudo systemctl kill -s KILL "test-$first" 2> /dev/null || true; sleep 1
    if ! systemctl is-active -q "test-$first"; then echo "$first is switched off for certain"; else echo "I cannot make sure that $first is dead. NO takeover" >&2; exit 1; fi
    in_ "$twin" runuser -u postgres -- psql -q -c 'SELECT pg_promote()' > /dev/null
    [ "$(one "$B" 'SELECT pg_is_in_recovery()')" = f ] || { echo "$twin did not become the first one" >&2; exit 1; }
    echo "$B" > address; echo "$twin has taken over in $(( ($(date +%s%N) - t) / 1000000000 )) s. It is ALONE now: build a new twin" ;;
  *) sed -n '3s/^# //p' "$0" >&2; exit 2 ;;
esac
```

```console
$ shellcheck -e SC2024 twin.sh; chmod +x twin.sh; echo "bo4 bo5" > pair; ./twin.sh make; rm -f receipts.txt; ./desks.sh start; sleep 4; ./twin.sh status
bo5 listens to bo4
the desks are open
bo4 (10.20.203.2) is the first one
bo5 (10.20.204.2) listens in, it is 0 bytes behind; last heard 0 s ago
$ ./twin.sh takeover   # fails
bo4 answers. No takeover. (planned? SURE=yes)
$ sudo systemctl kill -s KILL test-bo4; sleep 1; ./twin.sh takeover; sleep 3; ./desks.sh stop; ./desks.sh lost
bo4 is switched off for certain
bo5 has taken over in 4 s. It is ALONE now: build a new twin
the desks are closed: 28 receipts
0 confirmed sale(s) are lost
longest time without the server: 5 seconds
```

**Seconds.** And no confirmed sale is missing, or at most one. Now the mean case: the first one is **alive**, but nobody can reach it. We build a new twin and unplug the cable:

```console
$ echo "bo5 bo6" > pair; bury bo4 > /dev/null; ./twin.sh make; rm -f receipts.txt; ./desks.sh start; sleep 4; N=$(sudo cat /var/lib/machines/bo5.number); sudo ip link set "kfl$N" down; sleep 2; ./twin.sh status
bo6 listens to bo5
the desks are open
bo5 (10.20.204.2) does NOT answer
bo6 (10.20.205.2) listens in, it is ? bytes behind; last heard 2 s ago
$ ./twin.sh takeover; sudo ip link set "kfl$N" up; sleep 3; ./desks.sh stop; ./desks.sh lost; systemctl is-active test-bo5   # fails
bo5 is switched off for certain
bo6 has taken over in 4 s. It is ALONE now: build a new twin
the desks are closed: 29 receipts
0 confirmed sale(s) are lost
longest time without the server: 4 seconds
failed
```

The cable is back, and the old one **stays** dead. Without the fence, two servers would now both say "I am the first". Half of the shops would sell on one, half on the other, both would hand out receipt number 100,731, and **nobody could ever put that together again**. It has a name: *split brain*. A server that is down for an hour is an annoyance. Two that both believe that they are right are a catastrophe.

**That is why `takeover` rather refuses than takes over without a fence.** And that is why it is started by a human being. Automatic takeover exists (Patroni, Pacemaker), it always needs **three** machines, so that two can agree that the third one is gone.

**Compare with yours.** Did you think of the fence before you thought of the takeover? Does your `status` say when there is no twin any more?

## Hand in

```console
$ pkill -f 'pg_receivewal .*kfl_vault'; for m in bo5 bo6; do sudo ./fresh.sh end $m; done; sudo rm -f /var/lib/machines/dead-*.number; rm -rf vault receipts.txt address pair STOP
bo5 is gone
bo6 is gone
$ printf '%s\n' 'secrets/' 'vault/' 'receipts.txt' > .gitignore; printf '%s\n' '# If the server is gone' '' '- `PLAN.md`: on paper, in the safe' '- `recover.sh`: machine, code, data, examination, switching over, with a stopwatch' '- `listen.sh`: base backup and WAL into the vault, all the time' '- `past.sh`: the database as it was at any second' '- `twin.sh`: a second server that takes over in seconds' '- `desks.sh`: sells all the time and counts what was lost' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; git add -A && git commit -qm "Recovery: measured, practised, with a fence" && git ls-files
.gitignore
PLAN.md
README.md
desks.sh
fresh.sh
listen.sh
past.sh
recover.sh
repo/setup.sh
twin.sh
```

Add `MEASURED.md`: a table with your three deaths (dump, continuous, twin), RPO and RTO of each one, **from your own runs**, and the answer to the chairwoman in three sentences. This is piece 26 of your portfolio.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| `requested WAL segment has already been removed` | without a slot, or the slot was over its limit | new base backup |
| the disk of the server fills up with WAL | a slot to which nobody listens any more | `pg_drop_replication_slot`, and a limit |
| the restored server gives out receipt numbers twice | the counter was not set | `setval`, or base backup instead of a dump |
| `recovery ended before configured recovery target was reached` | the time lies after the last WAL | `end`, or an earlier time. Look at the time zone! |
| the new server is good, nobody uses it | the name still points to the old one | DNS with a short lifetime (TTL 300) **before** the disaster |
| everything is there except the certificate, the firewall, the timers | the build is not complete | an exercise. That is what it is for |

## Go deeper

**The cloud.** There "a new machine" takes 60 seconds, and that is the greatest gain. Snapshots, copies in another region and ready-made standby databases can be had with a click. Your sheet of paper is needed all the same: who decides, in which order, where is the second key to the account?

**Exercises in large companies.** Google calls it DiRT, Netflix lets a program switch off servers at random during working hours. The idea is that of this lesson: if it hurts, do it more often, until it does not hurt any more.

**pgBackRest and Barman.** Both are ready-made tools for part B and part D, with encryption, several servers, and checks. After this lesson you will understand their manuals. For real servers take one of them, and not our scripts.

## Check yourself

1. The backup runs each night at two. What is the RPO at five in the afternoon?
2. Why does `desks.sh` write down only confirmed receipts?
3. Which two parts do you need to go back to any second?
4. Musa has destroyed 100,000 rows ten minutes ago. Why do you not simply bring back the server to the state of eleven minutes ago?
5. What is a slot good for, and what makes it dangerous?
6. What does the longest part of a real RTO consist of?
7. What is a split brain, and how do you prevent it?
8. Why must somebody else than you carry out the exercise?

**Answers.** 1: 15 hours (concept). 2: only what was promised can be broken (watch). 3: base backup and all of the WAL since then (B1). 4: the sales of the last ten minutes would be lost (C1). 5: no page is thrown away before the vault has it; if nobody listens, the disk fills up (B2). 6: noticing, deciding, looking for things (concept). 7: two servers believe that they are the first; fence before takeover (project 3). 8: you know everything that is missing in the plan (project 2).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** `recover.sh --rehearsal` does everything, but does not switch over, and throws the new machine away at the end. As a job each Sunday. *Hint: that is a restore test that nobody can beat.*
- **Medium.** Find out by yourself, without knowing the time, when Musa's mistake happened. *Hint: `past.sh` in a loop, and halve the interval each time. How many rounds do you need for one hour, to the second?*
- **Hard.** Put a third machine beside the other two, which decides: only if **it** cannot reach the first one either is a takeover allowed. Test the three cases: first one dead; cable between first and twin gone; cable of the referee gone. *Hint: in one of the three cases nothing may happen.*

## Quick reference

| I want | Way |
|---|---|
| photograph of a running database | `pg_basebackup -h HOST -U vault -D base -X none -c fast` |
| listen in | `pg_receivewal -h HOST -U vault -D wal --slot NAME --synchronous` |
| go back to a time | `restore_command`, `recovery_target_time`, file `recovery.signal` |
| is it still reading? | `SELECT pg_is_in_recovery();` |
| who is listening, how far behind? | `SELECT * FROM pg_stat_replication;` |
| forgotten bookmarks | `SELECT slot_name, active, wal_status FROM pg_replication_slots;` |
| make the twin the first one | `SELECT pg_promote();` **after** the fence |

## Workplace note

Ask your boss for one hour in the quarter, with a date in the calendar: "On the 31st of March at ten we will pretend that the server is gone." Take a stopwatch with you, and somebody who takes notes. The first time it will be embarrassing: the password will be wrong, a page of the plan will be missing, somebody will ask "which cupboard?". **Be glad about every single one of these embarrassments.** Each one that happens on a Wednesday morning with coffee will not happen on a Sunday night in the rain.

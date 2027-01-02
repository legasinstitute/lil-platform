---
id: m3-storage-project
lang: en
title: "Project: a storage plan for a KFL server"
minutes: 540
outcomes:
  - "Turn wishes into a storage plan with numbers and reasons."
  - "Build the plan from a table, with one command that may run again and again."
  - "Prove that a full log no longer stops the shops."
  - "Watch the growth, and say today when a disk will be full."
  - "Plan and build the storage of a second, different server alone."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** One room for everything is one room too few

You remember the day on which a log of nine gigabytes stopped all shops. A log! Nobody needed it, and it took the room away from the sales, because everything lies on one single filesystem.

I want a plan for the disks of our new server. Not "we take a large disk". A plan: what has its own room, how large, why, what happens when it is full, and when do we have to buy the next disk? Two pages, and I will ask you about every number.

Then build it, and show me: you fill the logs to the brim, and the shops do not notice.

## Before you begin

You need the two lessons before this one. The project takes about nine hours, in seven parts. You use practice disks again.

```console
$ mkdir -p ~/lil/linux/w05/plan && cd ~/lil/linux/w05/plan
$ sudo apt-get update > /dev/null; sudo apt-get install -y lvm2 rsync > /dev/null 2>&1
$ truncate -s 1500M big1.img big2.img
$ G1=$(sudo losetup -f --show big1.img); G2=$(sudo losetup -f --show big2.img); echo "$G1 $G2"
/dev/loop0 /dev/loop1
```

The real server has 2 disks of 500 GB. We build it at a scale of about 1 : 330. **One megabyte in our model is about a third of a gigabyte in reality.** The plan stays the same.

## Concept

### 1. Ship's doors

A ship has walls with doors inside. If it gets a hole, one room fills with water, and the ship swims on. A server on one filesystem is a ship without such walls. One full log, and everything sinks.

### 2. What deserves a room of its own?

Ask three questions about each kind of data:

| Question | If yes |
|---|---|
| Can it grow without anybody noticing? (logs, uploads, temporary files) | own room, so that it cannot harm others |
| Must it survive when the system is made new? (data) | own room, so that the system can be thrown away |
| Does it need other rules? (nothing may be started, only reading, very many small files) | own room, because the rules belong to the mount |

If all three answers are no, leave it together. **Too many rooms are a fault, too**: then every room has a little space, and none has enough.

### 3. How large?

Nobody knows the future. But you can calculate instead of guessing:

> size = what is there today + growth per month × months + a reserve

and leave a part of the group free. A volume that is too small is made larger in ten seconds. One that is too large holds space that another one needs.

### 4. What if it is full all the same?

For each room, the plan must say who suffers. "The logs are full: no new logs, the shops go on" is a good sentence. "The data are full: the shops stand still" is a bad one, so there must be an alarm **long before**.

## Watch it done

Sorie shows you his numbers for a real server. He measured them for four weeks.

| Data | Today | Per month | Own room? | Why |
|---|---|---|---|---|
| system (`/`) | 6 GB | 0 | yes | it can be made again from the folder in Git |
| logs (`/var/log`) | 9 GB | 3 GB, sometimes 9 in a day | yes | grows without being asked |
| sales (`/srv/sales`) | 40 GB | 5 GB | yes | the most important thing we have |
| receipts (`/srv/receipts`) | 90 GB | 12 GB, 200,000 small files | yes | needs many cards |
| uploads of the shops (`/srv/upload`) | 2 GB | comes and goes | yes | from strangers: nothing may be started there |
| backups (`/srv/backup`) | 60 GB | 4 GB | yes | **on the other disk** |

"Now I calculate for twelve months. Sales: 40 + 12 × 5 = 100, and a fifth as a reserve: 120 GB. Receipts: 90 + 144 = 234, and a fifth: 280 GB. I give out about 600 GB of 1,000 and keep the rest. In a year I will know better, and then I pull the curtains.

And here," he says, and puts his finger on the last line, "most people make their mistake. A backup on the **same** disk is only a copy. So I tell LVM on which disk it shall lie."

## Lab

## Part 1. The plan, as a table

The plan is one file, for people and for the machine:

Save this as `layout.conf`:

```text
# The storage plan of a KFL shop server (model 1 : 330)
# volume    size   folder          disk   inode  options                          why, and what happens when it is full
log         120M   /var/log        1      16384  nodev,nosuid,noexec              grows without being asked. Full: no new logs, the shops go on
sales       360M   /srv/sales      1      16384  nodev,nosuid,noexec              the most important data. Full: the shops stand still, so alarm at 70 %
receipts    840M   /srv/receipts   1      4096   nodev,nosuid,noexec,noatime      200,000 small pictures a month. Full: no new receipts, selling goes on
upload      100M   /srv/upload     1      16384  nodev,nosuid,noexec              files from outside. Full: the shops must wait with sending
backup      500M   /srv/backup     2      16384  nodev,nosuid,noexec,noatime      on the OTHER disk. Full: no new backup, alarm at 80 %
```

| Option | Protects against |
|---|---|
| `noexec` | somebody uploads a program and starts it |
| `nosuid` | a file that gives root rights to whoever starts it |
| `nodev` | a file that is in truth a door to a device |

`inode 4096`: one card for every 4 KB, four times as many as usual, for the many small pictures.

**Look:** do the numbers fit?

```console
$ awk '!/^#/ && NF {gsub("M","",$2); s[$4] += $2} END {for (d in s) print "disk " d ": " s[d] " MB given out of 1496"}' layout.conf
disk 2: 500 MB given out of 1496
disk 1: 1420 MB given out of 1496
```

Disk 1 is nearly full in our model, disk 2 has much room. So the free space of the group is on disk 2, and any volume can grow into it. (The backup must then stay away from it. You will see this conflict again in part 6.)

## Part 2. The builder

Save this as `layout.sh`:

```bash
#!/usr/bin/env bash
# file: layout.sh
# Builds the storage plan of layout.conf. May run as often as you like. Makes volumes larger if the plan says so,
# NEVER smaller, and never touches a volume that has data in it.
# Usage: sudo bash layout.sh DISK1 DISK2           sudo CHECK=yes bash layout.sh DISK1 DISK2   only look
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
[ $# = 2 ] || { sed -n '3,5s/^# //p' "$0" >&2; exit 2; }
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
CHECK=${CHECK:-no} vg=kfl n=0
disks=("" "$1" "$2")
ok()  { echo "ok        $*"; }
do_it() { n=$((n + 1)); echo "$1"; shift; if [ "$CHECK" != yes ]; then "$@"; fi; }
quiet() { "$@" > /dev/null; }
stop() { echo "STOP      $*" >&2; exit 1; }

# 1. The halls
for d in "$1" "$2"; do
  if [ "$(pvs --noheadings -o vg_name "$d" 2> /dev/null | tr -d ' ')" = $vg ]; then ok "disk $d belongs to $vg"; continue; fi
  if blkid -p "$d" > /dev/null 2>&1; then stop "there is something on $d. Look at it yourself: lsblk -f $d"; fi
  if vgs $vg > /dev/null 2>&1; then do_it "disk $d comes to $vg" quiet vgextend $vg "$d"
  else do_it "group $vg on $d" quiet vgcreate $vg "$d"; fi
done

# 2. Volume by volume
while read -r name size folder disk inode opts _; do
  case $name in ''|\#*) continue ;; esac
  dev=/dev/$vg/$name
  if ! lvs $vg/"$name" > /dev/null 2>&1; then
    do_it "volume $name, $size, on disk $disk" quiet lvcreate --yes -n "$name" -L "$size" $vg "${disks[$disk]}"
    do_it "  filesystem on $name" mkfs.ext4 -q -L "$name" -i "$inode" "$dev"
  else
    have=$(lvs --noheadings --units m --nosuffix -o lv_size $vg/"$name" | awk '{print int($1)}') want=${size%M}
    if [ "$have" -lt "$want" ]; then do_it "volume $name grows from $have to $want MB" quiet lvextend -r -L "$size" $vg/"$name"
    elif [ "$have" -gt "$want" ]; then ok "volume $name has $have MB, more than planned. I never make anything smaller"
    else ok "volume $name"; fi
  fi

  entry="/dev/$vg/$name $folder ext4 defaults,nofail,$opts 0 2"
  if grep -qxF "$entry" /etc/fstab; then ok "fstab $folder"
  else
    add() { mkdir -p "$folder"; cp -p /etc/fstab /etc/fstab.kfl-before; awk -v f="$folder" '/^#/ || $2 != f' /etc/fstab.kfl-before > /etc/fstab; echo "$entry" >> /etc/fstab
            findmnt --verify > /dev/null 2>&1 || { mv /etc/fstab.kfl-before /etc/fstab; stop "bad line: $entry"; }; systemctl daemon-reload; }
    do_it "fstab $folder" add
  fi

  if [ "$(findmnt -n -o SOURCE "$folder" 2> /dev/null)" = "/dev/mapper/$vg-$name" ]; then ok "mounted $folder"; continue; fi
  if [ -d "$folder" ] && [ -n "$(ls -A "$folder")" ]; then
    move_in() {                       # there are files already, for example in /var/log: take them along
      local t; t=$(mktemp -d); mount "$dev" "$t"
      rsync -aHAX "$folder/" "$t/"
      if [ "$folder" = /var/log ]; then systemctl stop rsyslog.service syslog.socket 2> /dev/null || true; journalctl --relinquish-var > /dev/null 2>&1 || true; rsync -aHAX --delete --exclude=/lost+found "$folder/" "$t/"; fi
      chown --reference="$folder" "$t"; chmod --reference="$folder" "$t"
      umount "$t"; rmdir "$t"; mount "$folder"
      if [ "$folder" = /var/log ]; then journalctl --flush; systemctl start rsyslog.service 2> /dev/null || true; fi
    }
    do_it "moved the files of $folder in and mounted" move_in
  else
    open_door() { install -d "$folder"; mount "$folder"; }
    do_it "mounted $folder" open_door
  fi
done < layout.conf

# 3. The promise that matters most: the backup is on another disk than the data
if [ "$CHECK" != yes ] || lvs $vg/backup > /dev/null 2>&1; then
  if lvs --noheadings -o devices $vg/sales $vg/receipts | grep -qF "${disks[2]}("; then echo "WARNING   a part of the data now lies on the disk of the backup"; fi
  if ! lvs --noheadings -o devices $vg/backup | grep -qF "${disks[2]}("; then echo "WARNING   the backup is not on its own disk"; fi
fi
echo "----"; if [ "$CHECK" = yes ]; then echo "$n steps would be done"; else echo "$n steps done"; fi
```

**Read the part `move_in`.** `/var/log` is not empty, and services are writing into it at this moment. So: copy while they work, stop the writers, copy the rest, open the new door, start the writers. It is the same trick as in the last lesson.

```console
$ shellcheck -e SC2329,SC2317 layout.sh && echo "no complaints"
no complaints
$ sudo CHECK=yes bash layout.sh "$G1" "$G2" 2>/dev/null
group kfl on /dev/loop0
group kfl on /dev/loop1
volume log, 120M, on disk 1
  filesystem on log
fstab /var/log
moved the files of /var/log in and mounted
volume sales, 360M, on disk 1
  filesystem on sales
fstab /srv/sales
mounted /srv/sales
volume receipts, 840M, on disk 1
  filesystem on receipts
fstab /srv/receipts
mounted /srv/receipts
volume upload, 100M, on disk 1
  filesystem on upload
fstab /srv/upload
mounted /srv/upload
volume backup, 500M, on disk 2
  filesystem on backup
fstab /srv/backup
mounted /srv/backup
----
22 steps would be done
```

And now for real, and then the second run:

```console
$ sudo bash layout.sh "$G1" "$G2"
group kfl on /dev/loop0
disk /dev/loop1 comes to kfl
volume log, 120M, on disk 1
  filesystem on log
fstab /var/log
moved the files of /var/log in and mounted
volume sales, 360M, on disk 1
  filesystem on sales
fstab /srv/sales
mounted /srv/sales
volume receipts, 840M, on disk 1
  filesystem on receipts
fstab /srv/receipts
mounted /srv/receipts
volume upload, 100M, on disk 1
  filesystem on upload
fstab /srv/upload
mounted /srv/upload
volume backup, 500M, on disk 2
  filesystem on backup
fstab /srv/backup
mounted /srv/backup
----
22 steps done
$ sudo bash layout.sh "$G1" "$G2" | tail -4
ok        fstab /srv/backup
ok        mounted /srv/backup
----
0 steps done
$ df -h /var/log /srv/sales /srv/receipts /srv/upload /srv/backup | cat
Filesystem                Size  Used Avail Use% Mounted on
/dev/mapper/kfl-log       115M   17M   90M  16% /var/log
/dev/mapper/kfl-sales     338M   24K  313M   1% /srv/sales
/dev/mapper/kfl-receipts  770M   24K  712M   1% /srv/receipts
/dev/mapper/kfl-upload     95M   24K   88M   1% /srv/upload
/dev/mapper/kfl-backup    476M   24K  441M   1% /srv/backup
$ df -i /srv/receipts /srv/sales | cat
Filesystem               Inodes IUsed  IFree IUse% Mounted on
/dev/mapper/kfl-receipts 215040    11 215029    1% /srv/receipts
/dev/mapper/kfl-sales     23040    11  23029    1% /srv/sales
$ sudo lvs -o lv_name,lv_size,devices kfl; sudo vgs kfl
  LV       LSize   Devices
  backup   500.00m /dev/loop1(0)
  log      120.00m /dev/loop0(0)
  receipts 840.00m /dev/loop0(120)
  sales    360.00m /dev/loop0(30)
  upload   100.00m /dev/loop0(330)
  VG  #PV #LV #SN Attr   VSize VFree
  kfl   2   5   0 wz--n- 2.92g <1.05g
```

Do the logs still work after their move? Ask them:

```console
$ logger -t plan "logs live in their own room now"; sleep 1; sudo grep "own room" /var/log/syslog | cut -d' ' -f3-; ls /var/log | head -5
plan: logs live in their own room now
README
alternatives.log
apt
auth.log
bootstrap.log
```

## Part 3. The examination: fill the logs

A service that writes sales, every tenth of a second. Beside it a program that goes mad:

```console
$ sudo install -d -o "$USER" /srv/sales/shop /var/log/mad
$ (while sleep 0.1; do echo "$(date +%T) sold 1 rice" >> /srv/sales/shop/today.txt || echo STUMBLED; done) & W=$!
[1] 1630
$ head -c 1G /dev/zero > /var/log/mad/debug.log   # fails
head: error writing 'standard output': No space left on device
$ df -h /var/log /srv/sales / | cat
Filesystem             Size  Used Avail Use% Mounted on
/dev/mapper/kfl-log    115M  106M     0 100% /var/log
/dev/mapper/kfl-sales  338M   32K  313M   1% /srv/sales
/dev/vda                12G  1.2G   10G  11% /
$ sleep 1; kill $W; wait $W 2>/dev/null; echo "$(wc -l < /srv/sales/shop/today.txt) sales, last one $(tail -1 /srv/sales/shop/today.txt)"
14 sales, last one 18:41:35 sold 1 rice
```

`/var/log` is at 100 percent, and the shops never noticed. That is the sentence that you wrote in the plan, now with proof. Clean up, and look whether the logs recover:

```console
$ rm /var/log/mad/debug.log; logger -t plan "writing again"; sleep 1; sudo grep -c "writing again" /var/log/syslog
1
```

**The other promises of the plan:**

```console
$ printf '#!/bin/sh\necho "I am a virus"\n' | sudo tee /srv/upload/invoice.sh > /dev/null; sudo chmod 755 /srv/upload/invoice.sh; /srv/upload/invoice.sh   # fails
-bash: /srv/upload/invoice.sh: Permission denied
$ sh /srv/upload/invoice.sh
I am a virus
```

Look at the second line! `noexec` forbids to **start** the file. It does not forbid somebody to give it to a shell as a text. So it is a lock against carelessness and against simple attacks, and not a wall. Write such things into the plan honestly.

## Part 4. The restart

```console
$ printf '%s\n' '[Unit]' 'Description=Put in the practice disks of the plan' 'DefaultDependencies=no' 'After=systemd-remount-fs.service systemd-udevd.service systemd-tmpfiles-setup-dev.service modprobe@loop.service' 'Wants=modprobe@loop.service' 'Before=local-fs-pre.target' 'Wants=local-fs-pre.target' '[Service]' 'Type=oneshot' 'RemainAfterExit=yes' "ExecStart=/bin/sh -c 'for f in $HOME/lil/linux/w05/plan/big*.img; do /usr/sbin/losetup --find \"\$\$f\"; done; /usr/sbin/vgchange -ay kfl'" '[Install]' 'WantedBy=local-fs.target' | sudo tee /etc/systemd/system/practice-plan.service > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl enable -q practice-plan
$ sudo reboot
$ cd ~/lil/linux/w05/plan; systemctl is-system-running --wait; findmnt -rn -o TARGET,SOURCE | grep kfl; wc -l < /srv/sales/shop/today.txt; systemctl --failed --no-legend
running
/var/log /dev/mapper/kfl-log
/srv/backup /dev/mapper/kfl-backup
/srv/receipts /dev/mapper/kfl-receipts
/srv/sales /dev/mapper/kfl-sales
/srv/upload /dev/mapper/kfl-upload
14
```

(The small service only puts in our practice disks. Real disks do not need it.)

## Part 5. Look into the future

An alarm at 90 percent comes too late if it takes three weeks to get a new disk. So the machine writes down every day how full it is, and calculates.

Save this as `kfl-growth`:

```bash
#!/usr/bin/env bash
# file: kfl-growth
# kfl-growth note      writes down how full each filesystem is (once a day, by a timer)
# kfl-growth report    says how fast each one grows, and when it will be full
# Exit status of report: 0 all well, 1 something is full within WARN days (60)
set -euo pipefail
export LC_ALL=C
book=${BOOK:-/var/lib/kfl-growth/book.txt} warn=${WARN:-60}
case ${1:-} in
  note)
    mkdir -p "$(dirname "$book")"
    findmnt -rn -t ext4,xfs -o TARGET | sort -u | while read -r where; do
      echo "$(date +%s) $where $(df -B1 --output=used,avail "$where" | tail -1)"
    done >> "$book" ;;
  report)
    [ -s "$book" ] || { echo "nothing written down yet" >&2; exit 2; }
    # The line through all points with the smallest error (least squares), not only the first and the last point:
    # one strange day must not spoil the forecast.
    awk -v warn="$warn" '
      { d = $1 / 86400; w = $2; if (!(w in n)) { order[++k] = w; first[w] = d }
        x = d - first[w]; n[w]++; sx[w] += x; sy[w] += $3; sxx[w] += x * x; sxy[w] += x * $3; used[w] = $3; avail[w] = $4; span[w] = x }
      END {
        printf "%-16s %8s %8s %12s   %s\n", "where", "used", "free", "per day", "full"
        for (i = 1; i <= k; i++) { w = order[i]; div = n[w] * sxx[w] - sx[w] * sx[w]
          mb = 1048576; line = sprintf("%-16s %6d M %6d M", w, used[w] / mb, avail[w] / mb)
          if (span[w] < 2 || div == 0) { print line "            ?   too few days written down"; continue }
          a = (n[w] * sxy[w] - sx[w] * sy[w]) / div
          if (a < 1024) { printf "%s %10.1f M   does not grow\n", line, a / mb; continue }
          days = avail[w] / a; when = strftime("%d %b %Y", systime() + days * 86400)
          printf "%s %10.1f M   in %d days (%s)%s\n", line, a / mb, days, when, days < warn ? "   ORDER A DISK" : ""
          if (days < warn) bad = 1 }
        exit bad }' "$book" ;;
  *) sed -n '3,5s/^# //p' "$0" >&2; exit 2 ;;
esac
```

A forecast needs days, and we have no time. So we write a book with thirty invented days, **only to test the tool**. Sales grow evenly by 6 MB a day, the logs jump up and down, receipts grow by 20 MB:

```console
$ cd ~/lil/linux/w05/plan; sudo apt-get install -y gawk > /dev/null 2>&1; shellcheck kfl-growth && echo "no complaints"
no complaints
$ now=$(date +%s); for d in $(seq 30 -1 0); do t=$((now - d * 86400)); i=$((30 - d)); echo "$t /srv/sales $(( (60 + 6 * i) * 1048576 )) $(( (280 - 6 * i) * 1048576 ))"; echo "$t /var/log $(( (40 + i % 7 * 5) * 1048576 )) $(( (70 - i % 7 * 5) * 1048576 ))"; echo "$t /srv/receipts $(( (100 + 20 * i) * 1048576 )) $(( (3000 - 20 * i) * 1048576 ))"; done > test-book.txt
$ BOOK=test-book.txt bash kfl-growth report   # fails
where                used     free      per day   full
/srv/sales          240 M    100 M        6.0 M   in 16 days (17 Jan 2027)   ORDER A DISK
/var/log             50 M     60 M        0.1 M   in 992 days (18 Sep 2029)
/srv/receipts       700 M   2400 M       20.0 M   in 120 days (30 Apr 2027)
```

**Check the tool by hand,** as you would check a new colleague. Sales: free are 280 − 180 = 100 MB, with 6 MB a day that is 16 days. Does it say that? Good. The logs jump, but in the long run they hardly grow.

Now for real, with a timer:

```console
$ sudo install -m 755 kfl-growth /usr/local/bin/; sudo kfl-growth note; sudo kfl-growth report
where                used     free      per day   full
/                  1169 M  10190 M            ?   too few days written down
/srv/backup           0 M    440 M            ?   too few days written down
/srv/receipts         0 M    711 M            ?   too few days written down
/srv/sales            0 M    312 M            ?   too few days written down
/srv/upload           0 M     87 M            ?   too few days written down
/var/log              7 M     97 M            ?   too few days written down
$ printf '%s\n' '[Unit]' 'Description=Write down how full the disks are' '[Service]' 'Type=oneshot' 'ExecStart=/usr/local/bin/kfl-growth note' | sudo tee /etc/systemd/system/kfl-growth.service > /dev/null
$ printf '%s\n' '[Unit]' 'Description=Write down every day how full the disks are' '[Timer]' 'OnCalendar=*-*-* 06:00:00' 'Persistent=true' '[Install]' 'WantedBy=timers.target' | sudo tee /etc/systemd/system/kfl-growth.timer > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl enable -q --now kfl-growth.timer; systemctl list-timers kfl-growth --no-pager --no-legend | cut -c1-60
Fri 2027-01-01 06:00:00 UTC 11h - - kfl-growth.timer kfl-gro
```

"Too few days written down" is an honest answer. A tool that invents a number out of one point is worse than none.

## Part 6. The plan meets reality

After three months the shops send twice as many sales. The plan is changed **in the file**, and the builder does the rest:

```console
$ sed -i 's/^sales       360M/sales       700M/' layout.conf
$ sudo CHECK=yes bash layout.sh "$(sudo losetup -j big1.img -O NAME -n)" "$(sudo losetup -j big2.img -O NAME -n)" | grep -v '^ok'
volume sales grows from 360 to 700 MB
----
1 steps would be done
$ sudo bash layout.sh "$(sudo losetup -j big1.img -O NAME -n)" "$(sudo losetup -j big2.img -O NAME -n)" | grep -v '^ok'
volume sales grows from 360 to 700 MB
resize2fs 1.47.0 (5-Feb-2023)
WARNING   a part of the data now lies on the disk of the backup
----
1 steps done
$ df -h /srv/sales | cat; sudo lvs -o lv_name,lv_size,devices kfl/sales kfl/backup
Filesystem             Size  Used Avail Use% Mounted on
/dev/mapper/kfl-sales  672M   32K  635M   1% /srv/sales
  LV     LSize   Devices
  backup 500.00m /dev/loop1(0)
  sales  700.00m /dev/loop0(30)
  sales  700.00m /dev/loop0(355)
  sales  700.00m /dev/loop1(125)
```

There is the conflict from part 1: `WARNING`. On disk 1 there was no more room, so LVM took tiles from disk 2, where the backup lies. **Nothing is broken, and still the plan is broken:** if disk 2 dies, a part of the sales **and** the backup die together.

What do you do? Three honest ways, and you decide with reasons:

| Way | Costs | Good if |
|---|---|---|
| a third disk for the data | money, three weeks | the growth goes on |
| move old receipts to another place | an hour each month | they are rarely read |
| carry the backup to another **machine** | the chapter about backups | always. That is needed anyway |

For the model we take the first:

```console
$ truncate -s 1500M big3.img; G3=$(sudo losetup -f --show big3.img); sudo pvcreate -q "$G3"; sudo vgextend -q kfl "$G3"
  Physical volume "/dev/loop2" successfully created.
  Volume group "kfl" successfully extended
$ G2=$(sudo losetup -j big2.img -O NAME -n); sudo pvmove -n sales "$G2" "$G3" 2>&1 | tail -1
  /dev/loop1: Moved: 100.00%
$ sudo lvs -o lv_name,lv_size,devices kfl/sales kfl/backup
  LV     LSize   Devices
  backup 500.00m /dev/loop1(0)
  sales  700.00m /dev/loop0(30)
  sales  700.00m /dev/loop0(355)
  sales  700.00m /dev/loop2(0)
```

`pvmove -n sales` moves only the tiles of **one** volume, while the shops go on selling.

## Part 7. The two pages for Sorie

Save this as `STORAGE-PLAN.md`:

```text
# Storage plan of the KFL shop server

## The idea in three sentences
Everything that can grow by itself has its own room, so that it cannot stop the shops. The system can be made new from
Git, the data cannot, so they are apart. A quarter of the space stays free and goes to whoever needs it.

## Rooms (real server, 2 x 500 GB)
| Room | Today | In 12 months | We give | If it is full |
|---|---|---|---|---|
| /var/log | 9 GB | 9 to 45 GB | 40 GB | no new logs, the shops go on |
| /srv/sales | 40 GB | 100 GB | 120 GB | THE SHOPS STAND STILL. Alarm at 70 % |
| /srv/receipts | 90 GB | 234 GB | 280 GB | no new receipts, selling goes on |
| /srv/upload | 2 GB | 2 GB | 30 GB | shops must wait with sending |
| /srv/backup | 60 GB | 108 GB | 160 GB, on disk 2 | no new backup. Alarm at 80 % |

## Rules
- Changes only in layout.conf, then layout.sh. Never by hand.
- We never make a volume smaller. We move instead.
- Data and backup never share a disk. layout.sh warns.

## When do we buy?
Every Monday: kfl-growth report. If something is full within 60 days, the order goes out the same day (delivery: 3 weeks).

## What this plan does not do
A dead disk 1 still stops the shops until the backup is back (about 4 hours). A mirror would cost 1 more disk: about the
price of 2 hours without sales. I recommend it.
```

The last part is the most important one. **A plan that hides its weak points is not a plan but an advertisement.** Sorie asks about every number. Have the answer ready: where does it come from, measured or estimated?

## Part 8. On your own: the photo studio

A studio in Lumley asks KFL for a server. You get only this letter:

> We are four photographers. Each of us brings 25 GB of photos every working day, each photo is about 30 MB. For two weeks we work on them, then they go to the archive, where nobody changes them any more. We need the archive for a year. Programs of the camera makers write temporary files, sometimes 50 GB in one hour. Twice our server stood still because of that. We have 3 disks of 8 TB. A week of work lost would be the end of us; losing one day would be bad, but we would live.

Deliver:

1. the calculation: how much, for how long, on how many disks? Does it fit at all?
2. `layout.conf` for a model, with reasons in the last column, and the build with your `layout.sh`
3. at least one volume that survives the death of a disk. Decide which, with a reason
4. an examination: the temporary files fill their room, and the work goes on
5. half a page about what your plan does **not** do

Plan three hours. A possible answer stands at the end.

## Hand in

```console
$ printf '%s\n' '*.img' > .gitignore
$ printf '%s\n' '# Storage plan of the KFL shop server' '' '- `STORAGE-PLAN.md`: the plan for people' '- `layout.conf`: the plan for the machine' '- `layout.sh`: builds it. First look: `sudo CHECK=yes bash layout.sh DISK1 DISK2`' '- `kfl-growth`: how fast does it grow, when is it full?' '' 'Tested: second run without steps, logs filled to the brim, restart, growth, exchange of tiles.' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add -A && git commit -qm "Storage plan: rooms, builder, examination, forecast" && git ls-files
.gitignore
README.md
STORAGE-PLAN.md
kfl-growth
layout.conf
layout.sh
test-book.txt
```

## Common mistakes

| You see | Why | Do |
|---|---|---|
| after moving `/var/log`, a service writes nothing | it still has the old file open | restart it. The builder does it for `rsyslog` and the journal |
| the old logs still use space on the main disk | they lie behind the door | `mount --bind / /mnt/below`, look, delete |
| every room is half empty, and one is full | too many rooms, too much given out at the start | keep a third free, let them grow |
| `noexec` on `/srv/app`, and the program does not start | the option belongs to data, not to programs | take it out for this room |
| `noexec` on `/var/lib` or `/tmp`, and updates fail | some packages start scripts there | not without a test |
| the backup dies with the data | same disk, also through growing | look at `lvs -o +devices` after every change |
| the forecast says "in 3 days" after one strange day | too few points | look at the book, wait for more days |

## Go deeper

**Clean up behind the door.** When `/var/log` moved, the old files stayed on the main disk, hidden behind the new door. The builder does not delete them, because a tool that deletes needs a person beside it. You know the way:

```console
$ sudo mkdir -p /mnt/below; sudo mount --bind / /mnt/below; sudo du -sh /mnt/below/var/log
17M     /mnt/below/var/log
$ sudo find /mnt/below/var/log -mindepth 1 -delete; sudo umount /mnt/below; ls /var/log | wc -l
20
```

**Quotas instead of rooms.** If ten people share one room and nobody may take everything, ext4 and xfs can count for each person (`quota`, for xfs `xfs_quota`). It is finer than a room for each, and more work to look after.

**What do the big ones do?** In large companies the data often lies on a machine of its own, a storage server, and comes over the network (NFS, iSCSI, Ceph). In the cloud you rent disks and enlarge them by a click. The questions stay the same: what grows, who suffers, what dies together?

**Why not one large filesystem and good alarms?** Many teams do that, and for a small server it is a fair choice: fewer things to look after. It moves the protection from the machine to a person. Decide it on purpose, and write it down.

## Check yourself

1. Which three questions decide whether something gets its own room?
2. How do you calculate a size?
3. Why does `layout.sh` never make anything smaller?
4. What does `noexec` prevent, and what not?
5. After growing, `layout.sh` prints `WARNING`. What has happened, and why is it bad although everything works?
6. Why does `kfl-growth` use all days and not only the first and the last?
7. Why is the alarm for sales at 70 percent and not at 95?
8. Where do the old files go when `/var/log` moves?

**Answers.** 1: does it grow unnoticed, must it survive, does it need other rules (concept 2). 2: today, plus growth times months, plus a reserve (concept 3). 3: it is dangerous and needs a person and a backup (last lesson, B4). 4: starting a file directly; not `sh FILE` (part 3). 5: data and backup share a disk; both die together (part 6). 6: one strange day would spoil the result (part 5). 7: ordering and putting in a disk takes weeks (part 5, plan). 8: they stay on the main disk behind the new door ("Go deeper").

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** Let `kfl-growth report` write into the journal every Monday, with the level `err` if a disk must be ordered. *Hint: `logger -p`, and a second timer.*
- **Medium.** A column `mirror` in `layout.conf`: `yes` builds the volume as `raid1`. *Hint: `lvcreate --type raid1 -m 1`. What happens to the column `disk`?*
- **Hard.** An examination for the dead disk: take disk 1 away (`losetup -d` after `vgchange -an`) and bring the sales back from the backup, with a watch. How long does the shop stand still? *Hint: `vgreduce --removemissing --force`, then `layout.sh` with a new disk.*

## Solution of part 8

**The calculation.** 4 people × 25 GB = 100 GB a working day.

| Data | Calculation | Need |
|---|---|---|
| work, two weeks | 10 days × 100 GB, plus versions in between: × 1.5 | 1.5 TB |
| archive, one year | 250 days × 100 GB | **25 TB** |
| temporary | 50 GB an hour, for a day of 8 hours | 0.4 TB |
| there is | 3 × 8 TB | 24 TB, with protection far less |

**It does not fit.** That is the most important sentence of the answer, and it must stand at the top. Three ways: keep only the chosen photos (perhaps one in five: 5 TB), buy more disks, or carry the archive to a cheaper place. We agree with the studio on "one in five", and then it fits: 5 TB of archive, with a copy on another disk.

**The decision.** The **work** gets a mirror: two weeks of work are "the end of us", and it changes every minute, so a nightly copy is not enough. The archive does not change any more; for it a copy each night on the third disk is enough. Temporary files get no protection at all.

```console
$ mkdir -p ~/lil/linux/w05/studio && cd ~/lil/linux/w05/studio
$ truncate -s 800M s1.img s2.img s3.img; S1=$(sudo losetup -f --show s1.img); S2=$(sudo losetup -f --show s2.img); S3=$(sudo losetup -f --show s3.img)
$ sudo vgcreate -q studio "$S1" "$S2" "$S3"
  Physical volume "/dev/loop3" successfully created.
  Physical volume "/dev/loop4" successfully created.
  Physical volume "/dev/loop5" successfully created.
  Volume group "studio" successfully created
$ sudo lvcreate -q --type raid1 -m 1 -n work -L 150M studio "$S1" "$S2"; sudo lvcreate -q -n archive -L 500M studio "$S1"; sudo lvcreate -q -n archivecopy -L 500M studio "$S3"; sudo lvcreate -q -n scratch -L 60M studio "$S2"
  Rounding up size to full physical extent 152.00 MiB
  Logical volume "work" created.
  Logical volume "archive" created.
  Logical volume "archivecopy" created.
  Logical volume "scratch" created.
$ for v in work archive archivecopy scratch; do sudo mkfs.ext4 -q -i 1048576 -L $v /dev/studio/$v; sudo mkdir -p /studio/$v; sudo mount -o nodev,nosuid /dev/studio/$v /studio/$v; sudo chown "$USER": /studio/$v; done
$ sleep 8; sudo lvs -o lv_name,lv_size,copy_percent,devices studio
  LV          LSize   Cpy%Sync Devices
  archive     500.00m          /dev/loop3(39)
  archivecopy 500.00m          /dev/loop5(0)
  scratch      60.00m          /dev/loop4(39)
  work        152.00m 100.00   work_rimage_0(0),work_rimage_1(0)
```

Photos are large, so one card for each megabyte is enough (`-i 1048576`). That saves space. Now the examinations. First the temporary files:

```console
$ (while sleep 0.2; do n=$((n + 1)); head -c 100K /dev/urandom > /studio/work/photo-$n.jpg || echo STUMBLED; done) & W=$!
[1] 1121
$ sleep 3; head -c 200M /dev/zero > /studio/scratch/render.tmp   # fails
head: error writing 'standard output': No space left on device
$ df -h /studio/scratch /studio/work | cat; kill $W; wait $W 2>/dev/null; ls /studio/work | grep -c photo
Filesystem                  Size  Used Avail Use% Mounted on
/dev/mapper/studio-scratch   56M   52M     0 100% /studio/scratch
/dev/mapper/studio-work     136M  1.1M  125M   1% /studio/work
12
```

Then the hard one: disk 1 dies in the middle of the work.

```console
$ sha256sum /studio/work/photo-1.jpg | cut -c1-16
1b2f3b60edd1a205
$ sudo umount /studio/work /studio/archive /studio/archivecopy /studio/scratch; sudo vgchange -q -an studio; sudo losetup -d "$S1"
  0 logical volume(s) in volume group "studio" now active
$ sudo vgchange -ay --activationmode degraded studio 2>&1 | tail -1
  3 logical volume(s) in volume group "studio" now active
$ sudo mount /dev/studio/work /studio/work && sha256sum /studio/work/photo-1.jpg | cut -c1-16; ls /studio/work | grep -c photo
1b2f3b60edd1a205
12
```

The work is complete, although a disk is missing. (With real disks you would not even have to unmount: the mirror goes on by itself.) The archive on disk 1 is gone, and its copy is on disk 3, at most one day old. That is exactly what the letter asked for: one day is bad, a week would be the end.

**What this plan does not do:** a fire or a thief takes all three disks at once. So the archive must also leave the house, once a week, on a disk that somebody carries home, or over the network. The next chapters show how.

```console
$ sudo umount /studio/work; sudo vgchange -q -an studio 2>/dev/null; sudo losetup -d "$S2" "$S3"; rm s1.img s2.img s3.img; echo "cleaned up"
  0 logical volume(s) in volume group "studio" now active
cleaned up
```

**Compare with yours.** Did you say that it does not fit? Is the room for temporary files apart? Does the work survive a disk, proven and not only claimed? Are the weak points written down?

## Quick reference

| I want | Way |
|---|---|
| decide about a room | three questions: grows, must survive, other rules? |
| a size | today + growth × months + reserve, and a third of the group free |
| build or change the plan | `layout.conf`, then `CHECK=yes`, then `layout.sh` |
| which disk carries what? | `sudo lvs -o +devices` |
| a volume on a certain disk | `lvcreate ... GROUP DISK` |
| move the tiles of one volume | `pvmove -n VOLUME FROM TO` |
| when is it full? | `kfl-growth report` |
| protect a mount | `nodev,nosuid,noexec` |

## Workplace note

A storage plan is the first document in this course that is written for somebody who decides about money. That is a skill of its own. Bosses do not want to hear "LVM" and "inodes". They want three things: what can happen, what does it cost to prevent it, and what do **you** recommend? If you can say "this disk is full on the 14th of March, a new one costs so much, a day without sales costs so much more", you will get your disk. And you will be asked again.

---
id: m2-lvm
lang: en
title: "LVM: flexible storage management"
minutes: 420
outcomes:
  - "Explain physical volumes, volume groups and logical volumes, and read them on a machine."
  - "Make storage larger while people are working on it, also over several disks."
  - "Exchange a sick disk without stopping a service."
  - "Freeze a moment with a snapshot, for a clean backup or for a way back."
  - "Build a finished tool that enlarges a volume in time, with a limit and a record."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** Never again at night

On Sunday I spent the night in the office. The disk for the receipts was full. So: stop the service, put in a larger disk, format, copy 400 gigabytes, change `fstab`, start the service. Five hours, and the shops could not work until noon.

The strange thing: in the same machine there was a second disk with 700 gigabytes that nobody used. But it was **another** disk, and a filesystem ends where its partition ends.

There is a way in which this takes ten seconds, and nobody notices. I want you to know it so well that I can stay in bed.

## Before you begin

You need the lesson before this one: disks, filesystems, mounting, practice disks from files. Work in five sittings of about eighty minutes.

```console
$ mkdir -p ~/lil/linux/w05/lvm && cd ~/lil/linux/w05/lvm
$ sudo apt-get update > /dev/null; sudo apt-get install -y lvm2 > /dev/null 2>&1; sudo lvm version | head -1
  LVM version:     2.03.16(2) (2022-05-18)
```

We use new practice disks, so that the ones from the last lesson stay as they are. Three disks of 400 MB, and one that we need later:

```console
$ for n in 1 2 3 4; do truncate -s 400M pv$n.img; done
$ P1=$(sudo losetup -f --show pv1.img); P2=$(sudo losetup -f --show pv2.img); P3=$(sudo losetup -f --show pv3.img); P4=$(sudo losetup -f --show pv4.img)
$ echo "$P1 $P2 $P3 $P4"
/dev/loop0 /dev/loop1 /dev/loop2 /dev/loop3
```

**In a new terminal** the names `P1` to `P4` are empty. Then type `P1=$(sudo losetup -j pv1.img -O NAME -n)`, and so on.

## Concept

### 1. Walls or curtains

A partition is a room with **walls of stone**. If it is too small, you must move out, pull down the wall, build it again and move in. That was Sorie's Sunday.

With LVM, the **Logical Volume Manager**, you put all halls together to one large area, and divide it with **curtains**. A curtain is moved in seconds. And if everything is full, you rent another hall and open a passage.

### 2. Three words

| Word | Short | In the picture | Example |
|---|---|---|---|
| **physical volume** | PV | a hall | `/dev/sdb` |
| **volume group** | VG | the whole area, made of all halls | `kfl` |
| **logical volume** | LV | a part behind a curtain. On it comes the filesystem | `/dev/kfl/receipts` |

```text
 disk 1   disk 2   disk 3          the halls            PV
 └──────────┴────────┘
        area "kfl"                 one large pool       VG
 ┌────────┬───────┬─────────────┐
 receipts   logs    (free)         curtains             LV
   ext4     ext4                   shelves              filesystem
 /srv/rec  /var/log                doors                mount
```

Only two floors are new, between the disk and the filesystem. Everything else is as you know it.

### 3. The tiles on the floor

LVM divides everything into tiles of 4 MB, called **extents**. An LV is a list: "tiles 1 to 50 of disk 1, tiles 1 to 20 of disk 2". So a volume may lie on several disks, and its tiles may be moved while somebody walks on them. That is the whole trick.

### 4. Two steps when it grows, and three when it shrinks

| Larger | Smaller |
|---|---|
| 1. LV larger (curtain) | 1. unmount and check |
| 2. filesystem larger (shelves) | 2. **filesystem** smaller |
| while in use, both | 3. **then** the LV smaller |

When it shrinks, the order is a matter of life and death. If you pull the curtain first, it cuts through the shelves. `lvextend -r` and `lvreduce -r` do both steps in the right order. **Always use `-r`.** And xfs cannot shrink at all.

### 5. What LVM is not

It is **no backup** and by itself **no protection** against a dead disk. On the contrary: if a volume lies on three disks and one of them dies, the volume is dead. More disks, more risk. Part D shows what to do about that.

## Watch it done

The disk for the receipts, as it should have been. Sorie builds it from two disks, and then it gets full.

```console
$ sudo pvcreate "$P1" "$P2"
  Physical volume "/dev/loop0" successfully created.
  Physical volume "/dev/loop1" successfully created.
$ sudo vgcreate kfl "$P1" "$P2"
  Volume group "kfl" successfully created
$ sudo lvcreate -n receipts -L 300M kfl
  Logical volume "receipts" created.
$ sudo mkfs.ext4 -q -L receipts /dev/kfl/receipts; sudo mkdir -p /srv/lvm-receipts; sudo mount /dev/kfl/receipts /srv/lvm-receipts; sudo chown "$USER": /srv/lvm-receipts
$ head -c 240M /dev/urandom > /srv/lvm-receipts/november.tar; df -h /srv/lvm-receipts | cat
Filesystem                Size  Used Avail Use% Mounted on
/dev/mapper/kfl-receipts  265M  241M  3.9M  99% /srv/lvm-receipts
```

"Full on Sunday evening. Now I start something that writes all the time, like the shops. If it stumbles only once, I have failed:"

```console
$ (while sleep 0.2; do date +%s.%N >> /srv/lvm-receipts/sales.log || echo STUMBLED; done) & W=$!
[1] 1175
$ sudo lvextend -r -L +300M /dev/kfl/receipts
  Size of logical volume kfl/receipts changed from 300.00 MiB (75 extents) to 600.00 MiB (150 extents).
  Logical volume kfl/receipts successfully resized.
resize2fs 1.47.0 (5-Feb-2023)
Filesystem at /dev/mapper/kfl-receipts is mounted on /srv/lvm-receipts; on-line resizing required
old_desc_blocks = 1, new_desc_blocks = 1
The filesystem on /dev/mapper/kfl-receipts is now 153600 (4k) blocks long.

$ sleep 2; kill $W; wait $W 2>/dev/null; df -h /srv/lvm-receipts | cat
Filesystem                Size  Used Avail Use% Mounted on
/dev/mapper/kfl-receipts  553M  241M  285M  46% /srv/lvm-receipts
$ awk 'NR > 1 {d = $1 - last; if (d > max) max = d} {last = $1} END {printf "%d entries, longest pause %.1f seconds\n", NR, max}' /srv/lvm-receipts/sales.log
17 entries, longest pause 0.7 seconds
```

"One command. The volume is larger, and it now lies on **two** disks. Nobody was thrown out, nothing was copied. Look at the longest pause: that is all that the shops could have noticed. And I am still in bed."

## Lab

### Part A. Read (sitting 1)

**A1. Three short commands, three long ones.**

```console
$ sudo pvs; sudo vgs; sudo lvs
  PV         VG  Fmt  Attr PSize   PFree
  /dev/loop0 kfl lvm2 a--  396.00m      0
  /dev/loop1 kfl lvm2 a--  396.00m 192.00m
  VG  #PV #LV #SN Attr   VSize   VFree
  kfl   2   1   0 wz--n- 792.00m 192.00m
  LV       VG  Attr       LSize   Pool Origin Data%  Meta%  Move Log Cpy%Sync Convert
  receipts kfl -wi-ao---- 600.00m
$ sudo vgdisplay kfl | grep -E 'VG Size|PE Size|Total PE|Alloc PE|Free'
  VG Size               792.00 MiB
  PE Size               4.00 MiB
  Total PE              198
  Alloc PE / Size       150 / 600.00 MiB
  Free  PE / Size       48 / 192.00 MiB
```

| Column | Says |
|---|---|
| `PSize`, `PFree` | how large is this disk, and how much of it is free? |
| `VFree` | **the most important number:** how much can still be given out? |
| `LSize` | the size of the volume |
| `Attr` | letters. `-wi-ao`: writable, active, **o**pen, that is, mounted |

**A2. Where do the tiles lie?**

```console
$ sudo lvs -o lv_name,lv_size,devices kfl
  LV       LSize   Devices
  receipts 600.00m /dev/loop0(0)
  receipts 600.00m /dev/loop1(0)
$ sudo pvs --segments -o pv_name,pv_size,seg_size,lv_name "$P1" "$P2"
  PV         PSize   SSize   LV
  /dev/loop0 396.00m 396.00m receipts
  /dev/loop1 396.00m 204.00m receipts
  /dev/loop1 396.00m 192.00m
$ lsblk "$P1" "$P2"
NAME           MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
loop0            7:0    0  400M  0 loop
└─kfl-receipts 252:0    0  600M  0 lvm  /srv/lvm-receipts
loop1            7:1    0  400M  0 loop
└─kfl-receipts 252:0    0  600M  0 lvm  /srv/lvm-receipts
```

The volume appears under **both** disks. This is the picture that you need when somebody asks: "May I pull out this disk?"

**A3. Two names for the same thing.**

```console
$ ls -l /dev/kfl/receipts /dev/mapper/kfl-receipts
lrwxrwxrwx 1 root root 7 Dec 31 17:34 /dev/kfl/receipts -> ../dm-0
lrwxrwxrwx 1 root root 7 Dec 31 17:34 /dev/mapper/kfl-receipts -> ../dm-0
```

Both are links to the same device. In `fstab` you may use such a name without a UUID, because LVM finds its disks by numbers of its own, however they are called today.

**Try it yourself, round 1.**

1. How many tiles has the group, and how many are free?
2. Make a second volume `logs` with 100 MB, ext4, mounted at `/srv/lvm-logs`.
3. How much can you still give out now?

**Answers.**

```console
$ sudo vgs -o vg_name,vg_extent_size,vg_extent_count,vg_free_count kfl
  VG  Ext   #Ext Free
  kfl 4.00m  198   48
$ sudo lvcreate -n logs -L 100M kfl; sudo mkfs.ext4 -q /dev/kfl/logs; sudo mkdir -p /srv/lvm-logs; sudo mount /dev/kfl/logs /srv/lvm-logs
  Logical volume "logs" created.
$ sudo vgs -o vg_name,vg_free --units m kfl
  VG  VFree
  kfl 92.00m
```

### Part B. Larger and smaller (sitting 2)

**B1. Four ways to say how much.**

| Option | Means |
|---|---|
| `-L 500M` | shall be 500 MB |
| `-L +500M` | 500 MB **more** |
| `-l +100%FREE` | everything that is left |
| `-l 60%VG` | 60 percent of the whole group |

**Do not give everything away at the beginning.** What is free in the group can go to anybody later. What sits in a volume is hard to take back. A good rule: start with what is needed for six months, and keep a third free.

**B2. If you forget `-r`.** We leave it out on purpose:

```console
$ sudo lvextend -L +48M /dev/kfl/logs | tail -1
  Logical volume kfl/logs successfully resized.
$ sudo lvs --noheadings -o lv_size kfl/logs; df -h /srv/lvm-logs | tail -1
  148.00m
/dev/mapper/kfl-logs   90M   24K   83M   1% /srv/lvm-logs
```

The volume has grown, the filesystem has not noticed. This half state is often found on servers: "I enlarged it, and it is still full". The second half by hand:

```console
$ sudo resize2fs /dev/kfl/logs 2>&1 | grep 'is now'; df -h /srv/lvm-logs | tail -1
The filesystem on /dev/kfl/logs is now 37888 (4k) blocks long.
/dev/mapper/kfl-logs  132M   24K  124M   1% /srv/lvm-logs
```

`resize2fs` is for ext4. For xfs it is `xfs_growfs /MOUNTPOINT`.

**B3. All full: a third disk.** The group grows, too:

```console
$ sudo lvextend -r -L +500M /dev/kfl/receipts   # fails
  Insufficient free space: 125 extents needed, but only 11 available
$ sudo pvcreate -q "$P3"; sudo vgextend kfl "$P3"; sudo vgs kfl
  Physical volume "/dev/loop2" successfully created.
  Volume group "kfl" successfully extended
  VG  #PV #LV #SN Attr   VSize VFree
  kfl   3   2   0 wz--n- 1.16g 440.00m
$ sudo lvextend -r -L +300M /dev/kfl/receipts | tail -2; df -h /srv/lvm-receipts | tail -1
resize2fs 1.47.0 (5-Feb-2023)
The filesystem on /dev/mapper/kfl-receipts is now 229376 (4k) blocks long.

/dev/mapper/kfl-receipts  836M  241M  561M  30% /srv/lvm-receipts
```

The error says exactly how many tiles are missing. Then: `pvcreate` on the new disk, `vgextend`, `lvextend -r`. **Three commands** instead of a night in the office.

**B4. Smaller.** You will rarely need it. Practise it all the same, because it is the dangerous one:

```console
$ sudo cp /srv/lvm-receipts/sales.log /srv/lvm-logs/; sudo umount /srv/lvm-logs
$ sudo lvreduce -r -L 80M --yes kfl/logs 2>&1 | tail -4
The filesystem on /dev/mapper/kfl-logs is now 20480 (4k) blocks long.

  Size of logical volume kfl/logs changed from 148.00 MiB (37 extents) to 80.00 MiB (20 extents).
  Logical volume kfl/logs successfully resized.
$ sudo mount /dev/kfl/logs /srv/lvm-logs; ls /srv/lvm-logs; df -h /srv/lvm-logs | tail -1
lost+found  sales.log
/dev/mapper/kfl-logs   70M   28K   66M   1% /srv/lvm-logs
```

`-r` checked the filesystem first, made it smaller, and only then pulled the curtain. **Make a backup before you shrink.** And if the volume is full: it refuses, luckily.

**B5. Break it and repair it: the wrong order.** This is what happens **without** `-r`. We use a volume that nobody needs:

```console
$ sudo lvcreate -q -n victim -L 100M kfl; sudo mkfs.ext4 -q /dev/kfl/victim
  Logical volume "victim" created.
$ sudo lvreduce --yes --force -L 40M kfl/victim 2>&1 | tail -1
  Logical volume kfl/victim successfully resized.
$ sudo mount /dev/kfl/victim /mnt   # fails
mount: /mnt: wrong fs type, bad option, bad superblock on /dev/mapper/kfl-victim, missing codepage or helper program, or other error.
       dmesg(1) may have more information after failed mount system call.
$ sudo dmesg | grep -i 'bad geometry' | tail -1
[  328.465625] EXT4-fs (dm-2): bad geometry: block count 25600 exceeds size of device (10240 blocks)
```

(Newer versions of LVM ask first, or want the word `--fs ignore`: they have learned from such accidents.) The filesystem believes that it has 100 MB and finds only 40. As long as nobody has written over the lost tiles, there is one way back: give it exactly the **same** tiles again. LVM keeps a diary of each change:

```console
$ sudo vgcfgrestore --list kfl | grep -B3 -A2 'lvreduce' | tail -6

  File:         /etc/lvm/backup/kfl/kfl
  VG name:      kfl
  Description:  Created *after* executing 'lvreduce --yes --force -L 40M kfl/victim'
  Backup Time:  Thu Dec 31 17:35:40 2026

$ F=$(sudo sh -c "grep -l 'before. executing .lvreduce.*victim' /etc/lvm/archive/*.vg" | tail -1); echo "$F" | sed 's/_[0-9].*/_.../'
/etc/lvm/archive/kfl_...
$ sudo lvchange -an kfl/victim; sudo vgcfgrestore -f "$F" --yes kfl 2>&1 | tail -1; sudo lvchange -ay kfl/victim
  Restored volume group kfl.
$ sudo e2fsck -f -p /dev/kfl/victim && sudo mount /dev/kfl/victim /mnt && echo "saved" && sudo umount /mnt
/dev/kfl/victim: 11/25600 files (9.1% non-contiguous), 2646/25600 blocks
saved
$ sudo lvremove -q --yes kfl/victim
  Logical volume "victim" successfully removed.
```

The files in `/etc/lvm/archive` are the drawings of all earlier states. They contain **no data**, only: which tile belongs to whom. They have saved many people. Now you know that they exist.

*A good place to stop.*

### Part C. Take a disk out while everything runs (sitting 3)

The first disk reports errors. It must leave, today, during opening hours.

**C1. Move the tiles away.**

```console
$ sudo pvs -o pv_name,pv_size,pv_used,pv_free
  PV         PSize   Used    PFree
  /dev/loop0 396.00m 396.00m      0
  /dev/loop1 396.00m 284.00m 112.00m
  /dev/loop2 396.00m 300.00m  96.00m
$ sudo pvcreate -q "$P4"; sudo vgextend -q kfl "$P4"
  Physical volume "/dev/loop3" successfully created.
  Volume group "kfl" successfully extended
$ (while sleep 0.2; do date +%s.%N >> /srv/lvm-receipts/during-move.log || echo STUMBLED; done) & W=$!
[1] 1643
$ sudo pvmove "$P1" 2>&1 | tail -2
  /dev/loop0: Moved: 24.24%
  /dev/loop0: Moved: 100.00%
$ kill $W; wait $W 2>/dev/null; wc -l < /srv/lvm-receipts/during-move.log
83
$ sudo pvs -o pv_name,pv_size,pv_used,pv_free
  PV         PSize   Used    PFree
  /dev/loop0 396.00m      0  396.00m
  /dev/loop1 396.00m 284.00m 112.00m
  /dev/loop2 396.00m 300.00m  96.00m
  /dev/loop3 396.00m 396.00m      0
```

`pvmove` carries tile after tile to the other disks, while the shop goes on selling. It may take hours with real disks. If it is interrupted, by a restart for example, type `sudo pvmove` without a name, and it goes on.

**C2. Say goodbye to it.**

```console
$ sudo vgreduce kfl "$P1"; sudo pvremove "$P1"
  Removed "/dev/loop0" from volume group "kfl"
  Labels on physical volume "/dev/loop0" successfully wiped.
$ sudo vgs kfl; ls /srv/lvm-receipts
  VG  #PV #LV #SN Attr   VSize VFree
  kfl   3   2   0 wz--n- 1.16g 208.00m
during-move.log  lost+found  november.tar  sales.log
$ sha256sum /srv/lvm-receipts/november.tar | cut -c1-16
90a47e511e6dd672
```

Now the disk may be pulled out. **The order:** `pvmove`, `vgreduce`, `pvremove`, pull. Whoever pulls first has part C3.

**C3. A disk is simply dead.** We destroy the beginning of a disk that carries tiles, on a group of our own, `test`:

```console
$ truncate -s 200M t1.img t2.img; T1=$(sudo losetup -f --show t1.img); T2=$(sudo losetup -f --show t2.img)
$ sudo vgcreate -q test "$T1" "$T2"; sudo lvcreate -q -n across -L 300M test; sudo mkfs.ext4 -q /dev/test/across
  Physical volume "/dev/loop4" successfully created.
  Physical volume "/dev/loop5" successfully created.
  Volume group "test" successfully created
  Logical volume "across" created.
$ sudo vgchange -q -an test; sudo losetup -d "$T2"
  0 logical volume(s) in volume group "test" now active
$ sudo vgs test 2>&1 | head -4
  WARNING: Couldn't find device with uuid qKWbZK-hhdv-nlW7-n7MQ-6ujq-2Z3T-X5TkYR.
  WARNING: VG test is missing PV qKWbZK-hhdv-nlW7-n7MQ-6ujq-2Z3T-X5TkYR (last written to /dev/loop5).
  VG   #PV #LV #SN Attr   VSize   VFree
  test   2   1   0 wz-pn- 392.00m 92.00m
$ sudo vgchange -ay test 2>&1 | tail -3
  WARNING: VG test is missing PV qKWbZK-hhdv-nlW7-n7MQ-6ujq-2Z3T-X5TkYR (last written to /dev/loop5).
  Refusing activation of partial LV test/across.  Use '--activationmode partial' to override.
  0 logical volume(s) in volume group "test" now active
```

One disk of two is missing, and the **whole** volume is gone, also the part on the healthy disk. That is what "no protection" in the concept means. So the next part.

```console
$ T2=$(sudo losetup -f --show t2.img); sudo vgchange -q -ay test; sudo lvs test
  1 logical volume(s) in volume group "test" now active
  LV     VG   Attr       LSize   Pool Origin Data%  Meta%  Move Log Cpy%Sync Convert
  across test -wi-a----- 300.00m
$ sudo vgremove -q --yes test; sudo losetup -d "$T1" "$T2"; rm t1.img t2.img
  Logical volume "across" successfully removed.
  Volume group "test" successfully removed
```

### Part D. Twice is safer, and freezing a moment (sitting 4)

**D1. A mirror.** LVM can keep each tile on two disks (RAID 1):

```console
$ sudo vgs --noheadings -o vg_free --units m kfl; sudo vgextend -q kfl "$P1" 2>/dev/null || { sudo pvcreate -q "$P1"; sudo vgextend -q kfl "$P1"; }
  208.00m
  Physical volume "/dev/loop0" successfully created.
  Volume group "kfl" successfully extended
$ sudo lvcreate -q --type raid1 -m 1 -n prices -L 60M kfl; sudo mkfs.ext4 -q /dev/kfl/prices
  Logical volume "prices" created.
$ sleep 5; sudo lvs -a -o lv_name,lv_size,copy_percent,devices kfl | grep -E 'LV|prices'
  LV                LSize   Cpy%Sync Devices
  prices             60.00m 100.00   prices_rimage_0(0),prices_rimage_1(0)
  [prices_rimage_0]  60.00m          /dev/loop1(72)
  [prices_rimage_1]  60.00m          /dev/loop2(76)
  [prices_rmeta_0]    4.00m          /dev/loop1(71)
  [prices_rmeta_1]    4.00m          /dev/loop2(75)
```

60 MB of data cost 120 MB of disk, and one of the two disks may die. `Cpy%Sync` must be 100 before you rely on it.

| Kind | Disks | May die | Room |
|---|---|---|---|
| ordinary (`linear`) | 1 or more | none | 100 % |
| `raid1` | 2 | 1 | 50 % |
| `raid5` | 3 or more | 1 | all but one disk |
| `raid10` | 4 or more | 1 of each pair | 50 % |

A mirror protects against a dead **disk**. It does not protect against `rm`: that is mirrored at once, too. **A mirror is not a backup.**

**D2. A snapshot: a photograph of this moment.** A volume of 100 MB, and a photo that needs only as much room as is changed afterwards:

```console
$ sudo lvcreate -q -y -n work -L 100M kfl; sudo mkfs.ext4 -q /dev/kfl/work; sudo mkdir -p /srv/lvm-work /mnt/photo; sudo mount /dev/kfl/work /srv/lvm-work; sudo chown "$USER": /srv/lvm-work
  Wiping ext4 signature on /dev/kfl/work.
  Logical volume "work" created.
$ echo "rice 450" > /srv/lvm-work/prices.txt; echo "oil 380" >> /srv/lvm-work/prices.txt
$ sudo lvcreate -s -n work-photo -L 40M kfl/work
  Logical volume "work-photo" created.
$ echo "rice 1" > /srv/lvm-work/prices.txt; cat /srv/lvm-work/prices.txt
rice 1
$ sudo mount -o ro /dev/kfl/work-photo /mnt/photo; cat /mnt/photo/prices.txt
rice 450
oil 380
$ sudo lvs kfl/work-photo
  LV         VG  Attr       LSize  Pool Origin Data%  Meta%  Move Log Cpy%Sync Convert
  work-photo kfl swi-aos--- 40.00m      work   15.71
```

Two states at the same time. `Data%` shows how full the photo is. **When it is full, the photo is worthless**, so give it enough room and do not keep it for days.

**What is it good for?**

1. **A clean backup.** You photograph, back up from the photo for an hour, and delete it. All files are from the same second, although people were working.
2. **A way back.** Before a risky update.

**D3. The way back.**

```console
$ sudo umount /mnt/photo /srv/lvm-work
$ sudo lvconvert --merge kfl/work-photo
  Merging of volume kfl/work-photo started.
  kfl/work: Merged: 100.00%
$ sudo mount /dev/kfl/work /srv/lvm-work; cat /srv/lvm-work/prices.txt; sudo lvs --noheadings -o lv_name kfl
rice 450
oil 380
  logs
  prices
  receipts
  work
```

The prices are back, and the photo is used up. Everything that was written **after** the photo is gone; that is the meaning of it.

**Try it yourself, round 2.** Write `photo-backup.sh VOLUME FILE`: photograph, mount, pack into a `tar.gz`, take everything away again, **also when something goes wrong**.

**One good answer:**

Save this as `photo-backup.sh`:

```bash
#!/usr/bin/env bash
# file: photo-backup.sh
# Backs up a logical volume from a photograph, so that all files are from the same second.
# Usage: sudo bash photo-backup.sh GROUP/VOLUME FILE.tar.gz
set -euo pipefail
vol=${1:?group/volume} out=${2:?file}
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
photo="$vol-photo-$$" dir=$(mktemp -d)
clean() {
  mountpoint -q "$dir" && umount "$dir"
  rmdir "$dir"
  if lvs "$photo" > /dev/null 2>&1; then lvremove -q --yes "$photo" > /dev/null; fi
  rm -f "$out.part"
}
trap clean EXIT
fsfreeze_dir=$(findmnt -n -o TARGET "/dev/$vol" || true)
lvcreate -q -s -n "${photo#*/}" -l 20%ORIGIN "$vol" > /dev/null
mount -o ro "/dev/$photo" "$dir"
echo "photographed ${fsfreeze_dir:-$vol} at $(date +%T)"
tar -C "$dir" -czf "$out.part" .
full=$(lvs --noheadings -o data_percent "$photo" | tr -d ' ')
case $full in 100*) echo "the photo was full: this backup is worthless" >&2; exit 1 ;; esac
mv "$out.part" "$out"
echo "saved: $out, $(du -h "$out" | cut -f1), the photo was $full% full"
```

```console
$ shellcheck photo-backup.sh && echo "no complaints"
no complaints
$ sudo bash photo-backup.sh kfl/work work.tar.gz; tar -tzf work.tar.gz
photographed /srv/lvm-work at 17:37:48
saved: work.tar.gz, 4.0K, the photo was 0.05% full
./
./lost+found/
./prices.txt
$ sudo bash photo-backup.sh kfl/work /nowhere/x.tar.gz   # fails
photographed /srv/lvm-work at 17:38:02
tar (child): /nowhere/x.tar.gz.part: Cannot open: No such file or directory
tar (child): Error is not recoverable: exiting now
tar: /nowhere/x.tar.gz.part: Cannot write: Broken pipe
tar: Child returned status 2
tar: Error is not recoverable: exiting now
$ sudo lvs --noheadings -o lv_name kfl | xargs
logs prices receipts work
```

After the failure no photo was left over. Only so may a script like this run at night. (For a database, a photograph alone is not enough. That is a subject of the chapter about running services.)

*A good place to stop.*

## Project: the caretaker for space (sitting 5)

A volume shall grow **before** it is full, by itself. But not without end: if a program goes mad and writes rubbish, the caretaker must not feed it until everything is gone.

The rules stand in a table:

Save this as `grow.conf`:

```text
# volume          from %   step    at most
kfl/receipts      80       100M    1000M
kfl/logs          80       20M     160M
```

Save this as `lvm-caretaker`:

```bash
#!/usr/bin/env bash
# file: lvm-caretaker
# Makes volumes larger in time, by the rules in a table: volume, from how many per cent, step, at most.
# Usage: lvm-caretaker TABLE
# Exit status: 0 all well (also after growing), 1 a person must decide, 2 wrong use
set -uo pipefail
export LC_ALL=C
table=${1:-/etc/kfl/grow.conf}
[ -r "$table" ] || { echo "cannot read $table" >&2; exit 2; }
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
help=0
tell()  { echo "$1"; logger -t lvm-caretaker -- "$1"; }
alarm() { echo "ALARM $1"; logger -t lvm-caretaker -p user.err -- "$1"; help=1; }

while read -r vol from step most; do
  case $vol in ''|\#*) continue ;; esac
  size=$(lvs --noheadings --units b --nosuffix -o lv_size "$vol" 2> /dev/null | tr -d ' ')
  if [ -z "$size" ]; then alarm "$vol does not exist"; continue; fi
  where=$(findmnt -n -o TARGET "/dev/$vol" | head -1)
  if [ -z "$where" ]; then alarm "$vol is not mounted"; continue; fi
  full=$(df --output=pcent "$where" | tail -1 | tr -dc 0-9)
  if [ "$full" -lt "$from" ]; then echo "$vol: $full% used, nothing to do"; continue; fi

  new=$((size + $(numfmt --from=iec "$step")))
  if [ "$new" -gt "$(numfmt --from=iec "$most")" ]; then
    alarm "$vol is $full% full and may not grow beyond $most. Who is writing so much? $(du -xah "$where" 2> /dev/null | sort -rh | awk -v w="$where" '$2 != w {print $1, $2; exit}')"
    continue
  fi
  if said=$(lvextend -r -L "${new}b" "$vol" 2>&1); then
    tell "$vol was $full% full and is now $(df -h --output=size,pcent "$where" | tail -1 | awk '{print $1 ", " $2}') used"
  else
    alarm "$vol is $full% full and cannot grow: $(grep -iE 'insufficient|not enough' <<< "$said" | head -1 | sed 's/^ *//')"
  fi
done < "$table"

for vg in $(awk '!/^#/ && NF {split($1, a, "/"); print a[1]}' "$table" | sort -u); do
  read -r all free <<< "$(vgs --noheadings --units m --nosuffix -o vg_size,vg_free "$vg" | awk '{print int($1), int($2)}')"
  if [ $((free * 100 / all)) -lt 10 ]; then alarm "group $vg: only $free MB of $all MB are free. Order a disk"; fi
done
exit "$help"
```

**Test it step by step.** First quiet, then growing, then the limit, then the end of the group:

```console
$ shellcheck -e SC2013 lvm-caretaker && echo "no complaints"
no complaints
$ sudo umount /srv/lvm-work; sudo lvremove -q --yes kfl/work; sudo lvremove -q --yes kfl/prices
  Logical volume "work" successfully removed.
  Logical volume "prices" successfully removed.
$ sudo bash lvm-caretaker grow.conf; echo "status $?"
kfl/receipts: 30% used, nothing to do
kfl/logs: 1% used, nothing to do
status 0
$ sudo chown "$USER": /srv/lvm-logs; head -c 60M /dev/urandom > /srv/lvm-logs/noisy.log; df -h /srv/lvm-logs | tail -1
/dev/mapper/kfl-logs   70M   61M  5.1M  93% /srv/lvm-logs
$ sudo bash lvm-caretaker grow.conf; echo "status $?"
kfl/receipts: 30% used, nothing to do
kfl/logs was 93% full and is now 90M, 71% used
status 0
$ for i in 1 2 3 4; do head -c 30M /dev/urandom 2>/dev/null >> /srv/lvm-logs/noisy.log; sudo bash lvm-caretaker grow.conf | grep logs; done
kfl/logs was 100% full and is now 110M, 81% used
kfl/logs was 100% full and is now 124M, 89% used
kfl/logs was 100% full and is now 144M, 86% used
ALARM kfl/logs is 100% full and may not grow beyond 160M. Who is writing so much? 139M /srv/lvm-logs/noisy.log
```

It gives in several times, and then it says: a person must look. And it says **who** writes so much. Now every ten minutes by itself:

```console
$ sudo install -D -m 644 grow.conf /etc/kfl/grow.conf; sudo install -m 755 lvm-caretaker /usr/local/sbin/
$ printf '%s\n' '[Unit]' 'Description=Let volumes grow in time' '[Service]' 'Type=oneshot' 'ExecStart=/usr/local/sbin/lvm-caretaker /etc/kfl/grow.conf' | sudo tee /etc/systemd/system/lvm-caretaker.service > /dev/null
$ printf '%s\n' '[Unit]' 'Description=Let volumes grow in time' '[Timer]' 'OnCalendar=*:0/10' 'Persistent=true' '[Install]' 'WantedBy=timers.target' | sudo tee /etc/systemd/system/lvm-caretaker.timer > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl enable -q --now lvm-caretaker.timer
$ sudo systemctl start lvm-caretaker; systemctl --failed --no-legend --no-pager; sudo journalctl -t lvm-caretaker --no-pager -o cat | tail -1
Job for lvm-caretaker.service failed because the control process exited with error code.
See "systemctl status lvm-caretaker.service" and "journalctl -xeu lvm-caretaker.service" for details.
● lvm-caretaker.service loaded failed failed Let volumes grow in time
kfl/logs is 100% full and may not grow beyond 160M. Who is writing so much? 139M /srv/lvm-logs/noisy.log
```

The service is now "failed", because a person must decide. That is no fault. That is the bell: `systemctl --failed` is the question of every morning.

```console
$ rm /srv/lvm-logs/noisy.log; sudo systemctl start lvm-caretaker; systemctl is-failed lvm-caretaker   # fails
inactive
```

## On your own: the second project

The disk `data` from the last lesson is an ordinary partition. Move its contents to LVM **with the shortest possible pause**. The rules:

- while you copy, people go on writing
- the pause, in which nobody can write, is measured in seconds and printed
- at the end you **prove** that every file arrived, with checksums
- until the proof, the old disk stays untouched, and there is a way back
- everything stands in one script, `move-to-lvm.sh OLD-FOLDER GROUP/VOLUME SIZE`

Hint: copy twice with `rsync -aHAX`. The first time while everything runs, it takes long. The second time during the pause, it takes seconds, because only the differences are missing.

## Solution

Save this as `move-to-lvm.sh`:

```bash
#!/usr/bin/env bash
# file: move-to-lvm.sh
# Moves a mounted folder to a new logical volume. Long copy while people work, short pause for the rest.
# Usage: sudo bash move-to-lvm.sh FOLDER GROUP/VOLUME SIZE [SERVICE]     SERVICE is stopped during the pause
set -euo pipefail
[ $# -ge 3 ] || { sed -n '3,4s/^# //p' "$0" >&2; exit 2; }
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
folder=${1%/} vol=$2 size=$3 service=${4:-}
old=$(findmnt -n -o SOURCE "$folder") || { echo "$folder is not a mount point" >&2; exit 2; }
if lvs "$vol" > /dev/null 2>&1; then echo "$vol exists already" >&2; exit 2; fi
need=$(du -xsB1M "$folder" 2> /dev/null | cut -f1)
new=$(mktemp -d)
lvcreate -q -n "${vol#*/}" -L "$size" "${vol%/*}" > /dev/null
mkfs.ext4 -q "/dev/$vol"
mount "/dev/$vol" "$new"
[ "$(df -BM --output=avail "$new" | tail -1 | tr -dc 0-9)" -gt "$need" ] || { umount "$new"; lvremove -q --yes "$vol"; echo "$size is too small for $need MB" >&2; exit 1; }

t=$(date +%s); rsync -aHAX --exclude=/lost+found "$folder/" "$new/"
echo "first copy, everybody working: $(( $(date +%s) - t )) s for $need MB"

t=$(date +%s%N)
back() { umount "$new" 2> /dev/null || true; mount -o remount,rw "$folder" 2> /dev/null || true; [ -z "$service" ] || systemctl start "$service"; echo "failed: $folder is on $old as before" >&2; }
trap back ERR
[ -z "$service" ] || systemctl stop "$service"
mount -o remount,ro "$folder"                               # from now on nobody can write
rsync -aHAX --delete --exclude=/lost+found "$folder/" "$new/"
sums() { (cd "$1" && find . -path ./lost+found -prune -o -type f -print0 | sort -z | xargs -0 -r sha256sum); }
cmp <(sums "$folder") <(sums "$new")
umount "$new"; umount "$folder"
cp -p /etc/fstab /etc/fstab.kfl-before
awk -v f="$folder" '$2 != f' /etc/fstab.kfl-before > /etc/fstab
echo "/dev/$vol $folder ext4 defaults,nofail 0 2" >> /etc/fstab
systemctl daemon-reload
mount "$folder"
trap - ERR
[ -z "$service" ] || systemctl start "$service"
rmdir "$new"
echo "pause: $(( ($(date +%s%N) - t) / 1000000 )) ms. $folder is now on $(findmnt -n -o SOURCE "$folder"), all checksums are the same"
echo "the old disk $old is untouched; the way back: /etc/fstab.kfl-before"
```

```console
$ shellcheck move-to-lvm.sh && echo "no complaints"; sudo apt-get install -y rsync > /dev/null 2>&1
no complaints
$ truncate -s 300M old.img; O=$(sudo losetup -f --show old.img); sudo mkfs.ext4 -q "$O"; sudo mkdir -p /srv/shop; echo "UUID=$(sudo blkid -s UUID -o value "$O") /srv/shop ext4 defaults,nofail 0 2" | sudo tee -a /etc/fstab > /dev/null; sudo systemctl daemon-reload; sudo mount /srv/shop; sudo chown "$USER": /srv/shop
$ for i in $(seq 300); do head -c 200K /dev/urandom > /srv/shop/receipt-$i.jpg; done; ln /srv/shop/receipt-1.jpg /srv/shop/first.jpg; chmod 600 /srv/shop/receipt-2.jpg
$ sudo bash move-to-lvm.sh /srv/shop kfl/shop 200M
first copy, everybody working: 9 s for 59 MB
pause: 15049 ms. /srv/shop is now on /dev/mapper/kfl-shop, all checksums are the same
the old disk /dev/loop4 is untouched; the way back: /etc/fstab.kfl-before
$ ls -l /srv/shop | sed -n '2,4p'; ls /srv/shop | wc -l; grep shop /etc/fstab
-rw-rw-r-- 2 ama  ama  204800 Dec 31 17:40 first.jpg
drwx------ 2 root root  16384 Dec 31 17:41 lost+found
-rw-rw-r-- 2 ama  ama  204800 Dec 31 17:40 receipt-1.jpg
302
/dev/kfl/shop /srv/shop ext4 defaults,nofail 0 2
$ sudo bash move-to-lvm.sh /srv/shop kfl/shop 200M   # fails
kfl/shop exists already
```

**Compare with yours.** Did hard links (the `2` in the second column) and rights survive? That is what `-H` and `-a` are for. And look at the pause. Nearly all of it is the comparison of the checksums: every byte is read twice more. With our 59 MB on a slow practice machine it takes even longer than the first copy. With 500 GB it would take hours, and that would be no short pause any more. Then compare only names, sizes and times during the pause, and the checksums afterwards, against the old disk, which nobody has touched.

## Hand in

```console
$ printf '%s\n' '*.img' '*.gz' > .gitignore
$ printf '%s\n' '# LVM' '' '- `lvm-caretaker`, `grow.conf`: volumes grow in time, with a limit and an alarm' '- `photo-backup.sh`: a backup from a photograph, cleans up also after a fault' '- `move-to-lvm.sh`: from a partition to LVM with a short pause and proof' '' 'Tested with loop devices: growing under load, exchange of a disk, limit reached, group full.' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add -A && git commit -qm "LVM: caretaker, photograph backup, move with a short pause" && git ls-files
.gitignore
README.md
grow.conf
lvm-caretaker
move-to-lvm.sh
photo-backup.sh
```

Then clean up, from the door down to the hall, in the opposite order of building:

```console
$ sudo systemctl disable -q --now lvm-caretaker.timer; sudo umount /srv/lvm-receipts /srv/lvm-logs /srv/shop; sudo sed -i '\#/srv/shop#d' /etc/fstab; sudo systemctl daemon-reload
$ sudo vgremove -q --yes kfl; sudo pvremove -q "$P1" "$P2" "$P3" "$P4"; sudo losetup -d "$P1" "$P2" "$P3" "$P4" "$O"; rm ./*.img; sudo pvs
  Logical volume "receipts" successfully removed.
  Logical volume "logs" successfully removed.
  Logical volume "shop" successfully removed.
  Volume group "kfl" successfully removed
  Labels on physical volume "/dev/loop0" successfully wiped.
  Labels on physical volume "/dev/loop1" successfully wiped.
  Labels on physical volume "/dev/loop2" successfully wiped.
  Labels on physical volume "/dev/loop3" successfully wiped.
```

## Common mistakes

| You see | Why | Do |
|---|---|---|
| the volume is larger, `df` is not | `-r` was forgotten | `resize2fs`, for xfs `xfs_growfs` |
| `insufficient free space` | the group is full | `vgs`; new disk: `pvcreate`, `vgextend` |
| after shrinking: `bad geometry` | wrong order | write nothing! `vgcfgrestore`, B5 |
| `Can't open ... exclusively. Mounted filesystem?` | the disk is in use | the right disk? `lsblk` |
| `Couldn't find device with uuid` | a disk is missing | put it back, then `vgchange -ay` |
| the photo shows `I` and errors | it is full | give more room, delete it sooner |
| the group appears twice | a cloned machine: both have the same names and numbers | `vgimportclone` |
| everything given away on the first day | `-l 100%FREE` by habit | plan with a third free |

## Go deeper

**Whole disk or partition as a PV?** Both work. Many people make one partition over everything, so that other tools see that the disk is in use. In clouds the whole disk is easier: when the provider enlarges it, `pvresize /dev/sdb` is enough.

**Ubuntu's own installer** uses LVM if you do not say otherwise, and gives the main volume often only **half** of the disk. "My 500 GB server has only 100 GB" is one of the most frequent questions on the internet. You know the answer: `vgs`, and then `lvextend -r`.

**Thin volumes.** With `--thin` you promise more than you have: ten volumes of 100 GB on 300 GB of disk. It works as long as not all want their share at once. If the pool gets full, all of them suffer at once. Only with good monitoring.

**LVM, `mdadm`, ZFS.** `mdadm` is the older way for mirrors, and LVM is often put on top of it. ZFS and btrfs do everything in one: disks, volumes, filesystem, checksums, snapshots. More power, more to learn. On most Linux servers in companies you will meet LVM.

## Check yourself

1. What are PV, VG and LV? Use the picture of the halls.
2. Which number tells you whether you can still help somebody?
3. What does `-r` do, and what happens without it when you **shrink**?
4. A disk must leave. The four steps in the right order?
5. A volume lies on three disks, and one dies. What is lost?
6. Why is a mirror not a backup?
7. What happens to a snapshot that is full?
8. Why does the caretaker have an upper limit?

**Answers.** 1: halls, whole area, parts behind curtains (concept 2). 2: `VFree` in `vgs` (A1). 3: it brings the filesystem along; without it the end of the filesystem is cut off (concept 4, B5). 4: `pvmove`, `vgreduce`, `pvremove`, pull (C2). 5: the whole volume (C3). 6: a wrong `rm` is mirrored at once (D1). 7: it is worthless; the original is not harmed (D2). 8: so that a mad program does not eat the whole group (project).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** `lvm-caretaker --look`: only say what it would do. *Hint: one variable, and an `if` before `lvextend`.*
- **Medium.** Let `photo-backup.sh` keep the last seven backups and print how much each night has grown. *Hint: names with the date, `ls -t`, `stat -c %s`.*
- **Hard.** A risky update with a way back: `try.sh VOLUME COMMAND` takes a photo, runs the command, asks a test command, and if the test fails it brings the photo back. *Hint: `lvconvert --merge` needs the volume unmounted. Test it with a "program" that destroys its own data.*

## Quick reference

| I want | Command |
|---|---|
| overview | `sudo pvs; sudo vgs; sudo lvs` |
| new disk into the group | `pvcreate DISK`, `vgextend GROUP DISK` |
| new volume | `lvcreate -n NAME -L 10G GROUP`, `mkfs.ext4` |
| larger, while in use | `lvextend -r -L +5G GROUP/NAME` |
| smaller (not xfs) | `umount`, `lvreduce -r -L 5G GROUP/NAME` |
| take a disk out | `pvmove DISK`, `vgreduce`, `pvremove` |
| photograph, back | `lvcreate -s -n P -L 5G G/N`, `lvconvert --merge G/P` |
| mirror | `lvcreate --type raid1 -m 1 ...` |
| the disk itself has grown | `pvresize DISK` |
| which volume is on which disk? | `lvs -o +devices` |
| undo a change of the plan | `vgcfgrestore --list GROUP` |

## Workplace note

Whoever installs servers without LVM saves five minutes and gives them back later, at night, with interest. When you take over a machine, look at `vgs` on the first day. Two numbers tell you the future: how much is free, and how fast it goes. A colleague who says in October "in January we need a disk, here is the order form" is worth more to a company than one who is a hero on a Sunday night.

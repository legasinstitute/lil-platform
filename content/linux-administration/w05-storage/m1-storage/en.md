---
id: m1-storage
lang: en
title: "Disks, partitions and filesystems"
minutes: 480
outcomes:
  - "Explain the way from a disk to a folder, and see each step of it on a machine."
  - "Partition a disk, make filesystems, mount them, and make the mount survive a restart."
  - "Find out in five minutes why a disk is full, in all six usual cases."
  - "Repair a damaged filesystem, and know when to keep your hands off."
  - "Build a finished tool that explains the state of all disks of a server."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** "No space left", and there was space

Yesterday at eleven the shops could not enter sales any more. The program said `No space left on device`. A colleague looked: the disk was 61 percent full. He did not believe the program and restarted everything. It worked for twenty minutes.

At two o'clock it happened again. This time he deleted a log file of nine gigabytes. The disk stayed exactly as full as before. He then deleted some more things. One of them was the list of prices.

I do not blame him. Nobody had ever shown him how a disk works. I will show you. And I want a tool from you which says in plain words what is wrong, before anybody deletes anything.

## Before you begin

You need the chapters before this one. Work in six sittings of about eighty minutes.

**You will partition disks, format them and damage them on purpose. Not your own!** You make practice disks out of ordinary files. Linux treats such a file like a real disk, and if something goes wrong, you delete the file. This works in WSL and in a virtual machine too.

```console
$ mkdir -p ~/lil/linux/w05/disks && cd ~/lil/linux/w05/disks
$ sudo apt-get update > /dev/null; sudo apt-get install -y parted xfsprogs dosfstools > /dev/null 2>&1; echo "status $?"
status 0
```

**The golden rule of this chapter:** before every command that writes to a disk, say its name aloud and look at `lsblk`. `mkfs` does not ask. It takes the disk that you name, and what was on it is gone.

## Concept

### 1. From the disk to the folder

Think of an empty warehouse.

| Step | In the warehouse | On the machine | Tool |
|---|---|---|---|
| 1. disk | the empty hall | `/dev/sda`, `/dev/nvme0n1`, `/dev/vda` | you buy it |
| 2. partition | walls that divide the hall into rooms | `/dev/sda1`, `/dev/sda2` | `parted` |
| 3. filesystem | shelves, numbers and a list: what lies where? | `ext4`, `xfs` | `mkfs` |
| 4. mount | a door from the office into this room | `/srv/data` | `mount` |

Without shelves (3) you can throw boxes into the room, but nobody finds them again. Without a door (4) the room is there, and nobody can get in. When somebody says "the new disk does not work", ask: **which of the four steps is missing?**

### 2. There are no letters

Windows has `C:` and `D:`. Linux has **one** tree. A disk is hung into it at any folder that you like, and this folder is then called the **mount point**. A program that writes to `/srv/data/x` does not know on which disk that is, and it need not know. So you can move a full folder to a new disk, and no program notices.

### 3. Names of disks change

`/dev/sda` means only "the first disk that was found today". If somebody puts in another one, yours may be `/dev/sdb` tomorrow. So everything permanent uses the **UUID**, a long number that is written into the filesystem when it is made. It is like the chassis number of a car. The parking place changes, the number does not.

### 4. Two kinds of "full"

A filesystem has two stores, and either can run out:

| Store | Contains | Ask with |
|---|---|---|
| **blocks** | the contents of the files | `df -h` |
| **inodes** | one card for each file: owner, rights, dates, where the contents are | `df -i` |

A million tiny files use up the cards while the shelves are still half empty. The message is the same: `No space left on device`. That was yesterday's fault in the ticket.

### 5. Deleting is not what you think

`rm` takes the **name** away. The contents are freed only when nobody uses them any more: no other name, and no **program that still has the file open**. If a service writes into a log and you delete it, the service goes on writing into a file without a name. `du` does not see it. `df` does. That was the second fault in the ticket. The chapter about the shell has shown you names and inodes; here they earn their money.

## Watch it done

Sorie takes the server that said "61 percent". He asks the same three questions, always in this order.

```console
$ df -h / | cat
Filesystem      Size  Used Avail Use% Mounted on
/dev/vda         12G 1000M   11G   9% /
$ df -i / | cat
Filesystem     Inodes IUsed  IFree IUse% Mounted on
/dev/vda       786432 25181 761251    4% /
$ sudo lsof -nP +L1 2>/dev/null | head -5
```

"One: **blocks**. How full, and which disk? Two: **inodes**. The column `IUse%`. Yesterday it said 100 there, and that explained everything: a program had made 1.3 million files, each 40 bytes long. Three: **files without a name**. `+L1` means: fewer than one name. Here nobody has one of size. Only after these three questions do I look for large files, and only then do I think about deleting. Yesterday it was done the other way round."

"And one more habit," he says. "I never delete a log that a program is writing. I **empty** it: `truncate -s 0 FILE`. The name stays, the program stays happy, and the space is free at once."

## Lab

### Part A. Look (sitting 1)

**A1. The disks and their rooms.**

```console
$ lsblk | cat
NAME MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
fd0    2:0    1    4K  0 disk
sr0   11:0    1 1024M  0 rom
vda  253:0    0   12G  0 disk /
$ lsblk -o NAME,SIZE,TYPE,FSTYPE,LABEL,MOUNTPOINT | cat
NAME  SIZE TYPE FSTYPE LABEL MOUNTPOINT
fd0     4K disk
sr0  1024M rom
vda    12G disk ext4   root  /
```

On an ordinary machine you see a disk (`disk`) and under it, indented, its rooms (`part`). `loop` is a disk made from a file. You will make some yourself. Our practice machine is simple: one disk without partitions.

**A2. The doors.**

```console
$ findmnt -t ext4,xfs,vfat | cat
TARGET SOURCE   FSTYPE OPTIONS
/      /dev/vda ext4   rw,relatime
$ df -hT -x tmpfs -x devtmpfs | cat
Filesystem     Type  Size  Used Avail Use% Mounted on
/dev/vda       ext4   12G 1000M   11G   9% /
$ findmnt -T /var/log -o TARGET,SOURCE,FSTYPE,OPTIONS | cat
TARGET SOURCE   FSTYPE OPTIONS
/      /dev/vda ext4   rw,relatime
```

The last form is the best one: **on which disk is this folder?** You ask it before each search for space. `tmpfs` are filesystems in memory. They are not on any disk and are empty after a restart.

**A3. How full, and by what?**

```console
$ sudo du -xsh /usr /var /home /etc 2>/dev/null
498M    /usr
458M    /var
40K     /home
3.3M    /etc
$ sudo du -xh --max-depth=1 /var 2>/dev/null | sort -rh | head -5
458M    /var
267M    /var/cache
175M    /var/lib
17M     /var/log
20K     /var/tmp
$ sudo find / -xdev -type f -size +20M -printf '%s %p\n' 2>/dev/null | sort -rn | head -3 | numfmt --field=1 --to=iec
70M /var/lib/apt/lists/archive.ubuntu.com_ubuntu_dists_noble_universe_binary-amd64_Packages
51M /var/cache/apt/pkgcache.bin
51M /var/cache/apt/srcpkgcache.bin
```

| Option | Why |
|---|---|
| `-x`, `-xdev` | stay on this disk. Without it you count other disks as well and search in the wrong place |
| `-h`, and `sort -rh` | sizes for people, and sort them correctly |
| `--max-depth=1` | only the first level. Then go down into the largest, step by step |

**A4. Two sizes of the same file.**

```console
$ truncate -s 1G giant.img
$ ls -lh giant.img; du -h giant.img; du -h --apparent-size giant.img
-rw-rw-r-- 1 ama ama 1.0G Dec 31 19:14 giant.img
0       giant.img
1.0G    giant.img
$ rm giant.img
```

A gigabyte that needs no room! The file has **holes**: places that nobody has written to yet. `ls` shows the length, `du` shows the room on the disk. When the two are far apart, look at both before you copy such a file.

**Try it yourself, round 1.**

1. On which disk is your home folder, and how many cards (inodes) are free there?
2. Which are the three largest folders under `/usr`?
3. Which filesystems live only in memory?

**Answers.**

```console
$ df -hT ~ | cat; df --output=iavail ~ | tail -1
Filesystem     Type  Size  Used Avail Use% Mounted on
/dev/vda       ext4   12G 1000M   11G   9% /
761251
$ sudo du -xh --max-depth=1 /usr | sort -rh | sed -n 2,4p
277M    /usr/lib
130M    /usr/share
76M     /usr/bin
$ findmnt -t tmpfs -o TARGET,SIZE,USED | head -5
TARGET             SIZE  USED
/dev/shm         731.4M     0
/run             146.3M  536K
├─/run/lock          5M     0
└─/run/user/1000 146.3M    4K
```

### Part B. A new disk (sitting 2)

**B1. The disk.** A file of 900 megabytes becomes a disk:

```console
$ truncate -s 900M disk1.img
$ D1=$(sudo losetup --find --show --partscan disk1.img); echo "$D1"
/dev/loop0
$ lsblk "$D1"
NAME  MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
loop0   7:0    0  900M  0 loop
```

`losetup` makes a **loop device**: a file that looks like a disk. `--partscan` says: look for partitions, too. We keep the name in `D1`, because it can be different each time. **If you open a new terminal, set it again:** `D1=$(losetup -j disk1.img -O NAME -n)`.

**B2. The walls.** GPT is the kind of table that all modern machines use:

```console
$ sudo parted -s "$D1" mklabel gpt mkpart data ext4 1MiB 400MiB mkpart archive xfs 400MiB 100%
$ sudo parted -s "$D1" print
Model: Loopback device (loopback)
Disk /dev/loop0: 944MB
Sector size (logical/physical): 512B/512B
Partition Table: gpt
Disk Flags:

Number  Start   End    Size   File system  Name     Flags
 1      1049kB  419MB  418MB               data
 2      419MB   943MB  523MB               archive

$ lsblk "$D1"
NAME      MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
loop0       7:0    0  900M  0 loop
├─loop0p1 259:0    0  399M  0 part
└─loop0p2 259:1    0  499M  0 part
```

Two rooms. The first one begins at 1 MiB and not at 0, so that all blocks lie straight on the disk. Crooked ones make a disk slow.

**B3. The shelves.** Two kinds, so that you can compare:

```console
$ sudo mkfs.ext4 -q -L data "${D1}p1"
$ sudo mkfs.xfs -q -L archive "${D1}p2"
$ sudo blkid "${D1}p1" "${D1}p2" | cut -c1-110
/dev/loop0p1: LABEL="data" UUID="6bf7ca42-c759-4753-a13c-d0a11ef18d82" BLOCK_SIZE="4096" TYPE="ext4" PARTLABEL
/dev/loop0p2: LABEL="archive" UUID="402c7b16-6e40-41c8-b979-0c6c87c0db53" BLOCK_SIZE="512" TYPE="xfs" PARTLABE
```

| Filesystem | Good at | Mind |
|---|---|---|
| **ext4** | everything. The usual one on Ubuntu | can be made larger while in use, smaller only when unmounted |
| **xfs** | very large files and disks. The usual one on Red Hat | can **never** be made smaller. At least 300 MB |
| **vfat**, **exfat** | USB sticks that go to Windows and cameras | knows no owners and no rights |
| **btrfs**, **zfs** | snapshots, checksums | more to learn first |

If you have no special reason, take ext4.

**B4. The door.**

```console
$ sudo mkdir -p /srv/data /srv/archive
$ sudo mount "${D1}p1" /srv/data; sudo mount "${D1}p2" /srv/archive
$ df -hT /srv/data /srv/archive | cat
Filesystem     Type  Size  Used Avail Use% Mounted on
/dev/loop0p1   ext4  358M   24K  330M   1% /srv/data
/dev/loop0p2   xfs   435M   34M  402M   8% /srv/archive
$ ls -la /srv/data
total 24
drwxr-xr-x 3 root root  4096 Dec 31 19:14 .
drwxr-xr-x 4 root root  4096 Dec 31 19:15 ..
drwx------ 2 root root 16384 Dec 31 19:14 lost+found
```

`lost+found` belongs to ext4: a box for things that a repair finds. Leave it there. The new room belongs to root. Give it to the person who shall work in it:

```console
$ echo hello > /srv/data/a.txt   # fails
-bash: /srv/data/a.txt: Permission denied
$ sudo chown "$USER": /srv/data && echo hello > /srv/data/a.txt && cat /srv/data/a.txt
hello
```

The rights belong to the **filesystem**, not to the folder under it. They stay when you mount it elsewhere tomorrow.

**B5. What is under the door?** A surprise that has cost many people an evening:

```console
$ sudo umount /srv/data
$ ls /srv/data; echo "I am on the main disk" | sudo tee /srv/data/hidden.txt > /dev/null
$ sudo mount LABEL=data /srv/data; ls /srv/data
a.txt  lost+found
$ sudo umount /srv/data; ls /srv/data; sudo rm /srv/data/hidden.txt; sudo mount LABEL=data /srv/data
hidden.txt
```

The file `hidden.txt` was never gone. It lay **behind** the opened door. If a disk was not mounted one night and a program went on writing into the empty folder, the files lie there, fill the **main** disk, and nobody sees them. How to look behind the door without closing it comes in part D.

**B6. "Target is busy".**

```console
$ cd /srv/data; sudo umount /srv/data   # fails
umount: /srv/data: target is busy.
$ sudo lsof +f -- /srv/data 2>/dev/null
COMMAND  PID USER   FD   TYPE DEVICE SIZE/OFF NODE NAME
bash     348  ama  cwd    DIR  259,0     4096    2 /srv/data
sudo    1063 root  cwd    DIR  259,0     4096    2 /srv/data
sudo    1064 root  cwd    DIR  259,0     4096    2 /srv/data
lsof    1065 root  cwd    DIR  259,0     4096    2 /srv/data
lsof    1066 root  cwd    DIR  259,0     4096    2 /srv/data
$ cd ~/lil/linux/w05/disks; sudo umount /srv/data && echo closed; sudo mount LABEL=data /srv/data
closed
```

It was you, with your shell standing in the room. Never pull a disk out because "it does not want to". Look who is inside.

**Try it yourself, round 2.** A USB stick for the shop in Bo, which must also be readable on Windows. Make a file `stick.img` of 64 MB, one partition over everything, the right filesystem, the label `SALES`, and a file `prices.txt` on it. Then look who owns the file, and try `chmod 600` on it.

**One good answer:**

```console
$ truncate -s 64M stick.img; S=$(sudo losetup --find --show --partscan stick.img)
$ sudo parted -s "$S" mklabel msdos mkpart primary fat32 1MiB 100%
$ sudo mkfs.vfat -n SALES "${S}p1" > /dev/null; sudo mkdir -p /mnt/stick
$ sudo mount -o uid="$(id -u)",gid="$(id -g)" "${S}p1" /mnt/stick
$ echo "rice 450" > /mnt/stick/prices.txt; chmod 600 /mnt/stick/prices.txt; ls -l /mnt/stick
total 2
-rwxr-xr-x 1 ama ama 9 Dec 31 19:15 prices.txt
$ sudo umount /mnt/stick; sudo losetup -d "$S"
```

`vfat` knows no owners, so you name one when you mount it. `chmod` seemed to work and changed nothing. So: **no secrets on such a stick**, and no backup of a Linux system without packing it into a `tar` first.

*A good place to stop.*

### Part C. So that it stays (sitting 3)

What you mounted by hand is gone after a restart. Permanent doors stand in `/etc/fstab`.

**C1. Read it.**

```console
$ cat /etc/fstab
/dev/vda / ext4 defaults 0 1
```

| Column | Example | Means |
|---|---|---|
| 1 what | `UUID=...` | which filesystem |
| 2 where | `/srv/data` | the mount point |
| 3 kind | `ext4` | |
| 4 how | `defaults,nofail` | options with commas, **without spaces** |
| 5 | `0` | old, always 0 |
| 6 test | `2` | order of the check at the start: 1 for the main disk, 2 for others, 0 never (`xfs`: 0) |

**C2. Write yours.** Copy the file first. A mistake here can stop the machine from starting:

```console
$ sudo cp /etc/fstab /etc/fstab.before
$ U1=$(sudo blkid -s UUID -o value "${D1}p1"); U2=$(sudo blkid -s UUID -o value "${D1}p2")
$ echo "UUID=$U1 /srv/data ext4 defaults,nofail 0 2" | sudo tee -a /etc/fstab
UUID=6bf7ca42-c759-4753-a13c-d0a11ef18d82 /srv/data ext4 defaults,nofail 0 2
$ echo "UUID=$U2 /srv/archive xfs defaults,nofail,noatime 0 0" | sudo tee -a /etc/fstab
UUID=402c7b16-6e40-41c8-b979-0c6c87c0db53 /srv/archive xfs defaults,nofail,noatime 0 0
```

| Option | For |
|---|---|
| `nofail` | if the disk is missing, the machine starts all the same. **For every disk except the main one** |
| `x-systemd.device-timeout=10s` | wait ten seconds for the disk and not ninety. You will use it in C5 |
| `noatime` | do not write down each reading. Saves work |
| `ro` | only reading |
| `nosuid`, `nodev`, `noexec` | nothing on this disk can get special rights or be started. For disks to which strangers upload |

**C3. Test it before the restart.** Three steps, every time:

```console
$ sudo findmnt --verify | tail -3

0 parse errors, 0 errors, 1 warning
   [W] your fstab has been modified, but systemd still uses the old version;
       use 'systemctl daemon-reload' to reload
$ sudo umount /srv/data /srv/archive; sudo systemctl daemon-reload; sudo mount -a
$ findmnt /srv/data; findmnt /srv/archive
TARGET    SOURCE       FSTYPE OPTIONS
/srv/data /dev/loop0p1 ext4   rw,relatime
TARGET       SOURCE       FSTYPE OPTIONS
/srv/archive /dev/loop0p2 xfs    rw,noatime,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

`mount -a` mounts everything that stands in the file. If that works now, it will work at the start, too.

**C4. The restart.** Our disks are files, and a real disk is simply there at the start. A small service puts the practice disks in before the doors are opened, waits until their partitions are there, and then does the same `mount -a` as you. You do not need it for real disks:

```console
$ printf '%s\n' '[Unit]' 'Description=Put in the practice disks' 'DefaultDependencies=no' 'After=systemd-remount-fs.service systemd-udevd.service systemd-tmpfiles-setup-dev.service modprobe@loop.service' 'Wants=modprobe@loop.service' 'Before=local-fs-pre.target' 'Wants=local-fs-pre.target' '[Service]' 'Type=oneshot' 'RemainAfterExit=yes' "ExecStart=/bin/sh -c 'for f in $HOME/lil/linux/w05/disks/disk*.img; do /usr/sbin/losetup --find --partscan \"\$\$f\"; done; udevadm settle; for i in 1 2 3 4 5; do mount -a && break; sleep 1; done'" '[Install]' 'WantedBy=local-fs.target' | sudo tee /etc/systemd/system/practice-disks.service > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl enable -q practice-disks
$ sudo reboot
$ systemctl is-system-running --wait; df -hT /srv/data /srv/archive | cat; cat /srv/data/a.txt; mountpoint /srv/data && mountpoint /srv/archive
running
Filesystem     Type  Size  Used Avail Use% Mounted on
/dev/loop0p1   ext4  358M   28K  330M   1% /srv/data
/dev/loop0p2   xfs   435M   34M  402M   8% /srv/archive
hello
/srv/data is a mountpoint
/srv/archive is a mountpoint
```

They are back by themselves, and `a.txt` is still there. `is-system-running --wait` waits until the start is completely finished. You need it here: with `nofail` the machine does not wait for these disks, so for the first seconds after you sign in they may still be on their way.

**C5. Break it and repair it.** The most feared mistake in this chapter, done safely: a wrong line in `fstab`.

```console
$ cd ~/lil/linux/w05/disks
$ echo "UUID=11111111-2222-3333-4444-555555555555 /srv/ghost ext4 defaults,nofail,x-systemd.device-timeout=5s 0 2" | sudo tee -a /etc/fstab > /dev/null
$ sudo findmnt --verify 2>&1 | grep -vE '^$'
0 parse errors, 2 errors, 1 warning
/srv/ghost
   [E] unreachable on boot required target: No such file or directory
   [E] unreachable on boot required source: UUID=11111111-2222-3333-4444-555555555555
   [W] your fstab has been modified, but systemd still uses the old version;
       use 'systemctl daemon-reload' to reload
$ sudo reboot
$ systemctl is-system-running --wait; systemctl list-units --failed --no-pager --no-legend; uptime -p
running
up 1 minute
$ sudo journalctl -b -p warning --no-pager -o cat | grep -iE 'ghost|11111111' | head -3
dev-disk-by\x2duuid-11111111\x2d2222\x2d3333\x2d4444\x2d555555555555.device: Job dev-disk-by\x2duuid-11111111\x2d2222\x2d3333\x2d4444\x2d555555555555.device/start timed out.
Timed out waiting for device dev-disk-by\x2duuid-11111111\x2d2222\x2d3333\x2d4444\x2d555555555555.device - /dev/disk/by-uuid/11111111-2222-3333-4444-555555555555.
Dependency failed for systemd-fsck@dev-disk-by\x2duuid-11111111\x2d2222\x2d3333\x2d4444\x2d555555555555.service - File System Check on /dev/disk/by-uuid/11111111-2222-3333-4444-555555555555.
```

The disk does not exist, and the machine started all the same, because of `nofail`. **Without** `nofail` it would stand still now and ask for the root password on a screen in a room in Makeni. And notice: `findmnt --verify` had told you before. Take the line out again:

```console
$ sudo sed -i '/srv\/ghost/d' /etc/fstab; sudo systemctl daemon-reload; sudo findmnt --verify | tail -1
Success, no errors or warnings detected
```

> If a machine really stands still at the start: sign in as root on its own screen, `mount -o remount,rw /`, repair `/etc/fstab`, `reboot`. In a cloud, attach the disk to another machine and repair it there.

**Try it yourself, round 3.** Add 256 MB of **swap**. Swap is room on the disk to which Linux moves memory that is not used at the moment. It must be there after a restart. The commands: `fallocate -l 256M /swapfile`, rights 600, `mkswap`, `swapon`, and a line in `fstab` with the kind `swap`.

**One good answer:**

```console
$ sudo fallocate -l 256M /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile | head -1
Setting up swapspace version 1, size = 256 MiB (268431360 bytes)
$ echo "/swapfile none swap sw 0 0" | sudo tee -a /etc/fstab > /dev/null; sudo systemctl daemon-reload
$ sudo swapon -a; swapon --show; free -h | cat
NAME      TYPE SIZE USED PRIO
/swapfile file 256M   0B   -2
               total        used        free      shared  buff/cache   available
Mem:           1.4Gi       207Mi       1.2Gi       560Ki       101Mi       1.2Gi
Swap:          255Mi          0B       255Mi
```

Rights 600, because in there lies the memory of all programs, with all their secrets.

*A good place to stop.*

### Part D. Full! Six cases (sitting 4)

We fill a small disk in six ways. Each time first look with `df -h`, `df -i`, `du`, `lsof`, then name the case, then repair. **Cover the explanation.**

```console
$ cd ~/lil/linux/w05/disks; sudo chown "$USER": /srv/data
$ df -h /srv/data | cat; df -i /srv/data | cat
Filesystem      Size  Used Avail Use% Mounted on
/dev/loop0p1    358M   28K  330M   1% /srv/data
Filesystem     Inodes IUsed  IFree IUse% Mounted on
/dev/loop0p1   102144    12 102132    1% /srv/data
```

**D1. One large file.**

```console
$ head -c 250M /dev/zero > /srv/data/export-old.csv
$ df -h /srv/data | tail -1
/dev/loop0p1    358M  251M   80M  76% /srv/data
$ du -xah /srv/data 2>/dev/null | sort -rh | head -3
251M    /srv/data
250M    /srv/data/export-old.csv
16K     /srv/data/lost+found
$ rm /srv/data/export-old.csv
```

The simple case. In real life ask first **who made it**, and whether tomorrow a new one comes. Then deleting is not a repair.

**D2. Deleted, and still there.**

```console
$ (exec 9>/srv/data/service.log; head -c 200M /dev/zero >&9; exec sleep 600) &
[1] 490
$ sleep 3; rm /srv/data/service.log
$ df -h /srv/data | tail -1; sudo du -sh /srv/data
/dev/loop0p1    358M  201M  130M  61% /srv/data
24K     /srv/data
$ sudo lsof -nP +L1 /srv/data 2>/dev/null | cat
COMMAND PID USER   FD   TYPE DEVICE  SIZE/OFF NLINK NODE NAME
sleep   490  ama    9w   REG  259,0 209715200     0   13 /srv/data/service.log (deleted)
```

`df` says 200 MB are used, `du` finds nothing. **When the two disagree, somebody holds a deleted file.** `lsof` names him. Repair: restart the service, so that it lets go. If that is not possible now, empty the file through its open hand:

```console
$ P=$(sudo lsof -t +L1 /srv/data 2>/dev/null); FD=$(ls -l /proc/$P/fd | awk '/service.log/ {print $9}'); echo "process $P, hand $FD"
process 490, hand 9
$ truncate -s 0 "/proc/$P/fd/$FD"; df -h /srv/data | tail -1
/dev/loop0p1    358M   28K  330M   1% /srv/data
$ kill "$P"; wait 2>/dev/null; echo "gone"
gone
```

**D3. A million tiny files.** Here a hundred thousand are enough:

```console
$ mkdir /srv/data/session && cd /srv/data/session && seq 1 110000 | xargs -n 2000 touch 2>&1 | tail -1; cd - > /dev/null
touch: cannot touch '110000': No space left on device
$ df -h /srv/data | tail -1; df -i /srv/data | tail -1
/dev/loop0p1    358M  2.2M  328M   1% /srv/data
/dev/loop0p1   102144 102144     0  100% /srv/data
$ echo test > /srv/data/new.txt   # fails
-bash: /srv/data/new.txt: No space left on device
$ sudo du -x --inodes -d1 /srv/data 2>/dev/null | sort -rn | head -3
102135  /srv/data
102132  /srv/data/session
1       /srv/data/lost+found
```

`du --inodes` counts cards and not bytes. That finds the folder at once. Deleting so many files with `rm *` fails: the line would be too long. `find` can do it:

```console
$ find /srv/data/session -type f -delete; rmdir /srv/data/session; df -i /srv/data | tail -1
/dev/loop0p1   102144    12 102132    1% /srv/data
```

**D4. Behind the door.** Files that lie under a mount point:

```console
$ sudo umount /srv/data; sudo dd if=/dev/zero of=/srv/data/night-export bs=1M count=80 status=none; sudo mount /srv/data
$ sudo du -xsh /srv; ls /srv/data
4.0K    /srv
a.txt  lost+found
$ sudo mkdir -p /mnt/below; sudo mount --bind / /mnt/below; sudo du -sh /mnt/below/srv/data
81M     /mnt/below/srv/data
$ sudo rm /mnt/below/srv/data/night-export; sudo umount /mnt/below
```

`mount --bind / /mnt/below` shows the main disk a second time, **without** the doors that hang in it. So you look behind each of them while the business goes on.

**D5. Full for you, not for root.** ext4 keeps five percent back, so that root can still work when everything is full:

```console
$ head -c 1G /dev/zero > /srv/data/fill 2>/dev/null   # fails
$ df -h /srv/data | tail -1
/dev/loop0p1    358M  330M     0 100% /srv/data
$ echo x > /srv/data/mine.txt   # fails
-bash: echo: write error: No space left on device
$ echo x | sudo tee /srv/data/roots.txt; rm -f /srv/data/fill /srv/data/roots.txt /srv/data/mine.txt
x
$ sudo tune2fs -m 1 "$(findmnt -n -o SOURCE /srv/data)" | tail -1; df -h /srv/data | tail -1
Setting reserved blocks percentage to 1% (1021 blocks)
/dev/loop0p1    358M   28K  346M   1% /srv/data
```

On the main disk leave the reserve as it is. On a large disk with data only, one percent is enough: on 4 TB five percent are 200 GB!

**D6. Rubbish that the system makes.** On the main disk these are the usual places:

```console
$ sudo du -sh /var/log/journal /run/log/journal /var/cache/apt /var/lib/apt/lists /var/tmp 2>/dev/null
39M     /var/log/journal
0       /run/log/journal
263M    /var/cache/apt
161M    /var/lib/apt/lists
12K     /var/tmp
$ sudo apt-get clean; sudo journalctl --vacuum-size=50M 2>&1 | tail -1
Vacuuming done, freed 0B of archived journals from /var/log/journal.
```

| Place | Safe to clean? | How |
|---|---|---|
| `/var/cache/apt` | yes | `apt-get clean` |
| the journal | yes, down to a sensible size | `journalctl --vacuum-size=200M`, permanently: `SystemMaxUse=` in `journald.conf` |
| `/var/log` | never by `rm` | `logrotate`, a later chapter |
| old kernels | yes | `apt-get autoremove --purge` |
| `/var/lib` | **no.** The data of your services | |
| `/tmp`, `/var/tmp` | cleaned by the system | |

**The way, on one page:**

```text
 df -h  100%? ── no ──► df -i  100%? ── yes ─► du --inodes: which folder?
   │ yes                     │ no
   ▼                         ▼
 du -x agrees with df?     full for you, not for root? (the reserve)
   │ yes          │ no
   ▼              ▼
 largest first    lsof +L1: a deleted file that is still open?
                  nothing? mount --bind: something behind a door?
```

**Try it yourself, round 4.** Somebody else builds the fault, and you find it. Save this without reading it closely, and start it. Then find out what it did, only with the way above:

Save this as `riddle.sh`:

```bash
#!/usr/bin/env bash
# file: riddle.sh
# Builds one of three faults on /srv/data. Do not read on. Start it, and find the fault.
case ${1:-$((RANDOM % 3))} in
  0) (exec 9>/srv/data/.x; head -c 180M /dev/zero >&9; rm /srv/data/.x; exec sleep 900) & ;;
  1) mkdir -p /srv/data/a/b/.cache; (cd /srv/data/a/b/.cache && seq 1 99000 | xargs -n 2000 touch 2>/dev/null) ;;
  2) mkdir -p /srv/data/.trash; head -c 210M /dev/zero > /srv/data/.trash/video.mp4 ;;
esac
sleep 5; sync; echo "something is wrong with /srv/data"
```

**How it goes, for number 0 and number 2:**

```console
$ bash riddle.sh 0 > /dev/null; df -h /srv/data | tail -1; sudo du -sh /srv/data; sudo lsof -nP +L1 /srv/data 2>/dev/null | tail -1
/dev/loop0p1    358M  181M  166M  53% /srv/data
24K     /srv/data
sleep   648  ama    9w   REG  259,0 188743680     0   13 /srv/data/.x (deleted)
$ kill "$(sudo lsof -t +L1 /srv/data 2>/dev/null)"
$ bash riddle.sh 2; df -h /srv/data | tail -1; du -xah /srv/data 2>/dev/null | sort -rh | head -3; rm -r /srv/data/.trash
something is wrong with /srv/data
/dev/loop0p1    358M  211M  136M  61% /srv/data
211M    /srv/data/.trash
211M    /srv/data
210M    /srv/data/.trash/video.mp4
```

`ls` shows neither of them: names with a dot in front are hidden. `du -a` sees them.

### Part E. When the shelves are broken (sitting 5)

A power cut in the middle of writing, a dying disk: the list and the shelves no longer agree.

**E1. A check. Only when unmounted!** `fsck` on a mounted filesystem destroys it.

```console
$ sudo umount /srv/data; DEV=$(sudo blkid -L data); echo "$DEV"
/dev/loop0p1
$ sudo e2fsck -f "$DEV"
e2fsck 1.47.0 (5-Feb-2023)
Pass 1: Checking inodes, blocks, and sizes
Pass 2: Checking directory structure
Pass 3: Checking directory connectivity
Pass 4: Checking reference counts
Pass 5: Checking group summary information
data: 12/102144 files (0.0% non-contiguous), 10648/102144 blocks
```

Five passes, and at the end a summary. That is a healthy one.

**E2. Damage it.** We overwrite the beginning, where the most important page of all is, the **superblock**:

```console
$ sudo cp --sparse=always disk1.img disk1.copy
$ sudo dd if=/dev/zero of="$DEV" bs=1024 seek=1 count=1 conv=notrunc status=none
$ sudo mount "$DEV" /srv/data   # fails
mount: /srv/data: wrong fs type, bad option, bad superblock on /dev/loop0p1, missing codepage or helper program, or other error.
       dmesg(1) may have more information after failed mount system call.
```

That is the moment in which people format the disk and lose everything. **Don't.** The message says only: "I do not find the first page". ext4 has copies of it:

```console
$ sudo mke2fs -n -t ext4 "$DEV" 2>/dev/null | tail -2
        32768, 98304

```

`-n` means: only say what you would do. **Look at it twice before you press Enter; without `-n` it formats.** It prints where the copies are. We repair with the first, `32768` (`-B 4096` is the size of a block, the usual one):

```console
$ sudo e2fsck -y -b 32768 -B 4096 "$DEV" 2>&1 | tail -4
FIXED.

data: ***** FILE SYSTEM WAS MODIFIED *****
data: 12/102144 files (0.0% non-contiguous), 10648/102144 blocks
$ sudo mount "$DEV" /srv/data && cat /srv/data/a.txt
hello
```

Your file is there again.

**E3. The rules for a real case.**

1. **Stop writing.** Unmount, or `mount -o remount,ro`.
2. If the **disk** itself is sick, copy it first (`ddrescue`), and work on the copy. We did that with `disk1.copy`.
3. Look at the health of a real disk: `sudo apt install smartmontools`, `sudo smartctl -H /dev/sda`, and `sudo dmesg | grep -i 'i/o error'`.
4. `e2fsck -n` first: it only looks. Then `e2fsck -y`. For xfs: `xfs_repair -n`, then `xfs_repair`.
5. Look into `lost+found`.
6. A repaired filesystem is not a backup. Take the data off and find the cause.

**E4. "Read-only file system".** If ext4 finds a fault while it is working, it protects itself and allows only reading. We make that state by hand:

```console
$ sudo mount -o remount,ro /srv/data; echo x > /srv/data/x.txt   # fails
-bash: /srv/data/x.txt: Read-only file system
$ findmnt -n -o OPTIONS /srv/data; sudo mount -o remount,rw /srv/data; echo x > /srv/data/x.txt && echo "writing again"
ro,relatime
writing again
```

If the system did it by itself, **do not** simply switch back. Read `sudo dmesg | tail -20` first. The disk may be dying, and each writing makes it worse.

## Project: the disk doctor (sitting 6)

Everything from this lesson in one tool. It looks at all disks, asks the questions in the right order, and answers in plain words. It changes nothing.

Save this as `disk-doctor.sh`:

```bash
#!/usr/bin/env bash
# file: disk-doctor.sh
# Explains the state of all disks of this machine in plain words. Changes nothing.
# Usage: sudo bash disk-doctor.sh [LIMIT]      LIMIT in per cent, 85 if nothing is given
# Exit status: 0 all well, 1 something to do, 2 wrong use
set -uo pipefail
export LC_ALL=C
limit=${1:-85}
case $limit in ''|*[!0-9]*) echo "usage: disk-doctor.sh [PER CENT]" >&2; exit 2 ;; esac
[ "$(id -u)" = 0 ] || { echo "please run with sudo, otherwise I do not see everything" >&2; exit 2; }
ill=0
line() { printf '  %-7s %s\n' "$1" "$2"; }
find_it() { line "TO DO" "$1"; ill=1; }
human() { numfmt --to=iec "$1"; }

while read -r dev kind where; do
  read -r blocks used <<< "$(df -B1 --output=size,used "$where" | tail -1)"
  full=$(df --output=pcent "$where" | tail -1 | tr -dc 0-9)
  cards=$(df --output=ipcent "$where" | tail -1 | tr -dc 0-9); cards=${cards:-0}
  echo "$where  ($dev, $kind, $(human "$blocks"))"
  line "space" "$full% used, cards $cards% used"

  # Is it only for reading?
  if findmnt -n -o OPTIONS "$where" | tr ',' '\n' | grep -c -x ro > /dev/null; then
    find_it "only reading is possible. Read  dmesg | tail  before you change that"
  fi
  # Too many files?
  if [ "$cards" -ge "$limit" ]; then
    find_it "too many files, not too many bytes. Most of them are here:"
    du -x --inodes "$where" 2> /dev/null | sort -rn | awk -v top="$where" '$2 != top' | head -3 | sed 's/^/            /'
  fi
  # Deleted files that somebody still holds. Ten programs may hold the same one, so each file ($6 disk, $9 inode) counts once
  held=$(lsof -nP +L1 "$where" 2> /dev/null | awk 'NR > 1 && $7 ~ /^[0-9]+$/ && !seen[$6, $9]++ {n += $7} END {print n + 0}')
  if [ "$held" -gt $((blocks / 100)) ]; then
    find_it "$(human "$held") belong to deleted files that are still open. Restart these programs:"
    lsof -nP +L1 "$where" 2> /dev/null | awk 'NR > 1 {print "            " $1 ", process " $2}' | sort -u | head -3
  fi
  if [ "$full" -ge "$limit" ]; then
    find_it "nearly full. The largest folders and files:"
    du -xah "$where" 2> /dev/null | sort -rh | awk -v top="$where" '$2 != top' | head -4 | sed 's/^/            /'
    # Does du find as much as df says?
    seen=$(du -xsB1 "$where" 2> /dev/null | cut -f1)
    if [ $((used - seen - held)) -gt $((blocks / 20)) ]; then
      find_it "$(human $((used - seen - held))) cannot be found in any folder. Look behind the mount points:  mount --bind"
    fi
  fi
done < <(findmnt -rn -t ext2,ext3,ext4,xfs,btrfs,vfat,exfat -o SOURCE,FSTYPE,TARGET | sort -u -k1,1)

# Is every disk that should be here really here?
while read -r what where kind opts _; do
  case $what in ''|\#*) continue ;; esac
  case $kind in swap|tmpfs) continue ;; esac
  case $opts in *noauto*) continue ;; esac
  if ! findmnt -n "$where" > /dev/null; then echo "$where"; find_it "stands in /etc/fstab and is not mounted ($what)"; fi
done < /etc/fstab

echo "----"
if [ "$ill" = 0 ]; then echo "all disks are well"; else echo "something to do"; fi
exit "$ill"
```

**Test it with every fault that you can build now.** First healthy:

```console
$ shellcheck disk-doctor.sh && echo "no complaints"
no complaints
$ sudo bash disk-doctor.sh; echo "status $?"
/srv/data  (/dev/loop0p1, ext4, 358M)
  space   1% used, cards 1% used
/srv/archive  (/dev/loop0p2, xfs, 435M)
  space   8% used, cards 1% used
/  (/dev/vda, ext4, 12G)
  space   14% used, cards 4% used
----
all disks are well
status 0
```

Then ill, four times:

```console
$ sudo chown "$USER": /srv/data; head -c 320M /dev/zero > /srv/data/video.mp4; sudo bash disk-doctor.sh | sed -n '/srv\/data/,$p'; rm /srv/data/video.mp4
/srv/data  (/dev/loop0p1, ext4, 358M)
  space   93% used, cards 1% used
  TO DO   nearly full. The largest folders and files:
            321M        /srv/data/video.mp4
            16K /srv/data/lost+found
            4.0K        /srv/data/x.txt
            4.0K        /srv/data/a.txt
/srv/archive  (/dev/loop0p2, xfs, 435M)
  space   8% used, cards 1% used
/  (/dev/vda, ext4, 12G)
  space   14% used, cards 4% used
----
something to do
$ bash riddle.sh 0 > /dev/null; sudo bash disk-doctor.sh | sed -n '/srv\/data/,$p'; kill "$(sudo lsof -t +L1 /srv/data 2>/dev/null)"
/srv/data  (/dev/loop0p1, ext4, 358M)
  space   53% used, cards 1% used
  TO DO   180M belong to deleted files that are still open. Restart these programs:
            sleep, process 878
/srv/archive  (/dev/loop0p2, xfs, 435M)
  space   8% used, cards 1% used
  TO DO   180M belong to deleted files that are still open. Restart these programs:
            sleep, process 878
/  (/dev/vda, ext4, 12G)
  space   14% used, cards 4% used
  TO DO   264M belong to deleted files that are still open. Restart these programs:
            (sd-pam), process 364
            agetty, process 313
            agetty, process 322
----
something to do
$ bash riddle.sh 1 > /dev/null; sudo bash disk-doctor.sh | sed -n '/srv\/data/,$p'; find /srv/data/a -delete
/srv/data  (/dev/loop0p1, ext4, 358M)
  space   1% used, cards 97% used
  TO DO   too many files, not too many bytes. Most of them are here:
            99003       /srv/data/a
            99002       /srv/data/a/b
            99001       /srv/data/a/b/.cache
/srv/archive  (/dev/loop0p2, xfs, 435M)
  space   8% used, cards 1% used
/  (/dev/vda, ext4, 12G)
  space   14% used, cards 4% used
----
something to do
$ sudo umount /srv/archive; sudo bash disk-doctor.sh | tail -4; sudo mount /srv/archive
/srv/archive
  TO DO   stands in /etc/fstab and is not mounted (UUID=402c7b16-6e40-41c8-b979-0c6c87c0db53)
----
something to do
```

Four different faults, four different sentences. Compare that with "no space left on device".

## On your own: the second project

The shop in Bo sends a disk with 200,000 pictures of receipts each month. Build `add-disk.sh DISK LABEL FOLDER`. It does the four steps from the concept **safely**:

- it refuses if the disk has partitions, a filesystem, or is mounted. Then there may be data on it
- it shows what it will do, and asks for the **name of the disk** as confirmation, not for "y"
- partition, ext4 with enough cards for many small files, the label, `fstab` with UUID and `nofail`, mount
- running it a second time changes nothing and says so
- if a step fails, `/etc/fstab` is as before

Test it with a new file `disk2.img`. Plan two hours before you look.

## Solution

Save this as `add-disk.sh`:

```bash
#!/usr/bin/env bash
# file: add-disk.sh
# Takes a new, empty disk into use: partition, ext4, label, fstab, mount.
# Usage: sudo bash add-disk.sh DISK LABEL FOLDER      for example  /dev/sdb receipts /srv/receipts
# Exit status: 0 done or already done, 1 refused or failed, 2 wrong use
set -euo pipefail
[ $# = 3 ] || { sed -n '3,4s/^# //p' "$0" >&2; exit 2; }
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
disk=$1 label=$2 folder=$3
no() { echo "refused: $1" >&2; exit 1; }

[[ $label =~ ^[a-z0-9-]{1,16}$ ]] || no "the label may have 1 to 16 small letters, digits and -"
[[ $folder = /* ]] || no "the folder must begin with /"
if [ "$(findmnt -n -o LABEL "$folder" || true)" = "$label" ]; then echo "nothing to do: $label is already at $folder"; exit 0; fi
[ -b "$disk" ] || no "$disk is not a disk"
case $(lsblk -dno TYPE "$disk") in disk|loop) ;; *) no "$disk is not a whole disk" ;; esac
[ "$(lsblk -no NAME "$disk" | wc -l)" = 1 ] || no "$disk has partitions. There may be data on it"
if blkid -p "$disk" > /dev/null 2>&1; then no "$disk has a filesystem or a table. There may be data on it"; fi
[ -z "$(blkid -L "$label" || true)" ] || no "another disk already has the label $label"
if [ -d "$folder" ] && [ -n "$(ls -A "$folder")" ]; then no "$folder is not empty. Its files would be hidden behind the door"; fi

echo "I will use the whole disk $disk ($(lsblk -dno SIZE "$disk" | tr -d ' ')) for $folder. Everything on it will be gone."
read -r -p "Type the name of the disk to go on: " answer
[ "$answer" = "$disk" ] || no "the name was not the same"

parted -s "$disk" mklabel gpt mkpart "$label" ext4 1MiB 100%
udevadm settle
part=$(lsblk -lnpo NAME,TYPE "$disk" | awk '$2 == "part" {print $1; exit}')
[ -b "$part" ] || no "the partition did not appear"
mkfs.ext4 -q -L "$label" -i 8192 "$part"          # one card for every 8 KB: enough for many small files
uuid=$(blkid -s UUID -o value "$part")
mkdir -p "$folder"

cp -p /etc/fstab /etc/fstab.kfl-before
trap 'mv /etc/fstab.kfl-before /etc/fstab; systemctl daemon-reload; echo "failed: /etc/fstab is as before" >&2' ERR
echo "UUID=$uuid $folder ext4 defaults,nofail,noatime 0 2" >> /etc/fstab
findmnt --verify > /dev/null
systemctl daemon-reload
mount "$folder"
trap - ERR
rm /etc/fstab.kfl-before
echo "done: $(df -h --output=source,size,target "$folder" | tail -1)"
```

```console
$ shellcheck add-disk.sh && echo "no complaints"
no complaints
$ truncate -s 500M disk2.img; D2=$(sudo losetup --find --show --partscan disk2.img)
$ echo "$D2" | sudo bash add-disk.sh "$D2" receipts /srv/receipts
I will use the whole disk /dev/loop1 (500M) for /srv/receipts. Everything on it will be gone.

0 parse errors, 0 errors, 2 warnings
done: /dev/loop1p1    466M /srv/receipts
$ echo "$D2" | sudo bash add-disk.sh "$D2" receipts /srv/receipts
nothing to do: receipts is already at /srv/receipts
$ df -i /srv/receipts | cat; tail -1 /etc/fstab | cut -c1-90
Filesystem     Inodes IUsed IFree IUse% Mounted on
/dev/loop1p1    63744    11 63733    1% /srv/receipts
UUID=6862caec-2207-40cf-9e65-f64b21776e4e /srv/receipts ext4 defaults,nofail,noatime 0 2
```

Now the bad cases. They matter more:

```console
$ echo "$D2" | sudo bash add-disk.sh "$D2" photos /srv/photos   # fails
refused: /dev/loop1 has partitions. There may be data on it
$ truncate -s 100M try.img; T=$(sudo losetup --find --show try.img); echo yes | sudo bash add-disk.sh "$T" photos /srv/photos   # fails
I will use the whole disk /dev/loop2 (100M) for /srv/photos. Everything on it will be gone.
refused: the name was not the same
$ echo "$T" | sudo bash add-disk.sh "$T" photos /etc   # fails
refused: /etc is not empty. Its files would be hidden behind the door
$ sudo losetup -d "$T"; rm try.img; grep -c photos /etc/fstab   # fails
0
$ sudo reboot
$ systemctl is-system-running --wait; df -h /srv/data /srv/archive /srv/receipts | cat; mountpoint /srv/data && mountpoint /srv/archive && mountpoint /srv/receipts
running
Filesystem      Size  Used Avail Use% Mounted on
/dev/loop0p1    358M   32K  346M   1% /srv/data
/dev/loop0p2    435M   34M  402M   8% /srv/archive
/dev/loop1p1    466M   24K  431M   1% /srv/receipts
/srv/data is a mountpoint
/srv/archive is a mountpoint
/srv/receipts is a mountpoint
```

It refuses three times, `fstab` has no word about `photos`, and after a restart everything is there.

**Check yours:** Does it refuse a disk with data? Does "yes" **not** work as an answer? Is it quiet the second time? Is the UUID in `fstab`, and `nofail`? Does everything come back after a restart?

## Hand in

```console
$ cd ~/lil/linux/w05/disks; printf '%s\n' '*.img' '*.copy' > .gitignore
$ printf '%s\n' '# Disks' '' '- `disk-doctor.sh`: explains in plain words what is wrong with the disks. Changes nothing' '- `add-disk.sh`: takes a new, empty disk into use, and refuses if there may be data on it' '- `riddle.sh`: builds a fault for practice' '' 'Tested with loop devices on Ubuntu 24.04: healthy, full, too many files, deleted and open, not mounted, restart.' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add -A && git commit -qm "Disks: doctor, new disk, practice faults" && git ls-files
.gitignore
README.md
add-disk.sh
disk-doctor.sh
riddle.sh
```

Also hand in `FULL.md`: the six cases of "full" in your own words, one sentence each: how do I recognise it, what do I do?

The practice disks are needed in the next lesson. To remove everything later: `umount` the folders, take the lines out of `/etc/fstab`, `sudo systemctl disable practice-disks`, `sudo losetup -D`, delete the files.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| `No space left on device`, and `df -h` shows space | the cards are used up | `df -i`, `du --inodes` |
| you deleted much, and nothing changed | a program holds the file | `lsof +L1`, restart the program |
| `target is busy` | somebody is inside | `lsof +f -- FOLDER`, or `cd ..` |
| `wrong fs type, bad option, bad superblock` | no filesystem on it, the wrong partition, or damage | `lsblk -f`: is there a kind? Then part E |
| after the restart the disk is missing | not in `fstab` | part C |
| the machine does not start | a line in `fstab` without `nofail` | repair at the screen, see C5 |
| `Permission denied` on the new disk | it belongs to root | `chown` after mounting, not before |
| `can't read superblock` on `/dev/sda` | you named the disk and not the partition | `/dev/sda1` |

## Go deeper

**Why does a full disk hurt everything?** Services cannot write their logs, databases stop, and nobody can sign in with a graphical screen, because even that writes small files. That is why many servers keep `/var` or the data on a disk of their own: if it is full, the rest lives. You will build exactly that in the project of this chapter.

**The journal in ext4.** Before ext4 changes its list, it writes into a small diary what it is going to do. After a power cut it reads the diary and finishes the work. So you rarely need `fsck` nowadays. The diary protects the **list**, not the last lines of your file. A program that must be sure uses `fsync`, like `stockd.py` in the chapter about services.

**A disk without partitions?** It works: `mkfs.ext4 /dev/sdb`. In clouds it is common, because such a disk is easier to enlarge. Its weak point: other systems and people see "an empty disk" and offer to format it. With a table everybody sees that it is in use.

**SSDs and `fstrim`.** An SSD wants to know which blocks are free, otherwise it becomes slow. Ubuntu tells it once a week: `systemctl status fstrim.timer`.

**Where are the numbers from?** `df` asks the filesystem for its own count, in an instant. `du` walks through all folders and adds up, which takes time. Two ways to the same number: that is why their difference tells you so much.

## Check yourself

1. Name the four steps from a disk to a folder.
2. Why is `/dev/sdb1` in `fstab` a bad idea?
3. `df` says 90 percent, `du` finds only 40. Two possible reasons?
4. What does `nofail` do, and for which disk do you not use it?
5. How do you test a new line in `fstab` without a restart?
6. A service writes into a log of 9 GB. How do you free the space at once, without a restart?
7. When may you run `fsck`?
8. You want to know which folder has the most files. Which command?

**Answers.** 1: disk, partition, filesystem, mount (concept 1). 2: the name can change; use the UUID (concept 3). 3: a deleted file that is still open; files behind a mount point (D2, D4). 4: the machine starts even if the disk is missing; the main disk (C2). 5: `findmnt --verify`, then `mount -a` (C3). 6: `truncate -s 0 FILE` ("Watch it done"). 7: only when unmounted (E1). 8: `du --inodes` (D3).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** `disk-doctor.sh --short`: one line per disk, for the message of the day. *Hint: the loop stays, only `line` prints less.*
- **Medium.** A growth forecast: write `df` into a file each night, and say in how many days the disk is full. *Hint: a timer, `date +%s` and the used bytes; from the first and the last line follows the growth per day.*
- **Hard.** An encrypted practice disk with `cryptsetup luksFormat` and `luksOpen`: a fifth step between partition and filesystem. What happens at a restart, and what does that mean for a server without a screen? *Hint: practise with `disk3.img`. The passphrase must not stand in `fstab`, read `man crypttab`.*

## Quick reference

| I want | Command |
|---|---|
| all disks | `lsblk -f` |
| on which disk is this folder? | `findmnt -T FOLDER`, `df -hT FOLDER` |
| how full: bytes, cards | `df -h`, `df -i` |
| the largest things | `sudo du -xah FOLDER \| sort -rh \| head` |
| deleted and still open | `sudo lsof -nP +L1` |
| behind the doors | `sudo mount --bind / /mnt/below` |
| new disk | `parted`, `mkfs.ext4 -L`, `mount` |
| the number of a filesystem | `sudo blkid` |
| permanent | `/etc/fstab` with `UUID=`, `nofail`; `findmnt --verify`; `mount -a` |
| empty a log | `truncate -s 0 FILE` |
| check | `umount`, then `e2fsck -f` or `xfs_repair -n` |

## Workplace note

"The disk is full" is the most frequent alarm in this profession, and most people answer it with `rm`. Each year this costs somebody a database. The good answer takes five minutes: look, name the case, then act on the cause. When you explain to your team why nine deleted gigabytes did not come back, you will be the one who is asked next time, and that is how a career in operations often starts.

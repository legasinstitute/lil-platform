#!/usr/bin/env bash
# A complete Ubuntu 24.04 computer for testing lessons: its own kernel, disks, memory limits and reboots.
# It uses the same installation as tools/lab_machine.sh, inside qemu, so it needs no special hardware.
# Usage (root): tools/lab_vm.sh image | up | down     Needs: qemu-system-x86, qemu-utils, debootstrap, e2fsprogs
# Two consoles: /run/lil-vm/shell.sock is a terminal where ama is signed in, /run/lil-vm/boot.log shows the kernel.
set -euo pipefail
BASE=${LAB_BASE:-/srv/lab}; DISK=${LAB_DISK:-/srv/lab-vm}; RUN=${LAB_VM_RUN:-/run/lil-vm}
case "${1:-}" in
  image)
    [ -d "$BASE/etc" ] || { echo "Build $BASE first: tools/lab_machine.sh up" >&2; exit 2; }
    mkdir -p "$DISK"; T=$(mktemp -d -p "$DISK"); cp -a --reflink=auto "$BASE/." "$T/"
    if ! ls "$T"/boot/vmlinuz-* > /dev/null 2>&1; then
      mount --bind /proc "$T/proc"
      chroot "$T" env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends linux-image-virtual initramfs-tools > /tmp/lil-vm-kernel.log
      umount "$T/proc"
    fi
    # Like a server that was installed from the first Ubuntu 24.04 disc: the usual tools, and updates waiting to be installed.
    mount --bind /proc "$T/proc"
    chroot "$T" env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends ubuntu-minimal apt-utils gnupg \
      unattended-upgrades needrestart ufw wget software-properties-common bc zstd >> /tmp/lil-vm-kernel.log
    umount "$T/proc"; rm -f "$T/etc/apt/sources.list" "$T"/var/lib/apt/lists/*Packages* "$T"/var/lib/apt/lists/*InRelease
    printf 'Types: deb\nURIs: %s\nSuites: %s\nComponents: main universe\nSigned-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg\n\n' \
      http://archive.ubuntu.com/ubuntu/ "noble noble-updates noble-backports" http://security.ubuntu.com/ubuntu/ noble-security > "$T/etc/apt/sources.list.d/ubuntu.sources"
    sed -i 's/^MODULES=.*/MODULES=dep/; s/^update_initramfs=.*/update_initramfs=no/' "$T/etc/initramfs-tools/initramfs.conf" "$T/etc/initramfs-tools/update-initramfs.conf"   # the kernel is given from outside; this saves ten minutes for each update
    chroot "$T" sh -c "id ama > /dev/null 2>&1 || useradd -m -s /bin/bash -c 'Ama Kamara' -G sudo,adm ama
      grep -q '^ama ' /etc/sudoers || echo 'ama ALL=(ALL) NOPASSWD:ALL' >> /etc/sudoers"
    echo 'LANG=C.UTF-8' > "$T/etc/default/locale"
    echo "/dev/vda / ext4 defaults 0 1" > "$T/etc/fstab"
    mkdir -p "$T/etc/systemd/system/serial-getty@ttyS0.service.d" "$T/etc/systemd/network"
    printf '[Service]\nExecStart=\nExecStart=-/sbin/agetty --autologin ama --noclear --nohints --keep-baud 115200 %%I dumb\n' \
      > "$T/etc/systemd/system/serial-getty@ttyS0.service.d/autologin.conf"
    chroot "$T" systemctl enable -q serial-getty@ttyS0.service
    printf '[Match]\nName=en* eth*\n[Network]\nDHCP=yes\n' > "$T/etc/systemd/network/10-lab.network"
    chroot "$T" systemctl enable -q systemd-networkd.service; chroot "$T" systemctl mask -q systemd-networkd-wait-online.service
    cp -L "$T/boot/vmlinuz" "$T/boot/initrd.img" "$DISK/"
    rm -f "$DISK/root.raw"; truncate -s 12G "$DISK/root.raw"; mke2fs -q -t ext4 -L root -d "$T" "$DISK/root.raw"
    chmod -R u+w "$T"; find "$DISK" -mindepth 1 -maxdepth 1 -type d -name 'tmp.*' -exec rm -rf {} +
    echo "image ready: $DISK/root.raw" ;;
  up)
    [ -f "$DISK/root.raw" ] || "$0" image
    "$0" down; mkdir -p "$RUN"; rm -f "$RUN"/*
    qemu-img create -q -f qcow2 -b "$DISK/root.raw" -F raw "$RUN/run.qcow2"      # every run starts from a clean disk
    disks=(); for d in ${LAB_EXTRA_DISKS:-}; do n=${#disks[@]}; qemu-img create -q -f qcow2 "$RUN/extra$n.qcow2" "$d"; disks+=(-drive "file=$RUN/extra$n.qcow2,if=virtio,format=qcow2"); done
    qemu-system-x86_64 -accel tcg,thread=multi -cpu max -smp 2 -m "${LAB_MEMORY:-1536}" -display none -daemonize -pidfile "$RUN/pid" \
      -kernel "$DISK/vmlinuz" -initrd "$DISK/initrd.img" -append "root=/dev/vda rw console=ttyS1 quiet systemd.show_status=no" \
      -drive "file=$RUN/run.qcow2,if=virtio,format=qcow2,cache=unsafe" "${disks[@]}" \
      -nic "user,model=virtio-net-pci,restrict=${LAB_OFFLINE:-on}" \
      -chardev "socket,id=sh,path=$RUN/shell.sock,server=on,wait=off" -serial chardev:sh -serial "file:$RUN/boot.log"
    echo "$RUN/shell.sock" ;;
  down) if [ -s "$RUN/pid" ]; then kill "$(cat "$RUN/pid")" 2> /dev/null || true; rm -f "$RUN/pid"; sleep 1; fi ;;
  *) sed -n 2,6p "$0"; exit 2 ;;
esac

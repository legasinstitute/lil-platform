#!/usr/bin/env bash
# A clean Ubuntu 24.04 server for testing lessons, booted with systemd inside a container (needs root on Ubuntu).
# Usage: tools/lab_machine.sh up | pid | down        Needs: apt install debootstrap systemd-container
set -euo pipefail
BASE=${LAB_BASE:-/srv/lab}; RUN=${LAB_RUN:-/srv/lab-run}; PIDF=/run/lil-lab.pid
MIRROR=${LAB_MIRROR:-http://archive.ubuntu.com/ubuntu}
PKGS=systemd,systemd-sysv,dbus,sudo,man-db,manpages,less,nano,tree,plocate,git,file,procps,iproute2,util-linux,passwd,login,ca-certificates,openssh-server,cron,rsyslog,shellcheck,curl,bash-completion,lsb-release,whois,adduser,tzdata,acl,python3-minimal,python3,psmisc,lsof,strace,htop,libnss-systemd,libpam-systemd
leader() { pgrep -P "$(cat $PIDF)" -x systemd | head -1; }
case "${1:-}" in
  up)
    if [ ! -d "$BASE/etc" ]; then
      debootstrap --variant=minbase --include=$PKGS --components=main,universe noble "$BASE" "$MIRROR" > /tmp/lil-lab-build.log
      rm -f "$BASE"/etc/dpkg/dpkg.cfg.d/excludes; echo kfl-lab01 > "$BASE/etc/hostname"
      printf '127.0.0.1 localhost\n127.0.1.1 kfl-lab01\n' > "$BASE/etc/hosts"
    fi
    "$0" down; rm -rf "$RUN"; cp -a --reflink=auto "$BASE" "$RUN"      # every run starts from a clean machine
    nohup systemd-nspawn -q -b -D "$RUN" --register=no --timezone=off --keep-unit $( [ "${LAB_OFFLINE:-on}" = on ] && echo --private-network ) ${LAB_NSPAWN:-} < /dev/null > /tmp/lil-lab-boot.log 2>&1 &
    echo $! > $PIDF
    for _ in $(seq 60); do p=$(leader || true); [ -n "$p" ] && nsenter -t "$p" -a systemctl is-system-running --wait > /dev/null 2>&1 && break
      [ -n "$p" ] && nsenter -t "$p" -a systemctl is-active -q multi-user.target 2>/dev/null && break; sleep 1; done
    leader ;;
  pid) leader ;;
  down) if [ -s $PIDF ]; then p=$(leader || true); [ -n "$p" ] && kill -KILL "$p" 2>/dev/null || true; sleep 1; : > $PIDF; fi ;;
  *) sed -n 2,3p "$0"; exit 2 ;;
esac

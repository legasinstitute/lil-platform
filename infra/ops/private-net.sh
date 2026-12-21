#!/usr/bin/env bash
# Gives the Hetzner private-network interface an address with DHCP when it has none (needed on servers
# that were running before they were attached to the network). Safe to run repeatedly.
set -euo pipefail
ip -4 -o addr show | grep -q ' 10\.42\.' && exit 0
pub=$(ip route show default | awk '{print $5; exit}')
for dev in $(ls /sys/class/net); do
  case "$dev" in lo|docker*|br-*|veth*|"$pub") continue;; esac
  ip -4 -o addr show dev "$dev" | grep -q inet && continue
  cat > /etc/netplan/60-lil-private.yaml <<NP
network:
  version: 2
  ethernets:
    $dev:
      dhcp4: true
      dhcp4-overrides: {use-routes: true, use-dns: false}
NP
  chmod 600 /etc/netplan/60-lil-private.yaml
  netplan apply
  for i in $(seq 1 15); do ip -4 -o addr show dev "$dev" | grep -q ' 10\.42\.' && break; sleep 1; done
  echo "::notice title=network::private interface $dev up: $(ip -4 -o addr show dev "$dev" | awk '{print $4}')"
  exit 0
done
echo "::warning title=network::no unconfigured interface found for the private network"

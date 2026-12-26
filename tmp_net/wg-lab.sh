# file: wg-lab.sh
# Two offices joined across an untrusted network, and one remote worker. Usage: bash wg-lab.sh up|down
source ./lab.sh
D=/tmp/kfl-wg; clean; rm -rf $D; [ "${1:-up}" = down ] && exit 0
mkdir -m 700 $D; umask 077
router isp; run isp sysctl -qw net.ipv4.ip_forward=1
i=0; for s in ftn bo ama; do i=$((i+1)); router $s; wire $s wan isp $s; addr $s wan 198.51.$i.2/24; addr isp $s 198.51.$i.1/24; gw $s 198.51.$i.1; done
i=0; for s in ftn bo; do i=$((i+1)); node pc-$s; wire pc-$s eth0 $s lan; addr $s lan 10.20.$i.1/24; addr pc-$s eth0 10.20.$i.10/24; gw pc-$s 10.20.$i.1; done
for s in ftn bo ama; do wg genkey > $D/$s.key; wg pubkey < $D/$s.key > $D/$s.pub; done
peer() { echo "[Peer]"; echo "PublicKey = $(cat $D/$1.pub)"; echo "AllowedIPs = $2"; shift 2; printf '%s\n' "$@"; }
{ printf '[Interface]\nPrivateKey = %s\nListenPort = 51820\n' "$(cat $D/ftn.key)"
  peer bo "10.99.0.2/32, 10.20.2.0/24" "Endpoint = 198.51.2.2:51820"
  peer ama "10.99.0.50/32"; } > $D/ftn.conf
{ printf '[Interface]\nPrivateKey = %s\nListenPort = 51820\n' "$(cat $D/bo.key)"
  peer ftn "10.99.0.0/24, 10.20.1.0/24" "Endpoint = 198.51.1.2:51820"; } > $D/bo.conf
{ printf '[Interface]\nPrivateKey = %s\n' "$(cat $D/ama.key)"
  peer ftn "10.99.0.0/24, 10.20.1.0/24" "Endpoint = 198.51.1.2:51820" "PersistentKeepalive = 25"; } > $D/ama.conf
up() { ip -n $P$1 link add wg0 type wireguard; run $1 wg setconf wg0 $D/$1.conf; addr $1 wg0 $2; ip -n $P$1 link set wg0 mtu 1420 up; shift 2
       for r in "$@"; do ip -n $P$S route add $r dev wg0; done; }
S=ftn; up ftn 10.99.0.1/24 10.20.2.0/24
S=bo;  up bo  10.99.0.2/24 10.20.1.0/24
S=ama; up ama 10.99.0.50/24 10.20.1.0/24
say "Tests"
t() { if can "$1" "$2"; then r=reach; else r=block; fi; [ $r = $3 ] && s=ok || s=FAIL; echo "$s  $1 -> $2  $r (wanted $3)"; }
t pc-ftn 10.20.2.10 reach; t pc-bo 10.20.1.10 reach; t ama 10.20.1.10 reach; t isp 10.20.1.10 block
say "What the provider sees while the offices talk"
run isp timeout 3 tcpdump -nn -c 4 -i ftn udp port 51820 2>/dev/null & sleep 1; can pc-ftn 10.20.2.10; can pc-ftn 10.20.2.10; wait $! || true
say "What travels inside the tunnel"
run ftn timeout 3 tcpdump -nn -c 2 -i wg0 icmp 2>/dev/null & sleep 1; can pc-ftn 10.20.2.10; wait $! || true

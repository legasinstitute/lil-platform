# file: services-lab.sh
# One server gives the office its addresses and names. Usage: bash services-lab.sh up|down
source ./lab.sh
clean; rm -rf /tmp/kfl-dns; [ "${1:-up}" = down ] && exit 0
mkdir -p /tmp/kfl-dns
switch sw; for h in infra files pc1 pc2; do node $h; wire $h eth0 sw $h; port sw $h; done
ip -n ${P}files link set eth0 address 02:00:00:00:00:f1        # so the reservation below can match it
addr infra eth0 10.20.1.2/24
cat > /tmp/kfl-dns/dnsmasq.conf <<'C'
# --- DNS ---
domain=ftn.kfl.example
local=/kfl.example/                 # we answer for this zone ourselves, never ask outside
expand-hosts
no-resolv                           # do not copy the machine's own upstream servers
no-hosts
address=/portal.kfl.example/10.20.2.20
cname=www.kfl.example,portal.kfl.example
host-record=infra.ftn.kfl.example,10.20.1.2
mx-host=kfl.example,mail.kfl.example,10
txt-record=kfl.example,"v=spf1 mx -all"
ptr-record=2.1.20.10.in-addr.arpa,infra.ftn.kfl.example
# --- DHCP ---
interface=eth0
dhcp-authoritative
dhcp-range=10.20.1.100,10.20.1.199,255.255.255.0,8h
dhcp-option=option:router,10.20.1.1
dhcp-option=option:dns-server,10.20.1.2
dhcp-host=02:00:00:00:00:f1,files,10.20.1.10,infinite
dhcp-leasefile=/tmp/kfl-dns/leases
log-dhcp
log-queries
log-facility=/tmp/kfl-dns/log
C
run infra dnsmasq --conf-file=/tmp/kfl-dns/dnsmasq.conf --pid-file=/tmp/kfl-dns/pid --user=root
cat > /tmp/kfl-dns/lease.sh <<'H'
#!/bin/sh
[ "$1" = bound ] && { ip addr replace "$ip/$mask" dev "$interface"; ip route replace default via "$router"
  mkdir -p "/etc/netns/$NS"; echo "nameserver $dns" > "/etc/netns/$NS/resolv.conf"; echo "$NS got $ip/$mask, router $router, dns $dns, lease $lease s"; }
exit 0
H
chmod +x /tmp/kfl-dns/lease.sh
for h in files pc1 pc2; do NS=$P$h run $h busybox udhcpc -i eth0 -q -n -x hostname:$h -s /tmp/kfl-dns/lease.sh 2>/dev/null; done
say "Leases"; cat /tmp/kfl-dns/leases
say "Answers"; for q in "portal.kfl.example A" "www.kfl.example A" "files.ftn.kfl.example A" "pc1.ftn.kfl.example A" "kfl.example MX" "nothere.kfl.example A"; do set -- $q
  printf '%-26s %-3s %s\n' $1 $2 "$(run pc1 dig +short @10.20.1.2 $1 $2 | tr '\n' ' ')"; done

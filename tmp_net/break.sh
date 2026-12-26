# file: break.sh
# A working network that breaks on request. Usage: bash break.sh up | break [1-8] | reveal | test | down
source ./lab.sh
F=/tmp/kfl-fault
build() { clean; rm -f $F; switch sw; router r1; router r2; node pc; node srv
  wire pc eth0 sw pc; port sw pc; wire r1 lan sw r1; port sw r1; wire r1 wan r2 wan; wire r2 dc srv eth0
  addr pc eth0 10.20.1.10/24; addr r1 lan 10.20.1.1/24; addr r1 wan 10.20.0.1/30; addr r2 wan 10.20.0.2/30; addr r2 dc 10.20.2.1/24; addr srv eth0 10.20.2.20/24
  gw pc 10.20.1.1; route r1 10.20.2.0/24 10.20.0.2; route r2 10.20.1.0/24 10.20.0.1; gw srv 10.20.2.1
  mkdir -p /etc/netns/${P}pc; echo "nameserver 10.20.2.20" > /etc/netns/${P}pc/resolv.conf
  run srv dnsmasq --no-resolv --no-hosts --address=/portal.kfl.example/10.20.2.20 --pid-file= --user=root
  (cd /tmp && mkdir -p kfl-www && head -c 200000 /dev/zero > kfl-www/report.pdf && cd kfl-www && run srv python3 -m http.server 80 >/dev/null 2>&1 &) ; sleep 1; }
t() { local n=$1; shift; if "$@" >/dev/null 2>&1; then echo "ok    $n"; else echo "FAIL  $n"; fi; }
check() { t "small page by address" run pc curl -sf -m 3 http://10.20.2.20/; t "small page by name" run pc curl -sf -m 3 http://portal.kfl.example/
          t "large file" run pc curl -sf -m 4 -o /dev/null http://10.20.2.20/report.pdf; }
break_() { case $1 in
  1) ip -n ${P}pc route del default;;
  2) ip -n ${P}pc addr flush dev eth0; addr pc eth0 10.20.1.10/29;;
  3) ip -n ${P}r2 route del 10.20.1.0/24;;
  4) echo "nameserver 10.20.2.99" > /etc/netns/${P}pc/resolv.conf;;
  5) run srv nft 'table inet h { chain i { type filter hook input priority 0; tcp dport 80 drop; }; }';;
  6) ip netns pids ${P}srv | while read p; do tr '\0' ' ' < /proc/$p/cmdline | grep -q http.server && kill $p; done; true;;
  7) ip -n ${P}r1 link set wan mtu 1200; ip -n ${P}r2 link set wan mtu 1200; run r2 nft 'table inet h { chain o { type filter hook output priority 0; icmp type destination-unreachable drop; }; }';;
  8) ip -n ${P}sw link set pc down;;
  esac; echo $1 > $F; }
case "${1:-}" in
  up) build; check;;
  break) n=${2:-$((RANDOM % 8 + 1))}; build; break_ $n; echo "Ticket: 'I cannot use the portal.' Your move. (bash break.sh test shows the symptoms)";;
  test) check;;
  reveal) sed -n "s/^  $(cat $F)) /fault $(cat $F): /p" "$0";;
  down) clean; rm -rf $F /etc/netns/${P}pc /tmp/kfl-www;;
  *) echo "usage: break.sh up|break [1-8]|test|reveal|down";;
esac

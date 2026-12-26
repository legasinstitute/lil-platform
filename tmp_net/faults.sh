# file: faults.sh
# Three complaints, three captures. Usage: bash faults.sh   (writes case-a.pcap, case-b.pcap, case-c.pcap)
set -euo pipefail
[ "$(id -u)" = 0 ] || exec sudo bash "$0" "$@"
clean() { ip netns pids kfl-srv 2>/dev/null | xargs -r kill 2>/dev/null || true; for n in cli srv; do ip netns del kfl-$n 2>/dev/null || true; done; }
clean; trap clean EXIT
for n in cli srv; do ip netns add kfl-$n; ip -n kfl-$n link set lo up; done
ip link add eth0 netns kfl-cli type veth peer name eth0 netns kfl-srv
ip -n kfl-cli addr add 10.20.9.10/24 dev eth0; ip -n kfl-srv addr add 10.20.9.20/24 dev eth0
ip -n kfl-cli link set eth0 up; ip -n kfl-srv link set eth0 up
c() { ip netns exec kfl-cli "$@"; }; s() { ip netns exec kfl-srv "$@"; }
s python3 -c 'import http.server as h;h.ThreadingHTTPServer(("",80),h.SimpleHTTPRequestHandler).serve_forever()' >/dev/null 2>&1 &
s nft -f - <<'N'
table inet f { chain input { type filter hook input priority 0;
  tcp dport 8443 drop
  tcp dport 80 numgen random mod 100 < 25 drop
  }
}
N
sleep 1
record() { local f=$1; shift; ip netns exec kfl-cli tcpdump -Z root -i eth0 -U -w "$f" tcp 2>/dev/null & local p=$!; sleep 1; "$@" >/dev/null 2>&1 || true; sleep 1; kill $p; wait $p 2>/dev/null || true; chmod 644 "$f"; }
record case-a.pcap c curl -m 4 http://10.20.9.20:8080/      # "The new app says connection refused"
record case-b.pcap c curl -m 6 http://10.20.9.20:8443/      # "The portal just hangs"
record case-c.pcap c bash -c 'for i in $(seq 12); do curl -s -m 8 http://10.20.9.20/ >/dev/null || true; done'   # "The site is slow, sometimes"
ls -l case-?.pcap

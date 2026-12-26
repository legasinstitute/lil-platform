# file: path-lab.sh
# Four machines in a line: you - branch router - core router - server. Usage: bash path-lab.sh up|down
set -euo pipefail
[ "$(id -u)" = 0 ] || exec sudo bash "$0" "$@"
down() { for n in you branch core server; do ip netns del kfl-$n 2>/dev/null || true; done; }
link() { ip link add "$2" netns kfl-$1 type veth peer name "$5" netns kfl-$4
         ip -n kfl-$1 addr add $3 dev $2; ip -n kfl-$4 addr add $6 dev $5
         ip -n kfl-$1 link set $2 up;     ip -n kfl-$4 link set $5 up; }
down; [ "${1:-up}" = down ] && exit 0
for n in you branch core server; do ip netns add kfl-$n; ip -n kfl-$n link set lo up; done
link you    eth0 10.20.1.10/24  branch lan 10.20.1.1/24
link branch wan  10.20.0.1/30   core   wan 10.20.0.2/30
link core   dc   10.20.2.1/24   server eth0 10.20.2.20/24
for r in branch core; do ip netns exec kfl-$r sysctl -qw net.ipv4.ip_forward=1 net.ipv4.icmp_ratelimit=0; done
ip -n kfl-you    route add default via 10.20.1.1
ip -n kfl-branch route add 10.20.2.0/24 via 10.20.0.2
ip -n kfl-core   route add 10.20.1.0/24 via 10.20.0.1
ip -n kfl-server route add default via 10.20.2.1
echo "Ready. Work as the learner's machine with:  sudo ip netns exec kfl-you bash"

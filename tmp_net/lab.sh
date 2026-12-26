# file: lab.sh
# KFL lab helpers: a few verbs for building networks out of Linux namespaces.
set -euo pipefail
[ "$(id -u)" = 0 ] || exec sudo -E bash "$0" "$@"
P=kfl-                                    # prefix: we only ever touch our own namespaces

node()   { ip netns add "$P$1"; ip -n "$P$1" link set lo up; }
router() { node "$1"; run "$1" sysctl -qw net.ipv4.ip_forward=1; }
switch() { node "$1"; ip -n "$P$1" link add br0 type bridge; ip -n "$P$1" link set br0 up; }
wire()   { ip link add "$2" netns "$P$1" type veth peer name "$4" netns "$P$3"
           ip -n "$P$1" link set "$2" up; ip -n "$P$3" link set "$4" up; }
port()   { ip -n "$P$1" link set "$2" master br0; }        # plug an interface into a switch
addr()   { ip -n "$P$1" addr add "$3" dev "$2"; }
gw()     { ip -n "$P$1" route replace default via "$2"; }
route()  { ip -n "$P$1" route replace "$2" via "$3"; }
run()    { local n=$1; shift; ip netns exec "$P$n" "$@"; }
clean()  { local n; for n in $(ip netns list | awk '{print $1}' | grep "^$P" || true); do
             ip netns pids "$n" | xargs -r kill 2>/dev/null || true; ip netns del "$n"; done; }
can()    { run "$1" ping -c1 -W1 "$2" >/dev/null 2>&1; }   # can A reach B?
say()    { printf '\n== %s\n' "$*"; }

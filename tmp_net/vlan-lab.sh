# file: vlan-lab.sh
# Two switches, three VLANs, one tagged trunk, and a router on a stick. Usage: bash vlan-lab.sh up|down
source ./lab.sh
clean; [ "${1:-up}" = down ] && exit 0
vswitch() { node "$1"; ip -n "$P$1" link add br0 type bridge vlan_filtering 1 vlan_default_pvid 0; ip -n "$P$1" link set br0 up; }
access()  { port "$1" "$2"; run "$1" bridge vlan add dev "$2" vid "$3" pvid untagged; }   # one VLAN, no tag on the wire
trunk()   { local s=$1 d=$2; shift 2; port $s $d; for v in "$@"; do run $s bridge vlan add dev $d vid $v; done; }           # tagged
vswitch sw1; vswitch sw2; router r1
wire sw1 trunk sw2 trunk; trunk sw1 trunk 10 20 30; trunk sw2 trunk 10 20 30
wire r1 eth0 sw1 router;  trunk sw1 router 10 20 30
for v in 10 20 30; do ip -n ${P}r1 link add link eth0 name eth0.$v type vlan id $v; ip -n ${P}r1 link set eth0.$v up; addr r1 eth0.$v 10.20.$v.1/24; done
i=10
for h in "staff1 sw1 10" "staff2 sw2 10" "scanner1 sw1 20" "scanner2 sw2 20" "guest1 sw2 30"; do set -- $h; i=$((i+1))
  node "$1"; wire "$1" eth0 "$2" "$1"; access "$2" "$1" "$3"; addr "$1" eth0 "10.20.$3.$i/24"; gw "$1" "10.20.$3.1"; done
# Guests may not reach staff or warehouse. Everything else may route.
run r1 nft -f - <<'N'
table inet seg { chain forward { type filter hook forward priority 0; policy accept;
  iifname "eth0.30" oifname { "eth0.10", "eth0.20" } counter drop } }
N
check() { if can "$1" "$2"; then r=reach; else r=block; fi; [ $r = "$3" ] && s=ok || s=FAIL; echo "$s  $1 -> $2  $r (wanted $3)"; }
check staff1   10.20.10.12 reach      # same VLAN, across the trunk
check scanner1 10.20.20.14 reach
check staff1   10.20.20.13 reach      # different VLAN, through the router
check guest1   10.20.10.11 block
check guest1   10.20.30.1  reach

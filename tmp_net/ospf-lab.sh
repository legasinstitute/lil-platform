# file: ospf-lab.sh
# The same triangle, but the routers work out the routes themselves with OSPF. Usage: bash ospf-lab.sh up|down
source ./lab.sh
stop() { for r in ftn bo ken; do rm -rf /etc/frr/kfl-$r /var/run/frr/kfl-$r; done; }
clean; stop; [ "${1:-up}" = down ] && exit 0
bash ./routed-lab.sh up >/dev/null
for r in ftn bo ken; do ip -n $P$r route flush proto boot; done         # forget every static route
i=0; for r in ftn bo ken; do i=$((i+1)); N=kfl-$r; mkdir -p /etc/frr/$N /var/run/frr/$N; chown -R frr:frr /etc/frr/$N /var/run/frr/$N
  { echo "hostname $r"
    for d in $(ip -n $P$r -br link | awk '/^to-/{sub(/@.*/,"",$1); print $1}'); do
      printf 'interface %s\n ip ospf network point-to-point\n ip ospf hello-interval 1\n ip ospf dead-interval 4\n' $d; done
    printf 'router ospf\n ospf router-id 10.20.254.%s\n passive-interface lan\n network 10.20.0.0/16 area 0\n' $i
  } > /etc/frr/$N/ospfd.conf
  touch /etc/frr/$N/zebra.conf; chown frr:frr /etc/frr/$N/*
  run $r /usr/lib/frr/zebra -d -N $N -f /etc/frr/$N/zebra.conf
  run $r /usr/lib/frr/ospfd -d -N $N -f /etc/frr/$N/ospfd.conf; done
n=0; until can pc-ftn 10.20.3.10 && can pc-bo 10.20.1.10 && can pc-ken 10.20.2.10; do n=$((n+1)); [ $n -gt 40 ] && { echo "FAIL: no routes after $n tries"; exit 1; }; sleep 1; done
say "Freetown learned these routes"; ip -n ${P}ftn route show proto ospf
say "Cut the Freetown-Kenema link and time the repair"
ip -n ${P}ken link set to-ftn down; t=$(date +%s%N)
until can pc-ftn 10.20.3.10; do :; done; echo "ok  Kenema reachable again after $(( ($(date +%s%N)-t)/1000000 )) ms, now through Bo:"
run pc-ftn traceroute -n -q1 -w1 10.20.3.10 | tail -n +2

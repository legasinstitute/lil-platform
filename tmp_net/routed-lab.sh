# file: routed-lab.sh
# Freetown, Bo and Kenema: three routers in a triangle, static routes. Usage: bash routed-lab.sh up|down
source ./lab.sh
clean; [ "${1:-up}" = down ] && exit 0
for r in ftn bo ken; do router $r; run $r sysctl -qw net.ipv4.icmp_ratelimit=0; done
wire ftn to-bo  bo  to-ftn; addr ftn to-bo  10.20.255.0/31; addr bo  to-ftn 10.20.255.1/31
wire bo  to-ken ken to-bo;  addr bo  to-ken 10.20.255.2/31; addr ken to-bo  10.20.255.3/31
wire ken to-ftn ftn to-ken; addr ken to-ftn 10.20.255.4/31; addr ftn to-ken 10.20.255.5/31
i=0; for r in ftn bo ken; do i=$((i+1)); node pc-$r; wire pc-$r eth0 $r lan
  addr $r lan 10.20.$i.1/24; addr pc-$r eth0 10.20.$i.10/24; gw pc-$r 10.20.$i.1; done
route ftn 10.20.2.0/24 10.20.255.1;  route ftn 10.20.3.0/24 10.20.255.4
route bo  10.20.1.0/24 10.20.255.0;  route bo  10.20.3.0/24 10.20.255.3
route ken 10.20.1.0/24 10.20.255.5;  route ken 10.20.2.0/24 10.20.255.2
for a in ftn bo ken; do for n in 1 2 3; do can pc-$a 10.20.$n.10 && echo "ok    pc-$a -> 10.20.$n.10" || echo "FAIL  pc-$a -> 10.20.$n.10"; done; done

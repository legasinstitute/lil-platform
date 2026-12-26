cd "$(dirname "$0")"
r(){ echo; echo "######## $*"; timeout 60 "$@" >/tmp/o 2>&1 </dev/null; e=$?; grep -v Terminated /tmp/o; echo "-- exit $e"; }
r bash switch-lab.sh; r ip netns exec kfl-pc1 ping -c1 10.20.1.12; r ip netns exec kfl-sw bridge fdb show br br0; r ip netns exec kfl-pc1 ip neigh; bash switch-lab.sh down
r bash first-net.sh; r ip netns exec kfl-r1 ip route; bash first-net.sh down
r bash vlan-lab.sh; r ip netns exec kfl-sw1 bridge vlan show; ip netns exec kfl-sw1 timeout 4 tcpdump -nn -e -c2 -i trunk icmp & sleep 1; ip netns exec kfl-staff1 ping -c2 10.20.10.12 >/dev/null; wait; bash vlan-lab.sh down
r bash routed-lab.sh; r ip netns exec kfl-ftn ip route; r ip netns exec kfl-ftn ip route get 10.20.3.10; r ip netns exec kfl-pc-ftn traceroute -n -q1 10.20.3.10; ip -n kfl-ken link set to-ftn down; r ip netns exec kfl-pc-ftn ping -c2 -W1 10.20.3.10
r bash ospf-lab.sh; r vtysh -N kfl-ftn -c 'show ip ospf neighbor'; bash ospf-lab.sh down
r bash services-lab.sh; r ip netns exec kfl-pc1 python3 dnsq.py portal.kfl.example 10.20.1.2; r ip netns exec kfl-pc1 python3 dnsq.py nothere.kfl.example 10.20.1.2;  r tail -5 /tmp/kfl-dns/log; bash services-lab.sh down
r bash wg-lab.sh; r bash remote-access.sh policy; r bash remote-access.sh test; r bash remote-access.sh show; r bash remote-access.sh revoke ama; r ip netns exec kfl-ama ping -c2 -W1 10.20.1.10; r ip netns exec kfl-pc-bo ping -c1 -W1 10.20.1.10; bash wg-lab.sh down
r bash break.sh up; for i in 1 2 3 4 5 6 7 8; do r bash break.sh break $i; r bash break.sh test; r bash break.sh reveal; done; bash break.sh down
r bash path-lab.sh; cd /tmp; r ip netns exec kfl-you python3 $OLDPWD/probe.py learn 10.20.2.20; ip netns exec kfl-core tc qdisc add dev dc root netem delay 8ms 3ms loss 6%; r ip netns exec kfl-you python3 $OLDPWD/probe.py watch 10.20.2.20; cd $OLDPWD; tc -n kfl-core qdisc del dev dc root
r ip netns exec kfl-you ping -c1 -t1 10.20.2.20; bash path-lab.sh down
r bash lb-lab.sh; bash lb-lab.sh down
bash path-lab.sh; ip netns exec kfl-server python3 transport.py serve 10.20.2.20 & sleep 1; r ip netns exec kfl-you python3 transport.py send 10.20.2.20; tc -n kfl-core qdisc add dev dc root netem delay 10ms 8ms loss 10%; r ip netns exec kfl-you python3 transport.py send 10.20.2.20; bash path-lab.sh down
printf 'name,address\nx,10.0.0.1\n' > hosts.csv; r bash firewall-lab.sh; bash firewall-lab.sh down; r bash prove.sh

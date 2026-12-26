# file: remote-access.sh
# Remote access with an access list per person and proof that a revoked laptop is out. Run after: bash wg-lab.sh up
source ./lab.sh
D=/tmp/kfl-wg
case "${1:-}" in
  policy)                                            # Ama may use the order system on 443 only
    run ftn nft -f - <<'N'
table inet vpn { chain forward { type filter hook forward priority filter; policy accept;
  ct state established,related accept
  iifname "wg0" ip saddr 10.99.0.50 ip daddr 10.20.1.10 tcp dport 443 counter accept comment "ama: order system"
  iifname "wg0" ip saddr 10.99.0.50 counter drop comment "ama: nothing else" } }
N
    echo "policy loaded";;
  revoke) run ftn wg set wg0 peer "$(cat $D/$2.pub)" remove; echo "$(date -Is) revoked $2" | tee -a $D/audit.log;;
  test)
    run pc-ftn timeout 6 python3 -c "import socket
a=[socket.create_server(('',p)) for p in (443,22)]
import time; time.sleep(5)" & sleep 1
    for p in 443 22; do run ama nc -z -w1 10.20.1.10 $p && echo "ama -> $p open" || echo "ama -> $p closed"; done; wait;;
  show) run ftn wg show wg0 | sed -E 's/(peer|public key): (.{8}).*/\1: \2.../';;
  *) echo "usage: remote-access.sh policy|revoke NAME|test|show";;
esac

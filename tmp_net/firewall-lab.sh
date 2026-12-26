# file: firewall-lab.sh
# Inside, a public web server, and an outside world, with one firewall between them. Usage: bash firewall-lab.sh up|down
source ./lab.sh
clean; [ "${1:-up}" = down ] && exit 0
router fw; node pc; node web; node inet
wire pc   eth0 fw lan; addr pc   eth0 10.20.1.10/24;  addr fw lan 10.20.1.1/24;  gw pc 10.20.1.1
wire web  eth0 fw dmz; addr web  eth0 10.20.8.10/24;  addr fw dmz 10.20.8.1/24;  gw web 10.20.8.1
wire inet eth0 fw wan; addr inet eth0 203.0.113.9/24; addr fw wan 203.0.113.1/24         # the outside has no route to 10.x
for h in web inet; do (cd /tmp; run $h python3 -m http.server 80 >/dev/null 2>&1 &) ; done
run web python3 -m http.server 22 >/dev/null 2>&1 &
cat > /tmp/kfl.nft <<'N'
flush ruleset
define LAN = 10.20.1.0/24
define WEB = 10.20.8.10
table inet kfl {
  chain input {                                     # to the firewall itself
    type filter hook input priority filter; policy drop;
    ct state vmap { established : accept, related : accept, invalid : drop }
    iifname "lo" accept
    iifname "lan" ip saddr $LAN icmp type echo-request limit rate 5/second accept
    limit rate 6/minute log prefix "kfl-in-drop "
  }
  chain forward {                                   # through the firewall
    type filter hook forward priority filter; policy drop;
    ct state vmap { established : accept, related : accept, invalid : drop }
    iifname "lan" oifname "wan" ip saddr $LAN counter accept comment "staff to internet"
    iifname "lan" oifname "dmz" ip daddr $WEB tcp dport { 80, 443 } counter accept comment "staff to web"
    iifname "wan" oifname "dmz" ip daddr $WEB tcp dport { 80, 443 } counter accept comment "public to web"
    counter comment "dropped by policy"
  }
}
table ip nat {
  chain prerouting  { type nat hook prerouting  priority dstnat; iifname "wan" ip daddr 203.0.113.1 tcp dport 80 dnat to $WEB; }
  chain postrouting { type nat hook postrouting priority srcnat; oifname "wan" ip saddr 10.20.0.0/16 masquerade; }
}
N
run fw nft -c -f /tmp/kfl.nft && run fw nft -f /tmp/kfl.nft; sleep 1
web() { if run "$1" curl -s -m 2 -o /dev/null "http://$2/"; then r=open; else r=shut; fi; [ $r = "$3" ] && s=ok || s=FAIL; echo "$s  $1 -> $2  $r (wanted $3)  $4"; }
web pc   203.0.113.9    open "staff browse the internet"
web pc   10.20.8.10     open "staff reach the web server"
web pc   10.20.8.10:22  shut "but not its admin port"
web inet 203.0.113.1    open "the public reach the site through the public address"
web inet 203.0.113.1:22 shut "but nothing else"
web web  10.20.1.10     shut "a hacked web server cannot reach staff"
web web  203.0.113.9    shut "or call out"

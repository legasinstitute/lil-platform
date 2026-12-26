# file: first-net.sh
# Two offices and a router, built with your own helper library. Usage: bash first-net.sh up|down
source ./lab.sh
clean; [ "${1:-up}" = down ] && exit 0
router r1
switch sw1; wire r1 lan1 sw1 up; port sw1 up; addr r1 lan1 10.20.1.1/24
switch sw2; wire r1 lan2 sw2 up; port sw2 up; addr r1 lan2 10.20.2.1/24
for h in "ama sw1 10.20.1.10 10.20.1.1" "ben sw1 10.20.1.11 10.20.1.1" "cat sw2 10.20.2.10 10.20.2.1"; do
  set -- $h
  node "$1"; wire "$1" eth0 "$2" "$1"; port "$2" "$1"; addr "$1" eth0 "$3/24"; gw "$1" "$4"
done
for t in "ama 10.20.1.11" "ama 10.20.2.10" "cat 10.20.1.11"; do set -- $t
  can "$1" "$2" && echo "ok    $1 -> $2" || echo "FAIL  $1 -> $2"; done

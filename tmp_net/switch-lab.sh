# file: switch-lab.sh
# Three PCs on one switch. Usage: bash switch-lab.sh up|down
set -euo pipefail
[ "$(id -u)" = 0 ] || exec sudo bash "$0" "$@"
for n in pc1 pc2 pc3 sw; do ip netns del kfl-$n 2>/dev/null || true; done
[ "${1:-up}" = down ] && exit 0
ip netns add kfl-sw; ip -n kfl-sw link add br0 type bridge; ip -n kfl-sw link set br0 up
for i in 1 2 3; do
  ip netns add kfl-pc$i; ip -n kfl-pc$i link set lo up
  ip link add eth0 netns kfl-pc$i address 02:00:00:00:00:0$i type veth peer name port$i netns kfl-sw
  ip -n kfl-sw  link set port$i master br0;  ip -n kfl-sw link set port$i up
  ip -n kfl-pc$i addr add 10.20.1.1$i/24 dev eth0; ip -n kfl-pc$i link set eth0 up
done
echo "Ready: pc1 10.20.1.11, pc2 10.20.1.12, pc3 10.20.1.13"

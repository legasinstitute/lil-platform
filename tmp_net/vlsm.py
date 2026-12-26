# file: vlsm.py
"""Allocate subnets of different sizes from one block, largest first.
Usage: python3 vlsm.py 10.20.4.0/22 staff=200 warehouse=100 voice=50 servers=20 link=2"""
import ipaddress, sys

def size_for(hosts):
    """Smallest prefix with room for `hosts` devices plus the network and broadcast addresses."""
    bits = 2
    while 2 ** bits - 2 < hosts: bits += 1
    return 32 - bits

def allocate(block, needs):
    block = ipaddress.ip_network(block); cursor = int(block.network_address); plan = []
    for name, hosts in sorted(needs.items(), key=lambda kv: -kv[1]):
        prefix = size_for(hosts); step = 2 ** (32 - prefix)
        cursor = (cursor + step - 1) // step * step            # a subnet must start on a multiple of its size
        net = ipaddress.ip_network((cursor, prefix))
        if not net.subnet_of(block): raise SystemExit(f"No room for {name} ({hosts} hosts) in {block}")
        plan.append((name, hosts, net)); cursor += step
    return plan, int(block.broadcast_address) + 1 - cursor

if __name__ == "__main__":
    needs = {k: int(v) for k, v in (a.split("=") for a in sys.argv[2:])}
    plan, free = allocate(sys.argv[1], needs)
    print(f"{'name':10} {'need':>5} {'subnet':18} {'gateway':15} {'last host':15} {'usable':>6} {'spare':>5}")
    for name, hosts, net in plan:
        usable = net.num_addresses - 2
        print(f"{name:10} {hosts:5} {str(net):18} {str(net[1]):15} {str(net[-2]):15} {usable:6} {usable - hosts:5}")
    print(f"Unallocated at the end of the block: {free} addresses")

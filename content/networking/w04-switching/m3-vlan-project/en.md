---
id: m3-vlan-project
lang: en
title: "Project: a segmented virtual network with VLANs"
minutes: 240
outcomes:
  - "Explain access ports, trunks and 802.1Q tags, and see a tag on the wire."
  - "Build two switches that carry several isolated networks over one cable."
  - "Route between VLANs under control and prove what is blocked."
  - "Avoid the common VLAN security mistakes."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Separate the people from the scanners from the guests

Kenema has two switches at opposite ends of the warehouse and one cable between them. Staff, scanners and guests are all on one network. Last month a visitor's laptop scanned every device in the building.

I need three separate networks, at both ends, over that one cable. Staff may use the scanners' system. Guests may use the internet and nothing of ours. Prove both halves of that sentence.

## Concept

### A VLAN is a switch cut into pieces by configuration

Give each port a **VLAN number**, and the switch behaves as several separate switches. A broadcast in VLAN 10 never appears in VLAN 20. Machines in different VLANs cannot talk at layer 2 at all, even side by side on the same box. They need a router, and a router is a place to apply rules.

### Access ports and trunks

- An **access port** belongs to one VLAN. The computer on it knows nothing about VLANs and sends ordinary frames.
- A **trunk** carries many VLANs over one cable. So that the far switch can tell them apart, each frame gets a 4-byte **tag** (standard 802.1Q) after the source MAC: type `0x8100`, a 3-bit priority, and the 12-bit VLAN number, 1 to 4094.

The tag is added when a frame enters a trunk and removed before it leaves by an access port.

### Getting from one VLAN to another

**Router on a stick:** one cable from the switch to a router, configured as a trunk, and one virtual interface on the router for each VLAN (`eth0.10`, `eth0.20`). Simple, but all traffic between VLANs crosses that one cable twice. Larger sites use a **layer 3 switch**, which routes in hardware. The logic is the same.

### A VLAN is not a security policy

VLANs separate. They do not decide. As soon as you add a router with forwarding on, every VLAN can reach every other, exactly as before, only with one more hop. The policy is the filter on that router. Many companies have beautiful VLANs and no filter.

Rules that keep VLANs honest:

- Put unused ports in an unused VLAN and shut them.
- Do not use VLAN 1, the factory default, for anything.
- On every trunk, list the VLANs allowed. Never leave "all".
- Set the trunk's native (untagged) VLAN to an unused number, and never let an access port turn itself into a trunk. Both are used in *VLAN hopping* attacks.

## Watch it done

Aminata captures on the cable between the switches while staff1 pings staff2:

```text
$ sudo ip netns exec kfl-sw1 tcpdump -nn -e -i trunk icmp
96:97:5a:4b:ba:29 > 3a:c7:cf:c2:2a:43, ethertype 802.1Q (0x8100), length 102: vlan 10, p 0,
  ethertype IPv4 (0x0800), 10.20.10.11 > 10.20.10.12: ICMP echo request
```

"There is the tag, VLAN 10. A normal ping frame is 98 bytes. This is 102: four bytes more. Capture on staff1's own interface and the tag is gone, because the laptop never knows."

Then the test that matters:

```text
ok  staff1 -> 10.20.10.12  reach (wanted reach)
ok  scanner1 -> 10.20.20.14  reach (wanted reach)
ok  staff1 -> 10.20.20.13  reach (wanted reach)
ok  guest1 -> 10.20.10.11  block (wanted block)
ok  guest1 -> 10.20.30.1  reach (wanted reach)
```

"Two of those lines are the visitor's laptop. One says it cannot reach staff. The other says it still works. Test both, always. A network that blocks everything is also 'secure'."

## Lab

**1. Design on paper**: ports, VLANs, trunk list, addresses from your week 2 plan.

**2. Build it.**

Save this as `vlan-lab.sh`:

```bash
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
  iifname "eth0.30" oifname { "eth0.10", "eth0.20" } counter drop
  }
}
N
check() { if can "$1" "$2"; then r=reach; else r=block; fi; [ $r = "$3" ] && s=ok || s=FAIL; echo "$s  $1 -> $2  $r (wanted $3)"; }
check staff1   10.20.10.12 reach      # same VLAN, across the trunk
check scanner1 10.20.20.14 reach
check staff1   10.20.20.13 reach      # different VLAN, through the router
check guest1   10.20.10.11 block
check guest1   10.20.30.1  reach
```

**3. Read the configuration back.** `sudo ip netns exec kfl-sw1 bridge vlan show` lists each port, its VLANs, and which one is untagged. Match it with your paper.

**4. See the tag.** Capture on the trunk and on staff1's interface for the same ping. Show the difference in length and in type.

**5. Prove the isolation is real.** Remove the router's filter (`sudo ip netns exec kfl-r1 nft flush ruleset`) and run the guest test again. It now reaches staff. Write one sentence that explains to a manager why "we have VLANs" was not an answer.

**6. Make a classic mistake.** Remove VLAN 20 from one end of the trunk: `sudo ip netns exec kfl-sw2 bridge vlan del dev trunk vid 20`. Which tests fail? Which still pass? This is one of the most common faults in real networks: some VLANs work across the building and one does not.

**7. Extend.** Add a management VLAN 99 with one administrator machine. Administrators may reach every VLAN. Nobody else may reach VLAN 99. Add tests for both directions, then add a voice VLAN to your design document with the priority value it would use.

**8. Document**: a one-page port map for each switch, the VLAN table, the access rules in plain language, and the test results.

## Common mistakes

- Testing only what should work.
- Setting an address in the wrong subnet for its VLAN. The link is up and nothing works.
- Forgetting the gateway. Machines reach their own VLAN and nothing else, which looks like a trunk fault.
- Blocking guests from "10.20.10.0/24 and 10.20.20.0/24" and forgetting the VLAN added next year. Prefer a default of deny, which you will build in week 7.

## Go deeper

Twelve bits allow 4,094 VLANs. That is enough for a company and far too few for a cloud provider with a million customers. **VXLAN** answers with a 24-bit number, 16 million networks, by carrying whole Ethernet frames inside UDP between machines. The price is 50 bytes of overhead, so the MTU of the network underneath must be raised or the inside one lowered. Remember that when you meet large transfers that hang.

Inside one VLAN, machines can still attack each other. **Private VLANs** or port isolation stop guests from talking to other guests while all of them reach the gateway. On Wi-Fi the same setting is called client isolation. For Kenema's guests it should be on.

**Think it through:** a colleague puts phones and laptops in one VLAN "because the phone has a port for the laptop". How is it done properly? (The phone sends its own traffic tagged with the voice VLAN and passes the laptop's traffic untagged, so one cable carries two VLANs. The switch port is an access port with an added voice VLAN.)

## Check yourself

1. How long is the tag, and where in the frame does it sit?
2. staff1 reaches staff2 on the other switch, but scanner1 cannot reach scanner2. Where do you look first?

**Answers.** 1: 4 bytes, after the source MAC. 2: whether VLAN 20 is allowed on *both* ends of the trunk.

## Your variation

Replace the router on a stick with addresses directly on the bridges, a layer 3 switch at each end, and a routed link between them. Compare the two designs when the cable between the switches is cut.

## Workplace note

Segmentation is among the first things an auditor asks about and among the cheapest protections against ransomware spreading. Keep the test output. "Here are the flows we proved are blocked, dated last week" ends the conversation well.

# Lecture 5: The Network Layer: IP and Routing

> These notes were compiled by the HINA Association from the official Stanford CS144 course materials (handouts, lab documents, and recorded lectures); the English and Chinese versions are aligned paragraph by paragraph. Official materials © the Stanford CS144 course staff; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

In the previous lectures we stayed at the transport layer: reliable byte streams, TCP, and congestion control. This lecture moves one step down the stack. Beneath TCP segments travel IP datagrams, and this lecture answers three questions: what does an IP datagram look like, how are addresses structured, and how does a router decide the "next hop"? The link layer underneath is left to the next lecture.

We first take apart the IPv4 datagram header, then addresses, subnets, and CIDR; next, how a host obtains an address (DHCP) and how a private network shares a public address (NAT); we then focus on a router's two planes — the forwarding plane and the control plane — and work through longest-prefix match (LPM) with a concrete lookup example; finally we cover the three classic families of routing algorithms (link state, distance vector, path vector) and how the Internet organizes them hierarchically, ending in the lab for this lecture: implementing longest-prefix-match forwarding in a real IP router.

## 5.1 What the Network Layer Does

The network layer's task is to carry each IP datagram from the source host, through some number of routers along the path, to the destination host. Unlike the transport layer, the network layer provides best-effort service: no guarantee against loss, no ordering, no delay or bandwidth bounds. The stronger services are either supplied above by TCP (reliability, congestion control) or not provided at all. The network layer does the essential thing: global addressing and hop-by-hop forwarding.

To that end, every host and router takes part in two related but distinct jobs. Forwarding is the local action: when a datagram arrives, consult the local forwarding table and decide which interface to send it out of and to whom, typically in hardware at microsecond timescales. Routing is the global action: routers exchange information with routing protocols to compute and maintain those tables. The first half of this lecture is forwarding; the second half is routing.

## 5.2 The IPv4 Datagram Header

An IP datagram consists of a header and a payload. With no options, the IPv4 header is a fixed 20 bytes, with the following fields:

| Field | Bits | Meaning |
|---|---|---|
| Version | 4 | Always 4 |
| Internet Header Length (IHL) | 4 | In 4-byte units; minimum 5 (20 bytes), maximum 15 (60 bytes) |
| DSCP / ECN | 8 | Service class and explicit congestion notification |
| Total Length | 16 | Size of the whole datagram, header included; capped at 65,535 |
| Identification | 16 | Shared by all fragments of one original datagram |
| Flags | 3 | Includes Don't-Fragment (DF) and More-Fragments (MF) |
| Fragment Offset | 13 | Where this fragment's data starts within the original payload, in 8-byte units |
| Time to Live (TTL) | 8 | Decremented by each router; dropped when zero |
| Protocol | 8 | Upper-layer protocol of the payload: 6 = TCP, 17 = UDP |
| Header Checksum | 16 | One's-complement checksum over the header only |
| Source Address | 32 | IPv4 address of the sender's interface |
| Destination Address | 32 | IPv4 address of the final recipient |

The version field tells the receiver which format to parse; the header length field, counted in 4-byte units, says whether options are present and how long they are; the total length field is the size in bytes of the whole datagram, header included. IPv4 carrying both "header length + total length" instead of a single "payload length" field is one of its historical warts.

Time to Live (TTL) is IPv4's insurance against loops. If a routing loop appears through failure or misconfiguration, datagrams would circulate forever; the sender sets an initial TTL (commonly 64 or 128), each router decrements it before forwarding, and a datagram that arrived with TTL zero, or that reaches zero after the decrement, is dropped. Even in a loop, a datagram disappears after at most TTL hops.

The protocol field is the handoff note between IP and the layers above: the destination host reads it to decide who receives the payload — 6 means TCP, 17 means UDP. Its role is analogous to a port number, but it stands on the boundary between the network and transport layers; IP knows nothing of TCP's internals (sequence numbers, windows, congestion control).

Fragmentation and reassembly: the largest number of bytes a link can carry at once is the maximum transmission unit (MTU); classic Ethernet's is 1,500 bytes. If a datagram exceeds the outgoing link's MTU and the don't-fragment flag is not set, the router slices the payload into fragments: each fragment carries a copy of the 20-byte header, all sharing the same identification value; the fragment offset, counted in 8-byte units, records where this fragment's data starts within the original payload (which is why 13 offset bits suffice); the last fragment has MF=0, all others MF=1. Reassembly happens only at the final destination — routers along the way split, never join.

```
original datagram: total length 4000 bytes = header 20 + payload 3980
outgoing link MTU = 1500 bytes -> each fragment carries at most 1480 payload bytes
3980 = 1480 + 1480 + 1020

fragment 1: length 1500, id 1234, MF=1, offset 0
fragment 2: length 1500, id 1234, MF=1, offset 185   (1480 / 8)
fragment 3: length 1040, id 1234, MF=0, offset 370   (2960 / 8)
```

The header checksum covers only the header: the sender adds the header's 16-bit words with one's-complement arithmetic and stores the sum; the receiver recomputes it. Because TTL changes at every hop, every router must recompute it. It corrects nothing and encrypts nothing; IPv6 dropped the field altogether — links already have CRCs, and a per-hop checksum was judged not worth its cost.

## 5.3 IPv4 Addresses, Subnets, and CIDR

An IPv4 address is a 32-bit unsigned integer written in dotted decimal: four numbers 0–255, one per byte. Addresses belong to a host's interfaces, not to the host: a router with several interfaces has several addresses. For example, `171.67.76.46`, an interface address of the router in this lecture's lab test network, is in binary:

```
171.67.76.46 = 10101011 01000011 01001100 00101110
```

The early classful scheme split addresses into fixed network and host parts, and soon proved wasteful. The modern scheme is the subnet: an address = network prefix + host part, delimited by a subnet mask or a prefix length. For example, `171.67.76.46/24` has prefix length 24: AND-ing the address with the mask `255.255.255.0` yields the network number `171.67.76.0/24`; hosts in that network (`171.67.76.1` through `171.67.76.254`) communicate directly at the link layer, with no router in between.

Some conventions: an all-zeros host part names the network itself (`171.67.76.0`); all-ones is the directed broadcast address (`171.67.76.255`); `127.0.0.1` is the loopback address; and `10.0.0.0/8`, `172.16.0.0/12`, and `192.168.0.0/16` are the RFC 1918 private ranges, meaningful only inside an organization — the setup for NAT below.

Classless Interdomain Routing (CIDR) generalizes the prefix/length notation to the whole Internet: `a.b.c.d/L` denotes all addresses whose first L bits equal the first L bits of `a.b.c.d` — $2^{32-L}$ addresses in all. For example, `18.0.0.0/8` covers all $2^{24}$ addresses whose binary form begins `00010010`, and `143.195.0.0/17` spans $2^{15}$ addresses. The cut may fall on any bit, so blocks can be aggregated into large prefixes (compressing the global routing table) or subdivided into small ones (flexible internal allocation).

## 5.4 DHCP and NAT

When a host joins a network it needs at least four pieces of configuration: its own address and mask, the default gateway's address, and the DNS server's address. Manual configuration is error-prone and doesn't scale; the Dynamic Host Configuration Protocol (DHCP) handles it in a four-step exchange: the newcomer broadcasts a discover message, a server answers with an offer, the host broadcasts a request claiming an address, and the server acknowledges. Addresses come with a lease that must be renewed, and can be reclaimed and reassigned when the host leaves. Home routers and machine-room networks all run it.

A network does not need its own DHCP server: a router can act as a DHCP relay, converting the client's broadcast into a unicast to a remote server. The "instant IP" when you join a Wi-Fi network is this exchange (on first association).

Network Address Translation (NAT) answers a different question: let tens of private hosts share one public address. The border router rewrites each outbound datagram's source IP and port to its own public address and a free port, recording "private IP:port ↔ public IP:port" in a translation table; returning datagrams are rewritten in reverse. The 16-bit port space supports tens of thousands of concurrent flows per public address — one address can serve a household or even a campus.

NAT is among the most controversial mechanisms in the Internet's history. Supporters credit it with easing IPv4 exhaustion and shielding internal hosts from outside scans. Critics object that it breaks IP's end-to-end transparency: outside hosts cannot initiate connections to internal ones (video calls, online games, and P2P all need hole-punching or UPnP workarounds), one address no longer identifies one entity, and application protocols that embed IP addresses in their payloads still need special ALG handling. It also slows the migration to IPv6 — out of addresses? Add another layer of NAT.

## 5.5 The Router: Forwarding Plane and Control Plane

Picture a router as a specialized computer: several network interfaces (each attached to its own network, each with its own IP), a forwarding engine (a CPU or a dedicated chip), and memory holding the routing/forwarding table. On receiving a datagram it must answer two questions: which interface to send it out of, and what the IP address of the next hop is. If the destination network is directly attached, the next hop is the datagram's destination address itself.

The machinery splits into two planes. The forwarding plane (also called the data plane) performs the per-packet actions: table lookup, TTL decrement, checksum recompute, transmit — millions to hundreds of millions of packets per second, usually in hardware. The control plane makes the slow decisions: running routing protocols, exchanging information with neighbors, computing and installing the tables. The separation is clean: how the table is computed is an implementation detail, and once installed, the forwarding plane follows it. Software-defined networking (SDN) goes further and centralizes the control plane in a remote controller, reducing routers to white boxes that forward by the book.

## 5.6 Forwarding: Longest-Prefix Match

Each route in the forwarding table is a match-action rule: the prefix and prefix length together carve out a contiguous range of destination addresses; the action says, when this route matches and is chosen, which interface to send out of and which next hop to send to. The prefix is a 32-bit number and the length L ranges from 0 to 32; the L=0 prefix `0.0.0.0/0` matches every address — the default route. A route matches when the first L bits of the destination address equal the first L bits of the route prefix.

One destination may match several routes — the default route matches everything, for a start. The rule is to pick the longest prefix: longest-prefix match (LPM), the more specific rule beating the more general one; if nothing matches, the datagram is dropped. Consider this four-route table from the official lab test network:

| Prefix | Next hop |
|---|---|
| `0.0.0.0/0` | `171.67.76.1` |
| `143.195.0.0/17` | `143.195.0.1` |
| `143.195.128.0/18` | `143.195.0.1` |
| `143.195.192.0/19` | `143.195.0.1` |

Try three destinations: `143.195.200.7` matches both the default and `/19` — take `/19`, next hop `143.195.0.1`; `143.195.100.2` matches the default and `/17` (third octet 100 lies in 0–127) — take `/17`; `18.47.9.1` matches only the default, via `171.67.76.1`. Written out for `143.195.200.7`:

```
destination D = 143.195.200.7

route 0.0.0.0/0         L = 0   matches every address
route 143.195.0.0/17    L = 17  3rd octet 200 = 11001000, prefix needs 0xxxxxxx (0-127)   -> no match
route 143.195.128.0/18  L = 18  prefix needs 10xxxxxx (128-191)                            -> no match
route 143.195.192.0/19  L = 19  prefix needs 110xxxxx (192-223)                            -> match, longest
=> forward via 143.195.0.1
```

For implementation, a linear scan over the table is perfectly fine for the lab (few entries); real routers hold hundreds of thousands of entries and do LPM in constant time with hardware prefix tries or TCAMs. Matching itself is bit arithmetic: AND the destination with the mask and compare against the route prefix. One C/C++ trap: shifting a 32-bit integer by 32 bits is undefined behavior, and constructing a mask for L=0 tempts you to write exactly that — the lab's tests run under sanitizers that catch it.

## 5.7 Routing Algorithms: Link State and Distance Vector

Where do forwarding tables come from? Small networks can use statically configured routes; Internet scale demands automatic learning. The two classic families differ in "who knows what": in link state, every router eventually knows the whole topology; in distance vector, every router knows only its neighbors, and the answer is approached through neighbor-to-neighbor exchanges of distance tables.

Link state: each router periodically measures the cost of each link to its neighbors and floods that information to every other router — so everyone holds the same map of the whole network. Each router then independently runs Dijkstra's shortest-path algorithm on the map: each round, take the undecided node with the smallest tentative distance, finalize it, and relax its neighbors; the result is a shortest-path tree rooted at itself, from which the forwarding table is derived. With a priority queue, Dijkstra on a graph of $n$ nodes and $e$ edges runs in $O(n \log n + e)$. Flooding costs on the order of $O(n^2)$ messages, but convergence is fast and there is no count-to-infinity.

Distance vector: each router $x$ maintains, for each destination $y$, an estimate $D_x(y)$, the least cost via some neighbor $v$. No map is needed — just "neighbor, what does it cost you to reach y?" The engine is the Bellman-Ford equation:

$$D_x(y) = \min_{v \in N(x)} \left\{\, c(x,v) + D_v(y) \,\right\}$$

Routers run asynchronously: on receiving a neighbor's distance vector, recompute per destination with the equation; if any estimate changed, broadcast the vector to all neighbors. Good news travels fast — a cheaper link or a new destination propagates one hop per exchange. Bad news travels slowly; the classic case is count-to-infinity after a link failure:

```
topology:  A --1-- B --1-- C
before the failure:  D(A,C) = 2 via B,   D(B,C) = 1 via the direct link

link B--C breaks:  B sets D(B,C) = infinity
B hears A's old vector: D(A,C) = 2
B:  D(B,C) = c(B,A) + D(A,C) = 1 + 2 = 3   (via A -- a loop!)
A:  D(A,C) = c(A,B) + D(B,C) = 1 + 3 = 4
B:  D(B,C) = 1 + 4 = 5
A:  ... = 6
D(A,C) and D(B,C) climb 3, 4, 5, 6, ... toward infinity
```

Having lost the direct link, B copies the stale 2 from A and computes 3, then A computes 4, and so on: B's "new route" to C goes through A while A's route to C still goes through B, each citing the other, a transient loop, with the distance climbing until it reaches "infinity" (in implementations a sufficiently large number; 16 in RIP). One mitigation is poisoned reverse: if B's route to C passes through A, then B reports $D(B,C)$ as infinity to A specifically, closing the door behind it. This cures two-node loops, but loops of three or more can still count to infinity.

The two families trade off: link state needs flooding (many messages), but each router computes independently — robust and fast, and a router that miscomputes corrupts only its own table; distance vector is light on messages and computation but converges slowly, with bad news repeatedly polluted by stale information. Real protocols exist on both sides — see the Internet's actual answer next.

## 5.8 Path Vector and BGP

On the Internet, routing is half a technical problem and half a business problem. The global network belongs to tens of thousands of autonomous systems (ASes): each is a network with unified policy under a single administration, running a single internal routing protocol, identified by a globally unique AS number. ASes must cooperate (without cooperation there is no global connectivity), yet they are independent economic entities. "Shortest path" yields to "route according to policy."

Distance vector reports "my distance to d"; path vector lays out the whole path: "to reach d, I go this way." BGP's (Border Gateway Protocol) paths are AS-level sequences such as 10578, 11537, 10490, 2637. Advertising the entire path prevents loops for free — an AS that sees itself in a path rejects it — and, more importantly, puts the information policies need on the table: an operator may choose routes by who is on the path, and may decide which paths to tell which neighbors.

A BGP router plays three roles at once: eBGP exchanges routes between ASes; iBGP distributes the externally learned routes to all routers inside the AS; routing to interior destinations is the job of an interior gateway protocol (IGP, typically OSPF). BGP outside, IGP inside, meeting at the border.

When selecting a route, BGP compares these attributes in order: local preference (set by local policy, higher wins), AS path length, multiple exit discriminator (MED, a neighbor's preference, lower wins), then "hot potato" — the smallest IGP cost to the next hop, getting traffic out of the AS as quickly as possible — and finally the router ID to break ties. Note that AS path length counts the ASes along the way, which has no necessary relation to physical distance.

The business relationships between ASes come in two basic kinds. A customer pays a provider for transit: the provider carries the customer's traffic to and from the whole Internet, so the customer's routes are announced to everyone, and everyone's traffic to the customer is carried by the provider. Peering, by contrast, involves no payment and typically connects two large networks with roughly symmetric traffic: they exchange only their own and their customers' routes, carrying nothing for each other beyond that. The export policy in one sentence: announce customer routes to everyone; announce provider and peer routes only to customers. The direction of money decides the direction of routes.

## 5.9 Hierarchical Routing: The Division of Labor Between OSPF and BGP

Why not run one algorithm over the whole network? For scale: flooding hundreds of thousands of prefixes across tens of thousands of routers would swamp storage and bandwidth. For policy: ASes will not expose their internal topologies and commercial strategies to the world. The Internet's answer is hierarchy: inside an AS, an intradomain protocol (typically the link-state protocol OSPF, with very large ASes further divided into areas) delivers datagrams to the AS border; between ASes, the interdomain protocol BGP picks the next AS per commercial policy. "Optimal" inside, "policy-driven" outside — the two goals differ, and splitting the work lets each side get what it needs.

## 5.10 Hands On: The Router Lab

The lab for this lecture (official Checkpoint 6, "building an IP router") has you assemble a real forwarding IP router on top of the existing network interface, and its core is exactly §5.6's LPM in code: `add_route()` registers a "prefix/length → next hop, interface" rule in the forwarding table; for each arriving datagram, the official document requires four steps:

- search the forwarding table for all routes matching the destination address, and select the route with the longest prefix;
- if no route matches, drop the datagram;
- decrement the TTL; if it was zero on arrival, or becomes zero after the decrement, drop the datagram;
- send the datagram out the chosen interface to the chosen next hop (`interface(n)->send_datagram()`).

The official document contains a sentence worth remembering: the router never thinks about TCP, ARP, or Ethernet frames — it doesn't even know what the link layer looks like; it deals only in IP datagrams, delegating all the details of "who carries this hop" to the network interface. The subject of the next lecture — Ethernet, ARP, and switches — is precisely how to build that interface by hand (official Checkpoint 5, "down the stack"): translating IP datagrams into link-layer frames, and finding the next hop's MAC address with ARP. By then, the protocol stack you have built by hand will reach all the way from the application layer down beside the physical medium.

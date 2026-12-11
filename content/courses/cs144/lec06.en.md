# Lecture 6: The Link Layer: Ethernet, ARP, and Switches

> These notes were compiled by the HINA Association from the official Stanford CS144 course materials (handouts, lab documents, and recorded lectures); the English and Chinese versions are aligned paragraph by paragraph. Official materials © the Stanford CS144 course staff; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

The previous lecture ended by leaving an interface behind: the router deals only in IP datagrams and delegates "who carries this hop" entirely to the network interface. This lecture descends to that layer. In the words of the official lab document, the network interface is a bridge — on one side, Internet datagrams that travel the world; on the other, link-layer frames that travel one hop.

We first survey the services the link layer provides: framing, error detection, optional reliability, and arbitration of who may speak on a shared medium; we then take apart the Ethernet frame and CSMA/CD, and work through ARP, the protocol that turns IP addresses into MAC addresses; next come switches with self-learning and forwarding/filtering, the spanning tree protocol, and VLANs; we end back at the lab: implementing a complete NetworkInterface by hand.

## 6.1 Link-Layer Services

The link layer moves data across a single hop: from one host to another host (or router) on the same physical network. It does four jobs. Framing: wrap the payload in a header and a trailer marking its start and end. Error detection: discover bits flipped in transit. Optional reliability: some links acknowledge and retransmit, some do not. Medium access control: decide who gets to transmit when many stations share a wire.

Error detection is not optional: electrical noise, optical attenuation, and radio interference all flip bits. The workhorse is the Cyclic Redundancy Check (CRC): treat the bit string as a polynomial with 0/1 coefficients, divide it by an agreed generator polynomial using modulo-2 arithmetic, and append the remainder to the data; the receiver divides again, and any nonzero remainder means corruption. Compared with simple checksums, CRC is far more sensitive to burst errors; the Ethernet frame check sequence uses a 32-bit CRC. Corrupted frames are simply dropped, and recovery is left to the upper layer (usually TCP via retransmission), rather than corrected at the link.

Whether the link layer should be reliable depends on the link itself: wireless links (such as Wi-Fi) have high error rates, so link-layer acknowledgment and retransmission pay off; wired Ethernet has an extremely low error rate, does no link-layer reliability, and leaves error recovery to end-to-end TCP — echoing a recurring theme of this course: which layer provides a function is an engineering trade-off.

## 6.2 The Ethernet Frame

Ethernet evolved from a 1970s shared-coaxial-cable network into today's de facto local-area standard. A frame is a header, a payload, and a trailer, with the following fields:

| Field | Bytes | Notes |
|---|---|---|
| Preamble + start-of-frame delimiter | 8 | Seven bytes of alternating 10101010 for receiver clock sync, then 10101011 marking the frame start |
| Destination MAC address | 6 | 48 bits; `FF:FF:FF:FF:FF:FF` is the broadcast address |
| Source MAC address | 6 | Address of the sender's interface |
| Type | 2 | Payload protocol: `0x0800` = IPv4, `0x0806` = ARP |
| Payload | 46–1500 | Padded when shorter than 46 bytes |
| Frame check sequence (FCS) | 4 | 32-bit CRC |

A MAC (media access control) address is 48 bits, written as six two-digit hex numbers. It is meant to be globally unique: the first 24 bits are the vendor's OUI, the last 24 a per-device serial, burned in at the factory (though modern systems can override it in software). The essential difference from an IP address: a MAC identifies "which network card," carries no location, and never changes wherever it is plugged in; an IP address is assigned by network topology and changes when the machine moves. `FF:FF:FF:FF:FF:FF` is the broadcast address, received by every station on the segment.

The type field is the link layer's handoff note to the network layer (structurally the twin of IP's protocol field): `0x0800` means the payload is an IPv4 datagram, `0x0806` means an ARP message — the constants in the official lab code are `EthernetHeader::TYPE_IPv4` and `EthernetHeader::TYPE_ARP`. A payload shorter than 46 bytes must be padded up, because the frame has a minimum length — the next section explains why.

## 6.3 CSMA/CD and the Minimum Frame Length

Classic Ethernet is a shared medium: all stations share one collision domain and hear one another. CSMA/CD (Carrier Sense Multiple Access with Collision Detection) compresses to four steps: listen first — if the channel is busy, wait; when it is idle, start transmitting; keep listening while transmitting — detect collisions as they happen; the moment a collision is detected, abort, send a jam signal, and retry after a random backoff.

Why "listen while transmitting"? Signals take time to propagate, and the worst case is that the earliest colliding signal from the far end of the link arrives just as I finish transmitting my last bit. Reliable collision detection therefore requires the transmission to last at least one round-trip time $2\tau$, which is CSMA/CD's fundamental constraint:

$$T_{tx} \geq 2\,T_{prop}$$

A small calculation. Classic 10 Mb/s Ethernet fixes the round-trip time of the maximum network diameter at 51.2 microseconds — one slot time, the contention period: at 10 Mb/s, 51.2 µs transmits $10^7 \times 51.2 \times 10^{-6} = 512$ bits, or 64 bytes. Hence an Ethernet frame (preamble excluded) may not be shorter than 64 bytes; this also explains the 46-byte payload floor: 64 − 18 (destination 6 + source 6 + type 2 + FCS 4) = 46.

Retries after a collision use binary exponential backoff: after the k-th collision, wait a randomly chosen 0 to $2^k-1$ slot times, with the exponent capped after 10 collisions and transmission abandoned after 16. In today's switched full-duplex Ethernet each host owns a dedicated link to the switch, transmit and receive paths are separate, collisions no longer happen, and CSMA/CD has effectively retired — though its minimum frame length survives as a formatting legacy.

## 6.4 ARP: Finding a MAC for an IP

This lecture's central problem: host A must hand an IP datagram to next hop B on the same Ethernet (B may be the final destination or the default gateway). The datagram's IP header already carries B's IP address, but placing the datagram in an Ethernet frame requires B's MAC address — which A does not have. The official lab document describes what the Linux kernel does: broadcast a query "Who claims the following IP address? What's your Ethernet address?" and wait for a reply. The protocol doing this is the Address Resolution Protocol (ARP).

The flow: A broadcasts an ARP request (destination MAC = `FF:FF:FF:FF:FF:FF`) carrying an opcode (request or reply), sender IP and sender MAC, and target IP and target MAC; B receives it, sees the question is about its own IP, and unicasts an ARP reply with its MAC in the sender-MAC field; A receives the reply, records the mapping in its cache, and then sends the queued datagram as a frame:

```
A = 10.0.0.1 (aa:aa:aa:aa:aa:01)      B = 10.0.0.2 (aa:aa:aa:aa:aa:02)

1. A -> broadcast   ARP request:  who-has 10.0.0.2  tell 10.0.0.1
2. B -> A unicast   ARP reply:    10.0.0.2 is-at aa:aa:aa:aa:aa:02
3. A caches 10.0.0.2 -> aa:aa:aa:aa:aa:02, then sends the queued datagram
```

Two details deserve attention. First, an ARP request is broadcast, so every host on the segment sees it, and any of them may learn the sender's IP-to-MAC mapping on the spot — the official lab explicitly requires learning from both requests and replies. Second, the cache is what makes the protocol cheap: without it, every frame would be preceded by another broadcast ARP; with it, one resolution serves hundreds of subsequent frames.

The cache is soft state: the official lab stipulates that mappings live for 30 seconds and expire silently if not refreshed; expiry is harmless — the next time a frame must be sent, ARP simply runs again — and even after a reboot with an empty cache the protocol recovers by itself. In the other direction, ARP requests must not flood the network: the official rule requires at least five seconds between two requests for the same IP; when another datagram must be sent within those five seconds, it is queued waiting for the first request's reply; if the reply never comes (i.e., it is time to send another request), the queued datagram is dropped.

## 6.5 Switches

An Ethernet switch is a link-layer device with many ports. The early hub merely repeated incoming signals to every port, leaving the whole network one large collision domain; a switch gives each port its own collision domain, and in full duplex there are no collisions at all.

A switch's two cards: self-learning and forwarding/filtering. Self-learning: for every arriving frame, write the source MAC and its ingress port into the forwarding table (with an aging time) — the table builds itself, with no administrator configuration. Forwarding and filtering: if the destination MAC is in the table and maps to another port, forward only out that port; if it is in the table but is the ingress port itself, filter (drop) — sender and receiver are evidently on the same segment; if it is not in the table, or is the broadcast address, flood to every port except the ingress.

| Destination MAC of the arriving frame | Action |
|---|---|
| In the table, mapped to another port | Forward out that port only |
| In the table, equal to the ingress port | Filter (drop): both ends on the same segment |
| Not in the table | Flood to every port except the ingress |
| Broadcast address | Flood to every port except the ingress |

An example: the first time A sends to B, the switch has not yet learned B and floods; B's reply frame teaches the switch where B is; from then on, all traffic between A and B is forwarded precisely. Self-learning plus filtering makes switches plug-and-play, and isolating collision domains gives every port its own bandwidth — the step that took Ethernet from shared bus to star topology.

## 6.6 The Spanning Tree Protocol

Switch networks often need redundant links so that one severed link does not bring the whole network down. But redundancy that forms a loop makes broadcast frames (and any frame with an unknown destination) flood around the ring forever — a broadcast storm — while the forwarding table gets churned. We want physical redundancy without logical loops.

The idea of the Spanning Tree Protocol (STP): switches exchange special frames (bridge protocol data units, BPDUs), elect a root bridge by comparing identifiers, each switch computes its least-cost path to the root, and ports not on the tree are blocked; the logical topology is pruned into a spanning tree covering every switch, so frames cannot loop. When a link fails, the switches exchange information again, reconverge, and unblock previously blocked ports to replace the broken link. In one sentence: keep the redundancy physically, prune it logically.

## 6.7 VLANs

A physical switch can be split into several logical networks: port-based VLANs (virtual LANs) group ports so that different groups do not forward to each other and their broadcast domains are separated — as if one switch became several. Across switches, frames on `trunk` links carry an 802.1Q tag: 4 bytes inserted after the source address, containing a 12-bit VLAN ID, so that two switches agree on "which VLAN this belongs to." Campus networks commonly use it to carve an office network, a dormitory network, and a machine-room network out of one set of cabling.

## 6.8 MTU and Jumbo Frames

Ethernet's 1500-byte payload cap is where the previous lecture's MTU came from. An IP datagram exceeding the outgoing interface's MTU must be fragmented, and fragmentation has a price: fragments travel independently, and if any one of them is lost, the whole datagram fails to reassemble — which is why modern hosts prefer path MTU discovery (PMTUD), keeping datagrams at or below the smallest MTU along the path from the start and setting the don't-fragment flag, retransmitting at the source rather than fragmenting in the middle.

Jumbo frames raise the MTU to about 9,000 bytes (never formally standardized): smaller relative header overhead and fewer per-frame interrupts, popular in data centers and research backbones; the price is larger serialization delay, and mixing with standard equipment still requires fragmentation — both ends must agree.

## 6.9 Hands On: The NetworkInterface Lab

Official Checkpoint 5 ("down the stack") asks you to implement three public methods of NetworkInterface, each mapping directly onto rules from this lecture. `send_datagram()`: translate an outbound IP datagram into a frame — on an ARP cache hit, encapsulate and transmit at once; on a miss, broadcast an ARP request and queue the datagram awaiting the reply (no second request for the same IP within five seconds). `recv_frame()`: handle arriving frames — ignore frames not addressed to us (neither broadcast nor our own MAC); parse IPv4 frames and, on success, push the datagram up; for ARP frames, learn the sender's mapping (cached for 30 seconds), and if the request asks for our own IP, send a unicast ARP reply. `tick()`: let time pass and expire stale mappings.

Having written these three pieces, you complete the last missing piece of the stack: from above you receive an IP datagram and a next-hop IP; to the operating system you hand an Ethernet frame with the right MAC address. Bolt it onto the previous lecture's router and you have a device that really connects — every layer of it written by you — closing the loop on this course's goal of building a TCP/IP stack from scratch.

At this point the course's two threads merge: beneath TCP sit IP datagrams and routers, beneath IP sit Ethernet frames and MAC addresses, and ARP is the glue. Below that lies the physical layer — signals, encoding, modulation — which is another course's story.

# Lecture 1: The Internet and Packet Switching

> These notes were compiled by the HINA Association from the official Stanford CS144 course materials (handouts, lab documents, and recorded lectures); the English and Chinese versions are aligned paragraph by paragraph. Official materials © the Stanford CS144 course staff; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

This course begins with a single question: how can two computers thousands of kilometers apart reliably hand data to each other? This lecture lays out the framework for the whole course—what the Internet is built from, what it promises, and what it refuses to promise. We then look inside packet switching: store-and-forward, statistical multiplexing, the four components of delay, queueing and loss. Finally we step back to view the Internet's overall structure, and the design philosophy that threads through the entire course: the end-to-end argument.

## 1.1 The Two Ingredients of a Network: Nodes and Links

Strip away all the software, and a network has only two ingredients: **nodes** and **links**. Nodes are devices that send and receive data: the laptops and phones we call **hosts**, and the dedicated movers of data called **packet switches**—divided by layer into **routers** and **switches**. Links are the physical media that connect nodes: twisted-pair copper, coaxial cable, optical fiber, or radio waves.

A link is characterized by two parameters: its **rate** (in bits per second) and its **length** (in meters). Data does not travel in one big block; it is chopped into small parcels—**packets**—that travel independently. Each packet consists of a **header** and a **payload**, the header saying who I am and where I am going. Interconnect many networks with routers and you get an **internet**: a network of networks.

## 1.2 Best Effort: The Internet's Service Model

The Internet's network layer offers exactly one service: **best-effort** delivery of **datagrams**—each up to about 1,500 bytes, from one computer to another. "Best effort" means a datagram might be:

- lost completely;
- delivered more than once (duplicated);
- delivered after another datagram that was sent later (reordered);
- delivered with some of its bytes changed in flight (corrupted);
- delivered but truncated.

This service model is shockingly Spartan, and that is by design. The course textbook, *Computer Networking: A Systems Approach*, makes the point directly: best effort is the simplest service one can offer—no bookkeeping, no retransmission, no reordering; if delivery fails, so be it. Because it promises so little, it runs over any link technology and under any application, and when a router dies there is no "call state" to restore. The price is paid by the end systems: to turn "it probably arrived" into "it definitely arrived," the hosts must do the work themselves—precisely the subject from Lecture 3 onward.

## 1.3 Layering and Encapsulation

Complex systems are governed by layering: each layer solves one problem, serves only the layer above, and leans only on the layer below. CS144 uses the four-layer Internet model (not the seven-layer OSI model):

| Layer | Name of its PDU | Responsibility | Example protocols |
|---|---|---|---|
| Application | message | dialogue between applications | HTTP, SMTP, DNS |
| Transport | segment | process-to-process transfer | TCP, UDP |
| Network | datagram | host-to-host delivery | IP |
| Link | frame | carrying between adjacent nodes | Ethernet, Wi-Fi |

The PDUs (Protocol Data Units) in the table are the parcels each layer carries. Handoffs between layers are made by **encapsulation**: on the way down, each layer prepends its own header to the payload—the application message gains a TCP header to become a segment, then an IP header to become a datagram, then an Ethernet header and trailer to become a frame; on the way up, the receiver strips the headers layer by layer. Three key fields decide "who gets the payload after unwrapping": the TCP/UDP port number, the protocol field of the IP header, and the type field of the Ethernet frame.

Test this against a real scenario from an official exam: a host sends a packet carrying a DNS request. Examined from the outside in with a packet sniffer, four headers appear in order: Ethernet, IP, UDP, DNS; the first byte of the Ethernet payload is the IP header's version number, and the IP header's protocol field reads 17 (the number for UDP). One layer, one shell, each nested inside the last.

## 1.4 Packet Switching versus Circuit Switching

The telephone network demonstrates the other paradigm: **circuit switching**. Before you talk, a **connection** must be set up, and the network **reserves bandwidth** along the path for your call—either by taking turns in time slots (time-division multiplexing, TDM) or by splitting the frequency band (frequency-division multiplexing, FDM). During the call the circuit is entirely yours; it is released only when you hang up. Resources are guaranteed and delays are steady—but while the two parties sit in silence, the dedicated bandwidth lies idle.

**Packet switching** reserves nothing: every packet carries its own destination address and travels on its own; along the way, each switch looks up the address, picks an output, and forwards. The same switches and the same links serve whoever has a packet at the moment. For bursty traffic—web browsing is exactly "click, a burst, then silence"—this "no guarantee" is in fact the most efficient arrangement. Better still, the network keeps no per-call state: a router can reboot, and packets simply take another path.

| Aspect | Circuit switching | Packet switching |
|---|---|---|
| Before communicating | Set up an end-to-end circuit | No reservation; just send |
| Bandwidth | Reserved for the peak; idle when unused | No reservation; compete on demand |
| Switch state | Remembers every circuit | Reads only each packet's destination |
| Bursty traffic | Low utilization | Statistical multiplexing; high utilization |
| Router failure | Circuit breaks; call fails | Reroute; no state to lose |

The mechanism behind this efficiency is **statistical multiplexing**: many flows on one link burst at different times, so their aggregate rate is far flatter than the sum of their peaks, and the link's capacity is handed dynamically to whichever flow has data right now. TDM cannot do this—an idle flow still holds on to its slots. The Internet's eventual choice of packet switching was the triumph of exactly this "simple core, statistical multiplexing" design.

## 1.5 Store-and-Forward

A packet switch forwards packets in one of two ways. **Store-and-forward**: the switch receives the entire packet, verifies it, and only then begins sending it out the outgoing link. **Cut-through**: as soon as the header has arrived and the forwarding table has been consulted, the switch starts forwarding while still receiving. Internet packet switches overwhelmingly use store-and-forward: it lets the switch check the whole packet before propagating it, so a corrupted packet is stopped instead of passed along. The price: each extra hop pays a full extra transmission delay.

That price deserves our first quantitative analysis. To move a $p$-bit packet across one link of rate $r$, merely pushing the bits onto the wire takes

$$t_{\text{trans}} = \frac{p}{r}$$

—this is the **transmission delay** (also called the serialization delay). Once on the wire, the bits still must physically cover the $l$ meters of the link, at propagation speed $c$:

$$t_{\text{prop}} = \frac{l}{c}$$

This is the **propagation delay**. Light propagates through optical fiber at roughly $2 \times 10^{8}\ \mathrm{m/s}$—about 5 ms for every 1,000 km.

## 1.6 The Four Components of Delay

Passing through a switch, a packet pays four tolls; together they form the **nodal delay**:

$$t_{\text{node}} = t_{\text{proc}} + t_{\text{queue}} + \frac{p}{r} + \frac{l}{c}$$

**Processing delay**: looking up the forwarding table, checking the header—typically microseconds, and ignored in this lecture. **Queueing delay**: if the outgoing link is busy, the packet waits, and the wait depends on how congested things are—zero on an empty network, but comparable to (or larger than) transmission and propagation under load; the next section has more. The last two terms are the transmission and propagation delays from the previous section—fixed "hardware costs" that depend only on the packet length and the link parameters.

Let's practice with a problem from an official midterm. A sender reaches a receiver through one store-and-forward router: the first link has $r_1 = 10\ \mathrm{Mbit/s}$ and $l_1 = 10^{7}\ \mathrm{m}$; the second has $r_2 = 1\ \mathrm{Mbit/s}$ and $l_2 = 2 \times 10^{7}\ \mathrm{m}$; both links propagate at $c = 2 \times 10^{8}\ \mathrm{m/s}$. A packet of $p = 10\ \mathrm{kbit}$ crosses from sender to receiver on an empty network. What is the end-to-end delay?

$$\frac{p}{r_1} + \frac{p}{r_2} + \frac{l_1}{c} + \frac{l_2}{c} = 1 + 10 + 50 + 100 = 161\ \mathrm{ms}$$

Check each term: two transmission delays—$10\ \mathrm{kbit}$ at $10\ \mathrm{Mbit/s}$ is 1 ms, at $1\ \mathrm{Mbit/s}$ it is 10 ms; two propagation delays—$10^{7}$ meters and $2 \times 10^{7}$ meters, each divided by $2 \times 10^{8}\ \mathrm{m/s}$, give 50 ms and 100 ms. A timeline makes it concrete: $t = 0$, sending begins; $t = 1\ \mathrm{ms}$, the last bit leaves the sender; the first bit reaches the router at $t = 50\ \mathrm{ms}$, and the whole packet arrives by $t = 51\ \mathrm{ms}$; the router forwards it as soon as it is complete, the last bit leaves at $t = 61\ \mathrm{ms}$, arrival at the receiver begins at $t = 151\ \mathrm{ms}$, and the packet is fully there at $t = 161\ \mathrm{ms}$.

## 1.7 Queueing and Loss

Of the four components, only the queueing delay varies. A link's service rate is finite; once packets arrive faster than that, the surplus waits in a buffer and the queue grows. A packet's wait depends on "how much data is already ahead of me when I arrive"—so the same packet can see an order of magnitude more delay under congestion than on an empty network. The official slides show real measurements: the round-trip time between Stanford and Princeton (about 4,000 km) varies by roughly 50 ms, and between Stanford and Tsinghua (about 10,000 km) by roughly 200 ms. This **jitter** worsens with distance and hop count, and real-time applications such as voice and video must absorb it with their own buffering.

Queueing has limits: a switch's buffer is finite, and once it is full, the only fate for a newly arriving packet is to be **dropped**—this is **packet loss**. Loss is not an accident but the system's normal operating signal: it is how the network tells the end systems that the load on this path exceeds its capacity. The official slides offer a model you can compute by hand: a 500-bit packet arrives every second—arrival rate $10{,}000\ \mathrm{b/s}$—into an outgoing link of only $1{,}000\ \mathrm{b/s}$. In each one-second cycle, the queue fills to roughly 500 bits over the first 0.05 s, then drains for about 0.5 s; counting a busy period of about 0.55 s with an average occupancy of about 250 bits, and emptiness for the other 0.45 s, the official works out a time-averaged occupancy of about $0.55 \times 250 \approx 137.5$ bits. Note that the average arrival rate (1,000 b/s) does not exceed the departure rate—yet the bursts still queue. Congestion in packet networks is born entirely from burstiness.

## 1.8 Throughput

**Throughput** measures how much data actually reaches the destination per unit of time. A flow's throughput is decided by the slowest link on its path—the **bottleneck link**. For the two links of the previous section, $10\ \mathrm{Mbit/s}$ feeding $1\ \mathrm{Mbit/s}$, the throughput tops out at $1\ \mathrm{Mbit/s}$; the first link can idle away ninety percent of its capacity to no effect. When several flows share one bottleneck, they must divide it: equally, by weight, or first-come-first-served—each schedule embodies its own notion of fairness, which is the gateway to Lecture 6. And for interactive applications, what users feel is often not the average throughput but the **instantaneous** throughput: a video stream with a healthy one-minute average is worthless if it stalls for five seconds and then sprints to catch up.

## 1.9 The Structure of the Internet: Access, Core, and the ISP Hierarchy

Zoom out, and the global Internet falls into three rough pieces. The **access network** is the first hop that connects an end device to the network: fiber, DSL, or coax at home; the cellular network on a phone; Ethernet and Wi-Fi in dorms and campuses. The **network core** is the long-haul, high-capacity backbone woven from powerful routers and long-distance links (including submarine cables), built solely for moving data fast. Between the two lie the layered **Internet Service Providers (ISPs)**: access ISPs buy transit from regional ISPs, regional ISPs buy from the top tier-1 ISPs, and the tier-1 ISPs exchange traffic freely with one another through **peering**, often over a single wire in an Internet Exchange Point (IXP) facility. This "network of networks" has no conductor: each ISP runs only its own routers, and standard protocols do the stitching—together they make up the one and only "the Internet."

## 1.10 The End-to-End Argument

One design question runs through the whole course: which layer should a given function live in? The **end-to-end argument** (Saltzer, Reed, and Clark, 1981/1984) supplies the rule of thumb: a function that can only be implemented completely and correctly with the knowledge and participation of the end systems belongs in the end systems. Lower layers may offer a partial version as an optimization, but must not usurp the whole job. Reliable transport is the canonical example: even if every link delivered without error, packets could still be dropped when a router's queue overflows, so end-to-end correctness still requires the receiver to acknowledge and the sender to retransmit. Since the endpoints cannot escape that machinery, piling reliability into the middle is mostly redundant work.

The end-to-end argument resolves every foreshadowing this lecture has planted: why IP offers only best effort (reliability is end-to-end business—shoving it into the network only makes it more complex and fragile); why connection state lives in the two end hosts rather than in the switches along the way (a rebooted router has no state to lose; packets just take another path); why TCP lives in the host operating system rather than in the routers. "Smart edges, simple core." The next lecture starts at the edge: how the application layer lets processes on two hosts find each other, and the first network interface a programmer ever touches—the socket.

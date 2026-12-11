> This page was written by the HINA Association based on the official MIT 6.1810 Fall 2024 lab handouts (pdos.csail.mit.edu/6.828/2024/labs/) for bilingual on-campus teaching; the lab content is copyrighted by the MIT course staff and is for on-campus, non-commercial learning use only.

## Lab 6: Networking — the E1000 Driver and UDP Receive

This lab has two parts: first write a real device driver for the QEMU-emulated Intel E1000 NIC, completing both transmit and receive; then fill in the receive half of the ready-made IP/ARP stack so user processes can receive UDP datagrams. A special warning: the 2024 version replaced the older TCP-socket lab (connect/listen/accept and friends) with a UDP receive path, so most Chinese write-ups circulating online describe the old lab—different interfaces, guaranteed crashes if copied. The official 2024 page is the authority. This lab is not auto-graded on this site; you need to run the real xv6 kernel under QEMU locally.

### Lab Goal and Background

Inside QEMU, xv6 (the guest) has IP 10.0.2.15 and the host appears on the emulated LAN as 10.0.2.2; packets xv6 sends to 10.0.2.2 get delivered to the right host application—all through QEMU's "user-mode network stack" and the emulated E1000 NIC. To the driver, the E1000 is real hardware: you issue commands via memory-mapped control registers (the global variable regs points at the first one; index it like an array) and let the card move packets itself via DMA (direct memory access). Both directions rest on descriptor rings: in the transmit ring the driver records "where is the packet, how long"; in the receive ring the driver posts empty buffers, and the card DMAs arriving packets into them and then requests an interrupt. The descriptor formats are struct tx_desc and struct rx_desc, and the ring sizes are TX_RING_SIZE and RX_RING_SIZE.

The second part is the protocol stack: on this branch kernel/net.c already implements the send paths of IP, UDP, and ARP plus ARP replies; the receive half is missing—you implement ip_rx() (decide whether the packet is UDP and its port has been bound, and if so save it) and the two system calls sys_recv() and sys_bind(), so a user process can "listen on a port" for packets. recv() must sleep when no packet is waiting, using the kernel's sleep/wakeup machinery.

### Prerequisites

Read the material before touching code; site lecture notes map to the official textbook as follows:

- Chapter 5, "Interrupts and Device Drivers" (site book-06, Lecture 9): interrupts, the PLIC, and the general shape of a device driver.
- Source: kernel/e1000.c (the course's initialization code plus the transmit/receive functions you fill in), kernel/e1000_dev.h (register and flag definitions), kernel/net.c and kernel/net.h (the network stack), kernel/pci.c (finds the E1000 on the PCI bus at boot), kernel/proc.c (sleep and wakeup).
- The Intel E1000 manual (82540EM model): Chapter 2, the device overview, is essential; 3.2 covers receive and 3.3/3.4 transmit; Chapter 13 is the register reference and Chapter 14 helps you read the course's init code; skim 4.1 too. The other chapters you can skip.
- Network header formats: 14-byte ethernet header, 20-byte IP header, 8-byte UDP header; the structs all live in kernel/net.h.

### Preparation

The official course packs all nine labs as nine branches of one repository; this lab uses the net branch (the Makefile already enables QEMU's user-mode network stack and E1000 emulation, and records every packet to packets.pcap):

```bash
git fetch
git checkout net
make clean
make qemu
```

Have both debugging treasures ready: first, a second host window running python3 nettest.py txone (driving the host side while QEMU runs xv6); second, tcpdump -XXnr packets.pcap at any time to replay "what actually went on the wire". The fixed rhythm is two windows: one running make qemu inside xv6, the other running the nettest.py subcommands; inside xv6 run nettest txone, nettest rxone, nettest grade accordingly. Start with make grade and read the failure list.

### Task Breakdown

#### Subtask 1: transmit — e1000_transmit()

e1000_transmit() in kernel/e1000.c is called by kernel/net.c: its argument points at a kalloc'd buffer holding a complete ethernet frame to send. To hang the packet on the transmit ring:

- Read the E1000_TDT control register to get the index where the card expects the next descriptor.
- Check whether that descriptor has the E1000_TXD_STAT_DD bit: if not, the card has not finished the previous transmission, the ring is full, and you return -1 so the caller (which kfree's the buffer itself) knows it failed.
- If DD is set you are safe: first kfree the buffer left over from the previous transmission at that index (so you must maintain your own pointer array parallel to the ring, recording the most recent buffer per index).
- Fill the descriptor: the address field gets the packet buffer address, the length field the packet length, and the cmd field gets the flags Section 3.3 requires—EOP and RS are mandatory, or the card never sets DD.
- Update regs[E1000_TDT] = (old + 1) % TX_RING_SIZE and return 0.

Acceptance: with make qemu running xv6 in one window (run nettest txone) and python3 nettest.py txone in the other, the host side prints txone: OK; the tcpdump replay should show the outgoing UDP packet (sample excerpt):

```text
reading from file packets.pcap, link-type EN10MB (Ethernet)
21:27:31.688123 IP 10.0.2.15.2000 > 10.0.2.2.25603: UDP, length 5
        0x0000:  5255 0a00 0202 5254 0012 3456 0800 4500  RU....RT..4V..E.
        0x0010:  0021 0000 0000 6411 3ebc 0a00 020f 0a00  .!....d.>.......
        0x0020:  0202 07d0 6403 000d 0000 7478 6f6e 65    ....d.....txone
```

#### Subtask 2: receive — e1000_recv()

When the E1000 receives a packet it DMAs it into the buffer pointed at by the receive ring and requests an interrupt through the PLIC; the interrupt-handling code on the branch is already wired and calls your e1000_recv(). Its job is to poll the ring and hand new packets to the protocol stack:

- Fetch the E1000_RDT register, add one modulo RX_RING_SIZE: that is the index where the next waiting packet may sit.
- Check whether that descriptor's status has E1000_RXD_STAT_DD: if not, stop (no new packets).
- If set: call net_rx(buffer, length) to hand the packet to the stack (ARP and IP are both dispatched in there).
- Immediately kalloc a fresh buffer and re-hang it in that descriptor (the addr field), clear the status to zero, so the card can DMA there again next time.
- Update regs[E1000_RDT] to the index just processed; then loop back—the card may deliver several packets per interrupt, so never return after one.

Acceptance: run make qemu in one window and python3 nettest.py rxone in the other: QEMU first sends xv6 an ARP request, xv6's existing net.c code replies, and then the UDP packet arrives; the xv6 window should print arp_rx: received an ARP packet and ip_rx: received an IP packet; the tcpdump replay should show ARP, Request, ARP, Reply, UDP, and the payload bytes "....xyz". With both txone and rxone green, the first two make grade items pass.

#### Subtask 3: UDP receive — ip_rx(), sys_recv(), sys_bind()

UDP (User Datagram Protocol) lets processes on different hosts exchange datagrams addressed by "IP address + port number". This subtask fills in the receive half of kernel/net.c. The user-space API is already defined by the course (the kernel side of send is provided; you do not write it):

```c
int send(short sport, int dst, short dport, char *buf, int len);
int recv(short dport, int *src, short *sport, char *buf, int maxlen);
int bind(short port);
```

Semantics of the three calls: bind(port) registers the port first; only then can recv(dport, ...) ever receive packets addressed to that port—packets for unregistered ports are discarded. recv() returns the earliest waiting packet, or sleeps until one arrives (sleep/wakeup, with the chan keyed by port); it copies the packet's source IP to *src, source port to *sport, and at most maxlen bytes of payload to buf, returning the number of payload bytes (or -1 on error). send() sends to the given IP:port, with the source port sport carried along so the peer can reply. All addresses and ports are in host byte order; unbind is not required.

Implementation points:

- Build a "bound ports" table: an array of structs holding the port, the waiting queue, a lock, and a wakeup channel; each port's queue holds at most 16 packets, dropping new ones beyond that—a fuse against fast senders eating all kernel memory—and drops on one port must not affect other ports.
- ip_rx() is called by net_rx() for every IP packet: check that the IP header's ip_p says UDP and the UDP header's dport has been bound; only when both hold do you hang the buffer on the queue and wakeup the waiter; otherwise discard. The fields you need: ip_p and ip_src in the IP header, dport, sport, and ulen in the UDP header.
- Byte order: multi-byte integers in the ethernet/IP/UDP headers are in network order (big-endian) while RISC-V is little-endian, so extract fields with ntohs() (16-bit) and ntohl() (32-bit)—see how net_rx() reads the ethernet type field.
- The destination addresses of sys_recv() are user virtual addresses: use copyout() on the kernel side to copy the source IP, source port, and payload; free the packet memory after copying, and free on the drop path as well, or memory flows out and never back.
- A packet buffer contains a 14-byte ethernet header, then a 20-byte IP header, then an 8-byte UDP header, then the payload; the header structs are all in kernel/net.h—do not hand-compute offsets.

Acceptance: run make qemu in one window and execute nettest grade inside xv6, with python3 nettest.py grade in the other; the expected output (the dns item performs a real lookup of pdos.csail.mit.edu):

```text
$ nettest grade
txone: sending one packet
arp_rx: received an ARP packet
ip_rx: received an IP packet
ping0: starting
ping0: OK
ping1: starting
ping1: OK
ping2: starting
ping2: OK
ping3: starting
ping3: OK
dns: starting
DNS arecord for pdos.csail.mit.edu. is 128.52.129.126
dns: OK
```

### Grading and Submission

The grading script grade-lab-net checks the following in order (point details are up to Gradescope; for MIT students the final grade is the online one):

| Test | What it checks |
| --- | --- |
| txone | e1000_transmit hangs the descriptor and sends; host side prints txone: OK |
| rxone | e1000_recv polls and delivers; the ARP reply and UDP receive chain work |
| ping0–ping3 | UDP receive, queuing, in-order delivery, and the drop rule |
| dns | a real DNS query completes over QEMU's virtual network |
| time.txt | one integer: hours spent |

The submission flow matches the official one: commit your changes (git add the specific files, never add -A), write time.txt, then:

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab net"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

Association members do not submit to Gradescope; just keep the full make grade output. The official challenges include a software egress queue, a full ARP cache, per-core ring pairs, ICMP error reporting, hardware checksum offloads, receive-livelock control, and even "implement a minimal TCP stack and download a web page".

### Common Pitfalls and Debugging Tips

- txone passes, every ping fails: the classic case is a ring index without the modulo—the first 16 packets look fine and the ring blows up when it wraps; the ping series send enough packets to expose the off-by-one first.
- Descriptor cmd flags missing EOP and RS: the card never sets DD for you, the ring looks eternally empty or full, and transmission fails silently.
- Transmit-buffer leak: forgetting to kfree the previous buffer once DD shows up drains kalloc within a few runs; note that you must keep your own copy of the pointer—the descriptor's address belongs to the card.
- Receive forgets to re-hang a fresh buffer: the card DMAs the next packet into the buffer you are still processing, and packets "mysteriously corrupt".
- Updating E1000_RDT wrongly: it must become the index just processed; write it too early and the card reuses slots you have not read.
- Locks: the driver gets touched by multiple processes and from interrupt context, so both paths need spinlocks; keep critical sections short and never sleep while holding one.
- recv waits on the wrong chan: each port has its own channel and wakeup must be per port; otherwise concurrent pings sleep through each other's wakeups or wake the wrong waiter.
- Ports and IPs not byte-swapped: the user gets raw network-order bytes and every port comparison is wrong; use ntohs/ntohl.
- The 16-packet queue cap not implemented: a fast sender eats all kernel memory—or drops land on other ports' heads (each port's queue must be independent).
- Packets for unbound ports not discarded: the queue grows without bound; the drop path must also free the buffer.
- sys_recv dereferencing user pointers directly: xv6's kernel has no direct user mapping; you must copyout.
- Do not trust old write-ups: the old lab built a TCP socket stack with different function and test names (nettests, netcat); this page and the official 2024 page are the yardstick.
- Suggested debug order: first printf that e1000_transmit was called, then tcpdump to see whether the packet ever hit the wire; packets missing from the wire cannot be debugged inside the kernel.
- packets.pcap is re-recorded on every boot; don't diagnose this run's bug with last run's capture.

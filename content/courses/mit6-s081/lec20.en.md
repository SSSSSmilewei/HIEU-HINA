> This page was written by the Haina Association (INAA) based on the MIT 6.1810 (Fall 2024) course materials and the papers cited herein, for in-site bilingual teaching; the course and the papers are copyrighted by MIT and their original authors, and are used for non-commercial study within our school only.

## Lecture 20: Networking (Paper Reading)

Where the operating system meets the network sits an old and beautiful assumption: a packet arrives, the NIC raises an interrupt, and the kernel drops what it is doing to receive it. At low load this is right — interrupts spare the CPU from idle waiting, and events are handled as they come. But in 1996 Mogul and Ramakrishnan observed a counterintuitive phenomenon: past a certain critical load, an interrupt-driven packet-processing machine got busier and produced less, until throughput collapsed to near zero while the CPU stayed fully utilized — no deadlock, no crash; the system was "alive", but only alive to serve interrupts. This is receive livelock. This lecture reads the SIGCOMM '96 paper: it diagnosed the disease, prescribed "under high load, turn off interrupts and poll", and that prescription became today's Linux NAPI orthodoxy. Of the five reading lectures, this one sits closest to your sixth lab (the network driver).

### Paper information

| Item | Content |
| --- | --- |
| Paper | Eliminating Receive Livelock in an Interrupt-Driven Kernel |
| Authors | Jeffrey C. Mogul, K. G. Ramakrishnan (DEC Western Research Laboratory) |
| Year and venue | 1996, USENIX Technical Conference (journal version: ACM TOCS 1997) |
| Place in the course | Lecture 20 reading (networking); the platform was DEC OSF/1 on an Alpha workstation with an AMD LANCE NIC (same "DMA ring + interrupts" design as the net lab's e1000) |
| How to read | Section 3 (the livelock mechanism) and Section 6 (the redesign) are the trunk; in the figures watch three things — interrupt rate, throughput, and latency as functions of offered load |

### A section-by-section guide to the paper

The paper follows the classic problem-solving arc and reads easily, but the details deserve care. Sections 1–2 set the scene: a router/gateway on a fast link receives packets, makes a filtering decision, and forwards them; receiving is interrupt-driven. Section 3 is the pathology: it draws the causal loop of livelock — the most important four pages of the paper; trace the arrows yourself. Section 5 experimentally confirms that it really is livelock and nothing else. Section 6 is the redesign: disable interrupts, poll, and several variants of "software queue replaces hardware interrupt", with controlled experiments. Section 7 sketches extensions (multicore had not arrived, but the authors already imagine distributing polling across CPUs). The closing methodological sentence is worth copying: the principle for avoiding livelock is not "process faster" but "the system must always retain enough resources to complete the work it has already begun".

### Background: the hidden assumption of interrupt-driven receive

Interrupt-driven receive presupposes a working model: interrupts are rare events. When events are rare, "handle one as one arrives" is optimal — the CPU never spins, packets never accumulate. The driver textbook (and the textbook's Chapter 6 UART driver) is written to that model: the device signals once, the interrupt fires once, the handler runs once. The paper's testbed was typical of its day: a uniprocessor Alpha workstation running DEC OSF/1, with an AMD LANCE NIC — like the emulated e1000 of your net lab, receive and transmit both work through DMA descriptor rings, with "interrupt on every packet" and "interrupt on every completion" as the defaults. The measured workload was screend, a user-level packet filter (an embryonic firewall): the kernel hands each packet to a user program for an admit/deny decision.

### The phenomenon: receive livelock

What happens past the critical load? Follow it step by step. The packet arrival rate rises, and so does the interrupt rate; each handler run moves a packet from the NIC's DMA ring into the kernel's IP input queue and returns. Two facts matter: interrupt handlers run at higher priority than any ordinary thread; and the IP input queue has a bounded length. So when the arrival rate exceeds the rate at which the user-level filter thread drains the queue, the queue is always full and the handler drops more and more of what it moves; worse, every interrupt preempts the in-progress filtering work, so draining never completes. The causal loop closes — interrupts prevent processing; incomplete processing means more drops; drops do not reduce load (UDP-like traffic has no flow-control feedback); interrupts keep monopolizing the CPU. The throughput curve dives from its peak to near zero, while CPU utilization stays at 100%: the machine is alive, but effectively dead.

```text
low load:   packet -> IRQ -> handler moves packet to queue -> IP thread drains queue
high load:  IRQ storm -> queue full -> drops in handler -> IP thread starves
```

The point is where the dropping happens: in livelock, packets are dropped at the queue end by software that has already paid the interrupt cost — every dropped packet wastes an interrupt and a move. Meanwhile the system's real product (forwarded packets) is zero. This points at the cure: either stop letting interrupts preempt processing, or make the drops happen somewhere cheaper.

### The remedy: turn off interrupts at the peak, and poll

The paper's prescription is almost audacious in its simplicity: under high load, stop letting the device interrupt per packet; instead a kernel thread polls the NIC and moves a batch at a time. The concrete rule: the NIC's first interrupt still arrives normally, but the handler, seeing that "the queue is no longer light", disables that device's interrupts and wakes the polling thread; the polling thread drains the entire DMA ring, runs the filtering, and hands packets to the output device; only when it is done does it re-enable interrupts and go back to sleep. The two modes thus switch automatically: low load runs on interrupts (low latency, no wasted CPU), high load runs on polling (batching, no interrupt storms), and the switch is triggered by the load itself — no knobs to tune.

The companion decision is where to drop: under polling, if arrivals still exceed processing capacity, the excess is dropped by the NIC in its own buffers — the DMA ring is full and the hardware simply declines. Those drops cost zero CPU cycles, saving the "wasted interrupt plus move" entirely. The course FAQ distills the design maxim: when overloaded, discard as early as possible. One more detail about fairness: when the polling thread finishes and sleeps, the user-level screend finally gets CPU time — the system thereby keeps its capacity "to do real work", never pouring everything into receiving.

Two follow-ups from the FAQ deserve adding. First, is polling latency always worse than interrupts? It depends on how much CPU you are willing to give polling: with the machine otherwise idle and the loop spinning tight, polling latency can be lower than interrupts'; when the machine must do other work and the loop turns only rarely, interrupts win. Second, which packets should be dropped? The paper's Section 6.4 makes no explicit drop decision — when processing cannot keep up, the DMA ring stays full and the NIC drops naturally, the software never seeing those packets; an ideal router would "drop cleverly" (low-priority traffic first), but that requires CPU slack enough to look at every packet, which livelock-level load precisely denies — so "dumb early dropping" turns out to be the only workable policy under overload. Only modern NICs, with multiple DMA rings and per-traffic classification, make "dropping selectively under overload" possible again.

### Measurements and how to read them

The paper lays the before-and-after curves on the same charts; watch three things. First, throughput versus load: the interrupt-driven version avalanches to near zero past the knee (the defining evidence of livelock), while the polling version holds a plateau near its optimal processing capacity after the knee, politely refusing the excess in the form of drops. Second, where drops occur: before the fix, in the handler and the queue (CPU cost already paid); after, in the NIC (zero cost). Third, latency: at moderate load polling adds waiting, in exchange for "can still forward at all" under overload — the paper does not hide this tradeoff, and commendably charts "how low is low, how high is high". The way to read all of these matches the previous lectures: not the averages — the knee, and the shape on either side of it.

### The life of one overload

Make the paper's scenario a story you can picture. The machine forwards for a firewall on a hundred-megabit Ethernet; screend inspects every packet. At low load, a few hundred packets per second: an interrupt wakes, a packet moves, the filter thread is woken, forwarding proceeds — quiet. The drill begins and the arrival rate climbs to tens of thousands per second: interrupts run back to back, the queue nears its cap; the filter thread is preempted a dozen times per packet; the scheduler wants to give it CPU, but interrupt priority always wins. One notch higher: the queue is always full, and the handler's main occupation becomes "receive, then drop" — the machine runs at full load while the forwarding rate approaches zero; downstream, the observation is "this firewall black-holed the whole link". After the paper's redesign, rerun the drill: the first packet interrupts as usual; the handler sees the queue straining, disables interrupts, and wakes the polling thread; the polling thread moves whole batches with zero interruptions in between; packets within capacity still forward, and the excess is declined by the NIC hardware. Same arrival rate, same CPU — output returns from near zero to near capacity. That is the difference between graceful degradation and livelock: not a matter of fast or slow, but of whether the causal loop is cut.

### Three common misreadings

There are three places where this paper is easy to slide past. First, "the enemy's name is not interrupts". Interrupts are not wrong in themselves; the wrong thing is the structure "events always preempt processing": any system where "the producer can preempt the consumer without limit" has the same livelock — swap the names for disk, log, or message queue and it still holds. Second, "polling is not a free lunch". Idle polling burns CPU at low load, which is why the correct form is always "hybrid with automatic switching" — the reason NAPI has stood for twenty years is precisely that it wants both ends. Third, "a bigger queue does not solve it". A bigger queue only postpones the knee: when overloaded it means more memory, longer latency, and later drops — a higher cost per dropped packet. In modern networking that lesson has a name, bufferbloat, and its root is the same illusion that "queuing can substitute for processing".

### Comparison with xv6

The textbook's Chapter 6 UART and console driver is a minimal exemplar of "purely interrupt-driven": one character, one interrupt, into a buffer, wake a reader. Pedagogically ideal; at scale, wrong — blown up to a gigabit NIC, hundreds of thousands of interrupts per second, xv6 itself would stage the livelock. When you write the e1000 driver in the net lab, the official notes say outright "you may use interrupts or polling": now you know where that sentence comes from and what it weighs. In xv6 under qemu with traffic you inject yourself, you may never feel the livelock; read the UART driver as a "correct implementation of the wrong policy" and the lesson lands hardest.

### Legacy: from the paper to NAPI

The paper's direct descendant is Linux's NAPI (New API): a hybrid of interrupts and polling — one interrupt arrives, interrupts are disabled, polling begins (with a per-cycle budget); when the ring drains, interrupts are re-enabled — a line-for-line match of the paper's prescription, and today the default receive path for every high-speed NIC. Later engineering all added flesh to the same skeleton: interrupt moderation on the NIC side throttles interrupt frequency in hardware; multi-queue/RSS spreads receiving across per-CPU queues (each with its own NAPI loop); DPDK goes all the way to pure-polling kernel bypass. Over thirty years link speeds rose along with CPU speeds, and the paper's opening fact never changed: load always catches up with capacity, and the question is always "what does the system look like when overloaded". The answer: degrade gracefully instead of livelocking, and drop early, at the cheapest point. The principle is not about networking only — it applies to every "queue plus processing loop" you debugged in Lecture 8.

A historical footnote: both authors kept digging on this line — Mogul went on to a long career in web and network performance, and his papers became standard citations for the field. And the fact that "the paper's contribution is not a trick but a design principle" is itself a model of what a systems paper can be: a good paper hands you a causal model you can transplant, not a parameter you can only copy. Every mechanism in the course's last stretch (RCU, NAPI, KPTI) should be read that way: remember the causal loop, forget the numbers.

### Questions to think about

- Draw the causal loop of livelock: interrupts, a full queue, a starved processing thread, drops, undiminished load — how do the five feed each other?
- Why do flow-control-less protocols like UDP push a system into livelock more readily? What role does TCP's flow-control feedback play here?
- Under polling, where do drops happen? Why are they "zero cost"? Why is that better than "drops inside the interrupt handler"?
- Interrupt mode wins on latency; polling wins on stability under overload. How does NAPI's hybrid switching capture both? What triggers the switch?
- Extrapolate the Chapter 6 UART driver by character rate: at what interrupt rate would xv6 livelock? What does that explain about the net lab permitting polling?
- The polling thread sleeps and interrupts are re-enabled — a burst arrives during that window: who handles the next packet first? Can packets be lost in the gap?
- How would you translate "discard as early as possible" into the file-system setting of Lecture 15? What is the "cost" in each place?
- A reminder from the FAQ: TCP drops lead to timeouts and re-sends, and the re-sends then load the overloaded machine even further. What does that imply for "using drops as backpressure"? And how should a mix of TCP and UDP traffic be dropped?
- What new problems does multicore pose for this paper? Per-CPU queues with one NAPI each — what do they solve and what do they leave open?

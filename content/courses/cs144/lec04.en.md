# Lecture 4: TCP and Congestion Control

> These notes were compiled by the HINA Association from the official Stanford CS144 course materials (handouts, lab documents, and recorded lectures); the English and Chinese versions are aligned paragraph by paragraph. Official materials © the Stanford CS144 course staff; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

## 4.1 What TCP Provides

On top of unreliable datagrams, TCP provides a pair of bidirectional, reliable, **flow-controlled** **byte streams**—one in each direction. The sliding window, cumulative acknowledgments, and flow control of Lecture 3 are reused here as-is, and three basic rules anchor the whole design:

- One ByteStream in each direction;
- Every byte is tagged with its place in the stream; **the beginning of the stream counts as one place in sequence, and so does the end**;
- The receiver continually tells the sender the position of the next byte it still needs to reassemble, and how many more bytes beyond that it is willing to accept.

Pack this information into datagrams and you get the format of a TCP segment:

| Direction | Field | Meaning |
|---|---|---|
| Sender → receiver | seqno | Place in the stream of the first byte in the segment (sequence number) |
| Sender → receiver | SYN | Is this the beginning of the stream? |
| Sender → receiver | payload | Contents of the segment |
| Sender → receiver | FIN | Is this the end of the stream? |
| Receiver → sender | ackno | Position of the next byte needed to reassemble |
| Receiver → sender | window size | How many bytes beyond that the receiver is willing to accept |

The ackno is the left edge of the receiver's window and ackno + window size is the right edge; the sender must keep every segment entirely inside the window.

## 4.2 Connection Management: the Three-Way Handshake and Teardown

A byte stream is a stateful service: the two peers must first align their state (each one's starting point, each other's windows)—that is the **connection**. It is established with a **three-way handshake**:

| Step | Direction | Content |
|---|---|---|
| 1 | Client → server | SYN segment: seqno = ISN_c, declaring the start of the stream |
| 2 | Server → client | SYN+ACK segment: seqno = ISN_s, ackno = ISN_c + 1 |
| 3 | Client → server | ACK segment: ackno = ISN_s + 1 |

The sequence numbers of each stream start from a random 32-bit value—the **Initial Sequence Number (ISN)**. Randomization serves two purposes: a stray segment from an earlier connection between the same pair of ports cannot be mistaken for new data, and the sequence numbers cannot be guessed. Teardown finishes each direction independently: send a FIN (which occupies one place in sequence), have it acknowledged, and send your own FIN once your own stream is written out. Four messages, end to end—commonly called the four-step close.

## 4.3 Sequence Number Semantics and Wraparound

Header space in TCP is precious, so the sequence number is only 32 bits and therefore **wraps around**: $2^{32}$ bytes is just 4 GiB—not so big—so once the count reaches the top it restarts at zero. The course distinguishes three kinds of numbering: the **seqno** (32-bit, starts at the ISN, includes SYN/FIN, wraps); the **absolute sequence number** (64-bit, starts at 0, includes SYN/FIN, never wraps); and the **stream index** (64-bit, starts at 0, omits SYN/FIN—exactly the index the Reassembler of Lab 1 uses). 64 bits is big enough to treat as never overflowing: at 100 Gbit/s, transmitting $2^{64}$ bytes would take almost 50 years. The official lab document illustrates all three with the string `cat` and an ISN that happens to be $2^{32} - 2$:

| Numbering | SYN | c | a | t | FIN |
|---|---|---|---|---|---|
| seqno | $2^{32}-2$ | $2^{32}-1$ | 0 | 1 | 2 |
| absolute seqno | 0 | 1 | 2 | 3 | 4 |
| stream index | — | 0 | 1 | 2 | — |

The `Wrap32` you will implement in **Lab 2 (Checkpoint 2)** converts between these numbering schemes: `wrap` turns an absolute sequence number into a seqno; `unwrap` uses a checkpoint (in your implementation, "the first unassembled index") to restore a wrapped seqno to the absolute sequence number nearest the checkpoint—because any given seqno corresponds to infinitely many absolute ones.

## 4.4 The RTO and Exponential Backoff

The sender hangs a **retransmission timer** on its earliest unacknowledged segment; the waiting period is the **Retransmission Timeout (RTO)**. Lab 3 uses a simplified version of TCP's rules (a simplification of RFC 6298):

- The initial RTO is given at construction; the current value of RTO will change over time, but the initial value stays fixed;
- When a segment that occupies sequence space (nonzero length) is sent and the timer is not running, start the timer so that it will expire after RTO milliseconds;
- When all outstanding data has been acknowledged, stop the timer;
- When `tick` is called and the timer has expired: retransmit the earliest (lowest sequence number) segment not yet fully acknowledged; increment the count of consecutive retransmissions; **double the RTO**—this is exponential backoff; reset and restart the timer with the new RTO;
- When an ackno arrives that acknowledges new data (bigger than any previous ackno): set the RTO back to its initial value; if any outstanding data remains, restart the timer; reset the count of consecutive retransmissions to zero;
- The only source of time is the number of milliseconds passed to `tick`—do not read the system clock—so that behavior is testable and reproducible.

The rationale for backoff is plain: when the network is already in trouble, blasting retransmissions only pours fuel on the fire; stepping the pace down gives the network room to breathe.

## 4.5 Why Congestion Control?

Flow control only disciplines the sender's respect for the **receiver**; respect for the **network** is still unaccounted for. From the sender's perspective, in-flight packets can be in only three places:

- waiting in the bottleneck queue;
- in transit on the link;
- at the receiver, with the acknowledgment on its way back.

If the receiver's window is huge and the sender lets rip, most packets pile up in the bottleneck router's queue, and once the queue is full, packets are dropped—this is **congestion**. Two evils follow. First, **congestion collapse**: there is lots of demand, but the network does little useful work (drop, retransmit, drop again). Second, **unfairness**: some flows hog the capacity and starve the others. The official slides tally this up with three flows (A shares a 20 Mbit/s link with C; B shares a 10 Mbit/s link with C):

| A→a | B→b | C→c | Total useful | What it is |
|---|---|---|---|---|
| 20 | 10 | 0 | 30 | Maximum utilization |
| 10 | 0 | 10 | 20 | Best for C |
| 0 | 0 | 20 (only 10 useful) | 10 | Collapse! |
| 15 | 5 | 5 | 25 | Max-min fair |
| 16 | 6 | 4 | 26 | Proportionally fair |

**Max-min fairness**: without making any flow worse off, allocate the bottleneck capacity layer by layer to the worst-off flow—make the worst outcome in the allocation as good as possible. **Proportional fairness**: for any flow to improve by a factor of x, the combined harm to the others must exceed 1/x. Beyond fairness there are other "group" objectives: minimize average flow completion time, minimize page load time, maximize "power" (throughput / delay)... In networking, almost any problem of decentralized resource allocation ends up being congestion control.

## 4.6 The Congestion Window and Self-Clocking

The fix is plain: the sender gives itself a second window. It respects two windows at once and is bound by the tighter one:

- the window advertised by the receiver (receiver window—flow control);
- the **congestion window** (cwnd) maintained by the sender itself.

$$\text{EffectiveWindow} = \min(\mathrm{cwnd}, \mathrm{rwnd}) - (\text{LastByteSent} - \text{LastByteAcked})$$

The cwnd caps the number of bytes in flight just as the receiver window does, and each acknowledged byte releases one more byte to send—**self-clocking**: the ACKs beat time for the sender like a metronome. Question: why not simply cap the "rate" instead? Answer: self-clocking is powerful—if the estimate is off by 1%, the window mechanism corrects itself via the returning ACKs, while a pure rate control would accumulate the error indefinitely.

The ideal congestion window is still the bandwidth-delay product (5 Mbit/s × 100 ms = 62.5 KB): the link stays busy and the queue stays empty. With $N$ flows, each needs about $BDP/N$; the no-loss upper limit is BDP + the maximum queue size. The trouble is that at runtime the sender knows none of the three: the bottleneck link rate, the minimum RTT, or the number of flows contending for the same bottleneck—it must approach the right window without omniscience. How?

## 4.7 AIMD

One strategy proven stable in practice: **add a little on success, cut in half on loss**—Additive Increase, Multiplicative Decrease (AIMD). Start with a small cwnd (say 3 segments): for every RTT that passes without incident, cwnd grows by 1 segment; as soon as loss is inferred (the oldest segment is still unacknowledged after a long time, or several later segments have already been acknowledged), cut cwnd in half. The small per-byte increments add up to the same thing as "+1 segment per RTT":

$$\text{Increment} = \mathrm{MSS} \times \frac{\mathrm{MSS}}{\mathrm{cwnd}}$$

Added byte by byte, cut by a fixed proportion, cwnd traces a **sawtooth** over time. Why cut so hard? Because the consequences of an oversized window compound: the more drops, the more retransmissions, the worse the congestion—so once past the edge, escape quickly. AIMD also brings **convergence**: two flows sharing a bottleneck with comparable RTTs, starting from any window ratio, see their window gap halved with every shared loss event, and each converges to an equal share.

## 4.8 Slow Start

AIMD starting from 3 segments and adding 1 per RTT would need dozens of RTTs to climb to the top of a 62.5 KB bandwidth-delay product—too slow; but blasting out an entire advertised window at once is unacceptable. The compromise is called **slow start**:

- start cwnd at 3 segments;
- for every byte acknowledged, increase cwnd by 1 byte—the window doubles every RTT, exponential growth;
- on the first loss: cut cwnd in half and revert to AIMD's linear growth.

It is called "slow" only in comparison with old TCP's behavior of dumping a whole advertised window at once. Implementations also keep a **threshold**, ssthresh: on loss, store half the current cwnd as the threshold; after a coarse-grained timeout, drop cwnd to a small value and slow-start again, growing exponentially to the threshold and then linearly. Exponential growth is fast, but the price of probing "how much can the network take" may be half a window of dropped packets in one go.

## 4.9 Fast Retransmit and Fast Recovery

Coarse-grained timeouts are too blunt. Fortunately a loss shows its tracks early: when an out-of-order segment arrives, the receiver resends its previous acknowledgment unchanged—a **duplicate ACK**. When the sender has seen three duplicate ACKs in a row, it can infer that the segment at the gap is lost and retransmit **without waiting for the timeout**—this is **fast retransmit**. Per the textbook's measurements, this trick eliminates about half of the coarse-grained timeouts and buys roughly a 20% throughput improvement.

Its companion is **fast recovery**: after a fast retransmit there is no need to drop cwnd back to 1 and replay slow start as a timeout would; instead cut cwnd in half and resume additive increase directly (the behavior of TCP Reno/NewReno). From then on, slow start takes the stage on only two occasions: at the start of a connection, and after a coarse-grained timeout.

## 4.10 The Throughput Formula and Fairness

Steady-state throughput is decided directly by the window and the round-trip time:

$$\text{throughput} \approx \frac{\text{window}}{RTT} = \frac{62.5\ \mathrm{KB}}{100\ \mathrm{ms}} = 5\ \mathrm{Mbit/s}$$

The AIMD sawtooth also yields an average window: peak $W_{\max}$, trough $W_{\max}/2$, climbing linearly in between, the time average is about $0.75\,W_{\max}$. This confirms the fairness argument from another side: two flows with equal RTT each converge to the same $W_{\max}$, hence the same throughput.

## 4.11 CUBIC

AIMD adds 1 segment per RTT, which takes ages on "long-fat networks" with large bandwidth-delay products. **CUBIC**, the Linux default, changes the window-growth curve: cwnd is written as a function of the time $t$ elapsed since the last congestion event, rather than growing to the rhythm of arriving ACKs—which also keeps it fair when competing with short-RTT flows:

$$W_{\mathrm{cubic}}(t) = C(t-K)^3 + W_{\max}$$

$$K = \sqrt[3]{\frac{W_{\max}\,(1-\beta)}{C}}$$

where $W_{\max}$ is the window just before the last reduction and $\beta = 0.7$ is CUBIC's multiplicative decrease factor (standard AIMD uses 0.5). The curve has three phases: a fast run toward $W_{\max}$ that slows as it approaches (concave); a near-plateau around $W_{\max}$, treading carefully; and, once past it, growth that accelerates again (convex), probing the network's new capacity.

## 4.12 BBR in Brief

AIMD and CUBIC are both **loss-driven**: create losses first, back off after—to find the bandwidth, they must first hit the wall. **BBR** (Bottleneck Bandwidth and RTT), introduced by Google, switches to a **model-driven** approach: it continually estimates two quantities—the bottleneck bandwidth (the maximum delivery rate seen over some interval) and the minimum RTT—then paces packets at the estimated bandwidth, periodically speeding up to probe for more bandwidth and slowing down to probe for a smaller RTT. It does not rely on loss as a signal, nor does it deliberately fill buffers, so delay stays lower.

BBR is still evolving rapidly, with two live controversies: fairness—experiments show CUBIC flows receiving as little as about one hundredth of the bandwidth when competing with BBR; and retransmission rates—as many as 10% of packets retransmitted in some settings.

## 4.13 Wrapping Up: the TCPSender of Lab 3

**Lab 3 (Checkpoint 3)** turns the sender's three duties of this lecture—fill the window, keep the books, run the retransmission timer—into the `TCPSender` you will implement, with an interface of just four events:

- `push`: read from the ByteStream and fill the window as full as possible; each segment must fit inside the receiver's window and MAX_PAYLOAD_SIZE; if the receiver's window size is zero, **pretend it is one**—send a single probing byte so the receiver is provoked into announcing fresh window space;
- `receive`: take in the ackno and window size, and retire every outstanding segment that has now been fully acknowledged;
- `tick`: time has passed by some milliseconds; apply the timeout and backoff rules of Section 4.4;
- `make_empty_message`: produce a zero-length segment occupying no sequence space (useful for piggybacking an acknowledgment); it never counts as outstanding and is never retransmitted.

Put together the receiver of Lab 2 and the sender of Lab 3, and the next lecture gives you a complete TCP connection that can converse with the real Internet.

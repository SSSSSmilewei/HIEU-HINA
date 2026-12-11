# Lecture 3: Reliable Transport (the Reliable Byte Stream)

> These notes were compiled by the HINA Association from the official Stanford CS144 course materials (handouts, lab documents, and recorded lectures); the English and Chinese versions are aligned paragraph by paragraph. Official materials © the Stanford CS144 course staff; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

## 3.1 What the Network Gives You

The service the IP network provides is **best-effort** delivery of datagrams: each up to about 1,500 bytes, from one computer to another. "Best-effort" means a datagram might be:

- lost completely;
- delivered more than once;
- delivered after another datagram that was sent later (reordered);
- delivered with some of its bytes changed;
- delivered but truncated.

What most users and applications want, however, is reliable communication: reliable retrieval of a short piece of data ("What's the IP address that corresponds to cs144.keithw.org?"), reliable action ("The text of message #7 is: 'Fire a torpedo!'"), a **reliable byte stream** delivered in order and correctly, reliable delivery of a large file (FTP, SMTP, HTTP), and reliable remote procedure calls (RPC). Neither a military order nor a bank transfer can tolerate "it probably arrived."

**Reliability** is defined as follows: a module behaves reliably when, even in the face of underlying faults (for example, packet loss), it still provides its stated abstraction and interface—and when it cannot do that, the module signals failure. This gives us the central question of the course: **how can these abstractions be provided reliably on top of an unreliable system?**

## 3.2 The ARQ Automaton

Datagrams of both IP and UDP can be lost, duplicated, and reordered; fortunately we do not have to worry about **truncation** or **corruption**—IP has a header checksum and UDP has a data checksum, and a damaged packet is simply discarded once detected. So reliable transport really has to deal with three problems: loss, duplication, and reordering.

The basic idea of the **Automatic Repeat reQuest** (ARQ) is disarmingly simple: send the datagram over and over again, until it is acknowledged. Four tools work together to make it happen:

- **Checksum**: detects whether a segment was corrupted in flight;
- **Sequence number**: distinguishes new data from a retransmitted old copy;
- **Acknowledgment**: the receiver tells the sender "here is the next byte I need";
- **Timeout and retransmission**: the sender keeps a timer and resends if no acknowledgment arrives.

The sender's behavior can be drawn as a finite-state machine with just two states:

| Current state | Event | Action | Next state |
|---|---|---|---|
| Waiting for new data | Application delivers data | Tag with a sequence number, send the segment, start the timer | Waiting for ACK |
| Waiting for ACK | ACK for the current segment arrives | Stop the timer | Waiting for new data |
| Waiting for ACK | Timer expires | Retransmit the segment, restart the timer | Waiting for ACK |

The receiver is even simpler: when an undamaged segment with the expected sequence number arrives, it delivers the data to the byte stream and returns an acknowledgment; when the number is wrong or the checksum fails, it discards the segment and resends its previous acknowledgment—so that the sender learns "the copy you retransmitted had already arrived."

To convey a **large message** reliably, break it into numbered segments (segments), and retransmit each segment as an independent reliable datagram. Without sequence numbers, the receiver could not tell a retransmitted old segment from a brand-new one; sequence numbers are the cornerstone of the whole design.

## 3.3 Stop-and-Wait and Its Utilization

The simplest ARQ is the **stop-and-wait** protocol: send one segment, wait for the acknowledgment, and only then send the next—equivalent to a sliding window of size 1. It is correct, but it wastes capacity spectacularly. Let $L$ be the segment length in bits, $R$ the link rate, and $RTT$ the round-trip time; in each send cycle only the first $L/R$ is spent actually transmitting:

$$U = \frac{L/R}{RTT + L/R}$$

Compute this for the example link from the official slides: $R = 5\ \text{Mbit/s}$, $RTT = 100\ \text{ms}$, segment length $L = 1{,}000$ bytes, i.e. $8{,}000$ bits:

$$\frac{8{,}000\ \mathrm{bit} / (5 \times 10^{6}\ \mathrm{bit/s})}{100\ \mathrm{ms} + 1.6\ \mathrm{ms}} = \frac{1.6\ \mathrm{ms}}{101.6\ \mathrm{ms}} \approx 1.6\%$$

The link sits idle more than 98% of the time. The reason is plain: during the 100 ms that the data is in flight, the sender has nothing to do. The way out is **pipelining**.

## 3.4 How Long Should the Timeout Be?

The timeout is a double-edged sword. Too short: the acknowledgment is merely traveling slowly, yet the sender declares it lost and retransmits—pure waste, and the extra duplicate segments crowd the bottleneck link. Too long: even a genuinely lost segment waits half an age to be repaired, stalling the byte stream. Worse still, the acknowledgment itself can be lost: after the sender retransmits, the receiver gets two identical copies of the segment, recognizes the duplicate by its sequence number, discards it, and re-acknowledges. For stop-and-wait, a single sequence-number bit (alternating 0 and 1) is enough. Lecture 4 shows how TCP resolves this dilemma with an adaptive timeout that tracks the measured round-trip time.

## 3.5 Pipelining and the Sliding Window

Replace "send, then wait for the ACK" with "send freely within the window": the sender keeps a **base** (the position of the earliest unacknowledged segment) and a **next sequence number** next_seqno, and the distance between them is the **window**—outstanding segments may span at most one window. As acknowledgments arrive, the window slides forward, and the freed space is immediately refilled with new segments.

To keep the link non-idle, the window must hold "bandwidth × round-trip time" worth of data. Using the same example link (5 Mbit/s, 100 ms, 1,000-byte segments), the required number of segments is:

$$N \ge 1 + \frac{R \times RTT}{L} = 1 + \frac{62{,}500\ \mathrm{bytes}}{1{,}000\ \mathrm{bytes}} = 63.5$$

That is about 64 segments: 62.5 to fill the pipe, plus one more that is being transmitted. Stop-and-wait's single segment is two orders of magnitude short.

## 3.6 Go-Back-N versus Selective Repeat

Once several segments are in flight, the question "what if one is lost?" has two classic answers. **Go-Back-N (GBN)**: the receiver discards any out-of-order segment and keeps re-acknowledging the last in-order position; when the sender's timer fires, it retransmits the entire window starting from the earliest unacknowledged segment. **Selective Repeat (SR)**: the receiver buffers out-of-order segments and acknowledges each one individually; the sender retransmits only the genuinely missing segment.

| Aspect | Go-Back-N (GBN) | Selective Repeat (SR) |
|---|---|---|
| Receiver buffers out-of-order segments | No, discards them | Yes |
| Acknowledgment style | Cumulative | Individual, per segment |
| Action after a timeout | Retransmit the whole window | Retransmit only the missing one |
| Implementation complexity | Receiver extremely simple | More state on both sides |
| Bandwidth efficiency | Lose one, pay a window | Lose one, pay one |
| Window limit with $n$-bit sequence numbers | $2^n - 1$ | $2^{n-1}$ |

The two are opposite ends of one tradeoff: GBN concentrates the complexity in the sender's retransmission logic and pays in wasted bandwidth; SR spreads the complexity across the receiver's buffer and per-segment acknowledgments and is rewarded with efficient use of bandwidth. Real links have low error rates but large bandwidth-delay products, and TCP picks the middle road: acknowledgments are cumulative in the GBN style, the receiver buffers out-of-order segments as SR does, and—combined with the fast retransmit of Lecture 4—timeouts are rarely needed.

## 3.7 Cumulative Acknowledgments

The TCP-style acknowledgment says "**the next byte I need is number N**"—one statement that simultaneously affirms every byte before N has arrived in order. This **cumulative acknowledgment** has an elegant property: losing an acknowledgment costs nothing. Suppose bytes 0–99 have been sent and delivered; the receiver replies "next I need 50," and that acknowledgment is lost in flight. When "next I need 100" later arrives, 50 and everything before it are covered at once. A lost acknowledgment at worst delays the confirmation; it never harms correctness.

## 3.8 Flow Control

The receiver's capacity is finite: if the application reads slowly, the buffer fills up. So the receiver piggybacks a **window size** on the message it returns to the sender: how many bytes beyond "the next byte needed" it is still willing to accept. The sender uses this to cap the number of **outstanding** bytes—the official definition: bytes that have been sent, and not acked or judged lost. This machinery is called **flow control**: the sender respects the receiver's capacity.

With a window of 1 byte, utilization degenerates to stop-and-wait levels; with a huge window, the receiver's buffer is flooded. But note: even if the receiver advertises an infinitely large window, only the receiver is protected—the **network's** capacity is still nobody's business. That is exactly the gateway to Lecture 4 (TCP and Congestion Control).

## 3.9 Window Size and the Bandwidth-Delay Product

How much data can a link hold "on the wire" at any moment? Two quantities decide: how fast the link can transmit, and how long until an acknowledgment comes back (without queuing). Their product is the **Bandwidth-Delay Product (BDP)**. The example from the official slides:

$$5\ \mathrm{Mbit/s} \times 100\ \mathrm{ms} = 62.5\ \mathrm{kilobytes}$$

With the window equal to the BDP, the link is always busy and the bottleneck queue stays empty—the ideal window for a single flow; when $N$ flows share one bottleneck, each needs about $BDP/N$. A window below the BDP leaves the link idle; above the BDP, the excess bytes pile up in the bottleneck queue, and once it is full, packets are dropped—the first sign of **congestion**. Without inducing loss, the window can go as high as BDP + the maximum queue size. The rub is that at runtime the sender knows neither the bottleneck rate, nor the minimum RTT, nor how many other flows compete for the same bottleneck—so "the right window" has to be learned by doing.

## 3.10 Wrapping Up: the Reassembler of Lab 1

The receiver-side machinery of this lecture is exactly the **Reassembler** you will implement yourself in **Lab 1 (Checkpoint 1)**: it accepts a series of substrings, each byte carrying a 64-bit **stream index** (the first byte of the stream has index 0), and stitches them back into one in-order byte stream. Its rules match the sliding-window receiver of this lecture precisely:

- Only the contiguous bytes that follow "the first unassembled byte" may be written into the ByteStream; substrings whose predecessors are missing are held back;
- Buffering is capped at "index of the first unread byte + capacity," and anything beyond must be discarded;
- The stream may be closed at an indexed EOF (the end of the stream) only when every byte before it is in place.

In other words, the Reassembler you are about to write is exactly the SR half of a TCP receiver. The next lecture supplies the other half: TCP's segment format, its sequence-number semantics, and the sender's retransmission timer.

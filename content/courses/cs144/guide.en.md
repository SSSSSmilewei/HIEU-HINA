# Before You Begin: How to Take This Course

> This study guide was compiled by the HINA Association from the official Stanford CS144 course materials (handouts, lab documents, and recorded lectures); the English and Chinese versions are aligned paragraph by paragraph. Official materials © the Stanford CS144 course staff; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

CS144 (Introduction to Computer Networking) is Stanford's introductory course on computer networking. Its claim to fame is the lab: in C++, you build a TCP/IP stack that actually works—starting with a reliable byte stream in memory, then a TCP receiver and sender that can interoperate with the Linux kernel, then the network interface and ARP, and finally an IP router that forwards packets for real. Afterwards, "the network" is no longer a layering diagram in a textbook, but code you have written, debugged, and inspected with a packet sniffer.

## Which Edition the Content on This Site Follows

The lecture notes on this site are compiled from Stanford CS144's publicly available materials; the linked videos are the **StanfordOnline legacy MOOC recordings (151-episode playlist organized by unit)**, rather than Fall 2023 classroom recordings; the labs follow the official **2024 Minnow lab system** (checkpoints 0–7, consistent with all five on-site assignment packs). Stanford refreshes its course website every term, so external links point to the publicly available recordings, handouts, and repositories.

## How the Content on This Site Is Organized

The course is organized on this site into three parts:

| Part | Content on this site |
|---|---|
| Lecture notes | Seven bilingual lecture notes covering the core of the official lectures, each with practice problems. |
| Labs | Five lab assignments graded in the site's sandbox, covering the core of the official labs. |
| Final quiz | A self-test after finishing all the notes, drawing on past official exams. |

## Suggested Study Order

For each lecture, follow this order: **watch the lecture video → read the notes on this site → do the lecture practice problems → do the corresponding lab**. Notes and labs are designed to be used together: after reliability come the byte stream and the reassembler, after TCP come the receiver and the sender, and after routing table lookups comes the router. The whole course takes roughly 100 hours, with labs taking the lion's share—set aside solid blocks of time for each lab rather than squeezing it into the night before the deadline.

## How Labs Are Submitted and Graded

Labs on this site are graded by the **C++ online judge (OJ)**: you write the class in the editor and submit it to the site's sandbox, which compiles and runs the site's **public test suite** (`run_tests.sh` and each `*_test.cc` are publicly visible in the workspace; there are no hidden tests). The five labs all come from the official Minnow project:

- lab0 ByteStream (a reliable byte stream in memory) — the second half of official checkpoint 0;
- lab1 Reassembler (stitching out-of-order substrings back into a byte stream) — official checkpoint 1;
- lab2 TCPReceiver (the TCP receiver: sequence and acknowledgment numbers) — official checkpoint 2;
- lab3 TCPSender (the TCP sender: retransmission and the window) — official checkpoint 3;
- lab5 Router (longest-prefix-match lookups in an IP router) — the core of official checkpoint 6.

The official checkpoints 0–7 form one continuous project: every class is embedded in a complete framework, and the same byte stream is carried from start to finish. Official checkpoint 4 (plugging your own TCP into the real network and measuring it), checkpoint 5 (the network interface and ARP), and checkpoint 7 (the whole class building an Internet together) all require running the full framework locally, so this site does not provide graded versions of them; instead, the core classes best suited to stand-alone grading were split out. To experience the full version, `git clone` the official repository (CS144/minnow on GitHub) locally and set it up following the official documents.

## What If an External Link Does Not Open

- Watch the Bilibili version of a video first; the YouTube version is the official original and serves as a backup.
- A course document that fails to open does not affect studying: the notes on this site already cover the corresponding material, and the lab instructions are on the site's problem pages.
- Building the full Minnow framework locally requires cloning the official repository yourself; do it on Linux or under WSL.

## Academic Honesty

The official course explicitly asks students not to publish lab source code or solutions, and not to search GitHub for other people's implementations. Please keep your code in a private repository. The same applies to the labs on this site—finish them independently, and the learning is truly yours.

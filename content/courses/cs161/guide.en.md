# Study Guide: How to Work Through This Course

> This page is written by the HINA Association. The technical content comes from the official UC Berkeley CS 161 textbook *Computer Security* (textbook.cs161.org; David Wagner, Nicholas Weaver, Peyrin Kao et al., CC BY-SA 4.0): each in-site note is a bilingual version of a textbook chapter (English original + machine-assisted Chinese translation), and the exercises and the assessment are adapted from official materials. This guide itself is not part of the official documentation.

## What This Course Covers

CS 161 is Berkeley's introduction to computer security; the prerequisites are CS 61A, CS 61B, and CS 61C (you need C and assembly, basic data structures, and some probability). The course moves through five units, each alternating between "how the attack works" and "how to design the defense":

1. **Security principles**: threat models, least privilege, defense in depth, the trusted computing base (TCB)—the analytical frame for the whole course;
2. **Memory safety**: the x86 call stack, buffer overflows, and format-string vulnerabilities, plus the canary/DEP/ASLR/ROP cat-and-mouse game;
3. **Modern cryptography**: starting from the one-time pad—symmetric encryption and modes of operation, hashes, MACs, PRNGs, Diffie-Hellman, RSA, digital signatures, certificates and PKI, and password security;
4. **Web security**: the same-origin policy, SQL injection, XSS, CSRF, cookies and sessions, CAPTCHAs and UI attacks;
5. **Network security**: TCP/IP and the attacker model at each layer, ARP/DHCP/DNS/BGP insecurities, DNSSEC, TLS, firewalls, intrusion detection, denial of service, and malware.

## Materials and Languages

- **Notes**: each in-site entry is one textbook chapter, English original on top and Chinese translation below (switchable among Chinese / English / side-by-side). The Chinese is machine-assisted and spot-checked—an unofficial translation; the English original is authoritative in case of discrepancy.
- **Videos**: every entry carries two sources—the Bilibili bilingual-subtitle series (Fall 2023, 27 lectures) and the official YouTube recordings (Fall 2026). The two orders differ slightly; watch by topic.
- **Practice**: mostly adapted from each chapter's official Sanity checks (answers taken from the official footnotes)—a quick comprehension check after each chapter.

## How to Study, in What Order

Go in module order: the security-principles chapter sets the frame; then the memory-safety trio (x86 → vulnerabilities → mitigations), the most hands-on part of the course; the cryptography unit is the longest—one-time pad → block ciphers → modes → hashes/MACs → PRNGs → key exchange → public key → signatures → certificates, each step builds on the last, don't skip; the web and network units are more conceptual—memorize the attacker models (off-path / on-path / man-in-the-middle) and, per protocol, "who can forge what". The whole course is about 150 hours.

## In-Site Labs and Judging

Three in-site labs are written, submitted, and judged entirely in the assignment workspace—no environment setup:

- **Lab 1 (C)**: safe string and buffer operations—bounds-checked copy and concatenation, overflow-safe arithmetic, judged by official-style C tests;
- **Lab 2 (Python)**: modern-cryptography programming—CBC/CTR encryption and bit-flip analysis, PKCS#7 padding and a padding-oracle logic simulation, HMAC and Merkle-tree integrity checks, all with the pure standard library;
- **Lab 3 (Python)**: web and protocol security—HTML escaping, SQL-injection detection and parameterized-query checks, and a same-origin policy / CSP verdict tool.

The labs cover only what can be auto-judged; the official assignments (_hw, Projects 1–3_) live on the [official course site](https://fa26.cs161.org/) and need the official environment—do them on your own if you want the full experience.

## Final Assessment

The closing "final timed assessment" is adapted from official exam material (exam-prep worksheets and past exams) and covers all five units. While the exam is open, answers are never sent to the page and the assignment-workspace AI tutor is disabled; after submission you can review every explanation, retake the exam, and keep your best score.

## If External Links Do Not Open

- If textbook.cs161.org is unreachable: clone the source repository `github.com/cs161-staff/textbook` and read it offline; the official site also publishes a full PDF.
- If Bilibili videos fail, switch to the official YouTube source (attached to every entry); if YouTube fails, switch to Bilibili.
- The official course site (fa26.cs161.org) mainly hosts assignment and exam materials; the in-site notes and labs do not depend on it.

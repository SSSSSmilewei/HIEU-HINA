# Final Timed Assessment: What It Covers and How It Works

> This assessment is adapted by the HINA Association from official UC Berkeley CS 161 exam material (fa26 exam-prep worksheets and past exams), covering the core checkpoints of all five units; the Chinese wording and explanations were written by the association, with answers checked against the official solutions.

## Scope

- **Security principles**: threat models, least privilege, defense in depth, the TCB;
- **Memory safety**: x86 stack layout and calling conventions, how buffer overflows work, what canary/DEP/ASLR each stop, ROP bypasses;
- **Modern cryptography**: one-time pad and IND-CPA, CBC/CTR mode properties and bit-flipping, the three hash properties, MAC vs. signature, Diffie-Hellman and the man-in-the-middle, certificate chains;
- **Web security**: SQL injection and parameterized queries, XSS output encoding, CSRF and SameSite, the same-origin policy;
- **Network security**: the off-path/on-path/MITM models, ARP spoofing, DNS cache poisoning and DNSSEC, the TLS handshake and certificates, DoS amplification, firewalls and intrusion detection.

## How It Works

- Timed and open-book: you may consult the in-site notes, the official textbook, and your own notes, but **no AI** and no discussion with others; while the exam is open, the assignment-workspace AI tutor is disabled.
- Question types: single choice, multiple choice, and fill-in-the-blank. Blanks are graded by exact match: hexadecimal with the `0x` prefix and capital letters; powers of two (like `2^32`) or decimal are both accepted.
- The pass line defaults to 70%; after submission you can review every answer and explanation. You may retake the exam and keep your best score.
- Take it after finishing the notes of all five units; every explanation names the textbook section it comes from, so go back and patch up where you missed.

## Preparation Advice

Prioritize the Sanity checks in each textbook chapter (the in-site practice is adapted from exactly those) and the official exam-prep worksheets. For memory safety you should be able to draw a stack frame and compute offsets by hand; for cryptography you should be able to state how flipping one ciphertext byte changes the plaintext in each mode.

# Lab 2: Modern Cryptography Programming (Python)

> This page is the in-site lab description by the HINA Association. Full problem details, judging, and hints live in the assignment workspace; this page only explains how it fits the course.

## Which Step It Drills

The hands-on companion to Chapters 6–8: built on a toy Feistel block cipher using only the Python standard library, you implement CBC/CTR encryption, decryption, and bit-flip analysis, PKCS#7 padding and a simulated Padding Oracle attack, plus HMAC and Merkle-tree integrity verification.

## Judging

Standard I/O judging: pure Python standard library (`hashlib`/`hmac`), executed in the sandbox and compared byte by byte against expected outputs. The Padding Oracle problem requires implementing the standard oracle-based recovery algorithm (direct decryption with the key is disallowed).

## Suggested Order

1. Read the corresponding textbook chapters first (Chapter 6: Symmetric Encryption; Chapter 7: Cryptographic Hashes; Chapter 8: Message Authentication Codes);
2. Finish the problems in the workspace (three-level hints each; explanations unlock after passing);
3. Carry the discipline back into your own engineering work: **never roll your own production crypto, always pair confidentiality with integrity (Encrypt-then-MAC / AEAD), and verify tags in constant time**.

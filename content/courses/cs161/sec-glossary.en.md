> This glossary was compiled by the HINA Association from the official UC Berkeley CS 161 textbook *Computer Security* (textbook.cs161.org; David Wagner, Nicholas Weaver, Peyrin Kao, et al.; CC BY-SA 4.0) glossary data (`_data/glossary.yml`). Provided for internal, non-commercial study within our school only; do not redistribute.

# Security Glossary

This page organizes the core security vocabulary of CS 161 across its four units so you can quickly cross-check exact terms, definitions, and chapters while reading the notes, working on labs, or reviewing for exams.

## 1. Security Principles and Memory Safety (Chapters 1–4)

| Term | Definition | Chapter |
| --- | --- | --- |
| Security | Enforcing a desired property in the presence of an active adversary. | 1 |
| Threat Model | An explicit model of who the attacker is, what goals they pursue, and what resources and capabilities they possess. | 1 |
| TCB (Trusted Computing Base) | The set of software and hardware components on which the security of the entire system relies; keeping the TCB small simplifies auditing and verification. | 1 |
| Least Privilege | Granting an entity or program only the minimum permissions strictly required to perform its job, and nothing more. | 1 |
| Complete Mediation | Ensuring that every single access to a protected resource is monitored and authorized, with no bypass paths. | 1 |
| Reference Monitor | A single choke point through which all resource accesses must pass (for example, an OS kernel or a network firewall). | 1 |
| Shannon's Maxim | "The enemy knows the system"—design security assuming the attacker knows every internal detail except the secret key. | 1 |
| Defense in Depth | Layering multiple independent defenses so that the failure of any single layer does not compromise the entire system. | 1 |
| Fail-Safe Defaults | Defaulting to denial of access and failing into a safe state on errors, while balancing usability. | 1 |
| Stack / Heap | The stack stores local variables and call frames (growing downward on x86); the heap holds dynamically allocated memory (growing upward). | 2 |
| EIP / ESP / EBP / RIP / SFP | On x86: instruction pointer, stack pointer, base frame pointer, plus the saved return instruction pointer (RIP) and saved frame pointer (SFP) pushed on calls. | 2 |
| Buffer Overflow | Writing past the bounds of a fixed-size buffer, corrupting adjacent memory such as a saved frame pointer or return address. | 3 |
| Stack Smashing | A classic buffer-overflow exploit that overwrites saved control data (especially the return address) on the call stack. | 3 |
| Shellcode | Attacker-supplied machine code injected into memory to be executed after hijacking control flow via a memory-safety vulnerability. | 3 |
| Format String Vulnerability | Passing untrusted user input directly as the format string of `printf`-family functions, enabling arbitrary stack reads or writes (`%n`). | 3 |
| Integer Overflow | Arithmetic exceeding an integer type's width (wraparound or undefined behavior), often producing tiny `malloc` allocations that lead to heap overflows. | 3 |
| Memory-Safe Language | A language and runtime that enforce bounds checking and prevent undefined memory accesses (e.g., Rust, Python, Java), eliminating buffer overflows at the root. | 4 |
| Non-Executable Pages / W^X | Enforcing that memory pages are never simultaneously writable and executable, blocking direct execution of injected shellcode on the stack or heap. | 4 |
| ROP (Return-Oriented Programming) | An exploit technique bypassing non-executable memory by chaining existing short instruction sequences ending in `ret` (gadgets) via the stack. | 4 |
| Stack Canary | A secret random value placed between local buffers and the saved RIP, checked before function return to detect linear stack overflows. | 4 |
| ASLR (Address Space Layout Randomization) | Randomizing the base addresses of the stack, heap, libraries, and code segments on each run so attackers cannot hard-code target addresses. | 4 |

## 2. Modern Cryptography (Chapters 5–16)

| Term | Definition | Chapter |
| --- | --- | --- |
| Confidentiality / Integrity / Authenticity | The three core cryptographic goals: preventing eavesdroppers from reading messages, detecting tampering, and proving who sent a message. | 5 |
| Kerckhoffs's Principle | A cryptosystem should remain secure even if everything about the system except the secret key is public knowledge. | 5 |
| IND-CPA (Indistinguishability under Chosen-Plaintext Attack) | Even if an adversary can obtain encryptions of chosen plaintexts, they cannot distinguish the encryption of $M_0$ from $M_1$ with probability noticeably above $1/2$. | 6 |
| Block Cipher | A keyed, invertible permutation that encrypts and decrypts fixed-size blocks of bits (e.g., 128 bits in AES). | 6 |
| ECB / CBC / CTR Modes | ECB encrypts blocks independently (not IND-CPA); CBC XORs each plaintext block with the prior ciphertext block before encryption; CTR encrypts an incrementing counter to produce a keystream. | 6 |
| IV / Nonce | A public parameter paired with the key for freshness: CBC requires an unpredictable random IV, while CTR requires a strictly unique (never-reused) nonce. | 6 |
| Padding Oracle Attack | An attack exploiting a server that leaks whether CBC decryption produced valid padding, allowing an attacker to recover plaintext byte by byte without the key. | 6–8 |
| Cryptographic Hash Function | A function mapping arbitrary-length inputs to fixed-length digests with preimage resistance, second-preimage resistance, and collision resistance. | 7 |
| Birthday Attack / Length Extension Attack | Finding any collision in an $n$-bit hash takes roughly $2^{n/2}$ work; Merkle–Damgård hashes allow computing $H(x \parallel m)$ from $H(x)$ and $|x|$ without knowing $x$. | 7 |
| MAC / HMAC | A keyed, fixed-length authentication tag that is existentially unforgeable without the key; HMAC uses nested hashing to resist length-extension attacks. | 8 |
| AE / AEAD | Authenticated Encryption guarantees both confidentiality and integrity (e.g., Encrypt-then-MAC or AES-GCM); AEAD also authenticates unencrypted associated headers. | 8 |
| PRNG / Rollback Resistance | A deterministic algorithm expanding small true entropy into unpredictable pseudorandom bits; rollback resistance prevents recovering past outputs if current state leaks. | 9 |
| Diffie–Hellman / ECDH | A protocol for agreeing on a shared secret over an insecure channel, relying on the hardness of the discrete logarithm problem (or its elliptic-curve variant). | 10 |
| Forward Secrecy | Using ephemeral key-exchange parameters so that compromising long-term private keys later cannot decrypt previously recorded traffic. | 10 |
| Hybrid Encryption | Encrypting bulk data with a fresh random symmetric key and protecting that symmetric key with public-key encryption (e.g., RSA-OAEP) or key exchange. | 11 |
| Digital Signature | An asymmetric mechanism for integrity and authenticity: signed with a private key and publicly verifiable with the matching public key. | 12 |
| CA / Digital Certificate | A signed credential issued by a trusted Certificate Authority binding an identity (such as a domain name) to its public key, forming a PKI trust chain. | 13 |
| Salt / PBKDF2 | A per-password random public salt defeats rainbow tables, while a slow key-derivation function (PBKDF2, Argon2) raises the cost of offline brute-force guessing. | 14 |
| Merkle Tree / Proof of Work | A Merkle tree commits to many data blocks with one root hash and $O(\log n)$ audit proofs; Proof of Work uses leading-zero hash puzzles to reach decentralized consensus. | 16 |

## 3. Web Security (Chapters 17–24)

| Term | Definition | Chapter |
| --- | --- | --- |
| SQL Injection (SQLi) | Concatenating untrusted input into a SQL query so that user data is parsed and executed as malicious SQL syntax. | 17 |
| Prepared Statements (Parameterized SQL) | The fundamental defense against SQLi: compile the SQL query structure first and bind user inputs strictly as data parameters, separating code from data. | 17 |
| Origin / Same-Origin Policy (SOP) | A web page's origin is the triple `(scheme, host, port)`; the browser enforces SOP to prevent scripts from one origin from reading or tampering with another. | 19 |
| Cookie / HttpOnly / Secure / SameSite | State persisted across HTTP requests: `Secure` restricts sending to HTTPS, `HttpOnly` blocks JavaScript access, and `SameSite` restricts cross-site attachment. | 20–21 |
| Session Token | An unpredictable secret issued by the server to bind subsequent HTTP requests to an authenticated user session. | 20 |
| CSRF (Cross-Site Request Forgery) | Exploiting the browser's automatic attachment of cookies to trick a victim's browser into sending forged state-changing requests to a target site. | 21 |
| CSRF Token | An unpredictable server-issued secret attached to forms or requests; cross-site attackers cannot read it due to SOP, blocking forged submissions. | 21 |
| XSS (Cross-Site Scripting: Stored / Reflected) | Injecting attacker-controlled JavaScript into a legitimate site so it runs in victims' browsers under the target site's origin, subverting SOP. | 22 |
| Output Escaping | The primary defense against XSS: encode special characters (e.g., `&`, `<`, `>`, `"`, `'`) for the exact HTML/attribute/script output context before rendering. | 22 |
| CSP (Content Security Policy) | An HTTP header allowing a site to whitelist trusted script/resource origins and block inline scripts as defense in depth against XSS. | 22 |
| Clickjacking / Frame-Busting | Embedding a target site inside a transparent malicious `iframe` to hijack user clicks; defended with `X-Frame-Options` or CSP `frame-ancestors`. | 23 |
| Phishing / 2FA / Security Key | Phishing tricks users into surrendering credentials; origin-bound cryptographic hardware security keys (WebAuthn/FIDO2) defend even against real-time relay phishing. | 23 |

## 4. Network Security (Chapters 25–37)

| Term | Definition | Chapter |
| --- | --- | --- |
| On-Path / Off-Path Attacker | An on-path attacker sits along the network path and can eavesdrop or actively tamper (MITM); an off-path attacker can spoof source IPs but cannot see replies. | 25 |
| SYN Flood / SYN Cookies | Flooding a server with spoofed TCP SYN packets to exhaust half-open connection tables; SYN cookies encode state in the initial sequence number for stateless defense. | 26 |
| BGP Hijacking | An autonomous system announcing IP prefixes it does not own over unauthenticated BGP, misdirecting Internet traffic to attacker-controlled networks. | 27 |
| ARP Spoofing / DHCP Spoofing | Sending forged unauthenticated ARP or DHCP responses on a LAN to hijack local traffic, mount MITM attacks, or assign malicious gateways and DNS servers. | 28–29 |
| DNS Cache Poisoning / Kaminsky Attack | An off-path attacker injecting forged DNS records into a resolver by racing the 16-bit transaction ID and source port; Kaminsky queries random subdomains to race continuously. | 30 |
| DNSSEC | Signing DNS responses along a chain of public-key signatures from the DNS root zone to provide integrity and authenticity (though not confidentiality). | 31 |
| TLS (Transport Layer Security) | A transport-layer protocol combining certificate verification, ephemeral key exchange (ECDHE), and AEAD encryption to build confidential, tamper-evident channels over TCP. | 32 |
| Firewall / IDS / IPS | Firewalls filter traffic by headers or connection state; an IDS passively alerts on attacks, while an IPS blocks inline but must handle evasion and false positives. | 34–35 |
| DDoS / Amplification Attack | Exhausting victim bandwidth using distributed hosts or connectionless protocols (DNS, NTP) with spoofed source IPs so small queries trigger large reflected replies. | 36 |
| Tor / Onion Routing | Wrapping traffic in nested layers of encryption across entry, middle, and exit relays so no single node knows both the sender and the destination. | 37 |

> This supplemental bilingual lecture note was written by the HINA Association based on the UC Berkeley CS 161 syllabus and the Cryptography unit (as the official *Computer Security* textbook Chapter 15 "Case Studies" is currently marked under construction). It connects the cryptographic primitives from Chapters 5–14 to real-world protocol designs and historical failures. Provided for internal, non-commercial study within our school only; do not redistribute.

# Chapter 15: Cryptography Case Studies

After studying symmetric encryption, hashes, MACs, public-key encryption, digital signatures, certificates, and password storage, it is tempting to assume that choosing strong primitives like AES, SHA-256, and RSA is enough to make a system secure. Real-world security failures prove the opposite: most cryptographic collapses happen not because the underlying math is broken, but because of **flawed composition, broken randomness, key reuse, missing integrity checks, or overlooked threat-model and implementation details**. This chapter walks through four classic case studies to see how earlier principles dissect real systems.

## 15.1 WEP Wireless Encryption: Almost Every Cryptographic Pitfall at Once

Introduced in 1999, **WEP (Wired Equivalent Privacy)** was the original encryption standard for Wi-Fi (802.11). It aimed to give wireless networks security comparable to wired LANs, yet was completely broken within a few years and remains the canonical cautionary tale in applied cryptography.

WEP's core design was deceptively simple: every device on a Wi-Fi network shared one static root key $K$. For each frame, the sender picked a 24-bit initialization vector $IV$, concatenated $IV \parallel K$ as the per-frame key for the **RC4** stream cipher, and XORed the resulting keystream with the plaintext concatenated with its CRC-32 checksum:

$$
C = (M \parallel \text{CRC32}(M)) \oplus \text{RC4}(IV \parallel K)
$$

This compact formula committed at least four fatal mistakes:

1. **A tiny IV space guaranteeing keystream reuse**: A 24-bit $IV$ has only $2^{24} \approx 1.67 \times 10^7$ possible values. On a busy network, IVs wrap within hours; by the birthday bound, collisions become likely after only $\approx 2^{12} = 4096$ frames. Reusing a stream-cipher keystream lets an eavesdropper XOR two ciphertexts to recover $C_1 \oplus C_2 = M_1 \oplus M_2$, destroying confidentiality.
2. **Using a linear checksum (CRC-32) instead of a MAC**: CRC-32 is an unkeyed **linear** error-detecting code satisfying $\text{CRC32}(M \oplus \Delta) = \text{CRC32}(M) \oplus \text{CRC32}(\Delta)$. An on-path attacker can XOR any ciphertext with $(\Delta \parallel \text{CRC32}(\Delta))$ to flip arbitrary plaintext bits and still pass the receiver's integrity check without knowing the plaintext or key.
3. **Feeding $IV \parallel K$ directly into RC4**: Biases in RC4's Key Scheduling Algorithm (KSA) enabled the Fluhrer–Mantin–Shamir (FMS) and later PTW attacks, allowing an attacker who passively sniffs tens of thousands of frames to recover the static root key $K$ in seconds.
4. **No replay protection or key rotation**: Every client shared one static key with no sequence-number replay defense and no forward secrecy.

**Engineering lessons**: Never use a non-cryptographic checksum (CRC) for integrity; never reuse a `(Key, Nonce)` pair in a stream cipher or CTR mode; use vetted AEAD schemes (such as AES-CCMP / AES-GCMP in WPA2/WPA3) paired with fresh session-key establishment.

## 15.2 Composition Pitfalls: From Padding Oracles to TLS

Chapter 8 showed that encryption alone (such as AES-CBC) only defends against passive eavesdroppers, not an active manipulator (Mallory). Historically, early **TLS 1.0–1.2** ciphersuites used **MAC-then-Encrypt** (computing the MAC over the plaintext, appending padding, and then CBC-encrypting) instead of the safer **Encrypt-then-MAC**.

When receiving a TLS record, the server had to CBC-decrypt first, verify the PKCS#7 padding, and only then check the MAC. Whenever the server exhibited any observable difference between "invalid padding" and "valid padding but invalid MAC"—even not a distinct error code, just a **few-microsecond timing side channel (the Lucky 13 attack)**—an attacker gained a Padding Oracle capable of recovering cookies or session tokens byte by byte. Related historical breaks included **POODLE** (padding oracle on SSL 3.0) and **BEAST** (chosen-plaintext attack exploiting predictable CBC IVs).

**Why Encrypt-then-MAC and AEAD changed the game:**

- Under **Encrypt-then-MAC**, the receiver verifies the MAC over the ciphertext (and IV/headers) using a **constant-time comparison before decrypting**. Any tampered ciphertext is rejected before touching the decryption or unpadding logic, eliminating the padding oracle entirely.
- Modern **TLS 1.3** goes further: it drops static RSA key exchange (mandating ephemeral ECDHE for forward secrecy), removes fragile CBC and RC4 ciphersuites, and permits only **AEAD** modes (such as AES-GCM and ChaCha20-Poly1305)—applying the KISS principle to shut down decades of legacy attack surface.

## 15.3 End-to-End Encrypted Messaging: The Signal Protocol and Double Ratchet

Suppose you are designing an end-to-end encrypted messenger (like Signal or WhatsApp) under a harsh threat model: **the relay server itself is untrusted** (honest-but-curious, compromised, or compelled to hand over traffic), users are frequently offline so interactive handshakes are impossible, and a device might even be briefly compromised in the future.

The Signal protocol weaves nearly every primitive from this unit into a coherent system:

1. **Asynchronous offline handshake (X3DH)**: Upon registration, each user uploads a long-term identity public key, a signed medium-term prekey, and a batch of one-time ephemeral prekeys to the server. Even while Bob is offline, Alice fetches these public keys, combines multiple Diffie–Hellman exchanges to derive an **authenticated, forward-secret** initial session key, and sends her first encrypted message immediately.
2. **The Double Ratchet algorithm**:
   - **Symmetric-key ratchet (KDF chain)**: For each message sent or received, a chain key advances through a one-way KDF (such as HKDF/HMAC), deriving a single-use message key and immediately erasing the old chain key. Every message gets a fresh key, and leaking the current state cannot reveal past messages (forward secrecy / rollback resistance).
   - **Asymmetric DH ratchet**: Whenever the conversation changes turns, the sender includes a fresh ephemeral ECDH public key in the message header to mix new entropy into the root key. Even if an attacker steals the entire session state from device memory at one moment, security automatically heals after the next round-trip exchange—a stronger guarantee known as **Post-Compromise Security (future secrecy)**.
3. **Identity verification (Safety Numbers)**: To stop a malicious server from substituting public keys during the initial handshake (MITM), Signal lets two users compare the hash fingerprint of their long-term identity public keys out of band.

## 15.4 Data-at-Rest Encryption and Password Key Derivation (Full-Disk Encryption)

When a laptop or phone is stolen, the attacker obtains a raw disk image and enters an **offline attack** regime: there are no login rate limits, and GPU clusters can test hundreds of millions of password guesses per second.

Mature full-disk encryption systems (such as macOS FileVault, Linux LUKS, and iOS Data Protection) rely on a clean two-tier key hierarchy:

- **Separating the Data Encryption Key (DEK) from the Key Encryption Key (KEK)**: Disk blocks are encrypted with a high-entropy random master key (DEK, e.g., 256 random bits). The user's password never encrypts the disk directly; instead, it is fed together with a unique random salt into a **slow / memory-hard KDF** (such as PBKDF2, scrypt, or Argon2) to derive a KEK, which wraps (encrypts) the DEK.
- **Why split them?** First, changing a password only requires re-wrapping the 32-byte DEK under the new KEK rather than re-encrypting terabytes of storage. Second, the random salt defeats precomputed rainbow tables while the slow, memory-hard KDF multiplies offline cracking cost by orders of magnitude. Third, devices with a hardware security module (such as Apple's Secure Enclave) mix a non-exportable hardware secret into key derivation, turning an unconstrained offline attack back into a hardware-rate-limited online check.

## 15.5 Case-Study Recap: A Five-Point Engineering Checklist

Distilling all four case studies into a practical engineering checklist:

1. **Write down the threat model first**: Is the adversary passively eavesdropping, actively tampering, holding a stolen disk offline, or controlling the relay server?
2. **Always pair confidentiality with integrity**: Default to standard AEAD (AES-GCM / ChaCha20-Poly1305); never ship bare CBC or CRC checksums.
3. **Manage Nonces/IVs and key lifetimes strictly**: Never reuse a `(Key, Nonce)` pair in stream ciphers or GCM; derive separate keys for distinct roles (encryption, MAC, sub-sessions) via a KDF instead of reusing keys.
4. **Limit compromise radius with forward secrecy**: Prefer ephemeral key exchange (ECDHE) by default and erase old keys promptly.
5. **Trust audited libraries and modern protocols**: Constant-time comparisons, side-channel resistance, and padding handling are notoriously error-prone—rely on vetted standard libraries and modern protocols such as TLS 1.3 in production.

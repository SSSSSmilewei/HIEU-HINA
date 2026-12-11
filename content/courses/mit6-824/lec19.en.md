# Lecture 19: Fork Consistency, SUNDR

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

The assigned paper is **Secure Untrusted Data Repository** (SUNDR, 2004); the official reading assignment goes through the end of Section 3.3.2.

## We Have Mostly Ignored Security

- We've mostly ignored security so far. It's a big topic — multiple MIT courses cover it.
- We'll spend a few lectures on it now, at its intersection with consistency and replication.

## Why This Paper?

- We routinely trust storage services: GitHub, Gmail, AFS, Dropbox. Google &c may mean well, but:
  - Maybe the server software or hardware is buggy, even exploitable.
  - Maybe an attacker guessed the server admin password and modified the software.
  - Maybe an employee of the cloud provider is corrupt or sloppy.

## The Problem Is Real!

- The paper cites successful attacks on open source code repositories.
- Troubling: an attacker can then modify source code, perhaps without detection.

## The Goal: Integrity, Not Secrecy

- Can we obtain trustworthy storage from non-trustworthy servers?
- We want "integrity": readers can check that they retrieve correct data, and the server can't forge or hide updates or change the update order — e.g., it can't hide a critical security patch.
- SUNDR's goal is integrity — not secrecy. It uses cryptography only to verify that data is correct.

## Cryptographic Hashes (e.g., SHA-1)

- h = hash(data): h is small, while the data can be large. For SHA-1, h is 160 bits.
- "Secure" means it's not practical to find two different inputs that have the same hash.
- Hashes are used to name data and/or to verify integrity.

## Content-Hash Storage

Suppose you're using a cloud provider's key/value server, and you want to detect if the server corrupts your data. Here's one way:

```
client write(v):
  k = hash(v)
  put(k, v)  -- RPC to server
  return k

client read(k):
  v = get(k)  -- RPC to server
  if hash(v) != k: reject!
  return v
```

Note that k is used in two ways: as a name, and as a hash for validation. If the server corrupts the data, the client's check will fail: this is secure storage with an untrusted server, called "content-hash storage".

## Where Does a Reader Get the Key?

- A reader can't choose keys — the key must be hash(v) — so a reader can't predict keys: it must be told them.
- Keys can, for example, be published on secure web pages. This is often used for secure software distributions.

## Hash Trees

- We can build secure list- and tree-shaped structures out of content-hash storage: files point up to directories, and directories up to a root key.
- The root key allows a client to retrieve and check the whole structure, even if the blocks are stored on an untrusted server.
- The paper calls this a "hash tree".

## The Limits of Content-Hash Storage

- Content-hash storage is not enough for a read/write file system: a key's value cannot change, since key = hash(v). Values are "immutable".

## Digital Signatures Allow Mutable Storage

Digital signatures (e.g., RSA) let the value change while the key stays the same. Each user has a public/private key pair:

```
sig = sign(data, k_priv)
ok = verify(data, sig, k_pub)

client write(k,v) OR UPDATE(k,v):
  put(k, v+sign(v, k_priv))

client read(k):
  v+sig = get(k)
  if verify(v, sig, k_pub) != true: reject!
  return v
```

Note that k and k_priv are totally separate: the value can be modified without changing k. Anyone who knows k and k_pub can fetch the value and check that the owner of k_priv signed that value — though this is not quite "v is the correct value for k"!

## Are Digital Signatures Alone Enough?

- The server cannot forge a signature, so it cannot create arbitrary fake values.
- But the server *can* return an old, correctly-signed value. So it can hide an update; or show different signed versions to different readers; or show old versions for some keys and new versions for other keys. These are serious security problems.
- Also, we'd like a file system, not just individual data items: file names, directories, multiple users, permissions, &c.

## A Stale Value Can Cause Real Trouble

Example: an open source project with two files, x.c and NEWS, stored on a server owned by someone else:

- X: x.c — v1
- A: x.c — v2 fixes a bug
- B: NEWS — announce "bug fixed!"
- C: read NEWS
- C: read x.c
- The server could provide the new NEWS but the *old* x.c! Signatures would be correct — but it's the wrong x.c. SUNDR can prevent this.

## SUNDR's Idea: Sign Each Update Over the Entire File System

- Each update includes a digital signature over the entire file system (FS).
- Thus B's update to NEWS includes a signature reflecting A's updated x.c.
- So if C sees B's updated NEWS, the signature will only check if C also sees A's new x.c.

## The Straw-Man Design (Section 3.1)

- The server stores a complete log of file-system modifications: create, write, rename, delete, mkdir, &c.
- Clients ask the server to append new operations.
- Clients reconstruct the FS content by fetching and playing the entire log.
- Clients also ask the server to append "fetch" log entries.

## Straw-Man Details

Log entries: fetch or modify, user, sig. The signature covers the entire log up to that point. A client's steps:

- Fetch the entire log (other clients now wait).
- Check the log: each entry has a correct signature covering the prior log; each operation is allowed by permissions; this client's last log entry is present (so the client must remember it!).
- Construct the FS state by replaying the logged operations, from the start.
- Append the client's operation, with a signature over the whole resulting log.
- Upload the log (then other clients can proceed).
- The client remembers its signed new entry (on local disk).

Inefficient, but simple to reason about.

## An Example Straw-Man Log

```
mod(x.c), X, sig   -- X creates x.c
mod(x.c), A, sig   -- A applies a crucial security patch
mod(NEWS), B, sig  -- B announces the patch
```

## Forging, Key Distribution, and Hiding

- Could the server forge a log entry? No: it would need to know the private key of an authorized user.
- How do clients know the public keys of authorized users? (1) All clients must be told the public key of the root directory owner. (2) The file system itself stores the public key of each user.
- Could the server hide an entry from C? Yes. Hiding and showing are the only bad things a SUNDR server can do.

## The Fork

What if the server hides A's and B's updates from C?

- C will read, see just X's mod(x.c), and ask to append a fetch() with a signature over what it saw: fetch(), C, sig. C remembers its last operation (fetch(), C, sig). This is the start of a forked log:

```
mod(x.c), X, sig
fetch(), C, sig
```

- The server can continue to let C extend a "forked" log. (We're assuming the server is malicious, and has been modified to trick C.)

## Why the Server Can Never Heal This Fork

Suppose later the server wants to show B's updated NEWS to C. It won't work for the server to show C the "real" log:

```
mod(x.c), X, sig
mod(x.c), A, sig
mod(NEWS), B, sig
```

because C requires that its last operation (its fetch) be in the log. It won't work to insert NEWS before C's fetch:

```
mod(x.c), X, sig
mod(NEWS), B, sig
fetch(), C, sig
```

because C's fetch signature didn't include A's mod(x.c). Nor NEWS after C's fetch:

```
mod(x.c), X, sig
fetch(), C, sig
mod(NEWS), B, sig
```

because B's mod()'s signature didn't include C's fetch. So:

- The server can never show C B's mod(NEWS) — or any future B operation, since B will generate signatures that include its mod(NEWS).
- The server can't show B any future C operation either: it can't show B C's fetch(), since it's not compatible with B's mod(NEWS); and any future C operations will have signatures covering C's fetch.
- But the server *can* continue to give C a separate view of the file system, containing only C's future operations — but not B's.

## Fork Consistency

This is SUNDR's "fork consistency":

- A server can permanently fork users, concealing each other's updates.
- But the server cannot heal a fork — forked forever.

## Is Fork Consistency a Good Outcome?

- It's not ideal that SUNDR allows fork attacks. But a fork will be disruptive, since hiding an update hides all future updates from that user — so it's likely to be detected after a while.
- Users can detect a fork if they can communicate outside of SUNDR — e.g., an e-mail asking "what do you think of my last update?"
- Given the assumptions, it seems the best one can do.

## Why Log fetch() Operations?

The question: why include fetch() in the log? (Think it through — the official paper question asks exactly this.)

## The Straw-Man Is Not Practical

- The log keeps growing!

## Serialized SUNDR: Store State, Not Logs (Section 3.3)

Here's a simplified overview of Section 3.3 ("Serialized SUNDR"). The idea: store the current file-system (FS) state, not a log of operations (figure 2).

- A hash tree mimicking an FS directory/file tree. It can't be directly updated, but...
- A signed "handle" object contains the current root hash, under a known, unchanging key.
- To update: create a new hash tree, sign the root hash and update the handle, and delete the old tree.
- But: there are multiple users, each with their own public/private key, and users might not fully trust each other — a single root writeable by all would be too fragile.

## A Tree per User

- Idea: a tree per user (with a signed handle); the FS is the union of the trees. Each user's tree holds just that user's files. A read fetches all the trees and merges them into a single FS.
- But: we need to enforce fork consistency — i.e., detect if the server is trying to heal a fork — i.e., detect if clients saw different sequences of updates.

## Version Structures and Version Vectors

- User X's tree needs to declare what other trees X saw when X last updated or read the file system, so clients can check that different users' trees form a linear sequence (like the straw-man's signatures over the whole log).
- Idea: each user's tree goes through a sequence of numbered versions. User X's signed handle includes (the paper's Version Structure, figure 3):
  - X's root hash;
  - X's version number;
  - a "version vector" with one number for each other user: when X last read, the version it saw of each other user's tree;
  - a signature (just on the handle block).
- Then clients can compare the numbers in X's and Y's version vectors to decide: do the tree updates form a sequence, with each seeing the previous? Is the server trying to reveal a previously hidden tree?

## A Well-Behaved Example

"A1" is a new signed tree; "1 0 0" is the version vector in A1; time flows downward:

| update | A | B | C |
| --- | --- | --- | --- |
| A1 | 1 | 0 | 0 |
| B1 | 1 | 1 | 0 |
| C1 | 1 | 1 | 1 |
| B2 | 1 | 2 | 1 |

- The version vectors advance one slot (user) at a time. B's latest vv being "1 2 1" means B saw A's version 1 and C's version 1. Anyone who sees B's latest update will then know to demand at least those versions of A's and C's trees.
- The server can't forge vvs because everything is signed. But it can hide the latest trees: serve old signed handles.
- Note in the example that vvs can be ordered (if the server is well-behaved): each is >= the one before in all positions. That means the updates occurred in order, and each saw the previous updates. Clients check that vvs are orderable.

## What If the Server Conceals a Tree Update?

Suppose it conceals B1 from C (it can do that). C's own next update C1 then carries the version vector "1 0 1" (C saw A's version 1, B's version 0, and its own version 1):

| update | A | B | C |
| --- | --- | --- | --- |
| A1 | 1 | 0 | 0 |
| B1 | 1 | 1 | 0 |
| C1 | 1 | 0 | 1 |

- The server cannot afterwards reveal C's update to B. That would reveal C's vv to B, and B would see that B's and C's vvs cannot be ordered. That is, "B1 then C1" is not correct, since then B1 was hidden from C; and "C1 then B1" is not correct, since then C1 was hidden from B.
- And indeed SUNDR's version-vector scheme enforces fork consistency — and it's much cheaper than the straw-man's signatures over the whole log.

## Take-Away Ideas

- The dream of trustworthy service from untrusted servers.
- Fork attacks.
- Hash trees.
- Version vectors.

## Next Lecture

- Bitcoin versus fork attacks.

## Paper Reading Guide

- The official reading assignment stops at the end of Section 3.3.2. In the Section 3.1 straw-man, focus on why *both* fetch and modify operations are logged and signed over the whole log prefix — and on exactly what a malicious server can still do (hide) and can never do (forge, or heal a fork). The official paper question asks precisely why fetch() entries are needed.
- Section 3.3 ("Serialized SUNDR") replaces whole-log signatures with per-user hash trees (the paper's "i-tables") and signed handles containing a Version Structure: root hash, version number, and version vector (figure 3). Understand why each user has a separate tree — so that permissions hold even if the server conspires with a malicious user (see the FAQ) — and how a reader merges all trees into one FS view.
- Practice checking version vectors for orderability on the A1/B1/C1/B2 example and on the forked variant; make sure you can explain why unorderable vectors prove that the server hid an update from someone.
- Keep integrity and confidentiality separate: SUNDR provides integrity only, not secrecy; users could encrypt file contents for confidentiality. Per the FAQ, hashing (SHA-1, about 10 cycles per byte) is cheap, signatures are the expensive part, and i-handles can carry a small log of changes so that recently-checked clients catch up quickly.

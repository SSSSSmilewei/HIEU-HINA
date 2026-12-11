# Lab 2: Key/Value Server (Official Local Lab)

> This page follows the official MIT 6.5840 materials (© MIT), lightly edited. For internal study use only.

## Goals and Background

In this official lab you build a key/value server on a single machine: the network may drop messages, yet each Put operation must execute at-most-once and the operations must form a linearizable history. You will also use this KV server to implement a distributed lock — exactly the conditional-write idea behind the locks of ZooKeeper and etcd. Later labs replicate a server like this one so that it tolerates server crashes.

The interface carries a version number, the key design of this lab:

```go
// From the official skeleton (src/kvsrv1/rpc/rpc.go; you don't modify it):
//   Put(key, value, version)
//       install/replace the key's value iff version equals the server's
//       current version for the key; on a match the server also increments
//       the key's version.
//       version == 0 creates a new key; the server then stores version 1.
//       version  > 0 on a missing key -> return rpc.ErrNoKey.
//       version mismatch             -> return rpc.ErrVersion.
//   Get(key)
//       return the current (value, version);
//       missing key -> return rpc.ErrNoKey.
```

Keys and values are strings; the version number records how many times the key has been written. The official lab write-up gives two uses for per-key versions: implementing locks with conditional Put, and ensuring at-most-once semantics for Puts when the network is unreliable and the client retransmits — a Put executes only if the version matches, so a retransmitted copy finds the version changed and gets `rpc.ErrVersion` back instead of executing a second time.

The official write-up: https://pdos.csail.mit.edu/6.824/labs/lab-kvsrv1.html — this page already covers the essentials; the link is supplementary only.

## Architecture

The official skeleton lives in `src/kvsrv1` (the lock skeleton in `src/kvsrv1/lock`), with three roles:

- **Clerk (client.go)**: the library clients use, exposing `Put(key, value, version)` and `Get(key)`; internally it sends RPCs to the server and handles retries — the retry logic is what you will change.
- **Server (server.go)**: implements the Put / Get RPC handlers and maintains an in-memory map: key → (value, version).
- **rpc package (rpc/rpc.go)**: the requests, replies, and error values (`rpc.ErrVersion`, `rpc.ErrNoKey`, `rpc.ErrMaybe`); read it once, you don't need to modify it.

The data flow of one call:

```text
app -> Clerk.Put/Get --RPC request--> server handler
        ^                                 |
        |                                 v
        +-------- RPC reply ------------- map: key -> (value, version)
        (OK / rpc.ErrVersion / rpc.ErrNoKey; the Clerk may retry or
         return rpc.ErrMaybe to the application)
```

The lock (`src/kvsrv1/lock/lock.go`) sits entirely on top of this interface: `MakeLock(name)` creates multiple independent locks (different names, different locks); `Acquire` and `Release` may store lock state only by calling `lk.ck.Put()` and `lk.ck.Get()` — a lock client keeps no lock state of its own.

The network is simulated by the official tester, which may delay, reorder, or discard RPC requests and replies. A Clerk observes the world only through whether a reply arrives: `clnt.Call()` returning `false` means no reply arrived within the timeout interval — it cannot tell whether the request or the reply was lost.

## Implementation Steps

### Part 1: KV Server with a Reliable Network

- **What to do**: add the RPC-sending code to the Clerk Put/Get in `client.go`; implement the Put and Get handlers in `server.go`.
- **Official requirement**: pass the Reliable tests: `TestReliablePut`, `TestPutConcurrentReliable`, `TestMemPutManyClientsReliable`.
- **Suggested approach**: the handlers just translate the interface semantics — Get looks up the map; Put compares versions, writes only on a match and increments the version. Don't miss the error paths: version mismatch replies `rpc.ErrVersion`; for a missing key, Get replies `rpc.ErrNoKey`, and so does a Put with version greater than 0.
- **How to self-test**: `cd src && make RUN="-run Reliable" kvsrv1`.

### Part 2: Implementing a Lock with the KV Clerk (Reliable Network)

- **What to do**: implement `Acquire` and `Release` in `src/kvsrv1/lock/lock.go`.
- **Official requirement**: only one client can successfully Acquire a given lock at a time; others must wait until the holder calls Release. Locks are independent and identified by name. Official hint: each lock client needs a unique identifier — generate one with `kvtest.RandValue(8)`.
- **Suggested approach**: store the lock state under a key named after the lock. Acquiring is a conditional write: first `Get` the current (value, version); if the lock is free (the value is the empty marker, or the key doesn't exist yet), `Put(key, my identifier, the version you read)` — the version condition ensures that of concurrent acquirers exactly one wins; losers get `rpc.ErrVersion` and loop back to retry. Release has the holder write the "empty" marker back with the current version. Who holds the lock and whether it is free are encoded entirely in the value, never in local variables.
- **How to self-test**: `make RUN="-run Reliable" lock1`. Official note: before you implement the lock, the first two tests (single client) will also pass; mutual exclusion is really tested by `TestOneClientReliable` and `TestManyClientsReliable`.

### Part 3: KV Server with Dropped Messages

- **What to do**: change the Clerk — when `Call()` times out and returns false, resend the same RPC until a reply arrives; the official suggestion is `time.Sleep(100 * time.Millisecond)` before each retry. No server changes are needed.
- **Official requirement**: resending a Get is inherently safe because it doesn't modify server state; a Put is safe to resend because the server executes it conditionally on the version — if the first Put already executed, the retransmitted copy just earns `rpc.ErrVersion`, never a second execution.
- **The key trap (the passage the official text explains most carefully)**: when a Clerk receives `rpc.ErrVersion` **after a retry**, it cannot tell whether the first Put executed or not — the first RPC may have executed with its successful reply discarded by the network, so the server replied `ErrVersion` only to the retransmitted copy; or another Clerk updated the key before the first RPC arrived, so neither copy executed and both got `ErrVersion`. Hence `Clerk.Put` must return `rpc.ErrMaybe` to the application and leave the case to it; only when the **initial** (not retransmitted) Put RPC gets `ErrVersion` do you know for sure the Put was not executed, and may return `rpc.ErrVersion` to the application.
- **How to self-test**: `make kvsrv1`, then `cd kvsrv1 && go test -v -race`; `TestUnreliableNet` must pass.

### Part 4: A Lock over an Unreliable Network

- **What to do**: make the lock correct in a world where the Clerk retries and a Put may return `rpc.ErrMaybe`.
- **Official requirement**: pass all lock1 tests, including `TestOneClientUnreliable` and `TestManyClientsUnreliable`.
- **Suggested approach**: handle the "uncertain" outcomes inside the acquire loop: on a conditional Put returning `rpc.ErrMaybe`, use a `Get` to see who holds the lock now — if it is you, you acquired it; if it is someone else, keep waiting. A crashed holder never releasing the lock is out of scope here (officially: clients don't crash in this lab; real systems use lease expiry to release on behalf of a crashed client).
- **How to self-test**: `make lock1`, then `cd kvsrv1/lock && go test -v -race`.

## Local Testing

How to run the tests (from the `src` directory; the official instructions start with a `git pull` for the latest skeleton):

```bash
$ make kvsrv1                      # build and run all kvsrv1 tests
$ make RUN="-run Reliable" kvsrv1  # run only the Reliable tests
$ cd kvsrv1 && go test -v -race
$ make lock1                       # build and run all lock1 tests
$ cd kvsrv1/lock && go test -v -race
```

Each passing test prints a line `... Passed -- time 0.12s #peers 1 #RPCs 5 #Ops 5`, meaning: real time in seconds, the number of peers (always 1 in this lab), the number of RPCs sent (including client RPCs), and the number of key/value operations executed (Clerk Get/Put calls). Magnitudes from the official sample output: the full kvsrv1 suite takes about 60 seconds, lock1 about 12 seconds.

How to read common failures:

- Right after cloning, `TestReliablePut` fails with `Put err ErrNoKey` — expected: the handlers aren't implemented yet, the skeleton must fail.
- `-race` reports a data race: the official advice is to add locking from the very start, because "the need to avoid deadlocks sometimes affects overall code design"; the tester runs with the race detector by default.
- `TestUnreliableNet` fails: first check that the Clerk maps "ErrVersion after a retry" to `rpc.ErrMaybe` (see Part 3), then that it waits 100 milliseconds before resending.
- The lock's `TestManyClientsUnreliable` fails: most likely a lost acquire is being mistaken for a won one — check the version comparison in the conditional write, and whether `Get` is used to double-check after a `rpc.ErrMaybe`.

## Common Pitfalls

- The Put version test is "equal means execute": only a version equal to the server's current version writes and increments; anything else gets `rpc.ErrVersion` — don't accidentally write "greater or equal".
- Creating a key takes version 0 only, and the server then stores version 1; a version greater than 0 on a missing key is `rpc.ErrNoKey` — the server won't treat it as 0.
- "ErrVersion after a retry" does not mean "was never executed" — only an ErrVersion on the initial send proves the Put didn't execute; after a retry you must report `rpc.ErrMaybe`. This is the most carefully argued passage of the official text and the easiest mistake in this lab.
- Sleep 100 milliseconds before retrying (official suggestion); don't hammer the server with instant resends.
- Generate each lock client's unique identifier with `kvtest.RandValue(8)`; if two clients share an identifier, mutual exclusion silently breaks.
- A client that crashes while holding a lock never releases it: the official text says you may ignore this here; real systems (ZooKeeper, etcd and the like) release on behalf of the crashed client via lease expiry.
- An exactly-once Put (one that never yields ErrMaybe) is out of reach for this design: the official text says that would require the server to keep state per Clerk — precisely the dedup-table idea of the later Raft-based kv lab.

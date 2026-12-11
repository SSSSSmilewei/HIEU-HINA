## Background

Key-value databases (KVDBs) are among the most common persistence components in modern systems. Databases provide ACID guarantees, and **crash consistency** is the heart of the persistence story: the system may lose power, panic, or get `kill -9`ed at any moment, and after a restart it must come back consistent — no corruption, no lost committed operations, no unrecoverable half-written state. This problem is adapted from MiniLab M9 of Nanjing University's Operating Systems course (Spring 2026): an embedded, crash-consistent KV database, `libkvdb`.

## Task

Implement the four functions declared in `kvdb.h` inside the starter file `kvdb.c` (the interface matches the official lab exactly):

```c
int kvdb_open(struct kvdb_t *db, const char *path);
int kvdb_put(struct kvdb_t *db, const char *key, const char *value);
int kvdb_get(struct kvdb_t *db, const char *key, char *buf, size_t length);
int kvdb_close(struct kvdb_t *db);
```

- The database is a regular file in the current directory (named by the driver, `judge-db.kv`); the file format and the internal state behind `struct kvdb_t` are **yours to design** (`kvdb.h` hides the state behind an `impl` pointer; allocate it in `kvdb_open`).
- **Process-safe and thread-safe**: multiple threads in multiple processes may open the same database concurrently; a key written by one process/thread is readable by the others.
- **Crash consistency**: the `write` syscall gives no atomicity (a write may land only partially). After the file is **truncated at an arbitrary byte offset**, `kvdb_open` must still succeed, and every key must read back either "some complete value ever written" or "not present" — never corrupted garbage.
- A `kvdb_put` returning 0 counts as committed — committed operations must not be lost (`fsync`/`fdatasync` is your friend).
- `kvdb_get` copies the value into `buf` (at most length−1 bytes, `\0`-terminated) and returns the number of bytes copied; it returns −1 for a missing key.

The driver (read-only `test_kvdb_hiana.c`) reads one word from standard input to pick a phase: `basic` (single-threaded most-recent-write visibility, overwrite, reopen), `crash` (write 6 keys, then truncate the file to 6 fixed offsets one by one, reopening and checking all keys after each cut), `threads` (2 threads write 60 keys each, verified after joining), `multiproc` (a child process writes, the parent reads). Property checks happen inside the driver and print `xxx ok` / `xxx FAIL`; any implementation satisfying the specification prints exactly the same output.

## Input

One word per line: `basic`, `crash`, `threads`, or `multiproc`.

## Output

Several lines of `check ok` (or `FAIL`), ending with `driver-exit ok` (or `FAIL`). Values printed in the single-threaded part are uniquely determined (most-recent-write visibility); the concurrent and crash parts are property checks performed by the driver.

## Examples

With input `basic` the reference solution prints:

```text
open ok
put ok
get ok
...
driver-exit ok
```

## Notes

- "Append-only log + per-record checksum" is the easiest format to get right: `kvdb_open` replays the log in order and drops the trailing record whose checksum fails (exactly the part torn by a crash); each `put` appends, calls `fdatasync`, then returns.
- Concurrent multi-process writers on one file need `flock` (or `fcntl` record locks); multiple threads additionally need an in-process mutex. The official "get returns the value of the most recent put in a global order" is deterministic in the single-threaded cases; the concurrent cases are covered by the driver's property checks.
- The most common architecture is `kvdb_open` replaying the log into an in-memory index and `get` serving from memory; when replaying a truncated file, **stop** at the first checksum failure instead of crashing.

## Constraints

- Keys and values are strings of at most 100 bytes; each phase writes at most 200 KB in total.
- Time limit 4000 ms (compiled with `-pthread`), memory limit 256 MB.

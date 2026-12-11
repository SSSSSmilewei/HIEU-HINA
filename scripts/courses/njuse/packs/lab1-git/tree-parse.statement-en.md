## Background

A git tree object stores "one directory" as a byte string: entries concatenated back to back, each being `mode + space + name + \0 + 20 raw hash bytes`. The mode is ASCII (regular file `100644`, executable `100755`, directory `40000`, ...), and names carry no trailing slash. Read a tree and you have read the essence of a git snapshot. This problem (adapted from the Git-internals part of Lab 1 of Nanjing University's Generative Software Engineering course, Fall 2026) asks you to parse a tree object body and report both its content and its identity.

## Task

Read a hexadecimal text from standard input (any case; line breaks and spaces allowed). It is the byte encoding of a tree object **body** (without the `tree <len>\0` header). Parse all entries, then print:

- First line: the hash of this tree object itself (apply the hash-object rule: `sha1(b"tree <byte count>\0" + body)`);
- Then one line per entry: `<mode> <name> <40-char lowercase hex hash>`, in stored order.

## Input

A hexadecimal text (arbitrary whitespace allowed); at most 64 KB of bytes, at least 1 entry.

## Output

The tree's own hash on the first line, then one `mode name sha` line per entry.

## Examples

A tree with two entries (a regular file named `readme.txt` and a directory named `src`):

```text
31303036343420726561646d652e747874000000
0000000000000000000000000000000000003430
3030302073726300111111111111111111111111
1111111111111111
```

(The body is `100644 readme.txt\0` + 20 `00` bytes + `40000 src\0` + 20 `11` bytes.) Output:

```text
f77c229266e4f005a63856e393963638c803a9ea
100644 readme.txt 0000000000000000000000000000000000000000
40000 src 1111111111111111111111111111111111111111
```

## Notes

- First turn the hex text back into bytes (strip all whitespace, then decode two digits at a time with `int(s, 16)`), then scan from the start: everything up to a `\0` is `mode name`;
- Names are UTF-8 text; entry lengths vary — locate entries by `\0`, and do not assume the mode is always six digits (`40000` has five);
- The 20-byte child hashes are printed as 40-character lowercase hex;
- Verify locally: `git cat-file -p <hash>` (after writing the object into a repository, or with `git mktree < entries`).

## Constraints

- At most 256 entries, names at most 200 bytes; the hex text is at most 128 KB.
- Time limit 2000 ms, memory limit 256 MB.

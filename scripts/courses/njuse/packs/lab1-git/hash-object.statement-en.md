## Background

Git's object model is the foundation of version management: every piece of content (blob, tree, commit, tag) gets a 40-hex-digit SHA-1 hash computed over the header "type + length" concatenated with the raw bytes. The two plumbing commands `git hash-object` and `git cat-file` expose exactly this machinery. This problem (adapted from the Git-internals part of Lab 1, "Version Management and the Personal Digital Assistant", of Nanjing University's Generative Software Engineering course, Fall 2026) asks you to implement it — once you understand the object model, branches, merges, and rebase stop being black boxes.

## Task

Read from standard input: the first line is the object type (one of `blob`, `tree`, `commit`, `tag`); every byte after it, up to end of input, is the object body. Compute and print the object hash:

```text
sha1( b"<type> <byte count>\0" + body )
```

- The header matches git exactly: the type, one space, the byte count in decimal, one `\0` byte, then the raw body;
- The body is **every byte after the first line's newline** (preserved verbatim, including blank lines and the trailing newline);
- Print the 40-character lowercase hex hash on one line.

## Input

One word on the first line (the type), then arbitrary bytes (possibly empty, possibly multi-line).

## Output

One line: the 40-character lowercase hex hash.

## Examples

Input (the words `hello world` followed by a newline):

```text
blob
hello world
```

Output:

```text
3b18e512dba79e4c8300dd08aeb37f8e728b8dad
```

This is the classic example from the git documentation — `git hash-object` produces the same hash for the same input. One more: `blob` with an empty body (input contains only the first line) yields `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391`, the object id of an empty file in git.

## Notes

- Read everything at once with `sys.stdin.buffer.read()`; every byte after the type line belongs to the body — line breaks in between and at the end **included**;
- `hashlib.sha1(...)` takes the concatenated bytes; the length is decimal ASCII (`str(len(body)).encode()`);
- To verify locally: `git hash-object --stdin` and `git cat-file -p <hash>`.

## Constraints

- Body at most 64 KB; any of the four types may appear.
- Time limit 2000 ms, memory limit 256 MB.

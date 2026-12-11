# Lab 1: MapReduce (In-Site Judge)

> This page follows the official MIT 6.5840 materials (© MIT), lightly edited. For internal study use only.

## What This Lab Is About

MapReduce is the distributed computing framework from Dean and Ghemawat's 2004 paper: application programmers write just two functions, Map and Reduce, while the framework takes care of input splitting, parallel execution, fault tolerance, and load balancing — a few dozen lines of code can run across a large cluster. Official Lab 1 (lab-mr.html) asks you to build a complete distributed MapReduce in Go: a coordinator hands tasks to workers; workers fetch them over RPC, read the input files, and write intermediate key/value pairs into local intermediate files (`mr-X-Y`); reduce tasks merge everything into `mr-out-X`. Workers also crash, and the coordinator must re-assign their tasks to another machine within ten seconds.

The in-site version pulls out the core logic that **best tests whether you actually understand MapReduce**, turning it into two deterministic "standard input → standard output" judged problems: word count and an inverted index — exactly the two applications the official lab specifies (`mrapps/wc.go` and `mrapps/indexer.go`). Concurrency, RPC, and crash recovery are all out of scope; the three stages — Map splitting words, Shuffle partitioning by `ihash(word) % R`, and Reduce aggregating — must produce output exactly matching the real framework.

## The In-Site Problems

Both problems are single-file Go: read standard input, write standard output. They are independent, but doing them in order is best — the second reuses the first problem's `ihash`.

### mr-wordcount: Word Count

Implement the three core stages with the official semantics. **Map**: split each input file's content into words; each occurrence of a word emits an intermediate pair `(word, "1")`. **Shuffle**: pairs are assigned to one of $R$ reduce tasks by `ihash(word) % R`. **Reduce**: sum the occurrences of every word within its partition. The hash is defined as (you must use exactly this one):

```text
h = 0
for each byte b of the word, left to right: h = (h*33 + b) mod 2^31
```

**Input**: the first line holds two integers $N$ and $R$ ($1 \le N \le 8$, $1 \le R \le 6$, at most 2000 words in total). Then $N$ lines follow; the $i$-th line holds the contents of input file $i$: words separated by single spaces (lowercase letters and digits, length 1–20, at least one word per line).

**Output**: print partitions $0..R-1$ in order; within each partition, words in byte order, one per line as `word count`. This is exactly the merge of all `mr-out-*` files in the real framework, sorted by (partition, word).

Sample input (`the` appears 4 times, `fox` twice, `dog` twice):

```text
3 2
the quick brown fox
the lazy dog
the fox and the dog
```

Sample output:

```text
brown 1
dog 2
lazy 1
and 1
fox 2
quick 1
the 4
```

### mr-inverted: Inverted Index

Official Lab 1 runs two jobs on your framework; this is the second one: for every word, output the list of files that contain it. **Map**: for every word $w$ in file $f$, emit the intermediate pair $(w, f)$. **Shuffle**: partition by `ihash(w) % R` (same hash as the previous problem). **Reduce**: merge and deduplicate the file list of every word. The essence of MapReduce is on full display here: the value changes from a count to a filename, the aggregation from a sum to a set union — and the framework itself needs no change at all.

**Input**: the first line holds two integers $N$ and $R$ ($2 \le N \le 8$, $1 \le R \le 6$). Then $N$ lines follow, each `filename word word …`: filenames are distinct (lowercase letters and digits, length $\le 20$), with 1–30 words per line.

**Output**: partitions $0..R-1$ in order; within each partition, words in byte order, one per line as `word f1,f2,f3` — the file list sorted by filename, deduplicated, joined by commas.

Sample input (three files f1, f2, f3):

```text
3 2
f1 apple banana apple
f2 banana cherry
f3 apple date banana
```

Sample output:

```text
apple f1,f3
date f3
banana f1,f2,f3
cherry f2
```

In the sample above, `apple` appears in f1 and f3, and `banana` in f1, f2, and f3 — each output line reads "this word → which files mention it".

## Submitting and Judging

On this item's page, click "打开作业台" (open the assignment workbench) to enter the IDE: problem statement on the left, code editor on the right. Each problem provides one editable Go file (such as `mr-wordcount.go`); after you submit, the judge compiles and runs it, comparing standard input/output case by case, with results displayed per case like LeetCode.

All public sample inputs and expected outputs are visible on the problem page; a set of hidden cases also counts toward the final verdict, so hard-coding the samples won't pass. Self-test locally with `go run` against the samples before submitting.

## Relation to the Official Lab

The official Lab 1 is a full multi-process system: workers talk to the coordinator over RPC and run in parallel (the tests explicitly check parallelism), crashed tasks must be re-executed elsewhere within ten seconds, output must be written crash-safely (temp file plus atomic rename), and everything is graded by the official tests in `make mr` (which runs `go test -race` inside). The in-site version cuts that entire concurrency surface and focuses on the protocol rules themselves; once both problems are correct, follow the official lab HTML to build the full version (`git clone git://g.csail.mit.edu/6.5840-golabs-2026`) — by then the thinking is already in place and what remains is mostly engineering and debugging.

## Common Pitfalls

- `ihash` must be copied verbatim from the statement: iterate bytes (not runes) left to right, multiply by 33, add the byte, mod `2^31` each step. Substituting another hash or iterating runes gets every partition wrong — a reduce task only reads "the share of every map output that belongs to its own partition", and inconsistent partitioning can never reassemble all the values of a key.
- The output order is "by partition first, then lexicographically within a partition", not globally lexicographic; treating the output as one global sort is the most common mistake.
- In the inverted index, the same word appearing several times in one file makes Map emit duplicate pairs; they must be deduplicated with set semantics, not counted repeatedly.
- Pitfalls from the official lab (for the full version): Go RPC sends only struct fields whose names start with capital letters; zero out the reply struct before calling `call()` — calling with stale fields may silently return wrong results.
- The official lab's defense against half-written files: write a temp file first, then atomically rename it with `os.Rename`, so a reader sees either the old file or the complete new one.

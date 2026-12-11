> This page was written by the HINA Association based on the official CMU 15-213 lab handouts (csapp.cs.cmu.edu/3e/labs.html) for bilingual teaching on our platform; the labs belong to and are copyrighted by the original course staff, and are used only for non-commercial learning within our school.

## Lab Notes: The Simulator and the Blocked Transpose

Cache Lab has two halves. Part A: a cache simulator—it reads a valgrind-style memory trace and models an LRU set-associative cache under given parameters, counting hits, misses, and evictions. Part B: a blocked matrix transpose—driving conflict misses below a threshold under a fixed cache configuration. The former drills 'implementing memory-hierarchy semantics exactly'; the latter drills 'designing algorithms from locality'. Together they are the lab counterpart of Lectures 11–12 (the memory hierarchy and caching).

Both halves can be written and judged on-site: Part A's simulator is edited as `csim.c` in the browser and judged against a fixed set of traces by comparing the three numbers `hits`/`misses`/`evictions`; Part B's transpose is edited as `trans.c` and judged in two steps—checking transpose correctness on 32x32, 64x64, and 61x67, then timing a 512x512 matrix against the built-in naive transpose and requiring your blocked version to finish within 75% of the naive time. This page gives the specs, the ideas, and checklists for both parts.

### 1. Warm-Up: A Three-Minute Refresher

The memory hierarchy is a pyramid: higher levels are faster, pricier, and smaller. Right under the CPU registers sits the cache—a small store holding 'recent copies of main memory'. Every access first consults the cache: found means a hit; not found means a miss, which fetches from the next level and installs an entire block into the cache; when space runs out, an old block is evicted to make room.

A cache is organized as 'sets x lines (ways) x blocks': once the set index is carved from the address, an address can live in exactly one set; within the set, any of its $E$ lines may hold it, each line storing a data block and its tag. $E = 1$ is the direct-mapped cache—every address has exactly one home line, so two addresses sharing a set can only evict each other, which is precisely the source of Part B's pain; with $E > 1$, the new block picks one of $E$ lines by a replacement policy—LRU (least recently used) here. Aligning the vocabulary:

| Term | English | Meaning |
| --- | --- | --- |
| hit | hit | the accessed data is in the cache |
| miss | miss | not in the cache; fetch from a lower level |
| eviction | eviction | no free line in the set; a line is kicked out for the new block |
| set | set | the container an address maps into by its set index |
| line / way | line / way | a storage slot within a set, holding one block |
| block | block | the minimum unit of transfer between cache and memory |
| tag | tag | the high address bits stored in a line, checked for identity |
| LRU | least recently used | evict the least recently used line in the set |

### 2. Part A: The LRU Cache Simulator csim

#### 1.1 Trace Format

Each line of the input trace is one memory access in the form 'operation address,size'. There are four operations: `L` (load), `S` (store), `M` (load then store), and `I` (instruction load, no leading space). Part A models a data cache, so `I` lines are ignored unconditionally—the single most-missed rule. Sample lines:

```text
 L 10,4
 S 18,4
 L 20,4
 M 24,4
I  004005b6,5
```

An `M` counts as two accesses—first a load, then a store: the load may miss, but the store that follows always hits (the data was just brought in). So a missing `M` counts 1 miss + 1 hit; a hitting `M` counts 2 hits. An eviction happens only on a miss into a set with no empty line, when a victim must be evicted.

#### 1.2 Parameters and the Address Split

The cache geometry is fixed by three parameters: $S = 2^s$ sets, $E$ lines per set, $B = 2^b$ bytes per block. Each on-site trace ships with fixed parameters (matching official `csim`'s `-s -E -b` command line). A 32-bit address splits into three fields:

$$
\text{tag} = \text{addr} \gg (s+b),\quad \text{set} = (\text{addr} \gg b) \& (2^s - 1),\quad \text{offset} = \text{addr} \& (2^b - 1)
$$

Same set and same tag means a hit. Note the trace's size field (bytes accessed) does not affect the verdict in this model—hit or miss depends only on the line containing the address; an access straddling two lines still counts as one access under official `csim-ref` semantics.

#### 1.3 Hand Computation: A Minimal Example

Before writing code, pin the semantics down by hand on a mini example. Take $s=1$, $E=1$, $b=1$: two sets, one line each, two bytes per block. Run this five-line mini trace (no `I` lines—they are ignored anyway):

```text
 L 0,4
 L 2,4
 L 0,4
 S 4,4
 M 6,4
```

Line-by-line verdicts: `L 0`—address 0 has set $(0 \gg 1) \& 1 = 0$, tag 0: a cold miss. `L 2`—set 1, tag 0: miss. `L 0`—set 0 already holds tag 0: hit. `S 4`—set $(4 \gg 1) \& 1 = 0$, tag 1: set 0 is full, evict tag 0: miss + eviction. `M 6`—set $(6 \gg 1) \& 1 = 1$, tag 1: set 1 is full, miss + eviction; the store half of `M` then counts a hit by the 'just loaded' rule.

Totals: `hits:2 misses:4 evictions:2`. If your hand count differs, reconcile against the semantics above—nine out of ten simulator bugs start from misremembering exactly these rules.

#### 1.4 Simulator Logic and Data-Structure Advice

The per-access decision order: select the set, then search its lines for a valid line with a matching tag—a match is a hit, and you refresh its recency; no match is a miss, incrementing misses; if the set has an invalid line, fill it, otherwise pick the least-recently-used victim (incrementing evictions) and fill it. The three counters accumulate independently and print once at the end.

Data-structure advice: represent a set as an array of lines, each line carrying three fields—valid bit, tag, and a last-use timestamp; keep a global clock that ticks once per access; on a hit or a fill, set the line's stamp to the current tick, and on eviction pick the smallest stamp in the set. This 'timestamp' scheme is the least code; a doubly-linked list or queue for strict LRU also works, but mind the update ordering. A reference skeleton:

```c
typedef struct {
    int valid;
    int tag;
    unsigned long stamp;  /* last-use tick; larger = more recent */
} line_t;

/* line_t sets[1 << s][E]; on every access: tick++;
   hit/fill  -> sets[set][k].stamp = tick;
   evict     -> victim = line with the smallest stamp in the set */
```

#### 1.5 Part A Judging

On-site judging uses a fixed trace set (covering: all hits, cold-start all-misses, conflict replacements, mixed `M` traffic, and a large stress trace), with semantics identical to official `csim-ref`: `I` ignored, `M` counted twice, `S` and `L` treated alike. Only the counter string (`hits:x misses:y evictions:z`) is compared, not your internals. The hidden traces include cases built specifically to beat a sloppy LRU—forgetting to refresh stamps on hits, or slipping into FIFO, will be caught.

### 3. Part B: The Blocked Matrix Transpose trans

#### 3.1 Setup and Thresholds

Part B fixes the cache geometry: $s = 5$, $E = 1$, $b = 5$—32 sets, 1 line each, 32 bytes (8 ints) per line: a 1KB direct-mapped cache. Both `A` and `B` are int arrays; the task is `B[j][i] = A[i][j]`, with no changes to the declarations and no recursion. Correctness is the hard gate. **On-site judging**: the three sizes are correctness-checked against seeded data (the hidden case reseeds and reruns), and the performance gate times a 512×512 matrix—your implementation and the built-in naive transpose each get 3 timed rounds (best kept), and your blocked version must finish within **75%** of the naive time (small sizes fit in L1 and show no blocking benefit, hence the L2-busting timing matrix). **The official grading** counts misses; its thresholds for the three sizes (useful as practice targets):

| Size | Miss threshold | Naive ballpark |
| --- | --- | --- |
| 32x32 | at most 300 | about 1183 |
| 64x64 | at most 1300 | about 4700 |
| 61x67 | at most 2000 | about 4400 |

#### 3.2 Why the Naive Transpose Is So Slow

Reading `A` by row is a tailwind (perfect spatial locality), but writing `B` by column is a headwind: as `B[j][i]` varies `j`, each step crosses an entire `B` row—in a direct-mapped cache, one whole column of `B` (fixed `i`) rotates through the same handful of sets, thrashing each other out. The core idea of blocking (tiling): cut the matrix into small tiles and move one tile at a time—'read a small patch, immediately write a small patch'—so both streams concentrate in the few lines the current tile occupies; only when the tile is done does the cache move on to serve the next tile.

Tile size is not guesswork: a 32-byte line holds 8 ints, one row of `A` (32 ints) occupies 4 lines; an 8x8 tile means holding 8 rows (8 cache lines) of `A` and likewise 8 of `B`, and the two sides just barely coexist across 32 sets—that is why 32x32 starts at 8x8. A skeleton (pseudocode; pasting it as-is still misses the threshold, and the diagonal blocks are yours to solve—that is exactly the crux of this part):

```c
for (i0 = 0; i0 < N; i0 += TILE)
  for (j0 = 0; j0 < M; j0 += TILE)
    for (i = i0; i < min(i0+TILE, N); i++)
      for (j = j0; j < min(j0+TILE, M); j++)
        B[j][i] = A[i][j];
```

The skeleton with plain 8x8 tiling runs 32x32 at roughly 343 misses—a few short of the 300 threshold, and the entire gap comes from the diagonal blocks: diagonal elements of `B` map to the same cache sets as those of `A` (the two matrix base addresses are aligned), so a read and a write fight each other. Two standard routes: first, when handling a diagonal tile, read all 8 values of one `A` tile row into 8 local variables (the compiler keeps them in registers, occupying no cache at all), then write them to `B` in one go; second, process diagonal tiles separately as 4x4 sub-tiles. Both routes require you to compute 'which address maps to which set' precisely.

#### 3.3 Computing Conflicts on the Set-Occupancy Table

The occupancy table deserves its own pass, because every 32x32 puzzle lives inside it. Assume both base addresses are 32-byte aligned: one row of $A$ holds 32 ints at 128 bytes—4 cache lines, i.e., the set range $4i$ through $4i+3$ (mod 32). So row $i$ and row $i+8$ occupy the same sets—an 'eight-row cycle'. Inside an 8x8 diagonal tile, $A$'s 8 rows fill all 32 sets and $B$'s 8 rows fill them too; worse, the diagonal elements $A[i][i]$ and $B[i][i]$ land in the same set, and the read and write arrive back to back—the $A$ line just installed is evicted immediately by $B$'s write. 'Friendly fire' within one set: that is the entire story of the gap between 343 and 300. Once you see the table, you understand why 'read into registers first' saves the day: registers occupy no cache, so by the time $B$'s writes arrive, $A$'s lines have already left the building.

#### 3.4 The 64x64 and 61x67 Cases

64x64 cannot copy the 8x8 trick: one row of `A` (64 ints) occupies 8 cache lines, so 8 rows of a tile would need 64 lines—beyond the 32 sets, the tile fights itself. The workable directions are shrinking the tile (4x4 fits and drops misses visibly), or an outer 8x8 pass with an inner 4x4 double-move—two-level blocking balancing 'in-tile locality' against 'bulk transfer'. This tier is a heavy spatial-thinking workout; drawing a set-occupancy table on paper pays off.

61x67 is non-power-of-two: the matrix edges no longer land on tile boundaries, and the mismatched row and column lengths skew the A-to-B mapping, making conflict patterns irregular. The good news: no diagonal special-casing is needed (the matrix is not square, so the two diagonals never sync); the common approach is 16x16 tiles plus separate handling of the right and bottom leftover strips (61 = 3×16 + 13, 67 = 4×16 + 3), with the tile size chosen to keep `A`'s and `B`'s set footprints out of each other's way. The 2000 threshold is generous—correct blocking plus edge handling clears it.

#### 3.5 Part B Judging

On-site judging (`test_transpose_hiana.c`) runs two steps and yields a binary pass/fail verdict (no partial-credit tiers): first, element-by-element correctness checks on 32x32, 64x64, and 61x67 using seeded data (the hidden case reseeds and reruns; any wrong element fails outright); second, a timing comparison on a 512x512 matrix (too large for L2) against the built-in naive transpose (best of 3 timed rounds each), where your blocked version must finish within **75%** of the naive time to print `speedup pass`. Because the on-site judge does not ship valgrind, it does not run an $s=5, E=1, b=5$ miss-counting simulator for tiered scoring; the official 300 / 1300 / 2000 miss thresholds above remain useful local practice targets, and a solid 8x8 / 4x4 blocked transpose typically takes 25–45% of the naive runtime, clearing both the official thresholds and the on-site timing gate.

The official local flow maps onto on-site judging as follows, for cross-checking the official README:

| Official local step | What it does | On-site counterpart |
| --- | --- | --- |
| `./test-csim` | Checks the three counters against 8 official traces | Part A judging with a fixed trace set (hidden traces included) |
| `./test-trans -M .. -N ..` | Captures transpose accesses, counts misses with `csim-ref` | Correctness checks on 3 sizes + 512x512 timing comparison (at most 75% of naive time) |
| `./driver.py` | Aggregates Part A and Part B scores | Per-part pass/fail status on the assignment page |

### 4. Working Order and Debugging Tips

Proceed in this order, collecting feedback at every step before the next:

1. Finish Part A first and pass all fixed traces—it is the instrument for every later analysis (you can even count misses for your transpose with your own simulator, once it agrees with the official semantics).
2. Part B starts at 32x32: submit a naive transpose first to see the miss baseline in the verdict, then add the 8x8 skeleton, then attack the diagonal tiles.
3. After 32x32 passes, do 64x64: measure a 4x4 baseline first, understand 'how many cache lines a tile occupies', then decide whether two-level blocking is needed.
4. Do 61x67 last: apply the same intuition, focusing on tile size and the leftover edge strips.
5. Re-run the full three-size judging after every change so a tile tuned for 64x64 does not regress 32x32.

Debugging tips: keep a 'set occupancy table'—a matrix row's cache-set range is its row number times row bytes divided by the cache line size; wherever the two matrices' ranges overlap is a conflict point. Rehearse tile changes on this table first and you save half your submissions. Another lever is the order of accesses inside the inner loops: within one 8x8 tile, batching reads before writes and moving row by row reshapes the miss profile dramatically.

### 5. Common Pitfalls

- Counting `I` lines in Part A—the data cache ignores instructions; the tally will be way off.
- Recording `M` as one access: you dropped the guaranteed-hit store, shorting your hits.
- The eviction criterion: count only 'miss into a full set requiring a kick'; a miss into a set with an invalid line is not an eviction.
- Extracting the set index wrong: the correct move is right-shift $b$ then mask with $(2^s-1)$; reverse the order and everything breaks.
- LRU refresh timing: a hit must also refresh the stamp, or you degrade to FIFO—hidden traces target exactly this.
- Wiring the official `csim` into your local Part B loop is a time sink—hand-derive the conflict source first, then reshape the tiles.
- Blindly swapping 16x16 or 4x4 tiles in the 32x32 case: too-small tiles mean more misses; count 'how many cache lines a tile occupies'.
- Forgetting the 61x67 edges: looping to `i0+16` runs out of bounds and fails the correctness step.
- Modifying `A`: only reading `A` is allowed; the judge compares `A` against its original contents.
- Declaring big arrays or recursing inside the transpose—both are banned and rejected by the judge.
- Trusting a locally tuned tune blindly: the local scripts and the site judge share the cache geometry, but undefined behavior (out-of-bounds, type punning) can crash on either side at a different spot; the verdict names the exact row and column.
- Counting another eviction for the store half of `M`: the eviction (if any) was already counted with the load miss; the store's hit never evicts.

### 6. Self-Check Checklist

- Part A: all three counters match the reference on sample traces, and you can justify every `M`, `I`, and eviction behavior.
- Part A: in the timestamp scheme, both 'refresh on hit' and 'refresh on fill' are in place.
- Part B: correct transposes on all three sizes, no out-of-bounds, no modification of `A`.
- Part B: passes the on-site 3-size correctness checks and 512x512 timing gate (at most 75% of naive time); if running the official local scripts, 32x32 within 300 and 64x64 / 61x67 within their thresholds.
- You can narrate, against your own code, the origin of every conflict miss inside an 8x8 tile.
- Local and on-site judging agree; when they don't, suspect your cache-geometry understanding first, not the judge.

The official writeup `cachelab.pdf`, the handout (`cachelab-handout.tar`), and reference traces are in this lab item's resources; the official self-test commands `./test-csim` and `./test-trans -M 32 -N 32` correspond to automatic judging here, with no local run required. When you finish, you should be able to justify every tiling decision you made with a single sentence: how many cache lines does this tile occupy?

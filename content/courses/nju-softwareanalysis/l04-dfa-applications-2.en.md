> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

This lecture completes the last piece of the three classic data-flow analyses: available expressions analysis (Available Expressions, AE), then puts RD (reaching definitions), LV (live variables), and AE into the same table for a systematic comparison, and gives a unified iterative algorithm template. The skeletons of the three analyses are exactly the same—all are “propagating abstract values over the CFG to a fixed point”—and all differences are determined by “what the problem asks”: AE asks “up to this point, has some expression **definitely** already been computed, and is its result still valid”; this is must semantics, so the merge operator changes from union to intersection, and the initial value changes from the empty set to the universal set. Neither of these substitutions should be memorized; the focus of this lecture is to explain **why** thoroughly: especially the step “why the initial value must be the universal set”, which is the easiest pitfall to fall into among the three analyses, and is also a direct foreshadowing of the lattice theory (greatest/least fixed point) in Lecture 5. This lecture concludes with constant propagation (Constant Propagation), to see how the same iterative skeleton can be reused as-is when the abstract value changes from a “set” to a “three-valued abstraction”.

## Available Expressions Analysis (Available Expressions)

An expression $x + y$ is **available** at program point $p$ if and only if: on **every** path from the program entry to $p$, $x + y$ has been computed at least once, and on the way from the last computation of $x + y$ to $p$, neither $x$ nor $y$ has been reassigned. Split into two requirements: **computed** (computed on every path) and **not invalidated** (after computation, the operands have not been overwritten). Both points must hold on all paths; if any path is missing, it is not available.

Its most direct application is **common subexpression elimination** (Common Subexpression Elimination, CSE). If `x + y` is available at point $p$, and the statement at $p$ is about to compute `x + y` again, then this recomputation is wasted—it can be replaced with “take the value temporarily stored from the previous computation”:

```text
t = x + y        // 第一次计算，结果暂存进 t
...              // 路上 x、y 未被重定义
u = x + y        // 第二次计算：可改写为 u = t
```

Note the echo of Lecture 1: CSE is an application from the optimizer's perspective, and optimization **must be absolutely reliable**; this is exactly why AE uses must semantics. Use a counterexample to see clearly the consequence of “falsely reporting as available”:

```java
x = a + b;         // 此处算过 a + b，结果存进 x
if (cond) {
    a = 1;         // a 被重新赋值：a + b 的旧结果失效
}
y = a + b;         // 若误判 a + b 可用而改写成 y = x，cond 为真时算错
```

On paths where `cond` is false, `a + b` has indeed been computed and has not been invalidated—'possibly available' holds. But on paths where `cond` is true, `a = 1` breaks it. If the analysis adopts a may-style criterion (counts as valid if it holds on one path), CSE will confidently rewrite `y = a + b` to `y = x`, and the program behavior is changed incorrectly by our own hands. Therefore, AE's conclusion must be 'holds on **all** paths': must semantics, merge takes intersection—better not to optimize than to optimize incorrectly.

First, use three straight-line statements to violate each of the two requirements—'computed' and 'not broken'—once, to get a feel for it. Fragment one (not computed):

```text
x = a - b;     // 算的是 a - b，不是 a + b
y = a + b;     // a + b 在这里「可用」吗？——不可用：之前的 a + b 根本没算过
```

Fragment two (computed but broken):

```text
x = a + b;     // a + b 算过，暂存在 x
a = a + 1;     // a 被重新赋值：旧结果失效
y = a + b;     // 不可用：算过，但被这句 a 的覆盖「弄坏」了
```

Combining the two criteria, AE and RD form exactly a mirror pair: RD cares about 'the definition stays alive along the path and **flows over**' (killed by an assignment to the same name), while AE cares about 'the expression's result stays alive along the path and **waits there**' (broken by an assignment to an operand); one says 'what was passed over from the past', and the other says 'what has accumulated now'.

## Transfer Functions and Equations

Like RD, AE is a **forward** analysis: information flows from entry to exit, and IN is merged from the OUT of predecessors. The equations are almost word-for-word identical to those of RD, except that the merge operator and initial value are changed:

$$\mathrm{OUT}[s] = \mathrm{gen}[s] \cup (\mathrm{IN}[s] - \mathrm{kill}[s])$$

$$\mathrm{IN}[s] = \bigcap_{p \in \mathrm{pred}(s)} \mathrm{OUT}[p]$$

$$\mathrm{IN}[\mathrm{entry}] = \emptyset$$

**Boundary condition**: $\mathrm{IN}[\mathrm{entry}] = \emptyset$—nothing has been computed before program entry, so no expression is available. **Initial value**: Except for entry, the OUT of all nodes is initialized to the **universal set** (the set of all tracked expressions, denoted $\top$). In Lecture 3, RD and LV both initialize everything except the boundary to ∅, but AE instead initializes to the universal set—why?

The precise rules for gen and kill (let statement $s$ be $z = x \odot y$, and $\odot$ be a binary operation):

$$\mathrm{gen}[s] = \{x \odot y\} \ (\text{when } z \notin \{x, y\}), \quad \mathrm{kill}[s] = \{ \text{all expressions containing } z \}$$

Each of the two rules has one point that must be pinned down precisely. First, $\mathrm{gen}$ requires $z \notin \{x, y\}$: the result variable `b` of statement `b = a + b` happens to be one of the operands; after the computation is complete, `b` has a new value, and the expression `a + b` (interpreted with the new `b`) **has not** been computed—so this statement does not generate availability; instead, it also kills the old `a + b`. Second, what $\mathrm{kill}$ kills is not "expressions containing the operands of this statement" (that is information from before entry and has nothing to do with `b = a + b`), but "expressions in which the **result variable** appears": `b = a + b` kills all expressions containing `b` (including `a + b` itself), because the old values they remember have become invalid.

Practice the two rules once with a small universal set of expressions $\{a+b,\ a+c,\ b+c\}$:

| Statement | gen | kill | Reason |
|---|---|---|---|
| `c = a + b` | {a+b} | ∅ | c is not in any expression of the universal set |
| `b = a + b` | ∅ | {a+b, b+c} | The result b is an operand (not generated); kill all expressions containing b |
| `a = x + y` | ∅ | {a+b, a+c} | x+y is not among those tracked; kill all expressions containing a |
| `x = a + b` | {a+b} | ∅ | x is not in any tracked expression |

Note the third row: in `a = x + y`, if `x + y` is not in the tracked universal set, then there is no gen to speak of; yet the assignment itself still has to kill old expressions containing `a` as usual—**gen governs “what is newly created”, kill governs “what is invalidated”, and the two do not substitute for each other**.

Now answer that key question: **why must the initial value be the universal set**. Think of some step in the iteration where statement $s$ has two predecessors: one has already computed the real OUT, while the other **has not had its turn yet**, and its initial value remains untouched. At this point, compute $\mathrm{IN}[s] = \mathrm{OUT}[p_1] \cap \mathrm{OUT}[p_2]$ according to the equation. “Not yet computed” means **knowing nothing about this path**—for must analysis, the conservative stand-in for “knowing nothing” is “assume everything is available” (the universal set): the intersection will eliminate it entirely, letting the already-computed side decide on its own, and once the other side is computed, the true value will naturally take over. This is exactly the neutral behavior that “not knowing” should have. Conversely, if “not yet computed” is initialized to ∅ (copying RD’s approach), it masquerades as “already certain: nothing is available”—the intersection immediately goes to zero, erroneously wiping out the available expressions **actually computed** on the $p_1$ side; worse, once the wiped-out information flows into the loop, it may never come back. In one sentence: **the initial value represents “not yet computed”, and for must analysis “not yet computed” must be played by the universal set; the empty set is a lie here**. The worked example in this lecture will run the same program once with each of the two initial values, laying the bill for this “lie” on the table—first remember the conclusion: must analysis (intersection) goes with the universal-set initial value, may analysis (union) goes with the empty-set initial value.

## Complete Worked Example

The program being analyzed is as follows (9 three-address code statements, 4 basic blocks; labels $s_1$–$s_9$):

```text
s1: x = a + b
s2: y = c * d
s3: if x > 0 goto s5
s4: b = b + 1
s5: x = a + b
s6: i = i - 1
s7: if i > 0 goto s5
s8: z = c * d
s9: return z
```

Control flow: if s3 is true, jump to s5; if false, fall through to s4; s4 flows sequentially into s5; s5→s6→s7 execute sequentially; if s7 is true, jump back to s5 (a back edge, i.e., block B3 jumps back to its own beginning); if false, fall through to s8. Block partition and adjacency list:

```text
B1 = {s1, s2, s3}   B2 = {s4}   B3 = {s5, s6, s7}   B4 = {s8, s9}
entry → B1
B1 → B2, B3      （s3 的两条出边）
B2 → B3          （顺序落空）
B3 → B3, B4      （s7 真跳回本块开头 s5；假落空到 B4）
B4 → exit        （return）
```

Semantically this is a small loop: at `x > 0` jump directly into the loop body; otherwise perform `b = b + 1` once first and then enter; inside the loop, each iteration recomputes `x = a + b` and decrements `i` until `i <= 0` exits; finally **recompute once** `c * d` and store it into `z`—this final recomputation is the target of CSE. There are two expressions tracked across the whole program: $e_1 = a + b$, $e_2 = c * d$, with universal set $\top = \{e_1, e_2\}$. First list gen and kill:

| Statement | gen | kill | Explanation |
|---|---|---|---|
| s1 `x = a + b` | {a+b} | ∅ | No expression containing x in the universal set |
| s2 `y = c * d` | {c*d} | ∅ | Same as above, y is not in any tracked expression |
| s3 `if x > 0 goto s5` | ∅ | ∅ | A conditional statement does not change expressions |
| s4 `b = b + 1` | ∅ | {a+b} | The result variable b is an operand (gen is empty); kill all expressions containing b |
| s5 `x = a + b` | {a+b} | ∅ | Recompute, regenerate as available |
| s6 `i = i - 1` | ∅ | ∅ | The result variable i is an operand; i is not in any tracked expression |
| s7 `if i > 0 goto s5` | ∅ | ∅ | Conditional statement |
| s8 `z = c * d` | {c*d} | ∅ | z is not in any tracked expression |
| s9 `return z` | ∅ | ∅ | Return statement |

Solving algorithm (forward must-version iterative skeleton, differing from the may-version in Lecture 3 only in the initial-value line):

```text
IN[entry] = ∅
OUT[all nodes except entry] = ⊤ (universal set)
while (any IN or OUT changes) {
    for each statement s in arbitrary order:
        IN[s]  = ∩_{p ∈ pred(s)} OUT[p]
        OUT[s] = gen[s] ∪ (IN[s] − kill[s])
}
```

Iterate in the order $s_1$…$s_9$. **Round 1**: s1's IN comes from entry, $\mathrm{IN}[s_1] = \emptyset$, $\mathrm{OUT}[s_1] = \{e_1\}$; s2 adds $e_2$, $\mathrm{OUT}[s_2] = \{e_1, e_2\}$; s3 passes through unchanged. s4 kills $e_1$ containing b: $\mathrm{IN}[s_4] = \{e_1, e_2\}$, $\mathrm{OUT}[s_4] = \{e_2\}$. s5 has three predecessors (s3 true jump, s4 fall-through, s7 back jump); at this moment s7 is still the initial value $\top$: $\mathrm{IN}[s_5] = \{e_1, e_2\} \cap \{e_2\} \cap \top = \{e_2\}$—**Note here**: intersecting $\top$ in is equivalent to no intersection; this is exactly "predecessors not yet computed use the universal set to remain neutral"; while $\{e_2\}$ on the s4 side squeezes $e_1$ out of the intersection (b has been modified on the else path). $\mathrm{OUT}[s_5] = \{e_1\} \cup \{e_2\} = \{e_1, e_2\}$. s6 and s7 pass through unchanged. s8 inherits s7's OUT: $\mathrm{IN}[s_8] = \{e_1, e_2\}$, $\mathrm{OUT}[s_8]$ likewise. s9 passes through.

**Round 2**: s1–s4 remain unchanged. At this point, the three predecessors of s5 are $\{e_1, e_2\}$ (s3), $\{e_2\}$ (s4), and $\{e_1, e_2\}$ (s7), and the intersection $\{e_2\}$ remains unchanged; s6–s9 all remain unchanged. No value changes, so **Round 2 is the fixed point**. Complete two rounds:

| Statement | Round 1 IN / OUT | Round 2 IN / OUT |
|---|---|---|
| s1 | ∅ / {a+b} | ∅ / {a+b} |
| s2 | {a+b} / {a+b,c*d} | {a+b} / {a+b,c*d} |
| s3 | {a+b,c*d} / {a+b,c*d} | {a+b,c*d} / {a+b,c*d} |
| s4 | {a+b,c*d} / {c*d} | {a+b,c*d} / {c*d} |
| s5 | {c*d} / {a+b,c*d} | {c*d} / {a+b,c*d} |
| s6 | {a+b,c*d} / {a+b,c*d} | {a+b,c*d} / {a+b,c*d} |
| s7 | {a+b,c*d} / {a+b,c*d} | {a+b,c*d} / {a+b,c*d} |
| s8 | {a+b,c*d} / {a+b,c*d} | {a+b,c*d} / {a+b,c*d} |
| s9 | {a+b,c*d} / {a+b,c*d} | {a+b,c*d} / {a+b,c*d} |

Read the result. IN[s5] = {c\*d}: among the three incoming paths, both the `then` direct-jump path and the loop back-edge path preserve $e_2$; only the `else` path has modified b, leaving only $e_2$—the intersection correctly kicks out $e_1$, which holds on only some paths; therefore at s5, `x = a + b` **cannot** reuse the old value and must be recomputed, and this judgment is consistent with the semantics. IN[s8] = {a+b, c\*d}: $e_2 = c * d$ is computed by s2 on **every** path reaching s8, and c and d are not redefined anywhere along the way—CSE holds, and `z = c * d` can be safely rewritten as `z = y` (y is exactly the result temporarily stored by s2).

**Now do the initial-value control experiment**: same program, same set of equations, only change the initial value from ⊤ to ∅ (copy RD), and run again. Still in the order $s_1$…$s_9$: s1–s4 are exactly the same as in the table above; the three predecessors of s5 at this moment are $\{e_1, e_2\}$, $\{e_2\}$, $\emptyset$ (s7 not yet computed)—the intersection directly becomes empty, $\mathrm{IN}[s_5] = \emptyset$, $\mathrm{OUT}[s_5] = \{e_1\}$; s6 and s7 pass $\{e_1\}$; s8 gets $\mathrm{IN}[s_8] = \{e_1\}$. In the second round of recomputation: the predecessors of s5 become $\{e_1, e_2\}$, $\{e_2\}$, $\{e_1\}$, and the intersection is still $\emptyset$—**no longer changes, converged**. Compare the final results of the two initial values side by side for a few key cells:

| Statement | IN (correct initial value ⊤) | IN (wrong initial value ∅) |
|---|---|---|
| s5 | {c*d} | ∅ |
| s6 | {a+b,c*d} | {a+b} |
| s7 | {a+b,c*d} | {a+b} |
| s8 | {a+b,c*d} | {a+b} |

The wrong-initial-value version loses $e_2$ at s8: a CSE opportunity is wasted. Why does $e_1$ survive while $e_2$ dies? $e_1$ is regenerated by s5 on every iteration, so even if polluted by the initial value it can self-heal via gen; whereas $e_2$ in the loop is **only propagated, never generated** (s6 and s7 are both pure pass-through), and after the erroneous intersection at the initial value lets it flow into the loop, there is no mechanism to create it again—the damage caused by the “lie” is unrecoverable. More formally: the same set of equations has multiple fixed points; the ⊤ initial value converges to the **greatest fixed point** (for a must analysis, the one that is both sound and most precise), while the ∅ initial value converges to another **smaller fixed point** (no less sound, but precision is needlessly lost)—Lecture 5 will prove that “which fixed point is chosen” is determined precisely by the position of the initial value in the lattice.

## Comparison of the Three Data-Flow Analyses

All three analyses are now present. Comparing them item by item is the best way to “put the knowledge into one drawer”:

| Comparison item | Reaching Definitions RD | Live Variables LV | Available Expressions AE |
|---|---|---|---|
| Data-flow value | Set of definitions | Set of variables | Set of expressions |
| Direction | Forward | Backward | Forward |
| Transfer function | $\mathrm{OUT}[s] = \mathrm{gen}[s] \cup (\mathrm{IN}[s] - \mathrm{kill}[s])$ | $\mathrm{IN}[s] = \mathrm{use}[s] \cup (\mathrm{OUT}[s] - \mathrm{def}[s])$ | $\mathrm{OUT}[s] = \mathrm{gen}[s] \cup (\mathrm{IN}[s] - \mathrm{kill}[s])$ |
| Statement's own set | gen (new definition) / kill (old definition with the same name) | use (variable read first) / def (variable written) | gen ($x \odot y$ at $z \notin \{x,y\}$) / kill (expression containing $z$) |
| Merge operator | Union $\cup$ | Union $\cup$ | Intersection $\cap$ |
| Boundary condition | $\mathrm{OUT}[\mathrm{entry}] = \emptyset$ | $\mathrm{IN}[\mathrm{exit}] = \emptyset$ | $\mathrm{IN}[\mathrm{entry}] = \emptyset$ |
| Initial value (except boundary) | all $\emptyset$ | all $\emptyset$ | all $\top$ (universal set) |
| may / must | may | may | must |
| Meaning of conclusion | “may reach” | “may be used” | “must be available” |
| Typical applications | uninitialized-variable checking, ud chains | dead-assignment elimination, register allocation | common subexpression elimination |

Every cell can be derived using the “three questions” from Lecture 3: ask past/future to determine direction; ask may/must to determine the operator; once the operator is determined, the initial value follows (may pairs with $\emptyset$, must pairs with $\top$). The three analyses are not three isolated pieces of knowledge, but the same skeleton with its parameters changed three times.

Writing down the skeleton itself gives the iterative algorithm template that runs through the entire course:

```text
Input: CFG; (gen, kill) or (use, def) for each statement s
Output: IN and OUT at every program point

1  Set boundary value: OUT[entry] for forward, IN[exit] for backward
2  Initialize: may analysis (∪) sets all non-boundary nodes to ∅
               must analysis (∩) sets all non-boundary nodes to ⊤ (universal set)
3  while (any IN or OUT changed in this round) {
4      for each non-boundary node s in arbitrary order {
5          forward:  IN[s]  = ⊕_{p ∈ pred(s)} OUT[p]
6                    OUT[s] = gen[s] ∪ (IN[s] − kill[s])
7          backward: OUT[s] = ⊕_{succ ∈ succ(s)} IN[succ]
8                    IN[s]  = use[s] ∪ (OUT[s] − def[s])
9      }
10 }
```

Here $\oplus$ is the merge operator ($\cup$ or $\cap$). The template has two invariants worth remembering separately: **the iteration order only affects the number of rounds, not the endpoint** (proved in Lecture 5); **termination is guaranteed**—the set either monotonically grows (may) or monotonically shrinks (must), and the universe is finite, so the process necessarily stops at a fixed point.

The two rows “boundary condition” and “initial value” in the table are the easiest to confuse, so it is worth spelling out the difference: **the boundary condition is part of the semantics** (before the program entry, indeed no definitions exist and no expressions have been evaluated; this is a fact, and once written into the equations it always holds); **the initial value is the starting point of the algorithm** (a placeholder value padded in for “nodes not yet computed” before iteration begins, which will be overwritten by real values as computation proceeds). The division of labor between the two is: the boundary is responsible for “the truth,” and the initial value is responsible for “not causing trouble”—in may analysis the empty set is a safe placeholder (union only lets real values in and will not send false values out), while in must analysis the empty set is a dangerous placeholder (intersection imposes the “unavailability” of the false empty set on others), and the universal set is the safe placeholder. Once this reasoning is clear, “why AE is initialized to ⊤” changes from an error-prone point into a giveaway question.

Incidentally, let us state termination more concretely. Let the universe of expressions have size $m$ and the number of statements be $n$. Any IN/OUT of AE is a subset of the universe, and in each round of iteration each set only **shrinks or stays unchanged**; each set can “descend” at most finitely many times among $2^m$ possible values, and descent occurs only at finitely many (node, set) positions, so the total number of change events is finite, and the algorithm necessarily terminates. The same holds for RD/LV, only the direction is reversed (sets only grow, never shrink). This “monotone + finite” argument is a prototype of the fixed-point theorem in Lecture 5; get familiar with it here first.

## Constant Propagation Preview

Data-flow values do not necessarily have to be “sets.” As the conclusion of the applications section, this section looks at a “value abstraction” kind of analysis: **constant propagation** wants to know, at each point, whether each variable “is always equal to some constant.” The abstract domain has only three levels:

$$\mathrm{UNDEF} \ (\text{unassigned}) \;\sqsubset\; c \ (\text{constant}) \;\sqsubset\; \mathrm{NAC} \ (\text{Not A Constant})$$

The transfer function simulates operations on abstract values: constant-with-constant operations are computed as usual (`3 + 1` yields 4, called constant folding); if any operand is NAC, the result is NAC; those containing UNDEF are set aside for now. The intuition of propagation can be seen fully with a piece of straight-line code:

```java
a = 3;      // a = 3
b = a;     // b = 3（把 a 的常量传给 b）
c = b + 1;  // c = 4（常量折叠）
```

The real difficulty lies in **branch merge**: when two paths disagree about the same variable, whose view wins? The answer is a meet operator $\sqcap$, and its rules correspond directly to the lattice to be covered in Lecture 5:

$$\mathrm{UNDEF} \sqcap c = c, \qquad c_1 \sqcap c_2 = \begin{cases} c_1 & (c_1 = c_2) \\ \mathrm{NAC} & (c_1 \neq c_2) \end{cases}, \qquad \mathrm{NAC} \sqcap x = \mathrm{NAC}$$

The three rules in one sentence: a side that has not been assigned does not count (UNDEF does not drag down the conclusion); two different constants cannot agree (that is, “not necessarily”, NAC); NAC contaminates everything. Look at an example of a merge:

```java
a = 3;
b = a;               // b = 3
if (p) {
    c = b + 1;       // 这条路上 c = 4
} else {
    c = b + 2;       // 这条路上 c = 5
}
d = c;               // 汇合：4 ⊓ 5 = NAC，d = NAC
```

The two paths of `if` give c 4 and 5 respectively, and at the merge point $4 \sqcap 5 = \mathrm{NAC}$—'must equal some constant' is a must criterion; one path saying one thing is enough to negate it entirely, which has the same origin as the intersection logic of available expressions. If on some branch c has never been assigned at all (UNDEF), for example only `if (p) { c = 1; }`, the merge yields $1 \sqcap \mathrm{UNDEF} = 1$—'the other path did not assign' does not affect 'the constant computed by this path', which is exactly the same as 'a predecessor not yet computed uses ⊤ to remain neutral': may uses union, must uses intersection, and 'no information' must play the neutral role of not causing trouble on both sides.

The formal definition of constant propagation, and its rigorous relationship with lattices and the fixed-point theorem (why this three-level abstract domain guarantees that iteration must terminate, and why, as a data-flow analysis, it is not distributive) are left to Lectures 5–6; official assignment A2 implements exactly 'constant propagation + worklist solving', and this page's preview first gives the conceptual version.

Finally, put constant propagation back into the coordinate system of the three analyses and locate it once more: the data-flow value has changed from 'a set' to 'one three-level abstract value per variable', and the merge has changed from union/intersection to per-variable meet, but the skeleton of 'forward, transfer function, merge operator, whether the initial value uses ⊤ or ⊥, iterate to a fixed point' has not changed a single word. At this point, you can self-test with a discrimination exercise: constant propagation asks 'is this variable **definitely** a constant?', so what should its direction and initial value be paired with? (Ask about the past, must, start from the universal set/UNDEF—Lecture 5 will reveal the answer and one subtle difference.)

## Summary and Self-Check

Key points of this lecture:

- Available expressions = computed on every path and operands not overwritten; it is a must analysis: merge takes intersection, and a false positive will directly miscompile the program (CSE counterexample), so better to miss than to over-approximate.
- The gen rule requires that the result variable is not among the operands (`b = a + b` does not generate availability); kill removes all expressions containing the result variable.
- The biggest pitfall in this lecture: the initial value for a must analysis must be the universal set ⊤. A predecessor that has "not yet been computed" must use ⊤ to act as the neutral element; otherwise a false ∅ pollutes the intersection; in the worked example, because `c * d` only passes through in the loop and does not generate, it is permanently wiped out by the wrong initial value, and the CSE opportunity is lost.
- Put the three analyses into one table: direction, transfer function, merge operator, boundary, initial value, and may/must are all determined by the problem itself; the unified iterative template has a two-line core—recompute in order until nothing changes.
- Constant propagation previews the "value abstraction" class of analyses: the three-level abstract domain UNDEF/constant/NAC and the meet rule, laying the groundwork for the lattice theory in Lecture 5.

Self-check questions:

1. In the worked example, change s4 to `b = b + b`; what are the gen and kill of s4 respectively? Will the result of IN[s5] change? (Note that `b + b` and `a + b` are different expressions, and the universal set on this page tracks only $a+b$ and $c*d$.)
2. In the experiment with the wrong initial value (all ∅), why does `a + b` survive at s8 while `c * d` dies? If s6 is changed to `y2 = c * d`, will the wrong-initial-value version of s8 still lose `c * d`?
3. In the meet rule of constant propagation, `UNDEF ⊓ c = c` prevents "paths with no assignment" from dragging down the constant conclusion. Please compare this with the step in the AE worked example where "⊤ remains neutral," and explain the common principle between the two regarding "how no information should participate in merging."

> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

Lecture 5 placed data-flow analysis into the framework of lattices and proved that: as long as the value domain is a lattice of finite height, the transfer functions and merge operator are monotone, and iteration starts from the correct extremum, it necessarily converges to the most precise fixed point. This lecture answers two remaining questions.

The first is a quality question: how good is the iterative solution? The 'ideal answer' of program semantics actually has a clear definition—compute each reachable path separately and then merge the results, called MOP (meet-over-all-paths, merge over all paths). MOP cannot be computed directly (the number of paths is exponential), and the iterative solution is an approximation to it. This lecture proves the core comparison theorem: when the transfer functions are monotone, $\mathrm{MOP} \sqsubseteq$ iterative solution, that is, the iterative solution is never more precise than the ideal solution, but remains sound; when the transfer functions satisfy distributivity, the two are equal. In this way, we know exactly what the iterative algorithm 'loses' and when it does not lose anything.

The second is an efficiency question: the naive iteration in Lecture 5 recomputes the entire graph every round, while the inputs of many nodes have not changed at all. The worklist (work list) algorithm recomputes only the 'affected' nodes; it is the skeleton of all practical solvers and is also the specified implementation approach for the official assignment A2 (constant propagation).

## MOP: The Ideal Solution from the Path Perspective

Definition (MOP, meet-over-all-paths): For a node $n$ in the CFG, let $\mathrm{paths}(entry \to n)$ be the set of all CFG paths from entry to $n$—it is only required that such a path exists in the graph; it is not required that the branch conditions can actually make it executable (path feasibility is another layer of difficulty and is always ignored in static analysis). The composite transfer function along path $P = (s_1, s_2, \ldots, s_k)$ ($s_1$ is close to entry) is denoted by $f_P = f_{s_k} \circ \cdots \circ f_{s_1}$. Then:

$$ \mathrm{MOP}[n] \;=\; \underset{P \in \mathrm{paths}(entry \to n)}{\bigsqcap}\; f_P\big(\mathrm{OUT}[entry]\big) $$

Notation reminder: $\bigsqcap$ here is a generic notation for the 'merge operator', read as 'merge over all paths'. For may analyses such as RD, this merge is actually $\sqcup$ (union)—'meet' is a historical customary name, referring to the role of 'how to merge several results into one at a merge point'; for must analyses such as AE, it is the true $\sqcap$ (intersection). In this article, $\sqcap$ is uniformly used to represent the role of 'merge', and when applied to a specific analysis, it is replaced by the respective operator.

Why MOP is the "desired answer": every real execution of the program follows some CFG path; MOP computes the propagation result on each path separately and then merges them according to the analysis semantics. It models precisely at the granularity of paths, and is the upper bound achievable under the premise of ignoring path feasibility—every real execution path is covered, and the taint on each infeasible path is also included only according to the rules of the analysis semantics. Taking it as the benchmark for comparing iterative solutions, the criterion itself is entirely unambiguous.

To make "path explosion" more concrete. Three sequential ifs amount to $2^3 = 8$ paths; dozens of branches in a real method body are the norm, and the number of paths immediately exceeds astronomical figures. Loops are even more troublesome: a loop iterating 1 time, 2 times, and 3 times gives three different paths; with no upper bound on the loop, the set of paths is simply infinite—trying to "enumerate all paths and then merge" is not even mathematically valid, let alone engineering-wise.

We also need to clarify the gap between MOP and the true semantics: MOP ignores path feasibility. Two paths $x = 4$ and $x = 6$ correspond to the same pair of mutually exclusive branches; a real run can take only one of them, but MOP counts both—it is still an over-approximation of the true semantics. Static analysis faces two obstacles to "precision": one is feasibility (which branch will actually be taken), and the other is computability (there are too many paths to compute them all); MOP gives up the first layer in exchange for an ideal solution that is clearly defined and can serve as a comparison benchmark. The comparison theorem in this lecture answers exactly "how much worse the iterative solution is than this second-layer optimal solution".

Precisely because MOP is computationally infeasible, in practice we settle for the next best thing: use the iterative algorithm from Lecture 5 to obtain a computable solution, and then use the theorem from this lecture to answer "how much worse this solution is than MOP".

## Iterative Solution vs MOP

### Two Orders: Merge First or Apply the Function First

The entire difference between the iterative solution and MOP is concentrated in the order at merge points:

- Iterative algorithm: a node first merges the OUT values of all predecessors into one value, and then applies the transfer function of this node—"merge first, then apply the function", of the form $f(x \sqcap y)$;
- MOP: each path applies all of its own functions, and finally the results of all paths are merged at the endpoint—"apply the function first, then merge", of the form $f(x) \sqcap f(y)$.

Draw it as a diagram (x and y are the values brought by the two paths respectively):

```text
迭代解（先合并再过函数）:
    x ──┐
        ⊓ ──> f ──> 汇合点的后继      // 到汇合点先揉成一份, 再过函数
    y ──┘

MOP（先过函数再合并）:
    x ──> f ──> f(x) ──┐
                       ⊓ ──> 汇合点的后继   // 各自过完函数, 终点再合并
    y ──> f ──> f(y) ──┘
```

On a straight line the two are no different (without a merge point there is no ordering problem); they differ starting from the fork-merge point, and the difference accumulates with propagation.

### Key inequality

Lemma (monotone function and merge operator): Let $f$ be monotone, then for all $x, y$:

$$ f(x \sqcap y) \;\sqsubseteq\; f(x) \sqcap f(y). $$

The derivation has three steps, each using only one definition:

1. By the definition of meet, $x \sqcap y \sqsubseteq x$ and $x \sqcap y \sqsubseteq y$ (the meet is a common lower bound of the two);
2. By the monotonicity of $f$: $f(x \sqcap y) \sqsubseteq f(x)$; similarly, $f(x \sqcap y) \sqsubseteq f(y)$;
3. $f(x) \sqcap f(y)$ is the meet of $f(x)$ and $f(y)$, i.e., the greatest among all common lower bounds of the two; step 2 shows that $f(x \sqcap y)$ is a common lower bound of $f(x)$ and $f(y)$, so it does not exceed that greatest common lower bound:

$$ f(x \sqcap y) \;\sqsubseteq\; f(x) \sqcap f(y). \qquad \blacksquare $$

Mind the direction: monotonicity only guarantees that the result of 'merge first, then apply the function' does not exceed the result of 'apply the function first, then merge'; the reverse direction $f(x) \sqcap f(y) \sqsubseteq f(x \sqcap y)$ generally does not hold (a concrete case of strict inequality is given immediately below). In the course's 'climbing upward' worklist (for may analysis the merge operator is $\sqcup$), the dual form holds as well, and the derivation is verbatim symmetric:

$$ f(x) \sqcup f(y) \;\sqsubseteq\; f(x \sqcup y). $$

### Main theorem: MOP ⊑ iterative solution

Theorem (comparison of MOP and iterative solution): Assume the family of transfer functions is monotone, and iteration and MOP start from the same boundary value; then for every node $n$:

$$ \mathrm{MOP}[n] \;\sqsubseteq\; \mathrm{IN}[n]_{\text{iter}}. $$

Proof idea (induction along 'path expansion'): at entry the two are the same boundary value, hence equal. Inductive hypothesis: for every predecessor $p$ of node $n$, the result $\sqsubseteq$ of 'all paths reaching $p$ each go through the function and then merge' is the iterative value $\mathrm{OUT}[p]$. Look at $n$: on the iterative side, merge first and then apply the function; the lemma (in the form $\sqcup$) says that the result $\sqsubseteq$ of this step is the result of 'each predecessor applies the function first, then merges'; substituting the inductive hypothesis into the latter yields 'all paths extending through each predecessor to $n$, each go through the function and then merge' $\sqsubseteq$ the iterative value $\mathrm{IN}[n]$. By induction layer by layer over the structure of the graph (for the situation 'the same path is shared by multiple predecessors' that appears in the induction, the monotonicity of the merge operator absorbs the duplicate counting), it finally holds for all nodes. Q.E.D.

Reading (important): In the worklist, 'high' represents conservative. $\mathrm{MOP} \sqsubseteq$ The iterative solution shows: **the iterative solution is never lower than the ideal solution—it may be coarser, but never finer**. Impact on soundness: the facts carried by any real path are all reflected in MOP; the iterative solution is above MOP, so none of these facts is lost, and the iterative solution is sound. What is lost is 'the distinction between paths': iteration kneads the values of different paths into one at the merge point and then passes it downward, and some 'details that hold only for specific path combinations' are smoothed away. This is exactly the entire content of the precision cost.

### Single-variable branching worked example: seeing for yourself that the iterative solution is coarser

Constant propagation does not satisfy the distributivity law (proved below), and it demonstrates the difference most intuitively. Program:

```java
if (b) {
    x = 4;
} else {
    x = 6;
}
y = x / x;
```

CFG: entry splits into two edges to assignments $x=4$ and $x=6$, which each merge into statement $y = x / x$, then to exit. The merge operator for constant propagation ($\sqcup$ of the value lattice): $4 \sqcup 6 = \mathrm{NAC}$ (different constants), $c \sqcup c = c$, UNDEF is the identity element. Abstract division table (course convention): when both sides are constants and the divisor is nonzero, the constant quotient is obtained; when either side is NAC, NAC is obtained; division by zero is treated as an error case and folded to NAC.

MOP side: path one (true branch) propagates $x = 4$ all the way to the division point, passing through function $f(4) = 4 / 4 = 1$; path two likewise $f(6) = 6 / 6 = 1$. The results of the two paths are finally merged: $1 \sqcup 1 = 1$. Therefore:

$$ \mathrm{MOP}[y] = 1. $$

The ideal solution knows that y must be 1.

Iteration side: the merge point first merges $4 \sqcup 6 = \mathrm{NAC}$, and then applies the division transfer function $\mathrm{NAC} / \mathrm{NAC} = \mathrm{NAC}$:

$$ \mathrm{IN}[y]_{\text{iter}} = \mathrm{NAC}. $$

Contrast: $\mathrm{MOP}[y] = 1 \sqsubset \mathrm{NAC}$, strict inequality. The iterative solution loses the fact that “the division results of the two paths happen to be the same.” The mechanism of this loss is the failure of equality in the inequality: $f(4) = f(6) = 1$, but $f(4 \sqcup 6) = f(\mathrm{NAC}) = \mathrm{NAC}$—**merging and then applying the function is not equal to applying the function and then merging**. Also note that the iterative solution is still sound: y is actually 1, and NAC is a conservative description; it does not say anything wrong, it merely wastes an optimization opportunity (it could have folded the constant 1).

A simpler counterexample of the same type is $y = x - x$ (path value $0 \sqcup 0 = 0$, iterative value $\mathrm{NAC} - \mathrm{NAC} = \mathrm{NAC}$). The course’s choice of an example with division has another purpose: division introduces an error branch for division by zero, and the abstract operation table must explicitly give conservative handling—this is also a point that requires special care in the constant propagation implementation in official assignment A2.

### Distributivity: When Is the Iterative Solution = MOP

Definition (distributivity): $f$ satisfies distributivity if and only if

$$ f(x \sqcap y) = f(x) \sqcap f(y) $$

(under the corresponding operator, the dual form of $\sqcup$ is equivalent). It is stronger than monotonicity: a one-way inequality is upgraded to a two-way equality.

Theorem: When the family of transfer functions satisfies distributivity, the iterative solution equals MOP pointwise.

The reason is already in the lemma: monotonicity gives $f(x \sqcap y) \sqsubseteq f(x) \sqcap f(y)$, and distributivity supplies the reverse direction; thus “merge first, then pass through the function” and “pass through the function first, then merge” are equal at every level, the induction from the previous section becomes equality level by level, and the whole-graph iterative solution = MOP. The value of this theorem is precision: for a distributive analysis, the iterative solution loses no path-level information.

**RD is distributive**. Verification: RD’s transfer function is $f(x) = gen \cup (x - kill)$, and merge is $\cup$:

$$ f(x \cup y) = gen \cup \big((x \cup y) - kill\big) = gen \cup (x - kill) \cup (y - kill) = f(x) \cup f(y). $$

The second step uses the distributivity of set difference over union $(A \cup B) - C = (A - C) \cup (B - C)$. Therefore, RD’s iterative solution is exactly MOP. The same holds for LV (use/def equations of the same form). AE is likewise distributive (the difference operation of kill over intersection holds term by term). All three classic analyses are in the “safe zone.”

**Constant propagation is not distributive**: the $x/x$ example from the previous section is exactly a case of strict inequality—$f(4) \sqcup f(6) = 1 \sqsubset \mathrm{NAC} = f(4 \sqcup 6)$. Therefore, the iterative solution of constant propagation may be strictly coarser than MOP, but it is still sound.

### Diamond worked example: both sides are equal for a distributive analysis

Take a minimal RD example, compute both sides, and see that they are equal. Program:

```text
n1: a = 1        // 定值 d1
n2: b = 2        // 定值 d2（if 真分支）
n3: b = 3        // 定值 d3（if 假分支）
n4: c = a + b    // 定值 d4
```

CFG: $n1 \to n2$ and $n1 \to n3$ (fork); $n2 \to n4$ and $n3 \to n4$ (merge); $n4 \to \mathrm{exit}$.

MOP side (looking at the entry of n4): exactly two paths reach n4—$n1 \to n2 \to n4$ carries $\{d1, d2\}$, $n1 \to n3 \to n4$ carries $\{d1, d3\}$; MOP takes the merge (RD uses union): $\{d1, d2\} \cup \{d1, d3\} = \{d1, d2, d3\}$.

Iteration side: $OUT[n1] = \{d1\}$; $OUT[n2] = \{d1, d2\}$, $OUT[n3] = \{d1, d3\}$ (each unions in gen); the merge point merges first: $IN[n4] = OUT[n2] \cup OUT[n3] = \{d1, d2, d3\}$. The two sides are exactly identical. Going one step further makes it clearer that "distributivity" is at work: n4 defines c, no other definitions of c exist, and kill is empty, so $OUT[n4] = \{d4\} \cup \{d1, d2, d3\} = \{d1, d2, d3, d4\}$; on the MOP side, the two paths each compute to the merge point as $\{d1, d2, d4\}$ and $\{d1, d3, d4\}$, and merging still gives $\{d1, d2, d3, d4\}$—RD's function distributes over union; merging first then applying and applying first then merging are strictly consistent.

Changing the same diamond to the $x/x$ constant propagation from the previous section introduces a discrepancy. The difference is not in the graph but in the function: RD's gen/kill is a pure set operation of "union then subtract", naturally distributive; the division in constant propagation must "look at the values on both sides simultaneously" to determine the result. Once the values from the two paths are merged into NAC, the relationship "numerator and denominator are the same" can never be recovered.

In one sentence, this section: **monotonicity preserves soundness, distributivity preserves precision**. Analysis designers want the distributive law; if they cannot get it (e.g., constant propagation), they settle for the next best thing and hold fast to monotonicity.

Place the two sides side by side:

| | MOP (ideal solution) | iterative solution |
|---|---|---|
| Definition | propagate each path separately, merge at the end | merge at the merge point first, then apply the function, iterating to a fixed point |
| Computability | not directly computable (path explosion, unbounded loops) | computable (the theorem in Lecture 5 guarantees termination) |
| Precision | upper bound from the path perspective | when monotone, $\mathrm{MOP} \sqsubseteq$ the iterative solution, possibly coarser |
| soundness | Yes | preserved when monotone (not lower than MOP) |
| When equal | — | pointwise equal when the transfer function family is distributive |

The engineering implication of this gap deserves one more sentence. The non-distributivity of constant propagation means: the iterative solution may, at some program points, report values that could have been folded into constants as NAC, so the compiler gives up a replacement optimization. Note that this is only an **opportunity loss**, not an error: a sound analysis will never guide the compiler to do the wrong thing; it will only occasionally "not dare to do it". This also explains the industry's obsession with distributivity—for analyses on which basic optimizations such as copy propagation and constant folding depend, if they can be designed to be distributive, they are made distributive as much as possible (RD, LV, and AE all are); for those that cannot obtain distributivity (constant propagation, pointer analysis), more clever solving strategies are used to compensate for precision.

## Worklist solver

### The waste of naive iteration

The template from Lecture 5 scans the entire CFG from beginning to end in each round, even if the inputs of the vast majority of nodes do not change at all in that round. The mechanism of waste: the input of node $n$ depends only on the OUTs of its predecessors; if the OUT of a predecessor has not changed, recomputing n is mostly wasted (the result does not change, and it cannot trigger any successor update). When there are tens of thousands of nodes and the lattice is tall, this “recomputation without change” is the main overhead.

### The idea of worklist

Track only the parts that “may have changed”, with two rules:

- Node $n$ needs to be recomputed if and only if the OUT of one of its predecessors has changed;
- The recomputation of node $n$ needs to notify others if and only if its own OUT has changed (in this case, enqueue its successors).

Thus, maintain a pending queue (worklist); dequeue one node and compute it; after computing, if the output is found to have changed, push its successors back into the queue; an empty queue = no more nodes will change = a fixed point is reached.

Pseudocode (forward may-analysis version, with the merge operator denoted by $\sqcup$):

```text
Algorithm Worklist(CFG, lattice L, transfer functions F, boundary):
    Init:
        for each node n:
            IN[n] = ⊥                           // starting point for may analysis
            OUT[n] = f_n(⊥)
        fix boundary nodes per analysis         // e.g., RD: OUT[entry] = ∅
        WL = {entry}                            // worklist (may also hold all nodes)
    Main loop:
        while WL is not empty:
            n = dequeue a node from WL
            newIN = ⊔_{p ∈ pred(n)} OUT[p]      // merge predecessor outputs
            newOUT = f_n(newIN)                 // apply transfer function of n
            IN[n] = newIN
            if newOUT ≠ OUT[n]:                 // propagate only when OUT changes
                OUT[n] = newOUT
                enqueue all nodes in succ(n)
    Done: all IN/OUT form the least fixed point
```

Three engineering details:

1. The enqueue criterion is "output change": if the input changed but the output did not, it means the change was absorbed by the transfer function (e.g., killed, or absorbed by the constant lattice), and there is no need to disturb the successors.
2. Whether the initial queue contains entry or all nodes, both work (the latter wastes a few extra rounds); a common practice is to first enqueue the successors of entry.
3. Boundary conditions remain as before: RD's $OUT[entry] = \emptyset$, the initial values $\top$ of the remaining nodes in AE, etc., are all reflected in the initialization column. The worklist only changes "scan order and scheduling", not any mathematics—the theorem from Lecture 5 remains valid.

### Worked example: worklist trace of the same program

Reuse the four-node loop program (RD) from Lecture 5:

```text
n1: x = 1        // d1
n2: y = 2        // d2
n3: x = x + 1    // d3
n4: if x < 10 goto n2
```

CFG: $n1 \to n2 \to n3 \to n4$; $n4 \to n2$ (back edge) and $n4 \to \mathrm{exit}$. Use a FIFO queue, initially $\mathrm{WL} = [n1]$. Step-by-step trace (the "Enqueue" column lists the successors pushed after OUT changes):

| Step | Dequeue | Computation of newIN | newOUT | Changed? | Enqueue |
|---|---|---|---|---|---|
| 1 | n1 | boundary empty set | {d1} | Yes | n2 |
| 2 | n2 | OUT[n1] ∪ OUT[n4] = {d1} ∪ empty set | {d1, d2} | Yes | n3 |
| 3 | n3 | OUT[n2] = {d1, d2} | {d2, d3} | Yes | n4 |
| 4 | n4 | OUT[n3] = {d2, d3} | {d2, d3} | Yes | n2 (back edge) |
| 5 | n2 | {d1} ∪ {d2, d3} | {d1, d2, d3} | Yes | n3 |
| 6 | n3 | OUT[n2] = {d1, d2, d3} | {d3} ∪ ({d2, d3}) = {d2, d3} | No | None |
| — | Queue empty, end | | | | |

A total of 6 node computations; at step 6 the output is found unchanged and no further propagation occurs. Compare with naive iteration: 3 rounds × 4 nodes = 12 computations, and the naive method also performs a full set of merge operations for unchanged nodes in each round. The gap is already like this on a small example; on real programs it is an order-of-magnitude improvement. (Strictly speaking, exit, as another successor of n4, should also be enqueued; it is omitted from the table above—its change does not affect any node.)

The result is exactly the same as the round-by-round method in Lecture 5: once again a live demonstration that “order does not affect the result, only the amount of work.”

### Processing Order: FIFO, LIFO, and Reverse Postorder

The dequeue order of the queue is a degree of freedom; three common strategies are:

- FIFO (first in, first out, queue): process in discovery order, with a breadth-first flavor;
- LIFO (last in, first out, stack): with a depth-first flavor, information is pushed quickly all the way down a chain;
- Reverse postorder: perform a depth-first search on the CFG, record the order in which each node “completes its search” to obtain the postorder, and then reverse the entire postorder. Walk through the four-node loop program: perform a depth-first search from entry $n1 \to n2 \to n3 \to n4$, the completion order is n4, n3, n2, n1, the postorder is $[n4, n3, n2, n1]$, and the reverse postorder is $[n1, n2, n3, n4]$—exactly following the control flow. Effect: processing generally follows the control flow, computing predecessors first and then successors, so a single advance carries information as far as possible; the only “upstream” edge is the loop back edge $n4 \to n2$, and the repeated propagation it requires is concentrated at the loop header (compare the worked example: following the reverse postorder, one round carries d2 and d3 to the back edge, and the second round fills in n2 and converges). For forward analysis, reverse postorder is in practice near-optimal; backward analysis symmetrically uses postorder (so that successors are processed before predecessors).

Key fact (a direct corollary of the theorem in Lecture 5): regardless of the order, the algorithm converges to the same least fixed point—order does not affect the result, only the amount of repeated computation before reaching it. This lets us choose the order freely based on engineering convenience.

## Complexity and Order

### How to Count Worst-Case Rounds

The lattice bookkeeping from Lecture 5 is made precise here:

- A single node's IN/OUT can "strictly change" at most $h$ times throughout the entire iteration (each time it climbs at least one level, and $h$ is the lattice height);
- Across the whole graph, all nodes' change events total at most $h \cdot |N|$;
- Naive algorithm: if each round does not stop, at least one change occurs, so the number of rounds is at most $h \cdot |N|$ (a very loose upper bound; normal programs are far below it);
- worklist accounting per edge is finer: each time node $n$ is enqueued, the OUT of some predecessor $p$ of it has changed once; on each edge $(p, n)$, $p$ changes at most $h$ times, so the total number of enqueues is $\le h \cdot |E| + 1$, and each dequeue performs one merge plus one transfer function computation.

Estimation example: RD, a program with 100 definitions ($h = 100$) and 1000 nodes: worst case on the order of $10^5$ node updates; constant propagation, 10 variables ($h = 20$): worst case on the order of $20 \times |E|$. Both are far higher than actual values—this precisely shows that the "worst case" mainly comes from artificially constructed long ascending chains; information propagation in real programs is much faster.

### Complexity Conclusions and Location

- The order (FIFO/LIFO/reverse postorder) does not affect the result, but affects the number of rounds; in practice, forward analysis with reverse postorder is optimal.
- The worklist and naive iteration obtain the same least fixed point; the former just smartly skips nodes whose "input has not changed".
- This complexity analysis approach of "lattice accounting + per-edge counting" will be reused as-is in the pointer analysis solver in Lectures 9–10, where the lattice height is replaced by the lattice of points-to sets, and the edges are replaced by the edges of the pointer flow graph.

Finally, here is the intuitive version of “order does not affect the result”: no matter in what order the iteration proceeds, it is essentially repeatedly applying the monotone function and the merge operator until it can no longer grow. The theorem in Lecture 5 guarantees that the endpoint of this process is unique (the least fixed point), and that no intermediate value will go past it—a monotone sequence can only climb upward and cannot climb past any fixed point. This abstraction of “pick nodes arbitrarily and compute until all of them stop changing” is called chaotic iteration; the worklist merely chooses a good order for chaotic iteration, and the entire effect of the order is concentrated in “how many times the same piece of information is carried.”

Official assignment A2 (constant propagation) requires a worklist implementation. Specifically, you need to: treat each variable as a component of the constant lattice; write a transfer function on the constant lattice for each statement (including a conservative operation table for division); and, following the pseudocode in this lecture, organize the solving loop of “merge predecessor outputs — apply the function — enqueue successors if the output changes.” After finishing, your feeling about this section will change from “obvious” to “it really saves a lot.”

## Summary and Self-Check

Key points review:

1. MOP propagates each reachable path separately and merges them at the end; it is the ideal solution when path feasibility is ignored. The exponential growth in the number of paths and the unboundedness of cyclic paths make it impossible to compute directly.
2. Monotonicity ⟹ $f(x \sqcap y) \sqsubseteq f(x) \sqcap f(y)$ ⟹ $\mathrm{MOP} \sqsubseteq$ iterative solution: the iterative solution may be coarser, but it is definitely sound; what is lost is 'the distinction between paths'.
3. Distributivity ⟹ iterative solution = MOP: RD, LV, and AE are all distributive; constant propagation is not distributive ($x/x$ counterexample); monotonicity preserves soundness, and distributivity preserves precision.
4. The worklist recomputes only nodes whose 'predecessor output has changed'; the enqueue criterion is a change in this node's OUT; the complexity is refined from 'number of rounds × whole graph' to $O(h \cdot |E|)$ accounted per edge.
5. Processing order (FIFO/LIFO/reverse postorder) does not affect the result but affects the number of rounds: all converge to the same least fixed point; forward analysis pairs with reverse postorder, and backward analysis pairs with postorder.

Self-check questions (you should be able to answer them after reviewing the lecture notes):

1. Use $y = x - x$ to write a complete counterexample showing that constant propagation is not distributive: what are the respective function values of the two paths, the MOP value, and the iterative value? Which step in the derivation guarantees only one direction?
2. Why is the worklist enqueue criterion 'OUT changes' rather than 'IN changes'? Construct a statement where IN changes but OUT does not (Tip: kill).
3. Is the transfer function $f(x) = gen \cup (x - kill)$ of RD also distributive over $\cap$? Verify $f(x \cap y) = f(x) \cap f(y)$ using set algebra; then explain why this fact cannot be used in the MOP comparison theorem (which one is RD's merge operator?).

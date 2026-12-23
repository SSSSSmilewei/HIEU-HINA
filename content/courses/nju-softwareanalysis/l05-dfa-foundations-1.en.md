> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

In Lectures 3 and 4, we wrote three concrete data-flow analyses: reaching definitions analysis (Reaching Definitions, RD), live variables analysis (Live Variables, LV), and available expressions analysis (Available Expressions, AE). They share the same algorithmic skeleton of “initialization + loop iteration until unchanged,” but at that time we merely computed mechanically according to the equations and did not answer three fundamental questions:

- Why must the iteration eventually stop (termination)?
- Does the result at which it stops exist? Does it satisfy the equations (existence of a solution)?
- Is this solution the “optimal” one? Would changing the iteration order produce a different result (uniqueness of the solution)?

This lecture abstracts the three concrete analyses into a unified mathematical framework—lattice, transfer function, and meet operator—and then uses the “Fixpoint Theorem for monotone functions on lattices of finite height” to answer the above three questions at once. After completing this lecture, you should be able to explain: why the iterative algorithm for data-flow analysis must terminate, why it converges to the least fixed point, and why the iteration order does not affect the final result. The next lecture (Lecture 6) will build on this theory to compare the precision of the iterative solution and the ideal solution (MOP), and transform naive iteration into a faster worklist solver.

## Partial Order and Lattices

### Posets: Only “Comparable” Is Required, Not “All Are Comparable”

Definition (partially ordered set, poset for short): a set $P$ together with a binary relation $\sqsubseteq$ on it, satisfying three axioms:

- Reflexivity: for all $x \in P$, $x \sqsubseteq x$ holds;
- Antisymmetry: if $x \sqsubseteq y$ and $y \sqsubseteq x$, then $x = y$;
- Transitivity: if $x \sqsubseteq y$ and $y \sqsubseteq z$, then $x \sqsubseteq z$.

The meaning of "partial" is: it allows pairs of incomparable elements, i.e., situations where neither $x \sqsubseteq y$ nor $y \sqsubseteq x$ holds. For example, $(\mathbb{Z}, \leq)$ is a total order, any two integers can be compared; whereas in $(\mathcal{P}(\{a, b\}), \subseteq)$, $\{a\}$ and $\{b\}$ do not contain each other, which is a typical partial order. The two most commonly used posets in data-flow analysis are: one is the set-inclusion order ($P = \mathcal{P}(D)$, $\sqsubseteq$ i.e. $\subseteq$), and the other is the value order for constant propagation (UNDEF $\sqsubseteq$ constant $\sqsubseteq$ NAC, detailed below).

### Join and Meet

Definition (least upper bound and greatest lower bound, join & meet): Let $(P, \sqsubseteq)$ be a poset, $S \subseteq P$. If $s$ satisfies "for all $x \in S$, $x \sqsubseteq s$ holds", then $s$ is called an upper bound of $S$; the smallest among all upper bounds (if it exists) is called the least upper bound (join) of $S$, denoted by $\sqcup S$. Symmetrically define lower bound and greatest lower bound (meet), denoted by $\sqcap S$. The least upper bound of two elements $x, y$ is written $x \sqcup y$, and the greatest lower bound is written $x \sqcap y$.

By antisymmetry, if a least upper bound exists, it must be unique: if both $s$ and $s'$ are least upper bounds, then both $s \sqsubseteq s'$ and $s' \sqsubseteq s$ hold, so necessarily $s = s'$.

Example: In $(\mathcal{P}(\{a, b, c\}), \subseteq)$, $\{a\} \sqcup \{b\} = \{a, b\}$ (that is, union), $\{a\} \sqcap \{b\} = \emptyset$ (that is, intersection). In the value order for constant propagation, the least upper bound of constant $5$ and constant $7$ is NAC (both $\sqsubseteq$ NAC, and there is no smaller common upper bound, because different constants are incomparable to each other), and the greatest lower bound is UNDEF.

Note that "existence" is not free. Take the poset $P = \{\emptyset, \{a\}, \{b\}\}$ (containing only these three sets, ordered by $\subseteq$): the least upper bound of $\{a\}$ and $\{b\}$ should be $\{a, b\}$, but it is not in $P$, so this least upper bound does not exist. This shows that whether a least upper bound exists depends on what the entire poset looks like, not only on the two elements involved in the operation. For least upper bounds to always exist, we need a "lattice".

### Lattice, Semilattice, Top and Bottom

Definition (lattice): A poset $(P, \sqsubseteq)$ is called a lattice if the least upper bound and greatest lower bound of any two elements exist. If it is further required that the least upper bound and greatest lower bound of any subset (including infinite subsets) exist, it is called a complete lattice. A finite lattice is necessarily a complete lattice, and the value domains in data-flow analysis are all finite, so there is no need to distinguish between them.

In practice, often only “half” of a lattice is needed, called a semilattice: one that uses only the join is called a join semilattice, and its typical user is may analysis (the merge in RD and LV is set union $\cup$); one that uses only the meet is called a meet semilattice, and its typical user is must analysis (the merge in AE is set intersection $\cap$). The course does not elaborate on this distinction, but you should be able to match them up: whichever operator an analysis uses at a merge point, that is the half-lattice it needs.

Definition (top and bottom): the greatest element of the entire lattice is denoted $\top$ (i.e., $\sqcup P$), and the least element is denoted $\bot$ (i.e., $\sqcap P$).

Definition (height): the height $h$ of a lattice is the number of steps in the longest strictly ascending chain from $\bot$ to $\top$. For example, for a powerset lattice whose universal set has $n$ elements, the height is $n$: the chain $\emptyset \subset \{d_1\} \subset \{d_1, d_2\} \subset \cdots$ has $n$ steps in total. The single-variable value lattice for constant propagation has height only 2: any chain is at most UNDEF $\sqsubseteq c \sqsubseteq \mathrm{NAC}$, reaching the top in two steps. This quantity, height, will be used repeatedly later; it determines both “at most how many iterations” and “termination.”

### Hasse diagrams of the two value lattices

A Hasse diagram draws a partial order as a diagram in which “the higher the position, the upper the level,” and only adjacent covering relations are drawn. Use text to draw the value lattices of the two analyses from Lectures 3–4.

Example 1: the value lattice for RD (assuming there are only two definitions $d_1$ and $d_2$ in the program), namely $(\mathcal{P}(\{d_1, d_2\}), \subseteq)$:

```text
          {d1, d2}        <- 顶 T
          /      \
      {d1}        {d2}
          \      /
            空集          <- 底 ⊥
```

The fact at each program point in RD (the IN/OUT set) is an element of this lattice; during iteration, the value can only climb upward along the diagram and never descend.

Example 2: the single-variable value lattice for constant propagation. The bottom is UNDEF (undefined), the middle layer consists of the individual constants (pairwise incomparable), and the top is NAC (not a constant):

```text
                NAC
              /  |  \
             5   7  -3  ......     (常量两两不可比)
              \  |  /
               UNDEF
```

Worth noting: if 100 different constants appear in the program, this lattice has 102 elements, but its height is still only 2. A lattice can be very wide, but as long as its height is finite, the fixed-point theorem to be proved later holds—this observation explains a seemingly contradictory fact: although the value domain of constant propagation contains infinitely many possible constants, iteration is still guaranteed to terminate. What determines termination is height, not width.

### Product lattice: a fact over multiple variables is the product of component lattices

Definition (product lattice): $L = L_1 \times L_2 \times \cdots \times L_n$, with the order and join defined componentwise: $(x_1, \ldots, x_n) \sqsubseteq (y_1, \ldots, y_n)$ if and only if every component satisfies $x_i \sqsubseteq y_i$; $\sqcup$ and $\sqcap$ are also computed componentwise.

When the program has $n$ variables, the fact domain of constant propagation is the product of $n$ single-variable value lattices; a fact has the form $(v_1, \ldots, v_n)$, and the $i$-th component is the abstract value of variable $x_i$. The domain $\mathcal{P}(D)$ of RD can also be viewed as the product of “the subset of definitions for each variable”, then flattened.

The height of a product lattice equals the sum of the heights of its components:

$$ h(L) \;=\; h(L_1) + h(L_2) + \cdots + h(L_n). $$

Intuition: each time the chain strictly climbs one step, some component must climb one step, and the $i$-th component can climb at most $h(L_i)$ steps. This formula will be used immediately to estimate the worst-case number of iterations.

## Data-flow analysis framework

Now we fit the three analyses from the previous two lectures into a unified framework. The course denotes this framework as $(D, L, F)$, which expands into five things:

- $D$: direction — forward or backward;
- $L$: lattice — domain + partial order on it + meet operator (the operator that merges the outputs of multiple predecessors into one value at a control-flow merge point);
- $F$: family of transfer functions — one function $f: L \to L$ per statement;
- Boundary condition: fixed initial value at entry (or exit);
- Initial value of the iteration starting point at each node (usually uniformly taken as $\bot$ or $\top$, matching the may/must property of the analysis).

The three analyses take their places one by one:

| Analysis | Direction | Domain and order | Meet operator | Transfer function | Boundary and initial value |
|---|---|---|---|---|---|
| RD | Forward | $\mathcal{P}(\text{definitions})$, $\subseteq$ | $\cup$ | $OUT = gen \cup (IN - kill)$ | $OUT[entry] = \emptyset$; initial value at each point $\emptyset$ |
| LV | Backward | $\mathcal{P}(\text{variables})$, $\subseteq$ | $\cup$ | $IN = use \cup (OUT - def)$ | $IN[exit] = \emptyset$; initial value at each point $\emptyset$ |
| AE | Forward | $\mathcal{P}(\text{expressions})$, $\subseteq$ | $\cap$ | $OUT = gen \cup (IN - kill)$ | $IN[entry] = \emptyset$; **all other initial values are the universal set** |

Key points for reading the table: may analyses (RD, LV) use $\cup$ for merging and start from $\bot = \emptyset$; must analysis (AE) uses $\cap$ for merging and starts from the universal set $\top =$. On the surface, the two go one upward and one downward; the next section will explain that after AE is viewed from a dual perspective, the three analyses share the same skeleton:

```text
Init: value of every node = starting extremum (⊥ for may, ⊤ for must)
repeat:
    for each node n:
        IN[n]  = meet of OUT[p] over all preds p   // for backward, meet over succs
        OUT[n] = f_n(IN[n])                        // apply transfer function of n
until: no node's IN/OUT changes in a full pass
```

The template holds verbatim for the three analyses; only the ways of filling in the “merge operator,” “transfer function,” and “extremal values” differ. The question is: why should this loop terminate? And what exactly is computed when it stops? This requires monotonicity and the fixed-point theorem.

## Monotonicity

Definition (monotone function): Let $(L, \sqsubseteq)$ be a partially ordered set; $f: L \to L$ is monotone if and only if for all $x, y \in L$:

$$ x \sqsubseteq y \Longrightarrow f(x) \sqsubseteq f(y). $$

In our “climbing upward” work order, the higher the position, the more conservative it is (for may analysis: the larger the set, the more things it claims “may” happen, and each claim is safer; for must analysis, the same holds after switching to the dual order). Monotonicity guarantees that “conservative inputs produce only conservative outputs”: when the input is more conservative (higher), the output will not instead become more aggressive (lower). If the transfer function is non-monotone, conservative inputs may produce aggressive outputs—the analysis will claim some facts that do not hold, directly violating soundness.

Even more fatal is convergence: iterating a non-monotone function may oscillate forever. Give a minimal oscillating example. Take the diamond lattice $L = \{\bot, a, b, \top\}$, where $\bot \sqsubseteq a \sqsubseteq \top$, $\bot \sqsubseteq b \sqsubseteq \top$, and $a$ and $b$ are incomparable. Define $f(\bot) = a$, $f(a) = b$, $f(b) = a$, $f(\top) = \top$. Iterate starting from $\bot$:

```text
bot -> a -> b -> a -> b -> a -> ...     永远在 a、b 之间来回，不可能收敛
```

The problem is that monotonicity is broken: $\bot \sqsubseteq a$, but $f(\bot) = a$ and $f(a) = b$ are incomparable—monotonicity requires $a \sqsubseteq f(a)$, i.e., $f(a)$ must lie above $a$, but $b$ does not. Conversely, as long as $f$ is monotone, the iteration sequence starting from $\bot$ will necessarily move upward without ever turning back, which is exactly the starting point of the proof in the next section.

Let us double-check that the transfer functions of the three analyses in the course are indeed monotone. For RD's $f(x) = gen \cup (x - kill)$: when the input set becomes larger, the output can only become larger or stay unchanged (the part removed by kill is unaffected by the input, and gen is added as is). AE and LV have the same form, so we will not verify them again. Constant propagation can be verified item by item according to the abstract operation table. The merge operator itself is also monotone: with one argument fixed, $x \sqcup y$ is monotone with respect to $x$ ($x \sqsubseteq x'$ implies $x \sqcup y \sqsubseteq x' \sqcup y$), and $\sqcap$ is analogous—this is used directly in Lecture 6 when deriving the relationship between MOP and the iterative solution.

Finally, a preview: monotonicity is the minimum requirement for 'order preservation'; the stronger distributivity law $f(x \sqcup y) = f(x) \sqcup f(y)$ can additionally yield the precision conclusion 'iterative solution = ideal solution', which will be elaborated in Lecture 6.

## Fixed-Point Theorem

Now we present the protagonist of this lecture.

Theorem (Fixed-Point Theorem, called Fixpoint Theorem in the course; that is, the iterative form of the Knaster–Tarski theorem): Let $(L, \sqsubseteq)$ be a complete lattice with finite height $h$, and let $f: L \to L$ be monotone. Then:

1. A fixed point of $f$ (an element satisfying $f(x) = x$) exists;
2. Starting from $\bot$ and repeatedly applying $f$, the sequence $\bot, f(\bot), f^2(\bot), \ldots$ has adjacent equal elements within at most $h$ steps, that is, there exists $k \le h$ such that $f^{k+1}(\bot) = f^k(\bot)$;
3. This value is the least fixed point of $f$:

$$ \mathrm{lfp}(f) = f^k(\bot) = \bigsqcup_{k \ge 0} f^k(\bot). $$

The proof idea has three parts, and each part is worth remembering, because together they constitute the entire secret of the correctness of the iterative algorithm.

Paragraph 1: The sequence is monotonically increasing. Prove by induction that for all $i$, $f^i(\bot) \sqsubseteq f^{i+1}(\bot)$ holds. Base case: $\bot$ is the least element, so $\bot \sqsubseteq f(\bot)$. Inductive step: assume $f^i(\bot) \sqsubseteq f^{i+1}(\bot)$; since $f$ is monotone, apply $f$ to both sides, obtaining $f^{i+1}(\bot) = f(f^i(\bot)) \sqsubseteq f(f^{i+1}(\bot)) = f^{i+2}(\bot)$. Thus the entire chain $\bot \sqsubseteq f(\bot) \sqsubseteq f^2(\bot) \sqsubseteq \cdots$ goes upward without ever turning back. The ingredients used in this paragraph: the leastness of $\bot$ + the monotonicity of $f$.

Paragraph 2: The lattice has finite height, so a chain must stop when it hits the top. If by iteration step $k$ adjacent equality has still not occurred (for all $i < k$, $f^{i+1}(\bot) \ne f^i(\bot)$ holds; combined with Paragraph 1, this means every inequality is actually a strict increase), then $\bot \sqsubset f(\bot) \sqsubset \cdots \sqsubset f^k(\bot)$ is a strict chain of $k$ steps. But the height of the lattice is only $h$, and a strict chain has length at most $h$ steps, so by no later than $k = h$ we must have $f^{h+1}(\bot) = f^h(\bot)$. The ingredient in this paragraph: finite height. It also gives the complexity order—the number of iteration steps is upper-bounded by the lattice height.

Paragraph 3: The place where it stops is the least fixed point. Adjacent equality $f^{k+1}(\bot) = f^k(\bot)$ shows that $f^k(\bot)$ satisfies $f(f^k(\bot)) = f^k(\bot)$, so it is a fixed point. What remains is “least”: take any fixed point $y$ of $f$ ($f(y) = y$), prove $f^k(\bot) \sqsubseteq y$, again by induction. Base case $\bot \sqsubseteq y$; inductive step: assume $f^i(\bot) \sqsubseteq y$, then by monotonicity $f^{i+1}(\bot) = f(f^i(\bot)) \sqsubseteq f(y) = y$. Therefore for all $i$, $f^i(\bot) \sqsubseteq y$ holds, and in particular $f^k(\bot) \sqsubseteq y$. That is, $f^k(\bot)$ is below all fixed points and is the least fixed point. The ingredients in this paragraph: monotonicity again, plus the definition of a fixed point.

Putting the three paragraphs together: monotone increase (prevents oscillation) + finite height (guarantees stopping) + monotonicity preserves order (the stopping point is least). Q.E.D.

Translated into the engineering language of data-flow analysis, the theorem gives three corollaries:

- Termination: as long as the value domain forms a lattice of finite height, the transfer function and merge operator are monotone, and iteration starts from the extreme value, the iterative algorithm must stop within a finite number of steps—the “repeat until unchanged” loop in Lectures 3–4 is not an empirical coincidence; it is guaranteed by the theorem.
- Identity of the result: the result at which it stops is the least fixed point (for may analysis, when starting from $\bot$). Least means the most “reticent” among all solutions satisfying the equations: it claims the fewest facts, and therefore has the fewest false positives and the highest precision.
- Order independence: the least fixed point is unique, and any iteration scheme satisfying the template converges to it, so no matter in what order the nodes are traversed, the final result is the same—the order only affects the amount of repeated computation before convergence. Lecture 6 repeatedly uses this point when discussing the worklist.

The dual version in one sentence: reverse the order ($x \sqsubseteq' y$ if and only if $y \sqsubseteq x$), and the theorem holds word for word, except that “least” becomes “greatest,” $\bot$ becomes $\top$, and upward becomes downward. Must analysis such as AE, which starts from the universal set and iterates downward, uses the dual version: it converges to the greatest fixed point under the original order.

### Worked example: watching values climb the lattice on a four-node loop

Put the theorem back into a concrete program. Take an RD example in the style of Lecture 3 (forward, may, merge $\cup$, starting from $\bot = \emptyset$):

```text
n1: x = 1          // 定值 d1
n2: y = 2          // 定值 d2
n3: x = x + 1      // 定值 d3（x 被重新定义，kill 掉 d1）
n4: if x < 10 goto n2
```

CFG: $n1 \to n2 \to n3 \to n4$, $n4$ has two outgoing edges: back edge $n4 \to n2$ and $n4 \to \mathrm{exit}$. gen/kill table:

| Node | gen | kill |
|---|---|---|
| n1 | {d1} | {d3} |
| n2 | {d2} | empty set |
| n3 | {d3} | {d1} |
| n4 | empty set | empty set |

The value lattice is $\mathcal{P}(\{d_1, d_2, d_3\})$, with height $h = 3$. The boundary is $OUT[entry] = \emptyset$. Starting from all $\emptyset$, each round computes in the order of $n1 \to n2 \to n3 \to n4$:

| Round | IN[n2] | OUT[n2] | OUT[n3] | OUT[n4] |
|---|---|---|---|---|
| Initial value | empty set | empty set | empty set | empty set |
| Round 1 | {d1} | {d1, d2} | {d2, d3} | {d2, d3} |
| Round 2 | {d1, d2, d3} | {d1, d2, d3} | {d2, d3} | {d2, d3} |
| Round 3 | {d1, d2, d3} | {d1, d2, d3} | {d2, d3} | {d2, d3} |

Explanation: $OUT[n1]$ is always {d1}; $IN[n3] = OUT[n2]$ and $IN[n4] = OUT[n3]$ are no longer listed separately. In Round 1, the two sources of IN[n2] are OUT[n1] = {d1} and OUT[n4] = empty set, so it only gets {d1}; in Round 2, OUT[n4] carries {d2, d3} back along the back edge, and IN[n2] grows to the full set. Round 3 is exactly the same as Round 2, the fixed point is reached, and the algorithm stops.

Two phenomena are worth pausing to examine:



- OUT[n2]'s climbing trajectory passes through the last three of the four values ∅ → {d1} → {d1, d2} → {d1, d2, d3}, rising strictly 2 times — never more than the lattice height 3, a direct embodiment of the theorem's second half ("each step climbs at least one level, and at most $h$ levels"). The only input driving the round-2 change is OUT[n4] brought back along the back edge: **the loop must go around twice before it is fully counted**.
- In the end IN[n2] contains d1. d1 does reach n2 — along the path $n1 \to n2$ (the first lap of the loop); but further on, x is redefined at $n3$ and d1 is killed, so from the second lap onward only d2 and d3 reach n2. The "may" semantics is plainly visible here: as long as one path exists on which it is not killed, it counts as reaching.

To summarize this example: 4 nodes, lattice height 3, and in practice only 2 effective iterations were run. In the worst case, the value of each node changes at most $h$ times, and there are at most $h \cdot |N|$ change events across the entire graph—this also gives an order-of-magnitude upper bound on the number of naive iteration rounds, which Lecture 6 will make precise.

## Looking Back at Applications from Theory

### RD and LV: upward from ⊥ = empty set

May analysis asks "what are the possibilities"; the empty set represents "claiming nothing" and is the most conservative starting point. Starting from the empty set, the values only increase each round (both the function and the merge are monotone), and eventually it stops at the least fixed point: among all solutions satisfying the equations, this is the smallest set, that is, the one with the fewest false positives and the highest precision. Conversely, if one deliberately starts from the universal set, the iteration likewise converges—to a larger fixed point, which is still sound (any actually reaching definition is included) but coarser. So "starting from an extremal value" is not arbitrary: **only by starting from the extremal value with the least information can one converge to the most precise valid solution**.

### AE: From ⊤ = Universal Set Downward (Dual Perspective)

Must analysis claims “how it is on all paths”; the less it claims, the more conservative it is. A valid solution of AE must claim less than the truth (the set $\subseteq$ of truly available expressions); the smaller the set, the more conservative. Its iteration starts

### Estimating the Height and Worst-Case Number of Rounds

The theorem provides the accounting method: each time the value changes strictly, it climbs at least one level, and each level is climbed only once.

- RD: height = number of program definitions $|D|$. Suppose $|D| = 10$, the CFG has 1000 nodes: the value of a single node changes at most 10 times, so there are at most $10 \times 1000 = 10^4$ change events in the whole graph, and the number of rounds of naive whole-graph scanning has this as a (very loose) upper bound; a normal program stabilizes after a few rounds.
- Constant propagation: the height of a single variable is 2 (one step from UNDEF to a constant, one step from a constant to NAC; constants are incomparable with each other and cannot serve as levels), and the product lattice height for 10 variables is $2 \times 10 = 20$. **There are infinitely many constants, but the lattice height is finite**—width does not enter termination; it only enters the cost of each set operation. This is the complete reason why "constant propagation necessarily terminates".
- LV: height = number of program variables; AE: height = number of trackable expressions. The same reasoning applies.

The significance of the estimate lies in engineering intuition: the number of iteration rounds is mainly determined by "how high the lattice is", not by "how large the program is"; the CFG size determines the work per round. Their product is the worst-case complexity, and in practice both are far below the worst-case values.

## Summary and Self-Check

Key points review:

1. The unified framework for data-flow analysis $(D, L, F)$: direction + lattice (value domain, order, merge operator) + family of transfer functions, plus boundary conditions and initial values; RD, LV, and AE can all fit into it. may uses $\cup$ to merge and starts from $\bot$; must uses $\cap$ to merge and starts from $\top$.
2. Monotonicity is a hard requirement: a non-monotone transfer function may make the iteration oscillate forever (the diamond lattice counterexample), and it also breaks the soundness chain of "conservative inputs produce conservative outputs".
3. The three-part fixed-point theorem: the sequence rises monotonically ($\bot$ is the least + $f$ is monotone); finite height guarantees it must hit a stop; the stopping point does not exceed any fixed point (leastness). Together: the iteration necessarily terminates, the result is the least fixed point, and the iteration order does not affect the result.
4. The extreme starting point determines precision: may starts from $\bot$ and obtains the least fixed point (the most precise sound solution); must (AE) starts from $\top$ and obtains the greatest fixed point; starting from the wrong extreme falls into a coarser or degenerate solution.
5. Height determines the number of rounds: RD height = number of definitions; for constant propagation, the height of a single variable is 2, and for $n$ variables it is $2n$—infinitely many constants are not a problem; width does not enter termination.

Self-check questions (you should be able to answer them after reviewing the lecture notes):

1. Change $f$ in the oscillation counterexample to $f(a) = a$, $f(b) = b$ (everything else unchanged). Is $f$ monotone at this point? Starting from $\bot$, at which step do adjacent values become equal, and which element of the lattice does the result fall on?
2. If RD also iterates starting from the universal set, it still converges: which fixed point does it converge to? Compared with the result starting from the empty set, which one has more false positives? Why do we still say both are sound?
3. The value domain of constant propagation contains infinitely many constants, yet the lattice is "finite in height". Please explain the difference between height and width, and explain why it is height rather than width that determines termination.
4. In the worked example, if the iteration order is changed to "in each round, compute n4 first, then n3, n2, n1", will the final IN/OUT be different? What about the division into rounds? Which theorem is this based on?

> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

This lecture is the finale of the theoretical part and also a level-up in the perspective of the whole course: it reduces “interprocedural data-flow problems” as a whole to “reachability with grammar constraints on a graph.” With one reduction, a large class of problems obtains a unified solution and a unified complexity measure.

Concretely, it proceeds in three steps. First, define clearly “what kind of path counts”: introduce realizable paths and context-free grammar reachability (CFL reachability)—calls and returns must be paired, just as parentheses must be nested and matched. Second, encode “distributive, finite-domain” data-flow problems into a large graph: the exploded supergraph of the IFDS framework, where propagation of facts along paths becomes reachability of nodes in the graph. Third, run a reachability algorithm constrained by a parenthesis grammar once on the exploded graph; the resulting solution agrees with the ideal semantics.

This framework is called IFDS, an abbreviation of the four words Interprocedural, Finite, Distributive, Subset. It was proposed by Reps, Horwitz, and Sagiv in the 1995 POPL paper “Precise Interprocedural Dataflow Analysis via Graph Reachability,” and is one of the most cited results in program analysis. Its core theorem is unusually beautiful: data-flow problems are equivalent to graph reachability problems. This lecture uses “uninitialized variable analysis” to work through two complete worked examples, building the exploded graph node by node and edge by edge, and computes this theorem out for you.

## Path Semantics: path, feasible, realizable

### Three Kinds of Paths That “Count” to Different Degrees

Recall Lecture 6: MOP (meet-over-all-paths) applies the transfer function along each path in turn and then merges, and is the “ideal solution” for intraprocedural analysis. When we move to the interprocedural setting, the word “path” splits into three levels of precision:

- path: a sequence of edges connected head-to-tail on a CFG or interprocedural CFG (ICFG), a purely syntactic concept;
- feasible path: a path satisfying semantic constraints—the branch conditions along the path actually hold during real execution. Static analysis usually does not know what values runtime conditions take, and precisely deciding feasibility is itself undecidable, so analysis practice treats every syntactically existing path as possible—this is a conservative approximation in the control-flow dimension;
- realizable path: a path in which calls and returns are correctly paired—whichever call site one enters the callee from, one must exit from the return point of that call site. This is a hard constraint imposed by interprocedural semantics on paths.

The relationship among the three: realizable is a necessary condition for feasible (a valid path is not necessarily feasible), but the two are independent—a path can have perfectly matched calls yet be completely infeasible at some branch. The correct formulation of the ideal interprocedural solution is “take the meet over all realizable paths,” and the goal of this lecture is to solve this formulation.

### Pairing Calls and Returns: Why We Must Be Rigorous

Consider a minimal counterexample. Suppose there are two call sites in main: c1 calls method A, and c2 calls method B. Build the ICFG as in Lecture 7: connect return edges from A’s exit to the return point of every call site. Then there exists a path like this: enter A from c1 (call edge), take several steps inside A to A’s exit, then come out along “c2’s return edge” and land at c2’s return point. Syntactically this path exists, but at runtime it cannot happen: the call stack does not match—we entered A, so how could we come out through B’s return edge?

The consequence of counting such paths in data flow is “spurious flow”: information generated inside A is attributed to the code after c2; information killed in B is mistakenly considered still live in main. For interprocedural analysis to be precise, the first thing is to filter out such paths.

### CFL Reachability: Encoding “Pairing” as a Grammar

How do we formalize “filtering out”? Label the edges. Make a small modification to the ICFG from Lecture 7 (called the supergraph, discussed in detail in the next section): label the call edge of the $i$-th call site with $c_i$, label the corresponding return edge with $r_i$, and label the remaining edges (ordinary intraprocedural edges and shortcut edges) with $\epsilon$ (the empty label). The label string of a path is the string obtained by concatenating the labels along the path in order.

Definition (CFL reachability): Given a context-free grammar $G$ and its language $L(G)$, node $s$ is said to be $G$-reachable from node $t$ if and only if there exists a path from $s$ to $t$ whose label string belongs to $L(G)$.

The grammar corresponding to valid paths is the balanced parentheses grammar:

$$S \to \epsilon \ \mid\ c_i\ S\ r_i\ S$$

where the productions for nonterminal $S$ have one copy for each call site $i$, that is, $c_i$ and $r_i$ must be paired by subscript. The strings it generates are exactly the bracket strings in which $c_i$ and $r_i$ are correctly nested and paired. The label string $c_1 r_1$ of the path 'enter A via $c_1$ and exit via $r_1$' can be derived from $S$; the label string $c_1 r_2$ of 'enter A via $c_1$ and exit via $r_2$' cannot—the derivation requires that $c_1$ must close and pair with $r_1$. Thus:

$$\text{path } P \text{ is realizable} \iff \mathrm{label}(P) \in L(S)$$

Ordinary graph reachability is a degenerate case of CFL reachability (the grammar accepts any string); CFL reachability encodes the semantic constraint of 'path validity' into a grammar while remaining polynomially solvable—this is its beauty and the cornerstone of all the analyses in this lecture.

## IFDS: Turning Distributive Problems into Graph Reachability

### The Four Words in the Name

The scope of IFDS can be stated in one sentence: data-flow problems whose fact domain is finite, whose transfer functions distribute over set union, and whose form is 'which facts hold at a program point'. Let us look at the four words one by one:

- Interprocedural: the problem is built on a supergraph, and calls and returns participate in path semantics;
- Finite: the number of facts $|D|$ is finite, which is the precondition for keeping the size of the exploded graph controllable;
- Distributive: for any fact sets $A$ and $B$, $f(A \cup B) = f(A) \cup f(B)$ holds. This is the linchpin of the entire encoding—a function on sets is completely determined by its behavior on the empty set and singleton sets, so it can be decomposed into a relation of 'single fact in, single fact out';
- Subset (subset domain): the problem to be solved is defined on $2^D$ (the set of facts), rather than on an arbitrary partial-order lattice. Abstract domains with an ordering relation (such as the UNDEF–constant–NAC lattice for constant propagation) are not included.

### supergraph: the stage for interprocedural analysis

Build the graph first. One CFG per procedure; split each call site into two nodes: a call node and a return node. There are three kinds of interprocedural edges:

- Call edge: from the call node to the callee method entry, labeled $c_i$;
- Return edge: from the callee method exit to the return node, labeled $r_i$—note that there is one return edge for each call site of the same callee method, and this is exactly where “illegal paths” hide;
- Call-to-return edge: from the call node to the return node, labeled $\epsilon$, allowing facts “unrelated to this call” to bypass the callee method and go directly to the return node.

Each edge carries a transfer function. When there are no actual arguments, the call edge is the identity; passing actual arguments to formal parameters, assigning the return value to the receiving variable, and the local assignment effect at the call site are encoded in the functions of the call edge, return edge, and call-to-return edge, respectively. The call-to-return edge has two roles: to give the local effect of “the call site as a statement” (such as the receiving variable being assigned) a clear modeling location; and to let unrelated facts avoid detouring through every callee method.

### Relational representation of transfer functions

Distributivity gives the key equation: for any fact set $S$,

$$f(S) = f(\emptyset) \cup \bigcup_{d \in S} f(\{d\})$$

That is, $f$ is completely determined by its behavior on the empty set and on each singleton set. Introduce a sentinel element $0$, and represent $f$ as a relation:

$$\mathrm{rep}(f) \;=\; \{(0,0)\} \;\cup\; \{(0, d) \mid d \in f(\emptyset)\} \;\cup\; \{(d_1, d_2) \mid d_1 \in D,\ d_2 \in f(\{d_1\})\}$$

The three parts each have a role: $(0,0)$ is the “empty-set identity” glue; $(0,d)$ means “d can also be generated from the empty set”—the entry for gen-like facts; $(d_1,d_2)$ means “d1 holds, and after traversing this edge d2 holds”—kill is then manifested as some $d_1$ having no outgoing edge in the relation.

### Construction of the Exploded Hypergraph

Copy each supergraph node $n$ into $|D|+1$ nodes $(n,0), (n,d_1), \ldots, (n,d_{|D|})$. For each supergraph edge $n \to m$ (carrying function $f$), generate three types of exploded edges:

1. Identity glue edge: $(n,0) \to (m,0)$;
2. Generation edge: for each $d \in f(\emptyset)$, generate $(n,0) \to (m,d)$;
3. Propagation edge: for each pair $(d_1, d_2) \in \mathrm{rep}(f)$ and $d_1 \ne 0$, generate $(n,d_1) \to (m,d_2)$.

Intuition of the exploded graph: reaching $(n,d)$ means “there exists a path to n such that fact d holds at n”; track 0 is the skeleton of the “empty fact set”—allowing a path with “no facts at all” to also traverse the graph, and at an appropriate position to “pop out” new facts via generation edges.

Core theorem (reachability is equivalent to function composition):

$$d_2 \in f_P(\{d_1\}) \iff (n_1, d_1) \leadsto (n_2, d_2)$$

where $P$ is a path from $n_1$ to $n_2$ on the supergraph, $f_P$ is the composition of the transfer functions along the path, and $\leadsto$ denotes reachability on the exploded graph (when $d_1 = 0$, $f_P(\emptyset)$ is considered by convention, and glue edges ensure that the 0-track is always connected). The theorem is not hard to prove, but its power is great: composing functions along a path is replaced by edge-by-edge relational composition—relational composition is just walking step by step on the graph, and path enumeration becomes reachability decision.

Taking $n_1$ as the entry of main, $d_1 = 0$, we obtain the final form of the analysis problem:

$$d \in \mathrm{Facts}(n) \iff (s_{\mathrm{main}}, 0) \leadsto (n, d)$$

The reachability on the right-hand side must be computed according to CFL (matched-parenthesis grammar) constraints—both legs are indispensable: the exploded graph encodes “data flow,” and the grammar encodes “interprocedural validity.”

## Complete Worked Example: Uninitialized Variable Analysis

### Problem and Transfer Functions

Uninitialized variable analysis answers: at each use site, is it possible that the variable being used has not yet been assigned? It is the motivating problem of Reps’s paper and also the signature application of IFDS. Each fact $v$ in the fact domain $D$ represents “variable v may be uninitialized here.” This is a may, forward analysis, with four kinds of transfer functions:

- Procedure entry: $f(S) = S \cup D_{\mathrm{loc}}$, inject the local variables of this procedure (just declared, not assigned);
- Assignment `v = …`: $f(S) = S - \{v\}$, a strong update kills the old fact for v;
- Copy `u = v`: $f(S) = S \cup (\{u\} \text{ if } v \in S)$, the garbage value of v is passed to u, while v itself is unchanged;
- Other statements: identity.

Verify distributivity one by one, using copy as an example:

$$f(A \cup B) = f(A) \cup f(B)$$

Assignment and entry functions also satisfy it; “all functions are of the form of a combination of kill and gen” is exactly the intuitive shape of distributivity—reaching definitions, live variables, and available expressions from Lectures 3 and 4 all satisfy it, which is why they can all be handled by IFDS.

### Example 1 (intraprocedural): complete exploded graph

Program (s is the entry pseudo-node, e is the exit pseudo-node, c is an unknown condition):

```text
s:   入口，注入 {x, y}
n1:  if (c)
n2:  x = 1          // then 分支
n3:  y = 1          // else 分支
n4:  y = 1          // 汇合后又给 y 赋值
n5:  print(x)       // 使用 x：报警点一
n6:  print(y)       // 使用 y：报警点二
e:   出口
```

CFG edges and the functions carried by each:

| Edge | Function |
| --- | --- |
| $s \to n_1$ | $f(S) = S \cup \{x, y\}$ (entry injection) |
| $n_1 \to n_2$, $n_1 \to n_3$ | identity |
| $n_2 \to n_4$ | $f(S) = S - \{x\}$ |
| $n_3 \to n_4$ | $f(S) = S - \{y\}$ |
| $n_4 \to n_5$ | $f(S) = S - \{y\}$ |
| $n_5 \to n_6$, $n_6 \to e$ | identity |

Fact domain $D = \{x, y\}$, 3 exploded nodes per program point, $8 \times 3 = 24$ in total. Full list per program point:

| Program point | Explosion node |
| --- | --- |
| s | $(s,0)$, $(s,x)$, $(s,y)$ |
| n1 | $(n_1,0)$, $(n_1,x)$, $(n_1,y)$ |
| n2 | $(n_2,0)$, $(n_2,x)$, $(n_2,y)$ |
| n3 | $(n_3,0)$, $(n_3,x)$, $(n_3,y)$ |
| n4 | $(n_4,0)$, $(n_4,x)$, $(n_4,y)$ |
| n5 | $(n_5,0)$, $(n_5,x)$, $(n_5,y)$ |
| n6 | $(n_6,0)$, $(n_6,x)$, $(n_6,y)$ |
| e | $(e,0)$, $(e,x)$, $(e,y)$ |

Full list of explosion edges ($(s,x)$ and $(s,y)$ have no incoming edges; their outgoing edges are listed for reference but cannot appear in any solution):

| supergraph edge (function) | exploded edge |
| --- | --- |
| $s \to n_1$ (injects x, y) | $(s,0)\to(n_1,0)$, $(s,0)\to(n_1,x)$, $(s,0)\to(n_1,y)$; additionally $(s,x)\to(n_1,x)$, $(s,x)\to(n_1,y)$, $(s,y)\to(n_1,x)$, $(s,y)\to(n_1,y)$ (starting point unreachable) |
| $n_1 \to n_2$ (identity) | $(n_1,0)\to(n_2,0)$, $(n_1,x)\to(n_2,x)$, $(n_1,y)\to(n_2,y)$ |
| $n_1 \to n_3$ (identity) | same as above, replacing $n_2$ with $n_3$ |
| $n_2 \to n_4$ (kills x) | $(n_2,0)\to(n_4,0)$, $(n_2,y)\to(n_4,y)$; $(n_2,x)$ has no outgoing edge ($f(\{x\})=\emptyset$) |
| $n_3 \to n_4$ (kills y) | $(n_3,0)\to(n_4,0)$, $(n_3,x)\to(n_4,x)$; $(n_3,y)$ has no outgoing edge |
| $n_4 \to n_5$ (kills y) | $(n_4,0)\to(n_5,0)$, $(n_4,x)\to(n_5,x)$; $(n_4,y)$ has no outgoing edge |
| $n_5 \to n_6$ (identity) | three identity edges |
| $n_6 \to e$ (identity) | three identity edges |

This example has no interprocedural edges, so the CFL restriction degenerates to ordinary reachability. Solving starting from $(s,0)$:

| Program point | Reachable exploded nodes | Data-flow interpretation |
| --- | --- | --- |
| n1 | 0, x, y | Entry injection: both x and y may be uninitialized |
| n2 | 0, x, y | Branch entry does not change facts |
| n3 | 0, x, y | Same as above |
| n4 | 0, x, y | x survives via the else branch (killed in the then branch), y survives via the then branch |
| n5 | 0, x | y is killed at n4; x is reachable, print(x) reports a warning |
| n6 | 0, x | y is unreachable, print(y) does not report a warning |
| e | 0, x | — |

The conclusion matches intuition: the then branch initializes only x, the else branch initializes only y, and at the merge point both “may be uninitialized”; after n4 adds an initialization of y, the use of y is safe, while the use of x remains dangerous. Every “unreachable” in the exploded graph has a provenance: $(n_5,y)$ is unreachable because all derivations carrying y die at the kill edge $n_4 \to n_5$—$(n_4,y)$ has no outgoing edge here; while $(n_4,x)$ is reachable thanks to the derivation from the else branch that “bypasses kill x”. kill only kills facts that “pass through it”, and cannot kill facts that “bypass it”—the branch structure is thus naturally encoded into the graph.

### Example 2 (with calls): three kinds of interprocedural edges

Program:

```text
main:
s_m:  入口，注入 {z}
l1:   z = foo()       // 调用点：z 接收返回值
l1':  （返回点）
n2:   print(z)         // 使用 z：报警点
e_m:  出口

foo:
s_f:  入口，注入 {t}
m1:   return t         // 返回未初始化的 t
e_f:  出口
```

supergraph edges, labels, and functions (8 program points in total: $s_m, l_1, l_1', n_2, e_m$ in main and $s_f, m_1, e_f$ in foo, with $8 \times 3 = 24$ exploded nodes in total):

| Edge | Label | Function |
| --- | --- | --- |
| $s_m \to l_1$ | $\epsilon$ | $S \cup \{z\}$ (entry injection) |
| $l_1 \to s_f$ (call edge) | $c_1$ | identity (no actual arguments) |
| $l_1 \to l_1'$ (shortcut edge) | $\epsilon$ | $S - \{z\}$: z will be assigned by this call, old fact killed |
| $s_f \to m_1$ | $\epsilon$ | $S \cup \{t\}$ (inject t at foo entry) |
| $m_1 \to e_f$ | $\epsilon$ | identity |
| $e_f \to l_1'$ (return edge) | $r_1$ | $(S - \{z\}) \cup (\{z\} \text{ if } t \in S)$: z is strongly updated; if the return value comes from uninitialized t, then z becomes tainted again |
| $l_1' \to n_2$, $n_2 \to e_m$ | $\epsilon$ | identity |

Full list of explosion edges ($D = \{z, t\}$):

| Edge | Explosion edge |
| --- | --- |
| $s_m \to l_1$ | $(s_m,0)\to(l_1,0)$, $(s_m,0)\to(l_1,z)$; $(s_m,z)\to(l_1,z)$, $(s_m,t)\to(l_1,t)$, $(s_m,t)\to(l_1,z)$ (the starting points of the last three are unreachable) |
| $l_1 \to s_f$ | $(l_1,0)\to(s_f,0)$, $(l_1,z)\to(s_f,z)$, $(l_1,t)\to(s_f,t)$ |
| $l_1 \to l_1'$ | $(l_1,0)\to(l_1',0)$, $(l_1,t)\to(l_1',t)$; $(l_1,z)$ has no outgoing edge (the shortcut edge kills z) |
| $s_f \to m_1$ | $(s_f,0)\to(m_1,0)$, $(s_f,0)\to(m_1,t)$, $(s_f,z)\to(m_1,z)$, $(s_f,z)\to(m_1,t)$, $(s_f,t)\to(m_1,t)$ |
| $m_1 \to e_f$ | three identity edges |
| $e_f \to l_1'$ | $(e_f,0)\to(l_1',0)$, $(e_f,t)\to(l_1',t)$, $(e_f,t)\to(l_1',z)$; $(e_f,z)$ has no outgoing edge (the old fact of z dies in the strong update at the return point) |
| $l_1' \to n_2$, $n_2 \to e_m$ | three identity edges each |

Solve step by step starting from $(s_m,0)$ (in this example there is only one pair of $c_1/r_1$; any path reaching $e_f$ must enter via $c_1$, and ordinary reachability is exactly equal to CFL reachability):

| Step | Newly reached exploded nodes | Basis |
| --- | --- | --- |
| 1 | $(l_1,0)$, $(l_1,z)$ | entry injects z |
| 2 | $(s_f,0)$, $(s_f,z)$; $(l_1',0)$ | call edge enters foo; shortcut edge directly reaches the return point |
| 3 | $(m_1,0)$, $(m_1,z)$, $(m_1,t)$; $(n_2,0)$ | foo entry injects t; $(l_1',0)$ continues to propagate |
| 4 | $(e_f,0)$, $(e_f,z)$, $(e_f,t)$; $(e_m,0)$ | identity propagation |
| 5 | $(l_1',t)$, $(l_1',z)$ | return edge: t's tainted value strongly updates z |
| 6 | $(n_2,z)$, $(n_2,t)$; $(e_m,z)$, $(e_m,t)$ | identity propagation to the alarm point and exit |

Conclusion: $(n_2, z)$ is reachable; z at print(z) may be uninitialized, so report a warning. Replay this exploded path as a label string:

$$(s_m,0) \xrightarrow{\epsilon} (l_1,0) \xrightarrow{c_1} (s_f,0) \xrightarrow{\epsilon} (m_1,t) \xrightarrow{\epsilon} (e_f,t) \xrightarrow{r_1} (l_1',z) \xrightarrow{\epsilon} (n_2,z)$$

The label string $c_1 r_1$ is exactly a pair of matched parentheses—a valid path. Translated into plain terms, this derivation is a program fact: main calls foo, foo's local variable t is uninitialized, `return t` passes a garbage value to z, and print(z) uses the garbage value. Two details are worth pondering:

- Death of old z: the z fact injected at main entry is killed along the shortcut edge ($S - \{z\}$); the copy that detours through foo ($(e_f,z)$) is killed at the return edge—the strong update of the "call assignment" takes effect on both paths, and only the path of "the dirty value of t" can revive z at n2. This is exactly the correct encoding of assignment semantics.
- Residual t: $(n_2,t)$ is also reachable; it describes "t in the activation that has just returned". The analysis report only queries variables in scope, so this residual fact is harmless, but it reminds us: reachability on the exploded graph is "there exists a derivation" rather than "one state per node", and a derivation will carry stale context facts all the way through.

### Counterexample: How Invalid Paths Are Filtered Out by the Grammar

Let us extend Example 2: add another call site `l2: w = foo()` to main. The exit of foo in the supergraph now has two return edges: $e_f \to l_1'$ (labeled $r_1$) and $e_f \to l_2'$ (labeled $r_2$). Thus the graph contains the path “$l_1$ enters foo via $c_1$, reaches $e_f$, and exits to $l_2'$ via $r_2$”—the label string $c_1 r_2$ does not belong to the matched-parentheses grammar, so CFL reachability does not count it. Without this filtering layer: information generated during a single activation of foo (such as the tainted value of t) would be attributed to w along this path—one call, two return points; such an execution does not exist at runtime. Ordinary reachability would accept this path wholesale, and the precision of IFDS relies precisely on the grammar filtering out this entire class of paths.

## Solving and Complexity

### Solving Matched-Parenthesis Reachability on Exploded Graphs

After the exploded graph is built, the remaining work is "parenthesis-constrained single-source reachability." The classic implementation is Reps's tabulation algorithm: it uses a worklist to maintain two kinds of information—path edges starting from the source (path edge) and a summary for each procedure (summary, an intraprocedural derivation from "the fact at entry $d_1$" to "the fact at exit $d_2$"); call sites directly apply the callee's summary instead of enumerating paths. Summaries compress the recursive structure of the call graph (A calls B calls A) into a constant number of compositions, which explains why exponentially many paths do not produce exponential overhead.

### Complexity and Precision

Complexity theorem (Reps, Horwitz, Sagiv): Let the number of supergraph edges be $|E^{*}|$, and the size of the fact domain be $D = |D| + 1$ (including sentinels); the solving time is

$$O(|E^{*}| \cdot D^{3})$$

The space is $O(|E^{*}| \cdot D^{2})$. Consider each term: each supergraph edge explodes into at most $O(D^2)$ entries (the relation $\mathrm{rep}(f)$ has at most $(D+1)^2$ pairs); the number of tabulation states is on the order of $O(|E^{*}| D^{2})$, a single state transition is $O(D)$, and multiplying them gives the result. For a fixed problem domain, the complexity is linear in program size—this is why IFDS-style analyses are feasible in engineering practice.

The precision theorem is even more elegant: it generalizes the intraprocedural conclusion from Lecture 6 to the interprocedural setting:

- Intraprocedural, distributive, the iterative solution equals MOP (Lecture 6);
- Interprocedural, distributive, finite, the solution given by the exploded graph plus CFL reachability equals the meet over all valid paths—the interprocedural ideal solution.

In other words, IFDS is precise under the "realizable path semantics". It remains conservative with respect to feasibility—treating all legal paths alike, an approximation that static analysis cannot escape; but on the dimension of "interprocedural call structure" it achieves zero loss. The cost and threshold are covered in the next section.

## Which Problems Can Be Handled by IFDS: A Discrimination Exercise

Three discrimination questions: Is the fact domain finite? Is the merge operator set union or intersection? Can the function of each statement be written as a combination of single-fact in/out (kill/gen)? If all three answers are yes, IFDS is applicable.

Examples that can be handled: reaching definitions, live variables, available expressions (must problems are equally solvable after taking the complement of facts), uninitialized variables (the worked example in this lecture), possibly null references, possibly zero (division-by-zero checking). Their commonality: the transfer functions are all combinations of kill and gen—naturally distributive.

A representative that cannot be directly handled: constant propagation. First, the abstract domain UNDEF, constants, NAC has an ordering structure, so the term “Subset” is out; second, the function does not satisfy the distributive law, as shown by the division counterexample:

$$f_{x = y / z}(\{y{=}3, z{=}3\}) = \{x{=}1, y{=}3, z{=}3\} \;\ne\; f_{x = y / z}(\{y{=}3\}) \cup f_{x = y / z}(\{z{=}3\}) = \{y{=}3, z{=}3\}$$

Looking at “y is the constant 3” alone cannot infer the value of x, and looking at “z is the constant 3” alone also cannot infer it, but together they can—the single-fact in/out relation cannot express the behavior of “two facts jointly generating a third.” Engineering treatment: weaken “must be a constant” into a distributive approximation (for example, track only binary facts such as “whether x may be the constant c”), or fall back to the general iterative solver from Lectures 5–6.

Incidentally: pointer analysis also cannot directly apply IFDS (the fact domain is the power set of the object set, and propagation involves the joint behavior of “for each pointed-to object”); but the idea of CFL reachability has other uses in pointer analysis—for example, using a labeled path grammar to characterize the path conditions for alias and copy propagation. The value of graph reachability as a “unified perspective” far exceeds that of the specific IFDS framework.

## Summary and Self-Check

Key points review:

1. Three levels of paths: path (syntax), feasible (semantics, statically undecidable), realizable (call pairing); the ideal interprocedural solution is the meet over all valid paths.
2. A valid path is one whose label string belongs to the matched-parentheses grammar; CFL reachability encodes 'interprocedural validity' as grammar constraints while remaining polynomial-time solvable.
3. The three steps of IFDS encoding: supergraph (call edge $c_i$, return edge $r_i$, shortcut edge $\epsilon$), relational representation of transfer functions, exploded graph; core theorem $d_2 \in f_P(\{d_1\}) \iff (n_1,d_1) \leadsto (n_2,d_2)$.
4. The solution uses the tabulation algorithm, with time $O(|E^{*}| D^{3})$ and space $O(|E^{*}| D^{2})$; distributivity buys an exact solution under realizable semantics.
5. Constant propagation is not distributive (division counterexample), so it cannot be directly put on IFDS; the criterion 'finite, union or intersection, kill/gen' is the admission ticket.

Self-check questions:

1. In Example 2, change foo to two return paths (one `return t`, one `return 0`); which extra edges will appear in the exploded graph? Will the alarm conclusion for print(z) change? Explain why.
2. To move 'available expressions analysis' (must, intersection merge) onto IFDS, what transformation of facts is needed? How should 'an expression is killed at a merge point' be explained?
3. Answer without drawing: in Example 1, why is $(n_6, y)$ unreachable? Please restate it in terms of 'which kill edge, at which node it blocks, and why it cannot be bypassed'.

> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

Up to the previous lecture, our solvers have all been imperative: how the worklist is scheduled, how points-to sets are differentially propagated, how the call graph is built while computing—every step was written by hand. This lecture takes a different route: write the analysis problem in a declarative form of “facts + logical rules” and hand it to a general-purpose engine to automatically compute the fixed point. The language of this route is Datalog, and its industrial representative is the Doop framework.

Program analysis and relational data are naturally in tune: the inputs an analysis needs to read—CFG edges, assignment statements, type hierarchies—are originally tables; the reasoning an analysis needs to perform—“if A and B, then C”—is originally logical implication. Datalog makes these two things directly into language primitives: tables are predicates, and implication is rules. Thus “writing an analysis” becomes “describing facts and rules,” while execution strategy, storage, and optimization are all left to the engine.

This lecture first introduces the Datalog language itself: predicates and facts, rules and Horn clauses, safety constraints, and “no function symbols”; then explains its least fixed-point semantics and two evaluation methods, naive and semi-naive, connecting them with the theory from Lectures 5–6; then translates the reaching definitions analysis from Lecture 3, the pointer analysis from Lectures 9–10, and the taint analysis from Lecture 13 one by one into Datalog rules, comparing them side by side with the imperative versions; finally discusses the advantages and disadvantages of this route, real systems such as Doop and Soufflé, and connects to the site's assignment.

## The Datalog Language

### Data Model: Predicates, Atoms, and Facts

Datalog is a “restricted subset” of the logic language Prolog, and its data model is consistent with relational databases. Three basic concepts:

- Predicate: a proposition with a fixed number of arguments, e.g., `Succ(p, q)` means “the direct successor of program point p is q”. A predicate corresponds to a two-dimensional table; a row of the table is a fact, and a row of facts is a basic proposition considered to hold, e.g., `Succ(n1, n2)`.
- Atom: an expression of the form `Succ(p, q)`, whose arguments can be constants or variables.
- Predicates fall into two categories: EDB (Extensional Database) predicates store input facts—the input of the analysis, extracted directly from the program and CFG; IDB (Intensional Database) predicates store derived facts—the output of the analysis, computed by rules.

Turning a program into EDB facts means recording each “thing the analysis needs to know” as one row: control-flow edges as `Succ`, assignments as `Assign`, allocations as `Alloc`, and so on. This is the first reason Datalog is a good fit for program analysis: there is no need to invent any data structures; all the input the analysis needs is tables.

Notation note: in strict Datalog textbooks, constants begin with lowercase letters and variables begin with uppercase letters; program-analysis literature (such as Doop) tends to write variables in lowercase as well. These lecture notes follow the latter: among the names appearing in a rule, any name that is “first bound by the body and then used by the head or later” in that rule is a variable, and the rest are constants (such as `n1`, `δ1`, `τ2`, and field names `f`).

### Rules: Horn Clauses

The form of a rule:

$$H \leftarrow B_1, B_2, \ldots, B_n$$

The head $H$ is an atom; the body $B_1, \ldots, B_n$ is a conjunction of several atoms, and the comma is read as “and.” Meaning: as long as every atom in the body can be matched by existing facts, the head holds—so the new fact corresponding to the head is added to the database. Such a clause is called a Horn clause in logic.

When writing Datalog, it is customary to write the arrow pointing right as `:-`. For example:

```prolog
RD(p, d) :- Succ(q, p), RD(q, d).
```

Read as “for all program points p, q and definition d: if d reaches q, and the immediate successor of q is p, then d reaches p”. Variables in a rule are implicitly universally quantified; one rule plus a set of facts can instantiate a large number of new facts—this is exactly the source of “one rule replaces a loop”: the loop body is written as pattern matching.

### Four Hard Constraints

Datalog makes substantial cuts to expressiveness in order to “guarantee termination and allow systematic optimization by the engine”; there are four constraints:

1. No function symbols: predicate arguments can only be constants or variables; compound terms such as `f(x)` cannot appear. This guarantees that the argument values of facts come from a finite constant domain, the total number of facts is finite, and inference necessarily saturates and terminates.
2. Safety (also called range restriction): every variable appearing in the head must also appear in the body. For example, `P(x) :- Q(y).` is illegal—x is never constrained by the body and cannot be instantiated.
3. Negation must be stratified (stratified negation): one can write `!Kill(q, d)` in the body to mean “no such fact exists”, but cyclic dependencies in which a rule negates itself while being computed are not allowed between rules; all rules must be arrangeable into several strata, and negation in each stratum may only refer to facts in lower strata that have already saturated.
4. Finite constant domain: the set of values of fact arguments (the Herbrand domain) consists of EDB constants and constants appearing in the derivation, and must be finite.

The cost of these four constraints is expressiveness; in return: any Datalog program necessarily terminates, has a unique semantics (least fixed point), and the engine can safely perform global optimizations such as semi-naive evaluation, join reordering, and indexing.

### Queries

After evaluation saturates, one can ask questions (queries) to IDB predicates: `?- RD(n4, d)` asks “which definitions reach n4”. A query is not just for retrieving results: magic sets rewriting can turn “compute all facts bottom-up” into “compute only the facts needed to answer that query”, and is one of the most important on-demand optimizations on the engine side.

A one-sentence comparison with SQL: Datalog rules without recursion are equivalent to SQL’s SELECT-WHERE; the essential increment of Datalog is that “rules can refer to themselves”—recursive rules plus fixed-point evaluation. The propagation rules to be written later in this lecture (definition flow, points-to set propagation, taint propagation) are all recursive rules, which determines that they cannot be written in SQL and are merely routine in Datalog. This is also the origin of Datalog being called a “deductive database” language in its early years.

## Least Fixed-Point Semantics

### Saturation = Computing the Least Fixed Point

Denote the set of all facts by $F$, and denote the action of the rule set on $F$ by the operator $T$: $T(F)$ is the result of “using $F$ to match the bodies of all rules and merging the resulting head facts into the set.” Rules are monotone: the more facts there are, the more facts can be derived—only more, that is, $F \subseteq F'$ implies $T(F) \subseteq T(F')$.

The semantics of a Datalog program is defined as the least fixed point:

$$\mathrm{Facts}^{*} = \mu X.\ \mathrm{EDB} \cup T(X)$$

Starting from the EDB and repeatedly applying $T$ until no new facts are produced is called saturation. This is isomorphic to the data-flow fixed-point theorem in Lecture 5: the set of facts forms a finite lattice under the subset relation (intersection and union are meet and join), $T$ is a monotone operator, and iteration starting from the least element must reach the least fixed point, and this solution is unique. The questions that Lecture 5 painstakingly argued—“why does iteration stop, and why does the result exist and is unique?”—are directly guaranteed in Datalog by two language constraints: “no function symbols + safety”; the engine does not need to perform any termination check. Recursion in rules also does not cause a “recursion depth” problem: evaluation does not expand the call stack; it only performs fact saturation, and recursion is merely “the same rule being applied in multiple rounds.”

### Naive Evaluation and Semi-Naive Evaluation

How does the engine run saturation? Naive evaluation: in each round, re-match all rules against all facts and merge the results into the fact set, until a round has no new facts. The drawback is obvious: round $k$ re-derives all facts already derived in rounds 1 through $k-1$, and the vast majority of matches are duplicated work.

The idea of semi-naive evaluation is akin to the worklist in Lecture 6: only a match that uses at least one new fact from the previous round can produce new facts. Approach: denote the set of new facts from the previous round as the delta $\Delta$; for each body IDB predicate position of each rule, generate a rule variant in which that position is bound to $\Delta$ and the remaining positions are bound to the full set of facts; evaluate the union of all variants and retain only genuinely new facts.

```text
// 半朴素求值的骨架
F := EDB                       // 全量事实
Δ := 首轮推导得到的新事实
repeat
    N := 空集
    for 每条规则 R, R 的身体中每个 IDB 谓词 P:
        生成变体 R'：身体中的一个 P 换成 ΔP，其余 IDB 谓词用全量 F
        对 R' 的所有匹配组合，把 F 中还没有的头部事实加入 N
    F := F ∪ N
    Δ := N
until N 为空
```

### Mini worked example: transitive closure on a graph

Take a minimal recursive program to experience “saturation.” EDB facts: `Edge(a,b)`, `Edge(b,c)`, `Edge(c,d)`; rules:

```prolog
Reach(x, y) :- Edge(x, y).
Reach(x, z) :- Reach(x, y), Edge(y, z).
```

Saturation process:

| Round | New Reach facts |
| --- | --- |
| Round 1 | (a,b), (b,c), (c,d) |
| Round 2 | (a,c), (b,d) |
| Round 3 | (a,d) |
| Round 4 | None, saturated |

The (a,c) in Round 2 is derived from the match “(a,b) is a new fact from the previous round”—this is exactly the significance of semi-naive evaluation evaluating only delta-containing matches: without new facts, the combination of (a,b) and Edge(b,c) would have already been matched in Round 1. `Reach` is the transitive closure of `Edge`, and also the least fixed point of the “reachability” problem; if Edge is replaced by CFG edges and the semantics of the predicate is replaced by data-flow meaning, the skeletons of reaching definitions in Lecture 3 and taint propagation in Lecture 13 are all exactly like this.

Compare with Lecture 6: the worklist uses “nodes” as the scheduling unit; only nodes whose IN/OUT have changed put their successors back into the queue; semi-naive evaluation uses “relations” as the scheduling unit; only matches containing delta tuples can possibly produce new tuples. The common word between the two is “incremental”—except that one is scheduled manually by us, and the other is completed automatically by the engine.

## Writing Reaching Definitions Analysis with Datalog

### From Programs to Facts

Bring over the Reaching Definitions Analysis from Lecture 3. Each definition event is recorded as a constant $\delta$; there are four EDB predicates:

- `Succ(p, q)`: CFG edge, q is the direct successor of p;
- `Gen(q, d)`: statement q generates definition d (there is an assignment to the variable defined by d at q);
- `Kill(q, d)`: statement q redefines the variable defined by d (and d is not the definition at q itself);
- `Var(d, v)`: the variable defined by definition d is v (used for querying and display).

Example program (straight-line code plus one redefinition):

```text
n1: x = 1        // 生成 δ1；x 在此被重新定值会杀死旧定值
n2: y = 2        // 生成 δ2
n3: x = 3        // 生成 δ3；杀死 δ1
n4: print(x)     // 使用点
```

EDB facts:

| Predicate | Fact |
| --- | --- |
| Succ | (n1,n2)、(n2,n3)、(n3,n4) |
| Gen | (n1,δ1)、(n2,δ2)、(n3,δ3) |
| Kill | (n1,δ3)、(n3,δ1) |
| Var | (δ1,x)、(δ2,y)、(δ3,x) |

### Rules Side by Side with Imperative Equations

IDB predicate: `RD(p, d)`—definition d reaches the entry of program point p. Two rules:

```prolog
// 规则 1：定值点生成，流向直接后继
RD(p, d) :- Succ(q, p), Gen(q, d).
// 规则 2：已到达 q 的定值，若 q 未杀死它，继续流向后继
RD(p, d) :- Succ(q, p), RD(q, d), !Kill(q, d).
```

Compare item by item with the imperative equations from Lecture 3:

| Imperative equation (Lecture 3) | Datalog counterpart | Explanation |
| --- | --- | --- |
| In $OUT[s] = gen[s] \cup (IN[s] - kill[s])$, “$gen$ directly enters $OUT$” | Rule 1 | Gen facts flow one step along edges |
| “$IN[s] - kill[s]$ live propagation” | Rule 2 | `!Kill` is stratified negation: Kill is EDB, and negation does not fall on any recursive cycle |
| $IN[s] = \bigcup_{q \in pred(s)} OUT[q]$ | `Succ(q, p)` in the two rules | Match once for each predecessor q; the union is completed automatically |
| Boundary condition $OUT[entry] = \emptyset$ | EDB contains no edge entering the entry | The entry has no predecessor, so the rule cannot match |
| Iterate to a fixed point | Semi-naive evaluation saturates | The same least fixed point |

Everything that the imperative version has to write—“initialization, iteration order, IN/OUT storage and merging”—disappears: the relational model subsumes iteration, merging, and termination conditions into the evaluator's general mechanism.

### Worked Example: How Facts Saturate

Starting from EDB, examine new additions round by round following the semi-naive idea (saturation when there are no new additions in round 3):

| Round | New RD facts | Justification |
| --- | --- | --- |
| Round 1 | (n2,δ1), (n3,δ2), (n4,δ3) | Rule 1: Gen flows one step along Succ |
| Round 2 | (n3,δ1), (n4,δ2) | Rule 2: (n2,δ1) continues to flow through n2 without killing δ1; (n3,δ2) passes through n3 unimpeded |
| Round 3 | None | (n3,δ1) wants to go to n4 but is blocked by `!Kill(n3,δ1)`; saturated |

Saturation result $RD = \{(n2,\delta1), (n3,\delta1), (n3,\delta2), (n4,\delta2), (n4,\delta3)\}$. Query “reaching definitions of x at n4”: filter with `Var(d, x)` to obtain $\{(n4, \delta3)\}$—x’s old definition δ1 is killed at n3, and only the latest definition reaches the use point, exactly matching the hand calculation in Lecture 3. Note that in round 2, δ1 is blocked while δ2 passes through: the two propagations are handled separately in different matches of the same rule—“kill logic” and “control-flow direction” both collapse into join matching in Datalog, with no if or loops anymore.

## Writing Pointer Analysis and Taint Analysis in Datalog

### Input Facts and Propagation Rules

The EDB for pointer analysis directly corresponds to the input statements in Lectures 8–10:

```prolog
// EDB：从程序提取
Alloc(x, o).       // x = new T()：分配点 o 的抽象对象
Assign(x, y).      // x = y
Store(x, f, y).    // x.f = y
Load(y, x, f).     // y = x.f
CallSite(l, m).    // 调用点 l 调用（静态）方法 m
Actual(l, i, x).   // l 的第 i 个实参是 x
Formal(m, i, p).   // m 的第 i 个形参是 p
RetVar(l, r).      // 调用点 l 的返回值赋给 r
RetOfM(m, ret).    // 方法 m 的返回值变量是 ret
```

IDB predicates: `VarPT(x, o)` denotes $pt(x) \ni o$; `FldPT(o1, f, o2)` denotes $pt(o_1.f) \ni o_2$. The four propagation rules are shown alongside those in Lectures 9–10:

| Statement | Imperative rule (Lectures 9–10) | Datalog rule |
| --- | --- | --- |
| `x = new T()` | $o_i \in pt(x)$ | `VarPT(x, o) :- Alloc(x, o).` |
| `x = y` | $pt(y) \subseteq pt(x)$ | `VarPT(x, o) :- Assign(x, y), VarPT(y, o).` |
| `x.f = y` | For every $o_i \in pt(x)$: $pt(y) \subseteq pt(o_i.f)$ | `FldPT(o1, f, o2) :- Store(x, f, y), VarPT(x, o1), VarPT(y, o2).` |
| `y = x.f` | For every $o_i \in pt(x)$: $pt(o_i.f) \subseteq pt(y)$ | `VarPT(y, o2) :- Load(y, x, f), VarPT(x, o1), FldPT(o1, f, o2).` |

Two interpretations are worth pausing to chew over:

- “For every object $o_i$ in $pt(x)$” in Datalog is just writing one more `VarPT(x, o1)` in the body—“every” becomes a join;
- In an imperative solver, the scheduling problem of “wait until $pt(x)$ has a value before dynamically adding edges” does not exist in Datalog: the engine matches rules with existing facts each round, and new facts are naturally filled in layer by layer—scheduling is taken over by the evaluator's fixed-point semantics.

Calls and taint (connecting to Lecture 13):

```prolog
// 实参传形参；返回值传给接收变量（静态调用示意）
VarPT(p, o) :- CallSite(l, m), Actual(l, i, x), Formal(m, i, p), VarPT(x, o).
VarPT(r, o) :- CallSite(l, m), RetVar(l, r), RetOfM(m, ret), VarPT(ret, o).

// 污点：source 注入 = 给返回值挂一条事实；sink 检查 = 一次 join
Taint(t) :- Source(l, t).
VarPT(r, t) :- Source(l, t), RetVar(l, r).
Leak(l, a, t) :- SinkArg(l, a), CallArg(l, a, x), VarPT(x, t), Taint(t).
```

`Leak(l, a, t)` reads as “the a-th argument of sink call site l carries taint t”—the judgment $\tau_s \in pt(a_k)$ from Lecture 13 lands verbatim in the last rule. The targets of virtual calls must be joined out from `VarPT` and the type hierarchy (the declarative formulation of “pointer-driven call graph”); here, to save space, a static call is used for illustration.

### Worked example: declarative replay of the previous lecture's program

Convert the program from the Lecture 13 worked example verbatim into facts: `Alloc(b, o1)`; `Source(l2, τ2)` and `RetVar(l2, s)`; `Assign(t, s)`, `Store(b, f, t)`, `Load(u, b, f)`; `CallSite(l6, wrap)` plus `Actual(l6, 1, u)`, `Formal(wrap, 1, p)`, `RetVar(l6, r)`, `RetOfM(wrap, ret)`; inside wrap, `Assign(q, p)` and `Assign(ret, q)`; sink configuration `SinkArg(l7, 1)` and `CallArg(l7, 1, u)`, `SinkArg(l8, 1)` and `CallArg(l8, 1, r)`.

Derivation proceeds in batches by dependency depth (the “step” in the table below is the minimum dependency order; the engine’s actual semi-naive rounds may merge or interleave several steps, and the saturated result remains unchanged):

| Step | Newly added IDB fact | Basis |
| --- | --- | --- |
| 1 | `VarPT(b,o1)`, `VarPT(s,τ2)` | Alloc; Source injection |
| 2 | `VarPT(t,τ2)` | Assign ← `VarPT(s,τ2)` |
| 3 | `FldPT(o1,f,τ2)` | Store ← `VarPT(b,o1)` and `VarPT(t,τ2)` |
| 4 | `VarPT(u,τ2)` | Load ← `VarPT(b,o1)` and `FldPT(o1,f,τ2)` |
| 5 | `VarPT(p,τ2)` | Call argument passing ← `VarPT(u,τ2)` |
| 6 | `VarPT(q,τ2)` | `Assign(q,p)` |
| 7 | `VarPT(ret,τ2)` | `Assign(ret,q)` |
| 8 | `VarPT(r,τ2)` | Return value rule |
| 9 | `Leak(l7,1,τ2)`, `Leak(l8,1,τ2)` | Sink check |

The result is exactly consistent with the imperative worked example: the same points-to sets and the same two taint flows. The comparison between the two lectures illustrates the central thesis of this lecture: an imperative solver and declarative rules are two ways of writing the same least fixed point—one writes “how to compute,” and the other writes “what to compute.”

### Context sensitivity: adding one parameter column is enough

In Lectures 11–12, context-sensitive pointer analysis required refactoring the solver: the worklist holds contextualized pointers, methods must be expanded by context, and the heap must also carry context. In Datalog, this is a change at the level of “adding context parameters to predicates”:

```prolog
// 调用点敏感（k=1）示意：c 是变量侧的调用点上下文，h 是堆上下文
VarPT(c, x, h, o) :- Assign(x, y), VarPT(c, y, h, o).
// 进入被调方法时拼接上下文：c1 = c 拼上调用点 l（超长截断）
VarPT(c1, p, h, o) :- CallSite(l, m), Actual(l, i, x), Formal(m, i, p),
                      CtxOf(c, l, c1), VarPT(c, x, h, o).
```

The form of the four propagation rules remains completely unchanged; each tuple simply has two more columns (variable context, heap context); only the one rule for context construction changes. This is exactly the famous selling point of the Doop paper: switching to a different context-sensitivity strategy often requires changing only one or two rules—whereas in an imperative implementation this is a drastic refactoring. This is also the fundamental reason why the Datalog approach is popular in research scenarios with an “explosion of analysis variants”: the analysis specification becomes data, and variants can be directly compared in controlled experiments.

## Advantages, disadvantages, and real-world systems

### Advantages

1. Conciseness: rules correspond almost verbatim to textbook equations; the "analysis specification" is the documentation—readable, auditable, reviewable.
2. Automatic engine optimization: semi-naive evaluation, join order selection, indexing, magic sets—optimizations you would have to tune yourself in an imperative setting are handled uniformly by the engine according to a cost model.
3. Easy to extend: context sensitivity, field sensitivity, and taint tracking are all just adding predicates and adding rules; variants differ by only a few lines, so the cost of precision-comparison experiments is extremely low.
4. Rapid prototyping: the path from idea to runnable experiment is short; changing one line of a rule verifies a hypothesis.

### Limitations

1. Performance ceiling: the constant factors and scalability of a general-purpose engine are inferior to those of a hand-tuned specialized solver (such as an imperative implementation with fine-grained data structures like Tai-e); on large-scale programs, it is highly dependent on the quality of the engine's join optimization.
2. Limited expressiveness: non-monotonic computation (global aggregation, iterative dependencies with complex negation) is hard to write; expressions beyond stratified negation all require workarounds.
3. Weak control: worklist ordering, on-demand triggering, incremental analysis, and fine-grained interaction with external modules (such as reflection resolvers) are not as convenient as in imperative style.
4. Difficult debugging: symptoms are often just "a tuple is missing from the result", which is harder to locate than state-by-state inspection in imperative style.

### The Relationship Among Doop, Soufflé, and Tai-e

Doop is a landmark framework for Datalog program analysis (OOPSLA 2009, Bravenboer and Smaragdakis): it uses Datalog to write the entire family of whole-program pointer analyses for Java—various context-sensitive strategies and field-sensitive strategies are all rule variants on the same skeleton, and call edges are also derived declaratively by joining `VarPT` with the type hierarchy (pointer-driven call graph). The engines that ran Doop in its early years relied on commercial systems; nowadays the mainstream is Soufflé: an open-source Datalog engine that can compile rules into efficient C++ or even parallel code, supporting Doop's scale on large Java programs. Declarative specifications plus compiled execution turn “switch to another context strategy and rerun” from weeks of work into a matter of changing a few lines of rules.

Tai-e and the assignments A5–A8 on this site represent the imperative route: hand-written worklist, on-demand edge construction, and fine-grained memory layout. The two routes solve the same least fixed point, and the choice is an engineering trade-off: if you have many research variants and want to rapidly iterate and compare precision, choose Datalog; if you pursue extreme performance and need fine-grained control (especially in a teaching framework), choose the imperative approach. Quite a few research efforts of the course team span exactly these two routes, drawing on the strengths of each.

## Connection to In-Site Assignments

The `datalog-fixpoint` problem on the site requires implementing a mini Datalog evaluator: input EDB facts and Horn rules (stratified negation allowed), implement both naive and semi-naive evaluation, output the fixed-point fact set and answer queries. Implementation points: build indexes by predicate to speed up matching, incremental set deduplication, and in each round evaluate only the rule variants whose body contains the previous round's delta. After finishing, you can use the reaching definitions rules from this lecture for end-to-end self-testing: feed in the program manually computed in Lecture 3 and compare the saturated result. The small transitive-closure graph (the three-node example above) is the most suitable unit test: the result can be computed by hand, and each round's delta can be checked item by item.

## Summary and Self-Check

Key points review:

1. A Datalog program = EDB facts + monotone rules, and its semantics is the least fixed point; “no function symbols + safety + stratified negation” guarantees termination and optimizability, and rule recursion has no depth problem.
2. Semi-naive evaluation is isomorphic to the worklist from Lecture 6: it uses “relation delta” as the scheduling unit; the lattice and fixed-point theory from Lecture 5 apply here as usual.
3. Reaching definitions, pointer analysis, and taint analysis can all be translated into rules one by one; “union merge” and “for each pointed-to object” collapse respectively into “multiple-rule union” and “body join”; sink checking is just a three-table join.
4. Context sensitivity in Datalog is adding columns, while in the imperative style it is restructuring the solver—this is the decisive advantage of the declarative route in variant research.
5. The cost is the performance ceiling and controllability; Doop and Soufflé represent the declarative industrial route, while Tai-e represents the imperative teaching and research route.

Self-check questions:

1. Translate the live-variable analysis (backward) from Lecture 3 into Datalog: which EDB predicates are needed? How should `Succ` be used to reflect “propagation backward along control flow”?
2. If function symbols are allowed, what happens when `P(f(x)) :- P(x).` is combined with the fact `P(a)`? Using “finite constant domain,” explain how termination is broken.
3. In semi-naive evaluation, if the same IDB predicate appears twice in a rule body (self-join), how many variants need to be generated? If one fewer is generated, what will be missed; if one extra is generated, what will be wasted?

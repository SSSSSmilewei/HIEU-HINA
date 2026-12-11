> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

Starting from this lecture, we enter the main body of the course: data-flow analysis (Data Flow Analysis, DFA). Its idea can be stated in one sentence: **on the control-flow graph (CFG), associate a "data-flow value" with each program point—that is, what value the abstract fact you care about takes at that point—and then propagate repeatedly until the values at all points no longer change**. A "program point" refers to the position before and after each statement executes; the "abstract fact" is determined by the analysis goal: if asking "which definitions can reach here", store the set of definitions; if asking "which variables will still be used", store the set of variables; if asking "which expressions have already been computed and can be reused", store the set of expressions. The correctness question of the analysis (which points should have which values) is completely determined by three things: "control flow + transfer functions + merge operator", and these three things are all determined by **the problem itself**—this is the main thread to be repeatedly demonstrated in this lecture and the next.

This lecture and the next lecture together cover three of the most classic data-flow analyses; their inputs and outputs are compared as follows:

| Analysis | What is stored at each program point | Direction | Merge operator | Typical application |
|---|---|---|---|---|
| Reaching Definitions (RD) | Set of definitions that can reach the point | Forward | Union $\cup$ | Uninitialized check, ud chain |
| Live Variables (LV) | Set of variables that will still be used afterward | Backward | Union $\cup$ | Dead assignment elimination, register allocation |
| Available Expressions (AE) | Set of expressions that must have already been computed before the point | Forward | Intersection $\cap$ | Common subexpression elimination |

The three analyses share the same iterative skeleton (initialization, scanning in order, looping to a fixed point); they differ only in three things: what the data-flow values look like, how the transfer function is computed, and how merge points are merged. This lecture first walks through RD and LV completely, including two round-by-round iterative worked examples; Lecture 4 adds AE and compares the three in the same table. Study advice: first focus on each analysis's **problem** (what it actually wants to know), then derive the direction and operators, and only then look at the equations—if you reverse the order, you will fall into the misery of "memorizing formulas."

## Reaching Definitions Analysis (Reaching Definitions)

First define a **definition** (definition): an assignment to variable `v`. Every statement of the form `v = …` in the program produces a definition; on this page they are numbered using $d_i$, for example $d_1$ denotes the definition of some variable by statement 1. A definition $d$ **reaches** (reach) program point $p$ if there exists a path from after $d$ to $p$ along which the variable is **not redefined** (not killed). The last sentence is the entire essence of this analysis: no matter how long the path is, as long as there is not a single new assignment to the same variable along the way, the definition counts as reaching; once it is reassigned, the old definition is “dead” on this path. Therefore, whether a definition can reach a point is answered by “looking at each path separately”—some paths keep it alive, some paths kill it, and the results of the two paths are combined with “or”: as long as there is one live path, it counts as reaching. This is exactly the semantics of may (possible) analysis.

Reaching definitions analysis answers two direct application questions. First, **uninitialized variable check**: at each point where a variable is used, check which definitions reach it; if no definition reaches a use point of a variable (there is no definition of that variable in the reaching set), then the variable is **possibly uninitialized** here, and report it. Second, **ud chain (use-definition chain)**: associate each "use point" with "all definitions that can reach it", and a program-level definition-use relationship network is built—it is the foundational data for many subsequent optimizations and checks (e.g., empty definition propagation, def-use chain construction).

Now write the analysis as equations. For statement $s$, let $\mathrm{IN}[s]$ be the set of definitions before entering $s$, and $\mathrm{OUT}[s]$ be the set of definitions after leaving $s$. Forward analysis: information flows forward from the entry, so the IN of each statement is merged from the OUT of its **predecessors**; and $s$'s own contribution to the information is the transfer function:

$$\mathrm{OUT}[s] = \mathrm{gen}[s] \cup (\mathrm{IN}[s] - \mathrm{kill}[s])$$

$$\mathrm{IN}[s] = \bigcup_{p \in \mathrm{pred}(s)} \mathrm{OUT}[p]$$

$$\mathrm{OUT}[\mathrm{entry}] = \emptyset$$

The meanings of the three notations must be pinned down precisely. $\mathrm{gen}[s]$: the new definition **generated by** statement $s$ itself (e.g., the gen of `b = a + b` is its own definition $d$)—it appears unconditionally in OUT. $\mathrm{kill}[s]$: the definitions **killed** by $s$—**all other definitions** with the same name as the variable defined by $s$ (reassignment invalidates the old definitions). Read these two together as the transfer function: “OUT = my new definitions, plus the part of IN that I have not killed.” The boundary condition $\mathrm{OUT}[\mathrm{entry}] = \emptyset$ says that no definitions exist before the program entry. Note that these three equations align exactly with the framework from Lecture 1: $\cup$ is the join operator for may problems, and $\mathrm{gen}/\mathrm{kill}$ are the two sets that “abstraction + approximate computation” boils down to.

Take a tiny example with only two statements to make gen and kill concrete. Let the program be `b = 1; b = 2;`, and denote the definitions by $d_1$ (`b = 1`) and $d_2$ (`b = 2`), respectively. The first statement is $\mathrm{gen} = \{d_1\}$, $\mathrm{kill} = \{d_2\}$ (it redefines b and kills all other definitions of b in the program); the second statement is $\mathrm{gen} = \{d_2\}$, $\mathrm{kill} = \{d_1\}$. Substituting into the equations: $\mathrm{OUT}[s_1] = \{d_1\}$, $\mathrm{IN}[s_2] = \{d_1\}$, $\mathrm{OUT}[s_2] = \{d_2\} \cup (\{d_1\} - \{d_1\}) = \{d_2\}$—$d_1$ is killed at the second statement and no longer reaches beyond it. The result is consistent with intuition: the only definition reaching after `b = 2` is $d_2$.

## Reaching Definitions: Complete Worked Example

Now run the entire algorithm completely on a program with branches and loops. The program under analysis (7 three-address code instructions):

```text
s1: a = 1
s2: b = 2
s3: if a < b goto s5
s4: b = a + b
s5: c = a - b
s6: if c > 0 goto s4
s7: return c
```

Control flow: if s3 is true, jump to s5; if false, fall through into s4; s4 flows sequentially into s5; s5 and s6 belong to the same block, and if s6 is true, jump back to s4 (back edge); if false, fall through to s7. The block partition and adjacency list are:

```text
B1 = {s1, s2, s3}   B2 = {s4}   B3 = {s5, s6}   B4 = {s7}
entry → B1
B1 → B2, B3      （s3 条件跳转的两条出边）
B2 → B3          （顺序落空）
B3 → B2, B4      （s6 真跳回 B2，假落空到 B4）
B4 → exit
```

There are 4 definitions in the whole program: $d_1$ = the definition of a at s1, $d_2$ = the definition of b at s2, $d_4$ = the definition of b at s4, $d_5$ = the definition of c at s5. First list the gen and kill for each statement:

| Statement | gen | kill | Description |
|---|---|---|---|
| s1 `a = 1` | {d1} | ∅ | a has no other definitions to kill |
| s2 `b = 2` | {d2} | {d4} | Kill the other definition of b at s4 |
| s3 `if a < b goto s5` | ∅ | ∅ | A conditional statement neither generates nor kills definitions |
| s4 `b = a + b` | {d4} | {d2} | Redefine b, kill d2 |
| s5 `c = a - b` | {d5} | ∅ | c has no other definitions to kill |
| s6 `if c > 0 goto s4` | ∅ | ∅ | Conditional statement |
| s7 `return c` | ∅ | ∅ | Return statement |

Solving algorithm (iterative skeleton for the forward may version):

```text
OUT[entry] = ∅;  其余所有 IN/OUT 初始化为 ∅
while (存在某个 IN 或 OUT 发生变化) {
    按任意顺序遍历语句 s：
        IN[s]  = 所有前驱 p 的 OUT[p] 之并
        OUT[s] = gen[s] ∪ (IN[s] − kill[s])
}
```

Below, iterate round by round in the fixed order s1…s7 (one round means a complete scan of all statements; when scanning a statement, use the **current** latest OUT values of its predecessors, so values just updated earlier in the round are immediately visible to later parts). Initially, all IN and OUT are ∅, and at the boundary OUT[entry] = ∅.

**Round 1**: s1's only predecessor is entry, $\mathrm{IN}[s_1] = \emptyset$, $\mathrm{OUT}[s_1] = \{d_1\}$. s2 inherits s1's OUT and adds its own definition: $\mathrm{IN}[s_2] = \{d_1\}$, $\mathrm{OUT}[s_2] = \{d_1, d_2\}$. s3 is a conditional, passing through unchanged. s4 has two predecessors (s3 and s6); at this moment s6's OUT is still the initial value ∅, so $\mathrm{IN}[s_4] = \{d_1, d_2\} \cup \emptyset = \{d_1, d_2\}$, $\mathrm{OUT}[s_4] = \{d_4\} \cup (\{d_1, d_2\} - \{d_2\}) = \{d_1, d_4\}$. s5's predecessors are s3 and s4: $\mathrm{IN}[s_5] = \{d_1, d_2\} \cup \{d_1, d_4\} = \{d_1, d_2, d_4\}$, $\mathrm{OUT}[s_5] = \{d_5\} \cup \{d_1, d_2, d_4\} = \{d_1, d_2, d_4, d_5\}$. s6 passes through unchanged, s7 inherits s6's OUT. Round 1 ends; the values at each point are as shown in the left half of the table below.

**Round 2**: s1, s2, s3 unchanged. The OUTs of s4's two predecessors are both ready: $\mathrm{IN}[s_4] = \{d_1, d_2\} \cup \{d_1, d_2, d_4, d_5\} = \{d_1, d_2, d_4, d_5\}$—the back edge has brought information from the loop back! Thus $\mathrm{OUT}[s_4] = \{d_4\} \cup (\{d_1, d_2, d_4, d_5\} - \{d_2\}) = \{d_1, d_4, d_5\}$. s5 updates accordingly: $\mathrm{IN}[s_5] = \{d_1, d_2\} \cup \{d_1, d_4, d_5\} = \{d_1, d_2, d_4, d_5\}$, $\mathrm{OUT}[s_5]$ is still the universal set $\{d_1, d_2, d_4, d_5\}$ (gen itself has added d5). s6, s7 unchanged.

**Round 3**: Recompute all statements; every IN and OUT is exactly the same as in Round 2—no value changes any more, the **fixed point** (fixpoint) is reached, and iteration terminates. Complete record of the three rounds:

| Statement | Round 1 IN / OUT | Round 2 IN / OUT | Round 3 IN / OUT |
|---|---|---|---|
| s1 | ∅ / {d1} | ∅ / {d1} | ∅ / {d1} |
| s2 | {d1} / {d1,d2} | {d1} / {d1,d2} | {d1} / {d1,d2} |
| s3 | {d1,d2} / {d1,d2} | {d1,d2} / {d1,d2} | {d1,d2} / {d1,d2} |
| s4 | {d1,d2} / {d1,d4} | {d1,d2,d4,d5} / {d1,d4,d5} | {d1,d2,d4,d5} / {d1,d4,d5} |
| s5 | {d1,d2,d4} / {d1,d2,d4,d5} | {d1,d2,d4,d5} / {d1,d2,d4,d5} | {d1,d2,d4,d5} / {d1,d2,d4,d5} |
| s6 | {d1,d2,d4,d5} / {d1,d2,d4,d5} | {d1,d2,d4,d5} / {d1,d2,d4,d5} | {d1,d2,d4,d5} / {d1,d2,d4,d5} |
| s7 | {d1,d2,d4,d5} / {d1,d2,d4,d5} | {d1,d2,d4,d5} / {d1,d2,d4,d5} | {d1,d2,d4,d5} / {d1,d2,d4,d5} |

Every entry in the result can be used to practice "reading the table". For example, IN[s4]: $d_2$ and $d_4$ arrive at the same time—when first entering the loop via s1→s2→s3→s4, it is $d_2$ that arrives (s4 has not executed); after going around and returning to s4, it is $d_4$ that arrives (s4 itself has just defined it, and b was not touched along the way); may semantics unions the two paths, so both are present. Another example is IN[s7]: the arrival of $d_1$ means the initial value of a stays live all the way to the exit; the arrival of $d_5$ means the c used either comes from this definition at s5 (in fact, s5 is a must-pass point of s7, so $d_5$ is **definitely** present). Yet another example: IN[s5] contains $d_2$ and $d_4$: there are two reaching definitions of the same "b" at s5; this is exactly the many-to-many relationship of "use point ← definition point" that the ud chain needs to record.

Three engineering details have all shown up in this example and are worth naming. First, **values outside the boundary**: OUT[entry] is fixed to ∅; before the program entry there is no definition. Second, **initial values**: except for entry, all are initialized to ∅—for may analysis, "paths not yet computed" are first treated as "nothing"; iteration only adds things to the set, and the final result is unaffected. Third, **iteration order**: this example scans in the order s1…s7; changing to another order (e.g., starting from s5) only changes the number of rounds, not the final fixed point—the reason will be proved in Lecture 5 on lattice theory; for now, just remember the conclusion.

## Live Variables Analysis (Live Variables)

The second classic analysis looks at the program from a different perspective. A variable $v$ is **live** at program point $p$ if and only if: there exists some path starting from $p$ on which $v$ **will be used later**, and it is not reassigned before that use. In other words, "Will the value currently in hand still be useful later?" If it will be useful, it is live; if not (or if it is overwritten before use), it is dead. Note the two qualifications in the definition: "there exists some path"—as long as one path can use it, it counts as live; this is may semantics; "the value before being reassigned"—liveness is about the "value", not the "variable name"; once it is reassigned, the old value is dead.

This problem is inherently **backward-looking**: whether a value is used depends on the future and is unrelated to how it came about in the past. Thus LV is a **backward** analysis: information flows from exit to entry, the OUT of each statement is merged from the IN of its successors, and the statement's own contribution to the point "before" it is written as a function of OUT. Let $\mathrm{use}[s]$ be the set of variables in $s$ that are **read before being defined**, and $\mathrm{def}[s]$ be the set of variables defined by $s$; the equation is:

$$\mathrm{IN}[s] = \mathrm{use}[s] \cup (\mathrm{OUT}[s] - \mathrm{def}[s])$$

$$\mathrm{OUT}[s] = \bigcup_{t \in \mathrm{succ}(s)} \mathrm{IN}[t]$$

$$\mathrm{IN}[\mathrm{exit}] = \emptyset$$

Reading the transfer function: "live variables before entering me = variables I use, plus variables that are live when leaving me but are not defined by me". The meaning of subtracting $\mathrm{def}[s]$: an assignment to a variable by $s$ immediately kills its previous old value—the old value is overwritten. $\mathrm{use}[s]$ unconditionally goes into IN: even if this variable is dead in OUT, $s$ itself uses it, so it must be live before entering $s$. The order of $\mathrm{use}$ and $\mathrm{def}$ must be pinned down precisely: in `x = x + 1`, x is read first and then written, so both $\mathrm{use}[s] = \{x\}$ and $\mathrm{def}[s] = \{x\}$ hold; whereas in `y = x + 1`, only $\mathrm{use} = \{x\}$ and $\mathrm{def} = \{y\}$ hold. Boundary condition $\mathrm{IN}[\mathrm{exit}] = \emptyset$: after the program ends, no value will be used.

Take a look, in contrast with RD, at the “duality” of the equations: RD asks about the past (which definitions have flowed here) → forward, IN joins from the OUT of predecessors; LV asks about the future (which uses are still waiting ahead) → backward, OUT joins from the IN of successors. The transfer functions of both analyses are “unconditionally add one of its own, subtract one it kills,” and both joins use union—because both are may problems.

## Live Variables: Complete Worked Example + Applications

Reuse the program and CFG from the RD worked example for easy comparison. First list use and def:

| Statement | use | def | Description |
|---|---|---|---|
| s1 `a = 1` | ∅ | {a} | no variable on the right-hand side |
| s2 `b = 2` | ∅ | {b} | right-hand side is a constant |
| s3 `if a < b goto s5` | {a,b} | ∅ | the condition reads two variables |
| s4 `b = a + b` | {a,b} | {b} | reads old b, writes new b |
| s5 `c = a - b` | {a,b} | {c} | reads a, b, writes c |
| s6 `if c > 0 goto s4` | {c} | ∅ | the condition reads c |
| s7 `return c` | {c} | ∅ | the return value uses c |

The solver skeleton for backward analysis is completely isomorphic to RD, except that the direction is reversed:

```text
IN[exit] = ∅;  其余所有 IN/OUT 初始化为 ∅
while (存在某个 IN 或 OUT 发生变化) {
    按任意顺序遍历语句 s：
        OUT[s] = 所有后继 t 的 IN[t] 之并
        IN[s]  = use[s] ∪ (OUT[s] − def[s])
}
```

Iterate round by round in reverse order s7…s1 (backward analysis converges faster when scanning in reverse order, but this is likewise not mandatory). Initially all ∅.

**Round 1**: The successors of s7 are exit, $\mathrm{OUT}[s_7] = \emptyset$, $\mathrm{IN}[s_7] = \{c\}$. The successors of s6 are s4 (true branch) and s7 (fall-through): at this point s4 has not yet been processed and is still the initial value ∅, while s7 has just produced $\{c\}$, hence $\mathrm{OUT}[s_6] = \emptyset \cup \{c\} = \{c\}$, $\mathrm{IN}[s_6] = \{c\} \cup (\{c\} - \emptyset) = \{c\}$. The only successor of s5 is s6: $\mathrm{OUT}[s_5] = \{c\}$, $\mathrm{IN}[s_5] = \{a, b\} \cup (\{c\} - \{c\}) = \{a, b\}$—the old value of c is overwritten by s5 and does not enter IN. The only successor of s4 is s5: $\mathrm{OUT}[s_4] = \{a, b\}$, $\mathrm{IN}[s_4] = \{a, b\} \cup (\{a, b\} - \{b\}) = \{a, b\}$. The successors of s3 are s5 and s4: $\mathrm{OUT}[s_3] = \{a, b\} \cup \{a, b\} = \{a, b\}$, $\mathrm{IN}[s_3] = \{a, b\}$. s2: $\mathrm{OUT} = \{a, b\}$, $\mathrm{IN} = \{a\}$ (b is killed by its own definition). s1: $\mathrm{OUT} = \{a\}$, $\mathrm{IN} = \emptyset$ (a is killed by itself).

**Round 2**: The change occurs inside the loop. s7 is unchanged; the two successors s4 and s7 of s6 are now $\{a, b\}$ and $\{c\}$ respectively: $\mathrm{OUT}[s_6] = \{a, b, c\}$ (**changed**), $\mathrm{IN}[s_6] = \{a, b, c\}$—the back edge propagates the message "a and b are still used in the loop" back to the loop tail. s5 is updated accordingly to $\mathrm{OUT}[s_5] = \{a, b, c\}$, but $\mathrm{IN}[s_5]$ remains $\{a, b\}$ (c is redefined at s5). Recomputing s4, s3, s2, s1 once each yields no changes.

**Round 3**: Recomputing all statements yields no changes, and the fixed point is reached. Records for the three rounds:

| Statement | Round 1 IN / OUT | Round 2 IN / OUT | Round 3 IN / OUT |
|---|---|---|---|
| s1 | ∅ / {a} | ∅ / {a} | ∅ / {a} |
| s2 | {a} / {a,b} | {a} / {a,b} | {a} / {a,b} |
| s3 | {a,b} / {a,b} | {a,b} / {a,b} | {a,b} / {a,b} |
| s4 | {a,b} / {a,b} | {a,b} / {a,b} | {a,b} / {a,b} |
| s5 | {a,b} / {c} | {a,b} / {a,b,c} | {a,b} / {a,b,c} |
| s6 | {c} / {c} | {a,b,c} / {a,b,c} | {a,b,c} / {a,b,c} |
| s7 | {c} / ∅ | {c} / ∅ | {c} / ∅ |

The payoff of reading the table contrasts with RD. At the program entry (IN[s1]) there is nothing—values just entering the program have no old values to speak of; at the program exit (OUT[s7]) no variable is live either. Inside the loop body, a, b, and c are all live: on every iteration all three variables are read. Most interesting is s5: before entering it, only a and b are live, and c is **not** live—because c's old value is about to be overwritten, and no one cares about "c" at this point. This is exactly the information needed for dead assignment elimination.
Both direct applications are built on "reading the table".

**Application 1: dead assignment elimination.** An assignment `v = e` is a "dead assignment" if the new value it assigns is not used thereafter—in LV terms, the OUT of that assignment statement does not contain v (and the statement itself has no other side effects). In this case the entire assignment can be deleted without changing program behavior. Consider a small example:

```text
1: x = 1
2: y = 2
3: x = x + 1
4: return x
```

Backward analysis: $\mathrm{IN}[4] = \{x\}$; $\mathrm{OUT}[3] = \{x\}$, $\mathrm{IN}[3] = \{x\}$; $\mathrm{OUT}[2] = \{x\}$, so $y \notin \mathrm{OUT}[2]$—the value assigned by `y = 2` is declared dead as soon as it leaves, and the whole statement is deleted. Delete `x = 1` as well? No: $x \in \mathrm{OUT}[1]$ (it is read by statement 3), it is live. The theoretical basis of official assignments A1 (live variables) and A3 (dead code detection) is exactly this analysis: the criterion for "deleting dead assignments" in A3 is precisely the result of LV.

**Application 2: register allocation.** The compiler must fit "infinitely many" source variables into "finitely many" physical registers: variables whose live ranges overlap cannot share a register (they would overwrite each other), and **non-live variables do not occupy registers**. Each "live range" output by live variable analysis is exactly the input to the graph-coloring register allocation algorithm. In this example, the live ranges of a, b, and c inside the loop body overlap with one another, so all three must stay in registers; after the exit and before the entry, all registers can be freed.

It is illuminating to contrast how LV is used with RD: RD's answers are written at "use points" (which definitions this use comes from), while LV's answers are written at "definition points" (whether anyone still wants this definition). For the same program, one looks forward and the other looks backward, each serving completely different applications—but the iterative skeleton is exactly the same. This is the flavor of the data-flow analysis "framework"; Lecture 5 will turn it into rigorous mathematics.

## The divide between may and must

Both analyses in this lecture are **may** analyses: at merge points they take the union, and the conclusion is "there exists some path that satisfies it." The available expressions analysis in the next lecture is a **must** analysis: at merge points it takes the intersection, and the conclusion is "all paths satisfy it." Why are RD and LV may analyses, while AE is a must analysis? **It is determined by the problem itself, not by the designer's whim.** The derivation involves only three questions:

1. Is it asking about the past or the future? Asking 'can it flow here' (definitions flow from the past) → forward; asking 'will it be used' (use in the future) → backward. The direction is determined by this.
2. Is it asking 'may' or 'must'? 'Is there a path that lets a definition reach' 'is there a path that will use this value'—as long as one path holds, give an affirmative answer → may → union. 'Has this expression been computed on every path'—must hold on every path → must → intersection.
3. What counts as 'error'? Missing a real possibility (should reach but does not, should be used but is not) makes the conclusion wrong → taking the union of sets is safe; a false positive about a fact that is not necessary will mislead optimization → intersection keeps it strict.

Use these three questions to preview the next lecture: available expressions asks 'up to this point, has some expression been computed on **every** path and not overwritten'—asks about the past, so forward; asks 'must', so intersection; a false positive would make common subexpression elimination replacement wrong, so it must be strict. With these three questions in hand, the equations in Lecture 4 can almost be derived by yourself.

The reverse reminder is equally important: **if the may/must choice is wrong, the analysis's purpose is ruined**. Pairing the RD problem with intersection ('reaches on all paths') can of course also compute a fixed point, but it cannot answer the 'may be uninitialized' check—a variable not initialized on some path is missed under the 'reaches on all paths' criterion, and what is missed is a real defect. The lattice theory in Lecture 5 will turn this intuition of 'choosing the right merge operator' into a theorem: may analysis needs the least fixed point, must analysis needs the greatest fixed point, and the choice of initial value is exactly to put them in their proper places.

## Summary and Self-Check

Key points of this lecture:

- Data-flow analysis = assign a data-flow value to each program point on the CFG, and propagate along edges to a fixed point; the definition of the analysis is completely determined by the 'problem': direction (asking about the past/future), transfer function (what it adds and kills), merge operator (may/must).
- Reaching definitions: forward, may, union; $\mathrm{OUT}[s] = \mathrm{gen}[s] \cup (\mathrm{IN}[s] - \mathrm{kill}[s])$; 'reaching' requires no redefinition on the path; applications are uninitialized-variable checking and ud chains.
- Live variables: backward, may, union; $\mathrm{IN}[s] = \mathrm{use}[s] \cup (\mathrm{OUT}[s] - \mathrm{def}[s])$; applications are dead assignment elimination (the theoretical core of A1/A3) and register allocation.
- Both worked examples verify the same skeleton: outside the boundary is ∅, internal initial values are all ∅, iterate in any order to a fixed point; iteration order only affects the number of rounds, not the result.
- may asks 'is there a path', must asks 'is it on every path'—the available expressions in the next lecture will complete the intersection version.

Self-check questions:

1. In the final result of the RD worked example, IN[s7] contains d1 and d5 but not d3—does d3 exist in this program? If s7 is changed to `return b`, what will IN[s7] become?
2. In the LV worked example, IN[s5] does not contain c while OUT[s5] contains c. Please explain why 'c is not live before s5' and 'c is live after s5' are not contradictory.
3. If the merge operator of RD is changed from union to intersection (leaving everything else unchanged), what impact will this have on the final result of the program in this lecture? Which real use case will be broken by this change?

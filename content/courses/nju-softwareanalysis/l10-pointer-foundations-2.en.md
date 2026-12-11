> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

At the end of Lecture 9, pointer analysis could already handle four types of statements within a method: New, Assign, Store, Load. But real programs consist of thousands of methods; as soon as there is a call statement, the analyses from the previous two lectures are insufficient: which method the call goes to, how actual parameters are passed to formal parameters, how return values get back to the call site, and whom `this` points to are all cross-method data flows. This lecture brings in the fifth type of statement—Call—and presents the most important Call rule in pointer analysis: **use the runtime type of the receiver object to perform method dispatch, and according to the dispatch result build call edges, pass actual parameters, and receive return values**. In this way, the call graph is no longer an input to the analysis but becomes an **output** of the analysis: pointer analysis and call graph construction depend on each other and proceed synchronously, which the official material calls “build while using” (on-the-fly call graph construction).

This lecture has three parts: first, the Call rule itself, including a detail specifically emphasized by the official material—why the receiver cannot propagate along PFG edges like actual parameters; second, upgrade the single-method skeleton from Lecture 9 into a complete interprocedural algorithm (`AddReachable` and `ProcessCall`), run it completely on the official classic small example, and then compare the counts with call graph construction by CHA; third, return to the algorithm engineering side, discuss the complexity and processing-order issues of the full field-sensitive version, and finally preview Lecture 11 with an example in which “context insensitivity conflates two calls”.

## Call Statements and the Call Rule

### Statement Form to Handle

First, clarify the call syntax that the analysis cares about. A virtual call is written as

$$
l\colon\ r = x.k(a_1, \ldots, a_n)
$$

where $l$ is the call site number, $x$ is the receiver variable, $k$ is the method signature (method name + parameter types), $a_1, \ldots, a_n$ are the actual parameters, and $r$ receives the return value. This is consistent with the notation in the Java calls section of Lecture 7: the target method of a virtual call depends on the **runtime type of the receiver object**, and is the only source of call uncertainty in the program. Static calls (`invokestatic`) and special calls (`invokespecial`, covering constructors, private methods, and `super` calls) can all have their targets determined at compile time and do not depend on pointer information, so their rules are much simpler: directly resolve the target method, and pass actual parameters and return values as usual.

### Call Rule

Pointer analysis's handling of virtual calls is condensed into a single inference rule. There are two premises: the receiver object $o_i$ is in $pt(x)$; dispatch using the type of $o_i$ yields the target method $m$. There are four conclusions: add a call edge; pass $o_i$ to the `this` variable of $m$; pass actual arguments to formal parameters; pass the return value back to the call site. Formalization (official version):

$$
\frac{o_i \in pt(x),\quad m = Dispatch(o_i, k)}
{l \to m,\quad o_i \in pt(m_{this}),\quad pt(a_j) \subseteq pt(m_{p_j})\ (1 \le j \le n),\quad pt(m_{ret}) \subseteq pt(r)}
$$

Explain item by item:

- **$Dispatch(o_i, k)$**: Following the definition from Lecture 7—look up $k$ on the allocation type $T$ of object $o_i$; if it is not found in $T$, search upward along the superclass chain and return the **nearest** definition. Note that dispatch only looks at the type of $o_i$ and is independent of the declared type of variable $x$; this is exactly where pointer analysis goes beyond CHA.
- **Call edge $l \to m$**: The set of all call edges constitutes the call graph produced by this analysis.
- **$o_i \in pt(m_{this})$**: The receiver object is passed into the `this` variable of the target method.
- **$pt(a_j) \subseteq pt(m_{p_j})$**: The points-to set of each actual argument flows into the corresponding formal parameter; skip when the actual argument is a constant or a non-reference value.
- **$pt(m_{ret}) \subseteq pt(r)$**: $m_{ret}$ is the variable that stores the return value of $m$; every `return v` statement in the method body treats $v$ as flowing to $m_{ret}$. When the call has no lvalue (such as a standalone `x.k();`), omit the return-value propagation.

On the PFG, argument and return value passing are just ordinary edges:

| Propagation | PFG edge |
|---|---|
| actual argument → formal parameter | $a_j \to m_{p_j}$ |
| return value → lvalue | $m_{ret} \to r$ |

### Why the receiver does not flow along PFG edges

Arguments can add edges $a_j \to m_{p_j}$, but the receiver **cannot** add edges in the same way $x \to m_{this}$; this is a design decision that the official slides devote two pages to explaining. Suppose a variable $x$ whose declared type is the base class points to objects of three subclasses: $pt(x) = \{new\ A,\ new\ B,\ new\ C\}$; the call site executes `x.foo();`; each of the three subclasses defines `foo()`; thus three targets are dispatched: `A.foo`, `B.foo`, `C.foo`.

- **If** edges $x \to m_{this}$ are added for every target: the three edges pour **all** objects of $pt(x)$ into the `this` of **every** target—`this` of `A.foo` will point to both `new B` and `new C`, and the other two targets are the same. In other words, the receiver's points-to relations are mixed up among the three target methods (spurious points-to relations for this variables).
- **Correct approach**: dispatch object by object according to the Call rule; $o_i$ goes only into the `this` of the single target $Dispatch(o_i, foo)$. The `this` of `A.foo` contains only `new A`, and the `this` of `B.foo` contains only `new B`.

So in the algorithm implementation, the receiver's propagation does not go through `AddEdge`; instead, when processing each new object $o_i$, $\langle m_{this}, \{o_i\} \rangle$ is **put directly into WL**—each receiver object flows precisely to the one target method dispatched from it.

### Beyond Declared Types: native and Unknown Objects

The Call rule assumes that $Dispatch(o_i, k)$ must resolve to a method with bytecode. In reality there are exceptions: `native` methods (JNI implementations) have no analyzable Java bytecode, and the targets of reflective calls are unclear from a static perspective. For such “black boxes,” if the analysis wants to maintain soundness it must handle them conservatively—for example, assuming that they may return arbitrary references, may modify the state of reachable objects, or writing hand-written summaries (summary) for common library methods according to platform conventions. An analysis that completely ignores them is unsound, and the missed real behaviors will spread through the gaps in the call graph. This issue is left to Lecture 16 on soundiness to address head-on; here you only need to remember: the shine of the Call rule is built on the premise that “target methods are resolvable and analyzable.”

## Complete Worked Example: Interprocedural Analysis under Pointer Analysis

Before embedding the Call rule into the algorithm, first run through the official interprocedural example by hand to see clearly how “pointer analysis builds the call graph” actually operates. Program (following the official slides, statements numbered by line):

```java
class A {
    static void main() {
        A a = new A();     // 第 3 行 → 对象 o3
        A b = new B();     // 第 4 行 → 对象 o4
        A c = b.foo(a);    // 第 5 行：调用点
    }
    A foo(A x) { ... }
}
class B extends A {
    A foo(A y) {
        A r = new A();     // 第 11 行 → 对象 o11
        return r;
    }
}
```

Class hierarchy: `B extends A`, `B` overrides `foo`. Allocation sites name objects by line number: `o3`, `o4`, `o11`. Assume `main` is the entry method, and all points-to sets start empty.

**Step 0 (Initialization)**: `main` is reachable; processing its New statement yields $WL = [\langle a, \{o_3\}\rangle,\ \langle b, \{o_4\}\rangle]$; there are no assignment statements in `main`. Step-by-step execution:

| Step | Processing | Effect |
|---|---|---|
| 1 | $\langle a, \{o_3\} \rangle$ | $pt(a) = \{o_3\}$. $a$ is not the receiver of any call, so nothing happens |
| 2 | $\langle b, \{o_4\} \rangle$ | $pt(b) = \{o_4\}$. $b$ is the receiver of the call on line 5; see the expansion below |
| 3 | $\langle B.foo/this, \{o_4\} \rangle$ | $pt(B.foo\text{ 的 }this) = \{o_4\}$ (receiver in place) |
| 4 | $\langle r, \{o_{11}\} \rangle$ | $pt(r) = \{o_{11}\}$; along the new edge $r \to c$, enqueue $\langle c, \{o_{11}\} \rangle$ |
| 5 | $\langle y, \{o_3\} \rangle$ | $pt(y) = \{o_3\}$ (the object of actual argument `a` reaches the formal parameter) |
| 6 | $\langle c, \{o_{11}\} \rangle$ | $pt(c) = \{o_{11}\}$. WL is empty; terminate |

List the contents of WL after each step separately (read together with the table above; this makes it clear that the "event order" has no effect on the result, only on the number of steps):

| Processed | Remaining in WL |
|---|---|
| Initialization | $\langle a,\{o_3\}\rangle$, $\langle b,\{o_4\}\rangle$ |
| Step 1 ($\langle a,\{o_3\}\rangle$) | $\langle b,\{o_4\}\rangle$ |
| Step 2 ($\langle b,\{o_4\}\rangle$) | $\langle B.foo/this,\{o_4\}\rangle$, $\langle r,\{o_{11}\}\rangle$, $\langle y,\{o_3\}\rangle$ |
| Step 3 | $\langle r,\{o_{11}\}\rangle$, $\langle y,\{o_3\}\rangle$ |
| Step 4 | $\langle y,\{o_3\}\rangle$, $\langle c,\{o_{11}\}\rangle$ |
| Step 5 | $\langle c,\{o_{11}\}\rangle$ |
| Step 6 | Empty, algorithm terminates |

Compare with the order in the step 2 expansion: $\langle m_{this},\{o_i\}\rangle$ is enqueued when the edge is built, $\langle r,\{o_{11}\}\rangle$ produced by `AddReachable` is enqueued subsequently, and $\langle y,\{o_3\}\rangle$ additionally issued by `AddEdge(a, y)` is enqueued last. If WL is changed to a stack (LIFO), the processing order will be reversed, but at the end of step 6 all points-to sets, the call graph, and the set of reachable methods are exactly the same as in the table above.

The expansion in Step 2 is the core of the entire interprocedural mechanism, corresponding one by one to the four conclusions of the Call rule:

1. **Dispatch**: the new object $o_4$ enters $pt(b)$, and perform $Dispatch(o_4, foo)$ on the call `b.foo(a)` at line 5. The type of $o_4$ is `B`, and `B` overrides `foo`, so the target is $m = B.foo(A)$.
2. **Pass receiver**: $\langle B.foo/this, \{o_4\} \rangle$ is enqueued (processed in step 3).
3. **Build call edge**: add the edge $5 \to B.foo(A)$ to the call graph; `B.foo` was not reachable before and now enters the reachable world — scanning its statements, the New at line 11 enqueues $\langle r, \{o_{11}\} \rangle$; argument passing builds the edge $a \to y$, and at this point $pt(a) = \{o_3\}$ is non-empty, so the edge additionally enqueues $\langle y, \{o_3\} \rangle$ (processed in step 5); return-value passing builds the edge $r \to c$ (at this moment $pt(r)$ is empty, so nothing enters the WL yet — once the object flows to $r$ in step 4, it travels along the edge to $c$).

**Final result**: $pt(a) = \{o_3\}$, $pt(b) = \{o_4\}$, $pt(B.foo/this) = \{o_4\}$, $pt(y) = \{o_3\}$, $pt(r) = \{o_{11}\}$, $pt(c) = \{o_{11}\}$; the call graph has only one edge $\{5 \to B.foo(A)\}$; the reachable method set is $\{A.main,\ B.foo(A)\}$, 2 in total. At no step in the entire process was the declared type `A` of `b` used—dispatch only looks at the type of the receiver object $o_4$.

## Comparison with CHA: number of targets, number of reachable methods, points-to sets

### The Same Program, Two Call Graphs

Still the same program as above. When CHA (class hierarchy analysis) from Lecture 7 resolves the call `b.foo(a)` on line 5, it is based on the **declared type** `A` of `b`: it performs Dispatch once for `A` and each of all its subtypes (`A`, `B`), obtaining the target set $\{A.foo(A),\ B.foo(A)\}$—although at runtime `b` can only be an object of `B`, `A.foo` is also counted as a possible target. The official slides directly give the comparison:

| | CHA | Pointer Analysis |
|---|---|---|
| Number of targets at call site 5 | 2 (`A.foo` and `B.foo`) | 1 (`B.foo`) |
| Call edges | $5 \to A.foo$, $5 \to B.foo$ | $5 \to B.foo$ |
| Number of reachable methods | 3 (`main`, `A.foo`, `B.foo`) | 2 (`main`, `B.foo`) |
| The edge for `A.foo` | **spurious call edge** (spurious call edge) | does not exist |

To make the gap visible, fill in the `A.foo` function body omitted in the official example as `A foo(A x) { A t = new A(); return t; }` (the allocation site is denoted $o_t$). At this point, the difference between the two methods will continue to amplify along the data flow:

- Under CHA, `A.foo` is mistakenly considered reachable, and its method body is analyzed as usual: one more method is analyzed, and an extra batch of New statements; worse still is the merge of return values—the return values of both targets flow to the call-site lvalue `c`, yielding $pt(c) = \{o_t, o_{11}\}$, creating an extra object $o_t$ out of thin air.
- Under pointer analysis, $pt(c) = \{o_{11}\}$, neither more nor less.

The cascading loss caused by a single spurious call edge is threefold: the call graph has one more edge, the reachable world has one more method (and all methods it calls—spurious edges propagate cascadingly), and the points-to sets of relevant pointers become larger (which may in turn contaminate the dispatch at more downstream call sites). For object-oriented code in which declared types are generally biased toward base classes, this kind of amplification effect of CHA is very common; whereas the price paid by pointer analysis is that it must first resolve the points-to relations before it can determine this edge—a chicken-and-egg circular dependency that is resolved by the interprocedural algorithm in the next section.

### The Two Sides of Precision and Soundness

It should be emphasized that both CHA and pointer analysis give sound over-approximations (real call edges are guaranteed to be included); the only difference is 'how much is over-approximated'. The over-approximation of pointer analysis comes from its own conservative aspects: flow-insensitivity, merging objects by allocation site, and (currently) context-insensitivity. Conversely, it is also more precise than CHA in some places: CHA is powerless when 'a method has never been called by any object', whereas pointer analysis creates an edge for that call site only when $pt(x)$ is non-empty—if $pt(x) = \emptyset$ (for example, dead code whose receiver is always `null`), this call site simply has no outgoing edge in the call graph.

## Complete Algorithm for Field Sensitivity

### From Single-Method to Interprocedural: The Structure Only Adds Two Procedures

The single-method algorithm in Lecture 9 hard-codes the initialization of New/Assign at the beginning. After calls are added, the set of statements participating in the analysis becomes dynamically discovered, so the initialization logic is extracted into a separate procedure `AddReachable(m)`: the entry method calls it once at the start; whenever a **new** call edge $l \to m$ is discovered, $m$ is called once. The complete algorithm is as follows (a faithful transcription of the official version; differences from the Lecture 9 skeleton are marked with comments):

```text
Solve(mentry)
  WL = [ ], PFG = { }, S = { }, RM = { }, CG = { }
  AddReachable(mentry)                  // 新：入口方法先入可达世界
  while WL is not empty do
    remove <n, pts> from WL
    Δ = pts – pt(n)
    Propagate(n, Δ)
    if n represents a variable x then
      foreach oi ∈ Δ do
        foreach x.f = y ∈ S do           // Store 规则（同第 9 讲）
          AddEdge(y, oi.f)
        foreach y = x.f ∈ S do           // Load 规则（同第 9 讲）
          AddEdge(oi.f, y)
        ProcessCall(x, oi)               // 新：Call 规则在这里触发

AddReachable(m)
  if m ∉ RM then
    add m to RM                         // RM：可达方法集
    S ∪= Sm                             // S：可达语句集，分析范围随之扩大
    foreach i: x = new T() ∈ Sm do      // New 规则（原初始化逻辑）
      add <x, {oi}> to WL
    foreach x = y ∈ Sm do               // Assign 规则（原初始化逻辑）
      AddEdge(y, x)

ProcessCall(x, oi)
  foreach l: r = x.k(a1,…,an) ∈ S do    // 以 x 为接收者的每个调用点
    m = Dispatch(oi, k)                 // 按接收者对象分派
    add <mthis, {oi}> to WL             // 传接收者：直接入队，不走 PFG 边
    if l → m ∉ CG then                  // 每个调用点×目标只处理一次
      add l → m to CG                   // 建调用边
      AddReachable(m)                   // 新目标进可达世界
      foreach parameter pi of m do
        AddEdge(ai, pi)                 // 传实参
      AddEdge(mret, r)                  // 传返回值
```

`Propagate` and `AddEdge` are **word-for-word identical** to those in Lecture 9 and are not copied again. Compared with the Lecture 9 skeleton, there are only three structural changes: initialization is upgraded to `AddReachable` (can be called repeatedly); the main loop has an additional `ProcessCall(x, oi)`; the global state has additional $S$ (reachable statements), $RM$ (reachable methods), and $CG$ (call graph). The four old rules are retained as-is—Store/Load still trigger only for new objects in Δ, and `AddEdge` still re-emits the source-side old points-to.

A few details that are easy to overlook:

- **`ProcessCall` is driven by “new objects”**: execute once for each newly added object $o_i$ of variable $x$ and for each call site with $x$ as the receiver. The value of differential propagation shows up again here—without Δ, the same object would cause the same call site to be resolved repeatedly every time it is encountered.
- **Deduplication of `if l → m ∉ CG`**: for the same call site and the same target, build an edge only once and `AddReachable` only once; but enqueuing $\langle m_{this}, \{o_i\} \rangle$ is **outside** deduplication—different receiver objects $o_i$ must each be passed into `this`, even if they dispatch to the same target. The points-to set of `this` is inherently the union of “all possible receivers.”
- **Meaning of the reachable world**: each time `AddReachable` expands by one method, $S$ expands accordingly, and the set of candidate statements when the subsequent main loop scans Store/Load also grows. The algorithm’s output therefore consists of four things: the points-to set of each pointer (pt), the call graph (CG), the reachable method set (RM), and the PFG as a by-product.

### Why does it terminate, and why is the result unique?

Termination has two layers. Method layer: `AddReachable` only does work when `m ∉ RM`; the number of methods is finite, so the reachable world can expand at most to the total number of methods. Points-to layer: each abstract object $o_i$ enters each pointer node's points-to set at most once (guaranteed by the difference), and the number of "pointer × object" combinations is finite; each time a PFG edge is added, the source's current points-to set must be re-propagated once, and the re-propagation amount decreases monotonically over time. After both sources are exhausted, WL will necessarily become empty. Uniqueness of the result follows similarly: the entire algorithm is an iterative solution of a monotone inclusion constraint system, converging to the **least fixed point**; the processing order of WL (FIFO, LIFO, or otherwise) only affects the rounds and time cost, not any final points-to set or the call graph.

### Complexity: polynomial, but worst case close to cubic

Let the number of reachable statements (program size) be $n$, the numbers of PFG nodes and edges be denoted by $|Pointer|$ and $|E|$, and the number of abstract objects by $|O|$. Each object enters each node at most once, so the total amount of WL processing is $O(|Pointer| \times |O|)$; each processing propagates along outgoing edges, and the total amount is of the same order as $O(|E| \times |O|)$; for Store/Load edge addition, each Store/Load statement adds at most one edge for each receiver object, for a total of $O(n \times |O|)$ edges. All three quantities grow polynomially with program size. The worst-case bound cited in the literature for Andersen-style inclusion constraint solving is roughly **cubic order** ($O(n^3)$ level), which is generally not reached in practice—differential propagation keeps duplicate information out, the on-the-fly reachable world cuts away unreachable code, and the WL order can be arranged according to locality. For real large Java programs, such analysis usually completes in minutes, a proven trade-off between usability and precision (Lecture 12 will give measured numbers).

Although the order does not affect the result, it significantly affects the number of iterations. This is entirely rooted in the experience with the data-flow worklist in Lecture 6: FIFO tends to finish propagation within the same method before crossing methods, while LIFO (stack-based) tends to plunge deep into callee methods and then come back; each has its advocates. More sophisticated implementations sort by "call depth" or statement number, so that information flows as much as possible in an order close to the program's written order, reducing repeated triggering caused by "far first, near later". In Tai-e's assignment framework, WL is a queue whose strategy can be chosen. When test cases are large enough, you can observe differences in time consumption among different strategies—the results are exactly the same, but the speed can differ considerably.

## Object Sensitivity Preview: The Pain of Context Insensitivity

This lecture's algorithm analyzes each method only **once**: no matter how many call sites call `foo`, each variable in `foo` has only one points-to set. This is called context-insensitive, and is the target of the next lecture. Use an example that can "cross-contaminate" to lay out the pain point:

```java
class Box {
    Object f;
    void set(Object o) { this.f = o; }   // callee：写入 this 的字段
    Object get() { return this.f; }      // callee：读出 this 的字段（即 x = this.f）
}
static void main() {
    Box b1 = new Box();   // o1
    Box b2 = new Box();   // o2
    b1.set(x);            // 调用点 3：x 的指向集 {ox}
    b2.set(y);            // 调用点 4：y 的指向集 {oy}
    Object r = b2.get();  // 调用点 5
}
```

The runtime intuition is clear: `b1` and `b2` are two different boxes; what is written into `set` is respectively the objects pointed to by `x` and `y`; what `b2.get()` retrieves can only be `oy`; `r` has nothing to do with `ox`. However, a context-insensitive analysis cannot compute this distinction: there is only one copy of `set`; its `this` receives both `o1` and `o2`; parameter `o` receives both $ox$ and $oy$; thus Store `this.f = o` takes effect for all combinations of the two receiver objects and the two parameter objects:

$$
pt(o_1.f) = pt(o_2.f) = \{o_x, o_y\}
$$

Finally, `get` reads the field of `b2`, $pt(r) \supseteq pt(o_2.f) = \{o_x, o_y\}$——`ox` is “strung” into `r`. Comparison table:

| Analysis approach | `set`'s this / parameter o | $pt(o_1.f)$, $pt(o_2.f)$ | $pt(r)$ |
|---|---|---|---|
| Context-insensitive | $\{o_1, o_2\}$ / $\{o_x, o_y\}$ (two call sites merged) | $\{o_x, o_y\}$ | $\{o_x, o_y\}$, containing 1 false-positive object |
| Context-sensitive (call-site distinction) | one copy each for call sites 3 and 4: `this` respectively $\{o_1\}$, $\{o_2\}$, and `o` respectively $\{o_x\}$, $\{o_y\}$ | $\{o_x\}$ and $\{o_y\}$ are each correct | $\{o_y\}$, no false positives |

The root cause is: **variables of methods with the same name under different calling contexts are collapsed into a single copy**. The remedy is to give "one execution of a method" a context that identifies its origin, cloning the method into multiple copies by context and analyzing them separately — this is the topic of Lecture 11: context-sensitive pointer analysis, and its most important and most expensive decision — whether objects on the heap should also carry context.

## Course-Site Assignment Integration

The algorithm in this lecture directly corresponds to the official assignment A5 (context-insensitive pointer analysis): the assignment requires implementing, in the Tai-e framework, the `Solve` main loop, `AddEdge`, `Propagate` (including diff), `AddReachable`, and `ProcessCall` from this lecture, and getting the joint solving of the call graph and points-to

## Summary and Self-Check

Key points of this lecture:

1. The Call rule centers on the receiver object: for each $o_i \in pt(x)$, perform $m = Dispatch(o_i, k)$, add call edge $l \to m$, pass $o_i$ to $m_{this}$, actual arguments to formal parameters, and the return value back to $r$. Dispatch looks at the **allocation type of the object**, not the declared type of the variable.
2. The receiver cannot be propagated along PFG edges to `this`: otherwise, in the multi-target case, each target's `this` would receive all receiver objects, creating spurious points-to; the correct approach is to enqueue $\langle m_{this}, \{o_i\} \rangle$ directly.
3. The interprocedural algorithm has only two more procedures than the single-method version: `AddReachable` (new methods enter the reachable world and take over New/Assign initialization) and `ProcessCall` (trigger the Call rule on new objects in Δ); `AddEdge`/`Propagate` remain unchanged verbatim.
4. On the same program, CHA, because it only looks at declared types, also counts `A.foo` as a target (2 targets, 3 reachable methods, one more object in the points-to set), while pointer analysis counts only methods that are truly possible on the receiver type (1 target, 2 reachable methods); both are sound, and pointer analysis is significantly more precise.
5. The algorithm computes the least fixed point of a monotone constraint system: it necessarily terminates, and the result is independent of processing order; the worst-case complexity is close to cubic, and in practice overhead is controlled by differential propagation, the on-the-fly reachable world, and WL ordering.
6. Context insensitivity merges all `this`, parameters, and local variables of different calls, which is the direct cause of “cross-call contamination”; Lecture 11 fixes this with context sensitivity.

Self-check questions:

1. For the call `l: r = x.k(a1, a2)` with $pt(x) = \{o_1, o_2\}$ and $Dispatch(o_1, k) = m$ as well as $Dispatch(o_2, k) = m$ (the same target): how many edges are added to the CG? What does `m`'s `this` receive? How many times is `AddReachable(m)` called?
2. Change the call in this lecture's worked example to `a.foo(b)` (receiver swapped to `a`): what do the Dispatch results and the call graph become? What is the points-to set of `c`?
3. Why is the deduplication condition inside `ProcessCall` `l → m ∉ CG` rather than "this $o_i$ has already been processed"? If the check were removed and `AddReachable(m)` were called every time, would the algorithm still be correct? What extra work would it do?
4. In the Box example, if `Box` were given a `clear()` method called between the two `set` calls, would the context-insensitive result change? Why does this show that such false positives cannot be eliminated by "running the analysis a few more times"?

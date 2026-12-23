> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

Lecture 11 defined contexts, gave the five context-sensitive rules, and hand-ran a 1-call-site-sensitive worked example. This lecture fills in the remaining three parts. The first part is algorithm engineering: take the interprocedural solver from Lecture 10 and “contextualize” it line by line, looking at which components changed, which do not need a single character changed, and why the termination argument still holds after adding contexts. The second part is the **context-sensitive heap**: the New rule in Lecture 11 has in fact already made objects carry a context; this lecture directly answers “what happens if we give contexts only to pointers and not to the heap”—the answer given by the official worked example is striking: one level of precision worse. The third part is context-sensitive **variants and empirical evidence**: besides call-site sensitivity, there are object sensitivity and type sensitivity; the relationship between precision and overhead of the three has systematic empirical conclusions. This lecture relays the data conventions given in the course and lands on the choice of $k$ and the hybrid strategy of “selecting contexts on demand”.

## Context-Sensitive Solver

### Algorithm: Only Three Components Change

Below is the complete algorithm for the context-sensitive version (a faithful transcription of the official version; the differences from the context-insensitive version are concentrated where the comments are marked “changed”). The context of the entry method is the empty string $[]$:

```text
Solve(mentry)
  WL = [ ], PFG = { }, S = { }, RM = { }, CG = { }
  AddReachable([]:mentry)                    // 改：入口带空上下文
  while WL is not empty do
    remove <n, pts> from WL
    Δ = pts – pt(n)
    Propagate(n, Δ)
    if n represents a variable c:x then      // 改：节点带上下文
      foreach c':oi ∈ Δ do                   // 改：新对象自带堆上下文
        foreach x.f = y ∈ S do               // Store 规则
          AddEdge(c:y, c':oi.f)              // 改：两端都带上下文
        foreach y = x.f ∈ S do                // Load 规则
          AddEdge(c':oi.f, c:y)
        ProcessCall(c:x, c':oi)              // 改：多传一个 c

AddReachable(c:m)
  if c:m ∉ RM then                           // 改：RM 存“上下文×方法”
    add c:m to RM
    S ∪= Sm
    foreach i: x = new T() ∈ Sm do
      add <c:x, {c:oi}> to WL                // 改：对象继承分配语境
    foreach x = y ∈ Sm do
      AddEdge(c:y, c:x)                      // 改：两端带同一语境

ProcessCall(c:x, c':oi)
  foreach l: r = x.k(a1,…,an) ∈ S do
    m = Dispatch(oi, k)                      // 不变：只看对象分配类型
    ct = Select(c, l, c':oi)                 // 改：新增——为被调方法选上下文
    add <ct:mthis, {c':oi}> to WL           // 改：接收者带堆上下文入队
    if c:l → ct:m ∉ CG then                 // 改：调用边两端带上下文
      add c:l → ct:m to CG
      AddReachable(ct:m)
      foreach parameter pi of m do
        AddEdge(c:ai, ct:pi)                // 改：跨语境的实参边
      AddEdge(ct:mret, c:r)                  // 改：跨语境的返回边
```

`Propagate` and `AddEdge` are **character-for-character identical** to those in the context-insensitive version (the official version explicitly notes exactly same as in C.I. analysis)—they are inherently generic operations “on nodes and sets,” and whether nodes carry a prefix is none of their concern. Component-by-component comparison with the context-insensitive version:

| Component | Context-Insensitive Version | Context-Sensitive Version |
|---|---|---|
| Reachable method set RM | Methods $m$ | Context pairs $c\colon m$—the same method can have multiple clones reachable simultaneously |
| New | $\langle x, \{o_i\} \rangle$ enqueued | $\langle c\colon x, \{c\colon o_i\} \rangle$ enqueued: objects carry the allocation context |
| Assign | $\text{AddEdge}(y, x)$ | $\text{AddEdge}(c\colon y, c\colon x)$: add edge within the same context |
| Store/Load | $\text{AddEdge}(y, o_i.f)$ etc. | Field nodes carry object context: $\text{AddEdge}(c\colon y,\ c'\colon o_i.f)$ etc. |
| Call | Dispatch, add edges, pass arguments | One additional $c^t = Select(c, l, c'\colon o_i)$; call edge $c\colon l \to c^t\colon m$; receiver $c'\colon o_i$ flows precisely to `this` of $c^t$ |
| `this` propagation | Directly enqueued, without traversing edges | Likewise directly enqueued; what is enqueued is $c^t\colon m_{this}$ |

Two easily overlooked points: first, **a method can be reachable in multiple contexts at the same time**—`AddReachable(c:m)` is executed once for each different $c$, and the clones each initialize their own New/Assign; second, the argument edge $c\colon a_i \to c^t\colon p_i$ is a **cross-context** edge—data in the call-site context $c$ flows into the callee context $c^t$, and the return edge crosses back in the reverse direction. From then on, the PFG is no longer partitioned by method, but connected into a cross-method network by “context”.

### Termination: Why It Still Holds

The argument for the insensitive version is that the combinations of “object × pointer” are finite. The sensitive version replaces both sets, but the finiteness argument can be carried over: after $k$ truncation, the context set $C$ is finite (at most finite combinations of call-site strings); therefore the contextualized pointer set $CSPointer = (C \times V) \cup (C \times O \times F)$ is finite, and the contextualized object set is also finite. Differential propagation ensures that each contextualized object enters each contextualized pointer at most once, so the WL will necessarily become empty; `AddReachable` uses $c\colon m \notin RM$ for deduplication and executes at most $|C \times M|$ times. Conversely, **if there is no truncation**, the recursive example from Lecture 11 will make contexts grow infinitely—termination is precisely the first reason for the existence of $k$ truncation, and controlling scale is the second.

## Context-Sensitive Heap

### Context Sensitivity for Pointers but Not the Heap: What Difference Does It Make?

The New rule from Lecture 11 lets an object inherit the allocation context ($c\colon o_i$); the importance of this is only clear with a counterexample. The official example (`newX` is a factory method that creates a `X` on each call, stores the argument into a field, and then returns):

```java
n1 = new One();      // 行 1 → o1
n2 = new Two();      // 行 2 → o2
x1 = newX(n1);       // 调用点 3
x2 = newX(n2);       // 调用点 4
n = x1.f;            // 行 5

X newX(Number p) {
    X x = new X();   // 行 8 → o8
    x.f = p;         // 行 9
    return x;
}
```

At runtime: the field of the `X` object created at call site 3 contains `o1`, and the field of the other `X` created at call site 4 contains `o2`; `x1.f` can only read `o1`. The result of being **context-sensitive but heap-insensitive** (method variables are separated, while object $o_8$ carries no context) is:

| Variable / Field | C.S. but no C.S. heap |
|---|---|
| $pt(n_1)$, $pt(n_2)$ | $\{o_1\}$, $\{o_2\}$ |
| $pt([3]\colon p)$, $pt([4]\colon p)$ | $\{o_1\}$, $\{o_2\}$ (parameters separated) |
| $pt([3]\colon x)$, $pt([4]\colon x)$ | $\{o_8\}$, $\{o_8\}$ — **the two contexts share the same object** |
| $pt(x_1)$, $pt(x_2)$ | $\{o_8\}$, $\{o_8\}$ |
| $pt(o_8.f)$ | $\{o_1, o_2\}$ (the Store on line 9 writes to $o_8$ in both contexts) |
| $pt(n)$ | $\{o_1, o_2\}$ — **1 false-positive object $o_2$** |

Root cause: the Store `x.f = p` on line 9 writes, in context $[3]$, “the field of that $X$ allocated by $[3]$”, while in $[4]$ it writes another one—but when heap-insensitive, both writes land on the same $o_8.f$, so the “separation” by method context falls short at the final step.

**Context-sensitive heap** (objects also carry contexts, i.e., the full form of the New rule in Lecture 11) splits $o_8$ into $[3]\colon o_8$ and $[4]\colon o_8$:

| Variable / Field | C.S. + C.S. heap |
|---|---|
| $pt([3]\colon x)$, $pt([4]\colon x)$ | $\{[3]\colon o_8\}$, $\{[4]\colon o_8\}$ |
| $pt(x_1)$, $pt(x_2)$ | $\{[3]\colon o_8\}$, $\{[4]\colon o_8\}$ |
| $pt([3]\colon o_8.f)$, $pt([4]\colon o_8.f)$ | $\{o_1\}$, $\{o_2\}$ |
| $pt(n)$ | $\{o_1\}$—no false positives |

A comparison table summarizes the three combinations; note the third row—**enabling only heap context, not method context** also fails: the insensitive `p` pours $\{o_1, o_2\}$ together into $[3]\colon o_8.f$ and $[4]\colon o_8.f$, and the heaps of the two contexts still contaminate each other. Method context and heap context "take effect as a set":

| Combination | $pt(n)$ | Evaluation |
|---|---|---|
| C.I. (both off) | $\{o_1, o_2\}$ | Baseline, 1 false positive |
| C.S., no C.S. heap | $\{o_1, o_2\}$ | 1 false positive — separating methods is wasted |
| C.I., with C.S. heap | $\{o_1, o_2\}$ | 1 false positive — separating heap is wasted |
| C.S. + C.S. heap | $\{o_1\}$ | No false positives |

(The specific numbers in the third line: the insensitive `p` also receives $\{o_1, o_2\}$, and the insensitive `x` also receives $\{[3]\colon o_8, [4]\colon o_8\}$, so the Store on line 9 writes the full set to **every** heap object: $pt([3]\colon o_8.f) = pt([4]\colon o_8.f) = \{o_1, o_2\}$—even with the heap separated, cross-contamination still occurs, because the data source being written is itself mixed.)

### Where does heap context come from, and how important is it?

Heap contexts do not require new rules: $c$ in the New rule $c\colon o_i \in pt(c\colon x)$ is exactly the context of the method containing the allocation statement—**the most common choice is to inherit the context of the allocating method**. Method contexts and heap contexts can also use different truncation lengths $k$ (e.g., method $k = 2$, heap $k = 1$), because the shapes of their size–precision curves differ.

As for how much it is worth: the course relays the conclusion of their empirical study (the TOPLAS 2020 paper by Yue Li, Tian Tan, Møller, and Smaragdakis)—**for object-oriented languages such as Java, heap context sensitivity brings a greater precision improvement than method context (call stack) sensitivity**; object-oriented programs place a large amount of data on the heap, and most of the data flows that really need to be distinguished occur between 'objects created by the same allocation site in different contexts'. Spending context only on the stack and not separating the heap is often wasted.

## Object sensitivity

### Change the Select: Use the Receiver Object's Allocation Site as the Context

Call-site sensitivity encodes 'which call' as a call-site string; object sensitivity (also called allocation-site sensitivity in the literature) encodes the same thing in the following way: **using the allocation site of the receiver object (together with its heap context) as the context of the callee method**:

$$
Select(\_, \_, c'\colon o_i) = [o_j, \ldots, o_k, o_i] \qquad \text{where } c' = [o_j, \ldots, o_k]
$$

Intuition: in object-oriented programs, 'which object this call operates on' is closer to the essence of data flow than 'which call site it enters from'—the same method acting on different receivers is inherently different logic. The rest of the algorithm remains unchanged word for word; only the definition of `Select` is replaced—this is precisely where the extensibility of the context-sensitive framework lies.

A detail that is easy to overlook: the third parameter of `Select` is $c'\colon o_i$, namely, **the receiver object with its heap context**. Each $o_i$ in the context string is 'allocation site + the heap context in which that allocation site was at the time', which dovetails perfectly with the heap section of this lecture: the context label itself carries the context recursively. In practice, this chain converges quickly—the $k$ of the heap context is usually very small, and a method's caller context inherently limits which receivers it can see. Also note that static methods have no receiver, so object sensitivity's context choice for them degenerates to 'reuse the caller context or the empty context'—such methods are exactly where object sensitivity cannot help in worked example 2 of Lecture 11 (static factory `getNumber`); switching back to the call-site sensitivity idea is more appropriate.

### Official worked example: where object sensitivity wins

The official classic comparison program (wrapper method `set` forwards to `doSet`, and two data flows pass through **the same internal call site**):

```java
a1 = new A();   // o1（行 1）
a2 = new A();   // o2（行 2）
b1 = new B();   // o3（行 3）
b2 = new B();   // o4（行 4）
a1.set(b1);     // 调用点 5
a2.set(b2);     // 调用点 6
x = a1.get();   // 调用点 7

class A {
    B f;
    void set(B b)  { this.doSet(b); }  // 行 12：唯一的内部调用点
    void doSet(B p) { this.f = p; }    // 行 15
    B get()        { return this.f; }  // 行 18
}
```

At runtime: `a1.set(b1)` eventually writes `o3` into `o1.f`, `a2.set(b2)` writes `o4` into `o2.f`, and `x = a1.get()` reads back $\{o_3\}$. Results for the two kinds of 1-level context:

| | 1-call-site sensitivity | 1-object sensitivity |
|---|---|---|
| Clone of `set` | $[5]\colon A.set$, $[6]\colon A.set$ | $[o_1]\colon A.set$, $[o_2]\colon A.set$ |
| Clone of `doSet` | **only one, $[12]\colon A.doSet$** (line 12 is the same call site) | $[o_1]\colon A.doSet$, $[o_2]\colon A.doSet$ (split by receiver) |
| `this` / `p` of `doSet` | $\{o_1, o_2\}$ / $\{o_3, o_4\}$ (the two flows merge) | the $[o_1]$ clone receives $\{o_1\}/\{o_3\}$, and the $[o_2]$ clone receives $\{o_2\}/\{o_4\}$ |
| $pt(o_1.f)$ | $\{o_3, o_4\}$ | $\{o_3\}$ |
| $pt(x)$ | $\{o_3, o_4\}$ (1 false positive) | $\{o_3\}$ |

How call-site sensitivity stumbles on the wrapper method: the two outer call sites (5, 6) can be distinguished, but they both enter `doSet` via **the same call site on line 12**—a 1-level call-site context can only record up to 12, and the two data flows merge again here. Object sensitivity, by contrast, distinguishes all the way down by receiver. The complete result table from the official slides is copied side by side below (the variable column is each clone's `this`/formal parameter points-to set):

1-call-site sensitivity (merging occurs at `doSet`):

| Variable / Field | Points-to set |
|---|---|
| $[5]\colon A.set/this$, $[5]\colon b$ | $\{o_1\}$, $\{o_3\}$ |
| $[6]\colon A.set/this$, $[6]\colon b$ | $\{o_2\}$, $\{o_4\}$ |
| $[12]\colon A.doSet/this$, $[12]\colon p$ | $\{o_1, o_2\}$, $\{o_3, o_4\}$ (the two flows merge) |
| $o_1.f$, $o_2.f$ | $\{o_3, o_4\}$, $\{o_3, o_4\}$ |
| $x$ | $\{o_3, o_4\}$ (contains 1 false positive $o_4$) |

1 Object sensitivity (partition all the way by receiver):

| Variable / Field | Points-to set |
|---|---|
| $[o_1]\colon A.set/this$, $[o_1]\colon b$ | $\{o_1\}$, $\{o_3\}$ |
| $[o_2]\colon A.set/this$, $[o_2]\colon b$ | $\{o_2\}$, $\{o_4\}$ |
| $[o_1]\colon A.doSet/this$, $[o_1]\colon p$ | $\{o_1\}$, $\{o_3\}$ |
| $[o_2]\colon A.doSet/this$, $[o_2]\colon p$ | $\{o_2\}$, $\{o_4\}$ |
| $o_1.f$, $o_2.f$ | $\{o_3\}$, $\{o_4\}$ |
| $x$ | $\{o_3\}$ (no false positives) |

It is worth noting where the merge point is: 1-call-site sensitivity is not a total loss—the two clones of `set` are separate, and `this` at the `set` level still acts independently; the problem is that the data has to flow through the **second** (inner) call site, and a 1-level context cannot remember which outer call site it came from. If 2-call-site sensitivity is used, the contexts of `doSet` become $[5, 12]$ and $[6, 12]$, which can also separate them—but the cost is cloning **all** methods to two levels. Object sensitivity penetrates the wrapper layer with only one level; this is exactly the micro-mechanism by which it has the advantage in Java measurements: in object-oriented code there are extremely many "forwarding methods nested layer upon layer", and the forwarding call sites are all crowded into a few lines of internal code.

### Official worked example: where object sensitivity loses

Conversely, the program used in the Lecture 11 worked example (two `this.id(...)` in `m`) is unfriendly to 1-object sensitivity: the receivers of both calls are the **same** `this` (object $o_3$), and $Select$ gives the same context $[o_3]$, so there is only one copy of $[o_3]\colon C.id$, the formal parameters are merged into $pt([o_3]\colon n) = \{o_{12}, o_{13}\}$, and `x.get()` dispatches to two targets, `One.get` and `Two.get`, adding 1 spurious call edge (5 edges versus 4 for 1-call-site sensitivity), with constant propagation falling back to NAC. **Theoretically, neither's precision includes the other's** (incomparable): for each, there is a class of programs where it wins and the other loses. This also answers "why not just choose object sensitivity blindly".

### Empirical perspective: object sensitivity is overall superior on Java

Theoretically they are incomparable, but in practice there is a clear tendency. The course recounts the measurements from a TOPLAS 2020 paper (the same set of Java benchmarks, 2-level context, with the `2-call` column being call-site sensitivity and the `2-obj` column being object sensitivity; time is in seconds, and `#may-fail-cast` and `#call-graph-edge` are two types of precision metrics, lower is better):

| Benchmark | Time 2-call / 2-obj | Number of potentially failing casts | Number of call graph edges |
|---|---|---|---|
| batik | 6886 / 3300 | 2452 / 1606 | 94211 / 76807 |
| sunflow | 5570 / 1208 | 2504 / 1837 | 100701 / 89866 |
| eclipse | 1896 / 146 | 886 / 546 | 42872 / 38151 |
| chart | 2705 / 282 | 1481 / 883 | 59691 / 52374 |
| bloat | 5712 / 3525 | 1699 / 1193 | 58696 / 53143 |

In all ten out of ten benchmarks, 2-obj is faster and more precise (the table above excerpts 5 rows for illustration; lower numbers in the table are better). The general conclusion given in the course: **for object-oriented languages such as Java, object sensitivity is superior to call-site sensitivity in both precision and efficiency**. The reason is structural: the number of call sites in object-oriented programs is far larger than the number of “live receiver objects,” so the combination space of call-site contexts is naturally larger; while receiver objects naturally correspond to the data-flow boundaries that the program cares about.

### Type Sensitivity: A Coarsening of Object Sensitivity

Taking one more step toward efficiency is **type sensitivity**: the context does not use the allocation site of the receiver object itself, but rather the **type containing that allocation site** ($InType(o_i)$; note that this is the name of the class in which the allocation site is located, not the type of the object):

$$
Select(\_, \_, c'\colon o_i) = [t', \ldots, t'', InType(o_i)] \qquad \text{where } c' = [t', \ldots, t'']
$$

All objects allocated in methods of the same class `X` ($o_3$, $o_5$, $o_7$) are given three contexts $[o_3]$, $[o_5]$, $[o_7]$ by object sensitivity for `foo()`, while type sensitivity gives only one $[X]$. It is a further merging (coarsening) of object sensitivity; **under the same $k$, its precision is no higher than that of object sensitivity**, in exchange for fewer clones and faster speed. Empirical measurements (from the same paper): in precision, object > type > call-site; in efficiency, type > object > call-site—type sensitivity is a commonly used compromise starting point in large-scale analysis.

## Complexity and Engineering Trade-offs

### Growth in the Number of Contexts

The cost of context sensitivity comes almost entirely from the number of clones. In the worst case, the number of call-site contexts at the $k$ level grows as the $k$-th power of the number of call-site combinations—if a method is called from $d$ call sites and the call chain depth is $k$, its number of clones can reach the order of $d^k$; whereas the number of contexts under object sensitivity is constrained by “the number of allocation sites of live receiver objects” and is usually somewhat smaller. In practice: $k$ is set to a very small value (usually no more than 3), among which **$k = 2$ is commonly used**; method contexts and heap contexts can use different $k$; many tools default to asymmetric configurations such as “method 2 objects, heap 1 object.” Context-insensitive analysis is on an entirely different order of magnitude—there are no clones, and its space and time overhead is usually a fraction of that of sensitive analysis, but the drop in precision is also significant (the empirical table in the official slides can serve as a reference: on the same benchmark, sensitive analysis spends several times more time in exchange for an order-of-magnitude reduction in cast false positives and spurious call edges).

### Hybrid Strategy: Spend Context Where It Counts

A one-size-fits-all $k$ is bad: turning on 2-level context uniformly for all methods spends the money mainly on utility methods that did not need to be distinguished in the first place. The course paraphrases the keyword in the paper title—**on-demand context selection** (selective context sensitivity): enable sensitivity only for methods that are “worth it” and keep the rest insensitive. Empirical signals for deciding what is “worth it” include: being shared by many call sites, having parameters/return values fed directly into virtual calls or casts, being getters/setters with field accesses inside, and the like. The course’s stance can be summarized as: **context is a budget, allocated according to precision gains**—this is the same engineering philosophy as Lecture 16’s soundiness: “explicitly model the hard parts and pragmatically approximate the rest.”

Compress all the trade-offs of this lecture into a single decision quick-reference:

| Question | Default answer | Basis |
|---|---|---|
| Which method context to choose? | For Java, prefer object sensitivity | Comprehensively superior in both precision and efficiency on the official ten benchmarks |
| What value to take for $k$? | Start from 2, rarely exceed 3 | Cost grows with the power of $k$; after 2 levels the benefit decays quickly |
| Enable heap context or not? | Enable, and pair it with method context | `newX` worked example: without heap context, method context is wasted |
| Is the heap's $k$ the same as the method's? | Can be smaller (e.g., heap 1, method 2) | The "context diversity" of heap objects is naturally lower than that of call sites |
| What if the budget is insufficient? | Tiered: sensitive for key methods, insensitive for utility methods | The argument of selective context sensitivity |

This table is a "convention" rather than a theorem: switch to another language (functional, scripting), or another downstream query (call graph vs. type cast vs. taint), and the optimal solution will shift. Understanding **why** each default is a default is more important than memorizing the defaults themselves.

## Connection to Official Assignments

This lecture corresponds to official assignments A6 and A7. A6 (Context-Sensitive Pointer Analysis) requires implementing this lecture's algorithm inside Tai-e: making `Select` a pluggable policy (so 1/2/3-call-site and object sensitivity can be switched within the same framework), deduplicating `AddReachable` by $c\colon m$, and naturally inheriting heap contexts via the New rule. A7 (Alias-Aware Interprocedural Constant Propagation) is the downstream application of this lecture: it first runs pointer analysis to obtain alias relationships, then conservatively merges writes reachable via aliases during interprocedural constant propagation—closing the full loop of "how pointer analysis results feed back into dataflow analysis," and serving as the engineering counterpart to the worked example in Lecture 11 where `i` evaluates to 1. There is currently no corresponding coding problem on-site, so focus on understanding the lecture notes; we recommend self-checking with Lecture 11's worked example by hand-tracing the same program under all three `Select` policies (empty, $[l]$, and $[o_i]$)—if all three points-to sets come out right, you have mastered this lecture. If you proceed to the official A6/A7 assignments, verify four milestones in order: (1) after adding context, change `AddReachable`'s deduplication key to $c\colon m$ so a method reached a second time under the same context skips re-initialization; (2) inside `ProcessCall`, compute $c^t$ on the fly with `Select`, and enqueue the receiver $\langle c^t\colon m_{this}, \{c'\colon o_i\}\rangle$ instead of calling `AddEdge`; (3) once the New rule attaches a heap context to each object, field-node keys change from $o_i.f$ to $c'\colon o_i.f$, which Store/Load dynamic edges must both use; (4) in A7, query aliasing by checking whether two variables' points-to sets intersect, and allow strong updates only when the points-to set contains exactly one object with no aliased writes—all four come directly from the rules in Lectures 11 and 12, and forgetting to carry context in these four places is the most common source of lost points.

## Summary and Self-Check

Key points of this lecture:

1. The context-sensitive solver changes only three components: `AddReachable` and `ProcessCall` carry an extra context (and `Select` is newly added), and the new objects in the main loop are instead determined by $c'\colon o_i$; `AddEdge`/`Propagate` remain unchanged verbatim. Termination is guaranteed by “$k$ truncation ⇒ finite contexts ⇒ both context-sensitive pointers and objects are finite”.
2. The context-sensitive heap is a key part of precision: if only method context is enabled and the heap is not separated, field reads and writes will re-converge on merged objects (in the official `newX` worked example, $o_8.f$ receives two streams of data at the same time, 1 false positive); method context and heap context take effect as a set, and if either is missing, all is in vain. Heap context inherits the context of the allocating method; for Java, its measured precision contribution is greater than that of method context.
3. Object sensitivity replaces `Select` with the “receiver object allocation-site string”: for Java, its measured precision and efficiency are generally better than call-site sensitivity (2-obj is faster and more precise on all official benchmarks), but theoretically the two do not subsume each other—it cannot distinguish multiple calls on the same receiver.
4. Type sensitivity uses the type of the allocation site as context and is a coarsening of object sensitivity: precision object > type > call-site, efficiency type > object > call-site.
5. Cost grows polynomially with $k$: in practice $k$ is very small (often 2), and method and heap can use different $k$; a more refined approach is to enable context for methods in tiers according to benefit (selective context sensitivity).

Self-check questions:

1. In the `newX` worked example, if line 9 is changed to `x.f = p; x.g = p;` (writing two fields), which pointers are tainted when using C.S. without a C.S. heap? After adding heap context, what are $pt(n)$ and $pt(x_2.g)$ respectively?
2. In the official object-sensitive worked example, if in `A` we additionally write a `set2` parallel to `set` that also calls `this.doSet(b)`, what does the number of clones of 1-call-site-sensitive `doSet` become? What about 1-object-sensitive? What difference between the two in the “wrapper method” scenario does this explain?
3. For the same program and the same $k$, why is the number of type-sensitive contexts necessarily no greater than that of object-sensitive contexts? Construct a program that makes the two equal, and then construct a program that makes them differ greatly.
4. Apply the configuration “method $k=2$, heap $k=1$” to the `newX` worked example: will heap objects still be merged? Use this to explain why the heap’s $k$ can be smaller than the method’s.

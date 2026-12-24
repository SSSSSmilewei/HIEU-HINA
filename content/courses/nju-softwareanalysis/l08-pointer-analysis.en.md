> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

The CHA from Lecture 7 builds a call graph using "declared type + class hierarchy": as long as the receiver's declared type is A, **all** subtypes of A must be dispatched once. This causes catastrophic blow-up on real projects: a base class or interface (such as methods of Object, various framework interfaces) has hundreds or thousands of implementing classes, and a single call site can pull in hundreds or thousands of edges; call graph explosion → reachable method explosion → any subsequent analysis explodes along with it. And the vast majority of these edges are spurious: the receiver can never possibly point to objects of those subclasses.

Pointer Analysis (PTA) solves the same problem from another direction: **it does not ask 'who is in the class hierarchy of this type', but asks 'which objects can this receiver variable actually point to'**. Using the real types of the pointed-to objects to perform Dispatch, the call graph naturally becomes precise.

This lecture is the first in the pointer analysis trilogy and answers four questions: what pointer analysis is (definition, may semantics, comparison with CHA); its design space—the respective trade-offs of four dimensions (flow sensitivity, context sensitivity, field sensitivity, heap abstraction); which five kinds of input statements it cares about and what the abstract domain looks like; and how to read and run the two most basic rules (New and Assign). The three rules store, load, and call, along with the complete solver, are covered in Lecture 9.

## What Is Pointer Analysis

### Definition

Pointer analysis computes: **which heap objects (heap object) each pointer (variable, field of an object) may point to**. More formally: let $O$ be the universe of abstract heap objects, and for each pointer $p$ compute the points-to set

$$ pt(p) \subseteq O. $$

It is inherently a may analysis (a concept recurring in Lectures 1 and 3), and the points-to set is an over-approximation:

- sound: objects that the variable may actually point to are definitely in the set (no false negatives);
- precision is not guaranteed: objects in the set may not actually be pointed to (possible false positives).

“May point to” is exactly the semantics needed for call graph construction: take the type of each object in the receiver’s points-to set and use it for Dispatch (the primitive from Lecture 7); the target set is both precise and sound.

The alias problem can be answered directly by consulting the points-to sets; consider a minimal example:

```java
p = new T();
q = p;
r = new T();
```

Compute $pt(p) = pt(q) = \{o_1\}$ and $pt(r) = \{o_2\}$ according to the rules in the next section. Then, for “can p and q be aliases?”—$pt(p) \cap pt(q) = \{o_1\}$ is non-empty, so yes; for “what about p and r?”—the intersection is empty, so the analysis can confidently answer “not aliases” (note that this is still an answer under may semantics: an empty intersection means that **no** object is pointed to by both, and the conclusion is a reliable negative). Conversely, the solving process of pointer analysis in turn depends on the call graph (only when a method is reachable do we know which statements need to be analyzed)—so Lecture 10 will combine the two into a mutually driving loop.

Why does the course say that pointer analysis is the most core and most commonly used analysis in static analysis, “bar none”: it answers three kinds of questions in one go.

1. Alias problem (alias analysis): can two pointers x and y possibly point to the same object? Check whether $pt(x) \cap pt(y)$ is non-empty. Alias information is the raw material for compiler optimizations (eliminating redundant field reads, determining whether two assignments interfere with each other) and for a large number of correctness checks; the official assignment A7, “alias-aware constant propagation,” needs to use it.
2. Precise call graph: as mentioned above, this is the most famous by-product of pointer analysis.
3. Foundation for other analyses: interprocedural constant propagation and taint analysis (Lecture 13, where tainted objects flow along points-to sets) are all built on top of points-to sets.

### Worked example comparing with CHA

At the same call site, let the numbers illustrate the difference between the two methods:

```java
class A {
    void m() { }
}
class B extends A { }              // B 不覆写, 继承 A.m
class C extends A {
    void m() { }                   // 覆写
}
class D extends A {
    void m() { }                   // 覆写
}

public class Main {
    public static void main(String[] args) {
        A x = new B();
        x.m();                    // 调用点 cs
    }
}
```

**CHA**: the receiver's declared type is A, the subtype set is {A, B, C, D}, and Dispatch is performed one by one for signature m:

| Type | Dispatch result | Explanation |
|---|---|---|
| A | A.m | Defined by A itself |
| B | A.m | Inherited, hits the parent class definition |
| C | C.m | Overridden |
| D | D.m | Overridden |

$$ \mathrm{targets}_{CHA}(cs) = \{A.m,\; C.m,\; D.m\} $$

Three targets—although instances of C and D do not exist at all in this program, the A.m hit by B duplicates the one hit by A itself and is counted only once.

**Pointer analysis**: `x = new B()` directly tells us $pt(x) = \{o_B\}$ (o_B is the abstract object of the new statement on this line; for how abstraction is done, see the heap abstraction section below). Perform Dispatch on the **type** of each object in pt(x): Dispatch(B, m) = A.m (B does not override it, so A.m is found along the parent class chain).

$$ \mathrm{targets}_{PTA}(cs) = \{A.m\} $$

One target. At real runtime x is exactly an object of B, and it happens to hit A.m—**this edge is both sound and precise**. Chain effect: C.m and D.m are unreachable; their method bodies, and all classes and fields they touch, need not be analyzed at all; the call graph, reachable methods, and workload of subsequent analyses all shrink together. Lecture 10 will run this comparison on a larger program for you.

Note the fairness of the comparison: CHA is not “wrong”; it simply does not use the data-flow information in `x = new B()`; the extra cost of pointer analysis is maintaining the points-to sets of all variables. This is the last cell in the “precision for cost” spectrum of Lecture 7.

By the way, let us answer a common question: Java does not have raw pointers like C, so where does “pointer analysis” come from? — Java references are pointers: local variables hold object references, fields hold object references, array slots hold object references, and pointer analysis analyzes the points-to relationships of these references. Two features of Java make this much easier than doing it on C: there is no pointer arithmetic (adding or subtracting from a reference will not slip onto another object), and there is no manual address-taking or freeing (object identity is stable throughout its lifetime). This is also one of the reasons why mainstream pointer analysis research has long used Java as its main battlefield.

## Four Dimensions of Influencing Factors

Pointer analysis is not an algorithm but a design space. Four (nearly) orthogonal dimensions determine the form of a specific pointer analysis, and each dimension is a trade-off between “precision ↔ cost.” After explaining this set of trade-offs clearly, the course gives its own default configuration.

### Flow-Sensitive vs Flow-Insensitive (flow sensitivity)

**In one sentence**: flow-sensitive analysis distinguishes program locations—each program point stores its own points-to set, propagating along the CFG and updating with statements, like RD and LV; flow-insensitive analysis stores only one points-to set for the entire program, equivalent to joining the effects of all statements.

Small example:

```java
x = new A();      // (1)
y = x;            // (2)
x = new B();      // (3)
```

- Flow-sensitive: after (1) $pt(x) = \{o_A\}$; after (2) $pt(y) = \{o_A\}$; after (3) $pt(x) = \{o_B\}$—(3) **overwrites** x's old points-to, making the difference between program points immediately clear.
- Flow-insensitive: the effects of the three statements are all merged together, only adding and never removing: $pt(x) = \{o_A, o_B\}$, $pt(y) = \{o_A\}$. (3) cannot evict the $o_A$ left by (1) from pt(x).

Trade-offs and course choice: flow-sensitive analysis is more precise (for languages like C that directly manipulate memory and where statement order determines everything, it is almost necessary), but the cost is **one set per program point**, with both space and time increasing severalfold. For an object-oriented language like Java, empirically the extra benefit of flow sensitivity is relatively limited—objects mostly reach each other through fields, and the local information at a program point that "x has just been repointed" is not that critical. Therefore, both the course and the traditional approach (Andersen inclusion-based analysis) choose **flow-insensitive** analysis, spending the budget on later dimensions. All subsequent analyses in this series are flow-insensitive: for questions like "after (3), does x still point to A?", the answer is always "maybe".

### Context-sensitive vs context-insensitive (context sensitivity)

**In one sentence**: whether multiple calls to the same method are computed separately. Insensitive means all calls share a single points-to set within the method—the course vividly calls this a "big pot".

Small example:

```java
static Number id(Number n) { return n; }

Number a = new One();
Number b = new Two();
Number x = id(a);
Number y = id(b);
```

- Context-insensitive: there is only one copy of pt(n) inside the id method. The actual arguments of the two calls are both poured into the same pot; on return, the points-to sets of x and y are both polluted into the union of the two kinds of objects, One and Two.
- Context-sensitive: the first call (context one) and the second call (context two) separately compute their own pt(n), and the returned results are clean and crisp: $pt(x) = \{\text{One}\}$, $pt(y) = \{\text{Two}\}$.

Trade-off and course choice: context sensitivity significantly improves precision for object-oriented programs (Lectures 11–12 contain a complete worked example), at the cost that the analysis state multiplies by the number of contexts. This lecture first implements the **insensitive** version; after the insensitive analysis in Lectures 9–10 is up and running, Lecture 11 upgrades it.

### Field-sensitive vs insensitive (field sensitivity)

**In one sentence**: whether to distinguish different fields of an object, as well as fields with the same name of different objects.

Small example:

```java
x.f = a;      // 存: 往 x 指向对象的 f 字段里放 a 指向的对象
y.f = b;      // 存: 往 y 指向对象的 f 字段里放 b 指向的对象
c = z.f;      // 读: 从 z 指向对象的 f 字段里取东西给 c
```

- Field-sensitive: $pt(o.f)$ is recorded separately by object and field. If x, y, and z point to different objects, the c read out will only get what was stored in the f fields of the objects that z points to; the destinations of a and b are clearly distinct.
- Field-insensitive: the whole program shares one big “f bucket”—reads and writes to the f field of any object are all poured into the same bucket. In the above example, c will pick up the objects of both a and b at the same time, which is purely cross-contamination.

Trade-off and course choice: Java programs rely heavily on field access (object-oriented data encapsulation), so **field sensitivity is almost a necessary precision**; in implementation, it merely refines the granularity of the “bucket” from class to class × field, and the overhead is controllable. The course chooses **field sensitivity**.

### Heap abstraction: allocation-site abstract objects (allocation-site abstraction)

**In one sentence**: How are heap objects represented in the analysis? The course adopts **allocation-site abstraction**: all concrete objects created at statement `i: x = new T()` are merged into one abstract object $o_i$ (the subscript is the number or location of the allocation site).

Small example:

```java
for (int k = 0; k < 100; k++) {
    s = new T();      // 这一行执行 100 次, 创建 100 个具体对象
}
```

During analysis: 100 concrete objects are merged into 1 abstract object $o_i$, $pt(s) = \{o_i\}$.

Trade-off: the number of abstract objects = the number of allocation sites (finite!), **this is one of the fundamental guarantees for the termination of pointer analysis**; the cost is that objects created in different iterations and on different paths are merged, and the points-to sets become coarser accordingly—for example, objects stored into a field in the first iteration of a loop cannot be distinguished from those in the hundredth iteration under the new context. Whether to further partition heap objects by "heap context" (the same allocation site is bucketed under different calling contexts) is left to Lecture 12; let's state one empirical conclusion up front: in Java programs, the precision benefit of heap context is often greater than that of the context of pointers themselves.

**Positioning of the course implementation** (for comparative recall): flow-insensitive + context-insensitive (starting from this lecture) + field-sensitive + allocation-site heap abstraction. This is a typical configuration of classic Andersen-style inclusion constraint analysis—the "low-budget, cost-conscious" tier; subsequent lectures upgrade tier by tier as needed (Lecture 11 adds pointer context, Lecture 12 adds heap context).

Put the four dimensions into one table:

| Dimension | Two options | Course choice | One-sentence reason |
|---|---|---|---|
| Flow sensitivity | One set per program point / one set for the whole program | Flow-insensitive | Limited empirical benefit on Java, high cost |
| Context | Separate by call / share one pot | Insensitive first, upgraded in Lecture 11 | First get the skeleton running, then discuss precision |
| Field | Bucket by object and field / one global bucket by field name | Field-sensitive | Java field accesses are dense; necessary precision |
| Heap | One object per allocation site / finer or coarser | Allocation-site abstraction | The number of objects is finite, ensuring termination |

## Input Statements and Abstract Domain

### Five Input Statements

Pointer analysis does not directly handle all Java syntax. Assume that the front end (Tai-e uses Jimple, see Lecture 2) has already translated the source code into a concise IR; the analysis only cares about five kinds of statements—all other expressions can be reduced to them:

| Statement | Name | One-sentence semantics |
|---|---|---|
| `x = new T()` | New | Allocate an object of type T and give it to x |
| `x = y` | Assign | Give the object pointed to by y to x (copy) |
| `x.f = y` | Store | Put the object pointed to by y into field f of the object pointed to by x |
| `y = x.f` | Load | Give the contents of field f of the object pointed to by x to y |
| `l: r = k.m(a)` | Call | Call (handled in the next lecture) |

Example of complex expression reduction (a common Jimple form):

```text
x = y.f + z.g   ==>  t1 = y.f;  t2 = z.g;  x = t1 + t2    // 两个 load
x = y.f.g       ==>  t1 = y.f;  x = t1.g                  // 两层 load 逐层拆
x = m(y.f)      ==>  t1 = y.f;  x = m(t1)                 // 实参先 load 出来
```

Rule: when encountering a complex expression, first split all load, store, and call subexpressions into temporary variables; directly discard the remaining arithmetic, comparison, and other pointer-irrelevant operations—they do not change any points-to set. This is why “five kinds of statements are enough”: **the effect of any statement on the points-to set can be decomposed into a combination of these five primitives**.

### Abstract Domain

- Pointers: local variables, formal parameters, this, temporary variables (such as `$r1` in Jimple) + object field accesses (of the form $o_i.f$, which are themselves pointers and are the main subject of the two rules store and load in the next lecture). The set of all pointers is denoted $V$ (including field pointers).
- Abstract objects: one $o_i$ per allocation site, the set of all is denoted $O$; $|O| = $ is the number of allocation sites, which is finite.
- Points-to relation: $pt: V \to \mathcal{P}(O)$; each $pt(p)$ is the set of abstract objects that its variable may point to.
- Analysis output = the pt sets of all pointers; the next lecture will collect the "flow dependencies" among them into a pointer flow graph (PFG).

What "pointers" cover in the Java context is easy to get wrong, so let us clarify: local variables and formal parameters are pointers; **object fields are pointers** (attached under objects); static fields are treated as "one global pointer per field"; array element access `arr[i]` is simplified in the course as "treat the whole array as one field" (ignore indices, preferring merging over missing).

## Basic Rules

The course's analysis rules are all written in the form "**this kind of statement ⇒ necessary facts about the points-to set**": each rule is an over-approximation of the concrete semantics of that kind of statement—it states only directional facts that necessarily hold (where objects flow from and to), discarding concrete details such as counts, timing, and order. This lecture first looks at the two rules New and Assign.

### New Rule

Statement `i: x = new T()`:

$$ o_i \in pt(x). $$

Reading: this statement makes x point to this newly allocated abstract object. In concrete semantics it creates a new object and assigns it to x; in the abstract world, **all** concrete objects at this allocation site (created a hundred times in a loop means a hundred objects) are represented by $o_i$ and counted together in pt(x). One sentence of soundness argument: during concrete execution x indeed points to some object created at this allocation site, and that object is represented by $o_i$, so $o_i \in pt(x)$ necessarily holds.

### Assign rule

Statement `x = y`:

$$ pt(y) \subseteq pt(x). $$

Reading: for every object that y points to, x may also point to it—the assignment **copies** y's points-to set to x. Note the direction: from right to left (source to target), don't get it backwards. Soundness argument (flow-insensitive perspective): at any moment when execution reaches this statement, if y points to some object o, then afterward x also points to o, so “x may point to o” holds; flow-insensitivity merges all moments, and the rule is written as an inclusion relation over the final set.

### Worked example: applying five statements step by step

```text
s1: b = new T();     // New:    o1 入 pt(b)
s2: c = new T();      // New:    o2 入 pt(c)
s3: a = b;            // Assign: pt(b) ⊆ pt(a)
s4: b = c;            // Assign: pt(c) ⊆ pt(b)
s5: d = a;            // Assign: pt(a) ⊆ pt(d)
```

How constraint solving operates: repeatedly scan statements and apply rules until no set grows any further—this is exactly the fixed-point iteration of flow-insensitive analysis (the lattice from Lecture 5: here the “lattice elements” are the individual pt sets, and “climbing the lattice” is sets growing by elements).

| Round | Processing | Change |
|---|---|---|
| 1 | s1, s2 | $pt(b) = \{o_1\}$, $pt(c) = \{o_2\}$ |
| 1 | s3, s4, s5 | $pt(a) = \{o_1\}$ (from pt(b)); $pt(b) = \{o_1, o_2\}$ (merged into pt(c)); $pt(d) = \{o_1\}$ (from pt(a)) |
| 2 | s3 revisited | pt(b) also gained $o_2$ in round 1; add it to pt(a): $pt(a) = \{o_1, o_2\}$ |
| 2 | s5 revisited | Similarly, $pt(d) = \{o_1, o_2\}$ |
| 3 | Full scan with no changes | Converged |

Finally:

$$ pt(b) = pt(a) = pt(d) = \{o_1, o_2\}, \qquad pt(c) = \{o_2\}. $$

Two phenomena worth pausing to ponder:

1. **The “propagation” of s5 is supplied in the second round**: when s5 is executed in round 1, it only sees pt(a) = {o1} at that time; after pt(a) grows, s5 must be revisited. This is why constraint solving must “iterate to a fixed point,” and it is also what the worklist solver in the next lecture will optimize—statements such as s3 and s5 actually establish edges “pt(b) flows to pt(a) flows to pt(d)”; values propagate along the edges, and the edges do not need to be rebuilt.
2. **A precision-loss case**: semantically, when s5 is executed, a points only to $o_1$ (s4 modifies b, which does not affect a), and d can truly point only to $o_1$. However, flow insensitivity folds “b later changes to point to $o_2$” into pt(b), which is then propagated along s3 to pt(a) and along s5 to pt(d). The extra $o_2$ is a typical cost of “over-reporting rather than under-reporting”—the same phenomenon as (3) in the flow-sensitive example in the first section of this lecture. When answering “whether d and c may alias” ($pt(d) \cap pt(c) = \{o_2\} \ne \emptyset$), the analysis will answer “possible,” while the true answer is negative—sound but imprecise.

(Think about it: if s4 is removed, pt(b) stays at $\{o_1\}$, pt(a) = pt(d) = $\{o_1\}$, and the loss disappears. The precision loss of flow insensitivity depends on the combination of statements, which is exactly why empirical studies need to measure precision on real programs.)

Practice another minimal example with only three statements to see the difference between “the rule converges after one application” and “it takes two applications”:

```text
t1: u = new T();   // New:    pt(u) = {o1}
t2: v = u;         // Assign: pt(u) ⊆ pt(v)
t3: w = v;         // Assign: pt(v) ⊆ pt(w)
```

First pass: t1 puts $o_1$ into pt(u); t2 copies it to pt(v); t3 copies it again to pt(w). One chain, converges in one pass:

$$ pt(u) = pt(v) = pt(w) = \{o_1\}. $$

Move t3 to the very front (change the order to t3, t1, t2) and think again: when t3 is scanned in the first pass, pt(v) is still the empty set, so nothing happens; t2 in the first pass makes pt(v) obtain $o_1$; only when t3 is rescanned in the second pass is $o_1$ added to pt(w). The conclusion is the same, but the number of rounds differs—**the application order of rules does not matter, as long as iteration continues until no change occurs**; this is another live demonstration of the conclusion from Lectures 5 and 6 (order affects the number of rounds, not the result).

### Rules = Abstract Semantics

Put the two rules side by side:

| Statement | Concrete semantics (each execution) | Abstract rule (effect on the final set) |
|---|---|---|
| `x = new T()` | x points to a new object | $o_i \in pt(x)$ |
| `x = y` | x from then on points to the object that y points to at that time | $pt(y) \subseteq pt(x)$ |

Abstract rules always “know less” than concrete semantics—they do not know the number of times, the moment, or the order, and retain only directions that necessarily hold. Therefore: the set of rules = an over-approximation of the program’s pointer semantics; iterating the rules to the end (least fixed point) = the most precise legal solution. This is completely isomorphic to the data-flow theory in Lecture 5, except that “functions on the lattice” are replaced by “propagation of inclusion constraints.” The next lecture completes the three rules store, load, and call, among which store and load are “conditionally triggered”: `x.f = y` must wait until a concrete object $o_i$ appears in pt(x), and only then can a new flow be derived for that object—this is exactly where pointer analysis is more “alive” than general data-flow analysis: **the graph itself grows during solving**.

## Connection to the Official Assignment

- Official assignment A5: implement full pointer analysis on Tai-e (flow-insensitive, field-sensitive), covering New and Assign from this lecture and Store, Load, and Call from the next lecture. The pipeline for the whole assignment is: scan statements to build constraints → solve to a fixed point → for each call site, use the object types in $pt(\text{receiver})$ to perform Dispatch and obtain call edges → call edges drive the set of reachable methods → new statements in newly reachable methods then grow new abstract objects and constraints, looping until stable. After finishing, put it alongside the CHA from A4 in Lecture 7 to compare call graph sizes, and you can intuitively see how much "object information" is worth.
- Course-site problem `andersen-basic`: given a set of statements containing only New and Assign (possibly with a few Store/Load as a preview, subject to the problem statement), output the points-to set of each variable—write the process of the worked example in this lecture as a program. Implementation points:
  1. Use a mapping from "variable → set" to store pt; sets only grow and never shrink;
  2. Repeatedly scan the statements until a whole round has no set changes (upper bound on the number of rounds: each round at least one set grows by one element, and the total number of elements is finite—again the lattice counting from Lecture 5);
  3. Do not reverse the direction of Assign: `x = y` is that the set of y flows to x; if reversed, the first example will expose it.
- The worked example in this lecture (s1–s5) is a miniature `andersen-basic` that can be simulated by hand; after finishing it, move on to the next lecture and plug in store/load.

## Summary and Self-Check

Key Points Review:

1. Pointer analysis computes the $pt(\text{pointer}) \subseteq$ abstract object set; may semantics: no misses, may be more. It also answers aliasing (points-to sets intersect non-empty), precise call graph (Dispatch on the type of each pointed-to object), and serves as the foundation for subsequent analyses.
2. The four dimensions are four trade-offs: flow-insensitive (Andersen tradition, empirically supported for Java, saves one set per program point); context-insensitive for now (upgraded in Lecture 11); field-sensitive (necessary precision for Java, controllable overhead); allocation-site heap abstraction (number of objects = number of allocation sites, ensuring finiteness). Remember the course configuration: flow-insensitive + context-insensitive + field-sensitive + allocation-site.
3. Input five kinds of statements: New, Assign, Store, Load, Call; complex expressions are reduced first, non-pointer operations are discarded directly—the five primitives can compose the effect of any statement on points-to sets.
4. Two basic rules: New gives $o_i \in pt(x)$, Assign gives $pt(y) \subseteq pt(x)$ (direction: right to left). Rules = abstract semantics; iterating to a fixed point gives the most precise sound solution.
5. Comparison with CHA: at the same call site, CHA collects 3 targets, while pointer analysis collects 1; the source of the gap is "the type of object actually pointed to by the receiver" versus "the entire subclass family of the declared type".

Self-check questions (you should be able to answer these after reviewing the lecture notes):

1. In the worked example, through which statements and in which propagation steps does the extra $o_2$ in pt(d) come in? Is it unsound? At what level is the conclusion "d and c may alias" wrong (is it a false positive or conservativeness)?
2. Allocation-site abstraction merges 100 objects in a loop into 1 abstract object: construct a scenario where this merging causes precision loss (Hint: in the loop, alternately store two types of objects into the same field), and explain why the merging still "does not miss".
3. What are the rules of `x = y` and `y = x` respectively? Starting from the runtime picture of "who points to whom after assignment", explain in one sentence why the direction cannot be remembered backwards.
4. Among the four dimensions, which dimension directly determines the size of the abstract object set? If that dimension is changed from "allocation-site abstraction" to "a new abstract object per allocation", what happens?

> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

Lecture 8 has already clarified the question that pointer analysis needs to answer (which heap objects a pointer may point to), the first two of the five input statement categories (`x = new T()` and `x = y`), and the corresponding New and Assign rules. This lecture completes the remaining pieces: first, it presents the Store and Load rules for handling field accesses, incorporating data flow on the “object graph” into the analysis; second, it uniformly abstracts the four rules into a single graph—the pointer flow graph (PFG)—turning “how points-to relations propagate” into a reachability problem on a graph; third, it presents a solver skeleton that embeds all four rules, explaining what is stored in the worklist, how differential propagation saves work, and at which stage of the algorithm each rule is triggered; finally, using a small program with seven statements, it runs the entire algorithm step by step from an empty worklist to a fixed point, computing the points-to set at each step.

This lecture still follows the analysis form set in Lecture 8: flow-insensitive, context-insensitive, field-sensitive, and allocation-site abstraction of objects. At the same time, this lecture temporarily assumes that the program has only one method; call statements `r = x.k(a, ...)` are left for Lecture 10; by then, “which statements participate in the analysis” will itself become a problem dynamically discovered during the analysis process.

### Review: Abstract Domain and Notation

First, let us list clearly the notation used throughout this lecture. Let $V$ be the set of all variables in the program, $F$ the set of all instance fields, and $O$ the set of all abstract objects (each allocation site $i$ corresponds to one abstract object $o_i$; all concrete objects allocated at the same site are merged into one). A pointer is not only a variable: an object's instance field is also a pointer, so

$$
Pointer = V \cup (O \times F)
$$

The points-to relation is a mapping from pointers to the power set of objects:

$$
pt : Pointer \rightarrow \mathcal{P}(O)
$$

Here $pt(p)$ denotes the points-to set of pointer $p$, and $\mathcal{P}(O)$ denotes the power set of $O$. For example, $pt(x) = \{o_1, o_3\}$, $pt(o_2.f) = \{o_5\}$. This notation comes from the official course slides, and the following four rules are all built on it.

## Store and Load Rules

### Store: Write the points-to set into an object's field

A field write statement has the form `x.f = y`, officially called Store. Its meaning is: for every object $o_i$ that $x$ may point to, record all objects that $y$ may currently point to into the field $f$ of $o_i$. Written as an inference rule (the premises are above the horizontal line, and the conclusion is below the horizontal line):

$$
\frac{o_i \in pt(x),\ o_j \in pt(y)}
{o_j \in pt(o_i.f)}
\qquad \text{Store: } x.f = y
$$

Note the essential difference between the shape of this rule and Assign: Assign (`x = y`) needs only one premise $o_i \in pt(y)$ to derive $o_i \in pt(x)$; whereas in the premises of Store there appears $o_i \in pt(x)$—which itself is also inferred. In other words, 'whom the Store rule applies to' depends on what the analysis has currently computed: only when some object $o_i$ has already entered $pt(x)$ will this statement produce a new inclusion relation for the field pointer $o_i.f$. In one sentence: **Store pours the contents of pt(y) into 'the f field of every object that x points to'**.

Example: if $pt(x) = \{o_1, o_2\}$, $pt(y) = \{o_3\}$, then after executing `x.f = y`, it must be guaranteed that $pt(o_1.f) \supseteq \{o_3\}$ and $pt(o_2.f) \supseteq \{o_3\}$.

### Load: Read out the field's points-to set

A field-read statement has the form `y = x.f`, officially called Load, and its direction is opposite to Store: for each object $o_i$ pointed to by $x$, read out the object recorded in $o_i.f$ and pass it to $y$:

$$
\frac{o_i \in pt(x),\ o_j \in pt(o_i.f)}
{o_j \in pt(y)}
\qquad \text{Load: } y = x.f
$$

Example: if $pt(x) = \{o_1, o_2\}$, $pt(o_1.f) = \{o_3\}$, $pt(o_2.f) = \{o_4\}$, then after executing `y = x.f`, $pt(y) \supseteq \{o_3, o_4\}$. Precisely because of this rule, an object's field is like a “transfer station”: writes (Store) put objects into it, and reads (Load) take them out again; in this way, points-to relations continue to flow through the heap.

### Rules Are Feedback-Driven: Four Rules in One Table

Write out the four rules side by side (consistent with the rule table in the official slides):

| Kind | Statement | Rule |
|---|---|---|
| New | $i\colon\ x = new\ T()$ | $o_i \in pt(x)$ |
| Assign | $x = y$ | $o_i \in pt(y) \Rightarrow o_i \in pt(x)$ |
| Store | $x.f = y$ | $o_i \in pt(x) \wedge o_j \in pt(y) \Rightarrow o_j \in pt(o_i.f)$ |
| Load | $y = x.f$ | $o_i \in pt(x) \wedge o_j \in pt(o_i.f) \Rightarrow o_j \in pt(y)$ |

When reading them, distinguish two types of rules: New is unconditional—as soon as an allocation statement is executed, $o_i$ necessarily goes into $pt(x)$, without depending on any premise; the premise of Assign involves only the points-to sets of other variables, and the statement itself is statically visible; whereas the premises of both Store and Load contain $pt(x)$. This means these two rules are not something that is “done after one pass”: whenever an object $o_i$ **newly appears** in $pt(x)$, all Store/Load statements whose base is $x$ must be **triggered again** for this new object, establishing a new propagation relation for $o_i.f$; and this new propagation may in turn cause other pointers to acquire new points-to targets, further triggering other rules. The rules feed each other and advance layer by layer; this is exactly why the solver must be a “feedback loop” rather than a “single linear scan.”

Use a three-step mini timeline to make the “trigger timing” clear. Suppose the program contains:

```text
h = new H();      // 分配点 i，对象 oi
g.f = h;          // Store，基址 g
g = new G();      // 分配点 k，对象 ok
```

- Step 1, the New rule fires: $pt(h) = \{o_i\}$. At this point, to fire Store `g.f = h`, the premise $o_k \in pt(g)$ is required, but $pt(g)$ is still empty, so the rule is suspended and waits.
- Step 2, the New rule fires again: $pt(g)$ grows $\{o_k\}$. The suspended Store is immediately re-evaluated—establishing the relation $pt(h) \subseteq pt(o_k.f)$ for $o_k$, yielding $pt(o_k.f) = \{o_i\}$.
- Step 3, suppose there is another `p = new P(); g = p;` later, and $pt(g)$ grows $\{o_p\}$ again; the same Store statement must fire a **third time**, adding the same containment relation for $o_p.f$.

The same statement is triggered multiple times, each time serving a different new object; this is exactly what “the rule depends on the current contents of pt(x)” means. From another perspective: if the rule table is regarded as a constraint system, Store/Load each produce a set of constraints for every “object × statement” combination, and the total number of such constraints cannot be counted at all before analysis begins—it grows as the points-to set grows. The solver must discover constraints while solving them; this is the biggest engineering difference from the data-flow analyses in Lectures 3–6, where “constraints are fixed and only iterative evaluation is performed.”

## Pointer Flow Graph (PFG)

Behind the four rules is actually a unified graph structure. Official definition: the pointer flow graph is a directed graph of the program that expresses how objects flow among the pointers in the program (how objects flow among the pointers). The solving process of pointer analysis is essentially to first build this graph and then propagate points-to sets along the graph; moreover, these two things depend on each other and must be performed alternately.

### Nodes and Edges

- **Nodes**: $Pointer = V \cup (O \times F)$, i.e., all variables $x$ and all “object fields” $o_i.f$, exactly consistent with the abstract domain in the previous section.
- **Edges**: $Pointer \times Pointer$. An edge $x \to y$ means: the objects pointed to by $x$ may flow to (and thus also be pointed to by) $y$. Formally, the edge $x \to y$ encodes the containment relation $pt(x) \subseteq pt(y)$.

Thus, “propagating points-to sets along the PFG” means repeatedly merging the points-to set of a source node into the target node along edges until no further change occurs—computing the transitive closure on the PFG (transitive closure).

### Edge direction: counterintuitive relative to assignment direction

For an assignment statement `x = y` (Assign), the Assign rule requires $pt(y) \subseteq pt(x)$: objects flow from $y$ to $x$. So the edge in the PFG is

$$
y \to x \qquad (\text{statement } x = y)
$$

Note the direction: **edges point from the rvalue to the lvalue**, exactly opposite to the direction of the assignment sign, and consistent with the direction of "object flow." On first encounter, it is easy to draw the direction backwards; the way to judge is simple—ask yourself "from which side to which side do objects flow," not "who assigns to whom." The official slide's rule table summarizes it as a "statement → PFG edge" lookup table:

| Type | Statement | Rule | PFG edge |
|---|---|---|---|
| New | $i\colon\ x = new\ T()$ | $o_i \in pt(x)$ | None |
| Assign | $x = y$ | $pt(y) \subseteq pt(x)$ | $y \to x$ |
| Store | $x.f = y$ | $pt(y) \subseteq pt(o_i.f)$ ($o_i \in pt(x)$) | $y \to o_i.f$ |
| Load | $y = x.f$ | $pt(o_i.f) \subseteq pt(y)$ ($o_i \in pt(x)$) | $o_i.f \to y$ |

New statements do not produce edges (they only put objects into $pt(x)$); Assign directly connects two variables with an edge; the edges of Store and Load both land on the "object field" node $o_i.f$, and **only after $o_i$ actually appears in $pt(x)$ can the other end be determined as which $o_i.f$**—this is the dynamic edge addition discussed in the next subsection.

### Complete example: building a PFG from a program

Following the example program from the official slides (assuming $pt(c)$ and $pt(d)$ have not yet been computed; first build only the static part from the statements):

```text
a = b;       (1)
c.f = a;     (2)
d = c;       (3)
c.f = d;     (4)
e = d.f;     (5)
```

Build edges statement by statement:

1. Statement (1) `a = b` is Assign: add edge $b \to a$.
2. Statement (2) `c.f = a` is Store, and the base address is $c$: for each $o_i \in pt(c)$, add edge $a \to o_i.f$. At this moment $pt(c)$ is still empty, so temporarily **no edge can be added**—we must wait until the analysis discovers that $c$ points to some object and then supplement it.
3. Statement (3) `d = c` is Assign: add edge $c \to d$.
4. Statement (4) `c.f = d` is Store: for each $o_i \in pt(c)$, add edge $d \to o_i.f$, likewise deferred for now.
5. Statement (5) `e = d.f` is Load, and the base address is $d$: for each $o_i \in pt(d)$, add edge $o_i.f \to e$, also deferred for now.

Add another paragraph: suppose there is also a preceding $j\colon\ b = new\ T()$, then $pt(b) = \{o_j\}$. After the analysis computes $pt(c) = pt(d) = \{o_i\}$, the three deferred edges are completed as $a \to o_i.f$, $d \to o_i.f$, $o_i.f \to e$. The final PFG adjacency list is as follows:

```text
b -> a
c -> d
a -> o_i.f
d -> o_i.f
o_i.f -> e
```

Compute the transitive closure starting from $b$ on the graph: $b \to a \to o_i.f \to e$, which shows that $e$ is reachable from $b$, so the object in $pt(b)$ will eventually also flow into $pt(e)$. Compute the points-to set of each pointer one by one: $pt(b) = pt(a) = \{o_j\}$, $pt(o_i.f) = \{o_j\}$, $pt(e) = \{o_j\}$—a single graph reachability pass derives the entire chain's points-to relations.

### Dynamic Edge Addition: Graph Construction and Propagation Are Mutually Dependent

This example exposes the most critical structural fact in pointer analysis implementation: **the PFG cannot be built statically**. The edges for Assign are known from the start, but one end of a Store/Load edge is $o_i.f$, and “which objects $x$ will point to” is exactly the answer the analysis needs to compute. Thus, “building the PFG” and “propagating points-to sets along the PFG” depend on each other and must alternate: propagation produces new objects → triggers Store/Load rules → adds new edges → the new edges in turn direct points-to sets to new pointers. The official material depicts this as a mutually dependent double-arrow diagram, which is exactly the starting point for the solver skeleton in the next section.

## Solver Skeleton

### Why the worklist from data-flow analysis is not enough

The worklist solver from Lecture 6 is “the node set is fixed and the edge set is fixed; whoever’s input changes is re-enqueued.” Pointer analysis does not work this way: during solving, **new work objects are derived**. There are two specific sources:

1. **New points-to**: new objects grow in a pointer’s points-to set (objects seeded by New statements, objects propagated along edges, receiver objects passed in during future calls).
2. **New edges**: after new object $o_i$ enters $pt(x)$, Store/Load statements with $x$ as the base address derive new PFG edges for $o_i.f$.

Therefore, what the worklist contains cannot be “nodes to be recomputed” but should be “new information to be processed”: a pair $\langle n, pts \rangle$, read as “there is a batch of new objects $pts$ to be merged into the points-to set of pointer $n$.” The official notation is:

$$
WL \subseteq Pointer \times \mathcal{P}(O)
$$

### Main Algorithm

Below is the complete algorithm with all four rules New/Assign/Store/Load embedded (single-method version; the pseudocode is faithfully transcribed from the official slides; `S` is the set of statements in the program):

```text
Solve(S)
  WL = [ ], PFG = { }
  foreach i: x = new T() ∈ S do        // New 规则：撒下种子
    add <x, {oi}> to WL
  foreach x = y ∈ S do                  // Assign 规则：静态可建的边
    AddEdge(y, x)

  while WL is not empty do
    remove <n, pts> from WL
    Δ = pts – pt(n)                    // 差分：只留真正的新对象
    Propagate(n, Δ)
    if n represents a variable x then
      foreach oi ∈ Δ do                // 只对“新到的对象”触发
        foreach x.f = y ∈ S do         // Store 规则：动态加边
          AddEdge(y, oi.f)
        foreach y = x.f ∈ S do         // Load 规则：动态加边
          AddEdge(oi.f, y)

AddEdge(s, t)
  if s → t ∉ PFG then
    add s → t to PFG
    if pt(s) is not empty then         // 新边要补发老信息
      add <t, pt(s)> to WL

Propagate(n, pts)
  if pts is not empty then
    pt(n) ∪= pts                       // 并入新对象
    foreach n → s ∈ PFG do             // 沿出边把变化传下去
      add <s, pts> to WL
```

The three procedures each perform their own duties: the initialization section of `Solve` triggers New (seeds enter WL) and Assign (edges enter PFG); each time the main loop takes a batch of new objects from WL, it first performs differencing, then propagates, and then **only for each new object in the difference Δ** checks the Store/Load statements based at that variable and adds edges; `AddEdge` and `Propagate` are two low-level operations.

### AddEdge: New edges must resend old points-to

`AddEdge(s, t)` has an inconspicuous but essential detail: when the new edge $s \to t$ is established, if $pt(s)$ is already non-empty, the entire $pt(s)$ must immediately be inserted into WL as $\langle t, pt(s) \rangle$. Otherwise “information loss” will occur: objects that $s$ has long held will never flow to $t$ because the edge reaching $t$ appears too late. The reverse direction is not a concern: old objects in $pt(t)$ do not need to be sent back to $s$, because the edge $s \to t$ only encodes the obligation in the single direction of $pt(s) \subseteq pt(t)$.

### Propagate and differential propagation

`Propagate(n, pts)` is responsible for merging new objects into $pt(n)$, and then forwarding **this batch of new objects** (not the full points-to set) to successors along all outgoing edges of $n$. Before calling it, the main loop first performs a subtraction:

$$
\Delta = pts - pt(n)
$$

This step is differential propagation. The motivation is simple: objects **already present** in $pt(n)$ have long been propagated once along the outgoing edges, so propagating them again is pure waste; only genuinely new objects need to be sent onward. The official slides give a numerical example: suppose there are two edges $a \to c$ and $b \to c$ in the PFG, $pt(a) = \{o_1, o_2, o_3\}$ has already been propagated, $pt(b) = \{o_1, o_3, o_5\}$ now reaches $c$ along $b \to c$, and $pt(c) = \{o_1, o_2, o_3\}$. Direct propagation would send the three objects again, among which $o_1$ and $o_3$ are redundant; differential propagation computes only $\Delta = \{o_5\}$ and sends only $o_5$ to $c$. In practice $\Delta$ is usually much smaller than the full set, and this optimization is crucial to performance.

Differencing has a second meaning: the main loop triggers the Store/Load rules for **each new object in Δ**. Without differencing, the same object $o_i$ would repeatedly add the same batch of edges every time it 'passes by' (the 'if the edge already exists, do nothing' in `AddEdge` can block duplicate edge additions, but cannot block futile traversals); with Δ, each object $o_i$ triggers only once for each Store/Load statement whose base address is $x$. Lecture 10 will show that Δ is equally critical to the call rules.

### At which stage of the algorithm is each rule triggered

| Rule | Trigger location | Trigger timing |
|---|---|---|
| New | `Solve` initialization (`AddReachable` for multiple methods) | When a method is processed for the first time, scan all its New statements |
| Assign | `Solve` initialization (`AddReachable` for multiple methods) | When a method is processed for the first time, scan all its assignment statements |
| Store | Inner loop of the main loop | For each new object $o_i$ belonging to $pt(x)$ that appears in Δ, add edge $y \to o_i.f$ |
| Load | Inner loop of the main loop | For each new object $o_i$ belonging to $pt(x)$ that appears in Δ, add edge $o_i.f \to y$ |

In the single-method version, the initialization of New/Assign is 'one-time'. After calls are added in Lecture 10, 'which New/Assign statements participate in the analysis' becomes a dynamic problem—a method is reachable only after a call edge is discovered, so this initialization logic will be upgraded to an independent `AddReachable(m)` procedure, invoked at the entry and whenever each new call edge is discovered. The skeleton remains unchanged; only the timing of initialization calls becomes dynamic. This is the only structural difference between the skeleton in this lecture and the complete algorithm in the next lecture.

There is another natural question: does the processing order of the pairs in WL affect the result? No. The four rules together form a monotone inclusion constraint system, and the algorithm computes its least fixed point (the same argument as the fixed-point theorem for data flow in Lecture 5); the processing order only affects how quickly the fixed point is reached, not the fixed point itself.

## Complete worked example: seven statements running to a fixed point

Below, we run the classic example from the official slides completely. The program (single method, statements numbered):

```text
b = new C();   (1)
a = b;         (2)
c = new C();   (3)
c.f = a;       (4)
d = c;         (5)
c.f = d;       (6)
e = d.f;       (7)
```

Allocation sites are numbered following statement numbers: the object of statement (1) is denoted $o_1$, and the object of statement (3) is denoted $o_3$. All points-to sets are initially empty.

**Initialization**: New statements (1) and (3) enqueue two seeds; Assign statements (2) and (5) create two edges. At this point

- $WL = [\ \langle b, \{o_1\} \rangle,\ \langle c, \{o_3\} \rangle\ ]$
- $PFG = \{\, b \to a,\ c \to d \,\}$

The main loop is executed step by step below (by convention, take from the head of WL; after `→`, list the edges newly added in that step):

| Step | Process | Δ | Points-to set change | Newly enqueued / newly added edge | Triggered rule |
|---|---|---|---|---|---|
| 1 | $\langle b, \{o_1\} \rangle$ | $\{o_1\}$ | $pt(b) = \{o_1\}$ | enqueue $\langle a, \{o_1\} \rangle$ (along $b \to a$) | Propagate |
| 2 | $\langle c, \{o_3\} \rangle$ | $\{o_3\}$ | $pt(c) = \{o_3\}$ | enqueue $\langle d, \{o_3\} \rangle$ (along $c \to d$); add edges $a \to o_3.f$, $d \to o_3.f$ | Propagate + Store (4)(6) |
| 3 | $\langle a, \{o_1\} \rangle$ | $\{o_1\}$ | $pt(a) = \{o_1\}$ | enqueue $\langle o_3.f, \{o_1\} \rangle$ (along $a \to o_3.f$) | Propagate |
| 4 | $\langle d, \{o_3\} \rangle$ | $\{o_3\}$ | $pt(d) = \{o_3\}$ | enqueue $\langle o_3.f, \{o_3\} \rangle$ (along $d \to o_3.f$); add edge $o_3.f \to e$ | Propagate + Load (7) |
| 5 | $\langle o_3.f, \{o_1\} \rangle$ | $\{o_1\}$ | $pt(o_3.f) = \{o_1\}$ | enqueue $\langle e, \{o_1\} \rangle$ (along $o_3.f \to e$) | Propagate |
| 6 | $\langle o_3.f, \{o_3\} \rangle$ | $\{o_3\}$ | $pt(o_3.f) = \{o_1, o_3\}$ | enqueue $\langle e, \{o_3\} \rangle$ | Propagate |
| 7 | $\langle e, \{o_1\} \rangle$ | $\{o_1\}$ | $pt(e) = \{o_1\}$ | none | Propagate |
| 8 | $\langle e, \{o_3\} \rangle$ | $\{o_3\}$ | $pt(e) = \{o_1, o_3\}$ | none, WL empty, terminate | Propagate |

A few details worth pondering one by one:

- **Step 2 is the first manifestation of 'with feedback'**: as soon as $o_3$ enters $pt(c)$, the two Store statements (4) and (6) with $c$ as base address are immediately triggered, each creating an edge for the **new object** $o_3$. Note that at this moment $pt(a)$ and $pt(d)$ are still empty, so `AddEdge` only adds edges and does not enqueue—this batch of edges takes effect only after objects flow over in steps 3 and 4.
- **What is triggered in step 4 is Load**: after $o_3$ enters $pt(d)$, statement (7) uses $d$ as base address, so edge $o_3.f \to e$ is added.
- **Steps 5 and 6 reflect the differential**: node $o_3.f$ receives two batches of objects successively; the Δ of the second time contains only $o_3$ ($o_1$ is already in the points-to set and is no longer re-sent).
- **$o_3.f$ is a field node, not a variable**: in the main loop, 'if it is a variable, check Store/Load' does not apply to it, so steps 5 and 6 only perform propagation.

**Final result** (all listed):

| Pointer | Points-to set |
|---|---|---|
| $b$ | $\{o_1\}$ |
| $a$ | $\{o_1\}$ |
| $c$ | $\{o_3\}$ |
| $d$ | $\{o_3\}$ |
| $o_3.f$ | $\{o_1, o_3\}$ |
| $e$ | $\{o_1, o_3\}$ |

The final PFG has five edges in total:

```text
b -> a
c -> d
a -> o_3.f
d -> o_3.f
o_3.f -> e
```

Finally, consider a semantic-level observation to help understand the cost of "flow-insensitivity." In the program's actual execution order, statement (4) writes $o_1$ into $o_3.f$, and statement (6) then writes $o_3$ into $o_3.f$ (overwriting $o_1$); subsequently, statement (7) can only read $o_3$. That is, at runtime $e$ can only point to $\{o_3\}$. However, the answer given by this analysis is $\{o_1, o_3\}$: because of flow-insensitivity, the two Stores are merged, and the order information of "write first, read later" is lost. This is not a bug—it is precisely a sound over-approximation (actual behavior $\subseteq$ analysis result), a direct manifestation of the design orientation of "rather over-report than miss"; to distinguish these two writes, flow-sensitive pointer analysis would be required, and the overhead would be much higher.

## Summary and Self-Check

Key points of this lecture:

1. The Store and Load rules bring reads and writes of heap fields into the constraint system: Store (`x.f = y`) requires $pt(y) \subseteq pt(o_i.f)$ for each $o_i \in pt(x)$, while Load (`y = x.f`) goes in the opposite direction. The triggering of both rules depends on the current contents of $pt(x)$, which is the root of "feedback" in pointer analysis.
2. The nodes of the PFG are variables and object fields ($Pointer = V \cup (O \times F)$), and edges $x \to y$ encode $pt(x) \subseteq pt(y)$; the edge for assignment `x = y` is $y \to x$, whose direction is the same as the object-flow direction and opposite to the assignment sign. Store/Load edges must be dynamically added only after an object appears in the points-to set of the base address, so "graph construction" and "propagation" depend on each other and proceed alternately.
3. The solver's WL contains pairs $\langle n, pts \rangle$ (new points-to to be merged in); the main loop first computes the difference $\Delta = pts - pt(n)$ and then propagates, and triggers Store/Load edge addition only for new objects in Δ; when `AddEdge` builds a new edge, it must resend the source's existing points-to set.
4. Processing order does not affect the result: all rules form a monotone inclusion constraint system, and the algorithm converges to the least fixed point; order only affects speed.
5. In the worked example it is $pt(e) = \{o_1, o_3\}$, whereas at runtime it can only be $\{o_3\}$; this is the precision loss caused by flow insensitivity, and it is still a sound approximation.

Self-check questions:

1. For statement `x.f = y`, if $pt(x) = \{o_1, o_2\}$ and $pt(y) = \{o_3\}$, write out all inclusion relations that this statement requires to hold. If later analysis finds $o_4 \in pt(x)$ again, what should the rule do for $o_4$?
2. Why must $pt(s)$ be additionally propagated in `AddEdge(s, t)`? Give a small two-statement example where “not propagating it would miss points-to”.
3. In step 6 of the worked example, why is the Δ of $\langle o_3.f, \{o_3\} \rangle$ $\{o_3\}$ rather than $\{o_1, o_3\}$? If $\langle e, \{o_3\} \rangle$ is processed before $\langle o_3.f, \{o_1\} \rangle$ in WL, will the final result be different?
4. In the worked example, ultimately $pt(e) = \{o_1, o_3\}$, while at runtime the value read by `e = d.f` can only be $o_3$. Which two design decisions combine to cause this difference? Are they respectively trade-offs at the soundness level or the precision level?

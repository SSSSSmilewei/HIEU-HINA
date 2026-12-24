> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

The Box example at the end of Lecture 10 has already laid the root cause on the table: context-insensitive analysis collapses the `this`, parameters, and local variables of the same method under different calling contexts into a single copy, and the data flows of different calls contaminate each other in one “big pot.” This lecture formally introduces context-sensitive pointer analysis: attach an identity label—a context—to “one execution of a method,” and process the method together with its variables and heap objects separately by context. In whichever calling context data flows, it flows only within the copy for that context.

This lecture does four things in order: First, using the two classic official programs, it turns the cost of context insensitivity into concrete numbers (how many false positives, what constant propagation degrades into); second, it defines the concept of context—the oldest and most famous scheme is call-site sensitivity (the k-CFA family), where the context is a string of call sites, an abstraction of the dynamic call stack—and explains the cloning-based implementation and the context notations $c\colon m$, $c\colon x$, $c\colon o_i$; third, it “contextualizes” all five rules from Lectures 9–10 and compares them one by one with the insensitive versions—the changes are surprisingly small, with only one core `Select` function; fourth, it runs the motivating program completely through the algorithm under 1-call-site sensitivity, verifying that the points-to sets are indeed separated and that the call targets indeed drop from 2 to 1.

## Motivation: How Much Does Insensitivity Cost?

### Official Example 1: Return Values Cross-Contaminate

This is the program that opens the official slides; it is worth reading line by line:

```java
void main() {
    Number n1 = new One();   // 分配点：对象 o1
    Number n2 = new Two();   // 分配点：对象 o2
    Number x = id(n1);       // 调用点 1
    Number y = id(n2);       // 调用点 2
    int i = x.get();         // 调用点 3
}
Number id(Number n) { return n; }

interface Number { int get(); }
class One implements Number { public int get() { return 1; } }
class Two implements Number { public int get() { return 2; } }
```

(Explanation: `One` and `Two` are two classes that implement the `Number` interface, `One.get()` returns the constant 1, and `Two.get()` returns the constant 2.) Method `id` has only one statement, `return n`, and its runtime behavior is completely unambiguous: `x` must be an object of `One`, `y` must be an object of `Two`, `x.get()` must be `One.get()`, and `i` must be 1. Context-insensitive pointer analysis, however, does not compute this: there is only one copy of `id`, the parameter `n` has only one node, and the actual arguments of both call sites are poured into it—$pt(n) = \{o_1, o_2\}$; the return value is poured as-is into `x` and `y`, so $pt(x) = pt(y) = \{o_1, o_2\}$. On the PFG, the three nodes are connected into a single component:

```text
n1 ─┐
    ├─> n ─┬─> x
n2 ─┘      └─> y
```

The consequences amplify step by step: the receiver set $\{o_1, o_2\}$ of `x.get()` dispatches **two** targets (`One.get` and `Two.get`); if constant propagation (the three-valued abstraction from Lecture 5) is performed on this call graph, `One.get` returns 1 and `Two.get` returns 2, merging at `x.get()`, then `i` can only be NAC (not a constant); if a “possibly failing cast” check is performed, the spurious points-to on `x` constitutes 1 false positive. The verdict given by the official slides: **2 call targets, 1 false positive, `i` = NAC**.

It is worth emphasizing that this false positive is **not** the fault of Lecture 9: field sensitivity has already separated each field of each object, and flow insensitivity is not the main culprit either—the respective points-to sets of `n1` and `n2` are correct from beginning to end. What is wrong is `id`: it is shared by two call sites, while the analysis gives it only one copy of the variables. In other words, this is a structural imprecision caused by “one data structure for a method having to describe two executions at the same time”; none of the knobs from the previous lectures (field sensitivity, heap refinement, iteration order) can save it, and a new dimension must be introduced—bringing the information of “which call” into the analysis.

Context sensitivity (even the coarsest 1-call-site) cures all of it: the two calls to `id` at call site 1 and call site 2 each get their own copy, `n` splits into $[1]\colon n$ and $[2]\colon n$, each receiving its own actual arguments and returning its own return value:

| Pointer | Context-insensitive | Context-sensitive (1 call site) |
|---|---|---|
| Formal parameter `n` of `id` | $pt(n) = \{o_1, o_2\}$ | $pt([1]\colon n) = \{o_1\}$, $pt([2]\colon n) = \{o_2\}$ |
| `x` | $\{o_1, o_2\}$ | $\{o_1\}$ |
| `y` | $\{o_1, o_2\}$ | $\{o_2\}$ |
| Call targets of `x.get()` | 2 (`One.get`, `Two.get`) | 1 (`One.get`) |
| Constant propagation gives `i` | NAC | 1 |
| False positives | 1 | 0 |

### Official Example 2: The Same Allocation Site Is “Cross-Talked” by Two Calls

Return-value cross-contamination can be fixed by “separating method variables”; the following variant exposes one more layer—**heap objects** also need context. Program skeleton (`getNumber` is a static factory, and each call allocates a new `Number`):

```java
class Factory {
    static Number getNumber() {
        return new Number();      // 分配点 7：抽象对象 o7
    }
    static void main() {
        Number n1 = getNumber();  // 调用点 3
        Number n2 = getNumber();  // 调用点 4
        n1.f = x;                 // Store：x 的指向集 {ox}
        y = n2.f;                 // Load
    }
}
```

At runtime, two calls to `getNumber` yield **two different** `Number` objects: `ox` is stuffed into a field of ⟦

Why can the context-sensitive version (1 call site) separate them? The key lies in the New rule in this lecture: **an object inherits the context of the method context in which it is allocated**. `getNumber` is executed once in each of the contexts of call site 3 and call site 4, so allocation site 7 produces two objects with context: $[3]\colon o_7$ and $[4]\colon o_7$. Thus $pt(n_1) = \{[3]\colon o_7\}$, $pt(n_2) = \{[4]\colon o_7\}$; Store writes into $pt([3]\colon o_7.f)$, while Load reads $pt([4]\colon o_7.f) = \emptyset$, $pt(y) = \emptyset$, and the taint disappears. This clue that "objects also carry context" is planted first in this lecture (it naturally holds in the New rule), and Lecture 12 will use an entire section to argue why it is the main contributor to precision for Java programs.

## The Concept of Context

### What Is Context: Abstraction of the Call Stack

In dynamic execution, the context in which a method is invoked is the complete call stack. Static analysis cannot precisely simulate every stack, but it can abstract it. The oldest and most well-known scheme is **call-site sensitivity** (also called call-string sensitivity or k-CFA): a method's context is a sequence of call sites—the call that enters the method, the call site one level up, one more level up... i.e., an abstraction of the dynamic call stack. When entering the callee method, append the current call site to the caller's context:

$$
c^{t} = Select(c, l, c'\colon o_i) = [l', \ldots, l'', l] \qquad \text{where } c = [l', \ldots, l'']
$$

Reading: the caller context is $c$, the call occurs at call site $l$, and the callee method's context $c^t$ is $c$ with $l$ appended. For example: line 3 in `main` calls `foo`, and line 9 in `foo` calls `bar`; then the context of `foo` is $[3]$, and the context of `bar` is $[3, 9]$. $Select$ is the only new function in this lecture: its three parameters are **caller context, call site, and receiver object (together with its heap context)**, and it outputs the callee method's context—as will be seen in Lecture 12, changing the definition of `Select` yields a whole family of context variants, while not a single line of the algorithm skeleton needs to be changed.

### Why truncation is necessary: k-limiting

Call-site strings can be infinitely long. The official recursive mini-example: `main` calls `foo` at line 3, `foo` calls `bar` at line 9, and `bar` **calls itself** at line 15. With each recursion level, the context grows by one segment: $[3, 9]$, $[3, 9, 15]$, $[3, 9, 15, 15]$, $[3, 9, 15, 15, 15]$, ... with no upper bound, there are infinitely many contexts, and the analysis does not terminate. The solution is to set an upper bound $k$ on context length: keep only the **most recent $k$ call sites** in the call chain, truncating anything longer (denoted $c^t[:k]$). In practice, $k$ is a very small number (usually no more than 3); common choices:

- 1-call-site sensitivity (1-call-site / 1-CFA): $Select(\_, l, \_) = [l]$, recording only the immediate call site;
- 2-call-site sensitivity (2-CFA): $Select(c, l, \_) = [l', l]$, where $c = [l', \_]$, recording two levels;
- Context insensitivity: $Select(\_, \_, \_) = []$—the empty context, which is exactly the algorithm from Lectures 9–10; it is merely a special case of this framework.

Truncation buys two guarantees: the total number of contexts is finite (the contexts of each method are at most a bounded subset of the combinations of call sites), so the analysis necessarily terminates; the cost is that call histories beyond $k$ levels are merged together. The larger $k$ is, the more precise and more expensive it is; the trade-off of $k$ is the topic of Lecture 12.

### Contextualization: Methods, Variables, Objects

The standard way to implement contexts is **cloning-based**: methods are cloned by context, one copy per context; variables inherit the context of the method in which they reside. Thus all the main actors are prefixed:

- Contextualized method $c\colon m$: the clone of method `m` under context `c`;
- Contextualized pointer $c\colon x$: the node of variable `x` in the clone under `c:m`; the node set of the PFG accordingly becomes

$$
CSPointer = (C \times V) \cup (C \times O \times F)
$$

where $C$ is the set of all contexts;

- Contextualized objects $c\colon o_i$: the New rule attaches the allocation-site context to objects, which is exactly where $[3]\colon o_7$ and $[4]\colon o_7$ come from in worked example 2.

All mechanisms from Lecture 9—WL, diff, `AddEdge` re-issue, `Propagate` propagation along edges—remain unchanged; only nodes and objects are written in prefixed notation.

Consider the scale intuition for 'cloning': a utility method called from 3 call sites has 3 clones under 1-call-site sensitivity; under 2-call-site sensitivity, the number of clones depends on 'who calls it on which call chains', and in the worst case can be quadratic in the number of call-site combinations. In real programs, common small methods that are called everywhere (such as utility functions, `equals`, and `toString`) are exactly the high-risk area for clone explosion, which is why truncating $k$ and 'which methods are worth giving context to' (Lecture 12) become core engineering trade-offs. Conversely, for a method that is never called, or is called from only one call site, the number of clones will not grow—the cost of context sensitivity is paid 'according to call diversity'.

## The Five Rules of Context Sensitivity

### Written Out One by One

The official version after all five rules are 'contextualized' (the rules take effect in context $c$):

| Type | Statement | Rule (in context $c$) | PFG edge |
|---|---|---|---|
| New | $i\colon x = new\ T()$ | $c\colon o_i \in pt(c\colon x)$ | None |
| Assign | $x = y$ | $c'\colon o_i \in pt(c\colon y) \Rightarrow c'\colon o_i \in pt(c\colon x)$ | $c\colon y \to c\colon x$ |
| Store | $x.f = y$ | $c'\colon o_i \in pt(c\colon x)$, $c''\colon o_j \in pt(c\colon y) \Rightarrow c''\colon o_j \in pt(c'\colon o_i.f)$ | $c\colon y \to c'\colon o_i.f$ |
| Load | $y = x.f$ | $c'\colon o_i \in pt(c\colon x)$, $c''\colon o_j \in pt(c'\colon o_i.f) \Rightarrow c''\colon o_j \in pt(c\colon y)$ | $c'\colon o_i.f \to c\colon y$ |
| Call | $l\colon r = x.k(a_1,\ldots,a_n)$ | See below | $c\colon a_j \to c^t\colon m_{p_j}$, $c^t\colon m_{ret} \to c\colon r$ |

The Call rule is written separately as a formula ($c$ is the caller context, $c^t$ is the callee context):

$$
\frac{c'\colon o_i \in pt(c\colon x),\quad m = Dispatch(o_i, k),\quad c^{t} = Select(c, l, c'\colon o_i)}
{c\colon l \to c^{t}\colon m,\quad c'\colon o_i \in pt(c^{t}\colon m_{this}),\quad pt(c\colon a_j) \subseteq pt(c^{t}\colon m_{p_j}),\quad pt(c^{t}\colon m_{ret}) \subseteq pt(c\colon r)}
$$

### Item-by-item comparison with the insensitive version

| | Context-insensitive | Context-sensitive |
|---|---|---|
| New | $o_i \in pt(x)$ | Objects carry allocation context: $c\colon o_i \in pt(c\colon x)$ |
| Assign | $pt(y) \subseteq pt(x)$ | Flows within the same method context $c$, **the context $c'$ carried by the object follows along** |
| Store | $pt(y) \subseteq pt(o_i.f)$, $o_i \in pt(x)$ | Field nodes carry the object's context $c'\colon o_i.f$ |
| Load | $pt(o_i.f) \subseteq pt(y)$ | Same as above; what is read is also $c'\colon o_i.f$ |
| Call | $m = Dispatch(o_i, k)$, build edges and pass arguments | One extra step $c^t = Select(c, l, c'\colon o_i)$; call edges, `this`, actual arguments, and return values all fall on $c^t\colon m$ |

Three observations:

1. **Once an object is created, its context remains unchanged for its entire lifetime**. In Assign/Store/Load, objects flow around carrying their own $c'$ and $c''$—context is a property of the object, not a property of the flow.
2. **Only Call switches method context**: from $c$ (caller) to $c^t$ (callee); the switching rule is determined by `Select`.
3. **The receiver still does not traverse PFG edges**: $c'\colon o_i$ is enqueued directly to $c^t\colon m_{this}$, and the argument for "why" in Lecture 10 holds unchanged in a context-sensitive world; `Dispatch` also still only looks at the object's allocation type.

Use a small running example to make “an object’s context remains unchanged for life” concrete: suppose method `m` executes `x = y;` in context $[3]$, and $pt([3]\colon y)$ contains $[2]\colon o_5$ (this object was born in some upper-level method context $[2]$ and was passed in as an actual argument). The conclusion of the Assign rule is $[2]\colon o_5 \in pt([3]\colon x)$—the object travels with its birthplace $[2]$, and $[3]$ is merely the station where it stops at this moment. Next, if `x.g()` is executed, dispatch only looks at the allocation type of $o_5$; if `x` is then passed to another method running in context $[4]$, $[2]\colon o_5$ still arrives unchanged. Along the entire chain, the “context” can change layer by layer, while the object’s label remains completely unchanged.

What is particularly worth appreciating is the New rule: it is the entry point of the "heap context". $c$ is the context of the method in which the allocation statement resides, so the same allocation site produces **multiple** abstract objects such as $[3]\colon o_7$ and $[4]\colon o_7$ in different contexts—further subdividing by context on top of allocation-site abstraction. This is the entire mechanism by which worked example 2 can eliminate the taint.

## Worked example: a complete run-through of 1-call-site sensitivity

Run the complete worked example from the official slides through the algorithm. Following the two simplifications in the official material: this example does not enable heap context (objects $o_3$, $o_{12}$, $o_{13}$ all carry no context prefix); the `this` variable of `C.id` is omitted directly in the official version, but for completeness this table still retains its enqueueing step, though it does not affect any points-to result. Program:

```java
class C {
    static void main() {
        C c = new C();        // 行 3 → o3
        c.m();                // 调用点 4
    }
    Number id(Number n) { return n; }        // 行 7-8
    void m() {
        Number n1 = new One(); // 行 12 → o12
        Number n2 = new Two(); // 行 13 → o13
        Number x = this.id(n1); // 调用点 14
        Number y = this.id(n2); // 调用点 15
        int i = x.get();        // 调用点 16
    }
}
```

The context of `main` is the empty string $[]$ (entry method), and the algorithm uses 1-call-site sensitivity: $Select(c, l, \_) = [l]$. All points-to sets start empty.

**Initialization**: `AddReachable([]:C.main)`——`main` enter the reachable world, and the New at line 3 is enqueued. After that, execute step by step:



| Step | Processed | Key action |
|---|---|---|
| 1 | $\langle []\colon c, \{o_3\} \rangle$ | $pt([]\colon c) = \{o_3\}$. `ProcessCall`: call site 4, $m = Dispatch(o_3, m()) = C.m$, $c^t = [4]$; $\langle [4]\colon C.m/this, \{o_3\} \rangle$ enqueued; edge $[]\colon 4 \to [4]\colon C.m$ built; `AddReachable([4]:C.m)`: the New statements at lines 12 and 13 enqueued |
| 2 | $\langle [4]\colon C.m/this, \{o_3\} \rangle$ | $pt([4]\colon this) = \{o_3\}$. `ProcessCall`: call sites 14 and 15 (both with receiver `this`) — site 14: $m = C.id$, $c^t = [14]$, $\langle [14]\colon C.id/this, \{o_3\} \rangle$ enqueued, edge $[4]\colon 14 \to [14]\colon C.id$ built, `AddReachable([14]:C.id)`, argument edge $[4]\colon n_1 \to [14]\colon n$ built (which triggers enqueueing $\langle [14]\colon n, \{o_{12}\} \rangle$ along the edge), return edge $[14]\colon ret \to [4]\colon x$; site 15 similarly yields the context $[15]$, edges $[4]\colon n_2 \to [15]\colon n$ and $[15]\colon ret \to [4]\colon y$ |
| 3 | $\langle [4]\colon n_1, \{o_{12}\} \rangle$ | $pt([4]\colon n_1) = \{o_{12}\}$ |
| 4 | $\langle [4]\colon n_2, \{o_{13}\} \rangle$ | $pt([4]\colon n_2) = \{o_{13}\}$ |
| 5 | $\langle [14]\colon C.id/this, \{o_3\} \rangle$ | $pt([14]\colon this) = \{o_3\}$ (omitted from the display; does not affect the result) |
| 6 | $\langle [15]\colon C.id/this, \{o_3\} \rangle$ | $pt([15]\colon this) = \{o_3\}$ |
| 7 | $\langle [14]\colon n, \{o_{12}\} \rangle$ | $pt([14]\colon n) = \{o_{12}\}$; along the `return n` edge $[14]\colon n \to [14]\colon ret$, $\langle [14]\colon ret, \{o_{12}\} \rangle$ enqueued |
| 8 | $\langle [15]\colon n, \{o_{13}\} \rangle$ | $pt([15]\colon n) = \{o_{13}\}$; $\langle [15]\colon ret, \{o_{13}\} \rangle$ enqueued |
| 9 | $\langle [14]\colon ret, \{o_{12}\} \rangle$ | along $[14]\colon ret \to [4]\colon x$, $\langle [4]\colon x, \{o_{12}\} \rangle$ enqueued |
| 10 | $\langle [15]\colon ret, \{o_{13}\} \rangle$ | along $[15]\colon ret \to [4]\colon y$, $\langle [4]\colon y, \{o_{13}\} \rangle$ enqueued |
| 11 | $\langle [4]\colon x, \{o_{12}\} \rangle$ | $pt([4]\colon x) = \{o_{12}\}$. `ProcessCall`: call site 16, $m = Dispatch(o_{12}, get()) = One.get$, $c^t = [16]$; $\langle [16]\colon One.get/this, \{o_{12}\} \rangle$ enqueued; edge $[4]\colon 16 \to [16]\colon One.get$ built; `AddReachable([16]:One.get)` (the body is `return 1`, no array operations) |
| 12 | $\langle [4]\colon y, \{o_{13}\} \rangle$ | $pt([4]\colon y) = \{o_{13}\}$ |
| 13 | $\langle [16]\colon One.get/this, \{o_{12}\} \rangle$ | $pt([16]\colon this) = \{o_{12}\}$. WL empty, done |

**Final result**:

| Pointer | Points-to set |
|---|---|
| $[]\colon c$ | $\{o_3\}$ |
| $[4]\colon C.m/this$ | $\{o_3\}$ |
| $[4]\colon n_1$ | $\{o_{12}\}$ |
| $[4]\colon n_2$ | $\{o_{13}\}$ |
| $[14]\colon n$ and $[14]\colon ret$ | $\{o_{12}\}$ |
| $[15]\colon n$ and $[15]\colon ret$ | $\{o_{13}\}$ |
| $[4]\colon x$ | $\{o_{12}\}$ |
| $[4]\colon y$ | $\{o_{13}\}$ |
| $[16]\colon One.get/this$ | $\{o_{12}\}$ |

By contrast, feed the **same program** to context-insensitive analysis (the algorithm from Lecture 10): there is only one copy of `C.id`, and only one node for `n`.

| Pointer | Context-insensitive | 1-call-site sensitive |
|---|---|---|
| Formal parameter `n` of `id` | $\{o_{12}, o_{13}\}$ (two call sites merged) | $[14]\colon n = \{o_{12}\}$, $[15]\colon n = \{o_{13}\}$ |
| `x` | $\{o_{12}, o_{13}\}$ | $\{o_{12}\}$ |
| `y` | $\{o_{12}, o_{13}\}$ | $\{o_{13}\}$ |
| Return of `y = id(n2)` | May return an object of `One` (false positive) | Can only return an object of `Two` |
| Targets of call site 16 | `One.get`, `Two.get` (2) | `One.get` (1) |
| Number of call graph edges | 5 (`4 → C.m`, `14 → C.id`, `15 → C.id`, `16 → One.get`, `16 → Two.get`) | 4 |
| Constant propagation `i` | NAC | 1 |

Note the last line: the context-insensitive version dispatches two targets at call site 16, and the total number of edges is actually larger (5 versus 4)—context sensitivity not only prunes spurious points-to but also prunes spurious call edges. This is exactly the benefit of combining "pointer analysis builds the call graph" with "context sensitivity."

The call graph has 4 edges in total:

```text
[]:4   -> [4]:C.m()
[4]:14 -> [14]:C.id(Number)
[4]:15 -> [15]:C.id(Number)
[4]:16 -> [16]:One.get()
```

Checking item by item against the expectations in the motivation section: `id` has two clones $[14]\colon C.id$ and $[15]\colon C.id$; the two points-to sets of formal parameter `n` are $\{o_{12}\}$ and $\{o_{13}\}$ respectively, without contaminating each other; `x` points only to the object of `One`, and call site 16 dispatches to only one target `One.get()` (compared with 2 for the insensitive version); constant propagation obtains $i = 1$ (compared with NAC); 0 false positives (compared with 1). With the same skeleton and only one additional `Select`, precision recovers both of the most painful spots.

Cost comparison: `C.id` goes from 1 clone to 2 clones, `C.m` has 1 clone, and `One.get` has 1 clone, and the number of PFG nodes more than doubles—the essential overhead of context sensitivity is turning “one copy per method” into “one copy per method × context”; Lecture 12 discusses how to keep it within an acceptable range. Incidentally, if this example used 2-call-site sensitivity, each context would become a two-element string such as $[] \to [4] \to [4, 14]$ and $[4, 15]$, and the result would not be more precise (one level is enough to distinguish them in this example), but the number of clones could double—“how much precision is bought by increasing $k$ from 1 to 2” varies by program, which is exactly the question empirical studies need to answer.

## Summary and Self-Check

Key points of this lecture:

1. Context insensitivity merges the variables, `this`, and parameters of the same method under different calling contexts into one copy, causing return values to cross-contaminate, allocation sites to get mixed up, and call targets to be spuriously numerous; in the official worked example, it is the gap between "2 call targets, `i` = NAC, 1 false positive" and "1 target, `i` = 1, 0 false positives".
2. Call-site sensitivity (the k-CFA family) uses call-site strings to abstract the dynamic call stack: $c^t = Select(c, l, c'\colon o_i)$ appends call site $l$ after the caller context; without truncation, contexts under recursion are infinite, so truncation by $k$ is necessary (in practice $k \le 3$); context insensitivity is when $Select$ always returns $[]$, which is a special case of this framework.
3. The implementation is clone-based: methods, variables, and objects are all contextualized, and the

Self-check questions:

1. In worked example one, if the two calls are changed to `x = id(n1); y = id(n1);` (identical arguments), will 1-call-site sensitivity still create two `id` clones? Does the points-to result differ from the context-insensitive version? When does "cloning separately" actually buy precision?
2. In worked example two, if heap contexts are disabled (object $o_7$ carries no $[3]$ or $[4]$ prefix) and only `getNumber`'s **local variables** are separated by context, what would the points-to set of `y` be? What does this say about which part of the data flow the method context and the heap context each govern?
3. In step 2 of the worked example, `AddReachable` is called once each for call sites 14 and 15, and `C.id` is cloned twice. If the same call site $l$ triggers `ProcessCall` twice for the same target $m$ (two different receiver objects dispatching to the same $m$), how many times does `AddReachable` run? Why?
4. Why does the analysis necessarily terminate after $k$-truncation? Complete the argument using "the total number of contexts is finite" and "each (contextual pointer, object) pair is processed at most once".

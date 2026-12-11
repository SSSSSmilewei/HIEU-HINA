> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

Up to Lecture 6, we have analyzed the world inside a single method: the boundary of the CFG is the method's entry and exit. But real programs are a web woven from countless methods calling each other, and intraprocedural analysis has two fatal blind spots:

- Where does the call go: which method will actually be executed at a call site? In Java, the answer to a line `x.m()` depends on the runtime type of x and cannot be seen statically; the target of a virtual call is uncertain, and the CFG inside the method is “disconnected” here.
- How do values flow: how do actual arguments enter the callee, how does the return value get back to the call site, and how do modifications inside a method affect the caller—these cross-method data flows require a new graph structure to carry them.

Interprocedural analysis completes the web among methods, relying on two cornerstones:

1. Call graph: which methods each call site may call—it determines “which methods the analysis needs to cover,” i.e., the set of reachable methods, and delineates the scope of the entire analysis;
2. Interprocedural control-flow graph (ICFG): stitches together the CFGs of individual methods with call edges and return edges—it determines “how values flow across methods.”

This lecture focuses on the rapid construction of the first cornerstone: Class Hierarchy Analysis (CHA). It is the call graph construction method with the lowest precision and highest speed, and also serves as the baseline for understanding call graph construction by pointer analysis later (Lecture 10). The official assignment A4 implements exactly this.

## Call Graph and Four Construction Methods

### What Is a Call Graph

A call graph is a directed graph: nodes are methods, and edges go from a call site to the target methods it may call. A more commonly used equivalent view: each call site cs corresponds to a set of target methods targets(cs), and the call graph is the collection of all (cs, target) edges.

A call graph answers two questions:

- Where each call site may jump to (data-flow analysis needs to propagate along these edges);
- Which methods are reachable: the set of methods reachable from the entry (e.g., main) along the call graph. These methods, together with the classes and fields they touch, are exactly the scope that the analysis needs to load and model. If the call graph is on the large side, the reachable set is on the large side, and all subsequent analyses become more expensive accordingly—so the precision of the call graph directly determines the cost-effectiveness of the entire static analysis.

How is the call graph used after it is built? Analysis frameworks represented by Tai-e follow the path of '**analyze while expanding**': during initialization, the entry method (main) is marked reachable and put into the worklist; each time a reachable method is processed, new call edges are resolved statement by statement; if the method targeted by a new edge has not been seen before, it is marked reachable and enqueued; at the same time, classes allocated via new in the new method, static fields it touches, etc. are brought into the analysis scope. When the queue is empty, the call graph and the reachable method set are determined simultaneously—this process is the same idea as the worklist in Lecture 6: **only process the parts that may have changed**.

For object-oriented languages such as Java, all the difficulties in call graph construction are concentrated in virtual calls (the next section explains why). Around 'how to approximate the target set of a virtual call', there is a spectrum of methods from coarse to fine.

### Four construction methods: a spectrum of precision and cost

| Method | One-sentence principle | Relative cost |
|---|---|---|
| Class Hierarchy Analysis (CHA, Class Hierarchy Analysis) | Only looks at the receiver's declared type and the entire class hierarchy, ignoring what the receiver actually points to | Lowest |
| Rapid Type Analysis (RTA, Rapid Type Analysis) | On top of CHA, requires that the target receiver's type has actually been allocated via new in the program (maintains a set of instantiated types) | Low |
| Variable Type Analysis (VTA, Variable Type Analysis) | Maintains a 'possible type set' for each variable, propagates it along assignments, and uses this set to prune call targets | Medium |
| Pointer Analysis (PTA, Pointer Analysis) | Fully computes which heap objects each variable may point to, and determines targets using the types of objects the receiver points to | Highest |

A one-sentence comparison of the question each of the four methods answers:

- CHA asks: "In the class hierarchy of this declared type, who **might** define this method?"
- RTA follows up: "Among these types, which ones **have actually been instantiated**?"
- VTA asks: "What type **might this variable** be?" (more precise than the declared type)
- PTA asks: "**Which object does this variable point to**?" (a static approximation of runtime truth)

From top to bottom, the questions get closer and closer to runtime truth, and the computational cost also gets higher and higher; precision increases monotonically (the target set shrinks monotonically), and all remain sound. The main course line only covers the two ends of the spectrum in depth: CHA (this lecture) and pointer analysis (starting from Lecture 8); for RTA and VTA in the middle, it is enough to understand their positioning.

Why CHA is worth learning first: it is fast enough to run in real time on every keystroke in an IDE (features such as "Call Hierarchy" and "Find Usages" use it or its variants); it is simple enough to explain in two subroutines; more importantly, its core subroutine Dispatch is reused as-is in pointer analysis—the call graph construction in Lecture 10 only changes one thing: "what types are fed to Dispatch." **CHA is the first lesson in interprocedural analysis and also a prerequisite for pointer analysis**.

## Java Method Calls and the Three Kinds of invoke in Jimple

### Three Kinds of Calls

Java method calls are divided into three kinds according to "whether the target can be determined at compile time." JVM bytecode and Jimple (the intermediate representation used by Tai-e, see Lecture 2) each have a corresponding set of instructions:

1. Static call: calls a static method, of the form `C.m(x)`. The target is hard-coded by the call expression (i.e., C.m) and is fully determined at compile time. Bytecode `invokestatic`, Jimple `staticinvoke`.
2. Special call: three kinds of instance calls whose targets can also be determined at compile time—private methods (private methods cannot be overridden), constructors (`<init>`, each class's own), and super calls (`super.m()`, resolved in the direct superclass according to dispatch semantics). Bytecode `invokespecial`, Jimple `specialinvoke`.
3. Virtual call: all remaining instance method calls (non-private, non-constructor, non-super). The target is not determined at compile time; at runtime, the actual type T of the receiver expression is examined, and then Java's method dispatch semantics are executed: starting from T, search upward along the superclass chain for the **nearest** matching method definition. Bytecode `invokevirtual` (interface methods use `invokeinterface`), Jimple `virtualinvoke`.

Key conclusion: **virtual calls are the only source of uncertainty in the call graph**. The target sets of static calls and special calls are singletons and can be obtained directly; the difference among all call graph construction methods is essentially "how to approximate the target set of virtual calls." The methods in the spectrum, from CHA to PTA, all focus only on this one row: virtual calls.

### Jimple Form of a Java Program

```java
class Foo {
    private void hidden() { }
    void run() { hidden(); bar(); }
    void bar() { }
}

public class Main {
    public static void main(String[] args) {
        Foo f = new Foo();
        f.run();
    }
}
```

Corresponding Jimple (simplified):

```java
// main 中:
$r1 = new Foo;
specialinvoke $r1.<Foo: void <init>()>();
virtualinvoke $r1.<Foo: void run()>();
// Foo.run 内部:
specialinvoke this.<Foo: void hidden()>();
virtualinvoke this.<Foo: void bar()>();
```

How to read: `new Foo` is immediately followed by a specialinvoke constructor; hidden is a private method, so it uses special; run and bar are ordinary instance methods, so they use virtual. When Tai-e analyzes each call statement, it hands it to Resolve for classification (next section). Note that Jimple explicitly exposes receiver variables such as `$r1` and `this`; when performing pointer analysis later, they are the "pointers".

## CHA: Dispatch and Resolve

All of CHA is condensed into two subroutines.

### Dispatch: Method Dispatch from a Single Type Perspective

Dispatch(c, m) answers: when a receiver whose **runtime type is exactly c** executes a call to m, which method will be hit according to Java semantics. Rule: find the definition of m in c (same name and same signature); if not found, go up the superclass chain; the first one found is the one; if none, dispatch fails.

```text
Dispatch(c, m):
    若类 c 中定义了方法 m:
        返回 c 中的该方法          // 最近定义, 即使祖先也有同签名方法
    否则若 c 有父类 p:
        返回 Dispatch(p, m)       // 沿父类链向上递归
    否则:
        返回 "无匹配"              // 该类型上不存在可调用的 m
```

Two details that are easy to get wrong:

- The "nearest definition" is the core of Java override semantics: a subclass definition takes precedence over a superclass definition, and a superclass definition takes precedence over an ancestor class definition. Dispatch must return the **first hit going up the chain**. The most common implementation mistake is "return as soon as a definition is found" without ensuring it is the "nearest"—for example, scanning the class hierarchy top-down and returning the first match bypasses subclass overrides. This kind of bug makes the call graph **miss edges**: methods that would actually be executed do not enter the target set, and all subsequent analyses become unsound accordingly. This lecture's worked example specifically sets up this scenario.
- Private methods and constructors do not participate in virtual dispatch (Java semantics: they are not inherited and cannot be hit by virtual calls), and implementation frameworks (such as Tai-e) exclude them during Dispatch.

### Resolve: Target Set from the Call-Site Perspective

Resolve(cs) computes the target set for call site cs, **depending only on two pieces of static information**: the declared type (compile-time type) T of the receiver expression, and the signature m of the called method.

```text
Resolve(cs):
    T = cs 接收者表达式的声明类型
    m = cs 的方法签名
    若 cs 是 static 调用:
        目标 = { m 签名所指的那个方法 }              // 唯一确定
    若 cs 是 special 调用:
        c = 本类（私有方法或 <init>）或直接父类（super 调用）
        目标 = { Dispatch(c, m) }                    // 单点
    若 cs 是 virtual 调用:
        目标 = 所有满足下列条件的 Dispatch(c, m) 的并集:
               c 遍历程序中全部类, 且 c 是 T 的子类型（含 T 自身）, 且 Dispatch(c, m) 存在
```

Rule table:

| Call type | Target set | Basis |
|---|---|---|
| static (invokestatic / staticinvoke) | The method itself indicated by the signature | Determined at compile time |
| special (invokespecial / specialinvoke) | Dispatch(this class or direct superclass, m) | Determined at compile time |
| virtual (invokevirtual / virtualinvoke) | Dispatch for each subtype of the declared type (including itself), collect all hits | CHA approximation |

The virtual row is the essence of CHA: **dispatch each subtype of the declared type T one by one (including T itself and every subclass visible in the program), and count every method that can be hit as a target**.

### Why CHA is coarse: it ignores data flow

Note that Resolve never asks from beginning to end "what object does the receiver actually point to". It only looks at the type hierarchy—even if no one in the program has ever created an instance of A, as long as `A x = ...; x.m()` exists, A and all its subclasses must participate in Dispatch. Two consequences:

- False positives (spurious edges): the target set is mixed with methods corresponding to receiver types that are impossible at runtime. The edges are spurious, the reachable method set becomes inflated accordingly, and subsequent analysis is wasted.
- But sound: Java's type rules guarantee that the actual type of the runtime receiver must be some subtype of the declared type T; the definition of Dispatch guarantees that the real target must fall in the set. **Better to overcompute than to miss**—CHA is an over-approximation, an intuitive application of the soundness principle from Lecture 1 here.

In one sentence, the character of CHA: **fast, coarse, and stable**. Fast because it only consults the type table and performs no data-flow analysis; coarse because it treats everything "possible by type" as "actually possible"; stable because real targets are never missed.

## Complete worked example

### Class hierarchy and main program

```java
class A {
    void m() { }
    void hello() { }
}
class B extends A {
    void m() { }          // 覆写 A.m
    void onlyB() { }
}
class C extends B { }    // 空类, 什么都不定义
class D extends A {
    void hello() { }     // 覆写 A.hello
}

public class Main {
    public static void main(String[] args) {
        A a = new B();
        a.m();            // 调用点 cs1
        B b = new C();
        b.m();            // 调用点 cs2
        A c = new D();
        c.hello();        // 调用点 cs3
    }
}
```

First, lay out the type hierarchy clearly (convention: “c is a subtype of T” includes T itself):

- Subtype set of A = {A, B, C, D}
- Subtype set of B = {B, C}
- Subtype set of C = {C}
- Subtype set of D = {D}

Method distribution: A defines m and hello; B defines m (override) and onlyB; C defines nothing; D defines hello (override).

### Resolve each call site

**cs1: `a.m()`, a has declared type A, virtual.** For each subtype of A, dispatch signature m:

| Type c | Process of Dispatch(c, m) | Result |
|---|---|---|
| A | A itself defines m | A.m |
| B | B defines m (override) | B.m |
| C | C has no definition; found in parent class B | B.m |
| D | D has no definition; found in parent class A | A.m |

$$ \mathrm{targets}(cs1) = \{A.m,\; B.m\}. $$

**cs2: `b.m()`, b's declared type is B, virtual.** The set of subtypes of B is {B, C}: Dispatch(B, m) = B.m; Dispatch(C, m) = B.m (same as the third row of the table above).

$$ \mathrm{targets}(cs2) = \{B.m\}. $$

**cs3: `c.hello()`, c's declared type is A, virtual.** For {A, B, C, D}, Dispatch signature hello:

| Type of c | Dispatch procedure | Result |
|---|---|---|
| A | A defines hello | A.hello |
| B | B has no definition, go to parent class A | A.hello |
| C | C has none, B has none, go to A | A.hello |
| D | D defines hello (override) | D.hello |

$$ \mathrm{targets}(cs3) = \{A.hello,\; D.hello\}. $$

**Constructors (special calls)**: `new B()`, `new C()`, `new D()` each correspond to a specialinvoke `<init>`, with a unique target: B.<init>, C.<init>, and D.<init>, respectively. In addition, the Java compiler implicitly inserts a specialinvoke of the direct superclass's `<init>` at the beginning of each constructor, so it can further reach B.<init> and A.<init>, and at the very top reaches Object.<init> (the Object line is omitted below).

### Call Graph and Reachable Methods

Collect the edges:

```text
main --cs1--> A.m
main --cs1--> B.m
main --cs2--> B.m
main --cs3--> A.hello
main --cs3--> D.hello
main --new B--> B.<init> --super--> A.<init>
main --new C--> C.<init> --super--> B.<init> --super--> A.<init>
main --new D--> D.<init> --super--> A.<init>
```

Starting from main, perform reachability closure along the call graph (there are no other calls in any method body in this problem); the set of reachable methods = {main, A.m, B.m, A.hello, D.hello, A.<init>, B.<init>, C.<init>, D.<init>}.

Note a counterexample direction: **B.onlyB is unreachable**. onlyB is a method defined on B, but no call site invokes it with B or its subtypes as the receiver (cs1 calls m, and although the declared type of cs2’s receiver is B, it also calls m). Reachability is “whether there is an edge that can reach it,” not “whether this class has been analyzed”—the class B is reachable (both B.m and B.<init> are reachable), yet one of its methods may still be unreachable.

### False-positive scenario and “nearest definition” details

- The receiver a of cs1 in this program can actually only point to an object of `new B()`, and the only real target is B.m. CHA nevertheless also includes A.m: the class A is never instantiated (there is no `new A()`), so the edge A.m is a false edge. Also note that the target set has only two elements rather than three—Dispatch(D, m) hits A.m (D walks up the superclass chain and finds A’s definition), which is **duplicate with the result of Dispatch(A, m), and the set is automatically deduplicated**. “When the same method is hit by multiple subtypes, it is counted only once” must be guaranteed by set semantics in the implementation.
- cs3 is similar: the real receiver can only be an object of D, and the only real target is D.hello; CHA conservatively also includes A.hello (there is no override of hello on B or C, so Dispatch hits A.hello in all cases).
- For the “nearest definition” detail case, look at Dispatch(C, m): C does not define it, so one must walk up the chain to find **B** (the overrider) and return B.m. If the implementation is wrong—for example, “scan the class hierarchy from top to bottom and return the first definition found”—then for C it would return A.m. There are two possible consequences: the target set of cs1 becomes {A.m} (B.m is skipped as the overriding version) → **the real target is missed, unsound**; or it is implemented as “collect all” {A.m, B.m} but with the override relationship reversed. Either way, the error propagates along the call graph to all subsequent analyses. The “nearest” in Dispatch is not an implementation detail; it is part of soundness.

### Comparison with RTA

For the same program, switch to RTA: first scan the program to collect “types that have been instantiated with new” = {B, C, D} (A is never instantiated). Then Resolve:

- cs1: remove A (not instantiated) from the candidate receiver types, leaving only Dispatch on {B, C, D}: B.m, B.m (C hits), A.m (D hits—note that although the **defining class** A of the hit method here is not instantiated, the receiver D is instantiated, so the edge is kept). Thus targets(cs1) **does not shrink** from {A.m, B.m}.

This example also clarifies RTA's criterion: it filters on the **receiver type** (the starting point of dispatch), not the method's defining class.

Now consider another hypothetical variant where RTA truly saves effort: add a `class E extends A { void hello() { } }` to the class hierarchy, but E is **never instantiated with new** in the program. At this point, the CHA target set of cs3 expands to {A.hello, D.hello, E.hello} (E participates in Dispatch as a subtype of A and defines hello itself); RTA filters receiver types using the instantiated set {B, C, D}, E is eliminated, the spurious edge E.hello disappears accordingly, and the target set returns to {A.hello, D.hello}. Comparing with the analysis of cs1 reveals RTA's capability boundary: it can cut the spurious edge “contributed solely by an uninstantiated type” (E.hello), but cannot cut the spurious edge “where an instantiated type hits along the superclass chain” (A.m hit by D, and A.m in cs1).

To truly cut the spurious edge in cs1, one needs to know that “a can only point to objects of B”—this is exactly why pointer analysis from Lecture 8 comes into play: CHA and RTA only spin at the type level and can never answer “what object this variable actually holds”.

## Call Graph and ICFG

### Three Edge-Stitching Methods

With a call graph, stitching together the CFGs of each method yields the ICFG:

- Call edge: call site → entry of the callee. It carries **parameter passing** in the data flow: actual arguments to formal parameters, regarded as a set of assignments (a → x, b → y).
- Return edge: exit of the callee → return site of the call site (return site, i.e., the statement immediately after the call site). It carries **return value backfilling** in the data flow: the value of the return expression flows to the variable that receives the return value (if any).
- Call-to-return edge: a direct edge from the call site → return site, existing in parallel with the above two edges.

**Why keep the call-to-return edge**: The local data at the call site—those variables that do not enter the callee, such as values computed before the call site and still needed after it—must flow along this edge through the call site and continue propagating within the caller. If it is removed, every call site cuts the caller's data flow in the middle, making the analysis both more complex and lossy. With it kept, the same piece of data flows simultaneously along two parallel paths: “go into the callee and loop around” and “direct connection”; may analysis naturally absorbs this double counting via the merge operator and does not go wrong.

### Data-flow example

```java
static int add(int x, int y) {
    return x + y;
}

public static void main(String[] args) {
    int c = add(a, b);
}
```

ICFG fragment (text description):

```text
调用边:     [c = add(a, b)] ----> [add 的 entry]     参数: a 的值流向 x, b 的值流向 y
返回边:     [add 的 exit]  ----> [返回位置]          返回值: x + y 的结果流向 c
直连边:     [c = add(a, b)] ----> [返回位置]         未涉及 add 的本地变量沿此边直通
```

The data-flow analysis from Lectures 3–6 runs **unchanged** on the ICFG: there are more nodes and more edges, but the definitions of the lattice and transfer functions remain the same, and the fixed-point theorem and the worklist solver all still apply. This is exactly the benefit of teaching the theory before interprocedural analysis—interprocedural analysis = a larger graph + the same solver.

The only new semantic issue is “path matching”: whichever call site you enter through, you must exit through that same call site (realizable path, i.e., an achievable path). Naive ICFG data flow does not check matching; a value can “visit” by entering at call site A and exiting at call site B. This is still sound (over-approximation does not lose anything), but it loses precision. The tools for handling path matching precisely are in Lecture 11 (context sensitivity) and Lecture 15 (CFL reachability in IFDS).

## Connection Between the In-Site Assignments and the Official Assignments

- Official assignment A4: implement CHA call graph construction in Tai-e—Dispatch, Resolve, collecting call edges, computing the set of reachable methods, and connecting the call graph into the framework for use by subsequent analyses. The assignment interfaces (CallGraph, etc.) are reused unchanged in the A5 pointer analysis, except that the target set changes from “collect all subtypes” to “the objects pointed to by the receiver”.
- In-site problems `cha-callgraph` and `cha-reachable`: the class hierarchy is fed to you in text form, so no Tai-e environment is needed. cha-callgraph provides class definitions (inheritance relationships and method signatures) and several call sites, and requires outputting the target set for each call site; cha-reachable, building on this, requires computing the reachability closure starting from the entry.
- Differences from the official assignments: the in-site problems **focus on three things**—the nearest definition for Dispatch, the classification rules for Resolve (how to handle each of the three kinds: static, special, and virtual), and the computation of the reachability closure; the engineering effort of “parsing Jimple and connecting to the framework” is stripped away, and the input/output format is fixed, making automatic grading easier.
- Self-check list for solving the problems: the target set is a set (deduplicated); for special calls, do not miss implicit super calls in the constructor chain; virtual calls must include the declared type itself; unreachable methods are not included in the analysis scope.

## Summary and Self-Check

Key points recap:

1. The two cornerstones of interprocedural analysis: the call graph (determines which methods are analyzed—reachability) and the ICFG (determines how values flow across methods). Virtual calls are the only source of uncertainty, and all construction methods approximate them.
2. Java calls fall into three categories: static and special are fixed at compile time; virtual depends on the receiver's runtime type, and the target is determined by the dispatch semantics of "starting from the actual type and walking up the superclass chain to find the nearest definition."
3. CHA = Dispatch (nearest definition, along the superclass chain) + Resolve (Dispatch one by one for all subtypes of the declared type). It uses only the type hierarchy and completely ignores data flow: sound but with many false positives, fast, coarse, and stable.
4. The spectrum of the four methods from low to high precision and overhead: CHA → RTA (adds filtering by "instantiated types") → VTA (variable type sets) → PTA (points-to objects). The refinement of the latter three all revolves around "what the receiver can possibly be."
5. Three kinds of ICFG edges: call edges (pass arguments), return edges (pass back return values), and direct edges (local variables pass through). The lattice, fixed point, and worklist from Lectures 5–6 apply as-is on the ICFG; path matching (realizable path) is left to Lectures 11 and 15.

Self-check questions (you should be able to answer them after reviewing the lecture notes):

1. In the worked example, Dispatch(C, m) returns B.m. Explain why an incorrect implementation that "scans top-down and returns the first matching definition" may both create false edges and miss real targets (what kind of scan result does each of the two errors correspond to?).
2. In the worked example, if the receiver's declared type in cs3 is changed from A to D, what does the target set of CHA become? What does this show about what technique can tighten CHA without changing the analysis method? Why can't analyzers in practice use this technique?
3. After the direct edges are removed, which data flows will be broken? Why is it said that "the same piece of data flowing along two parallel paths" is harmless in may analysis?
4. In the worked example, why is B.onlyB unreachable? What is the relationship between "a class is reachable" and "some method of the class is reachable"?

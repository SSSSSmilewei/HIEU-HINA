> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

The input to static analysis is not source code text, but some kind of **intermediate representation** (Intermediate Representation, IR). This lecture answers three questions: where IR sits in the compilation pipeline, why analysis should be built on IR rather than on the abstract syntax tree (Abstract Syntax Tree, AST), and how to organize an IR into a form directly usable by subsequent algorithms—first split it into three-address code (Three-Address Code, 3AC), then merge it into basic blocks (Basic Block), and finally connect them into a control-flow graph (Control Flow Graph, CFG). The CFG is the foundation of the entire course: the data-flow analysis in Lectures 3–6, the interprocedural analysis in Lecture 7, and the IFDS in Lecture 15 are all defined on it. The keyword for learning this lecture is "mechanical": translating three-address code, finding leaders, and connecting the CFG are all mechanical operations with fixed rules; the rules themselves are not difficult, but you must practice until you can do them correctly without thinking—the worked examples in every later lecture assume that you can already cut any piece of code into basic blocks on paper and draw the adjacency list; if your speed cannot keep up, you will directly fail to understand the iteration process.

First look at the compilation pipeline; the position of IR is clear at a glance:

```text
源代码
  → 词法分析（Lexer）   → 单词流
  → 语法分析（Parser）  → 抽象语法树（AST）
  → 语义分析           → 带类型的 AST
  → 翻译为中间表示（IR）→ 三地址码 / Jimple / LLVM IR …
  → 中端优化           → 基于分析结果的常量折叠、公共子表达式消除 …
  → 后端               → 目标代码
```

Static analysis is usually inserted in the "middle-end optimization" slot: take the IR in, compute facts about the program, and hand them back to the optimizer for consumption. Why should analysis be built on IR rather than on source code or AST? The course gives four reasons. First, **language independence**: source code from different front ends is translated into the same IR, so one analyzer can serve multiple languages such as Java, C, and Kotlin. Second, **machine independence**: IR has no backend details such as register allocation or instruction selection, so analysis does not have to sink into the mire of a specific machine. Third, **close to semantics**: IR statements have fine granularity and regular form, and the semantics of each instruction is simple enough to write down a mathematical definition directly, which is exactly the shape required by a "transfer function". Fourth, **AST is too high-level and too thick**: the AST retains the nested structure of the source code (an expression can be a ten-level tree) and syntactic sugar (for, switch, string concatenation), and it is laborious for analysis to recover control flow and data flow on it; IR has already flattened and desugared all of this into the plainest assignments and jumps.

## Three-Address Code (3AC)

Definition of three-address code: **each instruction has at most three operands**—at most one binary operation, hence at most two source operands plus one result operand. There are only three kinds of operands: constants (such as `10`), named variables (`x`, `sum` in the source code), and compiler-generated temporary variables (conventionally written as `t1`, `t2`, or `$r1` in Jimple). Common instruction forms are shown in the following table:

| Form | Example | Description |
|---|---|---|
| Binary operation | `x = y op z` | `op` is an arithmetic, logical, or relational operation; `y` and `z` can also be constants |
| Unary operation | `x = op y` | such as `x = -y` |
| Copy | `x = y` | pure assignment |
| Array read/write | `x = y[i]`, `x[i] = y` | array load and store |
| Field read/write | `x.f = y`, `y = x.f` | field store and field load |
| Call | `x = f(y, z)` | the result is stored in `x`; when there is no return value, there is only the call |
| Unconditional jump | `goto L` | jump to label `L` |
| Conditional jump | `if x relop y goto L` | `relop` is a relational operation such as `<`, `==`, `!=` |
| Return | `return x` | return to the caller |

Note two implicit rules: nested expressions must be broken apart, only one operation is computed at a time, and intermediate results are placed in temporary variables; a Boolean condition must first be “computed out” and stored in a temporary variable, then handed to a conditional jump for use. Below, a Java program with arithmetic and Boolean expressions is fully translated into three-address code; this is the first worked example of this lecture:

```java
int sum = 0;
int i = 0;
int n = 10;
while (i < n) {
    int square = i * i;
    if (square % 2 == 0) {
        sum = sum + square;
    } else {
        sum = sum - 1;
    }
    i = i + 1;
}
return sum;
```

When translating, grasp three things: `while` becomes “label + conditional jump + jump back”, `if/else` becomes “conditional jump + two branches + merge label”, and nested expressions are always flattened. The result of statement-by-statement translation (line numbers are for reference only; `L1`–`L4` are labels):

```text
 1: sum = 0
 2: i = 0
 3: n = 10
 4: t1 = i < n                ← L1（循环头）
 5: if t1 == 0 goto L4
 6: square = i * i
 7: t2 = square % 2
 8: t3 = t2 == 0
 9: if t3 == 0 goto L2
10: sum = sum + square
11: goto L3
12: sum = sum - 1             ← L2（else 分支）
13: i = i + 1                 ← L3（循环尾）
14: goto L1
15: return sum                ← L4（循环出口）
```

Check several key points against it. Lines 4–5 translate `while (i < n)`: first compute the Boolean result of `i < n` into `t1`; `t1 == 0` (when the condition is false) jumps out of the loop to `L4`, otherwise control falls sequentially into the loop body. Lines 7–9 translate `if (square % 2 == 0)`: first take the remainder to obtain `t2`, then compare to obtain `t3`; `t3 == 0` (remainder nonzero) jumps to `else` branch `L2`, otherwise sequentially execute the `then` branch. `goto L3` on line 11 skips the `else` branch and reaches the merge point; line 12 (`else`), after execution, likewise falls sequentially to `L3`. Lines 13–14 are the loop tail: after incrementing `i`, unconditionally jump back to `L1` to re-evaluate the condition. The 13 lines of source code in the original are expanded into 15 instructions—**the program has become longer, but each instruction has become simpler**, which is exactly the shape analysis wants.

## Real-World Three-Address Code

Three-address code is a general term for a class of representations; real tools each have their own dialect, and this course will encounter three. The IR used by Tai-e is **Jimple**—a three-address-style intermediate representation designed by the Soot toolchain for Java; also compared alongside are **LLVM IR** and **JVM bytecode**. The three differ in their degree of “three-addressization”:

| Representation | Style | Temporary variables | Example tools |
|---|---|---|---|
| JVM bytecode | Stack machine: operands pushed onto and popped off the stack | None (the top of the stack is the temporary value) | javac/javap |
| LLVM IR | Register-based + SSA constraints | Yes (starting with `%`, each assigned only once) | clang |
| Jimple | Three-address style, with full types | Yes (starting with `$`) | Soot, Tai-e |

First, let's see what Jimple looks like. Below is a Java class and its Jimple form (excerpted from Soot output style, with fields, methods, and calls all present):

```java
public class Foo {
    int f;

    int bar(A a) {
        Foo o = new Foo();
        o.f = a.x;      // 写字段（store）
        return o.f;     // 读字段（load）
    }
}
```

```text
public class Foo extends java.lang.Object
{
    int f;

    public int bar(A)
    {
        A r1;
        Foo $r2, r0;
        int $i0;

        r0 := @this: Foo;
        r1 := @parameter0: A;
        $r2 = new Foo;
        specialinvoke $r2.<Foo: void <init>()>();
        $r2.f = r1.x;
        $i0 = $r2.f;
        return $i0;
    }
}
```

Let's look at several key points of Jimple line by line. `r0 := @this: Foo` and `r1 := @parameter0: A` are **identity statements**: they bind `this` and the first parameter to named local variables, so that from then on all data in the method has a name. `$r2 = new Foo` is an allocation statement; the `$` prefix indicates a compiler-generated temporary variable. `specialinvoke $r2.<Foo: void <init>()>()` explicitly calls the constructor—in Jimple, `new` only allocates and is not responsible for initialization; the `<init>` call immediately follows, consistent with Java Virtual Machine semantics. The method signature `<Foo: void <init>()>` fully specifies the declared type, return type, and parameter types, which saves interprocedural analysis from having to consult the symbol table. `$r2.f = r1.x` is a field write (store), and `$i0 = $r2.f` is a field read (load).

Method calls in Jimple are divided into three kinds of statements, differing only in **when the target method can be determined**:

```text
staticinvoke <java.lang.Math: int max(int, int)>(i0, i1);
specialinvoke r0.<Foo: void <init>()>();
$r3 = virtualinvoke r2.<A: int g()>();
```

- `staticinvoke`: static method call, no receiver, target fully determined at compile time.
- `specialinvoke`: calls private methods, constructors, and superclass methods; the target is likewise determined at compile time.
- `virtualinvoke`: all other instance method calls. At compile time only the receiver's **declared type** is known; the actual target must be determined by the receiver's **runtime type**—this is the only source of call uncertainty in Java, and both the class hierarchy analysis in Lecture 7 and the pointer analysis in Lecture 10 are entirely about solving it.

| Call statement | When the target is determined | Corresponding Java call | Number of targets |
|---|---|---|---|
| `staticinvoke` | Compile time | Static method | Unique |
| `specialinvoke` | Compile time | Constructor, `private` method, `super` call | Unique |
| `virtualinvoke` | Runtime, according to the receiver's actual type | All other instance methods | Possibly multiple |

Compare with the other two IRs. JVM bytecode is stack-machine style; the same `a + b` written out is:

```text
iload_1      // 第 1 个参数压栈
iload_2      // 第 2 个参数压栈
iadd         // 弹出两个操作数相加，结果压栈
istore_3     // 弹出栈顶，存入第 3 个局部变量
```

Operands have no names—everything is passed implicitly through the top of the stack—which is very unfriendly to analysis: to model "the properties of each value at each program point," one first has to laboriously simulate this stack. LLVM IR, by contrast, is register-based plus SSA (Static Single Assignment) constraints:

```text
define i32 @add(i32 %a, i32 %b) {
entry:
  %sum = add i32 %a, %b
  ret i32 %sum
}
```

Each variable is assigned only once, and multiple versions at merge points are merged using $\phi$ functions. SSA makes “single definition” naturally hold, so some analyses become extremely simple, but constructing $\phi$ functions itself requires a whole set of algorithms, which this course does not elaborate on. **The reason static analysis frameworks prefer Jimple** lies in these comparisons: stackless machine (no need to simulate an operand stack), explicit temporary variables (every intermediate result has a name and a type), few and regular instructions (the semantics of each statement can be written clearly in one line), and complete method signatures that carry their own types (directly usable for interprocedural analysis). Tai-e uses Jimple throughout, and the inputs received by the assignments on the site are also Jimple.

Finally, let's look at how IR is organized in Tai-e. At the top level is `Class` (a class, containing fields and inheritance information); below that is `Method` (a method, containing its signature and method body), and the method body is a sequence of `Stmt` (statements)—Jimple statements are the assignments, identity statements, calls, and jumps seen earlier, each carrying a source line number, making it easy to map analysis reports back to source code. Together, the three IR dialects and the two-level structure mean that Tai-e implements "analysis" as individual pluggable Passes: each Pass declares what it depends on (for example, it first needs the call graph) and what it produces (for example, a live variables table), and the framework is responsible for executing them in dependency order. Every algorithm discussed starting from Lecture 3 ultimately has to land on the skeleton of "read in a statement sequence, iterate on the graph, and write back facts."

## Basic Block

Three-address code is already sufficient for analysis, but processing it instruction by instruction is wasteful: jumps can only occur at block boundaries, and execution inside a block is necessarily sequential. Therefore, instructions are grouped into **basic blocks** (Basic Block): a **maximal consecutive** instruction sequence that can only be entered at the first instruction and can only be exited at the last instruction. All three characters of "consecutive maximal" must be satisfied: if it is not consecutive, it cannot be called a block; only if it cannot be made longer (merging adjacent instructions would violate the entry/exit rule) is it called a basic block.

To partition basic blocks, you only need to find the **leader** of each block. There are three decision rules:

1. The first instruction of the entire program is a leader.
2. The target instruction of every jump (including conditional and unconditional) is a leader.
3. The instruction following every conditional jump is a leader.

Rule 2 ensures that a new block starts at the target; rule 3 ensures that both exits of a conditional jump—taken and fall-through—start from block boundaries. A basic block = all instructions from one leader up to (but not including) the next leader.

Use these three rules on the 15 three-address code instructions at the beginning of this lecture. First mark the leaders: line 1 (rule 1); line 4 (`L1`, rule 2); line 15 (`L4`, rule 2); line 12 (`L2`, rule 2); line 13 (`L3`, rule 2); line 6 (line 5 is a conditional jump, rule 3); line 10 (line 9 is a conditional jump, rule 3). Merge in line order:

| Basic block | Instructions | Description |
|---|---|---|
| B1 | 1–3 | Three initialization statements at program entry |
| B2 | 4–5 | Loop header: compute condition and test |
| B3 | 6–9 | First half of loop body: compute square, test parity |
| B4 | 10–11 | then branch: accumulate and jump to merge |
| B5 | 12 | else branch: decrement |
| B6 | 13–14 | Loop tail: increment `i`, jump back |
| B7 | 15 | Loop exit: return |

Check the “entry/exit rule” once: B2 is entered from line 4 (it is the target of `L1` and also the sequential successor of B1), and exits from line 5; inside the block, lines 4→5 execute sequentially, and no instruction jumps into line 5, satisfying single entry and single exit. The other blocks are similar: both exits of line 9 point outside the block (fall through to B4, jump to B5), and the unconditional jumps at lines 11 and 14 are also the last instruction of their blocks. The partition holds.

Two noteworthy properties. First, **this partition is unique**: the three leader rules are purely mechanical decisions, do not depend on any heuristic, and the same input always cuts out the same blocks. Second, “maximal consecutive” is not an optional phrase: splitting B1 further into three blocks {1}, {2}, and {3} still yields a correct graph (the only extra thing is dummy edges that “first go sequentially to the next block”), but the number of nodes inflates unnecessarily; conversely, if line 4 is merged into B1 (because “B1 will flow through sequentially anyway”), it violates single entry and single exit—the back edge at line 14 would jump directly into the middle of B1, the property of sequential execution inside the block would be destroyed, and all subsequent reasoning that “control flow need not be considered within a block” would become invalid. The three leader rules cut out exactly maximal blocks that are both non-redundant and maintain single entry and single exit. In addition, subsequent lecture notes and assignments in this course, when working through examples, will write transfer functions at the **statement level** (one pair of IN/OUT per statement); merging the statement-level equations by block yields the block-level equations (apply the transfer function statement by statement within the block, then join/meet at the exit), and the two are merely a choice of granularity with the same conclusion.

## Control-Flow Graph (CFG)

Once basic blocks are available, connect them with edges according to “who can directly flow to whom,” and we obtain a **control-flow graph** (Control Flow Graph): nodes are basic blocks (at a finer atomic level, they can also be individual instructions; the course uniformly uses the basic-block level), and edges $E \subseteq N \times N$:

$$G = (N, E), \quad \mathrm{entry}, \mathrm{exit} \in N$$

There are five sources of edges. **Sequential edge (fall-through)**: the block does not end with a jump, and control flow naturally falls through to the next block. **Jump edge**: the end of the block is `goto L`, which connects to the block containing `L`. **Conditional jump edge**: the end of the block is a conditional jump, producing two outgoing edges—if the condition is true, go to the target block; if false, fall through to the next block. **Return edge**: `return` connects from within the block to the virtual exit `exit`. **Exception edge**: an instruction that may throw an exception connects an edge to the entry of the exception handler; this course keeps exception edges as they are and does not expand them for modeling.

According to these five sources, add edges for the seven blocks from the previous section. The end of B1 (line 3) is not a jump, so there is a sequential edge B1→B2. The end of B2, line 5, is a conditional jump: if false, jump to `L4`, giving B2→B7; if true, fall through to the next block, giving B2→B3. The end of B3, line 9, is a conditional jump: fall through to B4, and jump to `L2` to B5. The end of B4, line 11, is an unconditional jump to `L3` to B6; the end of B5 sequentially falls into B6; the end of B6, line 14, is an unconditional jump to `L1` back to B2; B7, line 15, returns to exit. Complete adjacency list:

Among the five kinds of edges, we need to discuss **exception edges** separately. In Java programs, almost any call, division, or array access may throw an exception. If we honestly build edges from “every statement to every catch block,” the CFG would instantly be flooded with edges. This course’s approach is consistent with most teaching frameworks: handle exception semantics conservatively and simply (for example, connect the exits of blocks wrapped by `try` to the corresponding handler entries, or, as needed, go directly to exit), leaving the effort for the core algorithms; Lecture 16, when discussing soundiness, will return to this honest accounting of “which Java features the tool actually does not cover.”

```text
entry → B1
B1 → B2
B2 → B3, B7      （条件跳转的两条出边）
B3 → B4, B5      （条件跳转的两条出边）
B4 → B6          （goto L3）
B5 → B6          （顺序落空）
B6 → B2          （goto L1，回边）
B7 → exit        （return）
```

As can be seen, the CFG compresses the “loop” into an ordinary back edge B6→B2: the sense of hierarchy of `while` in the source code disappears, leaving only a cycle in the graph. This compression is a major benefit for algorithms—data-flow analysis only needs to repeatedly propagate facts over the graph, and does not need to program separately for “loops,” “branches,” and “recursion.”

The artifacts produced in this lecture will be reused repeatedly in subsequent lectures. Their correspondences are as follows; you can return to check them at any time when learning new content:

| Later content | Parts taken from this lecture |
|---|---|
| Lectures 3–6 Data-flow analysis | Iteratively propagate facts on CFG nodes and edges (the implementation vehicle for assignments A1, A2, A3 in Lectures 3 and 4) |
| Lecture 7 Interprocedural analysis | CFGs of multiple methods are stitched into an ICFG with call edges and return edges |
| Lectures 8–12 Pointer analysis | Input is the five core statements of Jimple; call edges are determined by points-to sets |
| Lecture 15 IFDS | Extend the CFG into an exploded supergraph, reducing the problem to graph reachability |

The CFG also gives dead code a mechanical definition: **blocks unreachable from entry** can be deleted as a whole. For example:

```text
1: x = 1
2: goto 4
3: y = 2          ← 没有任何边指向它：不可达
4: x = x + 1
```

Line 3 immediately follows an unconditional jump, and no jump targets it; starting from entry and following edges, it cannot be reached—the static analysis “reachability” check can automatically discover such blocks and delete them as a whole, without even proving behavior: code that cannot be entered necessarily does not affect any executable path.

To get a taste of “analysis consuming the CFG,” look at the two simplest optimizations. For the following three-address code:

```text
1: a = 2
2: b = 3
3: c = a + b
4: d = a + b
```

Constant propagation advances sequentially along the CFG: after lines 1–2, `a = 2` and `b = 3`, so line 3 can directly compute `c = 5` (constant folding); common subexpression elimination then checks line 4: `a + b` is the same as line 3, and along the CFG from line 3 to line 4, neither `a` nor `b` is redefined, so `d = a + b` can be rewritten as `d = c`. Each of the two judgments requires a small data-flow analysis (this is exactly the main topic of Lectures 3 and 4), and their questions are both defined in terms of “where one goes from where on the CFG, and who is redefined in between”—without a CFG, these two questions cannot even be posed accurately.

## Why is it designed this way

Looking back at the motivation for the whole design. An analysis algorithm needs to repeatedly answer "after executing this instruction, where can control flow go?" On an AST, this question requires simulated interpretation along the tree structure; after flattening into three-address code, the answer has only two possibilities—the next instruction, or the jump target. After merging into basic blocks and connecting them into a CFG, this question is further simplified to looking up an adjacency list. **CFG turns control flow from "semantics to be interpreted" into "an enumerable graph structure"**, and every algorithm in the following fifteen lectures directly consumes this structure: data-flow analysis annotates facts on the edges and nodes of the CFG; interprocedural analysis stitches together the CFGs of each method and then adds call edges and return edges; IFDS simply reduces the entire analysis problem to reachability on a hypergraph.

There is also a matching entry/exit convention: `entry` is the unique entry (a virtual node, connected to the first instruction), and `exit` is the virtual exit (the endpoint of all `return`). The virtual nodes give the “program point before the program starts” and the “program point after the program ends” a place to hold facts—the boundary conditions $\mathrm{OUT}[\mathrm{entry}] = \emptyset$ and $\mathrm{IN}[\mathrm{exit}] = \emptyset$ from Lecture 3 fall on these two nodes.

Close the loop on this lecture with an exercise. Given the program:

```java
x = 0;
while (x < 10) {
    x = x + 1;
}
y = x;
```

Please first write the three-address code, basic blocks, and CFG yourself, then compare with the answer below. Translate into three-address code (`L1` loop header, `L2` exit):

```text
1: x = 0
2: t1 = x < 10           ← L1
3: if t1 == 0 goto L2
4: x = x + 1
5: goto L1
6: y = x                 ← L2
```

The leaders are: line 1 (rule 1), line 2 (`L1`, rule 2), line 4 (line 3 is a conditional jump, rule 3), line 6 (`L2`, rule 2). Merge into four blocks: B1 = {1}, B2 = {2, 3}, B3 = {4, 5}, B4 = {6}. Edges: B1→B2 sequential; line 3 at the end of B2 is a conditional jump, with two outgoing edges B2→B3 (fall through into the loop body) and B2→B4 (jump to the exit); line 5 at the end of B3 is an unconditional jump back, B3→B2 is a back edge; B4 ends at line 6, B4→exit. Adjacency list:

```text
entry → B1
B1 → B2
B2 → B3, B4
B3 → B2       （回边）
B4 → exit
```

Four blocks, five edges, one cycle—the entire control flow of the `while` loop is compressed into this small graph.

## Summary and Self-Check

Key points of this lecture:



- Analysis is built on the intermediate representation rather than on source code or the AST: an IR is language-agnostic and machine-agnostic, with simple and regular instruction semantics; flattened assignments and jumps let both control flow and data flow be recovered mechanically.
- Every three-address-code instruction has at most three operands (constants, named variables, temporaries); nested expressions and boolean conditions must be flattened, and `while`/`if` are always lowered into combinations of "computation + conditional jump + back jump".
- Jimple is the three-address-style IR used by Tai-e: identity statements bind `this` and the parameters, `$` marks temporaries, and method calls carry full type signatures; `staticinvoke` and `specialinvoke` resolve their targets at compile time, while `virtualinvoke` dispatches on the receiver's runtime type — the single source of call uncertainty.
- A basic block is a maximal consecutive instruction sequence with single entry and single exit; the three leader rules (first instruction, jump targets, the instruction after a conditional jump) chop the instruction stream into blocks mechanically.
- CFG nodes are basic blocks; edges come from five sources (fall-through, jumps, the two outgoing edges of a conditional jump, returns, exceptions); entry/exit are virtual nodes; blocks unreachable from entry are dead code that can be deleted wholesale.
- The payoff of "building analyses on the CFG" is immediate: mid-level optimizations such as constant folding and common-subexpression elimination are, in essence, small data-flow analyses that "walk the CFG and check who gets redefined".

Self-check questions:

1. How many instructions and temporary variables are needed to translate `if (a < b) c = a; else c = b;` into three-address code? How many are needed for `c = a < b ? a : b` (a ternary expression)?
2. Among the 15 three-address code instructions in this lecture, if `goto L3` on line 11 is mistakenly written as `goto L2`, which edges in the basic block partitioning and the CFG will change? What change occurs in the program semantics?
3. Why do the leader rules only need “the next instruction of a conditional jump” and not also list “the next instruction of an unconditional jump” as a rule? Tip: think about under what circumstances the instruction following an unconditional jump is reachable, and in that case whether it has already been covered by another rule.

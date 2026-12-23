> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

This lecture is the introduction to the entire course. It does not involve specific algorithms, but it must establish three basic ideas that run through the next fifteen lectures. First, static analysis is a bridging technology in the "Environment" layer of programming language research: it takes a program as input and produces approximate conclusions about program behavior as output, relying downward on the semantic models provided by language theory and supporting upward applications such as software security and compiler optimization. Second, it has real industrial demand from three aspects: program reliability, security, and performance optimization, and it is a technology that is "learnable, applicable, and employable." Third, Rice's theorem shows that perfect static analysis does not exist mathematically, so all static analysis is essentially approximation—once you understand this, every design decision in the later data-flow analysis and pointer analysis, such as why union is taken when merging, why the initial value is set to the universal set, and why it is better to over-report than under-report, has a unified explanatory framework.

The Programming Languages (PL) research field is conventionally divided into three parts, and this course sits at the "Environment" layer:

| Branch | Concern | Representative content |
|---|---|---|
| Theory | What a language should look like, the mathematical foundations of semantics | Language design, type systems, formal semantics and logic |
| Environment | What tools are used to implement and process programs | Compiler, runtime, program analysis, verification, synthesis |
| Application | Using languages and tools to solve domain-specific problems | Software security, performance optimization, defect detection, trusted computing |

Between "Theory" and "Application," static analysis plays the role of a bridge: it engineers the semantic models in language theory into algorithms that can be executed automatically, and then hands the information produced by the algorithms to upper-layer applications for consumption. This course is likewise organized along two lines. Theory line: intermediate representation and control-flow graph, the three classic applications of data-flow analysis and their lattice and fixpoint theoretical foundations, interprocedural analysis and class hierarchy analysis, pointer analysis and its context-sensitive variants, security-oriented taint analysis, and advanced topics such as Datalog, IFDS, and soundiness. Practice line: around the Tai-e (Tai'e) static analysis framework developed by the two instructors, complete eight assignments from easy to hard, and implement each algorithm on the theory line by hand.

## Why Static Analysis Is Needed

The first type of motivation is program reliability: most software defects can be statically spotted in the code, while manual investigation is both slow and expensive. Take the most common null pointer dereference in Java as an example:

```java
User user = findUser(id);   // 可能返回 null
if (user.isAdmin()) {       // 若 user 为 null，此处抛出 NullPointerException
    grant(user);
}
```

This code compiles without any problem; it crashes only on the run where `findUser` happens to return `null`. The goal of static analysis is to automatically report, before running, that “there is a possible path with a null pointer dereference on line 2.” Resource leak (Resource Leak) is another typical reliability problem:

```java
String readLog(File f) throws IOException {
    BufferedReader in = new BufferedReader(new FileReader(f));
    StringBuilder sb = new StringBuilder();
    String line = in.readLine();
    while (line != null) {
        sb.append(line);
        line = in.readLine();
    }
    return sb.toString();   // 全程没有调用 in.close()：资源泄漏
}
```

`BufferedReader` opens a file handle but never closes it; even if `close()` is added somewhere, one still has to check whether it is inside a `finally` block—once `readLine` throws an exception, the handle still leaks. This kind of check, where “every exception path must be verified manually,” is exactly the dirty work that static analysis excels at.

The second type of motivation is software security (Security). Injection-type vulnerabilities come from external input being concatenated into sensitive instructions without validation:

```java
String q = "SELECT * FROM users WHERE name = '" + input + "'";
stmt.execute(q);   // input 含单引号时，攻击者可注入任意 SQL 片段
```

Privacy leak (Privacy Leak), by contrast, is the reverse problem: sensitive data flows to places where it should not go.

```java
log.info("user " + phone + " paid " + amount);   // 手机号、交易额直接写进日志
```

Security auditing needs to answer “from entry to exit, where can tainted data flow?”; for this kind of data flow (Data Flow) problem, testing can almost never cover everything, and static analysis is the primary automated means.

The third type of motivation is performance optimization (Performance). Many classic optimizations in compiler backends are essentially static analysis problems. Dead code elimination (Dead Code Elimination) must prove that “this code never executes and this assignment result is never used”; common subexpression elimination (Common Subexpression Elimination, CSE) must prove that “two computations compute the same value, and the second can reuse the result of the first”:

```java
int d = (b * b - 4 * a * c) / (2 * a);
int e = (b * b - 4 * a * c) % (2 * a);   // b * b - 4 * a * c 计算了两次
if (flag == UNREACHABLE_CONST) {         // 条件恒为假：整个分支可删
    cleanup();
}
```

If it can be statically determined that `b * b - 4 * a * c` is not redefined between the two statements, the second computation can be replaced with the temporarily stored result of the first; if it can be determined that the condition is always false, the entire branch is dead code. Note the commonality of these optimizations: the conclusion must be absolutely reliable, because once it is wrong, the program behavior is changed by the analysis tool itself. Besides compiler backends, many features in everyday IDEs are likewise built on static analysis: the editor warns that “this variable may not be initialized” or “this branch is always false,” grays out the entire line, and automatically synchronizes all references during rename refactoring—behind these instant feedbacks are small static analyzers running in real time.

The direct demand from industry is the most plain footnote of this course: according to the official slides, domestic companies such as Huawei, Alibaba, and ByteDance, as well as foreign companies such as Oracle, Google, and Microsoft, have long been recruiting engineers in the program analysis direction; static analysis has become a core component of compilers, IDEs, code auditing, and security scanning products.

## What Is Static Analysis

The definition of static analysis is just one sentence: under the premise of **not running the program**, analyze its source code or some intermediate representation to infer the program’s behavior and determine whether it satisfies a given property (property). The course slides give a series of typical problems to be determined, from which one can get a sense of the coverage of this definition:

- Will this dereference throw a null pointer exception?
- Is the cast here safe?
- Can two reference variables point to the same object?
- Will this assertion in the program fail?
- Is this code dead code?
- Will this log line write out user privacy?

These questions have two things in common. First, they all ask about the program’s **semantics** (what happens at runtime), not syntax (what the text looks like)—syntax errors can be reported by the compiler, and only semantic problems require analysis. Second, they all ask for a universal conclusion “under **all possible** inputs and execution paths,” not the behavior of one particular run. The first point determines that the object of static analysis is semantics (Semantics); the second point distinguishes it from dynamic testing (Dynamic Testing): testing can only verify the part of the paths that are actually executed, and coverage is always limited; static analysis promises “before running,” that is, giving a conclusion before the program is put into operation.

| Comparison dimension | Dynamic testing | Static analysis |
|---|---|---|
| Requires running the program | Yes, actually execute input by input | No |
| Coverage | Covers only executed paths and inputs | Approximately covers all possible paths |
| Form of conclusion | “This input triggered a crash” | “There exists a path that may crash” |
| Reliability of conclusion | Actually occurred, but only an individual case | Approximate conclusion, may contain false positives or false negatives |
| Applicable stage | Late development, requires a runnable version | Compile time or even before commit; the earlier, the cheaper |

The last row in the table captures the engineering value of static analysis: the earlier a defect is found, the lower the repair cost, and static analysis is the only means that can systematically detect defects at the coding stage.

Two common misconceptions are worth clarifying first. Misconception 1: “Static analysis is just a lint tool.” What lint checks is mostly pattern-level rules—naming conventions, unused variables, suspicious equality comparisons—essentially matching on text and syntax trees, without needing to understand program semantics; static analysis approximates semantic-level conclusions (whether a null pointer may occur, whether a leak may occur, whether something can be deleted), and in terms of complexity, the gap is that between “regular matching” and “the halting problem.” Misconception 2: “Static analysis is formal verification.” Formal verification usually refers to using a theorem prover to prove that a program satisfies a specification; its conclusions are precise, but it requires a large amount of manual annotation and expert involvement; static analysis takes the route of “fully automatic, approximate conclusions,” sacrificing precision for automation. This course stays on this route throughout.

## Rice's Theorem and Undecidability

In the comparison table in the previous section, the four characters “approximate conclusion” were deliberately emphasized. Why can static analysis only be approximate? This is not a lack of engineering capability, but a mathematical impossibility. The theoretical basis is Rice's Theorem:

> Any non-trivial property of program semantics is undecidable.

“Non-trivial” means that the property neither holds for all programs nor fails for all programs—“will this program throw a null pointer” is non-trivial, while “does this program have at least one instruction” is trivial. “Undecidable” means that there is no algorithm that, for any program, can correctly answer in finite steps whether the property holds. The most famous example of undecidability is the Halting Problem: there is no algorithm that can decide whether an arbitrary program terminates. Rice's Theorem generalizes the undecidability of the Halting Problem to all non-trivial semantic properties—null pointers, dead code, information flow, and injection all fall within the scope of undecidability. This is also why “just run it once and see” cannot save a perfect analysis: running for ten minutes without a crash can neither prove that it will never crash nor prove that it will not crash within the next minute.

Thus, a natural follow-up question is: taking a step back, can we first build a “perfect” analyzer and then accept that it does not terminate on some programs? To make “perfect” clear, two definitions are needed. Let $P$ be the program being analyzed, $\mathrm{Real}(P)$ be the set of true behaviors of $P$, and $\mathrm{Reported}(P)$ be the set of behaviors reported by the analyzer:

$$\text{sound (no false negatives): } \mathrm{Real}(P) \subseteq \mathrm{Reported}(P)$$

$$\text{complete (no false positives): } \mathrm{Reported}(P) \subseteq \mathrm{Real}(P)$$

sound requires all real behaviors to fall within the reported scope—better to over-report than to miss; complete requires all reported behaviors to be real—better to omit than to over-report. When both hold simultaneously, $\mathrm{Reported}(P) = \mathrm{Real}(P)$, the analyzer is exactly equal to the program itself, so using it to decide any nontrivial property constitutes a decision algorithm, directly contradicting Rice's theorem. Therefore, an analysis that is both sound and complete does not exist; and if the analyzer is further allowed not to guarantee termination, then there is no point in discussing it at all.

Restated in security-audit jargon: an analysis that is only sound produces **false positives** (reported but does not actually occur); an analysis that is only complete produces **false negatives** (occurs but is not reported). For vulnerability detection, missing a real vulnerability is costly, so it is better to have false positives; therefore, one chooses to preserve soundness. For compiler optimization, an incorrect “optimization” directly changes program behavior, so it is better not to optimize; therefore, for conclusions such as “can be deleted” and “can be merged,” one instead requires it to keep the door against errors firmly shut.

This yields the most important conclusion of the entire course, worth remembering verbatim:

$$\text{Static Analysis} = \text{trade-off: pursue precision and speed while ensuring soundness}$$

For optimization-type applications, the direction of compromise is “better to do less”; for detection-type applications, the direction of compromise is “better to over-report.” Both abandon completeness to preserve soundness; only the question of “what to report” differs.

## Useful Approximations: may and must

Since perfection is impossible, the question becomes: what kind of approximation is "useful." First, let us look at why approximation is unavoidable. For the following branch:

```java
if (x < 0) {
    y = -x;
} else {
    y = x;
}
```

Static analysis does not run the program. When checking this `if`, it does not know the sign of `x`, so it does not know which edge will be taken at runtime. There is only one correct approach: include both edges. That is, **the control flow itself is first over-approximated (over-approximation)**—actual execution takes only one edge, but the analysis must consider both at the same time. This is the first manifestation of soundness: if only one edge is analyzed, problems on the other edge are missed (false negatives).

Now let’s look at how approximation becomes “useful.” For the same program, if the purpose of the analysis is to determine the sign of `y`, then the two paths actually give the same conclusion: `y` is non-negative. There is no need to know exactly whether `x` is 3 or -7; as long as the value domain is abstracted into the buckets “positive, negative, zero, unknown,” the conclusion is precise enough. The course slides gave a more straightforward example of a value domain:

```java
x = 0;
if (x < 0) {
    y = -x;
} else {
    y = x;
}
```

Here the analysis does not need to know that `x` is exactly equal to 0 at all—as long as it can infer that “x is non-negative,” `x < 0` is always false, the `then` branch is dead code, and `y` must equal `x`. **Being useful is not the same as being precise**: an approximation is valuable as long as it approximates enough to “answer the question at hand.”

Thus, approximation has two tendencies, corresponding to two classes of problems. For properties that "**may be wrong**" (vulnerabilities, crashes, leaks), perform may analysis: the conclusion is "there may exist a path that goes wrong"; if either of the two branches may have a problem, it must be reported—better a false positive. For properties that can be exploited only when they "**must be true**" (can be deleted, can be merged, can be reused), perform must analysis: the conclusion is "holds on all paths"; both branches must hold simultaneously for it to count—better to leave something out than to include it indiscriminately. may uses the semantics of "there exists a path", and must uses the semantics of "all paths"; as reflected in the data-flow equations later, may analysis takes the union $\cup$ at merge points, and must analysis takes the intersection $\cap$ at merge points.

| Question type | What it answers | Analysis tendency | Merge operator | Cost of error |
|---|---|---|---|---|
| Can there be a null pointer here? | A path exists | may (over-approximation) | union | false negative = letting a real bug slip through |
| Can this code definitely be deleted? | All paths | must | intersection | misjudgment = breaking the program |

## Two Major Tasks of Static Analysis

To make 'approximation' concrete, a static analyzer must do two things: **abstraction** and **approximate computation (over/under-approximate the transfer functions)**. Abstraction answers 'what value domain is used to represent program state': compress astronomical numbers of concrete values into a finite number of buckets. Approximate computation answers 'how to define operations on these buckets': define a soundness-preserving rule for each operation. Below, we use 'Sign Analysis', which appeared in the first lecture of the course, to walk through both tasks in full.

Suppose the program being analyzed is as follows:

```java
x = 3;
y = -x;
if (y > 0) {
    z = x + y;
} else {
    z = x - y;
}
w = z * 2;
```

Step 1: Abstraction. Map the concrete value domain of integers to the abstract domain $\{\bot, -, 0, +, \top\}$, whose meanings are, in order, 'undefined, negative, zero, positive, unknown'; any concrete value that cannot be classified into the first three falls into $\top$. The order relation on the abstract domain is as follows; the higher up, the more 'unknown' it represents:

```text
            ⊤  （未知：可能取任何值）
          / | \
         +  0  −   （正 / 零 / 负：互不可比）
          \ | /
            ⊥  （未定义：尚未被赋值）
```

Step 2: Approximate computation. Define an abstract version for each operation, for example negation $-(+)=-$, $-(-)=+$; addition $+ + + = +$, $- + - = -$, $+ + - = \top$, any number plus $\top$ yields $\top$; multiplication $+ \times + = +$, $+ \times - = -$. The common principle of these rules is: as long as the bucket combination of the operands cannot infer a definite sign, the result is conservatively recorded as $\top$.

Step 3: Propagate abstract values statement by statement along the program. In statement 1, `x = 3`, the constant 3 falls into the $+$ bucket, yielding $x = +$. In statement 2, `y = -x`, look up the table $-(+) = -$, yielding $y = -$. Statement 3 checks `y > 0`: at this point $y$ is in the $-$ bucket, $y > 0$ is always false, and the `then` branch is unreachable. Thus only `z = x - y` in the `else` branch will be executed; look up the table $+ - (-) = +$, yielding $z = +$. Finally `w = z * 2`, $+ \times + = +$, yielding $w = +$. The complete process is listed in the table:

| Statement | Abstract computation | Resulting abstract value |
|---|---|---|
| `x = 3` | Constant 3 abstracted as $+$ | $x = +$ |
| `y = -x` | $-(+) = -$ | $y = -$ |
| `if (y > 0)` | $y$ in bucket $-$, condition always false | `then` branch unreachable |
| `z = x - y` | $+ - (-) = +$ | $z = +$ |
| `w = z * 2` | $+ \times + = +$ | $w = +$ |

Compare with the rough version without branch pruning: if the analysis does not use the information from $y = -$, then both branches must be computed—the `then` branch yields $z = + + - = \top$, the `else` branch yields $z = +$—and at the merge point the two buckets are merged (taking the least upper bound) to obtain $z = \top$, and then $w = \top$. The conclusion degrades from “positive” to “unknown”—still sound, but it loses precision that could have been obtained for free. This comparison distills the core of this lecture: **static analysis = abstraction + approximate computation**; under the same soundness budget, well-designed approximation rules can buy back real precision.

Finally, let us clarify a point that easily causes unease: would judging the `then` branch as unreachable violate soundness? No. Because “$y$ is in the $-$ bucket” means the concrete value must be less than zero, and `y > 0` being always false is **strictly derived**, not guessed. What soundness prohibits is “excluding a path without justification”; as long as the basis for excluding a path is a fact guaranteed by the abstract semantics, pruning is free and safe precision. Conversely, if the abstract value is $\top$ (for example, `y` comes from user input), the analysis must honestly count both edges. All the “clever” designs in the following lectures are essentially answering the same question: on the premise that soundness cannot be traded away, can we still squeeze out a little more of this kind of free precision?

## Course Schedule and Assignments

The entire course consists of sixteen lectures, which can be viewed as four stages of progression:

| Part | Lectures | Content |
|---|---|---|
| Basic Representation | Lectures 1–2 | Introduction to static analysis; intermediate representation (three-address code, control-flow graph) |
| Data-Flow Analysis | Lectures 3–6 | Three classic applications (reaching definitions, live variables, available expressions); lattice and fixed-point theory; MOP and worklist |
| Interprocedural and Pointer | Lectures 7–12 | Class hierarchy analysis and call graph; pointer analysis rules and solver; field sensitivity and call rules; context sensitivity (call-site sensitivity, object sensitivity) |
| Security and Advanced Topics | Lectures 13–16 | Taint analysis; Datalog declarative analysis; CFL reachability and IFDS; soundness and soundiness |

The practical component is built on the Tai-e static analysis framework. Tai-e is written in Java, takes Java programs as input, models them internally with an intermediate representation, and implements each analysis as a pluggable Pass; the assignment packages on this site have been adapted by topic into automatically graded programming problems. The correspondence of the eight official assignments is as follows:

| Assignment | One-sentence description | Corresponding lectures |
|---|---|---|
| A1 | Live Variable Analysis | Lectures 3–4 |
| A2 | Constant Propagation and worklist solving | Lectures 4–6 |
| A3 | Dead Code Detection | Lectures 3–4 |
| A4 | Call Graph Construction based on CHA | Lecture 7 |
| A5 | Context-insensitive Pointer Analysis | Lectures 8–10 |
| A6 | Context-sensitive Pointer Analysis | Lectures 11–12 |
| A7 | Alias-aware interprocedural constant propagation | Lectures 11–12 |
| A8 | Taint Analysis | Lecture 13 |

Two threads across the eight assignments are worth pointing out in advance. First: A1, A2, A3 take the “optimizer perspective”; the analysis results must support decisions such as deleting code and folding constants that **must be absolutely reliable**; A8 takes the “security perspective”; the analysis results must support decisions such as audit reports that **prefer over-reporting**. Both are approximations, but the trade-off directions differ, exactly corresponding to the distinction between may and must in the previous section. Second: the main line from A4 to A6 is a continuous tightening of call-graph precision—class hierarchy analysis looks only at the type hierarchy, pointer analysis uses points-to information to be precise down to the receiver object, and context sensitivity further distinguishes different call instances of methods with the same name. If Lecture 7 feels that CHA is too coarse, that is exactly intentional by the designers: it is cheap and conservative, and serves as the comparison baseline for subsequent precise analyses.

Study suggestion: The lecture notes for each lecture come with a complete worked example (running the algorithm round by round on a concrete small program); be sure to follow it yourself with pen and paper and then check it; formula blocks and code blocks are shared verbatim with the English version, so the Chinese version can be taken as authoritative.

## Summary and Self-Check

Key points of this lecture:

- Static analysis = inferring program behavior and determining whether properties are satisfied without running the program; it is complementary to dynamic testing, which covers only executed paths, and can give conclusions in the sense of “all possible paths” already at the coding stage.
- Rice’s theorem: any non-trivial semantic property is undecidable; sound (truth ⊆ report) and complete (report ⊆ truth) cannot both be achieved, and a perfect analysis does not exist.
- Compromise is inevitable: for vulnerability-detection problems, preserve soundness and allow false positives; for optimization problems, the opposite—act only when it holds on all paths.
- Two handles for approximation: abstraction (compressing the concrete value domain into a finite abstract domain) and approximate computation (defining operation rules on the abstract domain that preserve soundness); the worked example of symbolic analysis shows that two sets of rules that are equally sound can yield conclusions of different precision.
- The distinction between may and must is determined by the problem itself: “there exists a path” uses union, “all paths” uses intersection; the three data-flow analyses that follow will repeatedly confirm this.

Self-check questions:

1. Is “this code will throw a null pointer” a may problem or a must problem? If it is asked in reverse—“this code is guaranteed not to throw a null pointer”—how do the answer and the trade-off direction of the analysis change?
2. The definitions of soundness and completeness are both set-inclusion relations. Please point out respectively: for an analyzer that satisfies only one of them, does it produce false positives or false negatives?
3. In the symbolic analysis example, if `x = 3` is replaced with `x = input()` (user input), how will the abstract value of each subsequent variable change? Can `w = z * 2` still lead to the conclusion “positive”?

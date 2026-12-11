> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

The final lecture returns to the word planted in Lecture 1: sound. Throughout the course we repeatedly said “better a false positive than a false negative” and “as precise as possible under the premise of guaranteeing soundness,” but we never directly answered three questions: What exactly does sound mean? On a real language like Java, is fully sound analysis achievable? When it is not achievable, what do academia and industry do?

This lecture first sets straight, one last time, the definitions of soundness and completeness: the two inclusion relations, their different readings in the two kinds of tasks—safety and optimization—and what accidents unsoundness can cause in each; then it goes through the list of Java’s hard nuts—reflection, native code, dynamic class loading and dynamic proxies, deserialization, and script engines—giving for each category a small snippet that leaves the analyzer “blind,” and explaining their commonality: behavior that the program only knows at runtime; then it introduces the pragmatic route of soundiness and the core claims of the Soundiness Manifesto: be as sound as possible, explicitly declare the parts that cannot be handled, and label them honestly; finally, it uses a knowledge map to review the 16 lectures and condenses the whole course into three capability outcomes.

This lecture has no algorithms and no worked examples, but it determines whether the conclusions of all previous algorithms can be trusted—no matter how precisely the analyzer computes, as long as it is blind to one class of language features, its report gives people a false sense of security.

Put another way, this lecture is also the “acceptance clause” of the whole course: every conclusion from the first fifteen lectures—CHA’s call graph, pointer analysis’s points-to sets, taint analysis’s warnings, IFDS’s precision—comes with a line of fine print: “within the following premises.” This lecture collects all the fine print and lays it on the table. After reading this lecture, you should be able to ask three questions of any analyzer: What is it sound with respect to? Where does it give up? Is the part it gives up clearly explained?

## Definition and Uses of Soundness

### The Two Inclusion Relations

Suppose the analysis is to answer some property Q—“there is a taint flow here,” “this code can be deleted,” “this call is safe”—let the true behavior of the program be denoted by the set $\mathrm{Real}$, and let the conclusion given by the analysis be denoted by the set $\mathrm{Report}$:

$$\text{sound:}\ \mathrm{Real} \subseteq \mathrm{Report} \qquad\qquad \text{complete:}\ \mathrm{Report} \subseteq \mathrm{Real}$$

- sound (reliable): all cases that truly hold are reported by the analysis—no false negative. Better to report all uncertain ones.
- complete: all cases reported by the analysis truly hold—no false positive.

sound but not complete: the report is a superset of actual behavior, and false positives may exist; complete but not sound: the report is a subset of actual behavior, and false negatives may exist. In the lattice perspective of Lecture 5: may analysis is conservative in the 'only increase, never decrease' direction, yielding a sound superset; must analysis is conservative in the 'only decrease, never increase' direction, yielding a sound subset perspective. Rice's theorem (Lecture 1) gives the final verdict: for any non-trivial semantic property, an analysis that is both sound and complete does not exist. Engineering must therefore choose a side, and the common choice in static analysis is the sound side—but before saying 'sound' out loud, you must pass the second gate of this lecture: are you really sound for the entire language?

### Soundness is always relative to something

Soundness cannot be discussed in a vacuum: it is always relative to three things—the language subset that is fully modeled, the property and source list that are fully configured, and the abstraction granularity of the analysis. The taint analysis in Lecture 13 is sound with respect to 'the sources and sinks in the configuration table,' and APIs outside the configuration are not considered at all; the CHA in Lecture 7 is sound with respect to 'Java static calls and virtual calls,' and reflection is not considered at all. Therefore, the complete phrasing of 'this tool is sound' should be 'sound within the scope X'—for a tool whose X cannot be written down, its soundness cannot be evaluated. This is also the technical reason the Manifesto emphasizes explicit declaration: soundness is a property with boundaries, and the boundary itself is part of the declaration.

### Different readings in the two types of tasks

The same definition, read in the two types of tasks, yields two kinds of accidents:

- Security auditing: property Q is 'there is a vulnerability here.' Sound means true vulnerabilities will not be missed—the cost of a false negative is that the vulnerability is exploited and data leaks; the cost of a false positive is merely manually reviewing a few more alerts. Security tools choose the sound side and spend engineering effort on reducing the false-positive rate (the entire precision discussion in Lecture 13).
- Program optimization: property Q is 'this transformation is always safe.' Sound means that if the analysis says it is safe, it is truly safe—otherwise the optimization changes program behavior, an accident at the level of a compiler bug: unsound dead code elimination deletes live code, and unsound constant folding computes wrong values. Optimizers likewise choose the sound side, preferring to optimize fewer places.

The commonality of the two types of tasks: sound is the bottom line, and complete (precision) is the pursuit of the upper bound. The difference lies only in the form of accidents when unsound—on one side, missed vulnerabilities; on the other, incorrectly transformed programs.

| | Security auditing (may properties) | Program optimization (must properties) |
| --- | --- | --- |
| Promise of the analysis | All real vulnerabilities are in the report | All reported transformations are safe |
| Meaning of sound | No false negatives | No incorrect transformations |
| Accident of unsound | Miss real vulnerabilities | Change program behavior |
| Meaning of complete | Everything reported is real | Do not miss optimization opportunities |
| When in a dilemma, prefer | Prefer false positives | Prefer less optimization |

### Two examples of the costs of unsoundness

False negatives in a security scenario: a tool does not analyze reflection. A class loaded by name using `Class.forName` hides an unauthorized operation, which is invoked via `Method.invoke`—this execution never enters the analysis's field of view, and the report says “No vulnerabilities found.” The real vulnerability is silently overlooked.

Incorrect transformation in an optimization scenario: dead code elimination determines that “this method is not called by anyone,” while the real call comes from a native code callback—a call edge invisible to the analyzer causes live code to be deleted, and program behavior changes from then on.

The second example foreshadows the entire content of the next section: these “invisible” scenarios are not programmers being deliberately tricky; they are formal parts of the language.

## Why being fully sound is hard: Java's tough nuts

### What the difficult features have in common

The common thread running through this list can be stated in one sentence: **behavior that a program only knows at runtime**—which class to load, which method to call, and what object to deserialize are all determined by runtime data. In principle, static analysis cannot exhaustively enumerate these values; and any execution path not covered is a potential false negative. For each category, here is a snippet that leaves the analyzer in the dark.

### Reflection

```java
String cls = System.getProperty("handler.class");   // 类名来自配置或网络
Class<?> c = Class.forName(cls);                    // 运行时才知道加载哪个类
Object o = c.getDeclaredConstructor().newInstance();
Method m = c.getMethod("handle", String.class);     // 方法名是常量，接收者类型未知
m.invoke(o, userInput);                             // 目标是“某个类的 handle”
```

What the analyzer sees is: a class determined by a string, and a call whose method signature is fixed but whose receiver type is unknown. Without resolving the string, it cannot determine the type sets of c and o, and the call graph is missing edges here; when the call graph is missing edges, taint tracking, reachability, and return-value analysis all go blind along with it—the reflection problem is amplified along the entire analysis pipeline: the gap torn open in the call graph by a single reflection point will be inherited as-is by every downstream analysis that depends on the call graph (taint, reachability, aliasing).

### Native Code (JNI)

```java
public static native long checksum(byte[] data);    // 实现在 .so / .dylib 里
long v = checksum(secretBytes);                     // 污点与指针信息在边界处蒸发
Object cached = nativeCacheGet(key);                // 返回什么对象？无从知晓
```

Beyond the JNI boundary lie pointer arithmetic and native code, which the static analyzer cannot drill into; native methods can only be described by manual summaries: "what they read, what they write, what they return, and what they call back." If a summary is wrong or missing, it is unsound; native code can also call back into Java, creating call edges that the analyzer cannot see.

### Dynamic Class Loading and Dynamic Proxies

```java
URLClassLoader loader = new URLClassLoader(new URL[]{ new URL(jarUrl) });
Class<?> plugin = Class.forName("org.acme.Plugin", true, loader);  // jar 来自网络
MyApi api = (MyApi) Proxy.newProxyInstance(cl, new Class[]{ MyApi.class },
        (proxy, method, args) -> delegate(method, args));          // 所有接口方法汇到一处
api.handle(data);
```

Classes can be loaded from the network at runtime—the classpath at analysis time is not the complete set at all, and the type hierarchy itself is incomplete; dynamic proxies funnel “calls to arbitrary interface methods” all into a single `invoke` handler, so call edges are either missing or explode into the Cartesian product of interface methods and handler implementations.

### Deserialization and Script Engines

```java
ObjectInputStream in = new ObjectInputStream(request.getInputStream());
Message msg = (Message) in.readObject();   // 具体类型由字节流决定
msg.process();                              // 类路径上任何可序列化类都可能出现

ScriptEngine js = manager.getEngineByName("js");
js.eval(scriptFromConfig);                  // 从字符串执行任意代码
```

The types of objects produced by deserialization are determined by the data bytes; script engines simply execute a piece of code text that exists only at runtime. The “programs” in these two categories are not fully contained in statically visible code at all—the famous deserialization vulnerabilities exploit exactly “types that the analyzer believes cannot occur.”

### The Quantitative Picture of Difficult Features

A noteworthy contrast: difficult features account for a very small proportion of the code volume—the vast majority of Java methods are ordinary assignments, calls, and branches; but their damage to soundness is of the “one point breaches the whole” kind: a single reflection point determines whether an entire swath of classes and methods exist, and a single native boundary makes an entire data flow vanish. To paraphrase the qualitative characterization in the course slides: such features account for only a very small proportion of the code in real programs, yet no serious analysis dares to simply ignore them and still call itself sound. This is also why soundiness is tenable—if difficult features accounted for half the code, focusing on “being as sound as possible” would be unrealistic; it is precisely because they are small yet fatal that they are worth investing in point by point—modeling, summarization, and dedicated research.

### The List Can Go On, but There Is Only One Conclusion

The diversity of class loaders (the same class name loaded by different loaders denotes different classes), the low-level operations of `sun.misc.Unsafe`, expression languages (EL, SpEL), runtime bytecode enhancement by AOP frameworks, and `invokedynamic`, which has been heavily used since Java 8—Lambda expressions and string concatenation dynamically generate call sites at runtime, which is dynamic behavior built into the JVM instruction set... The conclusion in the course's framing is straightforward: **for an industrial language like Java, almost all published static analyses are unsound to some extent**—the only difference is which features they are unsound for, whether they say so, and how large the impact is. Benchmark suites also share a tacit understanding: part of the reason commonly used benchmarks such as DaCapo can serve as standard test suites is precisely that they largely avoid these difficult features. Common wording in tool papers, by contrast, is hidden in the limitations section: "assume the program does not use reflection" and "do not analyze native methods"—often only footnote-sized.

## Soundiness: A Pragmatic and Honest Path

### Definition

soundy (strive-for-soundness) analysis: **strive to be as sound as possible within its capabilities (strive for soundness), explicitly model or conservatively handle a few stubborn features, and truthfully declare the parts it cannot handle**. It simultaneously opposes two extremes: one extreme is claiming to be fully sound while leaking in implementation details—dishonest; the other extreme is using “it’s impossible to be fully sound anyway” as a universal excuse to arbitrarily abandon the soundness goal—irresponsible.

### Key Points of the Soundiness Manifesto

In 2015, Smaragdakis, Kastrinis, et al. published "The Soundiness Manifesto" (soundiness.org), which was signed and supported by many scholars in the static analysis field. The core claims are paraphrased as follows:

1. A fully sound static analysis is neither realistic for industrial languages such as Java and C#, nor has almost anyone truly achieved it: features such as reflection, native code, and dynamic loading appear in real programs, and they are almost never within the complete coverage of the analysis.
2. The literature is pervasively "quietly unsound": for many analyses that claim to be sound, their limitations are hidden in footnotes, implementation details, or the selection of benchmark sets; this devalues the term soundness and also makes fair comparison between different analyses impossible.
3. Rather than claiming to be sound, it is better to label honestly: which features it is unsound for, why, and how large the estimated impact is. Soundy is the name given to this honest practice.
4. Soundy does not mean lowering the standard: pursuing soundness remains the default goal; better handling of difficult features—reflection analysis, summary-based approaches, hybrid approaches—is itself a valuable first-class research problem.
5. A call for community norms: papers should explicitly report the scope of their (un)soundness, and tools should write "does not handle X" into their documentation and output.

The manifesto's practical impact: since then, in program analysis papers, “soundy” and “sound modulo a certain feature” have become common terms for describing an analysis's coverage; dedicated soundness statement sections have appeared in tool documentation; and analysis of difficult features represented by reflection has also gained more research investment through this agenda. For learners, the manifesto's most practical output is a checklist for reading papers: when you see the word “sound,” first look for its scope statement.

### Comparison of the three tiers: sound, soundy, and unsound

| Tier | Stance | Typical form |
| --- | --- | --- |
| sound (ideal) | Covers all behaviors of the language | Textbook theory; analyzers on restricted small languages |
| soundy (pragmatic) | Cover as much as possible + explicitly manage gaps | The realistic choice of mainstream academic and industrial tools |
| unsound (explicit) | Covers only a selected subset | Specialized checkers with explicitly declared scope |

The key is that the difference between the second tier and the third tier lies not in the size of the gap, but in two points: whether the goal is to "cover all behaviors"; and whether the gap is managed as part of the product (declared, quantified, and narrowed version by version).

### Common Approaches to Handling Reflection

- Constant resolution: when the arguments of `Class.forName` are constants or easily-resolvable strings, directly resolve the target class — covering most usages in everyday code;
- Conservative widening: when resolution fails, widen the targets of `Method.invoke` to "all methods with matching signatures" — the price of staying sound is call-graph explosion and a rise in false positives;
- Manual summaries and configuration: write reflection templates for the places where reflection is idiomatically used in common frameworks (dependency injection, object-relational mapping, etc.);
- Hybrid approach: instrument the running program to record the actual reflection targets, and feed the records back to static analysis — depends on runtime coverage, and is a soundy rather than sound enhancement;
- Dedicated research: systematically incorporate reflection into the pointer analysis framework. The course team has a series of works in this direction, and Tai-e has built-in options for handling reflection analysis.

### Engineering Ethics of Honest Labeling

A soundy tool should be able to answer: "What exactly are you not analyzing?" Turn this slogan into three practices: document an explicit list of uncovered features and the reasons; warnings come with the explanation "no reflection/native seen does not mean no reflection/native"; when comparing in evaluation, put each tool's unsound scope on the table—only then is comparison meaningful. For users, the correct answer to "Is this tool sound?" is never a "yes", but a list of gaps. In product copy, an acceptable statement looks like this: "This analysis does not handle reflection and native code; the warning set is sound under the premise that the program does not contain these two kinds of features"—scope, gaps, and premise, three things made clear in one sentence.

### We have been making soundiness decisions throughout this course

Looking back over the 16 lectures, the idea of 'as sound as possible plus explicit trade-offs' actually runs through the entire course: Lecture 1 explicitly chooses the sound side and uses may and must to distinguish two classes of problems; Lecture 7's CHA gives a sound call graph—better to compute more targets than miss real calls; Lecture 8 abstracts objects by allocation site, which is a sound approximation of the heap; the points-to sets and the finite context depth k in Lectures 9–12 are all explicit decisions of 'trading precision for overhead'; the false-negative control in Lecture 13's taint analysis depends on complete source/sink configuration—missing one item in the configuration means an entire class of false negatives, and the gap is likewise part of the configuration; Lecture 15's IFDS is imprecise for feasible paths and precise for realizable paths, with the boundary stated crystal clear. Each lecture makes local decisions within the triangle of 'soundness, precision, overhead'; this lecture aggregates these decisions into a position that can be articulated—this is soundiness.

## Course Panorama Review

### Knowledge Map of the 16 Lectures

| Lecture | Topic | One Sentence |
| --- | --- | --- |
| 1 | Introduction | Rice's theorem forces approximation; the trade-off between sound and complete runs through the whole course |
| 2 | Intermediate Representation | Three-address code and control-flow graphs are the common foundation of all analyses |
| 3–4 | Data-Flow Applications | The three classics: reaching definitions, live variables, and available expressions; may/must is determined by the problem |
| 5–6 | Data-Flow Theory | Lattices, monotonicity, fixed points; the distance between the iterative solution and MOP; worklist scheduling |
| 7 | Interprocedural Analysis | CHA call graph and ICFG, the skeleton of interprocedural analysis |
| 8–10 | Pointer Analysis | Rules, pointer flow graph, field sensitivity; pointer-driven call graph |
| 11–12 | Context Sensitivity | Call-site sensitivity, object sensitivity, heap context; empirical evidence and engineering trade-offs |
| 13 | Taint Analysis | Security auditing with pointer analysis plus source/sink |
| 14 | Datalog | Declarative rules plus a general engine; the Doop route |
| 15 | IFDS | A unified graph-reachability solution for distributive interprocedural problems |
| 16 | Soundiness | An honest position in the face of real languages |

There is only one thread running through it all: **approximate an undecidable ideal answer, and honestly manage the error introduced by each approximation**. The first six lectures are 'how to approximate within a single procedure'; the middle six are 'how to approximate across procedures and the heap'; the last four are 'engineering the approximation (taint, Datalog), unifying it (IFDS), and making it honest (soundiness)'.

### Three Capability Outcomes

1. Able to derive: lattices, fixed points, complexity—when reading papers, understand 'why it terminates, why it is sound, and which distributivity law the precision falls short at'.
2. Able to implement: from live variables to taint analysis, having personally written the eight official assignments on Tai-e and the in-site evaluation; the criterion is not 'understanding the pseudocode' but 'running it through and testing it correctly'.
3. Able to evaluate: use the triangular language of soundness, precision, and overhead to judge a tool or a paper, see through the overpromise of 'fully sound', and also articulate where the gaps in one's own analysis lie.

### Where to Go After the Course

To turn this course into lasting capability, three paths can be pursued in parallel. The first is to read the classics: the original IFDS paper (Reps, Horwitz, Sagiv, POPL 1995), Doop's declarative pointer analysis paper (OOPSLA 2009), empirical comparison work on context sensitivity and heap context, and the Soundiness Manifesto itself—these correspond respectively to the extended reading for Lectures 15, 14, 11–12, and 16. The second is to keep hands-on: Tai-e is an open-source framework, and beyond the eight official assignments there are variant experiments; after passing the in-site judge, you can adapt the assignment code into a prototype analyzer for your own interests, for example swapping in your own source/sink configuration for taint analysis to check real projects. The third is to follow the frontier: POPL, PLDI, OOPSLA, and SAS are the main venues for program analysis, and reflection analysis, dynamic features of new languages (Java's invokedynamic, Android's dynamic loading, dynamic language ecosystems), and follow-up discussions on soundiness are all active directions.

## Summary and Self-Check

Key points recap:

1. sound means the real behavior is contained in the analysis result (no false negatives, no missed transformations); complete means the analysis result is contained in the real behavior (no false positives); under Rice's theorem the two cannot both be achieved, static analysis generally stands on the sound side, and the difference between the two kinds of tasks lies only in the failure mode.
2. Java's difficult features—reflection, native, dynamic class loading and dynamic proxies, deserialization, script engines—share the common point of 'behavior known only at runtime', making full soundness practically unreachable; almost all published analyses are unsound somewhere.
3. soundiness equals being as sound as possible, plus explicitly declaring and conservatively handling the gaps; the core of the Manifesto is honest labeling, comparability, and not giving up the goal of soundness.
4. The reflection handling spectrum: constant resolution, conservative widening, manual summaries, hybrid analysis, dedicated research; each level is a trade-off between soundness and overhead.
5. The whole course can be summed up in one sentence: in the face of an undecidable ideal answer, perform explicitly managed approximation—theory (lattices and fixed points), implementation (Tai-e), application (taint), raising the dimension (Datalog and IFDS), stance (soundiness).

Self-check questions:

1. The same unsoundness—what accidents would it cause in a security auditing tool and in a compiler optimizer respectively? Give one example for each, and explain why both types of tasks still choose the sound side.
2. For the scenario where `Class.forName(cls)` and cls comes from a configuration file, design a soundy handling scheme; where is it worse than 'fully resolving all reflection', and where is it better than 'simply ignoring it'?
3. Why is it said that 'claiming soundness in the paper while excluding reflection in a footnote' harms the comparability of the entire field? How does this connect to the spirit of 'rules as documentation' in Lecture 14?

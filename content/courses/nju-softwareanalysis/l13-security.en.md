> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

From Lecture 1 to Lecture 12, we built two sets of infrastructure for static analysis: intraprocedural data-flow analysis and iterative solving theory, and interprocedural call graphs, pointer analysis, and context-sensitive techniques. These contents are more like an “engine”—they do not directly answer a question that a user can perceive. Starting from this lecture, the engine is attached to a “task” for the first time: static analysis for security.

The questions asked in the security field differ from those of an optimizer. An optimizer asks “where can we save”; a security audit asks “where does the data come from, and where does it flow to”. The core of this lecture is taint analysis: it abstracts “where the data comes from” as a source, abstracts “where the data goes” as a sink, tracks the propagation path of taint in the program, and once taint flows into a dangerous operation, reports a possible taint flow.

This lecture first distinguishes two types of security properties—Confidentiality and Integrity; then presents the three-element model of taint analysis (source, sink, sanitizer); then presents the implementation route of this course: treat taint as a special abstract object injected into the points-to set, reuse the pointer flow graph (PFG, Pointer Flow Graph) solver from Lectures 9–12 to complete propagation, and check the points-to set of actual arguments at the sink call site—this route is consistent with the implementation idea of official assignment A8. Finally, it discusses precision issues (false positives, flow insensitivity, sanitizer modeling) and the form of real industrial tools.

## From the Optimizer Perspective to the Security Audit Perspective

### Two Types of Security Properties

Software security requirements are broadly divided into two categories according to “in which direction data flow goes wrong”.

The first type is Confidentiality: secret data protected in the program is not allowed to flow to unauthorized locations; otherwise, it is called information leakage. Typical secret data includes passwords and keys, contacts, SMS content, geographic location, and unique device identifiers. Typical endpoints of leakage include network sending, writing logs, writing files, and cross-component transfer.

The second category is integrity: untrusted data from external sources is not allowed to flow into critical operations that affect program behavior; otherwise attackers can use these operations to change program semantics. Such attacks are collectively called injection. Typical injection points include SQL assembled and then executed (SQL injection), commands handed to a shell for execution (command injection), file path concatenation (path traversal), and deserialization calls.

The two types of properties seem to point in opposite directions, but are actually two ways of asking the same question: both care about 'whether a certain kind of special data can reach a certain special location.' In terms of analysis trade-offs, they also stand on the same side: taint flow is a may property—any possible propagation path must be reported, which is opposite to the must semantics of optimization analysis, where action is taken only if it holds on all paths. This unified perspective is exactly taint analysis.

### SQL Injection: An Example from the Integrity Perspective

```java
// 一段有 SQL 注入风险的 Java 代码
String name = request.getParameter("name");      // 外部输入进入程序
String sql = "SELECT * FROM users WHERE name = '"
        + name + "'";                           // 不可信输入直接拼进 SQL 文本
Statement st = conn.createStatement();
st.executeQuery(sql);                           // 危险操作：拼接后的 SQL 被执行
```

This code directly concatenates user-submitted parameters into an SQL statement and then executes it. If an attacker sets `name` to `' OR '1'='1`, the query condition is rewritten to be always true, returning the entire table; if it is set to `'; DROP TABLE users; --`, a destructive statement is executed. From a data-flow perspective, the vulnerability is a chain: untrusted data produced by `getParameter`, after string concatenation, flows into the dangerous operation `executeQuery`.

### Privacy Exfiltration: An Example from the Confidentiality Perspective

```java
// 一段可能泄漏隐私的 Android 风格代码
String imei = telephonyManager.getDeviceId();    // 设备唯一标识：敏感数据
String loc  = locationService.getLastKnown();    // 粗略位置：敏感数据
String payload = "imei=" + imei + "&loc=" + loc; // 聚合之后仍然敏感
Network.post("https://ads.example.com/collect", payload);  // 外传：泄漏点
```

This code concatenates the device identifier and location into reporting data and sends it to a third-party server. It is not necessarily a 'vulnerability'—that depends on the App's privacy policy and user authorization—but from the analyzer's perspective, it constitutes a 'sensitive data → network send' flow. What confidentiality analysis needs to do is find all such flows and hand them to auditors for judgment.

### Definition of Taint Analysis

Taint Analysis marks “the kind of data we care about” with a taint label, tracks the propagation of taint as the program executes, and reports when taint reaches a critical location. Three roles:

- source (taint source): a program point that produces the tracked data, usually modeled as “calling a method whose return value carries taint”;
- sink (taint sink): an operation that constitutes a problem once taint reaches it as input, usually modeled as “calling a method with a certain argument”;
- sanitizer: a program point that can wash away taint, such as escaping, encryption, or parameterized queries.

The same analysis engine, equipped with different source/sink configurations, serves two types of properties respectively:

| Perspective | What source produces | What sink is | Sanitizer examples |
| --- | --- | --- | --- |
| Confidentiality (leak prevention) | Secret data: passwords, location, device identifiers | Leak points: network sending, writing logs, writing files | Encryption, anonymization, whitelist filtering |
| Integrity (injection prevention) | Untrusted input: request parameters, read-in content | Dangerous points: executing SQL, executing commands, deserialization | Escaping, parameterized queries, type checking |

The analysis output is a set of taint flows: each taint flow is an ordered pair, pointing from some source call site to some sink call site, indicating that “the taint produced by that source may flow to the argument of that sink.” The idea of taint analysis can be traced back to the information-flow lattice model proposed by Denning in the 1970s—security labels propagate with computation; modern taint analysis is the engineering of this idea on industrial languages.

## Taint Analysis Model

### Modeling Conventions for Source, Sink, and Sanitizer

In the implementation, source, sink, and sanitizer are usually not hard-coded into the analyzer's logic, but rather a configuration table: each configuration entry specifies a method signature and role, for example "`HttpServletRequest.getParameter(String)` is a source" and "the first actual argument of `Statement.executeQuery(String)` is a sink". The configuration table is the security policy, and the analysis engine is decoupled from the policy: by changing the table, the same engine can check another type of vulnerability. The official assignment A8 also has this form: in addition to the input program, a source/sink list is attached, and the analysis injects and checks according to the list.

The way taint enters the program is uniformly modeled as: the return value of a source call site carries a new taint. The determination of taint leaving is uniformly modeled as: the specified actual argument of a sink call site carries taint. In this way, "taint" in these lecture notes always attaches to a "value": a value either carries taint or does not.

### How Taint Propagates: Contagion Rules

Taint propagates with the "flow of values", and the rules can be summarized as one conservative principle: as long as the result value may be affected by tainted input, the result carries taint.

- Assignment and copy: `b = a`, if a carries taint, then b carries taint;
- Operations and concatenation: `c = a + b`, if either a or b carries taint, then c carries taint (string concatenation is the most common propagation method);
- Object fields and containers: taint is written into an object field or collection, and values subsequently read from the same field or collection still carry taint—taint can be "hidden" in the heap;
- Method calls: taint is passed as an actual argument into the called method, tainting the corresponding formal parameter; taint flows out of the called method via the return value, tainting the variable that receives the return value;
- Constants are clean: literals and constant expressions that do not depend on tainted input do not carry taint.

A propagation chain connects a source and a sink, yielding a taint flow. Formally, for each source call site $s$, denote a taint object $\tau_s$, and for each sink call site $k$, denote its checked actual argument position $a_k$; the determination of a taint flow is formally given in the next section.

### Explicit Flows and Implicit Flows

The above rules all track "value dependencies", which is called explicit flow. There is another propagation mode: flowing through control dependencies, called implicit flow.

```java
// 隐式流：leak 的内容由 secret 的比较结果决定
String leak = "";
if (secret > 0) { leak = "yes"; } else { leak = "no"; }
send(leak);   // 没有任何赋值把 secret 传给 leak，但信息仍然流出了
```

Every byte of `leak` does not come from `secret`, but its value is completely determined by `secret`—from the output alone, one can infer whether `secret` is positive or negative. Taint analysis based on data flow (pointer analysis) does not track implicit flows; tracking implicit flows requires treating "all assignments guarded by tainted conditions" as affected, which in practice brings many false positives. This lecture only handles explicit flows; implicit flows are usually an optional feature in specialized tools and are reported separately at a higher severity level.

## Taint Analysis Built on Pointer Analysis

### Core Idea: Taint Is Also an Object

The taint analysis in this course is not a new analysis written from scratch; rather, it augments the pointer analysis from Lectures 9–12. Recall the question that pointer analysis answers: which heap objects a pointer may point to. Taint analysis treats taint as a special kind of abstract object (taint object):

- Source modeling: at the source call site $l$, inject a taint object $\tau_l$ into the points-to set of the return-value variable. This is effectively equivalent to executing `r = new Taint()` there—reusing the New rule;
- Propagation: taint objects flow together with ordinary objects along the pointer flow graph (PFG); the Assign, Store, Load, and call rules remain unchanged;
- Sink checking: at the sink call site $k$, if the points-to set of the checked argument contains a taint object, report a taint flow.

Formal statement for determining a taint flow:

$$\mathrm{TaintFlow}(s, k) \iff \tau_s \in pt(a_k)$$

Here $\tau_s$ is the tainted object produced by source call site $s$, and $a_k$ is the argument checked at sink call site $k$. A tainted object is identified by “source method + call site”, so the report can answer “where the taint comes from”; without this location information, at the sink one can only see “there is taint” and cannot locate the code that produces the taint, thus cannot give remediation suggestions.

### Integration with Pointer Analysis Rules

| Statement | Rule | Effect on Taint |
| --- | --- | --- |
| `l: r = source()` | Source injection | $\tau_l \in pt(r)$, add a new tainted object |
| `x = y` | Assign | $pt(y) \subseteq pt(x)$, the tainted object flows accordingly |
| `x.f = y` | Store | For each $o_i \in pt(x)$: $pt(y) \subseteq pt(o_i.f)$, taint can be written to the heap |
| `y = x.f` | Load | For each $o_i \in pt(x)$: $pt(o_i.f) \subseteq pt(y)$, taint can be read from the heap |
| `l: r = k.m(a)` | Call | The argument's points-to set flows into the formal parameter, and the return value flows into $pt(r)$; taint flows in and out with the call |
| `k: sink(a)` | Sink check | If $pt(a)$ contains a tainted object, report $\langle s, k \rangle$ |

Key conclusion: taint analysis does not introduce a new solving algorithm. It merely injects an additional kind of object at the input end of pointer analysis and performs one more set check at the output end; the solver, worklist, and PFG all remain unchanged. This is exactly how the official assignment A8 is implemented—taint analysis “grows out of” the pointer analysis already written in A5/A6.

### Complete Worked Example

Consider the following program (rewritten in the style of Tai-e input statements, with type and class definitions omitted; the left side of each statement is a line-number label):

```text
l1:  b = new Buf();        // 分配点 o1
l2:  s = source();         // source：注入污点对象 τ2
l3:  t = s;                // 拷贝传播
l4:  b.f = t;              // store：污点写入堆字段
l5:  u = b.f;              // load：污点从堆字段读回
l6:  r = wrap(u);          // 调用：污点经实参进入、经返回值流出
l7:  sink(u);              // sink 检查点一
l8:  sink(r);              // sink 检查点二

static Object wrap(Object p) {
l9:  q = p;                // 形参接收污点
l10: return q;             // 返回值带出污点
}
```

Configuration: `source()` is the source, the first argument of `sink(x)` is the sink, and there is no sanitizer. Incorporate tainted objects into pointer analysis and walk through the computation in order:

| Step | Statement and rule | Triggered effect (points-to set change) |
| --- | --- | --- |
| 1 | l1, New | $pt(b) = \{o_1\}$ |
| 2 | l2, Source (modeled as New) | $pt(s) = \{\tau_2\}$, tainted object identified by call site l2 |
| 3 | l3, Assign | $pt(s) \subseteq pt(t)$, yielding $pt(t) = \{\tau_2\}$ |
| 4 | l4, Store | $pt(b) = \{o_1\}$ applies to $o_1$: $pt(t) \subseteq pt(o_1.f)$, yielding $pt(o_1.f) = \{\tau_2\}$; new edge $t \to o_1.f$ added on PFG |
| 5 | l5, Load | $pt(b) = \{o_1\}$ applies to $o_1$: $pt(o_1.f) \subseteq pt(u)$, yielding $pt(u) = \{\tau_2\}$; new edge $o_1.f \to u$ added on PFG |
| 6 | l6, Call | actual argument passed $pt(u) \subseteq pt(p)$; Assign at l9 yields $pt(q) = \{\tau_2\}$; l10 makes $pt(q) \subseteq pt(\mathrm{ret})$, backfills $pt(r) = \{\tau_2\}$ |
| 7 | l7, Sink check | $pt(u) = \{\tau_2\}$ contains taint, report taint flow $\langle l2, l7 \rangle$ |
| 8 | l8, Sink check | $pt(r) = \{\tau_2\}$ contains taint, report taint flow $\langle l2, l8 \rangle$ |

Final points-to set summary:

| Pointer | Points-to set |
| --- | --- |
| b | $\{o_1\}$ |
| s, t, u | $\{\tau_2\}$ |
| $o_1.f$ | $\{\tau_2\}$ |
| p, q (inside wrap) | $\{\tau_2\}$ |
| r | $\{\tau_2\}$ |

The two taint flows can be replayed separately as propagation chains:

- $\langle l2, l7 \rangle$: l2 generates taint, l3 copies it, l4 writes it to the heap, l5 reads it from the heap, and l7 is caught as a sink actual argument. The taint completes the full round trip of "hiding into a heap field and reading it out again".
- $\langle l2, l8 \rangle$: after l5, it is passed into wrap via the actual argument at l6, brought out via the return values at l9 and l10, and caught at l8. The taint completes an interprocedural round trip.

Add one more contrast: if the program also has `l11: z = "constant"; l12: sink(z);`, then $pt(z) = \emptyset$ (constants do not enter the points-to set; pointer analysis does not track literals), and no warning is reported at l12—clean data stays clean.

Finally, check the PFG edges traversed by the taint: $s \to t$ (l3), $t \to o_1.f$ (dynamically added edge at l4), $o_1.f \to u$ (dynamically added edge at l5), $u \to p$ and $\mathrm{ret} \to r$ (actual argument and return value at l6), $p \to q \to \mathrm{ret}$ (l9, l10). No edge and no scheduling is a mechanism added specifically for taint—taint is entirely a "passenger".

### Why integrate it into pointer analysis instead of running it twice

Another implementation route that comes to mind easily: first run pointer analysis to completion, then write a separate lightweight data-flow analysis specifically to propagate taint. The difficulty of this route lies in aliasing: whether a sink argument is tainted depends on whether the field of the object it points to has been written with taint, which is inherently a pointer problem. After `a = b` execute `b.f = τ`, then `x = a.f`—whether x is tainted depends on whether a and b point to the same object; secondary propagation without alias awareness will either miss reports or produce spurious reports. By incorporating taint into pointer analysis and sharing the same PFG, the aliasing problem is automatically resolved by the underlying analysis—this is the reason the course chooses this route, and also the architecture of A8.

## Precision Discussion

### Relationship Between False Positives and Soundness

A points-to set is the union of “may point to” (may semantics); taint in a points-to set only indicates “may be tainted.” The taint flows reported by the analysis may therefore include propagation that never occurs at runtime; such reports are false positives.

The stance of security analysis is to prefer false positives: a false negative means a real vulnerability never enters the report, at the cost of a security incident; a false positive merely makes people review a few more alerts. This is consistent with the principle from Lecture 1: “be as precise as possible under the premise of ensuring soundness”—the taint analysis in this lecture is sound under the premises that “the configured sources/sinks are correct and difficult language features (Lecture 16) are not touched”: within the model, no taint flow will be missed. Note that these two premises themselves are also common sources of false negatives: if the source/sink configuration table misses one API, an entire class of vulnerabilities is silently let through.

### The Cost of Flow Insensitivity

The taint analysis in this course is built on flow-insensitive pointer analysis: the whole program shares one set of points-to sets, regardless of statement order. This reports a class of “time-reversal” false positives:

```text
sink(a);        // 使用在先：此刻 a 还是干净的
a = source();   // 产生在后
```

The analysis does not distinguish order; $pt(a)$ globally contains $\tau$, so it reports a taint flow whose source is after the sink—which cannot occur at runtime. Eliminating such false positives requires flow-sensitive propagation or flow-sensitive pointer analysis, significantly increasing overhead. A compromise is a hybrid architecture of "flow-insensitive pointer analysis + flow-sensitive taint tracking": use pointer information to support a taint analysis that advances in statement order, while remaining sensitive to aliasing.

### Sanitizer Modeling

Basic modeling of a sanitizer: the return value of `y = sanitize(x)` does not carry the taint coming from x—exclude the tainted objects in x's points-to set from y's points-to set. A more detailed configuration annotates the sanitizer with a "sanitization category": numeric validation only sanitizes numeric taint, escaping only sanitizes string-injection taint, and the configuration can be declared separately by vulnerability category.

Overly strong modeling introduces false negatives: treating a validation that only takes effect on one branch as unconditional sanitization is equivalent to also sanitizing the taint that still exists outside that branch. The common choice of tools is the conservative side: only sanitizers explicitly declared in the configuration table sanitize; unknown functions that "look like sanitization" are never sanitized—more false positives, no false negatives.

Append two lines to the program in the worked example (after l8):

```text
l11: c = sanitize(u);   // sanitizer：清洗
l12: sink(c);           // sink 检查点三
```

Model according to "the return value excludes the actual argument's taint": $pt(c) = pt(u) - \{\tau_2\} = \emptyset$, no alarm at l12—the candidate taint flow starting from l2 and passing through l5 to u is cut off at l11. Thus the report still has two entries ($\langle l2, l7\rangle$ and $\langle l2, l8\rangle$), and l12 no longer appears: the semantic effect of the sanitizer is to "short-circuit" the candidate taint flow. Conversely, if this sanitizer is missing from the configuration, l12 will have an extra false positive; if a function that should not count as a sanitizer is configured, there will be a false negative—the configuration table itself is part of the precision and soundness of taint analysis.

### Benefits of Context Sensitivity

Context-insensitive pointer analysis mixes all call instances of methods with the same name into one “big pot” (the motivation in Lecture 11), and taint analysis inherits this weakness as-is:

```text
l1: a = source();       // 污点 τ1
l2: x = wrap(a);        // 带污点的调用
l3: y = wrap("c");      // 干净的调用
l4: sink(y);            // y 真的干净吗？
```

When context-insensitive, the formal parameter p of wrap merges the points-to sets of the actual arguments of the two calls: $pt(p) = \{\tau_1\}$ (constants do not enter points-to sets, and the second call contributes an empty set); the return value ret also has only one copy, and $pt(\mathrm{ret}) = \{\tau_1\}$ flows to both x and y—l4 is reported as a taint flow, which is a false positive: y's value comes from a string constant and is clean at runtime. When context-sensitive (even k=1, distinguishing instances by call site), p and ret of the two instances l2 and l3 are independent, y keeps an empty points-to set, and the false positive disappears. The precision knob of taint analysis is the precision knob of pointer analysis; all conclusions from Lecture 12 about the benefits and costs of context sensitivity apply here as-is.

### Post-processing of Reports

Taint analysis outputs a list of “possible taint flows”; in industrial practice, a noise-reduction process follows: reports are ranked by source credibility, path length, and the number of sanitizers passed through; high-priority reports are manually reviewed, and low-priority reports are archived. The analyzer's responsibility is to make the candidate set small and accurate; the final decision rests with humans.

## Connection to Real Tools

Taint analysis is a core component of industrial security tools, and its form is largely similar to that in these notes:

- SpotBugs (formerly FindBugs): mainly bug patterns, and many of these patterns are essentially local taint checks, such as “hard-coded database passwords” and “unvalidated redirects”.
- Commercial analyzers such as Coverity and Fortify: use taint analysis as a common foundation for checkers, configure source/sink by vulnerability category, and output reports with paths.
- CodeQL (GitHub): imports code into a relational database and writes taint tracking as declarative queries—source, sink, and sanitizer are predicates in the query, and propagation paths are combinations of these predicates and transitive closure. Its way of working shares the same origin as Datalog in the next lecture.
- Android-oriented tools such as FlowDroid and IccTA: sources are system APIs (location, device identifiers, Intent data), sinks are network, SMS, and logs; in addition to within an App, propagation between components (Intent/IPC) must also be tracked.

The common skeleton shared by these tools and the implementation in this course: configuration-driven source/sink, alias-aware propagation, and argument checking at sinks. The differences mainly lie in the direction sensitivity and context sensitivity of propagation—that is, those engineering knobs discussed in Lecture 12. Another complementary route is dynamic taint tracking (e.g., TaintDroid): it labels data at runtime, with no false negatives outside execution and zero false positives on executed paths, but it only covers inputs actually executed; static taint covers all paths, at the cost of discounted precision.

The next lecture further translates the model of this lecture into Datalog rules: add a few rows to the fact tables, write four propagation rules, and sink checking is just a join—the Doop framework builds industrial-grade Java analysis exactly along this route.

## Summary and Self-Check

Key points review:

1. Security properties are divided into two categories by data flow direction: confidentiality prevents leaks, and integrity prevents injection; taint analysis unifies the two categories with the three elements source, sink, and sanitizer, outputting taint flows from source to sink.
2. The implementation in this course is “pointer analysis + taint objects”: source injects taint objects, they propagate along the PFG, and sink checks the points-to set of arguments; no new solving algorithm is added, and it is isomorphic to official assignment A8.
3. The worked example shows the complete journey of taint: assignment copy, store writing to a heap field, load reading from the heap, and arguments and return values going back and forth across calls; alias awareness comes from the underlying pointer analysis.
4. may semantics plus flow insensitivity bring false positives (including the “time reversal” type); security analysis would rather have false positives than false negatives; sanitizer only recognizes the configuration table, and unknown functions do not sanitize.
5. Beyond explicit flows there are implicit flows (propagation via control dependence); the implementation in this course does not track them, and in tools they are usually handled as a separate, stricter level.

Self-check questions:

1. Change l5 in the worked example to `v = new Buf(); u = v.f;` (no longer reading a field from b), and manually rerun steps 4 and 5: does u still carry taint? How many of the two taint flows remain?
2. Why should a taint object carry the location identifier of the source call site? If the report only says “the sink argument is tainted” without source information, what is the user missing?
3. Connecting with Lecture 12: if the implementation in this lecture were replaced with context-sensitive pointer analysis, how would calls to wrap be distinguished? Under what kind of program would this reduce false positives?

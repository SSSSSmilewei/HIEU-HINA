> This page is the in-site lecture note written by the HIANA Association for lecture 13, "Software Analysis Tools", of Nanjing University's Generative Software Engineering course, Fall 2026. The official notes © the Generative Software Engineering course group, Nanjing University (Yanyan Jiang, jyywiki.cn, CC BY-NC 4.0); this page is an unofficial digest prepared from the official course notes and lecture recordings, for internal, non-commercial study use within our university only, and must not be republished elsewhere. Technical terms and code examples correspond to the official materials; where they differ, the official originals prevail.

## Overview of this lecture

The previous lecture walked from testing to proving — invariants, state-machine models, model checking, proof assistants — all about "does the program meet its specification". This lecture changes the question: can software be used to improve the very making of software? For developers, the handiest road through the history of software engineering has always been building tools — version control, IDEs, compilers, languages, frameworks, debuggers — each changing what we can build.

But the foundation beneath the tools has not changed: a program is both a mathematical object with precise execution rules and a sample left by human activity. This lecture first restates that foundation — testing, analysis, and verification exploit it from different directions, while Rice's theorem rules out a universal decider, so every tool makes a trade-off; then it examines what each tool keeps and what it forgets; and finally it turns to a bolder view: treat programs as samples drawn from a probability distribution, hand policy to the model, and keep mechanism king.

## Improving the making of software, with software

Software is the information-world projection of physical-world processes: the intent in a person's mind, the spec written down, and the final implementation do not naturally agree, and what software engineering studies is how to cross these distances and turn "making software" into an engineering activity with methods and feedback. The Mythical Man-Month, architecture design, coding standards, and processes from waterfall to agile are all experience accumulated along this road.

Looking back at the history of building tools, it reads as a kind of "human RSI" (Recursive Self-Improvement): we do not merely do things — we improve how things are done, and then improve how to improve. This "self-improvement" never meant tools evolving by themselves; in the past it was mainly people who found the problems, designed the tools, and used them to gain stronger development capability.

In the AI era, part of this loop can be handed to agents: the retrieval scripts, failure reproducers, and experiment tools written during one task can become infrastructure for the next. What deserves asking is not only "can AI write this piece of code" but "can it turn this round of groping into a tool so the groping never repeats" — how feedback is obtained and how experience is retained decide whether the loop genuinely improves.

Before generative AI, traditional analysis tools were largely "mechanical": humans first had to turn intent into explicit rules, and only then could the tool execute; checkers answer whether a rule is satisfied, IDEs complete and rename along language structure, debuggers display execution state. These tools work around syntax or formal semantics, while "does this code serve the human's real purpose" usually still has to be answered by a human.

## Programs as mathematical objects

While making wishes to AI, do not forget the foundations of Computer Science. Given an execution semantics and the required environment conditions, a program's run can be described the way a step debugger does: the current state, the statement executed, the next state; when inputs, concurrency, and the external environment are involved, the corresponding choices enter the description. Precisely because execution follows definite rules can we study programs as mathematical objects.

Testing, analysis, and verification exploit this foundation from different directions: testing picks concrete inputs and judges the results against expected outputs or properties that should hold — the basis for judging right from wrong is usually called an oracle; analysis derives possible behavior from the code, for example tracking "the value always stays in some interval" instead of enumerating values; verification turns the spec into proof obligations, explaining why all relevant executions satisfy the property under the given assumptions.

But this is no reason to expect an algorithm that "verifies every program". Rice's theorem reveals the fundamental limit: for arbitrary programs there is no universal method that always terminates and correctly decides any given nontrivial semantic property — "nontrivial" meaning the property holds neither for all programs nor for none. This does not say a concrete program cannot be proven; it says no single algorithm can handle every case. A few lines of code can hold an extraordinarily hard mathematical proposition:

```python
# Does this loop ever call abort()? That is exactly Fermat's Last Theorem.
for a, b, c, n in all_positive_integer_tuples():
    if n > 2 and a**n + b**n == c**n:
        abort()
```

Assume the enumerator eventually reaches every positive integer 4-tuple and the arithmetic uses mathematical integers unconstrained by machine resources; then "abort is never executed" is exactly Fermat's Last Theorem. Today we know the proposition has a proof, yet this does not yield a decider for all similar problems. Engineering's answer: since there is no silver bullet, make trade-offs — restrict the programs, the properties, or the inputs; allow the tool to answer unknown; accept some false positives and false negatives. What matters is whether the trade-offs buy results useful to software engineering.

## What each tool keeps, and what it forgets

Type systems keep the types and structure of values, ruling out many illegal operations before execution; concrete values, call orders, and business requirements that ordinary types do not express still need other means. The project knowledge comes from declarations and annotations; a pass means one class of errors covered by the type system is excluded, and a failure usually localizes the type mismatch.

Linters look for suspicious code via syntax patterns and configured rules; they mechanize team conventions and common mistakes well, yet cannot upgrade "rule-compliant" into "business-correct", and a warning may not apply in the current context. Abstract interpretation describes program states with abstract values such as intervals and signs, replacing an enormous concrete state space with a computable approximation: if the analysis is sound — no behavior possible within the assumptions is missed — excluding dangerous states yields a guarantee; the cost is that the approximation may count in behaviors that never happen, producing false positives.

Execution-based tools make a different trade-off. Unit tests keep chosen inputs and expected outputs: a pass means those cases show no regression, a failure leaves a concrete example. Fuzzing generates or mutates inputs automatically, working with runtime detectors such as sanitizers to find crashes and out-of-bounds accesses; it depends on the test entry, the input format, and the environment — behavior never executed gains no guarantee, and unencoded business intent never becomes an oracle; one of its most valuable products is a trigger input that can be run again and again.

Property-based testing moves attention from a set of prescribed answers to a general property — for example, encoding legal data and then decoding it should restore the original. Generators decide which inputs the test can see; properties decide which bugs it can recognize; on failure the tool can shrink the input, leaving a counterexample that is easier to understand. Extensive sampling builds confidence, but it does not exhaust the input domain.

When an independent reference answer is hard to obtain, there are differential testing and metamorphic testing: the former compares the results of multiple implementations; the latter checks whether outputs still satisfy the expected relation after the input is transformed. The former needs a trustworthy reference relation, the latter needs correct transformation properties. Mutual consistency is evidence, but multiple implementations may also share the same bug; on disagreement, one still has to judge who exactly is wrong.

Model checking represents the system as a finite-state model and checks all relevant behavior within the model, producing a counterexample trace on failure — the guarantee belongs to the model, and the data and implementation details it omits need separate explanation. Symbolic execution replaces concrete inputs with symbolic values, accumulates constraints along paths, and searches for trigger inputs satisfying them; unexplored paths and simplified environments still form the boundary. Theorem proving establishes logical guarantees under explicit specifications and assumptions, but the distance between a formal spec and the real requirement does not vanish when the proof is done; an unfinished proof goal does not necessarily mean the program has a bug — it may only lack a lemma, a model, or the right proof method.

So when you see a green checkmark, ask what exactly it bought; when you see a red alert, ask what exactly it left behind — a reproducible input, a counterexample trace, and an unfinished proof goal are different kinds of evidence and dictate different next steps. Together these tools make software that looked like a "complete black box" observable, questionable, and improvable. The teacher jokes that the sight of inconsistent indentation, stray spaces, and a pile of unmanaged generated files raises blood pressure, because they increase confidence that "the maintainer cannot write code" — if even the basic tools are not used well, it is hard to believe more sophisticated quality assurance is in place; engineering habits themselves constantly emit signals.

## Programs as samples from a probability distribution: policy to the model, mechanism still king

The basic assumption of traditional tools is that humans write the rules first and the tool follows. We can replace some component with AI — pick better test inputs, rank alerts better — but there is a bolder view: treat software itself as a result sampled from some probability distribution. This does not mean the next instruction of a deterministic program suddenly becomes random; it says code is produced under some requirements, context, and habits, and therefore carries clues about that background — a program is both an object of formal execution and a sample of human activity.

First look at two anonymous snippets: judged by the expressions alone, one cannot tell which meets the requirement — both could be correct under some spec. Restore the names and constants (the function is called can_watch_huang_guo_tv, and foo and bar become inside and age), and suddenly the Boolean operations connect to the human world: the first admits visitors outside China aged 18 or above, the second admits visitors inside China aged 18 or below — both the region condition and the direction of the age comparison deserve questioning; even without knowing the platform's real policy, we already know what to verify. The snippet below treats the program as data: parse it, walk it, reduce it to a Boolean shape —

```python
import ast

# A program is data: parse it and reduce it to a boolean shape.
def shape(node):
    if isinstance(node, ast.BoolOp):
        return [shape(v) for v in node.values]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return ["not", shape(node.operand)]
    return "leaf"

anon = "def f(x): return not x.foo(c1) and x.bar >= c2"
anon_flipped = "def f(x): return x.foo(c1) and x.bar <= c2"
named = "def can_watch_huang_guo_tv(v): return not v.inside('China') and v.age >= 18"

print(shape(ast.parse(anon).body[0].body[0].value))          # [['not', 'leaf'], 'leaf']
print(shape(ast.parse(anon_flipped).body[0].body[0].value))  # ['leaf', 'leaf']
print(shape(ast.parse(named).body[0].body[0].value))         # same shape as anon
```

Two programs with the same shape mean completely different things: the intent is not in the syntax tree but in the human context that names reconnect it to. Names provide clues to intent, yet they do not automatically become the authoritative source of requirements; the point of the example is not to announce which access policy the platform adopts, but to show how formal structure acquires meaning people can understand and question once reconnected to context. What we want to check: once an execution trace of the formal world is "translated back into the human world", does the behavior conform to intent and spec? Call this goal informal verification — "verification" names the task we hope to accomplish, not a guarantee already backed by mathematical proof. For example, if the model suspects the age condition is reversed, one can construct visitors of different ages and regions, run the code, record who is admitted and who is rejected, and compare those concrete behaviors against the requirements — "I feel this is wrong" then becomes concrete inputs, execution evidence, and an intention that needs clarifying.

The teacher captured the shift in a rewritten slogan: **Heuristics is dead, Policy is Heuristics, LLM is Policy, Mechanism is King.** Heuristics are rules of thumb, Policy is the strategy of what to do, Mechanism is what makes things executable: the heuristic know-how once hard-coded into tools can now go to the model — the model decides where to look, what to ask, and how to interpret observations; the tool must provide reliable observation, execution, control, and replay. The slogan by no means says heuristic algorithms have all vanished; it stresses that the research question changes: merely bolting an LLM onto an old tool to nudge a metric probably underuses the new capability; the more worthwhile question is whether tools can, for the first time, check the things that are "hard to write as rules, but known wrong to humans".

One early direction cited in the lecture mines large volumes of system logs for patterns of normal operation, then looks for anomalous behavior deviating from those patterns — suspicious spots can be found in running records without hand-writing complete rules for every failure mode; still, rare does not mean wrong, common does not mean compliant, and anomaly signals still need interpretation. One step further: if every statement left a log, could a kind of informal semantics for human understanding be recovered from traces, explaining "why was this user request never properly handled"? Whether logs suffice and how explanations are verified remain open problems.

The same shift reaches software views: debuggers need not show only variable names and hexadecimal addresses — the direction embodied by the DDD graphical debugger projects data structures into graphs a human can browse and explore; today the model can organize views by task: trace the states a request passes through, explain relations between objects, and highlight the changes that actually matter. The model chooses the presentation; the underlying mechanism provides the real state and lets a person return to the evidence.

Along this line, "no doc" may gain a new meaning: structure and behavior reliably extractable from code can be explained on demand, without always maintaining a copy that easily rots; what genuinely needs long-term recording is the information code cannot yield — why this requirement was chosen, why the alternative was abandoned, where a seemingly odd constraint came from. Models can help read code, but cannot reliably back-infer all the historical reasons from the result.

## Summary and practice

Software generation faces three interrelated yet distinct goals: syntactically correct, semantically correct, and natural to read. Syntax-directed search constrains the structure of candidate programs; language models excel at generating code that looks human-written. But compiling and reading smoothly does not mean we got what we wanted — semantic correctness always needs a reference: relative to which requirement and which spec, exactly? The lecture's judgment: to a degree one can keep trying, failing, and calling more tools to diagnose and repair, but the process can be quite inefficient, and what it leans on is still the software engineering experience accumulated by human engineers; AI organizing it into an automatic loop does not mean the difficulties behind that experience have disappeared.

Watch especially for architectural failure: a patch that makes the current tests pass may also add new coupling; the next change must understand more exceptions, run more validation, and apply more patches, until the system sinks into an unmaintainable swamp — a single successful fix and the capacity for sustained evolution are two different qualities. So feedback must cover not only today's functionality but also the cost of tomorrow's changes: a tool idea worth trying is having an agent rehearse a plausible requirement change on an isolated branch, observing which modules the change touches and which assumptions it breaks — the rehearsal does not automatically prove the architecture good, but it turns "this will be hard to change later" into discussable evidence.

Building the next generation of software engineering tools means holding on to both worlds: the determinism checkable when programs are mathematical objects, and the context carried when programs are artifacts of human activity; let models raise meaningful doubts, let tools turn doubts into executable, verifiable feedback, and let that feedback improve the next round of development — that is what keeps "software improving software" moving forward. The next lecture, "Software Release and Operations", turns to the world after delivery: shipping it reliably, running it, and keeping it visible. Finish this entry's practice problems before moving on.

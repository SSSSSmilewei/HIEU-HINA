> This page is the in-site lecture note written by the HIANA Association for lecture 5, "Where Software Engineering Came From", of Nanjing University's Generative Software Engineering course, Fall 2026. The official notes © the Generative Software Engineering course group, Nanjing University (Yanyan Jiang, jyywiki.cn, CC BY-NC 4.0); this page is an unofficial digest prepared from the official course notes and lecture recordings, for internal, non-commercial study use within our university only, and must not be republished elsewhere. Technical terms and code examples correspond to the official materials; where they differ, the official originals prevail.

## Overview of this lecture

The previous two lectures treated software as a combination of intent, specification, and implementation, and used version management to preserve their evolution. This one goes back to an earlier question: starting from an empty project and one vague requirement, how do we ever get a system that truly works? Today the natural answer is "let AI generate a prototype and see" — the Office Assistant demonstrated in class came straight out of GLM-5.3. But software engineering did not begin that way; understanding where it came from lets us judge, once code becomes cheap, which difficulties disappear and which merely move somewhere else.

## The ever-moving capability boundary

The lecture first looks at the ever-moving capability boundary. The Jev demo showed another mode of interaction: reacting quickly to what is in front of you without first composing a full analysis in your head — reminiscent of human System I; the question worth pressing is whether real-time decisions must go through the token-by-token generation we have grown used to. In an interview, Noam Brown described taste as "the intuition about what to do next": when AI can complete 90% of a person's work, attention shifts to the remaining 10% — yet Brown predicts that within another generation or two of models, they will surpass him at that judgment too. Do not mistake today's model weaknesses for humanity's permanent advantages.

A related question is whether a capability can obtain reliable feedback: choosing research directions or clarifying requirements looks harder to evaluate than writing programs, but feedback that arrives later, costs more, and is noisier is still an engineering problem. Richard Sutton's The Bitter Lesson supplies the backdrop: general methods that keep absorbing more compute tend to beat methods that depend on hand-coded domain knowledge. From this the lecture proposes "data distribution engineering": what matters is not only how much data is collected, but which experiences are encountered at which stage, in what proportion and order. And whether the recursive self-improvement (RSI) loop — discover domains, build feedback, gain abilities, improve the next round of training — can keep turning depends on each round delivering independently verified net gains.

## Where the software crisis came from

Back in the 1960s software was brand new: programming tools were immature, programmers were expensive, and the hardware usually even more so; being good at programming did not mean understanding the client's business, and what software companies took on was translating intent into working systems — the gap between Intent, Spec, and Impl existed from day one. Requirements were also deeply custom: schools running the same "course selection system" could differ completely in rules and responsibilities. Expectations of computers ran high — the "school of tomorrow" depicted in Boys' Life in 1968 still reads familiar, though between "teaching students according to their aptitude" and a working system lie many decisions. As ambitions grew, schedule, cost, quality, and maintenance grew ever harder to control; these problems came to be called the software crisis, and faster machines did not end it — they just invited larger, more demanding systems.

In his 1972 Turing Award lecture The Humble Programmer, Dijkstra recalled that at his marriage registration in 1957, "programmer" was not yet accepted as a profession and he wrote "theoretical physicist". The 1968 NATO Software Engineering Conference brought engineering's theoretical foundations and practical discipline into software production, and the very name "software engineering" carried a challenge: can software be developed and maintained in an organized, evidence-based way, instead of depending on a few masters?

The Apollo software is a concrete entry point into these challenges, with Margaret Hamilton as its emblem: the flight software had to meet not just "the algorithm is right" but limited storage, strict timing, and what the system should still do when something goes wrong. During Apollo 11's descent the 1201 and 1202 program alarms fired; after running short of resources the system reinitialized itself and recovered the critical tasks so engine control could continue — and because the recovery had been extensively tested, the ground dared to go on. Taking resources, exceptions, recovery, and human operation into account together is what building a deliverable system means. Software engineering studies how, under cost and time constraints, to turn human intent into systems that work and can be maintained.

## What Royce was really worried about

Winston Royce published Managing the Development of Large Software Systems in 1970, with a blunt core question: how to deliver large software on time and within budget. The paper drew the phase diagram later attached to the "waterfall model": analyze requirements first, then design, code, test, and finally operate. But remembering only the diagram reads the paper backwards — Royce immediately warned that simply proceeding this way carries great risk and invites failure.

The process hides an optimistic assumption: rework happens mainly between adjacent phases, so the schedule still looks controllable. Yet what testing exposes is often not a local error. Royce's sharpest observation: constraints such as runtime and storage are often first truly "experienced" at the testing stage, having only been "analyzed" before, and analysis cannot always predict what a complex system will do at run time. A mathematically correct control algorithm may still miss its control cycle; the algorithm must be replaced and tasks re-partitioned, and the problem travels from testing all the way back to design and requirements, redoing work built on old assumptions. One of his recommendations was "do it twice": before formal delivery, build a pilot system to meet the most dangerous uncertainties early — close to the logic of the MVP, except that the pilot cares especially about the technical and operational risks of large systems, while agile development repeats short cycles of implementation, feedback, and adjustment.

## Reading the development process as data dependencies

The lecture offers another way to read the phase diagram: as a data-dependency graph. Design must consume information from the requirements, or it drifts along its own imagination; implementation depends on design and specification, or different modules talk past each other; running tests requires the actual implementation, and judging the results requires requirements or specification as the basis; after delivery, operation and maintenance keep producing new facts that drive the next round of change. These dependencies are real, yet they mandate neither writing all requirements at once nor visiting each phase only once.

```python
# The phase diagram read as a data-dependency graph, not a schedule.
design  = analyze(requirements)           # design consumes the requirements
impl    = realize(design, spec)           # code consumes design and spec
verdict = test(impl, spec)                # testing consumes code AND spec
evolve  = operate_and_maintain(verdict)   # field use feeds the next round
```

Test-driven development (TDD) further reminds us to separate two kinds of work: writing down the expected behavior, and executing the program to check it — the former can exist before any implementation. Writing a test first is often clarifying the requirement: what should empty input return, does a duplicated request count once? A useful question when comparing development methods: when does the key feedback arrive, and how much work has already been built on untested assumptions by then? Prototypes, MVPs, and short iterations all reorder work and contain the blast radius of wrong assumptions.

Expressions and tools earn their keep by forcing out questions that are easy to miss. A shop says "students get a discount, and there is a discount over a threshold" — laying the conditions into a decision table forces the answer to whether the two discounts stack; QuickCheck-style property-based testing has us state what a whole class of inputs must satisfy, then generate inputs hunting for counterexamples. Design by contract goes further: Bertrand Meyer argued that both sides of a call should make their responsibilities explicit — preconditions state what the caller must guarantee, postconditions what the implementer guarantees in return, and class invariants what must hold in stable states. Take an account that must never be overdrawn:

```eiffel
-- An account that must never be overdrawn: the contract of withdraw.
withdraw (amount: INTEGER)
    require
        positive_amount: amount > 0
        sufficient_balance: amount <= balance
    do
        balance := balance - amount
    ensure
        balance_decreased: balance = old balance - amount
    end
```

As long as the precondition holds, the caller has the right to rely on the postcondition; if the product requires "insufficient balance" as a normal business outcome, the contract should be designed accordingly instead of dodging the business requirement with "the caller shouldn't call this way". Once conditions live in the language, tools can check violations at run time, even statically verify whether an implementation meets its specification. UML, in turn, tries to give object-oriented systems a shared vocabulary of model elements, notations, and semantics, so requirements and design can be discussed accurately before code exists; read it with the question "which intentions must be pinned down, which may stay open", and disputes like whether clicking "Pay" twice counts as one authorization or two only get forced out.

## Summary and practice

This also explains why classics are worth rereading: textbooks perform lossy compression on knowledge, and if only Royce's phase diagram survives while the criticism right after it is dropped, what you learn can be the opposite of the original. AI lowers the cost of finding and chaining primary sources; restore the context, and we can tell which practices depended on the tools of their day and which insights still hold. The threads of this lecture: capability boundaries keep moving — never mistake today's shortcomings for permanent advantages; software engineering began as the sustained effort to turn intent into working systems; and when comparing methods, ask when the key feedback arrives. The next lecture, "Requirements and Architecture (1)", moves to the next question: what exactly should we build, and how should the system be organized to survive the next change?

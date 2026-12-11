> This page is the in-site lecture note written by the HIANA Association for lecture 12, "Software Quality Assurance (2)", of Nanjing University's Generative Software Engineering course, Fall 2026. The official notes © the Generative Software Engineering course group, Nanjing University (Yanyan Jiang, jyywiki.cn, CC BY-NC 4.0); this page is an unofficial digest prepared from the official course notes and lecture recordings, for internal, non-commercial study use within our university only, and must not be republished elsewhere. Technical terms and code examples correspond to the official materials; where they differ, the official originals prevail.

## Overview of this lecture

The previous lecture discussed the distance between specification and implementation: a fault in the program does not mean this run necessarily enters an error state, and entering an error state does not mean the user immediately sees a failure. Tests trigger hidden faults and surface errors early, but testing can reveal the existence of bugs while usually proving nothing about their absence — after ten thousand inputs, the ten-thousand-and-first may still slip through. This lecture advances along two threads: doing testing well ultimately depends on architecture and the ingenuity of experimental design; and proving programs correct the way one proves mathematical theorems — from invariants and state-machine models all the way to fully machine-checked proofs and proof assistants.

## Behind testing, there is still architecture

Ask an agent to add multi-level tests to a project, and it readily hands over a "reasonable" directory: unit/, module/, and system/ under tests/, plus a justfile as the entry point. That is a fine starting point, but when a new kind of test needs a virtual machine, how many places must change — the directory, the docs, the CI configuration, the runner scripts? If the testing strategy is written out in four places, sooner or later the documentation will say a test runs while CI does not run it. A different approach: keep one table in docs/testing.md as the Single Source of Truth for the testing strategy.

| Scope | Level | Runner | Args | Metadata |
| --- | --- | --- | --- | --- |
| crates/* | unit | cargo-test | --workspace | fast |
| packages/* | unit | bun-test |  | fast |
| tests/modules/* | module | script |  | isolated |
| tests/system/* | system | qemu-test |  | requires-vm |

In this table, Scope records the directories covered, Level the test level, Runner and Args how to execute, and Metadata flags such as "runs fast", "needs isolation", or "requires a VM"; humans read it, agents maintain it, the executor parses it into an execution plan, and CI checks its consistency with the repository — machine-readable and human-readable need not live in two separate files. The key is the two-way check between Registry and Repository: not only must the paths in the table still exist, the repository must also be scanned independently to confirm that newly added tests are registered; otherwise, if the executor walks only the paths named in the table, a whole patch of unregistered tests silently disappears while CI stays green.

The agent's limitation is concrete here: it is good at completing a familiar organizational pattern, yet it will not spontaneously redesign where information lives and how it is fed back. Closing the gap is not a matter of saying "please be smarter", but of turning constraints into objects the agent can see and check: every new test must be registered, a repository-versus-registry consistency check must run, and any omission must produce an explicit failure. Human architectural judgment thereby becomes a mechanism the agent can keep maintaining.

## From running programs to proving them: one invariant beats countless runs

The wish to prove programs correct is nearly as old as computing itself: in 1949 Turing discussed how to check a large routine; in the 1960s McCarthy proposed that the proofs themselves should be checked by a computer; in 1967 Floyd placed assertions on control flow, and in 1969 Hoare gave program reasoning its axiomatic framework. Together they point to a bold idea: program execution follows definite rules, so properties of programs can become objects of deductive reasoning. The Hoare triple writes the question as:

$$\{P\}\ C\ \{Q\}$$

where $P$ is the precondition, $C$ the program, and $Q$ the postcondition: starting from a state satisfying $P$ and executing $C$, if the execution terminates, the final state satisfies $Q$ — for example, on mathematical integers, executing $x := x + 1$ from $x = 4$ yields $x = 5$, while real machine integers must fold rules such as overflow into the semantics. The "if it terminates" cannot be quietly dropped: partial correctness says the result is right when the program ends, and total correctness additionally requires proving that it does end — a sorting routine that never returns cannot count as implementing the sort just because it never returns a wrong result.

A loop may run arbitrarily many times — how do we prove anything about it in finite space? The standard move is to find an invariant: a proposition that holds before the loop and still holds after every execution of the body. Let the loop condition be $B$, the body $C$, and the invariant $I$; the proof splits into three steps:

$$\mathit{init} \Rightarrow I \qquad \{I \wedge B\}\ C\ \{I\} \qquad I \wedge \neg B \Rightarrow \mathit{goal}$$

Instead of enumerating the loop round by round, we have found one rule that runs through arbitrarily many rounds. Consider the classroom vote: given that some option receives strictly more than half the votes, how do we find it with just one candidate and one counter? The core of the Boyer–Moore majority vote algorithm is remarkably short:

```python
# Boyer-Moore majority vote: find the option with strictly more than half the votes.
candidate, cnt = None, 0
for vote in votes:
    if cnt == 0:
        candidate = vote
    if vote == candidate:
        cnt += 1
    else:
        cnt -= 1
```

It looks almost magical: increment on a matching vote, decrement otherwise, swap candidates when the count hits zero — and clearly cnt is not the candidate's true vote count. The real invariant is: all the votes read so far can be split into pairs of differing options, plus cnt leftover votes all cast for the candidate. With no votes read, the proposition holds; a vote matching the candidate joins the leftovers, a differing vote pairs with one leftover, and when no leftovers remain the new vote itself becomes the new candidate. Every step preserves the decomposition.

Now bring in the property of a strict majority: when an option's votes strictly exceed the sum of all others, deleting one pair of differing votes cannot erase its advantage — the pair contains at most one majority vote; if it contains one, each side loses a vote, and if none, the advantage actually grows. After all differing pairs cancel, the strict majority must remain, and by the invariant all leftover votes belong to the candidate — it is the answer. The premise of a strict majority matters: without it, the first pass only nominates a candidate, and a second pass must count whether it truly exceeds half — with votes A, B, and C, the survivor is C, which is not a majority. The proof tells us not only why the code is correct but exactly under what condition it is correct; extending the same proof work to complex pointers, memory allocators, or a whole operating system quickly exceeds what an ordinary project can bear.

## Everything is a state machine: models, paths, and full proofs

If hand-crafting logical proofs is too hard, there is another angle: a program just is a state machine. The state comprises the variables, the memory, and where each thread is; executing one step is a transition from one state to another, and the operational semantics of a programming language is precisely a description of such transition rules. For a finite-state model, start from the initial state and keep adding every possible successor until no new state appears; if every reachable state satisfies the safety property, the proof on this model is complete. That is the most intuitive starting point of model checking: proof by exhaustive enumeration.

The concurrent counter from the previous lecture becomes a very small model: sum is an atomic integer initialized to 0, two threads each run the loop below once (N = 1), and atomic reads and writes follow sequential-consistency semantics —

```c
// Two threads each run this once (N = 1); afterwards we expect sum == 2.
void T_sum() {
    for (int i = 0; i < N; i++) {
        int t = atomic_load(&sum);
        t++;
        atomic_store(&sum, t);
    }
}
```

Our requirement is sum == 2 after both threads finish, yet there is an execution in which A reads 0 and B also reads 0; both compute 1 into their local variables and write 1 back one after the other, so the final result is 1. A model checker systematically explores these interleavings and produces a trace leading to the bad state; fixes include making the increment an atomic read-modify-write, or guarding the whole sequence with a lock, after which the property should be re-checked against the repaired transition rules. This small model does not incidentally prove every property for any number of threads and iterations — it answers exactly the model question we hand it.

Why does full enumeration count as proof while a few more test runs usually do not? The difference is whether all permitted behaviors are covered. Let $R$ be the set of states discovered by the exploration: it contains the initial state and is closed under transitions, so "all reachable states are in $R$" is itself an inductive invariant — as long as $R$ contains no bad state, no bad state is reachable. The trouble is state explosion: combined state counts can grow exponentially, so much of model checking's progress lies in changing how states are represented and searched — symbolic model checking uses Boolean formulas and binary decision diagrams to represent whole sets of states; bounded model checking encodes "does some execution fail within a bounded number of steps" as SAT, where a solution yields a counterexample but no solution within the bound does not automatically generalize to arbitrary lengths; the title of the classic paper Symbolic Model Checking: 10²⁰ States and Beyond shows the power of changing the representation. Another direction lets search help discover proofs — adding necessary details, and incrementally generating inductive lemmas to exclude whole classes of unreachable bad states — so the invariant once painfully produced by the programmer can itself become the output of an algorithm.

People never gave up on bringing proofs into real software; they chose different entry points. TLA+ starts from models: take transaction commit — first describe the participant states, the messages, and the allowed transitions, then check whether the contradictory outcome of one committed and one aborted participant can occur; the model omits implementation details such as network libraries and log formats for now, so attention concentrates on the protocol itself. But why does a correct simplified model say anything about the real system? The bridge is refinement: an account of how the concrete system's behavior corresponds to the abstract model — one concrete step may correspond to one model step, or merely to a "stutter" in which the abstract state is unchanged, and overall the relation being proved must be preserved; proving the model does not automatically build this bridge. KLEE starts from program paths: symbolic execution keeps inputs symbolic and adds each branch condition to the path constraint — for example, a function returning 0, −1, and 1 on $x = 0$, $x < 0$, and everything else splits all inputs by execution path into the zero, negative, and positive classes, one symbolic path standing for an entire class of inputs. Let the current path constraint be $PC$ and the desired property $P$; ask the solver whether $PC \wedge \neg P$ has a solution: if yes, an input exists that violates the property along this path; if no, the path is safe under this semantics and these constraints. Loops, path counts, and the external environment still limit the search.

Still others chose to prove real foundational software outright. CompCert proves that compilation preserves program semantics; the 2009 paper reports roughly 3 person-years and 42,000 lines of Coq, 76% of it proof. seL4 proves that the kernel's C implementation meets its abstract specification; the first completion took about 25 person-years across design, documentation, implementation, and verification, with roughly 200,000 lines of proof scripts. Why pay this price for a compiler and a kernel? Because they are foundations many programs share: one compiler bug can destroy properties painstakingly proven at higher levels, and one kernel bug can affect the whole system; the cost is steep, yet it can be repaid at every compile and every system call. Crazy things still get done — and are remembered by history.

## Proof assistants: propositions as types, proofs as programs

To see why AI might change the cost of proofs, look first at proof assistants. Proofs written in class routinely skip "obvious" steps, and a grader may be fooled by something that merely looks like a proof; a proof assistant makes the workbench unforgiving: one side lists what is known, the other what remains to be proved, and only permitted rules may change the proof state — rewrite the goal with a known equation, apply a theorem to split "prove the conclusion" into "prove the premises first", or cite and close the goal when it is already a known fact. Typing "obviously true" buys no indulgence from the machine.

A few basic moves, in conceptual pseudo-commands — not Lean syntax to copy and run.

- To prove "some student scored full marks", $\exists x.\, P(x)$: first choose A — pick a concrete student — then prove $P(A)$; naming the student is not enough, you must also produce the evidence of the full mark.
- To prove "every student passed", $\forall x.\, P(x)$: first intro x — take an arbitrary student — then prove $P(x)$; "arbitrary" means you may not quietly assume the class's top student.
- To prove the implication $P(x) \Rightarrow Q(x)$ in "every student recommended for graduate school passed": first intro h, add $P(x)$ to the known side, and prove $Q(x)$ under that assumption.
- To prove $\forall n \in \mathbb{N}.\, P(n)$: use induction n, splitting into the base case $P(0)$ and the inductive step from $P(n)$ to $P(n+1)$.

A proof thereby becomes a chain of operations with explicit inputs, outputs, and validity conditions. Complex tactics can search for steps on our behalf, and AI can try generating these operations, but the proof object ultimately constructed must still be checked by the assistant's kernel — tactics are themselves a dedicated language for constructing proofs. Such feedback is extremely useful to agents: instead of repeatedly asking another model "do you think my proof is right", the agent runs the checker, sees which goal is unfinished or which type mismatches, and revises; creating proofs is hard, while checking a clearly written one can be far more mechanical.

The Curry–Howard correspondence further connects the workbench with programming: propositions correspond to types, and proofs to objects of those types. Proving $P \Rightarrow Q$ is like constructing a function $f: P \to Q$; the simplest case, $P \Rightarrow P$, corresponds to the identity `(x: P) => x` — the input already has type $P$, return it as is. An existence proof packs witness and evidence together: pick student A, provide $p: P(A)$, and you have $[A, p]$ — who satisfies the condition, together with the proof that they do. An inductive proof is a recursive program: base gives a proof of $P(0)$, step turns a proof of $P(k)$ into one of $P(k+1)$, and recursing on any natural number n constructs a proof of $P(n)$. The return type depends on the input n, so this is not ordinary JavaScript, and the recursion needs a termination argument — each call decreases a natural number until it reaches 0; otherwise the whole correspondence collapses.

From this angle, many logical operations become type gymnastics: find a construction that makes the required type inhabited. AI is good at generating and modifying programs, proof assistants supply strict feedback, and the two naturally meet. Why not learn this earlier? The teacher jokes: "because your teacher can't do it, and is too old to learn." With AI's help, perhaps even primary-school students can set a small goal, have AI demonstrate, watch how each step changes the knowns and the goal, and build understanding gradually through such interaction.

## Summary and practice

Three threads run through this lecture. First, behind testing stands architecture: write the testing strategy as one registry shared by humans and machines, keep the two-way check between repository and registry, and architectural judgment becomes a mechanism agents can keep maintaining. Second, proving programs has several entrances: an invariant carries one rule through arbitrarily many loop rounds; state-machine models approach complete behavior through enumeration and symbolic search; paths and full proofs carry the guarantees all the way to compilers and kernels. Third, proof assistants turn proving into a chain of operations with explicit validity conditions, and propositions as types, proofs as programs, connect "generating programs" with "checking proofs".

What happens once proofs get cheaper? The teacher's unfinished PhD thesis left behind a conjecture; after pushing it forward again with models, the mood of retelling it became "good news, no disgrace in old age; bad news, even proof is starting to become a tax". The lecture also had models review the work's publication prospects: GPT-6 said "PODC Yes" and Claude Opus 5.5 said "PODC borderline"; yet the experience of posing problems and the confidence to judge what a result leads to still come from training in Computer Science. The shift has research behind it: Anthropic and Theorem report using models to prove safety properties at the RISC-V assembly level for over a hundred open-source repositories — work once too costly in human effort to scale is gaining a new route.

Afterwards, guard against "proving nothing at all": making every operation "stay put" keeps the account balance non-negative while never implementing the transfer; smuggling the statement-to-be-proved into the premises makes the derivation airtight while the original question goes unanswered — formalizations themselves can be executed and tested, and running the spec on familiar examples or constructing counterexamples for wrong implementations are both ways to check. The shape of delivery may change too: ship the code together with a proof that it satisfies a policy, and let the receiver check it before accepting — proof-carrying code, which Necula and Lee already used in 1996 to admit safe kernel extensions, winning OSDI's best-paper award; thirty years on, if AI makes constructing proofs cheap, this architecture may become real at a much larger scale.

Of course, there is no Silver Bullet: "all array accesses are within legal bounds" is a rule that can be applied repeatedly and suits verification systems well, while "I want a registrar's system that satisfies the leadership" cannot be formalized directly — some intent takes shape only after experiencing a prototype. So the question keeps moving forward: from whether the implementation meets the spec, to whether the spec meets the intent; testing, prototyping, and human feedback do not lose their role — they too help us decide what is worth proving. The next lecture, "Software Analysis Tools", turns the camera toward the tools themselves: what each tool keeps, what it forgets, and how a program is both a mathematical object and a sample of human activity. Finish this entry's practice problems before moving on.

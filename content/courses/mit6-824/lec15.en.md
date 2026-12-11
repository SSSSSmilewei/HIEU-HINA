# Lecture 15: Verification of Distributed Systems (IronFleet)

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

This lecture has no public recording; please rely on the notes and the paper.

## Why Verification?

Start with a claim you have probably made by now: "my Raft labs are bug-free, because (1) I
passed all the test cases, and (2) the Raft thesis has proofs." Is that convincing? No.

Tests are incomplete. The space of possible interleavings, message orderings, and failure
timings is combinatorially huge, and the tests explore only a tiny fraction of it. A bug can
hide anywhere in the untested part — that is the normal situation for a distributed system,
not the exception.

A proof could be wrong. The Raft proof is written by hand, and hand proofs have bugs too; a
missing case in an informal argument is exactly the kind of thing the argument was supposed
to rule out.

And the proof is not about the code. It argues about an idealized protocol, while your
implementation is real Go, full of details — reboots, goroutines, RPC stubs, index
arithmetic — that the proof never mentions.

It would be nice if there were another way to be sure. Today's lecture is about that other
way: mechanized formal verification. IronFleet is formal verification for distributed
systems — a methodology and a toolchain for proving that an implementation actually
implements its specification, with a machine checking every step of the proof.

Why spend a lecture on this? Think about all the papers you have read in this course and all
the "what-if" questions they raised: what if this message is duplicated, what if a
candidate's votes straddle a partition, what if a coordinator dies half-way through a
commit?

This lecture is both an answer to "how to reason about those systems", and it might also
help you understand more deeply why distributed systems are tricky to reason about. By the
end of studying this paper, the goal is to know the fundamental distributed-systems
verification techniques.

## Basic Mechanized Verification

The basic picture of mechanized verification has four ingredients:

- Implementation — the code that will actually run.
- Specification — the definition of what the system should provide. Trusted: it is the standard everything else is measured against, so it must be written and read with care.
- Proof — the steps for showing that the spec is satisfied. Untrusted: nobody has to believe it.
- Proof checker — the tool that reads the spec, the proof, and the implementation, and outputs "yes" or "no". Trusted: its judgment is the final word.

The TCB (trusted computing base) includes the spec and the verifier. Everything else — the
implementation, the proof — is checked rather than believed.

The pleasant property of this arrangement is that the proof itself does not have to be
trusted: if a proof step is wrong, the checker rejects it. An enormous artifact — the proof
— is thereby moved out of the trusted set; what remains to trust is small: the spec says
what you actually want, and the checker is a small, well-scrutinized tool.

A "yes" from the checker means something strong: for every possible execution of the
implementation — every interleaving, every failure pattern — the spec's requirements hold.
That is a much stronger statement than any test suite can make.

## Hoare Logic

The demo part of the lecture uses Hoare logic. The ingredients:

- A precondition says what must hold when a piece of code starts.
- A postcondition says what must hold when it finishes.
- Assertions state facts at intermediate points.
- A loop invariant is a fact that must hold on every iteration of a loop.

An SMT solver (for example Z3) does the actual reasoning — the developer writes annotations,
and the solver proves them for all possible inputs. This is ordinary single-threaded,
imperative code verification, and it is the machinery IronFleet builds on.

For a sort function we supply the spec (pre- and post-conditions) and the invariant. If we
then introduce a bug in the code, Dafny verification fails: the solver finds executions for
which the annotations are violated. Dafny can also compile the verified code, so what you
proved is what you run.

The lesson: the specification is trusted. Everything the verifier certifies is relative to
the spec, so a wrong spec means a wrong system, verified or not. (Further topics: weakest
preconditions, separation logic.)

But what about distributed systems? Hoare logic talks about one program on one machine —
where do networks, replicas, and concurrency fit in?

## The sort.dfy Demo Example

This is the Dafny example from the notes — an insertion sort, verified. The `sorted`
predicate defines what "sorted" means for a sequence: every earlier element is no greater
than every later one.

`pivoted` is the helper predicate for the inner loop: every element up to position p is no
greater than every element after it.

```dafny
predicate sorted(s: seq<int>) {
  forall i, j :: 0 <= i < j < |s| ==> s[i] <= s[j]
}

predicate pivoted(s: seq<int>, p: int) {
  forall i, j :: 0 <= i <= p < j < |s| ==> s[i] <= s[j]
}

method insertion_sort(a: array<int>)
  modifies a
  ensures sorted(a[..])
  ensures multiset(a[..]) == multiset(old(a[..]))
{
  var i := 1;
  while i < a.Length
    invariant 1 <= i
    invariant sorted(a[..(if i < a.Length then i else a.Length)])
    invariant multiset(a[..]) == multiset(old(a[..]))
  {
    var j := i;
    while j > 0 && a[j-1] > a[j]
      invariant 0 <= j <= i
      invariant multiset(a[..]) == multiset(old(a[..]))
      invariant sorted(a[..j])
      invariant sorted(a[j..i+1])
      invariant pivoted(a[..i+1], j)
    {
      a[j-1], a[j] := a[j], a[j-1];
      j := j - 1;
    }
    i := i + 1;
  }
}
```

Reading the example: the two `ensures` clauses are the spec — the output must be sorted, and
it must be a permutation of the input, which the code states as equality of multisets (no
element lost, none duplicated).

The `invariant` clauses on the loops are what make the induction go through. In the inner
loop, `sorted(a[..j])` says the part before the moving hole is sorted, `sorted(a[j..i+1])`
says the part after it is sorted, and `pivoted(a[..i+1], j)` relates the two parts to each
other.

Together they describe the loop's "almost sorted" intermediate state precisely enough for
the solver to conclude the outer invariant when the loop exits. The loop invariants are
where the human insight goes: the solver can check them, but it cannot invent them. Dafny
verifies all of this automatically — introduce a bug in the swaps and the verification
fails.

## State Machines

To specify the overall behavior of a distributed system, we use state machines. The
ingredients:

- State: per-machine state plus network state — the state of the whole distributed system is one big state.
- `Init ⊆ State`: the allowed starting states.
- `Next ⊆ State × State`: the allowed transitions — one step takes one whole-system state to another.

Picture a spec state machine for a lock, and next to it an implementation state machine for
the same lock. The spec machine says what the lock service is allowed to do; the
implementation machine describes what the code actually does.

Concurrency appears as interleaving transitions: at each step, one machine — or the network
— makes a move, and the set of all possible interleavings is what the machine's behaviors
are. Writing concurrency as interleaved atomic steps turns every "what if these happen at
the same time" question into "in what order", which is exactly the kind of question state
machines answer well.

The network's job in the implementation machine is to transfer packets between hosts. State
machines are just a tool — they can be written at whatever level you like, which is exactly
what makes it possible to compare one level of detail against another.

## IronFleet-Style Refinement

The core idea: low-level behaviors are a subset of high-level behaviors, and we only care
about "externally visible" events — the messages the system sends to the outside world.

Picture the lock-service refinement: every behavior of the implementation machine, projected
onto its externally visible events, corresponds to a behavior of the spec machine. If that
holds, everything the spec guarantees is inherited by the implementation — proving one
refinement gives you all of the spec's properties at once.

One could use stutters — steps where the low-level machine moves but the high-level view
does not change; a single low-level step may correspond to zero or several high-level steps
(in contrast with IronFleet's more complex picture).

Refinement is transitive: if L refines M and M refines H, then L refines H — which is what
makes layered proofs possible. You can insert intermediate machines between a complex
implementation and a simple spec, and prove each link separately.

## Invariants

An invariant is a property that holds throughout the execution — in every reachable state.
Invariants can capture important guarantees, or serve as an intermediate proof step.

For example, "only one leader per term" is an invariant you would want a Raft implementation
to maintain: state it over the implementation state machine, prove it holds after every
transition, and you have ruled out a whole class of split-brain bugs.

An invariant must be true after all "atomic" transitions — proving exactly that is an
induction, and we will return to this below.

Invariants also help prove refinement: the hard part of a refinement proof is usually
showing that the implementation cannot get into a state the higher layer forbids, and a
well-chosen invariant is how you show it.

## The IronFleet Methodology

Figure 3 of the paper shows the methodology:

- a complex implementation state machine, close to the real code;
- a slightly simpler protocol state machine — it uses mathematical integers, unbounded sequences, and immutable types, and it sends high-level messages rather than bytes, so all the marshalling, overflow, and memory-management pain is left below it;
- a trusted, simpler spec state machine, small enough to inspect line by line.

Two questions arise immediately. How do we connect the pre- and post-conditions of methods
to state-machine transitions — the implementation is written as ordinary code with
Hoare-style contracts, while the layers above it are transition predicates?

And how do we prove refinement — for the lock, we would need a refinement mapping that
relates implementation states to protocol states? These two questions are what the middle of
the paper is about.

## Applying the Methodology to Raft

How would we apply the IronFleet methodology to Raft? Again Figure 3. The top-level spec:
the State is the log — the sequence of committed client operations; Init is the empty log;
the transitions are Commit(op). Notice how small it is: a correct Raft should simply behave
like a machine that appends operations to a log.

Prelecture question: where would the leader-election restriction go wrong? (The election
restriction is the rule that followers vote for a candidate only if the candidate's log is
at least as up-to-date as their own.)

Answer: it could go wrong at any step. If the protocol state machine is incorrectly written
(without the restriction), we could prove the refinement impl → protocol, but get stuck at
protocol → spec: the protocol can elect a stale-log leader who overwrites committed entries,
which the spec forbids.

However, if the protocol is correctly written, then impl → protocol would get stuck — the
implementation can elect a stale-log leader that the protocol layer forbids — while protocol
→ spec might be provable. Either way the failed proof localizes the problem: it tells you at
which layer the design and the requirement disagree.

## Induction

Induction is the fundamental rule in program verification, and the same rule scales up to
distributed systems. Loop invariants use induction: show the property holds initially, and
that every iteration preserves it.

For distributed systems we use inductive invariants: show the property holds of the initial
state, and that every "atomic" transition preserves it — then it holds in every reachable
state, no matter how the interleavings and failures play out. The conceptual picture is a
chain — initial state, step, state, step, … — where each link is checked once and covers
infinitely many executions. It is the same one-two punch as the loop invariant, lifted from
one program to a whole distributed system. For example, for the lock service:

$$
\big(\exists\ \text{a valid Transfer packet for } e \;\land\; \text{no node holds the lock}\big) \;\lor\; \big(\text{all Transfer packets are stale} \;\land\; \text{one node holds the lock}\big)
$$

## Proof Engineering

Figure 12 of the paper shows the proof effort — it is substantial (tens of thousands of
lines of proof for these systems), and managing it is an engineering discipline of its own.
The themes of proof engineering:

- Automation: lots of different decision procedures, with tradeoffs among them — the art is giving the solver enough hints to succeed without timing out.
- Triggers: hints that cue the verifier as to which values to instantiate quantified variables with; a bad trigger choice can send the solver down a rabbit hole.
- Libraries: reusable verified lemmas, so that each system does not re-prove the same facts from scratch.
- Opaqueness: hiding definitions (for example, temporal logic formulas) from the solver so that it does not drown in irrelevant detail.

## Liveness vs. Safety

For liveness we use the Temporal Logic of Actions (TLA). An example property: (Network is
eventually good) → every node will hold the lock infinitely often.

We must show that for any infinite execution (subject to assumptions), there is a "good"
state. This is reasoning about infinite sequences of states, not just single steps — which
is what makes liveness hard for automated tools.

The assumptions are "fairness" assumptions — statements that the scheduler and the network
do not starve any action forever. The reasoning principles include rules like "WF1", which
lets you conclude "eventually C'" from "C persists, some enabled action brings C' about, and
that action occurs infinitely often".

The contrast with safety is worth holding on to: safety says the system never does anything
wrong; liveness says it eventually does something useful. A system that is safe but
live-locked is not much of a system, which is why IronFleet proves both.

## Limitations

- No local concurrency ⇒ round-robin scheduler: the methodology reasons about single-threaded code, so a host cannot use multiple cores for its own actions; it executes them one at a time.
- No crash recovery: a host that loses its memory and restarts is outside what the proofs cover.
- No (verified) client libraries: clients are untrusted code, not verified code.
- Not clear how to use a verified IronFleet system as part of a bigger verified system: composing verified components is an open problem.

So when you read "proven correct", keep in mind what the proof covers — the safety and
liveness of the system's own single-threaded, non-restarting code — and what it does not.

## Paper Reading Guide

- Start with Figure 3 and Section 3: the three layers — high-level spec, distributed protocol, implementation — and the two refinement proofs connecting them. This layering is the heart of the methodology.
- Study Section 3.3: invariants and "invariant quantifier hiding", the key tools for proving global protocol properties (such as agreement in IronRSL) in an automation-friendly way.
- Read Section 4 on liveness: the TLA embedding in Dafny, always-enabled actions, the round-robin scheduler, and the WF1 proof rule. IronFleet is the first system to machine-verify liveness of a non-trivial distributed system implementation.
- Note the practicality data and the trust assumptions: about 3.7 person-years of effort, a 3.6:1 proof-to-code ratio at the implementation layer, IronRSL peak throughput within 2.4× of an unverified baseline, IronKV competitive with Redis; the trusted computing base (Section 2.5) is small — the spec, the brief main event loop, and Dafny itself.

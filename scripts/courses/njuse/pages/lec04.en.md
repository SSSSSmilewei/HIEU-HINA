> This page is the in-site lecture note written by the HIANA Association for lecture 4, "Version Management (2)", of Nanjing University's Generative Software Engineering course, Fall 2026. The official notes © the Generative Software Engineering course group, Nanjing University (Yanyan Jiang, jyywiki.cn, CC BY-NC 4.0); this page is an unofficial digest prepared from the official course notes and lecture recordings, for internal, non-commercial study use within our university only, and must not be republished elsewhere. Technical terms and code examples correspond to the official materials; where they differ, the official originals prevail.

## Overview of this lecture

Last lecture used version management to save project states and organize parallel development. This lecture keeps pressing: if we designed a version control system from scratch today, what would we take as the basic objects? And if the primary users became agents — fast workers that can also be copied in parallel — which premises of the old designs need rethinking? The questions land on the personal assistant of Lab 1, where "actually helps me" is a better starting point than "looks like the next-generation product".

## Is a pile of files enough to represent a project

A software project is usually seen as a collection of files: Intent records what we want to do, Spec states the requirements to satisfy, Code provides the implementation, plus tests, configuration, documentation, and artifacts — collectively called software engineering artifacts. The file is a successful interface that humans and programs can read, search, compare, and package, and version control tools can take it over; but "living in files" is first of all a convenience offered by existing file systems and their tool ecosystem — a project is not inherently a directory tree.

Directory trees are especially poor at expressing relations between artifacts. One requirement of the assistant, "remember preferences the user has corrected", may correspond to a spec item, a memory-updating function, and several groups of tests; when the user adds "some preferences are valid only for a period", what we want to know is not just which file changed, but which design assumptions are affected and which tests should be added. The links from requirements to design, implementation, and verification — and back from code to the requirement it serves — are called traceability, and they must be maintained by people or tools, or the code changes while the explanation stays behind. The lecture jokes that this path dependency on files is "stumbling along a wrong turn"; if agents become the main producers and consumers, requirements, evidence, implementations, and their relations may enter the system's basic model more directly than "which file this text lives in".

## Snapshots, branching, merging, and the identity of a change

Git manages file contents, directory trees, and the historical relations among snapshots. A commit points to a file state and also records its parents, author, and message; the parent links organize history into a directed acyclic graph, and the feat: ... in the message helps a human see what a step — from state A to a finished feature at state B — meant to advance.

```python
# One commit: a snapshot plus metadata; history is a DAG of such commits.
commit_B = Commit(
    tree=Snapshot.of(workspace),      # the state of every file
    parents=[commit_A],               # where this line of work started
    message="feat: remember user-corrected preferences",
)
```

If two people both start from A, one changing the input method and the other the result display, two lines of development appear: merge integrates both sides, while rebase replays one line's changes onto a different base. Conflicts arise when the two sides make incompatible modifications of shared state — one changes a save setting to "save only after manual confirmation", the other to "autosave every minute"; the tool can spot the textual divergence, but which behavior is right goes back to the requirements.

Once snapshots are understood, some operations feel slightly "off": when we cherry-pick, what we want to move is the change a commit introduced; when we rebase, we feel we are still doing the same thing on a new base — yet the identifier handed to the tool is the commit. A commit's identity is bound to its content and metadata: once the parent changes, rewriting creates a new object with a new ID, and the old C becomes C′. Two questions deserve separating: what exactly is the state of a given version, and through which versions has a given change passed as it was revised again and again.

Designing for the second question leads to Jujutsu (jj): a change ID tracks a change that keeps evolving, while the commit ID identifies a concrete version; rewriting changes the commit ID but not the change ID, so C and C′ continue one change ID. jj also maps the current working copy onto a commit that can keep being amended. Even more attractive is storing conflicts as a savable state: the conflict is recorded inside the rewritten commit, the rebase finishes first, and the two concerns — restructuring history and deciding conflict content — can be scheduled separately; the lecture calls this the killer feature. What deserves attention is the shift in abstraction: once something previously treated as an exception or a transient process can be explicitly represented, saved, and kept operating on, many workflows get a chance to unify — and students can grasp the more natural abstraction first, then look back at why designs like Git arose.

## When developers can be copied in parallel

The designs above still revolve around humans. The lecture playfully calls humans single-threaded creatures: we can keep many tasks in mind, but the bandwidth for interacting with the development environment is quite limited, and branches, stash, and workspace switching already support most of one person's scenarios. Agents change the rhythm: a suitably scoped change may reach a committable state within minutes, and several agents can work at once — one on the interface, one on data processing, one on verification; if they all operate the same directory, a file just read by one agent may be changed by another.

```bash
# Two agents, two working trees, one shared repository.
git worktree add -b agent-ui ../project-ui
git worktree add -b agent-memory ../project-memory
```

One natural approach treats each agent as an independent developer with its own repository, configured mutually as remotes; Git also offers worktree, usable locally: one repository is associated with multiple working directories, each with its own working copy, HEAD, and staging area, while sharing the repository's objects and refs. Two agents develop on the interface branch and the memory branch separately and run their own tests; the new commits already live in the shared local repository — no push or pull needed between them — though the results still converge through merge or rebase.

## Merge after diverging, or lock before working

Back to the original question: why version control at all? Humans produce slowly, communication is hard, and even what was communicated gets misunderstood; so we want to save reliable states, advance in small steps, let different directions be explored independently, and be able to trace back after failure. bisect uses a reproducible set of good/bad judgments to narrow down the commits that could have introduced a bug; blame links lines of code to the historical changes that touched them — and their more useful question is why the decision was reasonable at the time, and which premises have changed since.

The lecture then poses a slightly provocative thought experiment: since no agent can ever be fired, could we drop blame altogether and just have the work pushed forward and the problems fixed? What is really being reconsidered is the goal of the collaboration process. One design has a main agent do the planning and split tasks with clear boundaries; before a sub-agent modifies a shared resource it acquires a mutex lock, reads the latest state, completes the modification and the necessary checks, leaves a recoverable snapshot, and releases the lock — so when two tasks both need to change the assistant's memory format, the one that gets the lock later re-reads the latest state before continuing.

This forms a useful contrast with "everyone edits, and conflicts get checked when the lines meet again". The lecture borrows MVCC — multi-version concurrency control — from databases to illuminate the latter: keep multiple versions, let work proceed, and reconcile versions afterwards; it is an analogy about concurrency strategy, and Git merges do not thereby acquire all the properties of database transactions. Locking has costs too: locking the whole project may queue parallel work back into a serial line, while locking a single file may miss cross-file invariants (an interface and its callers must be updated together); lock recovery, mutual waiting, and stale reads are old, familiar problems. Which mechanism to choose depends on the shared resources, the conflict frequency, and the cost of rework — not on whether the participants are AI.

## Summary and practice

Version management is, in the end, only a tool; what is truly hard is keeping a team moving toward the same goal. As headcount grows, potential communication links grow as $n(n-1)/2$: 3 people make 3, 6 people make 15; clear interfaces and division of labor are precisely what reduce the relations needing direct coordination. A familiar pattern: everyone feels their own part is clear, yet when the pieces are put together the two sides turn out to understand the same fields differently; everyone reports "basically done", but one means the code is written, another means the tests pass, and a third assumes it is deployable. The lasting lesson is to see a project as a continuously evolving process: save the current state, keep the history and lessons, allow multiple lines of exploration, and design how they converge again.

For practice, create forks, conflicts, and history rewrites yourself and observe what each step leaves behind. The lecture also brings snapshots back to Pico Playground: each of a child's Hanoi attempts can be put under Git — commits save states, branches hold different routes, diff shows the changes, and comments can attach to a specific commit with git notes. For Lab 1, start from a minimal version that helps you today: write down what to validate and what outcome would prove the idea wrong, and commit automatically after each meaningful step. The next lecture, "Where Software Engineering Came From", returns to the origins of software engineering to see which difficulties vanish as the cost of writing code collapses, and which merely move somewhere else.

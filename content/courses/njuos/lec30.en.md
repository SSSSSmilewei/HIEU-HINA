> This lecture note was compiled and written by the HIANA Association from the official slides of Lecture 30 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lectures; the slides are an outline and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 30: Course Summary and the Future of Agentic AI

The last lecture does two things: put a semester of knowledge onto one map, then zoom out — what era are we in, and what did this course give you within it? The course puts it candidly: congratulations on attending the "last of its kind", in-person Operating Systems course; but more important than memorizing facts is leaving with the first principles of thinking about problems.

### 30.1 What We Learned: The Three Views Converge

After a semester, the three views should have grown into you:

- **The application view**: an OS is a set of APIs that manage hardware resources and support an application ecosystem. From the simplest C program model onward, virtualization gave us processes and address spaces, concurrency gave us threads, mutual exclusion, and synchronization, and persistence gave us file systems — together they carry the "giant applications" of data centers, high-performance computing, and artificial intelligence;
- **The hardware view**: a processor sees no "operating system", only instructions. Starting from CPU Reset, hardware runs strictly by the spec; but hardware and operating systems co-evolve — multiprocessors, GPUs, non-volatile memory: every generation of hardware answers questions the previous software generation asked;
- **The mathematical view**: programs are state machines. To understand any system behavior, ask three questions: what is the state? what are the transitions? which states should never be reached? Debuggers, model checkers, and concurrency-bug analyses all speak this language.

The course's knowledge points string into a review line via the classroom demos: the digital-circuit simulator (how clocks and registers make a digital system), the RISC-V simulator (instruction execution without magic), the Tower of Hanoi (side effects of printf and evaluation order), behavior experiments of fork/execve/exit, address spaces and mmap ("fake memory" and allocation on demand), pipes and redirection (the everyday shape of "everything is a file"), mutexes and condition variables (from spinlocks to producer-consumer), semaphores (counting keys for computation graphs), deadlock (AA and ABBA), TSan (the formal definition of data races), coroutines and event loops (another way to slice concurrency), GPU/SIMT (tens of millions of featherweight threads), file systems and crash consistency (what fsync means), databases and transactions (logs as data structures). Every demo answers the same question: "what are this mechanism's states and transitions?" When reviewing for the final, treat this list as an index back into each lecture's Takeaways.

### 30.2 The Knowledge-Review Map

Sort the classroom demos into the three threads and answer back to the lectures while reviewing (this is the skeleton of the official "semester knowledge review"):

| Thread | Lectures | Representative demos | Question to answer while reviewing |
| --- | --- | --- | --- |
| Introduction | 1–4 | digital-circuit simulator, RISC-V simulator, Tower of Hanoi, C interpreter, minimal executable, CIH virus, debugging SeaBIOS | Who decides a state machine's initial state? |
| Virtualization | 5–12 | fork behavior experiments, the "Kingsoft game wizard", address-space explorer, mmap, file descriptors, pipes, TestKit, signals, shebang, Funny Little Executable, shared-dynamic-library test, speed gear, minimal Linux | What does execve keep and what does it discard? Why don't 1000 processes cost 1000 copies of libc? |
| Concurrency | 13–21 | mini thread library, the counterfeit Alipay, spinlocks and atomic instructions, summation benchmark experiments, the orchestra conductor, producer-consumer, the strange synchronization puzzle, dining philosophers, deadlock demos, lockdep, TSan, Therac-25, Mandelbrot (OpenMP/GPU), goroutines and channels, event programming, the ILP experiment | What is happens-before? What is the exact definition of a data race? |
| Persistence | 22–29 | GPIO LED, PostScript, a device driver, the KVM device, WebCam, Block I/O, globbing, Symlink Game, watchdog, OverlayFS, LVM, readfat, debugfs, the crash-consistency checker, memory-mapped data structures | After a crash, which state is the disk's state machine frozen in? What does fsync hold back? |

Every demo in this table deserves ten minutes of asking yourself "what did it prove". For example, the "Kingsoft game wizard" proves: a debugger (ptrace) is an inter-process capability the OS grants — what can be read can be modified, so game trainers, debuggers, cheats, and malware are the same thing at the system-call level; the "is a dynamic library shared between processes" experiment, with 1000 processes × 10MB of nops, answers: shared read-only pages keep physical memory at 10MB — virtualization's direct gift to the ecosystem.

There is also an official "AI-era revision posture" worth copying outright (the spirit of that command in the lecture notes — string all classroom demos into a list, then hand them to an AI for cross-questioning):

```bash
find OS2026/ -name 'lect*.py' | sort -V | \
    xargs grep -h render_os_demo | \
    awk '!s[$0]++'
```

Let it print every demo of this course, then have the AI draft "potential final-exam questions" one by one — think your answer first, then compare with the AI. You may also have the AI rewrite any lecture "injected with your personality": the parts you can articulate clearly are the parts you truly understand; the parts you cannot are your holes.

### 30.3 Looking Back at History: Waves Are Never Accidents

The lecture closed with a timeline: DeepBlue (1997) was no accident, Google (1998) was no accident, Intel (1968) and Nvidia (1993) even less so, and OpenAI (2015) of course not. Every wave is the combined burst of compute, data, and talent that the previous wave banked, landing on a new problem. The history of operating systems (UNIX 1969 → Minix 1987 → Linux 1991) is like that, and so is the history of AI (Perceptron 1958 → AlexNet 2012 → large language models). Understanding the "non-accident" nature of waves is what gives you the nerve to enter the water before they crest.

Stretch this timeline out and one more personally useful corollary appears: most "settled conclusions" in textbooks are sediment from the previous wave, while the next decade's opportunities often hide in corners that "looked uncool" at the time — Linus's hobby OS was such, and so was CUDA in its day. Hence the course repeats, in its summary, the sentence that ran through the whole semester: **we can always do better (with the help of AI)** — build a "not good enough" first version, then keep improving.

And a Feynman note for future TAs and team leads (as quoted in class): in the classroom you can think about the basics that are already clear — what harm in going over them again? Students' questions sometimes suggest new research directions — teaching is a powerful tool to learn. The act of explaining knowledge clearly exposes every fuzzy corner of your own understanding.

### 30.4 First Principles: Decompose Problems from Needs

What the course truly wants to leave behind is a method for decomposing problems — a "chain of thought" that starts from needs:

1. What do applications want? How can the OS provide it? What other uses does the mechanism have?
2. Ask this of every mechanism: what objects does it manage? What APIs does it offer? What are the API semantics (behavioral contracts)?
3. Optimization comes after semantics: first correct, then fast; first observable, then debuggable.

The in-class example was "the 'what is Git' interview question, again": Git is "a data structure managing file-system snapshots" — a snapshot is a tree of blobs, history is a DAG of commits; from these two objects, branch, stash, and worktree all derive from needs, with no muscle memory required. The paradox: understanding without rote memorization actually demands more "memory" — what you must retain is the reasoning path, not the conclusions. That is exactly what the closed-book exam tests: not how many syscalls you memorized, but whether you can reason your way to a mechanism you have never seen, starting from "programs are state machines".

A reality check for the Agentic AI era: an AI holding the same first principles often reasons quite well. But the human value lies in two things — judging which problems are worth solving, and building traceable chains of evidence for systems (that is what .shadow and Git history mean). In the course's own words: pick up agents and level the information gap; "prison-style" compliance teaching will collapse under scaling laws — what you need is not a boarding pass, but the ability not to be left behind.

### 30.5 Toward the Future: AGI and This Course's Legacy

On the future, the course's judgment: with good-enough training-time scaling, the ceiling of test-time scaling is nearly unbounded. The world will change enormously — how we work, live, and interact will all shift (names like VibeOS and the world model Genie3 already sketch the outline). In such an era, operating-systems knowledge does not depreciate: precisely because everything is becoming "AI-native", the people who understand the machine beneath the AI — processes, memory, files, devices — become the ones who can pin hallucinations onto reality.

Three concrete closing suggestions:

- **Finish the labs**: the nine MiniLabs are the skeleton of this course; the official judge and the in-site judged versions both remain open — especially M5 (parallel memory allocator) and M8 (file-system recovery), the coming-of-age of the concurrency and persistence chapters;
- **Leave revision to method**: have an AI inject your "personality" into any lecture and quiz you, or feed it the demo list of all thirty lectures for cross-questioning — but think your answer first; the AI's value is to shake out your reasoning, not to reason in your place;
- **Pass these notes on**: CC BY-NC 4.0 allows non-commercial sharing and adaptation — knowledge stays alive in the telling (teaching is a powerful tool to learn).

### 30.6 Takeaways

- The three views converge: application view (objects + API), hardware view (spec, no magic), mathematical view (state machines); together they are the complete toolbox for "understanding any OS behavior";
- Knowledge points string together via demos: for every mechanism ask "what are the states, what are the transitions, what must never be reached";
- Waves are never accidents: compute, data, and talent burst at the right moment; history gives you courage to enter the water;
- First-principles reasoning: decompose every mechanism from needs — that is what the closed-book exam really tests, and what humans must not outsource in the AI era;
- Judging what is worth solving, and building traceable chains of evidence — that is the operating system you carry beyond this course, into any industry.

### 30.7 Reading Materials

- OSTEP, the whole book (reread the chapters you skipped, along the three threads);
- Fire in the Valley (the history of personal computers) and Just for Fun (the history of Linux);
- The Evolution of the UNIX Time-Sharing System (Ritchie);
- This site's "final timed assessment" item: nail the semester down with one 90-minute closed-book exam.
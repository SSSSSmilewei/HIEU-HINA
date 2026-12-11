> This assessment guide was written by the HIANA Association based on the official grading scheme of Yanyan Jiang's Spring 2026 Operating Systems course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lectures; the in-site final timed assessment — its prompts, options, and grading — was authored by the HIANA Association from the course lecture notes and has no relation to the official final exam. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Final Timed Assessment

The official course grade is "final exam (closed-book) 50% + in-class midterm (closed-book) 10% + labs 40%". On this site the final component is a **final timed assessment** you can take at any time: one closed-book, time-limited exam covering all three threads, graded instantly on submission. This page explains the scope, question types, grading, and how to prepare.

### 1. Structure

| Item | Setting |
| --- | --- |
| Questions and total | 20 questions, 100 points total |
| Duration | 90 minutes (timed; the clock starts when you begin) |
| Pass line | 70% of the total; reaching it awards the HIANA Association certificate |
| Question types | single choice, multiple choice, program fill-in |
| Scope | Introduction + Virtualization (Lectures 1–12), Concurrency (Lectures 13–21), Persistence (Lectures 22–30), and all in-site judged labs |

Question types: single-choice questions pick one option; multiple-choice questions require selecting **all** correct options (missing or wrong picks score zero; the prompt states how many to pick); program fill-in answers compare under text normalization — after trimming edges and collapsing whitespace, your answer must exactly match one of the accepted forms (multi-line answers compare line by line). Program fill-ins usually accept more than one form: writing the syscall as `fork()` or `fork` are both fine, but writing `waitpid` as `wait` is not — they are different system calls.

### 2. Coverage and How It Was Written

The questions stick strictly to the in-site lecture notes and labs; the four sections split roughly in thirds: Introduction and Virtualization about a third (programs as state machines, fork/execve/exit semantics, address spaces and mmap, file descriptors, linking and loading); Concurrency about a third (semantics of mutual exclusion and synchronization primitives, data races and deadlock, atomic instructions, parallel-algorithm intuition); Persistence and synthesis about a third (FAT32 and the file-system API, crash consistency, databases, device drivers, security and containers). Every question traces back to some lecture's Takeaways or some lab's judging conventions — "how the judge grades" is itself a heavily tested area (exit codes, byte-exact comparison, the -V output format): revise lab details as seriously as theory.

### 3. How to Prepare

- **Lecture Takeaways and the comprehension checks**: each lecture's closing takeaway list is the direct basis for the questions; the comprehension checks (practice items) in the course entries cover most of the concept-level material;
- **Use the three views as an index**: when stuck, ask "is this application view (objects + API), hardware view (spec behavior), or mathematical view (state machines)?" — the wrong options in the questions can also be eliminated with these three views;
- **Lab details**: the statements of all nine in-site judged problems are worth rereading, especially the interface contracts and error-code conventions;
- **The official advice**: hand any lecture to an AI to "rewrite with your personality injected" and draft potential final-exam questions — but think your own answer first; it is a tool to shake out your reasoning, not a substitute for it.

### 4. Honesty Compact

The in-site assessment follows the official closed-book convention: **no references, no lecture notes, no AI during the exam**. The reason is not formalism: the closed-book exam tests exactly "reasoning from needs" — you must be able to derive fork's semantics from "programs are state machines", and the feasibility of format-recovery from "FAT is a linked list", without any prompt. AI and notes are cheating during those 90 minutes and a sharp weapon during the two weeks of preparation: use them to train yourself until you no longer need them.

After the exam, pass or fail, map every wrong answer back to its lecture and reread — the assessment's purpose is finding the holes in your OS map, not handing you a boarding pass.

### 5. Beyond the Exam

Passing (≥70 points) earns the HIANA Association certificate (visible on your profile page). For those who want to dig deeper: the official nine MiniLabs and OSLabs remain worth finishing — six in-site judged packages accept submissions anytime; MIT 6.S081 (xv6) and CSAPP, both available on this site as advanced courses, connect seamlessly with this one. Good luck — may the state machines be with you.
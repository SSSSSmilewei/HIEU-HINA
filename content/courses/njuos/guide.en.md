> This page is a study guide compiled by the HIANA Association learning platform. The course content, lecture notes, and lab assignments © Yanyan Jiang (Nanjing University Operating Systems course), jyywiki.cn, CC BY-NC 4.0; the in-site lecture notes were compiled from the official slides and recorded lectures, and the English version is translated by the HIANA Association; the videos are the official recordings on Bilibili. For non-commercial, on-campus study only; all rights belong to the original authors.

## What This Course Is

"Operating Systems: Design and Implementation" by Yanyan Jiang (jyy) of Nanjing University is one of the most acclaimed operating systems courses in China. Its approach is distinctive:

- **A program is a state machine** — the cornerstone perspective of the whole course. First it explains ordinary programs, then concurrency (interleavings of multiple state machines), and finally the operating system itself (a state machine managing state machines).
- Three entry viewpoints: the **application view** (the OS = a set of objects — processes, address spaces, files, devices — plus the APIs that operate on them, i.e. system calls); the **hardware view** (interrupts and instruction execution); and the **mathematical view** (state machines that can be enumerated and reasoned about).
- Three main threads: **virtualization** (processes, address spaces, system calls, linking and loading), **concurrency** (mutual exclusion, synchronization, concurrency bugs, parallel algorithms), and **persistence** (device drivers, file systems, databases, and crash consistency).
- Nine MiniLabs run through the semester; the Spring 2026 edition adds perspectives on Agentic AI and data centers (the journey of one token).

This course site follows the **Spring 2026 semester**: 30 official recorded lectures (Bilibili, one video per lecture), the jyywiki lecture notes, and 9 MiniLabs. Seven of the MiniLabs (M1/M2/M3/M4/M5/M8/M9) have been adapted by the HIANA Association into **in-site judged versions** (together with the Lecture 17 concurrency model-checker bonus problem, 8 OJ packages and 9 problems in total) — write C directly in the browser, submit, and see per-case verdicts.

## Study Order and Pace

The course has 30 lectures; we suggest 14–16 weeks at 2–3 lectures plus one MiniLab per week:

1. **Introduction** (Lectures 1–4): build the intuition of "a program is a state machine" and the three viewpoints; Lecture 4 is an aside on Scaling Law and Agentic AI (optional).
2. **Virtualization** (Lectures 5–12): programs and processes → address spaces → OS objects → the C standard library → linking and loading, with labs M1 labyrinth, M2 pstree, M3 sperf, and M4 crepl interspersed.
3. **Concurrency** (Lectures 13–21): multiprocessor programming → mutual exclusion → synchronization → concurrency bugs → parallel algorithms → asynchronous programming → SIMT, with labs M5 mymalloc, M6 gpt.c, and M7 httpd.
4. **Persistence** (Lectures 22–30): devices and drivers → storage media → file system API and implementation → databases → security → virtual machines and containers, with labs M8 fsrecov and M9 libkvdb.

For each lecture: watch the Bilibili video first (the primary source), then read the in-site notes (prose, searchable — fuller than the slides), then do the comprehension checks; on lab weeks, open the assignment workbench and write code.

## In-Site Assignments and Judging

Seven of the nine MiniLabs (M1/M2/M3/M4/M5/M8/M9) have in-site judged packages — together with the Lecture 17 bonus problem, 8 OJ packages and 9 problems in total; open a lab item in the course to reach the workbench:

| Lab | In-site judging | Notes |
| --- | --- | --- |
| M1 labyrinth maze game | Yes | command-line parsing, error handling, map persistence |
| M2 pstree process tree | Yes | the in-site version reads a snapshot (the official one reads /proc — see the lab page) |
| M3 sperf syscall profiler | Yes | the in-site version parses an strace log (the official one runs strace live via fork/execve) |
| M4 crepl, a C REPL | Yes | runtime gcc + dynamic linking |
| M5 mymalloc parallel allocator | Yes | correctness plus a parallel-stress phase |
| M6 gpt.c GPT-2 inference | Local only | needs a 500 MB model file that exceeds the sandbox; the lab page has a full guide |
| M7 httpd HTTP server | Local only | needs a listening port and a browser; the lab page has a guide |
| M8 fsrecov file recovery | Yes | the judged version delivers the FAT32 image as a hexadecimal dump |
| M9 libkvdb key-value store | Yes | crash-consistency judging via simulated truncation |

The judging environment matches the official one (Ubuntu + gcc, single-file compilation): every problem has three levels of hints; "run" lets you try your own input, "submit" runs all cases (including hidden ones). To do the original labs on the official judge (requires an NJU email token), the lab pages link the official repository and submission instructions.

One extra problem, the concurrency model checker `interleave`, is attached to Lecture 17 (concurrency bugs): implement the model-checking tool demonstrated in the lecture yourself.

## Assessment

- **Timed final exam**: the "Timed Final Exam" item at the end of the course is a 90-minute, 20+ question exam covering all three threads; 70% passes. Questions are adapted from in-class quizzes and lecture exercises.
- The per-lecture comprehension checks are ungraded — they only tell you whether you understood the lecture.

## Three Language Modes

Every lecture page has a Chinese and an English version; switch between Chinese / English / Bilingual at the top. In the side-by-side mode, titles, code blocks, and formulas are shown once — code and formulas are byte-identical between the two sides. The judged problem statements are bilingual as well.

## If External Links Break

- **Videos**: the Bilibili collection has all 30 lectures; if an episode goes missing, find it by lecture title in the uploader's space (space.bilibili.com/202224425).
- **Lecture notes**: jyywiki.cn occasionally goes down for maintenance; the previous semester archive (https://jyywiki.cn/OS/2025/) works — the in-site notes cover both semesters.
- **Labs**: the official framework repository is on git.nju.edu.cn (public); every lab page states the full requirements, so the in-site judged versions can be completed without external links.

## Copyright and Disclaimer

The course outline, lecture slides, and lab assignments © Yanyan Jiang (Nanjing University Operating Systems course), jyywiki.cn, CC BY-NC 4.0. The official slides are outlines; the in-site notes were compiled into prose from the slides and the Spring 2026 recorded lectures (not a verbatim translation, not official text). Errors introduced in adaptation and translation are the responsibility of the HIANA Association — please report them in the forum. The course introduction from csdiy.wiki (MIT license) is credited in the course description. Videos © Nanjing University, Yanyan Jiang (official Bilibili recordings). This course is for non-commercial, on-campus study only; we will take content down promptly upon the rights holder's request.

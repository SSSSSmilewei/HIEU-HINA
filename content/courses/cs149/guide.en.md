# Study Guide: How to Take This Course

> This study guide was written by the HIANA association based on the structure of Stanford CS149 / CMU 15-418. Course material © Stanford University (Kayvon Fatahalian, Kunle Olukotun) and Carnegie Mellon University; guide text © HIANA, for non-commercial study within the association only.

## What This Course Is

Parallel Computing is about one thing: **modern processors are parallel, and your programs are not (yet)**. From phone SoCs to multi-core CPUs, GPUs, and supercomputers, parallel processing is everywhere; writing parallel programs that are both correct and efficient requires understanding the hardware (multi-core microarchitecture, cache coherence, GPU SIMT execution) and the software (threads, synchronization, data-parallel abstractions, distributed frameworks) at the same time. Stanford CS149 is taught by Kayvon Fatahalian and Kunle Olukotun; it grew out of CMU 15-418 (Parallel Computer Architecture and Programming), which has richer lecture coverage and full recordings, while CS149's programming assignments are newer. This in-site course organizes lectures by the **CS149 Fall 2021 syllabus**, uses the CS149 2023 recordings as the primary video source, with the 15-418 2016 recordings as a secondary source (deeper on several topics), and mirrors the themes of CS149's official PA1–PA4.

The storyline is a single equation: **performance = correctness + efficiency**. First learn to write correct parallel programs (threads, synchronization primitives), then make them fast (work distribution, locality, caches), and finally understand what limits you (Amdahl's law, memory consistency, the hardware itself).

## Order of Study

1. **Prerequisites**: computer architecture at the CS61C / CSAPP level (pipelining, caches, ISAs) and solid C++ (pointers, templates, RAII; able to debug a segfault with gdb). Multi-threading experience is not required, but single-threaded debugging must be fluent.
2. **Proceed lecture by lecture**: the 15 lectures form six parts. For each lecture: watch the video (the CS149 2023 Bilibili recordings with English-Chinese subtitles as the primary source; topics such as cache coherence and synchronization also have the 15-418 2016 secondary source, which goes deeper) → read the in-site notes (there are no official lecture notes; the in-site write-ups cover each lecture's skeleton and key conclusions) → do the in-lecture practice questions → optionally read the CMU 15-418 official slides (linked per entry, English PDFs).
3. **In-site programming assignments**: the four in-site OJ packs mirror the themes of official PA1–PA4 (multi-threaded performance, task systems, data-parallel algorithms, graph processing and shared memory), all in C++ (plus one C/OpenMP task). Every multi-threaded task is designed so its output is independent of scheduling order — which is itself a lesson of the course.
4. **The official assignments**: CS149's four official assignments (including the CUDA renderer, the work-stealing task system, and OpenMP big-graph processing) have full starter code in the stanford-cs149 GitHub organization; if you have a local GPU or want to go deeper, doing the official versions locally is strongly recommended. The in-site packs are judgeable adaptations of the same themes.

## How Assignments Are Submitted and Judged

- Every task can be written, run, and submitted in the in-site workspace; the judge returns AC/WA/RE per test case. Your first submission puts the starter code into your repository, and every AC is committed automatically.
- For multi-threaded tasks, check races on your own machine with sanitizers or repeated runs — the judge guarantees the behavior of the reference and skeleton solutions, but **races reproduce most easily on your own machine**.
- Every task has three levels of hints (direction → key step → pseudocode); hidden tests exist beyond the public cases. The judging sandbox has 32 hardware threads and supports `-fopenmp` and `std::thread` (no `-pthread` needed — verified on Debian 12, glibc 2.36).

## Final Assessment

After the 15 lectures, take the **timed final quiz**: 20 questions in 60 minutes, 100 points total, passing line 70%. It covers Amdahl's law, multi-core structure, cache coherence and false sharing, SIMT/warps, scan primitives, lock implementations and lock-free programming, and memory ordering — both concepts and calculations. You may consult the notes but not AI; grading is immediate, retakes are allowed, and the best score counts.

## If Videos or Links Don't Open

- Primary source: the Bilibili series "Parallel Computing CS149 2023" (BV1du17YfE5G, 19 episodes); secondary: "CMU 15-418, Spring 2016" (BV16k4y1z7z9, 28 lectures, machine-translated subtitles but content aligned). If an episode fails, switch sources or find the original recording on the CMU 15-418 schedule page.
- If a CMU 15-418 slide PDF link fails, find it by lecture title on the 15-418 course schedule page.
- Official starter code lives on github.com/stanford-cs149 (asst1, asst2, asst3, ...), which requires Git access to GitHub.

## Suggested Pace

One to two lectures per week (1–1.5 hours of video plus about 2 hours of notes and exercises each), finishing the main line in 8–10 weeks; do the four programming packs after Lectures 4, 6, 8, and 14 respectively, budgeting 4–6 hours each (multi-threaded debugging time does not compress). The total is about 80–120 hours; with the official assignments (including CUDA), budget 150 hours (csdiy estimates "150 hours"). The payoff scales with the effort — writing your first data race and fixing it by hand teaches more than ten lectures of videos.

# Before You Begin: How to Take This Course

> This study guide was compiled by the HINA Association from the official CMU 15-445 lecture notes (by Andy Pavlo et al.); the English and Chinese versions are aligned paragraph by paragraph. Official notes © the CMU Database Group; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

This course is Carnegie Mellon University's introduction to database systems (15-445/645 Database Systems), taught by the database star Andy Pavlo. It covers the design and implementation of a database management system: storage and buffer pools, hash tables and B+ tree indexes, query execution and optimization, concurrency control, logging and crash recovery, and distributed databases. The course ships with a purpose-built teaching database, BusTub, in which students implement these core components by hand. The lecture notes and Projects P1–P4 on this site follow the **Fall 2024** official Lecture Notes and BusTub release, while P0 uses the classic **Fall 2023** Copy-On-Write Trie project.

## How the Content on This Site Is Organized

The official 24 Lecture Notes are condensed into 12 bilingual lecture pages, each covering several official notes, aligned paragraph by paragraph in English and Chinese, with technical terms kept in English.

| Entry | Content on this site |
|---|---|
| Lecture pages | 12 bilingual (Chinese/English) lecture pages compiled from the official Lecture Notes. |
| Practice problems | 2–4 multiple-choice and fill-in problems per lecture, practiced alongside the notes. |
| Graded assignments | 4 machine-graded assignments: HW1 SQL, Proj0 Trie, Proj1 LRU-K, Proj2 B+ Tree; real C++/SQL judged by running tests. |
| Projects 3/4 | Architecture guides on this site: local build and grading tutorials, for self-study with the official projects. |
| Final quiz | A comprehensive self-test after finishing all lecture pages. |

## Suggested Study Order

Study each lecture in this order: watch the lecture video → read the notes on this site → do the practice problems → do the assignment when its turn comes.

Advance through the BusTub projects in the official order: P0 (Copy-On-Write Trie) → P1 (Buffer Pool Manager) → P2 (B+ Tree Index) → P3 (Query Execution) → P4 (Concurrency Control); the site's graded assignments correspond to official P0, P1, and P2. Let the projects follow the lectures: start P1 after the buffer pool lectures, and P2 after the B+ tree lectures — learning and building together gives the strongest feedback loop.

## How Assignments Are Submitted and Graded

The site's assignments (HW1, Proj0, Proj1, Proj2) are submitted directly on this site: paste your code into the assignment page, and the site's sandbox compiles it and runs the test cases for real — grading by execution, not by checking answers.

The site's Proj0/Proj1/Proj2 are independent trimmed editions of the official BusTub interfaces: the interfaces match the official repository, but parts irrelevant to grading are cut away so they can run in a browser sandbox. To run the full BusTub locally (recommended — you can build `bustub-shell` and watch your components work live), follow the official documentation of the GitHub repository cmu-db/bustub; code can be reused in both places.

## What If an External Link Does Not Open

- The CMU course site 15445.courses.cs.cmu.edu is sometimes hard to reach: this site's lecture pages already cover the corresponding content, so a dead link does not affect studying;
- The official videos are on YouTube; when loading is slow, try a mirrored upload or come back later;
- If cloning the BusTub repository is slow, use a GitHub mirror or a proxy.

## Academic Honesty

The official course asks students not to publish their project implementations. Keep your BusTub code in a private repository, and do not post debugging details or ask for specific implementation help in public.

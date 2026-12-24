# Before You Start: How to Take This Course

> This page is a study guide written by the HIANA team (a platform supplement). The course content is organized from the official UC Berkeley CS 61B Spring 2026 materials, and the platform provides a full Chinese translation alongside the original English text.

CS61B is officially called Data Structures; it is the second course in UC Berkeley's CS61 series, taught by Josh Hug and Kay Ousterhout. It uses Java as its main language, and its throughline is understanding, implementing, and analyzing data structures — linked lists, arrays, trees, graphs, hash tables — and learning to write testable, maintainable code in an engineering-minded way.

## Which semester the in-platform content follows

The in-platform course follows the official schedule of the **Spring 2026** semester; the official site is sp26.datastructur.es. Each term the official site is replaced with new content, and the "official original" links in the platform point to this semester.

Two notes:

- The official textbook (Berkeley-CS61B/sp26-gitbook) does not line up with this semester's lectures in a few places: Lectures 12, 30, 37, and 40 have no matching textbook chapter (the platform provides handouts or review guides for these lectures based on the official slides), and part of textbook chapter 35 is from an older term. All of this is noted on the relevant pages.
- The official videos are only on YouTube (original English audio) and may need a proxy to watch from within China.

## What each course item contains

| Item | In-platform content |
|---|---|
| Lecture | The handout is a complete Chinese translation of the matching textbook chapter (one chapter per page, with code and figure captions kept as-is); lectures without a textbook chapter have handouts based on the official slides. Each lecture has the official YouTube video and practice questions. |
| Discussion | Pen-and-paper exercises. Both the worksheet and the official solutions are fully translated in the platform, with solutions collapsed — do the problems first, then unfold to compare. Near exams, the weeks also have the official Exam-Level Problems (examprep, linked from the items). |
| Homework | A complete Chinese translation of the assignment specification. Except for theory homeworks, all coding homeworks are integrated into the **in-site OJ workbench** (write Java and run official JUnit tests directly in the browser), or you can pull starter code from the `skeleton` repo to work locally in IntelliJ. |
| Theory Homework | Homework 5, 7, and 10 are theory assignments on Gradescope, not available off campus; the in-platform pages explain which official materials to use as substitutes. |
| Mini-Projects 0–3 | From the particle simulator to the percolation model, complete Chinese translations of the project specifications, all integrated into the **in-site OJ workbench** for online coding and grading. |
| Design Projects 4 and 5 | The two big projects before the end of term (NGrams/WordNet and BYOW, "Build Your Own World"), split into several items following the official phases, each with its own page. Project 4 (4A–4D) is integrated into the **in-site OJ workbench**, while Project 5 (BYOW) is an open-ended interactive project completed locally. |
| Midterms & Final Exam | The platform provides **3 built-in timed assessments** (Midterm 1, Midterm 2, and Final, located inside the corresponding exam items, auto-graded with explanations), along with a guide to using the official exam archive (by term and by topic). |

## Suggested study order

Following the official schedule, there are two lectures per week: watch the lecture video or read the in-platform handout → do the lecture's practice questions → do that week's discussion (do the problems before looking at the solutions) → do the homework → do the project when one is scheduled. Finishing the course takes about 16 weeks; a pace of 10–15 hours per week works well.

The homework and mini-projects are the core value of this course — write them yourself, and do not copy from solution repositories.

## Environment and tools

- **In-site OJ workbench (recommended)**: The platform includes **12 Java / JUnit OJ assignment packs (32 problems total)** covering all core coding homeworks and Projects 0–4. Open the corresponding item to code, run samples, and submit directly in your browser without waiting to set up a local environment.
- When setting up locally, start with **Homework 1**: it is the environment-setup assignment, walking you through installing Git, IntelliJ IDEA, Java 25 (Microsoft OpenJDK 25), and configuring your assignment repository.
- The official workflow: keep your code in your own private GitHub repository, pull starter code from the `skeleton` remote each time, and run JUnit tests in IntelliJ.
- **Studying outside Berkeley**: the beginning of Homework 1 has a "platform supplement" explaining how off-campus learners can replace the official beacon registration and Gradescope grading with their own private repositories — follow it, and keep your assignment code private.
- Each time you open a new assignment, reconfigure the library dependencies in IntelliJ following the "assignment workflow" once more (summarized in Task 8 of Homework 1).

## If external links do not open

- The platform already has translations of the textbook, homework, and project pages, so dead links do not block studying.
- The starter code lives in the GitHub repository Berkeley-CS61B/skeleton-sp26; if GitHub is hard to reach, look for mirrors on gitee or similar platforms, or retry.
- Past exam papers are hosted on Google Drive; if you cannot open them, do the in-platform discussion problems and the examprep worksheets first — they cover the same exam question types.

## How to check your own progress

- For each week's discussion, do the problems under time pressure first, then compare against the official solutions.
- Before the midterms and the final, first take the **in-site timed assessments** inside the corresponding exam items (3 exams: Midterm 1, Midterm 2, and Final, with automatic timing and grading; scoring 70% or above on the Final earns a completion certificate), and optionally practice further with past papers from the official exam archive.
- A coding homework or project is considered done when all tests pass on the **in-site OJ workbench** or locally (the official autograder on Gradescope runs the same tests).

## Academic honesty

The course asks you not to publish your homework and project code publicly (this is an explicit course rule). Keep your code in a private repository, and do not use the solution repositories circulating online.

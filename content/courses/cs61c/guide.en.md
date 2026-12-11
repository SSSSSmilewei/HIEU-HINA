# Before You Start: How to Learn This Course

> This page is a study guide written by the HIANA team (a platform supplement). Course content is organized from the official UC Berkeley CS61C Fall 2026 schedule and Course Notes (© CS61C course staff, CC BY-NC-ND 4.0); Chinese translation by HIANA (unofficial translation for non-commercial study).

CS61C stands for Great Ideas in Computer Architecture (Machine Structures), and is the third course in the CS61 series at UC Berkeley. It answers one question: how does the C program you write become machine code step by step and run on a processor?

## Which Semester Is the Content on This Site Organized By?

The course content on this site is organized according to the official schedule for **Fall 2026**, and the instructor is Dan Garcia. This semester was chosen because: the official websites for earlier semesters (Fall 2025 and before) have been moved to servers that require a Berkeley account to access, and Fall 2026 is currently the latest version fully open to the public; at the time this page was compiled, the semester was nearing its end, and materials for lectures, labs, and discussion sections had all been released.

Two notes:

- The lecture videos are public recordings from previous semesters (Fall 2020, Summer 2020, with Chinese-English subtitles on Bilibili), not from this semester; the “Lecture Video” for each lecture is matched by topic to the corresponding lecture from a previous semester, so the order may differ slightly. This semester’s official videos are on the Askademia platform, which is generally inaccessible from mainland China, and are not hosted on this site.
- After the semester ends, the official site will move the pages for the old semester to servers that require a Berkeley account, at which point links beginning with `cs61c.org/fa26/` may stop working. The official course notes (notes.cs61c.org) are an independent website and are unaffected; the course introduction also lists backups for previous semesters.

## Lecture Notes Support Chinese / English / Chinese-English Side-by-Side

The on-site lecture notes for each lecture are the **official Course Notes**: the original English text is compiled by a generation script in the order of the official table of contents, without rewriting (© CS61C course staff, CC BY-NC-ND 4.0); the **Chinese translation** was completed in bulk by the Haina Association using machine translation and revised after spot checks, corresponding paragraph by paragraph to the original text. Use the language setting at the top of the page to switch between **Chinese / English / Chinese-English side-by-side** (in side-by-side mode, one paragraph in English followed by one paragraph in Chinese; code, formulas, and file names are not translated). The translation is an unofficial translation and is for internal non-commercial study and exchange at this school only; in case of discrepancies, the original English text prevails. If reading English is difficult, you can also study alongside the lecture videos on Bilibili (with bilingual Chinese-English subtitles).

Each section of the official notes includes explanations, diagrams, and "Exercises" official practice problems, with the official solutions collapsed on the page—try them yourself first, then expand to compare.

## What Each Entry Is

| Item | Description |
|---|---|
| Lectures | 40 lectures (3 of which are guest lectures, marked on the site as optional). Each lecture on the site has the official course notes body text (bilingual), lecture video (Bilibili), and practice problems; the few lectures without official notes (Lectures 1, 35, 38, 39, 40) are bilingual key-point pages compiled on the site. |
| Discussion | Paper-and-pencil practice: each session's page on the site is a selection of the official worksheets and pre-class self-check quizzes (with official answers); the complete official PDFs (worksheets, pre-class self-check quizzes, reference answers) are linked in the item links, and there are also explanation videos from the Spring 2024 semester. Marked on the site as optional, but very suitable for consolidation. |
| Lab | Hands-on machine exercises: C language debugging, RISC-V assembly, Logisim circuits, parallel programming. **The labs that can be auto-graded (Labs 1–4, 7, and the cache exercise) are all included in the assignment workbench**: write on the site, submit on the site, graded by official (or officially adapted) tests; the Logisim labs (5, 6) require drawing circuits, the site explains the approach clearly, and they are completed locally. |
| Homework | Official homework is on the PrairieLearn platform, open only to enrolled students, and the problems are not public. Each homework item states the scope of the official exam problems and the on-site substitute practice (discussion problems, lecture practice problems, past exam questions). |
| Project | snek (C language) and CS61Classify (RISC-V assembly), the two major assignments, **are done in the on-site assignment workbench** (graded by official tests); CS61CPU (Logisim processor) requires drawing circuits locally; the optional 61kaChow (performance optimization) has practice on the site for each of its test points. |
| Exams | Quizzes (Quest), the two parts of the midterm, and the final exam. **The site provides one timed mock assessment each for the midterm and the final** (adapted from official past exam questions, accessed from the item pages); the official Past Exams page (from 1997 onward, most with official solutions) is the best material for review. |

## Suggested Study Order

For each lecture: read the official course notes (or watch the lecture recording) → do the official exercises at the end of the notes and the on-site practice problems → do that week's discussion section problems → do that week's lab (on the workbench or locally) → when it is time for a project, do the project. Before the midterm and final, first do the on-site timed mock assessments, then use the past papers in Past Exams to self-test (with solutions).

The entire course is divided into five parts: number representation and C (Lectures 1–8), RISC-V assembly (Lectures 9–15), digital circuits and processors (Lectures 16–25), caches (Lectures 26–29), and parallelism and virtual memory (Lectures 30–37).

## Prerequisites

You need to be able to write programs and understand basic data structures (linked lists, arrays). It is recommended that you first complete CS61A and CS61B, or first complete CS50x.

## Environment and Tools

- **You can complete the course without installing an environment**: All C and RISC-V coding problems are written and graded in the in-site workbench (C uses gcc in a sandbox, RISC-V uses the official Venus simulator).
- To do it on your local machine: the C language portion requires gcc, gdb, and Valgrind (WSL is recommended on Windows); for the RISC-V portion, you can use the official online simulator Venus (it runs in the browser); the digital circuits portion uses Logisim Evolution, and Lab 5 will guide you through installing it.
- The official Reference Card summarizes RISC-V instructions and encodings; keep it handy when writing assembly.
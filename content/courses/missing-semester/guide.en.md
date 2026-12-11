# Before You Start: How to Take This Course

> This page is a study guide written by the HIANA team (a platform supplement). Lecture notes are adapted from MIT CSAIL [The Missing Semester of Your CS Education (2026 Edition)](https://missing.csail.mit.edu/) (CC BY-NC-SA 4.0); Chinese translation by HIANA (unofficial translation for non-commercial study).

**The Missing Semester of Your CS Education** is a practical developer-tools course taught at MIT CSAIL. University CS curricula typically focus on algorithms, systems, and mathematical theory, while rarely teaching how to master the everyday tools you actually spend hours using: the shell and command-line environment, editors and language servers, debugging and profiling, Git version control, packaging and shipping code, code-quality tooling, and modern agentic coding.

## Which edition the in-platform content follows

All 9 lectures on this platform follow the newly revised **January 2026 (IAP 2026)** official curriculum (`missing.csail.mit.edu/2026/`). Compared with the classic 2020 edition, the 2026 edition has been substantially rewritten and modernized:

- It preserves and updates the five foundational lectures on **the Shell, Command-line Environment, Development Environment and Tools, Debugging and Profiling, and Version Control (Git)**;
- It adds four lectures reflecting modern software engineering workflows: **Shipping Code, Agentic Coding, Beyond Code, and Code Quality**.

Every lecture page includes full **Chinese / English / Bilingual** notes, along with all original hands-on exercises at the end of each lecture.

## If YouTube videos do not open

The official lecture recordings are hosted only on YouTube (English audio) without an official domestic mirror. Even if YouTube is unreachable from your network, **it will not block your study at all**:

1. **Follow the in-site bilingual lecture notes**: The official written notes for this course are remarkably thorough and self-contained, covering virtually every command, concept, and demonstration from class—often in even greater detail than the videos. You can read all 9 lectures directly on this platform.
2. **Practice hands-on in a real terminal**: The best way to learn developer tools is by doing, not just watching. Open a terminal (macOS/Linux terminal, or WSL2 / Git Bash on Windows), run the commands and scripts as you read, and work through the exercises at the end of each lecture.
3. **Use built-in manuals**: Whenever you encounter an unfamiliar flag or tool, check `man <command>`, `<command> --help`, or `tldr <command>`—building that habit is one of the central lessons of this course.

## 74 in-class practice questions and assessment policy

- **74 practice questions**: All 9 lectures are paired with **74 in-site practice questions** (multiple-choice and short-answer) covering core commands, workflows, and common pitfalls. After reading each lecture and trying the exercises in your terminal, complete the practice questions below the page to lock in what you learned.
- **Why there is no timed exam**: Because this is a hands-on developer-tools course, real mastery means being able to use these tools comfortably in your own terminal, editor, and repositories—not memorizing flags under a countdown timer. For that reason, this course intentionally has **no timed final exam and no OJ coding workbench**; use the written notes, end-of-lecture hands-on exercises, and all 74 practice questions as your self-check.

## Suggested study order and time commitment

All 9 lectures take roughly **15–25 hours** in total. It works great either as a warm-up before other CS courses or as a focused 1–2 week study sprint:

1. **Build the foundation first (Lectures 1–5)**: Study the Shell, Command-line Environment, Development Environment (including Vim and LSP), Debugging and Profiling, and Git in order. Start applying each tool in your daily coding right away.
2. **Add modern engineering workflows (Lectures 6–9)**: Continue through Shipping Code, Agentic Coding, Beyond Code, and Code Quality (formatting, linting, testing, CI, and regular expressions).
3. **Treat it as a living reference**: You do not need to memorize every shortcut or flag on the first pass. What matters most is building a mental map of what tools exist and when to reach for them, then coming back to these notes whenever you need a refresher.

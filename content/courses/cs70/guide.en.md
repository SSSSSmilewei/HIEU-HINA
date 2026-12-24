# Before You Begin: How to Take This Course

> This page is a study guide written by the HIANA team (a platform supplement). Course notes and exercises are adapted from UC Berkeley [CS 70 (Fall 2026)](https://eecs70.org/); Chinese translation by HIANA (unofficial translation for non-commercial study).

CS 70 is formally titled CS 70: Discrete Mathematics and Probability Theory at UC Berkeley, the core math foundations course of Berkeley's EECS major. This site's edition is assembled from the public **Fall 2026** course notes (Note 0 through Note 27 — Note 14 is an official joke placeholder with no content), homeworks, and discussion worksheets on the official site [eecs70.org](https://eecs70.org/); the lecture videos are the official Spring 2015 classroom recordings (taught by Professor Umesh Vazirani, bilingual subtitles).

The great strength of this course is that it never stops at pure theory: every module connects the theory to a real algorithm, so CS students build a solid foundation while stepping outside the cold formal symbols and feeling what the theory is actually for:

| Theory | Application |
|---|---|
| Logic and proofs | The stable matching algorithm |
| Graph theory | Network topology design |
| Elementary number theory | The RSA cryptosystem |
| Polynomial rings | Secret sharing and error-correcting codes |
| Probability theory | Hash tables, load balancing, Markov chains |

## Three Language Modes

Every note page can be displayed in three modes — Chinese, English, or side-by-side bilingual — switchable in the site settings and remembered per person:

- **Chinese**: translations of the official notes; slips found in the original are corrected with a translator's note.
- **English**: the original official notes (Fall 2026 edition).
- **Bilingual**: within each section, the English original sits above and the Chinese translation below; code and formulas are shared between the two.

All translations are unofficial, provided for non-commercial study within the association only, and remain the property of their original authors.

## Course Structure: 27 Notes, Two Halves

The course runs 14 weeks by the official calendar, in two halves:

- **Discrete mathematics (Weeks 0–7)**: introduction to proofs → propositional logic and proof techniques → mathematical induction → modular arithmetic → Euclid's algorithm, Fermat's little theorem, and the CRT → RSA → polynomials → secret sharing and error-correcting codes → graph theory → stable matching → countability → computability (the halting problem). The half ends with the **midterm quiz**.
- **Probability theory (Weeks 8–14)**: counting → discrete probability → conditional probability and Bayes' rule → inclusion-exclusion and combinations of events → random variables and expectation → linearity of expectation and important distributions → variance and covariance → concentration inequalities and the law of large numbers → continuous probability → the Gaussian distribution and the CLT → Markov chains. The course ends with the **final quiz**.

Each official note has one on-site page with practice problems; the original homeworks (HW 0–13) and discussion worksheets (Disc 0–13), with official solutions, are linked from each page. If you have the time, by all means download and work them — CS70's own advice, quoted verbatim, is to "study the notes until you were able to comfortably reproduce all of the proofs."

## Videos and Semesters

- The notes, homeworks, worksheets, and quizzes follow the **Fall 2026** official site; the lecture videos are the **Spring 2015** classroom recordings (their content tracks the current notes closely, except for a few topics those years did not cover — see below). Videos are attached to note pages by topic, with the recording date shown; they do not follow the note numbering exactly.
- **Markov chains** (Notes 26 and 27) entered the course after 2015 and have no 2015 recording; those two notes rest on the on-site pages, with links to the interactive visualizations the course recommends.

## Suggested Order of Study

For each note: read the on-site bilingual page → rewrite the key proofs on paper by yourself (being able to reproduce them is the bar) → do the practice problems → (if you have the time) do the corresponding homework and check against the official solutions.

The course has 27 notes; at two to three notes per week it takes about 14 weeks.

## Practice and Assessment

- The practice problems on each page are adapted from the official homeworks, discussion worksheets, and past exams, and are answered directly in the browser: click an option for multiple choice, type an answer for fill-in-the-blank; correct answers are recorded in your study history. They are comprehension checks only, with no attempt limit. Every numeric answer has been verified by an actual Python / SymPy computation.
- The course has two timed assessments, adapted from official past exams:
  - **Midterm quiz** (`cs70-mt1`): the discrete mathematics half (Weeks 0–7), 90 minutes;
  - **Final quiz** (`cs70-final`): the whole course including probability and Markov chains, 180 minutes; scoring 70% or above earns the association's completion certificate.
- The timer starts when you begin and the paper is submitted automatically when time runs out; the AI assistant is disabled while an assessment is in progress. After submission you can see your score, the correct answers, and the explanations; you may retake, and the best score counts.

## Where to Find Homeworks and Solutions

Each note page links the original homework (PDF), homework solutions (PDF), discussion worksheet (PDF), and worksheet solutions (PDF) from eecs70.org, with the weekly correspondence shown on the page (e.g. Week 2 pairs HW 2 with Disc 1). If a link fails: Berkeley cleans up old files at the end of each semester; the same materials are usually available on a past-semester mirror such as [sp25.eecs70.org](https://sp25.eecs70.org/) or [fa24.eecs70.org](https://fa24.eecs70.org/).

## If an External Link Does Not Work

- For lecture videos, prefer the Bilibili source (bilingual subtitles); if it fails to load, switch to the "official YouTube" source on the same page (the official Spring 2015 playlist).
- The official YouTube videos require access to the international network; if that is unavailable, the Bilibili source is enough.
- Pages with many formulas are best read on a desktop; long formulas scroll sideways on phones.

## Formulas

Mathematical formulas render correctly on the website. The mobile app cannot render formulas yet and shows the raw LaTeX source, so this course is best read on the web.

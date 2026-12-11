# Study Guide: How to Take This Course

> This study guide was written by the HIANA association based on the structure of MIT OpenCourseWare RES.6-007. Course material © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0; guide text © HIANA, for non-commercial study within the association only.

## What This Course Is

Signals and Systems is the introductory course to analog and digital signal processing, and the shared mathematical foundation for communications, speech and image processing, control, and machine learning. The lecturer, Alan V. Oppenheim, is the author of the field's standard textbook (Oppenheim & Willsky, *Signals and Systems*, 2nd ed., Prentice Hall) — this course is the author teaching his own book. The in-site content follows the **MIT OCW Scholar version, Spring 2011 (RES.6-007)**: all 26 official video lectures, 26 official lecture notes, and 26 official problem sets (one per lecture, all with official solutions) are public materials.

The whole course has one storyline: **decompose a signal into a sum of elementary signals, and let a linear time-invariant (LTI) system respond to each of them**. The first half uses shifted impulses as the elementary signal, which yields convolution; the second half uses complex exponentials, which yields the Fourier series, the Fourier transform, the Laplace transform, and the z-transform. Sampling, modulation, filtering, and feedback tie the story to engineering practice.

## Order of Study

1. **Prerequisites**: single-variable calculus (integration, series) and a little linear algebra (complex arithmetic must be fluent: Euler's formula, magnitude and phase). The discrete-time half needs only high-school sequences.
2. **Proceed lecture by lecture**: the 26 lectures are organized into modules (signals and systems → Fourier analysis → modulation and sampling → transform-domain analysis → feedback). For each lecture, follow the fixed loop: watch the video (the Bilibili version with Chinese subtitles first, or the official YouTube original) → read the in-site notes (a translation and adaptation of the official lecture notes) → do the in-lecture practice questions → read the matching textbook sections (each lecture entry lists the exact sections).
3. **The official problem sets**: OCW's 26 problem sets (with solutions) are the most valuable and most easily overlooked material of this course. After each lecture, pick 3–5 problems to work on paper, then check against the official solutions — the files are linked in each lecture's entry and in the assignment entries.
4. **In-site programming assignments**: the four in-site OJ packs (convolution and LTI systems, Fourier analysis, sampling and filtering, transform-domain analysis) turn the core algorithms of the course into runnable, judgeable code. Plain Python (no numpy needed) is enough; read the pack intro before coding.

## How Assignments Are Submitted and Judged

- Every task in each pack can be written, run, and submitted in the in-site workspace; the judge returns AC/WA per test case, and floating-point tasks are compared with a tolerance of $10^{-4}$. Your first submission puts the starter code into your repository, and every accepted (AC) submission is committed automatically.
- Every task has three levels of hints (direction → key step → pseudocode); unfold them one at a time when stuck, and use the AI Q&A and pin discussion when needed.
- The explanation unlocks after you pass. Hidden tests exist beyond the public cases — passing the public case is not full credit, so construct your own test data too.
- The 26 official problem sets are not judged in-site (they are pen-and-paper derivations); download the PDFs from the entry links and work them yourself.

## Final Assessment

After all 26 lectures, take the **timed final quiz** at the end of Part 5: 22 questions in 60 minutes, 100 points total, passing line 70%. The questions are adapted from the official problem sets and the central conclusions of the course; review each lecture's summary before starting. AI assistance is disabled during the quiz, but you may consult the lecture notes; grading is immediate, retakes are allowed, and the best score counts.

## If Videos or Links Don't Open

- The primary video source is the Bilibili collection (26 episodes, matching the official lectures one-to-one); the backup is the official YouTube original. If a Bilibili episode fails, use the YouTube source or find the lecture on the course homepage (see the entry links).
- If an OCW PDF link fails, it is usually a network hiccup: MIT OCW is directly reachable, and every file is also reachable from the course homepage (Lecture Notes / Assignments pages). File names and numbers (e.g., MITRES_6_007S11_lec04.pdf) are stable.
- There is no official e-book; the "textbook reading" links list exact sections per lecture. Having the book helps, but the videos and notes suffice for the main line.

## Suggested Pace

Two lectures per week (about 1 hour of video plus 2–3 hours of notes and exercises each), finishing the main line in 13 weeks; do the four programming packs after Lectures 6, 11, 19, and 24 respectively, budgeting one evening each. The total is about 60–70 hours, consistent with the csdiy estimate of "50–70 hours". Do not skip the derivations — every formula in this course gets used later.

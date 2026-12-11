# Before You Start: How to Take This Course

> This page is a study guide written by the HIANA team (a platform supplement). Lecture notes and problem specifications are adapted from Harvard [CS50x 2026](https://cs50.harvard.edu/x/) (CC BY-NC-SA 4.0); Chinese translation by HIANA (unofficial translation for non-commercial study).

CS50x stands for **CS50's Introduction to Computer Science**, taught by Professor David J. Malan at Harvard University. It is a classic introductory course designed for beginners with no prior experience: starting from visual block programming in Scratch in Week 0, it takes you step by step through C, arrays, algorithms, memory and pointers, data structures, Python, SQL databases, HTML/CSS/JavaScript, and Flask web development, culminating in your own Final Project.

## Which edition the in-platform content follows

The in-platform lecture notes, problem specifications, and practice questions follow the official **CS50x 2026** edition (based on Harvard's Fall 2025 on-campus recordings, published at `cs50.harvard.edu/x/`).

- Every weekly lecture page provides full **Chinese / English / Bilingual** notes along with in-page practice questions so you can immediately check your understanding of key concepts.
- Official videos are released in English on the course website and YouTube; community Chinese-subtitled mirrors are also available on Bilibili (search links are included in each lecture item).

## Division of work between the in-site OJ workbench and cs50.dev

CS50x includes 10 problem sets (Weeks 0–9) plus a Final Project. So that you can practice smoothly even without a fast overseas connection, this platform integrates the core coding and SQL problems from **Weeks 1–7 (W1–W7)** into the in-site OJ workbench, while visual and web projects are best completed in the official cloud environment or locally:

| Stage | Recommended workflow | Notes |
|---|---|---|
| Week 0 (Scratch) | Official Scratch web/desktop editor + `submit.cs50.io` | Visual block programming; export a `.sb3` file to save or submit. |
| Weeks 1–7 (C, Python, SQL) | **In-site OJ workbench** (recommended) or `cs50.dev` | 7 assignment packs with 21 coding/SQL problems (including Mario, Cash, Credit, Caesar, Substitution, Plurality, Runoff, Volume, Filter, Inheritance, Speller, DNA, Songs, Movies, and Fiftyville). Write code, run samples, and submit directly in your browser without configuring a local compiler or proxy. |
| Weeks 8–9 (HTML/CSS/JS, Flask) | `cs50.dev` (GitHub Codespaces) or local VS Code + Python | Involves interactive web pages and dynamic Flask web apps that require previewing in a browser. |
| Final Project | Local dev environment or `cs50.dev` | Open-ended capstone: design and build a complete software project of your own. |

> Tip: After finishing Weeks 1–7 on the in-site OJ, if you also want to earn Harvard's official free certificate, you can copy your passing solutions into `cs50.dev` and submit them to `submit.cs50.io` using `check50` and `submit50` as instructed on the official site.

## Suggested study order and time commitment

Completing the full course takes roughly **100 hours** (about 10 hours per week over 10–12 weeks; if you are completely new to programming, pacing it across 14–16 weeks is completely normal):

1. **Watch the lecture or read the notes**: Watch the weekly lecture video (or read the bilingual notes directly on this platform) and type along with the lecture code examples.
2. **Do the practice questions**: Complete the practice questions attached to each lecture item to make sure you have no gaps in core concepts (such as pointers, recursion, algorithmic complexity, and SQL joins).
3. **Solve the weekly problem set**: For Weeks 1–7, code and submit directly in the in-site OJ workbench on each problem set page; for Weeks 8–9, build the web pages and Flask apps locally or on `cs50.dev`.
4. **Final Project and Final Exam**: Once you finish the weekly modules, take the in-site **timed Final Exam** inside the Final Project item (60 minutes covering C, algorithms, memory, data structures, Python, SQL, web, and security; 70% to pass), and build your own Final Project.

## If external links or videos do not open

- **All notes and problem statements live on-site**: All 11 lecture notes and every problem specification are hosted in full on this site with bilingual support, so unreachable Harvard or YouTube links will not block your study.
- **Video alternatives**: If YouTube is unreachable, use the Bilibili search links attached to each lecture item to find Chinese-subtitled recordings, or learn directly from the in-site notes paired with hands-on coding.
- **Environment alternatives**: If `cs50.dev` or GitHub is slow or unreachable, you can complete all of Weeks 1–7 on the in-site OJ workbench, and run Weeks 8–9 locally with VS Code and Python (`pip install flask` and `flask run`) for the exact same development experience.

## Academic honesty

CS50x takes academic honesty seriously: you are welcome to discuss ideas and debugging strategies with peers, the HIANA community, or the official CS50 Duck (`cs50.ai`), but **do not copy complete solutions from others or general-purpose LLMs**. Working through and debugging every C and data-structures assignment yourself is where the real value of this course comes from.

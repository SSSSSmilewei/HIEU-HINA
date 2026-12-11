# Before You Begin: How to Take This Course

MIT 6.5840 is formally titled MIT 6.5840 Distributed Systems (the course was numbered 6.824 before 2023), taught by Professors Robert Morris and Frans Kaashoek of MIT's PDOS group. This site's edition follows the **Spring 2026** schedule, official lecture notes, and the classic papers assigned to each lecture on the official course home page; the lecture videos are the official classroom recordings from Spring 2020 / 2021 (MIT no longer publishes recordings for recent years — see "Videos and semesters" below).

Each lecture is built around a close reading of one classic distributed systems paper (MapReduce, GFS, Paxos, Raft, ZooKeeper, Spanner, FaRM, Bitcoin, and others), through which the course teaches the core principles of distributed system design: fault tolerance, replication, consistency, and the trade-offs between performance and consistency. The five programming labs walk you through building a distributed key/value store based on the Raft consensus algorithm, letting you experience the randomness and complexity of concurrency and distribution in many hours of painful debugging.

## Three Language Modes

Every lecture note page can be displayed in three modes — Chinese, English, or side-by-side bilingual — switchable in the site settings and remembered per person:

- **Chinese**: written in Chinese from the official lecture notes, weaving in the key points of the assigned paper; structured one-to-one with the official English text.
- **English**: an edited version of the official English lecture notes.
- **Bilingual**: within each section, the English text sits above and the Chinese below; code and formulas are shared between the two.

All Chinese content is unofficial translation and adaptation, provided for non-commercial study within the association only, and remains the property of its original authors.

## What Is in Each Lecture

| Item | Description |
|---|---|
| Lecture video | Bilibili recordings from Spring 2020 (Chinese subtitles) as the primary source, with the MIT official YouTube channel as a switchable source; a few recently added lectures have no public recording (see below). |
| Notes | A bilingual write-up of the official lecture notes (`notes/*.txt`) together with the key points of the paper, switchable across the three language modes. |
| Paper | The classic paper assigned to the lecture (PDF); the official paper questions are adapted into the practice problems. |
| Lab guidance | Three Go labs you can write, submit, and have auto-graded right on this site (MapReduce, the Raft core state machine, and a linearizable key/value service), plus bilingual architecture guides for the three official local labs. |

## Videos and Semesters

- The notes, schedule, papers, and lab requirements follow the **Spring 2026** official home page; the lecture videos are classroom recordings from **Spring 2020 / 2021** (the MIT official YouTube channel "MIT 6.824: Distributed Systems" and Bilibili re-uploads). The lab numbers mentioned in the recordings (e.g. "Lab 2 is Raft") differ from the 2026 numbering; follow the correspondences given in the items on this site.
- Lectures added in recent years (Paxos, linearizability, IronFleet formal verification, AWS Lambda, Ray, Byzantine fault tolerance) have no public recording (the official 2024 and 2025 schedules provide none for these topics either); those lectures rest on the on-site notes and the papers. The lab Q&A session is covered by the Spring 2021 Lab 2 Q&A recording. All five topics in the optional "Classics from 2020" module (VMware FT, Aurora, Frangipani, Spark, COPS) have 2020 recordings.

## Suggested Order of Study

1. For each lecture, watch the video (when available), read the on-site notes, and then **read the paper closely** — the soul of this course is reading the papers; the notes are only a guided tour.
2. Do the practice problems on the note page (adapted from the official paper questions) to check that you have grasped the key designs of the paper.
3. Do the labs in order: the on-site OJ labs (Lab 1 MapReduce → Lab 2 the Raft core state machine → Lab 3 the linearizable key/value service) involve zero setup — you write Go in the browser, submit, and see the verdict; the official local labs (the key/value server, the full Raft implementation, the sharded store) are done on your own machine with a Go toolchain, following the on-site bilingual architecture guides.
4. After Lecture 21, take the final quiz.

The course has about 21 lectures plus 6 labs; at two lectures per week it takes roughly 11 weeks. The labs — Raft in particular — usually take more than half of the total time.

## Go and Lab Environments

- **On-site OJ labs** require no installation: you write Go in the workbench, and on submission it is compiled with `go build` and run in the grading sandbox, comparing output byte by byte. Grading supports a single `main.go` that reads standard input and writes standard output; the problem page spells out the input/output format.
- **Official local labs** require Go (1.13 or newer; the latest version recommended) on your machine: after `git clone`-ing the official lab repository, run `go test -race -T 10s` in the lab directory (the official requirement keeps `-race` on the whole time; data races count as failures). Windows, macOS, and Linux all work; see each lab's on-site architecture guide for concrete steps.
- New to Go? Before Lecture 2, work through the official [A Tour of Go](https://tour.golang.org/), then read the notes for Lecture 5 (Russ Cox's Go patterns lecture).

## Practice and Assessment

- The practice problems for each lecture are adapted from the official paper questions and are answered directly in the browser; correct answers are recorded in your study history. They are comprehension checks only, with no attempt limit.
- The course has one **final quiz** (150 minutes), adapted from MIT's official past exams (2020–2025), covering all lectures and labs. Scoring 70% or above earns the association's completion certificate. The timer starts when you begin and the paper is submitted automatically when time runs out; the AI assistant is disabled while the quiz is in progress. After submission you can see your score, the correct answers, and the explanations; you may retake the quiz, and the best score counts.
- Lab grading: on-site OJ labs return a verdict (AC / WA / TLE / RE / CE) immediately on submission, and AC'd code is committed to your association repository automatically; official local labs count as done when the official tests pass locally — keep the code in your repository as well.

## Where to Find the Papers

Each lecture's "Paper (PDF)" link points to the public copy on MIT's site. If that link fails: most of the classic papers (MapReduce, GFS, Raft, etc.) are mirrored on the authors' home pages or on [pdos.csail.mit.edu](https://pdos.csail.mit.edu/6.824/papers/), or search for "paper title + pdf".

## If an External Link Does Not Work

- For lecture videos, prefer the Bilibili source (Chinese subtitles); if it fails to load, switch to the "official YouTube" source in the same video item — they are the same class.
- The official YouTube videos require access to the international network; if that is unavailable, the Bilibili source suffices for every recorded lecture.
- MIT's pages (schedule, notes, papers, lab handouts) occasionally load slowly; retry after a short wait. The on-site notes already contain the full content of the official notes; the links are for cross-checking only.

## Formulas

Mathematical formulas render correctly on the website. The mobile app cannot render formulas yet and shows the raw LaTeX source, so this course is best read on the web.

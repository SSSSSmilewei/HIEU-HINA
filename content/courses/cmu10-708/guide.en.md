# Study Guide

> This in-site study guide for CMU 10-708: Probabilistic Graphical Models was written by the Haina Association; it is not an official course document. The course and official materials are © the CMU 10-708 course staff and SAILING Lab; this unofficial translation and adaptation is for internal, non-commercial study at our school only and may not be redistributed.

## What this course is

**CMU 10-708: Probabilistic Graphical Models** is a graduate-level theory course at Carnegie Mellon University, taught by Eric Xing, with Maruan Pacheco (Al-Shedivat), Matt Gormley, and others contributing. It unifies the three fundamental questions — representation, inference, and learning — under graph structure: how Bayesian networks and Markov random fields compact a high-dimensional joint distribution into a factorization; how variable elimination and belief propagation answer probability queries exactly; how EM, variational inference, and MCMC approximate when exact inference is infeasible; and the probabilistic view behind deep generative models such as VAEs and GANs.

The in-site edition follows the core theory spine (representation → exact inference → learning → approximate inference → deep generative models) and anchors the "advanced machine learning" track of this platform. Official course site (Spring 2019): <https://sailinglab.github.io/pgm-spring-2019/>.

## Semester alignment of this course package

The lecture texts are translated from the official scribe notes (per-lecture student notes, published as web pages and quite detailed); the course structure follows **Spring 2019**:

- Lecture notes: official SAILING Lab note pages (English originals with paragraph-aligned Chinese translations in-site);
- Slides: official 2019 slides (linked lecture by lecture from the schedule page);
- Primary videos: a Bilibili collection with Chinese-English subtitles (Spring 2020 recordings in 28 parts; the 2020 syllabus closely mirrors 2019, mapped per topic in-site); alternate source: the official Spring 2019 YouTube playlist (English);
- Assignments: official HW1–HW4, whose classic algorithms are re-cast as pure-Python OJ problems in-site.

The videos (Spring 2020) and scribe notes (Spring 2019) are one year apart, but the core lectures (introduction, directed/undirected models, exact inference, parameter estimation and EM, HMMs, variational inference, sampling and MCMC, deep generative models) match topic by topic; this site aligns by topic, not by lecture number.

## Learning order and modules

1. **Representation and exact inference**: introduction to graphical models, Bayesian networks and d-separation, Markov random fields and the Hammersley-Clifford theorem, factor operations and variable elimination, sum-product belief propagation on trees; with Assignments 1 and 2.
2. **Learning and latent variables**: MLE/MAP with full observation, partial observation and EM, Gaussian mixture models; the forward-backward and Viterbi algorithms for HMMs; with Assignment 3.
3. **Approximate inference**: variational inference (ELBO and mean-field), sampling methods (importance sampling, Metropolis-Hastings, Gibbs); with Assignment 4.
4. **Deep generative models and the final exam**: wake-sleep, VAEs, GANs and flow models, plus the connection to score-based / diffusion models; ending with the timed quiz.

Expect 60–100 hours: about 35 hours of video, with the four in-site assignments and derivations taking the rest. The course is math-dense; **shore up probability theory first** (official prerequisites: probability and statistics, linear algebra, machine learning basics).

## How in-site assignments are submitted and judged

The official HW1–HW4 are theory-heavy with some programming. The in-site OJ assignments turn the course's core algorithms into pure-Python problems judged in a real sandbox:

| In-site assignment | Theme | Contents |
| --- | --- | --- |
| Assignment 1: Bayesian networks | HW1 theme | d-separation decision procedure, enumeration-based joint inference |
| Assignment 2: exact inference | HW2 theme | factor product and marginalization, variable elimination engine, sum-product belief propagation on trees |
| Assignment 3: HMMs and EM | HW3 theme | forward-backward, Viterbi decoding, Gaussian mixture EM |
| Assignment 4: approximate inference | HW4 theme | Gibbs sweeps on an MRF, mean-field variational inference and the ELBO |

- **Judging environment (important)**: the in-site sandbox runs **pure Python 3.11 (no NumPy)**; probability computations use native lists and loops. Algorithms that involve randomness (e.g., Gibbs) receive a fixed pseudo-random sequence or a deterministic decision rule in the problem statement, so judging is reproducible. Probability outputs are compared as floats with a $10^{-4}$ tolerance.
- Every problem has three-level hints; use AI Q&A and pin discussion when stuck.
- **The full official assignments** (derivations and proofs) should be done with the official assignment PDFs, linked from the assignment items.

## Study tips

- **Derivations are the main line**: the three d-separation cases, the factor tables of variable elimination, the ELBO expansion, the monotonic convergence of EM — every theorem deserves a paper re-derivation; in-site practice and the exam test exactly these.
- **Draw the graph before the formula**: sketch the model first (nodes, edges, cliques, active paths), then write the factorization; the Bayes-ball algorithm is more reliable than memorized rules for d-separation.
- **Use the alternate sources**: the Bilibili 2020 videos map topic by topic onto the 2019 notes; if a video source is unreachable, switch to the official YouTube source; the English original in the official scribe notes is authoritative.

> This page is the final-assessment description page written by the HIANA Association for Nanjing University's Generative Software Engineering course, Fall 2026. The official course materials © the Generative Software Engineering course group, Nanjing University (Yanyan Jiang, jyywiki.cn, CC BY-NC 4.0); this page and the in-site assessment are unofficial adaptations designed by the HIANA Association from the course content (assessment questions written by the HIANA Association), for internal, non-commercial study use within our university only, and must not be republished elsewhere. Where assessment content differs from the official materials, the official originals prevail.

## What the assessment is

After finishing the sixteen lectures and the in-site assignment packages, take one timed quiz to check that you have kept hold of the course's main thread. The assessment covers the key points of all sixteen lectures plus the judging conventions of the four in-site packages: 21 choice, multiple-choice, and fill-in questions, 100 points total, 60 minutes, pass line 70%. Questions are set from the official classroom content and the in-site problem statements. It is open-book but must be done independently — you may consult the notes, but AI must not answer for you; your best attempt counts, and after submission you can read an explanation for every question.

The paper has four sections: the course's main thread and prompt engineering (30 points); version management and git objects (25 points); agents and quality assurance (25 points); architecture, evolution, and ecosystem (20 points). Two thirds of the questions mirror mechanics you already met in the in-site packages — do the ten in-site problems properly and you have cleared most of this exam.

## Review guide

Go through it module by module; every item corresponds to material in the lecture pages:

- The course's main thread (lecture 1): the definitions of Intent, Spec, and Impl and the two layers of judgment; the QR-code Excel case, its failure and its turnaround; why locality of modification is the key criterion for AI slop.
- Prompts and context engineering (lecture 2): where everything the model sees comes from; defining "done" precisely; rules in the context competing for attention. Against the assignment package: the template engine's truthy semantics, missing-key behavior, and the context-trimming policy of "skip what does not fit and keep looking earlier".
- Version management (lectures 3–4): deriving snapshots from "I want to undo"; git's four object types (blob, tree, commit, tag) and the hash formula `SHA-1(type + space + byte length + \0 + content)`; the tree entry format and mode meanings (100644, 100755, 40000); what a branch essentially is; the definition of merge-base. Against the assignment package: the problems hash-object, tree-parse, and commit-graph are the exam points themselves.
- Agent-native development (lectures 8–9): the workspace as state and the agent as state transition; checking every transition (rediscovering CI/CD); the ReAct Thought → Action → Observation loop; the MapReduce-style trade of freedom for convenience; why Everything Is a Plugin is hard — coordination. Against the assignment package: react-harness's protocol checks and tool-scheduler's scheduling and deadlock output.
- Quality assurance and analysis (lectures 11–13): the division of labor between local tests and user acceptance; how coverage is computed (statement union, branches, per trace); why one invariant beats countless runs; Everything is a state machine; propositions as types, proofs as programs. Against the assignment package: the output formats and computation rules of coverage, diff-fuzz, and eval-metrics.
- Architecture, evolution, and ecosystem (lectures 5–7, 10, 14–16): the software crisis and the process-as-data-dependency view; both faces of the MVP; "good architecture designs a solution space"; the motive behind MVC layering; architecture that survives time; online migration and rollback; maintenance and governance in open source; "Implementation is just a cache".

## Answering tips

- Fill-in questions are graded by exact match against the source wording: write numbers plainly (for example `50`, `0.6667`) and English terms in English (for example `Observation`, `tag`); case and extra spaces are normalized, but a paraphrase that differs in wording scores nothing — follow the source phrasing in the review guide.
- For questions involving computation (coverage, precision), the numerator and denominator are all in the question — hand calculation is enough, no programming needed.
- Multiple-choice questions score only with the exact full set: missing, extra, or wrong selections all score zero; when unsure, leave an option unselected.

## After the exam

Every question comes with an explanation after submission, pointing to the lecture and related in-site problem. Falling short of 70% is fine: reread the lecture pages the explanations point to, redo the matching assignment-package problems, and come back. The real graduation work of this course is your three labs — the assessment only helps you confirm the main thread is intact.

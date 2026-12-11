> This page is the in-site lab description page written by the HIANA Association for Lab 3, "Distill Yourself", of Nanjing University's Generative Software Engineering course, Fall 2026. The official lab description © the Generative Software Engineering course group, Nanjing University (Yanyan Jiang, jyywiki.cn, CC BY-NC 4.0); this page is an unofficial digest prepared from the official lab description and course notes, for internal, non-commercial study use within our university only, and must not be republished elsewhere. The official description prevails on what the lab requires.

## Background of this lab

Labs in this course are advisory and carry no grade. Lab 3 partially overlaps with Lab 1, and it needs the Deep Research Agent from Lab 2 to help with design, usage, and memory maintenance; the hope is that this agent keeps getting better as you use it, and even becomes part of your research and work.

When you use the personal assistant you built yourself, it regularly delights you — and regularly horrifies you. The model has read everything and survived brutal post-training, but this "exam-taking champion" has no mortal flesh: it does not truly know the hardships of the world, and genuine empathy is still beyond it — so you keep correcting its verbal tics, over and over. Worse, when the same problem reappears, you have to correct it again from scratch; sometimes you carefully tuned a prompt downloaded from the internet and finally gave the model a touch of "human feel", but then the model or the harness got upgraded, and everything snapped back overnight.

The good news: the way "people" get evaluated in the future may well be your Agent Trajectory. You have been quietly collecting the agent's outputs and your quarrels with it; if not, no worries — use your agent deeply for a short while, and you will have gathered the "feedback training data" for it to achieve recursive self-improvement (RSI). It is time to distill yourself.

## Requirements of the lab

> 🗒️ **Requirement: implement systematic prompt optimization** — implement a general process that gives your agent an automatic "evaluate-improve" loop: you can keep growing a dataset of good and bad feedback, and keep tuning how closely the agent's outputs align with yours.

One slightly cruel fact: in this lab, a stronger base model yields significantly better results; but whatever model you use, you can achieve a positive effect.

### A benchmark that keeps growing

Feedback signals are what sustain a continuously learning system. You need to record your behavioral preferences as a benchmark that the agent can run against and improve itself on, over and over. Preferences can come from two kinds of material —

- A document or answer you personally produced for some task. If the model, given the task description, can produce what you would say, that is full alignment with you; but hand the same task to the same person at different times and, with different circumstances, the answers will differ, so "full alignment" is impossible. Fortunately a person's way of thinking stays consistent for a stretch of time, which makes "does it get the right ideas" a reasonably fair criterion.
- A chat log about some task, in which you kept correcting the model's behavior afterwards. The model's wrong decisions can be listed as negative feedback, and repeating the same class of mistakes becomes a deduction. Be careful here: some corrections carry task context you never spelled out to the model — one of the standing problems of personal-agent long-term memory is that agents may blow a qualified correction up into a universal rule and degrade the experience.

Once you fix an easy-to-maintain format (plain-text or Markdown files in the file system are recommended), you can keep extending the benchmark whenever you are in the mood; you may of course later spot problems and flaws in older entries and revise them accordingly.

### Distill yourself

The premise: the base model already has enough reasoning ability for hard work; it only needs steering in one particular direction — aligning with your experiences and preferences may take a none-too-short prompt. Combine it with the Deep Research Agent from Lab 2 (which thinks more deeply on top of a knowledge base), keep improving that prompt, and let your agent align with you more and more.

What you are searching for is, in essence, a **prompt**: one that makes the model produce outputs consistent with your way of thinking, while the benchmark from the previous section provides the basis for judging prompts. A basic loop —

- Have the agent complete the given task in an isolated context (it cannot see your outputs).
- Compare the main differences between the agent's output and yours.
- Modify the prompt and re-run; check whether the result improves; repeat until aligned.

The loop yields some positive effect, but falls into familiar failure modes easily. First, AI often sees the surface and misses the essence: when you read papers in your own field, you start from the boundary of what you already know and distill concrete scenarios, problems, and motives — a simple prompt cannot "do" this; it must guide the model to find the right entry point within a long chain of thought. Second, even if the model correctly "perceives" the gap between AI and human thinking, its own proposed prompt fixes may not work; the prompt can even pollute the context — the model over-attends to the listed items and starts to overfit. With general agents' memories one observes that after we "scold" the AI, it overreacts and bans certain words or ways of working, hurting the very contexts that need them. This is also a good test for the Deep Research Agent: with internet search and continuous diverse sampling, the model may break out of its fixed habits and do better.

Beyond that, design the evaluation of "alignment" with care. Directly having the agent judge "is the output the same as the human's" (or, more extremely, computing a longest common subsequence) is clearly bad feedback: the same person doing the same task at two different times will likely produce different results. A more reasonable criterion is "with some slack in length, does it cover the original's main ideas"; you can also evaluate along multiple dimensions — writing style, sentence breaks, wording, assumptions about the reader's knowledge, and so on. Once the dimensions are explicit, the agent will design prompt improvements targeted at each dimension.

As the benchmark and this RSI process keep running, "aligned with you" keeps getting better. The teacher also hopes this alignment process becomes part of the base model's ability itself — stay tuned.

## What counts as doing it well

From the lab description, three criteria can be distilled. First, the benchmark genuinely keeps growing: the format is easy to maintain, both good and bad feedback accumulate, and sources are annotated — especially corrections carrying hidden context, which should be marked so they are not treated as universal rules later.

Second, the loop genuinely evaluates and improves: before and after every prompt change, run and compare on the same benchmark; the agent works in an isolated context so comparisons stay fair; watch for signs of overfitting — the model overreacting to one scolding and banning words or working styles wholesale, hurting the contexts that legitimately need them.

Third, the criterion for "alignment" is deliberately designed: not verbatim identity or a longest common subsequence, but "covers the original's main ideas within some slack", split into explicit dimensions such as writing style, sentence breaks, wording, and assumptions about the reader, so the agent can improve each dimension separately; when in doubt, settle disputes by asking "what was this piece of feedback trying to correct at the time".

## Practice on this site

This lab's entry carries an in-site judged assignment package, "Software Quality Assurance", with three problems: coverage (statement and branch coverage), diff-fuzz (differential testing and corpus minimization), and eval-metrics (the confusion matrix with precision, recall, and F1). The three problems train exactly the feel for quality assurance and evaluation: coverage stands for "behavior never executed gets no guarantee automatically", differential testing for "consistency checks without an independent oracle", and the confusion matrix with precision and recall for "the evaluation criterion itself must be rigorously defined".

Read the official lab description above first, then take these instincts to the assignment workbench and finish all three problems.

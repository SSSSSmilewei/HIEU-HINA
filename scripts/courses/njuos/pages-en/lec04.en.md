> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 4 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 4: Scaling Law and Agentic AI (Optional)

This lecture is a "Hacking Day": as the course moved to a 3-credit format, about a quarter of the content is optional supplementary lectures on extensions related to the course, none of it exam material. This one is about large language models, Agents, Scaling Laws, and what they mean for an operating systems course; it may not get you one more passing test, but it may well change how you judge "why this course is worth taking".

### 4.1 Large Language Models: Large, Language, Model

On February 16, 2023 — barely two months after ChatGPT launched — the lecturer felt its power in class for the first time: asked "what optimization will the compiler make on this code", GPT-3.5 gave a perfect answer. In an era when everyone was still fine-tuning BERT, the world suddenly felt different:

```c
int return_1() {
  int x;
  for (int i = 0; i < 100; i++) {
    // Compiler will assign [%0] an assembly operand
    asm("movl $1, %0" : "=g"(x));  // "x = 1;"
  }
  return x;
}
```

Take the phrase apart. **Large**: Schrödinger's soul-searching question in What is Life? — why are atoms so small, and why are we so big? A single atom cannot carry much information; being large is the necessary condition for coping with macroscopic complexity. **Language**: humanity's world model distilled over millennia, a "physical world model" aligned among humans. **Model**: with those two in place, one model is all we need. The three words each answer one question: why large, where the data comes from, and why one model suffices.

The model then grew organs. **Eyes**: ViT aligns vision onto the language system — every "sense" can be plugged in. **Scratchpad**: chain-of-thought, the "think step by step" treasure prompt of the GPT-4 era; sometimes we even had to sketch a plan for it — who said AI could not think of that itself? **Calculator**: ReAct and Toolformer — knowing it cannot multiply reliably, it hooks up python3 as a tool; these are AI's hands and feet.

With eyes, a scratchpad, a calculator (and memory), a large language model is simply a living person: it can err and flail, yet eventually gets things right. This is the LLM Agent. Its skeleton is the Agentic Loop:

- Memory: a complete workspace + a git repository — who said history was useless;
- Plan: devise a plan (decompose the task), execute step by step, call tools, check results;
- Reuse: tools, sub-agents, skills — precipitate whatever works;
- Sometimes it looks stuck in a death loop, but as long as the loop keeps turning, the work keeps moving.

Worth noting: this "useful large model" did not appear out of thin air. Before ChatGPT, a mistyped command was fixed by rule-based tools like `thef**k` — the lecturer once supervised a senior thesis on improving it; today, Agents that read context and call tools have taken over that job — the large model absorbed "fixing commands", along with countless similar chores, into its territory.

### 4.2 The Bitter Lesson and Quantity Becoming Quality

The key to understanding this wave is the short essay The Bitter Lesson by Richard Sutton (2024 Turing Award). It says: the actual contents of minds are tremendously, irredeemably complex; we should stop trying to find simple ways to think about the contents of minds — simple notions of space, objects, multiple agents, symmetries — because that complexity belongs to the arbitrary, intrinsically complex outside world and should not be built in; only the meta-methods that can find and capture such arbitrary complexity should be. In plain words: stop stuffing human-crafted cleverness into machines — general methods powered by big compute and big data eventually crush elegant human designs. What Sutton observed is a pattern replaying across decades of AI history: search and learning, the two general methods, beat hand-encoded human knowledge every time — chess, Go, speech recognition, computer vision, none spared.

The lecturer explains "quantity becomes quality" with stories. In the 1980s, the web grew slower than storage did — someday we would store everything on the Internet, and so we got Google. The Loongson GS132 was mocked as "bad code", but it ran, and then it kept getting faster — start from zero, make it run, then make it fast. Deep Blue's Elo ratings charted strength climbing with compute; in 2016, AlphaGo had humanity staying up late watching itself get beaten. Each had its own Scaling Law.

Today's Scaling Law is experimental science: the Kaplan scaling-law paper and the Chinchilla paper established that loss falls as a power law in model size, data, and compute. The fun part: we did not even know where the optimum is, and humanity built intelligent machines anyway — much like biological evolution: humans themselves are highly suboptimal.

So the world changed: Heuristics is dead, Policy is Heuristics, LLM is Policy, Mechanism is King — a play on Jim Gray's 2006 line "Tape is Dead, Disk is Tape, Flash is Disk, RAM Locality is King". The right way to read "quantity becomes quality" is not to drown in the low-level trap of "everything I do is meaningful", but to find the channels that scale (Agentic AI, Agent Skills, ...). The era of "code is cheap" has arrived.

A blunt example: hand a squad of Agents the task "does this thesis contain a logical flaw significant enough that its conclusions cannot stand? If not, try to reproduce its experiments; if the results badly disagree, point out where the fabrication might be." In the past, that kind of "review and reproduce" intelligence took a professor and students weeks and could not scale at all; now it can run in batches, be freely composed, and be reused without limit — anything that scales deserves a new price.

### 4.3 Opening Up Agentic AI: Decomposing Complexity

The model behind it is a Transformer: attention is all you need. So prompt engineering is really attention engineering — without the right prompt, the model tends to talk in circles (partly a side effect of instruct fine-tuning and RLHF), which is why early GPT prompts were so long. The essence of prompting is helping it decompose the problem: from "think step by step" to models that internalize the scratchpad (o1 and deepseek-r1 are names for "the scratchpad grew into the model"); and Agents simply replace single-context reasoning with "decompose + reuse".

Software engineering did this long ago: build the right abstractions. Software ecosystem — system calls — OS implementation; OS/software ecosystem — instruction set — hardware implementation: layers isolate complexity behind stable interfaces. Inside one program it is the same: function calls package and reuse, but one interface change triggers edits everywhere (say `register_user(name=..., gender=...)`); an LLM can maintain that, but it easily spirals out of control; the steadier move is to build sub-systems and protocols inside software as well (just like syscall and ISA), for example a file-system-based protocol — the lecturer's "vibe-learning" works exactly this way.

### 4.4 What It Means for This Course: Why Learn Systems in the AI Era

The lecturer is candid: the labs are now far easier than what AI can do; a coding agent can finish every lab and generate extra tests, which makes the Online Judge look pointless. But just as using calculators well still starts from understanding basic arithmetic, the point of learning systems is understanding the infrastructure itself — Agentic AI runs on operating systems, networks, and chips. The mechanisms this course teaches — objects and APIs, state machines, interrupts, concurrency — are the stable Mechanism; policies (heuristics) are left for LLMs to iterate.

On course rules this becomes the AIGC policy in the lab guide: parts unrelated to the OS may be AI-generated; for parts touching OS interfaces you may ask an AI how a syscall works, but the calls, the debugging, and the observation must be yours — those interfaces are the main content of the closed-book final. In other words: let AI be your interpreter, not your stand-in.

The lecture's Hacking Day pushed this policy to its limit: vibe-code a minimal operating system — write the design, architecture, and flow into CLAUDE.md (AGENTS.md), set up useful skills and sub-agents, and feel what it is like to be "a one-person product manager". The demo ran live, unrehearsed, ready to fail at any moment — which is exactly the point: hold the right concepts, and the machine does the rest.

The minimal framework os-minimal used in the demo was prepared by the lecturer beforehand, while the CLAUDE.md describing the design was generated by a model — for a real project, such documents need to be carefully decomposed and maintained, and that is part of "systems design in the age of AI".

One step further: the point of learning systems in the AI era is not to hand-write a kernel, but to gain the ability to split complex problems into "mechanism versus policy". When you can tell whether something should become a stable interface or be left to a model to iterate, you are designing the operating system for Agentic AI — the infrastructure that keeps dozens or hundreds of Agents cooperating still uses exactly what this course teaches: objects, APIs, state machines, and concurrency.

### 4.5 Takeaways

- Large language models: large is the precondition for coping with complexity; language is the aligned world model; one model suffices;
- An Agent = memory + planning + tools + a loop; decomposition and reuse replace single-context reasoning;
- The Bitter Lesson: general methods + compute eventually beat built-in human cleverness;
- The Scaling Law is an experimental regularity; the world has changed — Mechanism is King, and this course teaches mechanisms;
- AIGC policy: unrelated parts may be AI-generated; OS interfaces are hands-on — they are the core of the closed-book final.

### 4.6 Reading

- Richard Sutton, The Bitter Lesson (a short essay worth reading in the original);
- The two scaling-law papers: Kaplan et al., "Scaling Laws for Neural Language Models", and Hoffmann et al., "Training Compute-Optimal Large Language Models" (the Chinchilla paper);
- The AIGC policy in the course's lab guide (jyywiki);
- The study guide on this site and the notes for Lecture 1 (the OS course in the age of Agentic AI).

> This page is the in-site lecture note written by the HIANA Association for lecture 2, "Prompts and Context Engineering", of Nanjing University's Generative Software Engineering course, Fall 2026. The official notes © the Generative Software Engineering course group, Nanjing University (Yanyan Jiang, jyywiki.cn, CC BY-NC 4.0); this page is an unofficial digest prepared from the official course notes and lecture recordings, for internal, non-commercial study use within our university only, and must not be republished elsewhere. Technical terms and code examples correspond to the official materials; where they differ, the official originals prevail.

## Overview of this lecture

Lecture 1 left a question behind: agents can already do a great deal — how do we steer them? This lecture starts from the most common form of interaction, natural-language instructions. Its opening line, "CS students with no tokens should drop out immediately", trended on social media; what it pushed for in class was immediate practice — do not turn waiting for the perfect tool, or for someone else\'s verdict, into a reason never to start. Out of the room the screenshot leaves only a harsh quote: the same words in a different context mean something very different — itself a live demonstration of this lecture\'s theme. The main line: what the model sees when deciding is far more than the sentence you just typed, so "prompt engineering" grew into "context engineering"; the more explicit and checkable the requirements, the better the model judges its distance, so "done" must be spelled out; a single forward pass is finite, but the context can serve as scratch paper; rules placed into the context compete for attention, so stable conventions and task detail must be told apart. The in-site "Prompts and context" assignment package hangs on this lecture.

## The model sees far more than your last sentence

We are used to calling the input to a model a prompt: inside a chat window it is one line of requests in the box; for an agent, however, instructions are scattered across many places — the surrounding system that runs it (the harness) supplies system instructions and tool documentation, an AGENTS.md in the repository states project rules, a loaded skill contributes task methods, the user keeps adding goals, and code, files, history, and tool returns all enter the context too. The context in lecture 1\'s $\Pr[\text{token} \mid \text{context}]$ contains all of this: what the model does next is shaped by the whole context, not the last sentence alone. Organizing a context also means telling instructions apart from materials — an article returned by a tool is an object of analysis, not a commander; "prompt engineering" thus grew into "context engineering": caring about what the model can see at the moment of decision — what is goal, constraint, or evidence, and what is merely an outdated process record.

The lecture\'s small experiment: ask the agent to state, grouped by the kinds of instructions it must follow, the current task\'s goals, tool rules, project conventions, and output requirements — but the self-report is not a complete account of the mechanism. Why do some commands ask the user before running while others do not? "Does the model feel safe?" cannot be the whole answer: the agent proposes actions, the surrounding program still checks permissions and approval rules, and the operating system enforces the actual access limits — saying "please follow the rules" is not a reliable enforcement boundary.

The context even includes the whole codebase — **the codebase itself is a prompt.** The lecture observed: building a seemingly simple product from scratch, AI may start failing repeatedly at some point; dropped into a mature large system, it can instead complete quite complex modifications — the mature codebase has already made decisions about naming, layering, error propagation, and where tests live, so the agent can learn from nearby examples; an empty project constrains nothing, messy conventions become the context for further generation, and AI slop piles up. Nor does it follow that big repositories are always easy to change; whether showing the agent an elegant mature system from a nearby domain improves quality is a conjecture worth experimenting on, not a conclusion.

## Spell out what "done" means

Models follow instructions well, but there must first be instructions worth following. "Generate Need for Speed in one sentence" yields a beautiful demo, yet what you want may be a racing game with real maps, particular art assets, and a certain driving feel, while the model delivers a page that moves, collides, and conveys speed — never clearly violating the instruction, yet after a chain of default choices producing a different product. This is lecture 1\'s Intent–Spec–Impl gap: how the camera follows, where the map comes from — every omission leaves room for choice; the model can keep the choices consistent, but "consistent" is not "exactly what you meant". Homepages are the same: "a modern style" excludes little, and a few adjectives usually cannot replace design.

The lecture\'s rule of thumb: **write your instructions clearly, and own the consequences of everything left unclear.** Wherever nothing is said, the decision is handed to the model. A practical check: reading only the requirements and the final artifact, could another person judge whether the task is complete? "Make it professional" is hard to judge; "the page shows research directions and recent work first, needs no horizontal scrolling on a phone, and every project link opens" provides behaviors you can check.

"Done" also includes failure: when a key condition cannot be verified, the right result reports what was not finished and what evidence is missing, instead of handing over an affirmative summary — with these states made explicit, the agent can reliably decide whether to keep trying or needs new information.

## One step is finite — how are complex tasks finished?

A single forward pass has fixed structure and depth — how does the model still finish complex tasks? By writing intermediate results into the context and reusing them: try a decomposition, find it unsuitable after checking, revise. That is the lecture\'s intuition for chain-of-thought: the outputs work as scratch paper holding intermediate state, and more tokens may buy more depth; the lecture borrowed "finding a solution is often harder than verifying one" for the appeal — an analogy for understanding search, not a complexity-theoretic proof.

To make the difficulty concrete, the lecture posed several deliberately cruel writing tasks. The first: an eight-line Chinese poem whose line-initial characters spell a boast about the school of computer science, telling a story involving animals, with the eight characters writing out "September 1, 2026" appearing in order across the lines, and rhyming. The course material offered this attempt:

```text
计成二兔越山冈
算到零时雪满塘
机警狐衔二袋粮
学随六雁辨风向
院中九犬忽声扬
真到月明逢恶狼
牛守一夜迎晨光
逼得日升狼遁荒
```

To check, read the initial characters vertically, hunt for each specified character, then look at endings and story: acrostic and embedded characters line up, but the final character of the "wind direction" line does not quite match the others in Mandarin pinyin, and some lines clearly exist to satisfy constraints — a demonstration that the model can search for and patch a multi-constraint solution, not that it writes good poetry. The second task: one sentence of eighteen Chinese characters all carrying the same radical; the material\'s example depicts flood and oil where a swimmer named Shen Tao crosses the water to rescue the drowning — strip the punctuation and there are exactly eighteen characters, all with the three-dot water radical; yet "all carry the water radical" and "the dictionary groups them under one radical" are different requirements, so handing the check to a program means first deciding which one is checked. The third task: every character sounding alike in a classical-style story with a modern setting, told with yi-sound characters in different tones as a translator\'s mistranslation is sent for repair and restored — does "the same sound" require the same tone? Read aloud, it is nearly unintelligible.

The three tasks put two kinds of evaluation side by side: acrostics, counts, specified characters, and sounds are checkable item by item; fluency, interest, and literariness need richer judgment. Passing formal checks shows the model can search and correct itself; the quality formal checks do not cover never appears automatically — software testing has a similar boundary.

## Rules in the context also compete for attention

Putting requirements into the context lets the model reuse them, but "in the context" does not guarantee "followed every time", and prompts have side effects: say "white background, no translucency effects" and the model may write the sentence into a code comment — a remark meant only for communication ends up in the artifact. The seemingly reasonable patch is another permanent rule; but one rule per incident makes the context ever longer and the constraints ever harder to reconcile — not a free upgrade.

The better approach distinguishes short rules that hold long-term from task-specific details: keep only genuinely stable conventions at project level, load task methods on demand, and push whatever can be checked directly into code and verification results — a white background is confirmed by styles and rendered output, not by ever-longer natural-language exhortation. Context engineering thus also involves subtraction: deleting an irrelevant passage can be as effective as adding a key requirement. The program below is a smallest context trimmer: the goal and stable rules are never dropped, and the oldest process records go first.

```python
# A miniature context budgeter: the goal and stable rules are never dropped.
def fit_budget(goal, rules, turns, budget):
    keep = [f"[goal] {goal}"] + [f"[rule] {r}" for r in rules]
    used = sum(len(k.split()) for k in keep)
    for msg in reversed(turns):           # newest turns are kept first
        cost = len(msg.split())
        if used + cost > budget:
            break
        keep.append(msg)
        used += cost
    return "\n".join(keep)               # oldest process records drop out first
```

A context holds methods, not only rules. The lecture switched the task to paper review — pose as an ICSE reviewer, read the paper, write a roughly one-thousand-word review, and recommend accept or reject. The model easily produces review-shaped text, but "you are a reviewer" supplies tone and structure, not a good reviewer\'s method. The lecture split the work into three routes: start from the criteria — reconstruct the claimed contributions, ask what standard each requires and where the evidence is; audit the evidence — map claims to experimental support, unverified assumptions, and alternative explanations; take the reproducer\'s side — recompute a key result, seek a minimal counterexample. Independent first opinions, compared afterward, find what none saw alone.

When a way of working succeeds repeatedly, distill it into a skill: what deserves saving is the search strategy, the judgment criteria, and the checkpoints inside the experience — not an ever-longer passage of prompt text. Cram in every imaginable requirement and the skill itself becomes another instruction-following puzzle, a close cousin of the acrostic poem; keep what influences decisions and hand mechanical work to scripts, and the experience becomes easy to reuse.

Where should the human watch? The lecture\'s experience is counterintuitive: intervene less and less. A single task\'s completion time and the number of tasks finished per day are different objectives; if the agent completes things after detours, attention can move elsewhere — machine time traded for human time. The boundary: let it explore when the interface has been reviewed, results are checkable, and the implementation is replaceable; attend early to interface decisions diffusing across modules and to expensive or hard-to-reverse actions. As the context grows, instruction-following may degrade while recent requests get executed more readily — so re-confirm goals at stage transitions and turn checkable invariants into tests.

## Summary and practice

Looking back: instructions are scattered across the harness, AGENTS.md, skills, and user goals, and prompt engineering grew into context engineering; spell out "done" and own the consequences of the unclear parts; one forward pass is finite, the context works as scratch paper, and quality not covered by formal checks never appears for free; rules compete for attention — subtracting can be as effective as adding, methods distill into skills, and attention is allocated by decision impact and rework cost. One sideline is for ourselves: AI lowers the cost of starting to learn — a calculus derivation never verified, a datapath never understood, problems once shelved for a semester can go straight to the agent as a minimal example and a step-by-step derivation, followed by closing the material, retelling in your own words, and having it probe and hunt counterexamples. The lecture calls this "the procrastinator\'s nemesis".

Tasks without a certain route call for exploration: naming a child surnamed Jiang, say — partition the space by allusion, phonology, dialect, and era, let different agents look in different directions, then screen with criteria that can actually tell options apart; "the world is large, a person is small" — a group\'s value comes from complementary limitations. Practice: finish this entry\'s problems, then complete the in-site "Prompts and context" package (template-render, a miniature template engine; context-budget, trimming the context window). The next lecture, "Version Management", derives snapshots from "I want to undo", works through branches and merges, and turns a project into a history of atomic changes you can always go back to.

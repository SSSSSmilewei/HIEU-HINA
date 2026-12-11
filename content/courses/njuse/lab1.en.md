> This page is the in-site lab description page written by the HIANA Association for Lab 1, "A Personal Assistant That Grows", of Nanjing University's Generative Software Engineering course, Fall 2026. The official lab description © the Generative Software Engineering course group, Nanjing University (Yanyan Jiang, jyywiki.cn, CC BY-NC 4.0); this page is an unofficial digest prepared from the official lab description and course notes, for internal, non-commercial study use within our university only, and must not be republished elsewhere. The official description prevails on what the lab requires.

## Background of the lab

The labs of Generative Software Engineering are advisory projects and carry no grade. You can hand the requirements straight to the model — pair them with a skill like Grill Me so it interrogates your needs — and build the implementation together; turning "what I want" into software that can actually be accepted is part of the lab itself.

In class we already saw everyday information workflows completed automatically through a browser. With an agent we can expect more: connect personal files, mail, the campus service portal, and the phone; turn one successful attempt into a capability available at any time; and after you correct it once, have it do the right thing the next time. Lab 1 takes its title from exactly this: build a personal assistant that grows and keeps working for you.

## What the lab requires

The lab asks you to implement a personal assistant that keeps working for you, with the five basic capabilities below. You may build on existing agent-configuration tools, scripts, and skills; language, model, and form of interaction are all unrestricted.

- **Personal database.** Index and retrieve your own materials, keep the index updated as materials change, and locate the original text when answering. Format is free; Markdown plus a directory layout is recommended — you can read and edit the files directly, and it is easier to observe what the agent reads, writes, and how it organizes memory.
- **Continuously watch the smail mailbox.** Keep fetching new mail, relate it to past correspondence, and draft replies informed by your personal materials; you edit the draft and send it yourself, and what goes out must be the final version you confirmed. Repeated mailbox checks must never process or send the same message twice.
- **Handle ehall affairs.** Look up information on ehall.nju.edu.cn and complete material preparation plus form filling for at least one kind of affair. Behavior must be conservative: before submission, show the key fields and their consequences and wait for your explicit confirmation; dropping courses or revoking applications must never be decided on its own — if the assistant drops all your courses, you are done for.
- **Reach the phone.** Let you start tasks, check progress, edit drafts, and confirm operations conveniently from your phone — an app, a webpage, or existing phone features all work (for example, drive Notes with AppleScript on a Mac and let sync carry it to the phone); tasks must not depend on some always-open desktop chat window.
- **Compose capabilities.** The functions above should share the context they need and complete cross-tool tasks; how to compose them is your call, but build at least one complete flow you would use again and again.

The five capabilities are not five isolated features. For example: a service notice arrives; the assistant searches your materials, lists what is missing, asks you follow-ups on the phone, and prepares the ehall form and the mail draft; you check them, submit and send, and the results are archived back into the personal database — or design an entirely different flow. This is a divergent task; the way you compose the capabilities is itself your design.

Save successful flows and your corrections as readable, editable scripts, skills, or memories, and manage the implementation and the rules with Git. For example, after you point out "do not mistake the registration deadline for the start time of the event", the assistant should apply that rule to another notice in a new session.

Why assign this lab? Because handing this requirements document — hovering between the clear and the unclear — straight to AI agents will most likely get you a tangled mess of AI slop: it may indeed work, but every modification burns enormous amounts of tokens while the agents re-read code and thrash in the mud, very much like the tar pit of The Mythical Man-Month, forcing you to think about how the project should be reorganized. That is the good part: AI refactors with tremendous power, and once you find a better architecture, the improvement is instantaneous. Keep this project — it may be the starting point of your becoming one of the AI-native, and we will keep improving it together.

## What counts as well done

The official description gives no grading rubric, but the acceptance line reads clearly out of the requirements: the five capabilities must be demonstrable end to end — answering with pointers back to the original text, carrying new mail forward from past correspondence, conservatively handling at least one kind of affair, starting and confirming from the phone, and at least one cross-tool flow you have genuinely used again and again.

Behavioral boundaries matter more than feature count: repeated mailbox checks must not process or send the same message twice; before anything is submitted, the key fields and their consequences must be shown and explicitly confirmed by you; only the final version you confirmed may be sent; operations like dropping courses or revoking applications must never be decided by the assistant alone. Writing these invariants down as rules and checks is worth more than wiring in one more tool.

"Growing" shows in corrections that stick: every correction you utter should remain in the project in readable, editable form and change the assistant\'s behavior in later sessions. The project itself must be something others can open, run, and use: manage implementation and rules with Git, and write commit messages that say why each change happened — the artifact doubles as the foundation you keep improving on.

## Practice on the in-site desk

The official lab is an open-ended project, and the in-site version sets no judging for it. Its core mechanics can be practiced separately in the companion assignment packages: lecture 2\'s "Prompts and context" package — template-render, a miniature template engine, and context-budget, trimming the context window — practices writing requirements as templates and cutting the context down to budget; lecture 3\'s "Git internals" package — hash-object for object hashing, tree-parse for parsing trees, commit-graph for reachability and merge-base — practices keeping the assistant\'s implementation and rules under Git.

Finish those problems, then come back to the lab: organizing your assistant goes much more smoothly once you carry the feel of "what belongs in the context" and "when is one change complete". This project is worth keeping for the long run — as the official description says, it will keep being improved; you and it are both still growing.

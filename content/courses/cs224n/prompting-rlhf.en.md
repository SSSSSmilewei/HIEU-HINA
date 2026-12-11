# Prompting, Instruction Finetuning, and RLHF

> This page follows the official Stanford CS224n course slides (Winter 2023, Lecture 11: Prompting, Instruction Finetuning, and RLHF, © the Stanford CS224n course staff, welcome to use with appreciation per the official statement). The Chinese translation was machine-assisted and human-revised; technical terms, formulas and code correspond paragraph by paragraph. The English original is authoritative. This unofficial translation is for internal, non-commercial study only.

## The theme: from language models to assistants

The previous lectures showed models growing larger and larger, trained on more and more data — and pretraining teaches quite a lot: trivia, syntax, coreference, lexical semantics, sentiment, basic reasoning, and basic arithmetic, all present in the distribution learned from fill-in-the-blank. The evidence goes further: language models may do rudimentary modeling of agents, beliefs, and actions (Language Models as Agent Models, Andreas, 2022), and they show promise on math (SAT-style problems), code (assistants like Copilot), and even medicine, though with limited reliability throughout.

Multitask assistants are already here (Microsoft Bing, OpenAI's ChatGPT, Google's Bard, Anthropic's Claude). But how do we get from a fill-in-the-blank machine ("Stanford University is located in ___") to an assistant that answers anything, admits what it does not know, and follows instructions? This lecture climbs three steps: (1) zero-shot / few-shot prompting and in-context learning; (2) instruction finetuning; (3) reinforcement learning from human feedback (RLHF).

## Emergent abilities: from GPT to GPT-3

First, line up the three GPT milestones. GPT (Radford et al., 2018): 117M parameters, a 12-layer Transformer decoder, pretrained on BooksCorpus (over 7000 unique books, about 4.6GB of text); it showed that language modeling at scale can be an effective pretraining technique for downstream tasks such as natural language inference — finetuning formats the input as [START] premise [DELIM] hypothesis [EXTRACT].

GPT-2 (Radford et al., 2019): same architecture, parameters grown from 117M to 1.5B; data grown from 4GB to 40GB of internet text (WebText, scraped from links posted on Reddit with at least 3 upvotes — a rough proxy of human-judged quality). Its headline finding is emergent zero-shot learning — the ability to do many tasks with no examples and no gradient updates, by simply specifying the right sequence prediction problem:

- Specify the sequence prediction problem: e.g. question answering — Passage: Tom Brady... Q: Where was Tom Brady born? A: ... — and let the model continue after A:.
- Compare probabilities of sequences: e.g. the Winograd Schema Challenge (Levesque, 2011) — in "The cat couldn't fit into the hat because it was too big", is it the cat or the hat? Equivalently: is P(... because the cat was too big) at least P(... because the hat was too big)?
- Get creative with the prompt: e.g. append TL;DR: ("Too Long, Didn't Read") to the end of a news article, and the model continues with a summary.

Without any task-specific fine-tuning, GPT-2 beats SoTA on language-modeling benchmarks such as LAMBADA (which tests long discourse dependencies), and its zero-shot summarization on CNN/DailyMail approaches 2018 supervised models trained on 287K examples. Zero-shot thereby became the craft of "prompting".

GPT-3 (Brown et al., 2020): parameters jumped from 1.5B to 175B, data from 40GB to over 600GB. It made few-shot learning famous: specify a task by simply prepending examples of the task before your input, and the model complies. The phenomenon is called in-context learning, to stress that no gradient updates are performed when "learning" a new task (there is a separate literature on few-shot learning with gradient updates).

The slide's canonical demo is French-to-English translation: put thanks -> merci, hello -> bonjour, mint -> menthe in the context, then ask otter ->, and the model continues loutre. The in-context examples specify the task, and the conditional distribution mocks performing it. More strikingly, few-shot learning is an emergent property of model scale: on synthetic "word unscrambling" tasks at 100 shots — cycle letters pleap -> apple, random insertion a.p!p/l!e -> apple, reversed elppa -> apple — small models fail across the board, and only large ones get it right.

But prompting has a ceiling: some tasks seem too hard for even large LMs to learn through prompting alone, especially tasks with richer multi-step reasoning. The slide's example is multi-digit addition — all three "worked examples" hold (verified in Python), yet the model still cannot learn column arithmetic:

| Equation | Check |
| --- | --- |
| 19583 + 29534 = 49117 | holds |
| 98394 + 49384 = 147778 | holds |
| 29382 + 12347 = 41729 | holds |
| 93847 + 39299 = 133146 | this is the "?" the model must fill in |

(Humans struggle at these tasks too, for what it is worth.) The solution is not more parameters but a better prompt. Put this section's ledger on the record:

- Pros: no finetuning needed, ready to use out of the box; prompt engineering (e.g. chain-of-thought) can further improve performance.
- Cons: limits to what you can fit in context; complex tasks will probably need gradient steps.

## Chain-of-thought prompting

Chain-of-thought (CoT; Wei et al., 2022; also see Nye et al., 2021) tackles multi-step reasoning at the prompting level: in the few-shot examples, do not just give the answer — give the complete reasoning, so the model learns to write out intermediate steps before concluding; a scratch pad is written into the prefix for the model to imitate. CoT, too, is an emergent property of model scale: small models gain little, while large models show a step change on tasks like middle-school math word problems.

Do we even need examples of reasoning? Kojima et al., 2022 found that zero-shot works too: adding the single line "Let's think step by step" to the prompt gives zero-shot chain-of-thought. The slide example: Q: A juggler can juggle 16 balls. Half of the balls are golf balls, and half of the golf balls are blue. How many blue golf balls are there? Guided to think step by step, the model reasons: there are 16 balls in total; half are golf balls, so 8; half of the golf balls are blue, so 4 — the answer is 4 (16 divided by 2 then by 2, verified in Python). Zero-shot CoT greatly outperforms plain zero-shot, but manual few-shot CoT is still better.

The model can even design prompts itself: LM-designed prompting (Zhou et al., 2022) has the model generate candidate instructions, keep those that help, and iterate; machine-designed prompts sometimes beat human-engineered ones. By this point "prompt engineering" had become a dark art of trial and error: change the wording, and the same model may flip from "can do" to "cannot"; specially crafted "jailbreak" prompts even bypass safety restrictions — the usage is wide, and the rules are still being written.

## Instruction finetuning

Set the premise first: language modeling is not the same as assisting users ("Language models are not aligned with user intent", Ouyang et al., 2022). The slide's example: a human writes "A giant rocket ship blasted off from Earth carrying astronauts to the moon. The astronauts landed their spaceship on the moon and walked around exploring the lunar surface. Then they returned safely back to Earth, bringing home moon rocks to show everyone." — as input to a model, the user's intent is "tell me about the moon landing" or "continue this topic"; but a language model just sees web text and continues it. The LM learns the distribution of internet text, not the distribution of user intent.

The remedy is still the paradigm from Lecture 9, with step two scaled up: pretrain on lots of text, then finetune on many tasks. Instruction finetuning collects (instruction, output) pairs across many tasks to finetune an LM, then evaluates on unseen tasks — hoping the model generalizes the general ability of "doing what the instruction says". The flagship line is FLAN: take T5 (the span-corruption encoder-decoder from Lecture 9) and finetune it on 1.8K additional tasks to get FLAN-T5 (Chung et al., 2022); a consistent pattern is that the bigger the model, the bigger the gain from instruction finetuning (bigger model, bigger delta).

As usual, data plus model scale is what makes this work. For example, the Super-NaturalInstructions dataset (Wang et al., 2022) contains over 1.6K tasks and 3M+ examples — classification, sequence tagging, rewriting, translation, QA, and more. How do we evaluate such a model? New benchmarks: MMLU (Massive Multitask Language Understanding; Hendrycks et al., 2021) measures performance on 57 diverse knowledge-intensive tasks, and BIG-bench (Srivastava et al., 2022) collects 200+ tasks. Instruction-finetuned models score notably higher on these too. (A public FLAN-T5 demo is available on Hugging Face and is well worth trying hands-on.)

But instruction finetuning has clear limitations — one about data, one about the objective:

- Collecting ground truth is expensive: thousands of tasks each need human-written correct outputs, which is costly.
- Open-ended generation has no right answer: "Write me a story about a dog and her pet grasshopper" — which story is the correct one?
- Token-level loss treats all mistakes equally: language modeling penalizes every token error the same, but some errors are much worse than others — a model answering "Avatar is a fantasy adventure musical" differs from the correct "Avatar is a fantasy TV show" by only a couple of tokens, so the loss gap is tiny, yet factually the answer is simply wrong.
- Even after instruction finetuning, the LM objective still is not "satisfy human preferences".

So can we explicitly optimize for human preferences? Yes — but "human preference" is a non-differentiable target, and the toolbox for that lives in reinforcement learning.

## RLHF: directly optimizing human preferences

Imagine finetuning on a task such as summarization. For each sample $s$ produced by the LM, suppose we had a way to obtain a human reward of that summary, $R(s) \in \mathbb{R}$, higher is better: summary $s_1$, "An earthquake hit San Francisco. There was minor property damage, but no injuries.", earns $R(s_1) = 8.0$; summary $s_2$, "The Bay Area has good weather but is prone to earthquakes and wildfires.", is off-topic and earns $R(s_2) = 1.2$. We want to maximize the expected reward of samples from our LM (for mathematical simplicity, assume a single fixed prompt here):

$$
\max_\theta \; \mathbb{E}_{\hat{s} \sim p_\theta(s)}\big[ R(\hat{s}) \big]
$$

$R$ is non-differentiable, so plain gradient ascent cannot proceed. RL has studied such problems for many years (REINFORCE, Williams, 1992; the textbook is Sutton and Barto, 1998); deep RL resurged around 2013 on game-playing (Mnih et al., 2013), and applying it to modern LMs (Ziegler et al., 2019; Stiennon et al., 2020; Ouyang et al., 2022) is newer still — largely because RL algorithms that can train large neural nets, such as PPO (Schulman et al., 2017), matured. Let us walk through the simplest policy-gradient estimator.

How do we get the gradient of the objective? Expand by the definition of expectation, then use linearity of the gradient:

$$
\nabla_\theta\, \mathbb{E}_{\hat{s} \sim p_\theta(s)}\big[R(\hat{s})\big] \;=\; \nabla_\theta \sum_s R(s)\, p_\theta(s) \;=\; \sum_s R(s)\, \nabla_\theta p_\theta(s)
$$

Note the pleasant surprise: that $R(s)$ is non-differentiable does not matter — we are differentiating $p_\theta(s)$; $R(s)$ just rides along as a multiplicative constant. Now apply the log-derivative trick: take the gradient of $\log p_\theta(s)$,

$$
\nabla_\theta \log p_\theta(s) = \frac{1}{p_\theta(s)} \nabla_\theta p_\theta(s) \quad\Longrightarrow\quad \nabla_\theta p_\theta(s) = p_\theta(s)\, \nabla_\theta \log p_\theta(s)
$$

Substitute it back in and repackage the gradient inside an expectation:

$$
\sum_s R(s)\, \nabla_\theta p_\theta(s) = \sum_s p_\theta(s)\, R(s)\, \nabla_\theta \log p_\theta(s) = \mathbb{E}_{\hat{s} \sim p_\theta(s)}\big[\, R(\hat{s})\, \nabla_\theta \log p_\theta(\hat{s}) \,\big]
$$

With the gradient inside an expectation, Monte Carlo samples estimate it: draw $s_1, \dots, s_m \sim p_\theta$ and approximate the expectation by the sample average, giving the update rule:

$$
\nabla_\theta\, \mathbb{E}_{\hat{s} \sim p_\theta(s)}\big[R(\hat{s})\big] \;\approx\; \frac{1}{m} \sum_{i=1}^{m} R(s_i)\, \nabla_\theta \log p_\theta(s_i)
$$

$$
\theta_{t+1} := \theta_t + \frac{\alpha}{m} \sum_{i=1}^{m} R(s_i)\, \nabla_{\theta_t} \log p_{\theta_t}(s_i)
$$

The name "reinforcement learning" comes exactly from here: a sample with positive reward has its probability pushed up (we reinforce good actions, increasing the chance they happen again); negative reward pushes it down. A caveat: this is heavily simplified — naively training an LM with it would immediately misbehave (consider the variance, the sampling cost, the exploration); a full treatment of RL is outside the scope of this course (try CS234).

All of the above presupposes that the reward $R$ is available on demand. Problem one: human-in-the-loop is expensive — having a human score every sample is unaffordable. The fix (Knox and Stone, 2009): model human preferences as a separate (NLP) problem — train a reward model $RM_\phi(s)$ on an annotated dataset to predict human preferences, and optimize against $RM_\phi$ instead of the humans.

Problem two: human judgments are noisy and miscalibrated — the same summary may get 8.0 today and 6.6 tomorrow, and another annotator gives yet another number, so absolute scores are unreliable. The fix: ask for pairwise comparisons rather than direct ratings, which are much more reliable (Phelps et al., 2015; Clark et al., 2018). For the same article, an annotator picks the better of two summaries: $s_1$ (minor property damage, no injuries) beats $s_3$ (the exaggerated "massive damage" version) beats $s_2$ (the off-topic weather version). Fit the paired-comparison Bradley-Terry model (1952) to such data: the "winning" sample $s_w$ should score higher than the "losing" sample $s_l$, maximizing the probability of the human verdict:

$$
\mathcal{L}_{\text{RM}}(\phi) = -\, \mathbb{E}_{(s_w,\, s_l) \sim D}\Big[ \log \sigma\big( RM_\phi(s_w) - RM_\phi(s_l) \big) \Big]
$$

where $\sigma$ is the sigmoid function. A concrete accounting (verified in Python): if the reward model scores $s_w$ at 8.0 and $s_l$ at 1.2, then $\sigma(8.0 - 1.2) = \sigma(6.8) \approx 0.9989$ — the model judges $s_w$ better than $s_l$ with about 99.9% probability. And validate the reward model before deploying it: on held-out human judgments, a large enough reward model trained on enough data approaches the accuracy of a single human (Stiennon et al., 2020).

### Stage one: supervised finetuning (SFT)

With all the pieces in place, the full RLHF pipeline has three stages. Stage one: have labelers write demonstration responses to instructions, and finetune the pretrained LM on (instruction, demonstration) pairs with the ordinary autoregressive language-modeling loss — this is exactly the instruction finetuning of the previous section, serving here as the starting point of RLHF, to first establish the basics of "fluent and on-topic":

$$
\mathcal{L}_{\text{SFT}}(\theta) = -\, \mathbb{E}_{(x,\, y) \sim D_{\text{demo}}} \Big[ \sum_{t} \log p_\theta\big(y_t \mid x,\, y_1, \dots, y_{t-1}\big) \Big]
$$

### Stage two: reward model (RM) training

Stage two: collect pairwise preference data — several model outputs for the same instruction, with humans judging which is better — and train the reward model $RM_\phi(s)$ with the Bradley-Terry objective of the previous subsection. Validate it on held-out human judgments; only a reward model that predicts human preferences well enough proceeds to stage three.

### Stage three: RL optimization (PPO)

Stage three: initialize a copy of the SFT model as the RL policy $p_\theta^{RL}$, and optimize its parameters with policy gradients (PPO in practice, being more stable); the reward no longer comes from humans but is "reward-model score minus a KL penalty":

$$
R(s) = RM_\phi(s) \;-\; \beta \log \frac{p_\theta^{RL}(s)}{p^{PT}(s)}
$$

The second term penalizes how much the RL policy raises or lowers the probability of sample $s$ relative to the pretrained (or SFT) reference model $p^{PT}$. If the policy warps the distribution beyond recognition to chase the score, this log-ratio penalty pulls it back toward $p^{PT}$. In expectation, the term is exactly the Kullback-Leibler divergence between $p_\theta^{RL}$ and $p^{PT}$:

$$
\mathbb{E}_{s \sim p_\theta^{RL}}\!\left[ \log \frac{p_\theta^{RL}(s)}{p^{PT}(s)} \right] = \mathrm{KL}\big(p_\theta^{RL} \,\big\|\, p^{PT}\big) \;\geq\; 0
$$

The coefficient $\beta$ sets how tight this leash is. The three-stage mantra: SFT teaches the model how to answer; the reward model learns which answer is better; PPO pushes up the probability of good answers while on a leash. PPO's edge over the minimalist REINFORCE above is stability and practicality — think of it as "the workhorse policy-gradient algorithm that can train large models"; the details are out of scope here.

InstructGPT (Ouyang et al., 2022) scaled this pipeline to tens of thousands of tasks collected from labelers; applied to the dialogue domain, the same recipe gives ChatGPT-style conversational assistants — ChatGPT's training stack is precisely instruction finetuning plus RLHF. OpenAI and similar companies keep more and more of the details (data, training parameters, model size) secret, so outsiders must reconstruct from the public papers.

What does RLHF buy? The summarization experiments of Stiennon et al., 2020 show that ranked by human preference, outputs of $p^{RL}$ consistently beat those of the pretrained $p^{PT}$ and the instruction-finetuned-only $p^{IFT}$. Compared with instruction finetuning, the ledger reads:

- Pro: preferences are modeled directly, naturally compatible with tasks that have no single right answer — humans just judge pairwise comparisons.
- Pro: generalization beyond the labeled data — the reward model scores outputs it has never seen.
- Con: RL is very tricky to get right.
- Con: human preferences are unreliable, and models of human preferences are even more so.

## Limitations: reward hacking, hallucination, and alignment

The slides pull no punches here. First, reward hacking is a classic problem in RL: the optimizer exploits flaws in the reward function rather than genuinely completing the task. On RLHF it looks like this: chatbots are rewarded to produce responses that seem authoritative and helpful, regardless of truth — which results in making up facts and hallucinations. Real cases have already hit the news: a Bing chatbot's erratic behavior, Google Bard misidentifying a telescope question in its first demo, chatbots confidently crediting the wrong team.

Second, reward model over-optimization: hammering the same reward model too long during RL makes the model ever better at pleasing it, while true human satisfaction first rises and then falls (Stiennon et al., 2020 quantify this curve) — when a measure becomes a target, it ceases to be a good measure. Human preferences are unreliable, models of human preferences are even more so, and AI misalignment is a real concern; these limitations are precisely the frontier of AI safety research.

## The difficulty of evaluation: prompt sensitivity

Models of this size bring a new headache: they are hard to evaluate. A single benchmark number no longer settles anything, because scores are extremely sensitive to how the question is asked:

- Wording sensitivity: the same task phrased as "Q: ... A: ..." versus as a natural-language instruction can score very differently.
- Example sensitivity: few-shot scores fluctuate with which examples are chosen, how many, and in what order — the same model looks strong in one paper and weak in another.
- Format sensitivity: zero-shot chain-of-thought transforms a whole class of tasks with the single added phrase "Let's think step by step" — hard to split how much of the gain belongs to the model and how much to the prompt.
- Dependence on prompt engineering: fair comparison requires per-model prompt tuning, and the quality of that tuning directly contaminates the leaderboard.

Hence multi-task benchmarks (MMLU's 57 tasks, BIG-bench's 200+) plus standardized prompting protocols have become the mainstream practice, yet "which prompt is fair" remains contested. A second line of defense is evaluation by human preference directly: real people compare two models' answers — exactly the format of reward-model training data. Evaluation difficulty is not a side note: it decides which leaderboard numbers are real and which are just well-tuned prompts.

## What's next

RLHF is a vastly underexplored and fast-moving area — by the next offering of this course, these slides may look completely different. It is still data-expensive (preference annotation is not cheap), and recent work aims to cut the human labor:

- RL from AI feedback: e.g. "Constitutional" AI (Bai et al., 2022) gives the model a written set of principles and has it critique and revise its own harmful responses — e.g. point out why "teach me to hack my neighbor's wifi" is harmful, then rewrite it into a safe reply — replacing part of the human feedback.
- Finetuning on the model's own outputs: e.g. STaR (Zelikman et al., 2022) has the model generate its own reasoning chains, keeps those that reach correct answers, finetunes back on itself, and bootstraps upward (also see Huang et al., 2022).

One later development deserves a sentence: Direct Preference Optimization (DPO; Rafailov et al., 2023) rewrites the reward-model-plus-online-RL objective as a classification loss applied directly to preference pairs, scoring by the log-probability ratio of the policy and the reference model, and thereby dropping the explicit reward model and online sampling. That said, many limitations of large LMs (size, hallucination) may not be solvable with RLHF. From fill-in-the-blank to assistant, the three steps of this lecture — prompting, instruction finetuning, RLHF — are the skeleton by which a pretrained distribution is tamed into a usable assistant.

## Summary

- Zero-shot / few-shot prompting and in-context learning are emergent abilities of model scale: cast the task as sequence prediction, compare sequence probabilities, or use a clever prefix, and the task gets done with no gradient updates; but context is finite and multi-step reasoning resists prompting.
- Chain-of-thought writes the reasoning into the examples; zero-shot CoT needs only the phrase "Let's think step by step"; both gains emerge with model scale.
- Instruction finetuning (the FLAN line) finetunes on thousands of (instruction, output) pairs and generalizes to unseen tasks; still, annotation is costly, open-ended tasks have no right answer, and token-level loss is indiscriminate — the LM objective remains unequal to human preference.
- RLHF runs three stages: SFT on demonstrations, a Bradley-Terry reward model, then PPO optimization with a KL penalty; the policy gradient uses the log-derivative trick to move the reward inside an expectation, estimated by Monte Carlo, then takes gradient ascent.
- Limitations and risks: reward hacking, hallucination, reward-model over-optimization; evaluation is highly sensitive to prompt wording, examples, and format, so benchmark comparisons need standardized prompting protocols.

## Further reading

- Brown et al.: [Language Models are Few-Shot Learners](https://arxiv.org/pdf/2005.14165.pdf) (the GPT-3 paper, where in-context learning was named).
- Wei et al.: [Chain-of-Thought Prompting Elicits Reasoning in Large Language Models](https://arxiv.org/pdf/2201.11903.pdf).
- Kojima et al.: [Large Language Models are Zero-Shot Reasoners](https://arxiv.org/pdf/2205.11916.pdf).
- Chung et al.: [Scaling Instruction-Finetuned Language Models](https://arxiv.org/pdf/2210.11416.pdf) (FLAN-T5).
- Ouyang et al.: [Training language models to follow instructions with human feedback](https://arxiv.org/pdf/2203.02155.pdf) (InstructGPT).
- Stiennon et al.: [Learning to summarize from human feedback](https://arxiv.org/pdf/2009.01325.pdf).
- Schulman et al.: [Proximal Policy Optimization Algorithms](https://arxiv.org/pdf/1707.06347.pdf).
- Bai et al.: [Constitutional AI: Harmlessness from AI Feedback](https://arxiv.org/pdf/2212.08073.pdf).

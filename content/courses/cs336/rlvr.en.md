> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 16 (Post-training - RLVR, taught by Tatsu Hashimoto). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 16: Alignment II — RLVR and GRPO

Last lecture's RLHF has a soft spot: the reward is a learned proxy, and the policy will game it given time. But one family of tasks can be judged by machine — math has gold answers and code has unit tests. RLVR (reinforcement learning with verifiable rewards) replaces the reward model with a rule-based grader, trading "reward-model bias" for "grader loopholes": scoring is unambiguous and embarrassingly parallel. DeepSeek-R1 trained a strong reasoning model from a base model with pure RLVR and put the paradigm on stage. This lecture starts from the plainest policy gradient, passes through PPO, and lands at GRPO, which halves the memory.

### Verifiable rewards: let the rules referee

The grader for math does answer comparison: extract the final answer from the model output (say, the content of `\boxed{}`), normalize it, and compare against the gold string — 1 on a match, 0 otherwise. The grader for code simply runs the unit tests: 1 if every hidden test passes, 0 on any failure. Rewards are binary $r(y) \in \{0, 1\}$ with no scoring noise and no "training a reward model" stage; tens of thousands of problems can run concurrently, a natural fit for massive parallelism.

### Policy gradients: REINFORCE

View "answering one problem" as an episode: sample a full response $y$ from the policy $\pi_\theta(\cdot \mid x)$, and let the grader return a reward $R(y)$. The policy-gradient theorem gives the plainest gradient estimator:

$$
\nabla_\theta J(\theta) = \mathbb{E}_{y \sim \pi_\theta(\cdot \mid x)}\!\left[R(y)\, \nabla_\theta \log \pi_\theta(y \mid x)\right]
$$

Intuition: the sampled response's log-probability is nudged with the reward as its weight — high-reward samples go up, low-reward ones go down. REINFORCE has huge variance: binary rewards jitter across samples, so a baseline must be subtracted to cut it down. PPO uses a value network as the baseline; GRPO uses the mean over a group of samples for the same prompt — that is exactly the watershed between the two.

### From PPO to GRPO

PPO adds two things to REINFORCE. First, the clipped importance-sampling objective: the sampling ratio $\rho_t$ between the new and old policies is clipped to $1 \pm \epsilon$, bounding each update so a single step cannot run away and destroy the policy. Second, a value network (the critic): it estimates a per-token baseline and advantage, spreading the whole problem's 0/1 reward across tokens:

$$
J_{\mathrm{PPO}}(\theta) = \mathbb{E}_{t}\!\left[\min\!\left(\rho_t \hat{A}_t,\ \mathrm{clip}(\rho_t,\, 1-\epsilon,\, 1+\epsilon)\, \hat{A}_t\right)\right], \quad \rho_t = \frac{\pi_\theta(y_t \mid y_{<t})}{\pi_{\mathrm{old}}(y_t \mid y_{<t})}
$$

The critic is not cheap: it is as large as the policy, doubles the memory, and is as hard to train. GRPO (Group Relative Policy Optimization) simply drops the value network: sample $G$ responses for the same prompt and use the **group** statistics as the baseline — the advantage is no longer "critic estimate minus reward" but the group-normalized reward:

$$
\hat{A}_i = \frac{r_i - \mathrm{mean}(\{r_1, \dots, r_G\})}{\mathrm{std}(\{r_1, \dots, r_G\})}
$$

The on-site quiz rlvr-q3 and Assignment 5's grpo-advantage both revolve around this group: the rewards of 8 samples are $[1,1,0,0,0,0,0,0]$ (two correct, six wrong). Run both conventions:

```python
# GRPO advantage on one group: G=8 samples, reward 1 if the answer is correct
rewards = [1, 1, 0, 0, 0, 0, 0, 0]
G = len(rewards)
mean = sum(rewards) / G                          # group mean = 0.25
var = sum((r - mean) ** 2 for r in rewards) / G  # population variance
std = var ** 0.5                                 # = 0.4330

print("centered  :", rewards[0] - mean)                     # minus-mean variant
print("normalized:", round((rewards[0] - mean) / std, 4))   # full (r - mean) / std
```

The group mean is 0.25: under the "minus group mean" convention the correct samples get advantage 0.75 and the wrong ones $-0.25$ (exactly the quiz answer); dividing further by the population standard deviation 0.4330, the correct sample's full GRPO advantage is about 1.7321. Dropping the critic saves roughly half the memory and compute; the price is that an all-correct or all-wrong group yields all-zero advantages and no gradient — implementations usually skip such groups and spend compute only on prompts that discriminate.

### Emergent behavior in DeepSeek-R1

DeepSeek-R1-Zero ran a clean experiment: skip SFT and run RLVR directly on the base model. Behaviors nobody had taught appeared over training: responses grew longer; mid-solution self-reflection of the "wait, let me reconsider" kind emerged; the model would overturn its own intermediate steps and start over (the so-called "aha moments"). Response length and accuracy rose together — "think longer" became a learned strategy, not an injected rule. R1 adds cold-start data and multi-stage training on top. This is the loudest conclusion of the lecture: when verifiable rewards are sharp enough, reinforcement learning does not merely align a model — it grows new capability.

### Common pitfalls

- **The grader gets hacked**: the model learns to parrot the answer printed in the prompt or to stuff candidate strings into its output to game substring matching; the grader must extract strictly (only `\boxed{}` or a final answer on its own line) and defend against answer leakage.
- **Entropy collapse**: the policy quickly collapses to a single solution template, exploration stops, and accuracy plateaus; monitor the rollout entropy and intervene with entropy bonuses or temperature when needed.
- **RL prompts leaking the test set**: prompts drawn straight from benchmark test sets (MATH test problems used as training problems) inflate scores and invalidate evaluation; decontaminate the prompt set before training.
- **Fragile answer extraction**: grading by a "The answer is X" regex mis-judges the moment the model phrases differently, injecting reward noise; extraction rules must be paired with format constraints in the training prompt.
- **All-correct and all-wrong groups compute nothing**: when every reward is 1 or 0, advantages are all zero and the whole group yields no gradient; either skip such prompts or raise $G$ so a discriminating group is more likely.

### Practice and self-check

Finish the grpo-advantage task of [Assignment 5: Alignment](/workspace/cs336/a5-alignment) in the workspace: group advantages plus the simplest policy-gradient loss. The practice questions on the [Lecture 16 page](/courses/cs336/learn/rlvr) check whether you really read this page: where RLVR rewards come from, the key difference between GRPO and PPO, and how the 0.75 advantage is computed.

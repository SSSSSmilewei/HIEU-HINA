# Discussion 5: Reinforcement Learning

> This page is written by the HINA Association, adapting core exercises from the official Discussion 5 worksheet and pairing them with the key points of the official solutions; see the PDF links on this item for the original worksheet and the full solutions. For non-commercial study within our school only; all rights belong to the original course staff.

## What to do

This discussion drills hands-on computation for model-free reinforcement learning: first estimate the transition and reward models from a recorded episode, then work the Q-learning update rule sample by sample, and finish with the weight updates of approximate Q-learning. Every exercise can be done with pen and paper — work each one out yourself first, then expand the “key points of the official solution” to check.

## Core exercises

### Exercise 1: Q-learning, update by update

Pacman acts in an unknown MDP with states $\{A, B, C\}$ and actions $\{\text{Stop}, \text{Go}\}$. Take discount $\gamma = 1$ and learning rate $\alpha = 0.5$, initialize all Q-values to 0, and process the samples in the order given:

| # | s | a | s′ | r |
|---|---|---|---|---|
| 1 | A | Go | B | 2 |
| 2 | C | Stop | A | 0 |
| 3 | B | Stop | A | -2 |
| 4 | B | Go | C | -6 |
| 5 | C | Go | A | 2 |
| 6 | A | Go | A | -2 |

After all six samples have been processed, what are $Q(C, \text{Stop})$ and $Q(C, \text{Go})$?

<details>
<summary>Key points of the official solution</summary>

Only three updates involve these two Q-values; the other samples can be skipped:

$$Q(A, \text{Go}) \leftarrow 0.5 \cdot 0 + 0.5 \cdot (2 + \max_a Q(B, a)) = 1$$

$$Q(C, \text{Stop}) \leftarrow 0.5 \cdot 0 + 0.5 \cdot (0 + \max_a Q(A, a)) = 0.5$$

$$Q(C, \text{Go}) \leftarrow 0.5 \cdot 0 + 0.5 \cdot (2 + \max_a Q(A, a)) = 1.5$$

Answers: $Q(C, \text{Stop}) = 0.5$ and $Q(C, \text{Go}) = 1.5$.

</details>

### Exercise 2: Weight updates in approximate Q-learning

Switch the same MDP to a feature-based representation: $Q(s, a) = w_1 f_1(s, a) + w_2 f_2(s, a)$, where $f_1(s, a) = 1$ always; $f_2(s, a) = 1$ when $a = \text{Go}$ and $f_2(s, a) = -1$ when $a = \text{Stop}$. Start from weights $w_1 = w_2 = 0$, still with $\gamma = 1$ and $\alpha = 0.5$, and observe two samples in sequence: $(A, \text{Go}, B, r = 4)$ and $(B, \text{Stop}, A, r = 0)$. What are $w_1$ and $w_2$ after each sample?

<details>
<summary>Key points of the official solution</summary>

First sample: $Q(A, \text{Go}) = 0$, difference $= [r + \max_a Q(B, a)] - Q(A, \text{Go}) = 4$, so the update gives $w_1 = 0 + 0.5 \times 4 \times 1 = 2$ and $w_2 = 0 + 0.5 \times 4 \times 1 = 2$.

Second sample: $Q(B, \text{Stop}) = 2 \times 1 + 2 \times (-1) = 0$, while $Q(A, \text{Go}) = 2 + 2 = 4$, difference $= [0 + 4] - 0 = 4$, so the update gives $w_1 = 2 + 0.5 \times 4 \times 1 = 4$ and $w_2 = 2 + 0.5 \times 4 \times (-1) = 0$.

</details>

### Exercise 3: Learning a model from one episode, and how Q-values propagate

An unknown environment has four states $A$, $B$, $C$, $X$ and two actions $\leftarrow$ and $\rightarrow$. The agent recorded the 9-step episode below; replaying it in an infinite loop, every step reappears at the Q-learning iterations listed (one round every 9 iterations):

| step | s | a | s′ | r | iterations |
|---|---|---|---|---|---|
| 1 | A | → | B | 0 | 1, 10, 19, … |
| 2 | B | → | C | 0 | 2, 11, 20, … |
| 3 | C | ← | B | 0 | 3, 12, 21, … |
| 4 | B | ← | A | 0 | 4, 13, 22, … |
| 5 | A | → | B | 0 | 5, 14, 23, … |
| 6 | B | → | A | 0 | 6, 15, 24, … |
| 7 | A | → | B | 0 | 7, 16, 25, … |
| 8 | B | → | C | 0 | 8, 17, 26, … |
| 9 | C | → | X | 1 | 9, 18, 27, … |

(1) Doing model-based reinforcement learning from this episode, what are $\hat{T}(B, \rightarrow, C)$ and $\hat{R}(C, \rightarrow, X)$?

(2) Now run Q-learning instead (any $\gamma, \alpha \in (0, 1]$ gives the same answer). After which iteration do $Q(A, \rightarrow)$ and $Q(B, \leftarrow)$ first become nonzero?

<details>
<summary>Key points of the official solution</summary>

(1) Taking $\rightarrow$ at $B$ happened 3 times, 2 of them landing in $C$, so $\hat{T}(B, \rightarrow, C) = 2/3$; taking $\rightarrow$ at $C$ was observed once with reward 1, so $\hat{R}(C, \rightarrow, X) = 1$.

(2) Track how the reward propagates: $Q(C, \rightarrow)$ first becomes nonzero at iteration 9; one round later $Q(B, \rightarrow)$ follows at iteration 11; another round later $Q(A, \rightarrow)$ turns nonzero at iteration 14. Updating $Q(B, \leftarrow)$ needs $Q(A, \cdot)$, so it first becomes nonzero at iteration 22. Answers: iteration 14 for $Q(A, \rightarrow)$, iteration 22 for $Q(B, \leftarrow)$.

</details>

### Exercise 4: True or false

Decide whether each statement is true or false:

1. In Q-learning, you do not learn the model.
2. For TD learning, multiplying all rewards in the update by some nonzero scalar $p$ still guarantees finding the optimal policy.
3. In direct evaluation, you recalculate state values after each transition you experience.
4. Q-learning requires that all samples come from the optimal policy to learn optimal q-values.

<details>
<summary>Key points of the official solution</summary>

1. True. Q-learning is model-free: it learns the q-values directly, without estimating $T$ and $R$.
2. False. TD learning only does policy evaluation — it learns the values of states under a given policy and does not search for an optimal policy.
3. False. Direct evaluation computes state values from full episodes, using the recorded total rewards and visit counts, not after every single transition.
4. False. Q-learning is off-policy learning: even with suboptimal or random actions, it learns the optimal q-values as long as it explores enough.

</details>

## How to use it

Write out every update in full before checking answers: Exercise 1 is about the sample value $r + \gamma \max_a Q(s', a)$ blended into the old estimate via $\alpha$; in Exercise 3(2), the reward’s influence propagates one more link each time the episode loops. After the true/false questions, rewrite each wrong statement so it becomes correct. None of these exercises depends on the figures in the official worksheet.

> These notes were written by the HINA Association from the official materials of Course 3, Week 3 (Reinforcement learning) of Andrew Ng's Machine Learning Specialization. Course © DeepLearning.AI & Stanford Online (Coursera); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Formulas and code follow the official course; on any discrepancy, the official version prevails.

## Reinforcement Learning: Returns, the Bellman Equation, and Q-Learning

In the supervised learning you have seen so far, every sample arrives with the right answer attached; in reinforcement learning it never does. Instead there is an **environment** that hands out scores: the agent observes a **state**, picks an **action**, and the environment returns a **reward** and moves to a new state. Nobody tells you what you *should* have done — only delayed feedback on whether a step was worth taking. The course builds the minimal loop with two examples, a Mars rover and a lunar lander. This item is optional, but the ideas are worth everyone's while.

### The framework: states, actions, rewards, and policies

Four words define a reinforcement-learning problem: a state $s$ (the observable description of the environment, e.g. the lander's position, velocity, and tilt); an action $a$ (the choices available: fire the engines, tilt left, tilt right, do nothing); a reward $r(s)$ (the environment's immediate score, e.g. $+100$ for a safe landing, $-100$ for a crash, and about $-0.1$ for each extra moment of hovering, to nudge it toward landing); and a policy $\pi$ — the decision rule mapping states to actions. The goal of reinforcement learning is to find a policy with a high total score.

### Return: discounted sums of future rewards

A single-step reward is myopic: to judge an action you must look at the whole future it sets off. That sum is the **return** — future rewards weighted together, with heavier discounts the further out they are:

$$
G = \sum_{t=0}^{T}\gamma^{t}r_t
$$

The discount $\gamma\in(0,1)$ encodes "a point now beats a point two steps later" — it both models uncertainty about the far future and keeps the return bounded on infinitely long trajectories. The course's example uses $\gamma=0.5$. For the arithmetic (comprehension question 2 on this item), take the reward sequence $[1,0,1]$ starting at $t=0$:

```python
# discounted return with gamma=0.5, rewards [1, 0, 1] (comprehension item rl-q2)
gamma = 0.5
rewards = [1, 0, 1]
G = sum(gamma ** t * r for t, r in enumerate(rewards))
print(G)   # 1.25
```

$G=1+0.5\times 0+0.25\times 1=1.25$: a point two steps later is worth only a quarter of a point now.

### The Q function and the Bellman equation

More useful than "how good is this state" is "how good is taking this action in this state". The state-action value function $Q(s,a)$ is defined as the expected return from taking $a$ in $s$ and behaving optimally ever after. It satisfies the Bellman equation — "the immediate reward, plus the discounted best value of the next state":

$$
Q(s,a) = r(s) + \gamma\,\max_{a'}Q(s',a')
$$

(here $r(s)$ is the reward received for acting in $s$, and $s'$ is the state the environment then moves to). Take the course's Mars rover: a corridor of six squares, where reaching the right end (the sample) scores $+100$, retreating to the left end (the base) scores $+40$, every intermediate step scores $0$, and the discount is $\gamma=0.5$. The Q values are filled in **backwards from the end of the corridor**, one square at a time: the far square's value is known, the square beside it gets $0+0.5\times$ (the far value), and so on until the whole table is filled. With Q in hand, the optimal policy is a table lookup: $\pi(s)=\arg\max_a Q(s,a)$ — always take the highest-valued action.

Here is an example small enough to do in your head: a three-square corridor where the action entering the terminal square scores $4$ and every other step scores $0$, with $\gamma=0.5$. In the square before the terminal, going right has $Q=4$; one square earlier, $Q=0+0.5\times 4=2$. The greedy walk actually collects $0+0.5\times 4=2$, matching Q's estimate — which is exactly the Bellman equation's meaning: an action's value is its immediate reward plus the discounted value of "playing optimally from then on".

### Exploration vs. exploitation: ε-greedy

The Q table is built by trying: without trying, the value of another road stays unknown. But endlessly trying new roads wastes the good roads you already know — exploration and exploitation are born in tension. ε-greedy is the simplest balance: with probability $1-\epsilon$ take the current best-Q action (exploit), with probability $\epsilon$ pick one at random (explore). Early in training ε is large and bold; it decays as training progresses, and the policy settles late.

### Continuous states: fitting Q with a neural network

The lunar lander's state is continuous (position, velocity, angle, …) — no table can hold it. Deep Q-learning (DQN) learns the whole table at once with a neural network $\hat Q(s,a;\mathbf w)$. Three engineering points from the course's lunar-lander experiment: each step trains on a small random subset of the experiences (a minibatch) rather than the whole trajectory; the target network's weights are not copied from the main network but updated softly,

$$
\mathbf{w}_{\text{target}} \leftarrow \tau\,\mathbf{w} + (1-\tau)\,\mathbf{w}_{\text{target}}
$$

(with $\tau$ tiny, e.g. $0.01$, so the target network crawls after the main one instead of chasing its own shadow); and ε decays over training, exploring less and less. With the three pieces in place, the lander goes from crashing wildly to touching down smoothly.

### How it differs from supervised learning

In supervised learning every $x$ comes with the "right answer" $y$; in reinforcement learning nobody tells you what each step *should* have been — only sparse, delayed reward signals. A landing's success is one total score for a trajectory of hundreds of steps, and which step deserves the blame is unclear (the credit-assignment problem). Worse, the data distribution depends on the agent's own behavior: the better it gets, the better the states it sees, so the training distribution drifts as training proceeds. Evaluation is harder too: a falling loss does not prove a better policy — only actual returns speak.

### Common pitfalls

- **Badly designed rewards teach bad habits**: if hovering costs nothing, the lander learns never to land. Before fixing a reward, ask, "what nonsense maximizes this score?"
- **Careless γ**: too close to 1 on long trajectories means high-variance, unstable returns; too small makes the agent myopic, trading the endgame for present crumbs. Start from the order of the trajectory length.
- **ε decaying too fast or never**: too fast locks onto a mediocre path before anything better is found; never decaying means never converging. A linear decay over training progress works well.
- **Expecting a per-step correct answer like supervised learning**: there is none — only rewards. Evaluate with average return, not single-step loss.
- **Hard-copying the target network**: every copy yanks the regression target of $Q$, and training oscillates or diverges; use a small-τ soft update.

### Practice and self-check

Return to [this item](/courses/ml/learn/reinforcement-learning) for the 3 comprehension questions on returns, the $\gamma=0.5$ arithmetic, and ε-greedy; with that, the specialization's lectures are complete — if any problems of [Assignment 5](/workspace/ml/a5-unsupervised) remain, finish them in the workspace; then take the timed [final assessment](/courses/ml/exam/exam-final) to wrap up the whole specialization.

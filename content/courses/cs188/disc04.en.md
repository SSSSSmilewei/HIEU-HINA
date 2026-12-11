# Discussion 4: Markov Decision Processes

> This page is written by the HINA Association, adapting the core problems of the official Discussion 4 worksheet with the key points of the official solutions; see the PDF links on the discussion item for the original worksheet and full solutions. For non-commercial study within our school only; all rights belong to the original course staff.

## What to do

This discussion covers Lectures 9–10, on Markov decision processes: transition and reward functions, value iteration, policy extraction, and policy iteration. Core problems 1–4 are the official "micro-blackjack" problem; problem 5 is adapted from the "water park" problem (the official figure shows a branching slide, simplified here into a straight path). Work through them under time pressure before unfolding the solution boxes.

## Core problems

### Problem 1: Write the transition and reward functions

Micro-blackjack: the deck has only three cards, worth 2, 3, and 4 points, each with probability one third; a state is the current hand total (0, 2, 3, 4, 5, and Done), and the actions are "stop" and "draw". As soon as the total reaches 5 or more the game is forced to Done. Write the transition function T(s, a, s') and the reward function R(s, a, s') for each state-action pair.

<details>
<summary>Key points of the official solution</summary>

Draw: from state 0, go to 2, 3, 4 with probability 1/3 each; from state 2, go to 4, 5, Done with probability 1/3 each; from state 3, go to 5 with probability 1/3 and to Done with probability 2/3; from states 4 and 5, necessarily go to Done. Stop: from any state s, necessarily go to Done. Rewards: stopping pays out the hand total, R(s, stop, Done)=s; drawing gives immediate reward 0 (the payoff is settled when you stop).

</details>

### Problem 2: The value iteration table

Take discount factor gamma=1 and V0=0 for all states. Compute V1 through V4.

<details>
<summary>Key points of the official solution</summary>

V1 = (0, 2, 3, 4, 5): in the first iteration every state just sees the stop payoff. V2 = (3, 3, 3, 4, 5): from state 0 drawing yields (2+3+4)/3=3; from state 2 drawing yields (4+5+0)/3=3; from state 3 drawing yields 5/3, below the stop value 3. V3 = (10/3, 3, 3, 4, 5): the expectation from state 0 rises to (3+3+4)/3=10/3. V4 equals V3: value iteration has converged.

</details>

### Problem 3: Extract the optimal policy

From the converged values of Problem 2, write the optimal action for each state and justify it.

<details>
<summary>Key points of the official solution</summary>

State 0: draw (10/3 > 0). State 2: draw (3 > 2). State 3: stop (3 > 5/3). States 4 and 5: stop. Intuition: with a small hand, keep drawing to build up value; with a large hand, stop immediately and cash in the points you have.

</details>

### Problem 4: One step of policy iteration

Let the current policy pi_i be "draw in states 0, 3, 5; stop in states 2, 4". First evaluate the policy (gamma=1), then perform one policy improvement step. What is the new policy?

<details>
<summary>Key points of the official solution</summary>

Evaluation: V_pi(5)=0 (drawing busts into Done with reward 0); V_pi(4)=4; V_pi(3)=0 (drawing busts with probability 2/3, and the state 5 it reaches with probability 1/3 also has value 0); V_pi(2)=2; V_pi(0)=(2+0+4)/3=2. Improving state by state: state 0, draw 2 > 0, keep drawing; state 2, stop 2 > draw 4/3, keep stopping; state 3, stop 3 > draw 0, switch to stopping; state 4, keep stopping; state 5, stop 5 > draw 0, switch to stopping. The new policy is (draw, stop, stop, stop, stop), already equal to the optimal policy: policy iteration converges in one step.

</details>

### Problem 5: Value iteration on the waterslide

A slide is made of 7 positions A, B, C, D, E, F, G laid out in a straight line (the official figure has a branching slide; this page simplifies it into a path). In each position there are two actions: move one square to the neighboring position ahead or behind (from A only forward, from G only backward); climbing the ladder (the connections C→D and D→E) costs -1 per step, while sliding (the connections E→F and F→G) pays +2 per step; all other moves pay 0. Rewards are collected when moving. What does value iteration produce with gamma=1, and how does a smaller gamma (say 0.1) change the picture?

<details>
<summary>Key points of the official solution</summary>

With gamma=1 you can slide from E down to G, climb back up, and repeat the +2 loop forever, so the optimal values V*(s) are infinite: V_k grows without converging, and the official table's gamma=1 entries V10(A)=2 and V10(E)=4 are merely the time-limited values with 10 steps. With a small gamma (say 0.1), future rewards are discounted hard: the -1 of climbing lies too far ahead and the +2 of sliding is crushed as well, so V*(A)=0 (heading for the slide does not pay) and V*(E)=2.2 (already at the top, just slide down). Takeaway: an MDP with a positive-reward cycle does not converge under value iteration with gamma=1; you must use gamma<1.

</details>

## How to use it

Do the problems on paper under time pressure—especially the value iteration table of Problem 2, which is worth pushing through in full—then check against the key points. The related quick self-check problems live in the items of Lectures 9–10, and the official walkthrough video fills in angles you may have missed.

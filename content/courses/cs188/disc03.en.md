# Discussion 3: Game Trees

> This page is written by the HINA Association, adapting the core problems of the official Discussion 3 worksheet with the key points of the official solutions; see the PDF links on the discussion item for the original worksheet and full solutions. For non-commercial study within our school only; all rights belong to the original course staff.

## What to do

This discussion covers Lectures 7–8, on game trees: minimax, alpha-beta pruning, and expectimax. The game tree of the four core problems below has been transcribed from the official figure into text (a maximizer level on top, a minimizer or chance level below). Work through them under time pressure before unfolding the solution boxes. The worksheet also has a nonzero-sum game tree whose leaf utilities require the figure—finish it with the PDF on the discussion item.

## Core problems

### Problem 1: Compute the minimax values

A zero-sum game tree: the root is a maximizer with 3 minimizer children, and each minimizer has 3 leaves. From left to right the leaves are 10, 8, 3; 2, 15, 7; 6, 5, 4. With both players acting optimally, compute the value of each minimizer node and of the root.

<details>
<summary>Key points of the official solution</summary>

Each minimizer takes the minimum of its leaves: min(10,8,3)=3, min(2,15,7)=2, min(6,5,4)=4. The root takes their maximum: max(3,2,4)=4.

</details>

### Problem 2: Which leaves can alpha-beta prune?

Run left-to-right alpha-beta pruning on the tree of Problem 1 (when choosing which child to visit first, take the leftmost unvisited child). Which leaves can be pruned? If none, explain why.

<details>
<summary>Key points of the official solution</summary>

After the first minimizer is evaluated, alpha=3. Entering the second minimizer: after seeing the leaf 2, beta=2 is already at or below alpha=3, so the remaining two leaves, 15 and 7, are pruned. In the third minimizer, beta falls from 6 to 5 to 4 while staying above alpha=3, so nothing is pruned there. Exactly the leaves 15 and 7 are pruned.

</details>

### Problem 3: Switch to expectimax

Replace each minimizer in the tree of Problem 1 with a chance node that picks one of its three values uniformly at random (probability 1/3 each). Compute the expected value of each chance node and the expectimax value at the root.

<details>
<summary>Key points of the official solution</summary>

The chance nodes evaluate to (10+8+3)/3=7, (2+15+7)/3=8, and (6+5+4)/3=5; the root takes the maximum, 8.

</details>

### Problem 4: Can expectimax prune?

Run alpha-beta pruning on the expectimax tree of Problem 3. Which leaves can be pruned?

<details>
<summary>Key points of the official solution</summary>

None. After seeing part of a chance node's leaves (say the 2 of the middle node), the unseen leaves are unbounded and could be high enough to raise that node's average, so we cannot rule out that it beats the best value found so far. The official solution adds: with a known upper bound on leaf values (say the rightmost chance node's children are all at most 10), pruning becomes possible—after seeing 6 and 5, that node's expectation is at most (6+5+10)/3=7 < 8, so its last leaf can be pruned.

</details>

## How to use it

Do the problems on paper under time pressure, then check against the key points. The nonzero-sum game tree requires the figure—finish it on the official worksheet (PDF link). The related quick self-check problems live in the items of Lectures 7–8, and the official walkthrough video fills in angles you may have missed.

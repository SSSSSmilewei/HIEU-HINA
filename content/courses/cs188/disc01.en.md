# Discussion 1: Search

> This page is adapted by the HINA Association from the official Discussion 1 worksheet: it presents the core exercises together with key points of the official solutions. See the PDF links on the course item for the original worksheet and the full solutions; for non-commercial study within our school only, all rights belong to the original course staff.

## What to do

This discussion corresponds to Lectures 1–4 and drills search: the order in which graph search strategies expand states, state space design, and the admissibility of heuristics. Give yourself about 40 minutes with pen and paper for the four core exercises below before checking the answers. On the official worksheet the search graph is a drawing with arrows; this page transcribes it into an edge table. The maze and Pacman grids in the original are illustrations only — every exercise here can be done without looking at any picture.

## Core exercises

### Exercise 1: Search algorithms in action

A search problem has six states — Start, A, B, C, D, Goal — with directed edges whose costs are listed below.

| From | To | Cost |
| --- | --- | --- |
| Start | A | 2 |
| Start | B | 3 |
| Start | D | 5 |
| A | C | 4 |
| B | D | 4 |
| C | D | 1 |
| C | Goal | 2 |
| D | Goal | 5 |

For depth-first, breadth-first, and uniform-cost graph search, write out the order in which states are expanded and the path returned. Ties resolve so that states with earlier alphabetical order are expanded first; in graph search a state is expanded at most once.

<details>
<summary>Key points of the official solution</summary>

Depth-first: expanded Start, A, C, D, Goal; path returned Start-A-C-D-Goal. Breadth-first: expanded Start, A, B, D, C, Goal; path returned Start-D-Goal. Uniform cost: expanded Start, A, B, D, C, Goal; path returned Start-A-C-Goal with total cost 8 — the g-values are A=2, B=3, D=5, C=6; Goal first enters the priority queue at cost 10 (via D) and is improved to 8 (6+2) when C is expanded, so the returned path goes through C.

</details>

### Exercise 2: Search and heuristics

A car-like agent wishes to exit an M-by-N maze. The agent always faces one of N, S, E, W; the action fast increments its velocity by 1 and slow decrements it by 1, after which it moves a number of squares equal to its new velocity; it may only turn 90 degrees in place while stationary (velocity 0); any action that would collide with a wall or take the velocity outside [0, Vmax] is illegal. The goal is to park on the exit square in as few actions (time steps) as possible. (1) What is the size of the state space? (2) Is the Manhattan distance from the agent’s location to the exit admissible? (3) State and justify a non-trivial admissible heuristic that is not the Manhattan distance to the exit.

<details>
<summary>Key points of the official solution</summary>

(1) A state is (facing direction, position, speed), so the state space has 4MN(Vmax+1) states, with integer speeds from 0 to Vmax. (2) Not admissible: by speeding up and then slowing down the agent’s average speed can exceed 1. Official example: from 9 squares away, it reaches the exit in 6 actions (three fast moves covering 1+2+3 squares, then three slow moves covering 2+1+0 squares, stopping on the exit), so the Manhattan distance of 9 overestimates the true cost of 6. (3) From weakest to strongest: the number of turns needed to face the exit; d/Vmax (a relaxation with no walls where speed can change arbitrarily and then stay constant); better still, account for acceleration and deceleration: the acceleration and deceleration phases together cover Vmax² squares, so use d/Vmax when the Manhattan distance d≤Vmax² and d/Vmax+Vmax otherwise. The last heuristic dominates the previous ones and still never overestimates.

</details>

### Exercise 3: Inadmissible heuristics and A*

(1) If we use an inadmissible heuristic in A* graph search, is the search complete? Is it optimal? (2) What advantage might an inadmissible heuristic have over an admissible one?

<details>
<summary>Key points of the official solution</summary>

(1) If the heuristic is bounded, A* graph search eventually visits every node, so it is still complete; but optimality is no longer guaranteed — it can make the truly best goal look far away and return a suboptimal one. (2) Running time depends on the number of nodes expanded and the time spent per node: an inadmissible heuristic may be faster to compute, and may track the true cost more closely (while sometimes overestimating), expanding fewer nodes; the price is losing the optimality guarantee, and some problems are fine with suboptimal solutions anyway.

</details>

### Exercise 4: Pacfriends unite

In an M-by-N grid, Pacman and his P−1 Pacfriends together eliminate G stationary ghosts: each turn every Pacman independently chooses one of up, down, left, right, and any action that would put two Pacmen on the same square results in no movement for either; the Pacmen are indistinguishable, and so are the ghosts; no matter how many Pacmen move in a turn, the cost of the turn is 1; stepping onto a ghost’s square eliminates it. A state is the whole board configuration and the goal is to eliminate all ghosts. (1) With P=1, how large is the minimal state space representation? (2) With P=1, decide whether each of these heuristics is admissible: the sum of Manhattan distances from Pacman to every ghost; the number of ghosts times the maximum Manhattan distance to any ghost; the number of remaining ghosts. (3) With P=G, how large is the state space? Are the following admissible: the largest, and the smallest, of the Manhattan distances between each Pacman and its closest ghost; the number of remaining ghosts; the number of remaining ghosts divided by P?

<details>
<summary>Key points of the official solution</summary>

(1) Only Pacman’s position and which of the G ghosts remain must be recorded: MN·2^G; ghosts are stationary, so their positions are known. (2) The sum is inadmissible: with three ghosts in a horizontal line adjacent to a Pacman one square to their left, the sum is 1+2+3=6 while 3 moves suffice. Ghosts-times-max-distance also overestimates (3×3=9＞3). The number of remaining ghosts is admissible — at most one ghost can be eliminated per turn, so it is always a lower bound on the remaining cost (and it is also consistent). (3) Pacmen are indistinguishable, so their positions are counted by the binomial coefficient C(MN,P), giving C(MN,P)·2^G. The largest distance is inadmissible (one Pacman next to the ghosts and one far away makes it overestimate); the smallest is admissible (eliminating any ghost takes at least that many steps); the number of remaining ghosts is inadmissible (several Pacmen can eliminate several ghosts in one turn); remaining ghosts divided by P is admissible — with P=G it never exceeds 1, the cost of one turn, and is 0 when no ghosts remain.

</details>

## How to use it

Do the exercises on paper under time pressure first, then check each against the key points above; for the ones you missed, go back to the matching lecture items, reread the notes, and take the self-check problems there; finally watch the official walkthrough video for angles you did not think of.

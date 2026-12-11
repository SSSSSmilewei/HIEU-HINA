# Project 3: Reinforcement Learning

> This page is adapted by the HINA Association from the official UC Berkeley CS188 project specification for non-commercial study; please treat the official project page as authoritative.

## What This Project Is

The official Project 3: implement value iteration and Q-learning — first offline planning and trial-and-error learning in Gridworld, then putting your Q-learner behind Pacman himself. The nine problems cover batch value iteration, BridgeGrid parameter analysis, prioritized sweeping value iteration (the official extra-credit question), epsilon-greedy exploration, and feature-based approximate Q-learning.

## How to Start

- Open the assignment desk on this entry; the starter code is already loaded. Only three files are editable (`valueIterationAgents.py`, `qlearningAgents.py`, `analysis.py`), everything else is read-only, and every spot to fill is marked `*** YOUR CODE HERE ***`.
- Write your code in the editor and hit "Submit": the site judges with the official autograder headlessly, and you only get AC when **every** official test case for that question passes; the test output is relayed back verbatim so you can debug from the messages.
- After you pass, your code is saved into your repository automatically (directory `reinforcement`); "My Repository" keeps every passing version, and you can download the code back to keep working on it.

## Against the Official Version

The official project page (English) and the starter-code zip are linked on this entry. The official Question 10 (AI Usage Reflection) is only a Gradescope form and is not collected here. Site judging uses the same cases as the official command `python3 autograder.py -q qN --no-graphics`, which you can also run locally to self-check.

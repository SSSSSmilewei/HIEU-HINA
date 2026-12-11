# Project 4: Bayesian Networks and HMM Ghostbusters

> This page is adapted by the HINA Association from the official UC Berkeley CS188 project specification for non-commercial study; please treat the official project page as authoritative.

## What This Project Is

The official Project 4 (Ghostbusters): Pacman turns the tables and hunts ghosts — they are invisible, so he can only locate them from noisy sonar distance readings. The eleven questions start from Bayes net structure, factor joins and elimination, and variable elimination, then move to exact inference with the HMM forward algorithm (observation updates, time elapse, and hunting on the board), and finish with particle filtering, until the beliefs keep up with roving packs of ghosts.

## How to Start

- Open the assignment desk on this entry; the starter code is already loaded. Only three files are editable (`factorOperations.py`, `inference.py`, `bustersAgents.py`), everything else is read-only, and every spot to fill is marked `*** YOUR CODE HERE ***`.
- Write your code in the editor and hit "Submit": the site judges with the official autograder headlessly, and you only get AC when **every** official test case for that question passes — the grader both compares your belief distributions step by step and lets your finished greedy agent play real winning games.
- After you pass, your code is saved into your repository automatically (directory `tracking`); "My Repository" keeps every passing version, and you can download the code back to keep working on it.

## Against the Official Version

The official project page (English) and the starter-code zip are linked on this entry. The official Question 12 (AI Usage Reflection) is only a Gradescope form and is not collected here; the official page splits Question 5 into 5a (the distribution class) and 5b (observation probability), which the site's q5 covers as one question. Site judging uses the same cases as the official command `python3 autograder.py -q qN --no-graphics`, which you can also run locally to self-check.

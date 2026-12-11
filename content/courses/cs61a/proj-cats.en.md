# Project 2: Cats (A Typing Speed Test and Autocorrect)

> This page is rewritten by the HINAA (海纳协会) based on the official project description and is not a translation of the original; when working on the project, please treat the official original as authoritative (see the links at the bottom of the page).

## Introduction

Cats (Computer Aided Typing Software) is a program that measures typing speed: a passage is displayed on the screen, you type along, and the program computes your speed and accuracy. You will then add **autocorrect**—when you mistype a word, the program finds the "closest" word in the dictionary and replaces it; finally, you will add **multiplayer racing**.

## What You Will Write

All code goes in `cats.py`.

**Phase 1: Typing Tests**

| Problem | Description |
|---|---|
| 1 | `pick`: select the kth paragraph that satisfies a condition from a set of paragraphs. |
| 2 | `about`: return a predicate function that checks whether a paragraph contains any of the words in a keyword list; it can serve as the selection condition for `pick`. |
| 3 | `accuracy`: compare the typed paragraph with the original and compute the per-word accuracy. |
| 4 | `wpm`: compute the number of words typed per minute from the number of characters typed and the time elapsed. |

**Phase 2: Autocorrect**

| Problem | Description |
|---|---|
| 5 | `autocorrect`: find the word in the word list with the smallest "difference" from the typed word; the difference is computed by a function passed in, and no replacement is made if it exceeds the limit. |
| 6 | `furry_fixes`: a simple difference function—compare the two words position by position and count how many letters differ (any positions where the lengths differ count as well). Must be implemented using recursion. |
| 7 | `minimum_mewtations`: edit distance—the minimum number of "insert, delete, or replace a letter" steps needed to turn one word into the other. This is the hardest problem in the project and requires tree recursion. |

**Phase 3: Multiplayer**

| Problem | Description |
|---|---|
| 8 | `report_progress`: compute and report a player's current progress. |
| 9 | `time_per_word`: use the timestamps to compute how long each player took on each word, and build a "race" data abstraction. |
| 10 | `fastest_words`: determine, for each word, which player typed it the fastest. |

Phase 4 (optional): speed up `minimum_mewtations` with memoization.

## How to Work on It

1. Download the starter code and unzip it. After finishing each problem, run `python3 ok -q problem_number --local`.
2. Run `python3 cats_gui.py` to open the graphical interface in a browser and measure your own typing speed.
3. Knowledge used: sequences and list comprehensions (Lectures 11–12), recursion and tree recursion (Lectures 9–10), data abstraction (Lecture 13). We recommend finishing Homework 3 and Lab 4 before starting.

# Project 1: Hog (A Dice Game)

> This page is rewritten by the HINAA (海纳协会) based on the official project description and is not a translation of the original; when working on the project, please treat the official original as authoritative (see the links at the bottom of the page).

## The Rules of the Game

Two players take turns, and the first to reach `GOAL` points (100 by default) at the end of their own turn wins. On each turn, the current player chooses how many dice to roll at once (0 to 10), and the score for that turn is the sum of all the dice. There are also three special rules:

- **Sow Sad (rolling a 1)**: If any of the dice shows a 1, the turn scores only 1 point. For example, rolling 7 dice of which 5 show a 1 scores only 1 point; rolling 4 dice that all show a 3 scores 12 points.
- **Boar Brawl (rolling no dice)**: When 0 dice are rolled, the score is 3 times the absolute difference between the tens digit of the opponent's score and the ones digit of the player's own score; if the result is less than 1, the score is 1 point. When a score has only one digit, the tens digit counts as 0. For example, with your own score at 21 and the opponent's at 46, rolling 0 dice scores 3 × |4 − 1| = 9 points.
- **Sus Fuss (suspicious numbers)**: A number with exactly 3 or 4 factors (including 1 and itself) is called "suspicious". After the dice points are added, if the player's total is suspicious, the total is immediately raised to the nearest prime number greater than it.

## What You Will Write

The starter code already sets up the game framework, the graphical interface, and the tests; you only need to complete the functions in `hog.py`.

**Phase 1: The Rules of the Game**

| Problem | Description |
|---|---|
| 0 | Read `dice.py` to understand how "dice" are represented as non-pure functions that take no arguments, and answer the conceptual questions. |
| 1 | `roll_dice`: roll the given number of dice and implement the Sow Sad rule. |
| 2 | `boar_brawl`: compute the score for a turn with 0 dice rolled. |
| 3 | `take_turn`: choose between `roll_dice` and `boar_brawl` to compute a turn's score based on the number of dice rolled. |
| 4 | `num_factors`, `sus_points`, `sus_update`: detect suspicious numbers and implement the Sus Fuss rule. |
| 5 | `play`: simulate a whole game in which the two players alternate turns following their own strategies until someone reaches the goal score. |

**Phase 2: Strategies**

| Problem | Description |
|---|---|
| 6 | `always_roll`: return a strategy that always rolls n dice (higher-order functions). |
| 7 | `is_always_roll`: determine whether a strategy rolls the same number of dice for every possible game state. |
| 8 | `make_averaged`: return a new function that calls the original function many times and averages the results. |
| 9 | `max_scoring_num_rolls`: use experimentation to find the number of dice with the highest average score. |
| 10 | `boar_strategy`: roll 0 dice when doing so earns enough points; otherwise roll the default number of dice. |
| 11 | `sus_strategy`: take both the Boar Brawl and the Sus Fuss rules into account. |
| 12 (optional) | `final_strategy`: design your own strongest strategy. |

## How to Work on It

1. Download the starter code (linked at the bottom of the page) and unzip it.
2. After finishing each problem, run `python3 ok -q problem_number --local` (for example, `python3 ok -q 01 --local`) to check; after finishing all of them, run `python3 ok --score --local`.
3. After finishing Phase 1, you can run `python3 hog_gui.py` to open the graphical interface and play against the computer.
4. Knowledge used: control statements (Lecture 3), higher-order functions (Lectures 4–5). We recommend finishing Homework 1 and Homework 2 before starting.

The official course allows two students to complete the project as a pair. When self-studying, we recommend finishing it on your own first and then discussing ideas with classmates.

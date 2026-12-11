# Lecture 25: Midterm Review

> This page was compiled by 海纳协会 (HINAA) for midterm review when studying on your own. The official session is a live walkthrough of past exam problems; the slides are handwritten board work, with no separate notes, and the textbook has no corresponding section either. The video (Bilibili episode 25, "Data Examples") covers the same kind of example problems; the official course also keeps the recording of this lecture on YouTube (see the video sources above this entry).

## Exam Coverage

The midterm covers Lectures 1–24:

| Part | Lectures | Textbook |
|---|---|---|
| Functions, control, higher-order functions, environments | 1–8 | Sections 1.1–1.6 |
| Recursion, tree recursion | 9–10 | Section 1.7 |
| Sequences, containers, data abstraction, trees | 11–14 | Sections 2.1–2.3 |
| Mutability, iterators, generators | 15–17 | Section 2.4, Section 4.2 |
| Objects, attributes, inheritance, representation | 18–21 | Sections 2.5–2.7 |
| Composition (linked lists, the `Tree` class), decomposition, efficiency | 22–24 | Sections 2.8–2.9 |

The new material since the Quest (from Lecture 9 on) makes up the bulk; the functions-and-environments part already has a checklist in the Quest review (the Lecture 8 notes), so read the two side by side.

## Common Problem Types and Matching Exercises

- **"What would Python display"**: the key topics are mutability (a list shared by several names), iterators being usable only once, and the lookup order of class attributes versus instance attributes. Practice: Lab 5 Q1 and Q5, Lab 7 Q1.
- **Environment diagrams**: environment diagrams with nested functions, `lambda`, and mutable lists. Practice: Discussion 2, Lab 2 Q6.
- **Recursion and tree recursion**: write the base cases first, then assume the subproblems are already solved. Practice: Homework 3's "Count Dollars", Discussion 4.
- **Trees**: be fluent with both the function-abstraction versions `tree`, `label`, `branches` and the `Tree` class. Practice: Homework 4's "Maximum Path Sum", Discussion 5, Homework 6's "Delete".
- **Generators**: generators built with tree recursion (`yield from`). Practice: Discussion 6's "Partitions", Homework 5's "Yield Paths".
- **Object-oriented programming**: completing a class from its doctests. Practice: Discussion 7's "Counter" (originally a problem from the Fall 2024 final exam).
- **Linked lists**: processing `first` and `rest` recursively, plus in-place modification. Practice: Lab 7's "Duplicate Link".
- **Efficiency and orders of growth**: writing the order of growth (Θ) of a loop or a recursion, or improving an inefficient implementation. Practice: the practice problems of Lecture 24.

## How to Review

1. First redo the exercises listed above; for any you cannot solve, go back to the corresponding notes.
2. Download two or three past midterm papers from the official Resources page, finish them **within the time limit**, then grade them against the solutions. A low score on the first self-test is normal; what matters is filing the mistakes away by topic.
3. The official course allows one sheet of notes written by yourself (a cheat sheet) during the exam. The very process of organizing your notes is excellent review: write down the approach for each type of problem and the places where mistakes are easy to make.

## Problem-Solving Habits

- Read the docstring and the example calls first to be clear about the function's input and output, and only then look at the blanks.
- Each blank in a fill-in problem usually needs just one short expression. If what you are writing is getting long, the approach has probably gone astray.
- After writing an answer, trace one example all the way through in your head (or on paper) and check the edge cases: the empty list, leaves, `n` equal to 0.

## Self-Check List

- [ ] Can answer any "what would Python display" problem without running the code, including ones with shared lists and iterators.
- [ ] Can draw environment diagrams without hesitation: the parent of a new frame, return values, name shadowing — right on the first try.
- [ ] Can state the base case of a recursion problem out loud before putting pen to paper.
- [ ] Know the attribute and method names of the `Tree` class and linked lists (`label`, `branches`, `first`, `rest`) without looking them up in the notes.
- [ ] Can state the order of growth of common implementations within 30 seconds (nested loops, tree recursion, memoization).

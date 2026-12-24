# Lecture 8: Quest Review

> This page was compiled by 海纳协会 (HINAA) for Quest review when studying on your own. The official session is a review class with no separate notes, and the textbook has no corresponding section either. The official course only provides the recording on bcourses for enrolled students; there is no public video. Spring 2024 did not have this lecture (the Quest was not given that year), so the Bilibili playlist has no corresponding episode either. Just review by following the checklist below.

## What the Quest Is

The Quest is a small quiz in week 4 of the semester, covering the first three weeks:

- Expressions, names and assignment, and the rules for evaluating call expressions (textbook Sections 1.1–1.3)
- The difference between `print` and `return`, and `None` (Lab 1)
- Conditional statements, `while` loops, and short-circuit evaluation of `and` / `or` (textbook Section 1.5, Lab 2)
- Higher-order functions: functions as arguments and functions as return values (textbook Section 1.6)
- `lambda` expressions and environment diagrams (Lecture 5, Discussion 2)

## How to Review

1. **Redo the "what would Python display" problems.** Work through the problems of this kind in the practice problems of Lectures 1–5 and in Labs 1 and 2 once more, and for each problem you got wrong, be able to explain exactly which step went wrong.
2. **Draw environment diagrams by hand.** For the environment diagram problems in Discussions 1 and 2, draw them on paper first, then check by stepping through in Python Tutor. The fixed steps for drawing:
   - On a `def`: draw the function object (noting its parent frame) and bind the function's name in the current frame.
   - On a call: evaluate the operator and the operands first, then open a new frame, mark its parent as **the frame in which the function was defined**, and bind the formal parameters to the arguments.
   - When the function returns: write the return value in the frame.
3. **Do past exam problems under time pressure.** The official Resources page has past exams with solutions. Pick a Quest or the first half of a midterm, finish it within the time limit, then grade it against the solutions.
4. **Finish the problems in the discussions labeled "Exam Prep".** For example, "Repeating" from Discussion 1 and "Ups and Downs" from Discussion 2.

## Common Mistakes

- Treating what `print` displays as the return value: `print` returns `None`.
- Forgetting that `and` and `or` return one of the operands itself, not necessarily `True` or `False`.
- In environment diagrams, labeling the new frame's parent as the frame of the caller. The parent frame is determined by where the function is **defined**.
- Confusing "the function itself" with "the value obtained by calling the function": `f` is the function, and `f()` is the result of the call.
- When filling in "what would Python display", mixing up the two kinds of display: `print` prints strings without quotes, while the interactive interpreter displays returned strings with quotes.

## Self-Check List

When you can explain every item below clearly to yourself, you are ready for the Quest:

- [ ] Can evaluate any nested call expression and state the order of evaluation.
- [ ] Can draw environment diagrams with `lambda` and nested `def`.
- [ ] Can write higher-order functions that take functions as arguments and return functions (like `make_repeater` in Lab 2).
- [ ] Can use conditional expressions and short-circuit evaluation to simplify branching.

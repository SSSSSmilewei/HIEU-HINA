# Project 1: snek

> This page was written by the Haina Association based on official course materials (CS61C Fall 2026, cs61c.org/fa26/projects/proj1/): the project explanation is translated from the official project page, and the grading criteria are marked truthfully according to the on-site assignment package; see the link below this entry for the official original text. For internal non-commercial study and exchange use at this school only.

Implement the **Snake game snek** in C: read in a board file, move the snake each turn, handle hitting the wall/eating food/self-collision, and output the new board. This is the first big project in this course, practicing pointers, structs, strings, and dynamic memory management.

## Do it on the site (recommended)

**This entry has an assignment workbench attached**: the project is split into 7 OJ problems; the starter code is the official skeleton (`src/snake_utils.c`, etc.), and submissions are graded by the judging service using the **official tests**:

1. `create-default-game` (Task 1: initialize the default state) — graded by official unit test `unit_tests.c`;
2. `free-game` (Task 2: free the entire game; the official version also checks for memory leaks);
3. `print-board` (Task 3: print the board);
4. `update-game` (Task 4: update one turn);
5. `load-board` (Task 5: read the board from text);
6. `initialize-snakes` (Task 6: place the snake);
7. `main-snake` (Task 7: complete game, official 21 pairs of input/reference output integration tests).

Do them in task order: each later problem uses the functions from the earlier ones. AC code will automatically go into your repository.

## How official grading works

Official grading is on Gradescope: run `make` locally / unit tests + hidden tests + code style. The site has imported the official unit tests and integration tests as-is (the leak check for `free-game` is judged using the official `-m` pattern), and the in-site AI teaching assistant provides suggestions for style points (comments, naming).

## Timeline (Official)

Released 9/9, due 9/20, about 12 class hours. The test examples, common errors page, and official instructions for hidden tests are all on the project page.
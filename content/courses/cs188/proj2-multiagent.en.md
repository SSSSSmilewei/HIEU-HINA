# Project 2: Multi-Agent Search

> This page is adapted by the HINA Association from the official UC Berkeley CS188 project specification for non-commercial study; please treat the official project page as authoritative.

Project 2 puts ghosts into Pacman's world and is all about multi-agent search: in `multiAgents.py` you write a reflex agent that weighs both food and ghosts, implement minimax (q2), alpha-beta pruning (q3), and expectimax (q4) for any number of ghosts, and finally design an evaluation function (q5) that actually wins games under depth-2 search.

To start on this site: open the companion assignment workbench "Project 2: Multi-Agent Search", where the questions follow the official numbering q1–q5 and all code lives in `multiAgents.py`. Hit "Submit" to judge — judging is exactly the official `autograder.py -q <question> --no-graphics`, the official per-test output (including FAIL details) is returned to you, and full official credit counts as passed. Once a submission is accepted (AC), your code is automatically saved into the `multiagent/` directory of your own repository. q1 and q5 play 10 real Pacman games each (with the official fixed random seed), so they judge more slowly than the rest; the grader also checks `generateSuccessor` call counts strictly — one call too many or too few fails the question.

To run the official code locally for comparison: the official project page and the starter zip are linked on the right. After unzipping, `python pacman.py -p MinimaxAgent -l minimaxClassic -a depth=4` gives a graphical view of the game, and `python autograder.py -q q2` matches the on-site judging exactly.

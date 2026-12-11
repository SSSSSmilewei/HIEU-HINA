# Project 1: Search

> This page is adapted by the HINA Association from the official UC Berkeley CS188 project specification for non-commercial study; please treat the official project page as authoritative.

Project 1 teaches Pacman to find his way: you implement four generic search algorithms in `search.py` — depth-first, breadth-first, uniform-cost search, and A* — then design two new search problems of your own in `searchAgents.py` (visit all four corners, eat every dot) together with their heuristics. It is the most classic project of the course and a full landing of Chapter 1 on search.

To start on this site: open the companion assignment workbench "Project 1: Search", where the questions follow the official numbering q1–q8. Each question only touches `search.py` and `searchAgents.py`; hit "Submit" to judge — judging is exactly the official `autograder.py -q <question> --no-graphics`, the official per-test output (including FAIL details) is returned to you, and full official credit counts as passed. Once a submission is accepted (AC), your edited code is automatically saved into the `search/` directory of your own repository, one question at a time. Mind the official grading dependencies: q5 depends on q2, and q6 and q7 depend on q4 — later questions cannot pass until their prerequisites do, so work through the questions in order.

To run the official code locally for comparison: the official project page and the starter zip are linked on the right. After unzipping, `python pacman.py -l mediumMaze -p SearchAgent` opens the graphical display to watch Pacman execute your search, and `python autograder.py -q q1` matches the on-site judging exactly.

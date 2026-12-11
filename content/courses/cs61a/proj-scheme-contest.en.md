# The Scheme Recursion Art Contest (Optional)

> This page is written by the HINAA (海纳协会) to explain how to take part in this optional project. See the links at the bottom of the page for the official original.

## What the Contest Is

A **completely optional** mini contest that the official course runs alongside the Scheme project's interpreter: draw a picture with a Scheme program (animations are also accepted this semester), and the whole class votes for the winners at the end of the semester. The official slogan: "The output is art. But what about its source code? It's just as abstract."—the picture produced is art, and the source code that generates it is just as abstract. Past entries can be found through the Scheme Gallery link at the bottom of the page: fractals, ocean waves, pixel art, and pure-ASCII creations.

## Steps to Enter (Locally)

Drawing uses the official `abstract-turtle` drawing library (a Scheme version of turtle graphics):

1. Download [scheme_contest.zip](https://raw.githubusercontent.com/lr2933/cs61a-spring-2026/HEAD/proj/scheme_contest/scheme_contest.zip) and unzip it. It relies on the `scheme` interpreter you finished in Project 4.
2. Install the drawing library (either one):
   - Download [abstract_turtle.zip](https://raw.githubusercontent.com/lr2933/cs61a-spring-2026/HEAD/assets/interpreter/abstract_turtle.zip) and unzip it into the `scheme_contest` directory (it should contain `canvas.py` and `color_names.py`);
   - Or simply `pip3 install abstract-turtle`.
3. Write your entry in `contest.scm`, then render it:
   `python3 scheme contest.scm --pillow-turtle --turtle-save-path output`
   (If that reports an error, switch to `python3 scheme contest.scm --turtle-save-path output`, which renders with tkinter instead; the result is the same.)
4. This produces `output.png`. To submit an animation, submit a PNG/GIF; the `draw` procedure in `contest.scm` should exit with one click after the artwork is finished.

If you would like to enter the voting, upload your image to postimages.org and submit it following the official instructions (the official course distributes entries anonymously to the whole class for voting, so your entry must **not** contain any personal information); self-learners may instead simply keep it in their own repository and share it within the association.

## What Kind of Program to Write

- It is exactly the turtle graphics of textbook Section 3.2.5: procedures like `forward`, `begin_fill`, and `penup`, plus your own recursion.
- Start from the smallest working pattern: first draw a triangle, then make each side sprout smaller copies of itself; turn it into three copies, add rotation and coloring, and a fractal emerges.
- This is a free-form showcase of everything the semester has taught: recursion structures (Lectures 9–10), `define` and `lambda` (Lecture 26), and your own interpreter (Project 4) working together.

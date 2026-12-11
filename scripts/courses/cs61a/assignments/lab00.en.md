# Lab 0: Getting Started

> This page is written by the HINAA (海纳协会) to explain how to complete this lab on our site. See the links at the bottom of the page for the official original. This translation is unofficial, provided for non-commercial study use within our school only, and all rights belong to the original authors.

## What to Do This Time

The official Lab 0 is "environment setup + warm-up": install Python and an editor, get to know the course's grading program `ok`, and do a few warm-up problems. The problems of this lab have been adapted into the 2 practice problems at the bottom of the page, which can be answered directly in the browser:

1. Building 2026 out of expressions
2. Getting to know ok: what `-q` and `-u` are

## Studying on This Site Requires No Setup

The whole course can be completed in the browser: notes, practice problems, and the grading of labs and homework all happen on our site. Setting up an environment is **optional** (see below); read on only if you want to write code locally.

## Setting Up Locally (Optional)

1. Install Python 3 (version 3.10 or newer). On Windows and macOS, download the installer from [python.org](https://www.python.org/downloads/); on Ubuntu/Debian, use `sudo apt install python3`.
2. Install an editor; we recommend [Visual Studio Code](https://code.visualstudio.com/) with the Python extension.
3. Download [lab00.zip](https://raw.githubusercontent.com/lr2933/cs61a-spring-2026/HEAD/lab/lab00/lab00.zip), unzip it, open a terminal in that folder, and first run `python3 ok --local` to confirm that everything works.

## What ok Is

`ok` is Berkeley's autograding program: `python3 ok -q problem_name` runs the tests for one problem; `-u` (unlock) first has you answer "What would the interpreter display" questions line by line, and only correct answers unlock that problem's tests; `--score` summarizes your score. Self-learners have no Berkeley account, so they must add `--local` after the command, and no submission is needed. You will not use `ok` when doing labs on our site, but knowing how it works helps when reading the official materials.

## Reference Solutions

The official reference solutions are linked at the bottom of the page. Please look at them only after finishing, or after thinking the problems through seriously.

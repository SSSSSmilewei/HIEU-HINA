# Lecture 36: Programming for Fun (Optional)

> This page was compiled by 海纳协会 (HINAA). The official lecture (Programming for Fun, optional) is not covered on exams; the official course only provides the recording on bcourses for enrolled students, with no public videos or slides, so the content is whatever that semester's class happens to cover. Spring 2024 had a similar optional lecture, "Sound" (synthesizing sound with Python; Bilibili episode 6); if you want a video of "what can be built with the toys from this course", watch that one.

This lecture shows how to use everything learned over the semester to write interesting programs. If you have capacity to spare, pick one of the directions below and build something:

- **Scheme recursive art**: draw fractal patterns with Scheme's turtle graphics (textbook Section 3.2.5), enter the official Scheme recursive art contest (see the "Scheme Recursive Art Contest" entry in the course), and take a look at the works of past semesters (the Scheme Gallery). The recipe for drawing fractals: a procedure draws the basic shape at recursion depth 1, and otherwise decomposes itself into several smaller, rotated copies of itself.
- **Game strategies**: write a stronger strategy for Project 1's Hog, write a script that plays a few hundred games against your final strategy, and compare win rates. To go further, write a script that tunes the parameters automatically.
- **Data analysis**: use SQL or Python to analyze a public dataset that interests you (open government data, sports data, movie ratings). What you learned in week 14 about creating tables, joins, and aggregation is exactly enough; on the Python side, the standard library `csv` is enough to get started, with no rush to learn third-party libraries.
- **Your own small tools**: write a Python program that solves a small everyday problem of your own, such as organizing the downloads folder, tallying bookkeeping data, or deduplicating a club roster. Write the specification first (Lecture 6), then the implementation.

Once you finish, you can share your work with the association.

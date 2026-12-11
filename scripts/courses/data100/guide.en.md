# Study Guide: How to Work Through This Course

> This page was written by the HINA Association. The technical content comes from the official UC Berkeley Data 100 course notes (ds100.org/course-notes; © UC Berkeley Data 100 course staff, CC BY-NC-ND 4.0) and the official textbook *Learning Data Science* (learningds.org; Sam Lau, Joseph Gonzalez, Deb Nolan): the in-site lecture pages are bilingual renderings of the official notes (English original + machine-assisted Chinese translation), and the exercises and the final exam are adapted from official materials. This guide itself is not an official document.

## What This Course Is About

Data 100 (Principles and Techniques of Data Science) is UC Berkeley's intermediate course on the data science main line. The prerequisites are Data 8 (or an equivalent intro data science course), CS 61A (Python programming), and a linear algebra course. The course follows the data science lifecycle through six interlocking units:

1. **The data science lifecycle**: starting from a question, scoping it, and looping through "ask → collect and clean → explore → model and predict → report and decide";
2. **Pandas and data wrangling**: subsetting DataFrames, groupby aggregation, joins and pivot tables, plus data cleaning, missing values, faithfulness checks, and regular expressions for text;
3. **Visualization and sampling**: encoding channels and scale principles, smoothing and transformations, and the sources of sampling bias (sampling frames, nonresponse, convenience samples);
4. **Modeling and regression**: loss functions (MSE/MAE), least squares for simple and multiple linear regression, gradient descent, feature engineering and a case study, then cross-validation, ridge and Lasso regularization;
5. **Inference and SQL**: random variables, the bias and variance of estimators, bootstrap confidence intervals; SQL subsetting, aggregation, joins, and subqueries;
6. **Classification and unsupervised learning**: logistic regression and cross-entropy, precision/recall and decision rules, principal component analysis (PCA) and K-means clustering, plus optional decision trees and large language models.

## Materials and Languages

- **Lecture pages**: each entry is the bilingual version of the official course notes, English original on top and Chinese translation below (switchable among Chinese / English / side-by-side). The Chinese is machine-translated in bulk and spot-checked; it is unofficial—where they disagree, the English original is authoritative.
- **Videos**: each entry has two sources—the Spring 2024 Bilibili set (27 lectures, Chinese/English subtitles) and the official Spring 2025 YouTube recordings. The two semesters mostly match; the 2024 edition has no PCA lectures (it has a decision-tree lecture instead), so Lectures 24 and 25 have only the official recordings, and decision trees are included as an optional entry.
- **Textbook**: the official textbook *Learning Data Science* (learningds.org) is fully open; every entry links the matching chapters. When a lecture page is unclear, read the corresponding textbook chapter—it beats any third-party notes.
- **Practice**: adapted from the official notes and textbook exercises—two quick questions after each lecture, just to check understanding.

## How to Study, in What Order

Go in module order. Unit 1 establishes the lifecycle frame; Units 2 and 3 are "hand skills" (Pandas, cleaning, regex, visualization)—type along in the workspace as you read; Unit 4 is the heart of the course (loss → least squares → gradient descent → features → regularization)—don't skip a step; Unit 5 connects statistical inference to regression, with SQL as a parallel tool line; Unit 6 extends regression to classification and closes with PCA and clustering. The course is about 80 hours.

## In-Site Homework and Judging

Five assignments are done entirely in the workspace—write code, submit, see verdicts, no environment setup needed:

- **Homework 1 (cleaning and regex)**: adapted from the official text-wrangling assignments—string canonicalization, regex group extraction, row-by-row cleaning, pure Python standard library;
- **Homework 2 (SQL analysis)**: adapted from the official SQL assignments—subsetting, aggregation, joins, subqueries, run against a real SQLite database;
- **Homework 3 (least squares and gradient descent)**: closed-form normal equations, numerical stability, gradient descent and ridge regression, hand-written in pure Python;
- **Homework 4 (logistic regression and evaluation)**: cross-entropy loss, gradient-descent training, precision/recall, ROC and AUC computation;
- **Homework 5 (PCA and clustering)**: centering, covariance matrix, power iteration for principal components, K-means.

**The judging sandbox has only the Python standard library (including `sqlite3`)—no numpy / pandas / sklearn** (verified by probe). That pushes you to implement the math from lecture by hand—matrix products, closed forms, gradient loops, no library calls. The official Jupyter assignments (the parts that need pandas) are on the [official course site](https://ds100.org/sp25/) and need the Datahub environment; do them on your own if you want.

## Final Exam

The final timed exam at the end is adapted from official review materials and past exercises, covering all six units. While the exam is open the page holds no answers and the workspace AI assistant is disabled; after submission you can read the explanation for each question, retake the exam, and keep your best score.

## When External Links Don't Open

- If learningds.org is unreachable: the textbook source is on GitHub (github.com/DS-100/textbook)—clone it and read offline;
- If the course-notes site is unreachable: its source is github.com/DS-100/course-notes (main branch); the in-site pages are assembled from exactly that;
- If Bilibili is unreachable, switch to the official YouTube source on each entry (and vice versa); Lectures 24 and 25 (PCA) have no 2024-spring counterpart and can only use the official recordings;
- The official Spring 2025 site (ds100.org/sp25) only hosts slides and assignment portals—nothing in-site depends on it.

# Project 5: Machine Learning (Optional, Done Locally)

> This page is rewritten by the HINA Association from the official project description and is not a translation of the original; when working on the project, please treat the official original as authoritative (the official project page is linked on the entry).

## What This Project Is

The official capstone project, on neural networks: implement and train a ladder of increasingly ambitious models with PyTorch — starting from linear regression, then non-linear regression, MNIST digit classification, language identification (deciding which language a piece of text is in), a convolutional neural network, and finally an attention mechanism, plus a character-GPT that is pure fun (generating text one character at a time), so you experience autoregressive "predict the next unit" generation first-hand.

## Why It Is Not Auto-Graded Here

The project depends on the PyTorch framework and sizable external datasets (such as MNIST), which the site's judging sandbox does not provide; its focus is also on training, tuning, and watching convergence and overfitting — even the official grading only spot-checks final accuracy. Although required in the official UC Berkeley offering, it is marked optional on this site due to the lack of PyTorch in the sandbox and is intended to be completed locally.

## How to Do It Locally

Download the starter code archive (machinelearning.zip) from the official project page and install PyTorch as the page instructs — if numpy throws errors, the official advice is to downgrade to a version below 2.0.0. Test each question with `python autograder.py` as you go. We recommend finishing lectures 20–23 (machine learning and deep learning) before starting; it goes much more smoothly then.

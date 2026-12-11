> This is the on-site study guide for Andrew Ng's Machine Learning Specialization (DeepLearning.AI & Stanford Online), written by the HINA Association. Course and videos © DeepLearning.AI & Stanford Online (Coursera); these English notes are an unofficial synthesis of the official 2022 curriculum, for internal, non-commercial study use by this association only, and must not be redistributed. On any discrepancy, the official course prevails.

## What this course is

This is the 2022 remake of Andrew Ng's famous introduction to machine learning: a three-course specialization produced by DeepLearning.AI and Stanford Online on Coursera (financial aid makes the certificate track free). The old MATLAB/Octave course became a Python-and-NumPy curriculum reorganized into three courses: Supervised Machine Learning (regression and classification), Advanced Learning Algorithms (neural networks and decision trees), and Unsupervised Learning/Recommenders/Reinforcement Learning. Andrew Ng is famous for making machine learning feel as plain as 1+1=2, with examples drawn from daily life (predicting house prices, spam filtering, coffee-bean roasting, movie recommendations, a Mars rover); this is widely regarded as the friendliest possible first ML course.

- **Version**: the 2022 specialization (Coursera machine-learning-introduction), three courses spanning 10 official weeks (3 + 4 + 3 weeks); a Bilibili mirror (BV19B4y1W76i, 142 parts) maps part-for-part onto the official segments, and every course item here already links the right parts.
- **Prerequisites**: basic Python and high-school math (reading graphs, understanding derivatives) — no machine-learning background needed; students who want the full mathematical treatment can continue to CS229 afterwards.

## Study order

Follow the three courses in order; items within each course follow the official weeks:

1. **Course 1 (items 1–3)**: the machine-learning landscape → linear regression and gradient descent (with feature scaling and polynomial regression) → logistic regression and regularization. On-site Assignments 1–2.
2. **Course 2 (items 4–7)**: neural networks and forward propagation → training details (activations, softmax, Adam) → model evaluation and bias/variance → decision trees and forests. On-site Assignments 3–4.
3. **Course 3 (items 8–11)**: K-Means clustering → Gaussian anomaly detection → collaborative-filtering recommenders → reinforcement learning (optional). On-site Assignment 5.

For each lecture item: watch the videos (or read the notes) → read the on-site notes (formulas, code, pitfalls) → answer the comprehension questions → move on to the assignment pack.

## Assignments and judging

This site ships **5 OJ assignment packs with 15 problems** covering the core of the official programming exercises: linear-regression gradient descent, polynomial features, logistic regression with regularization, forward/backward propagation, softmax cross-entropy, information gain and decision trees, bagged forests, K-Means, Gaussian anomaly detection, and collaborative filtering.

- **The judging environment is pure Python 3.11** (the sandbox has no NumPy). What the official labs do in one NumPy line, the on-site problems ask you to do again with **plain lists and loops** — small scale, but every step computed explicitly; when you return to the official labs and vectorize, you will know exactly what each vectorized line stands for.
- Floats are judged with a $10^{-4}$ or $10^{-6}$ tolerance (output precision stated per problem); each problem has 2 public and 2 hidden cases.
- **Passing (AC) code is committed to your course repository automatically**; when stuck, use the three-level hints, the workspace AI assistant, or pin a question.
- The full official labs (including the TensorFlow interactive parts) are free on the Coursera course pages — work through them alongside.

## Final exam

After the three courses, take the timed exam on the "Final Assessment" item: core points spanning regression, classification, neural networks, decision trees, the unsupervised toolkit, and evaluation, open-book but no AI, 70% pass line, best attempt counts. Review the formula sheets and comprehension checks on the lecture pages first.

## Videos and external links

- **Recommended source in China**: the Bilibili collection [BV19B4y1W76i](https://www.bilibili.com/video/BV19B4y1W76i) (142 parts, English audio with Chinese subtitles, mirrored by kaieye with a companion [notes repository](https://github.com/kaieye/2022-Machine-Learning-Specialization)); course items here link the right parts by week. If it is unavailable, audit the matching week free on the official Coursera page.
- **Official source**: the three Coursera course pages (see the course links), free to watch after registration; apply for Financial Aid on the course page to unlock the official labs and graded quizzes without a subscription.
- **Slides**: official decks are downloadable from the [DeepLearning.AI course page](https://www.deeplearning.ai/courses/machine-learning-specialization/).

## Three language modes

Every page is bilingual: pick "Chinese / English / side-by-side" in settings. In side-by-side mode each paragraph shows English above Chinese; code, math, and filenames are not translated. The English side is an English edition written from the official curriculum outline.

## Copyright and disclaimer

Course and videos © DeepLearning.AI & Stanford Online; introductory text © csdiy.wiki (MIT License). The on-site notes and problem statements adapt the official programming exercises (pure Python, scaled-down data) and are **unofficial**, for internal, non-commercial study use by this association only, not for redistribution; official lab answers are not published in this public repository. Content will be taken down immediately upon a rights-holder's request.

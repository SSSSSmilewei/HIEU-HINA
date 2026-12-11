# Discussion 9: Value of Information

> This page is written by the HINA Association, adapted from the official Discussion 9 worksheet: core problems with key points from the official solutions attached. For the original worksheet and the full solutions, see the PDF links on this item; for non-commercial study within our school only, all rights belong to the original course staff.

## What to do

This discussion is about rational decisions and the value of information, matching Lecture 19. The first four problems follow one storyline — whether to pay $50 for a test before buying a used car — and chain together expected utility, Bayesian posteriors, MEU, and the value of perfect information (VPI); the last problem practices entropy and information gain for decision trees on an athlete dataset. Write out each step by hand and get the numbers before unfolding the solution key points.

## Core exercises

### Exercise 1: Should the buyer take the car, with no test?

A used-car buyer is deciding whether to buy car c. The car is in good shape (Q=+q) with probability 0.7 and in bad shape (Q=¬q) with probability 0.3. The car costs $1,500; it is worth $2,000 in good shape, and in bad shape it needs $700 of repairs. Utilities are net gains:

| Decision | Q=+q | Q=¬q |
| --- | --- | --- |
| Buy | +500 | −200 |
| Don't buy | 0 | 0 |

With no test at all, what is the expected utility of buying? What are the optimal decision and its maximum expected utility (MEU)?

<details>
<summary>Key points from the official solutions</summary>

- EU(buy) = 0.7×500 + 0.3×(−200) = 350 − 60 = 290; EU(don't buy) = 0.
- MEU = max(290, 0) = 290, so the optimal decision is to buy.

</details>

### Exercise 2: How does the test outcome change our belief about the car?

The test costs $50 and has only two outcomes, pass (T=pass) or fail (T=fail), described by P(T=pass|Q=+q) = 0.9 and P(T=pass|Q=¬q) = 0.2. Compute P(T=pass), P(T=fail), and the posterior probability P(Q=+q|T) of good shape given each outcome.

<details>
<summary>Key points from the official solutions</summary>

- Law of total probability: P(T=pass) = 0.9×0.7 + 0.2×0.3 = 0.69, and P(T=fail) = 0.31.
- Bayes' rule: P(Q=+q|T=pass) = 0.63/0.69 = 21/23 ≈ 0.913; P(Q=+q|T=fail) = 0.07/0.31 = 7/31 ≈ 0.226.

</details>

### Exercise 3: What to decide after seeing the test result?

For each of the two outcomes T=pass and T=fail, compute the expected utility of buying and of not buying, give the optimal decision in each case, and give MEU(T=pass) and MEU(T=fail).

<details>
<summary>Key points from the official solutions</summary>

- EU(buy|T=pass) = 21/23×500 + 2/23×(−200) = 10100/23 ≈ 439 > EU(don't buy) = 0, so buy, and MEU(T=pass) ≈ 439.
- EU(buy|T=fail) = 7/31×500 + 24/31×(−200) = −1300/31 ≈ −42 < 0, so don't buy, and MEU(T=fail) = 0.
- The official solutions plug in the rounded posteriors 0.91/0.09 and 0.22/0.78, getting about 437 and −46; the conclusions are the same.

</details>

### Exercise 4: Is the test worth $50?

Compute the value of perfect information VPI(T) of the test result, and decide whether paying $50 for the test is worth it.

<details>
<summary>Key points from the official solutions</summary>

- VPI(T) = P(T=pass)×MEU(T=pass) + P(T=fail)×MEU(T=fail) − MEU(no test) = 0.69×(10100/23) + 0.31×0 − 290 = 303 − 290 = 13 dollars.
- The official solutions carry the rounded intermediate value 437 and get about 11.5 dollars; either way the VPI is far below the $50 fee, so the buyer should not pay for the test.

</details>

### Exercise 5: Entropy and information gain for decision trees

The 8 training examples below come from a basketball hall-of-fame pamphlet and a football team roster; we want a decision tree that predicts which sport an athlete plays (Sport: basketball or football). The available variables are Position, Name, and Age (continuous):

| Sport | Position | Name | Age |
| --- | --- | --- | --- |
| Basketball | Guard | Michael Jordan | 49 |
| Basketball | Guard | Vince Carter | 35 |
| Basketball | Guard | Muggsy Bogues | 47 |
| Basketball | Center | Tim Duncan | 35 |
| Football | Center | Vince Carter | 29 |
| Football | Kicker | Tim Duncan | 33 |
| Football | Kicker | Sebastian Janikowski | 33 |
| Football | Guard | Langston Walker | 33 |

(1) What is the entropy of the Sport distribution and of the Position distribution in the training data? (2) What is the information gain of the split Age > 34? (3) What is wrong with using Name as the splitting variable?

<details>
<summary>Key points from the official solutions</summary>

- H(Sport): 4 basketball and 4 football players, so H = 1 bit. H(Position): 4 guards, 2 kickers, 2 centers, so H = 1/2×1 + 1/4×2 + 1/4×2 = 1.5 bits.
- Age > 34: all four basketball players are older than 34 and all four football players are 34 or younger, so both branches are pure, the entropy after the split is 0, and the information gain is 1 − 0 = 1 — a perfect classification in one step. For reference: splitting on Position gives a gain of about 0.34, on College about 0.66, and on Name 0.5 — none as good as Age.
- In the training set almost every name appears exactly once (each shared name is half basketball, half football), so splitting on Name is like giving each example a unique ID: the tree memorizes the training data and will overfit; prefer features that also recur at test time.

</details>

## How to use it

Exercises 1–4 form one decision chain where each step's numbers feed the next, so do them in order and write the joint probabilities, posteriors, and MEUs as formulas before plugging in numbers; Exercise 5 pairs well with the decision-tree notes. Two purely graphical problems from the official worksheet — sketching the entropy curve versus probability and drawing several decision trees — are not included on this page; see the official PDF for those, and for the full table (college, height, weight columns) behind Exercise 5.

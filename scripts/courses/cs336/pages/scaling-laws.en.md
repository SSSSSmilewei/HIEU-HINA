> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 9 (Scaling laws, taught by Tatsu Hashimoto). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 9: Scaling Laws

"How big a model on how much data" is the most expensive decision in training a large language model: it starts in the millions of dollars, and there is no second try. Scaling laws turn that decision into an extrapolable empirical formula — loss falls as a power law in parameters, data, and compute — so that cheap runs on small models can price out the big one before you commit. This lecture follows two landmark papers, Kaplan et al. 2020 and Hoffmann et al. 2022 (Chinchilla), through the same phenomena to two different conclusions, and asks why Chinchilla is the one closer to today's practice.

### The power-law loss

Plot a few dozen training runs of different sizes on log-log axes and the test loss falls in nearly straight lines. Both generations of work fit it as "one irreducible term plus two power-law terms":

$$
L(N, D) = E + \frac{A}{N^{\alpha}} + \frac{B}{D^{\beta}}
$$

$N$ is the parameter count and $D$ the training-token count; $E$ is the entropy of the data distribution itself, below which no model can go; the other two terms price the "model too small" and "data too small" bottlenecks separately. Once the coefficients and exponents are fitted, combining them with the compute rule of thumb $C \approx 6ND$ answers the planning question: given $C$ FLOPs, which $N$ and $D$ minimize the final training loss?

### Kaplan 2020: model first

Kaplan et al. 2020 answered: **model first**. Grow the budget 100-fold and parameters should grow about 28.8-fold while data grows only about 3.5-fold — nearly all new compute goes into model size. That conclusion shaped the training plans of the GPT-3 era:

$$
N_{\mathrm{opt}} \propto C^{0.73}, \qquad D_{\mathrm{opt}} \propto C^{0.27}
$$

But it had a flaw at its heart: the learning-rate schedule for every run was tuned for the one final, largest training, so the smaller models were never trained to their own optimum. Fitting undertrained small models as if they were converged ones overstates what extra parameters can buy — and hence how fast the model should grow.

### Chinchilla 2022: parameters and data in lockstep

Hoffmann et al. 2022 re-tuned the learning rate for every scale, cross-checked with three independent methods (fixing model size and sweeping data, iso-FLOP curves, and a parametric fit of the loss surface), and the answer changed to:

$$
N_{\mathrm{opt}} \propto C^{0.5}, \qquad D_{\mathrm{opt}} \propto C^{0.5}, \qquad D_{\mathrm{opt}} \approx 20\,N_{\mathrm{opt}}
$$

Parameters and data now grow together, with an optimal ratio of about 20 tokens per parameter that barely moves with the budget. Combining $C = 6ND$ with $D = 20N$ yields a closed form; run it:

```python
# Chinchilla-optimal (N, D) for budget C with ratio r = 20 tokens/parameter
import math
for C in (6e20, 24e20):                # the second budget is 4x the first
    N = math.sqrt(C / (6 * 20))        # C = 6ND with D = 20N  ->  N = sqrt(C/120)
    D = 20 * N
    print(f"C = {C:.0e}: N = {N/1e9:.3f}B params, D = {D/1e9:.1f}B tokens, 6ND = {6*N*D:.0e}")
```

Running it: at $C = 6\times 10^{20}$ the optimum is $N \approx 2.24\times 10^{9}$ (about 2.24B parameters) and $D \approx 4.47\times 10^{10}$ (about 44.7B tokens), with $6ND$ reproducing $C$ exactly; quadrupling the budget doubles both — the answer to comprehension question sl1-q1 is sitting in that output. Under Kaplan's calibration, the same budget would go to a several-times-larger model trained on several-times-less data. The disagreement between the two papers is packed into the difference between the exponents 0.73 and 0.5.

### Compute-optimal is not inference-optimal

"Compute-optimal" optimizes exactly one thing: the lowest training loss at fixed $C$. It says nothing about inference: a 70B trained at the Chinchilla ratio pays the cost of moving 70B parameters on every token it ever generates. Production teams more often deliberately **overtrain**: a much smaller model fed far more than 20 tokens per parameter gives up a little training loss but serves each token several times cheaper. The Llama family is the standard case: Llama-3 8B trained on roughly 15T tokens — about 1875 tokens per parameter, over 90 times the Chinchilla ratio — where the same compute spent Chinchilla-optimally would have trained a model of about 77B parameters. Choosing the 8B saves money on every request for the rest of the model's life. In one sentence: compute-optimal is optimal for training once; inference-optimal is optimal for serving until retirement; the balance point is set by how many times the model will answer.

One-line preview: the optimal hyperparameters themselves shift with model width — how to transplant hyperparameters swept on a small model onto a large one is the subject of the next lecture, μP.

### Common pitfalls

- **Fitting noise from small runs**: loss curves wobble; a few under-tuned runs can bend the fitted exponents badly. Spread fit points across orders of magnitude, tune each configuration to its own optimum, and prefer fewer good points over many bad ones.
- **Treating 20 tokens/parameter as a constant of nature**: it is the optimal ratio only under "fixed budget, lowest training loss"; change the objective to inference cost or downstream tasks and the ratio moves — overtrained models sit far past it.
- **Forgetting the irreducible term $E$**: loss can never drop below the entropy of the data; extrapolating with the two-term form $L = A/N^{\alpha} + B/D^{\beta}$ systematically understates the loss floor and wrecks the whole budget plan.
- **Inconsistent parameter definitions**: Kaplan counts non-embedding parameters, Chinchilla counts all parameters; putting the two formulas on one table without reconciling the definition of $N$ invites bogus comparisons.
- **Reading downstream ability off training loss**: scaling laws speak only of cross-entropy. Two allocations within a few tenths of a nat in training loss can separate — or swap order — on real benchmarks; production decisions need real evaluations.

### Practice and self-check

Finish [Assignment 3, Task 1 "Chinchilla-Optimal Allocation and Training Time"](/workspace/cs336/a3-scaling) in the workspace: code up $N=\sqrt{C/(6r)}$ and the wall-clock time and pass all four (including hidden) cases; Task 3 turns this page's log transform and least squares into code as well. The comprehension questions on the item page ([Scaling Laws: Kaplan, Chinchilla, and the Compute-Optimal Recipe](/courses/cs336/learn/scaling-laws)) check whether you really read this page: how much $N$ and $D$ grow when the budget quadruples, where Kaplan and Chinchilla disagree, and the deployment weakness of a compute-optimal model.

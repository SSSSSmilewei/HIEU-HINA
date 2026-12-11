> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 11 (Scaling laws, taught by Tatsu Hashimoto). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 11: Scaling Laws II — μP Hyperparameter Transfer and Learning-Rate Schedules

Lecture 9 turned "how much model for how much data" into an extrapolable power law; this lecture tackles the other half of the problem: how the training recipe itself changes with scale. The uncomfortable reality is that a learning rate tuned on a small model is probably far from optimal when copied to a large one — and one learning-rate sweep on the large model costs enough compute to sweep the small model dozens of times over. Both threads of this lecture are therefore about transfer: μP (maximal update parametrization) makes hyperparameters transferable from small models to large ones, and the WSD schedule makes training pausable and resumable without hard-coding the total budget up front.

### Why hyperparameters drift with width: μP

Under the standard parametrization (SP), the optimal learning rate drifts systematically with model width: in the opening experiment of Tensor Programs V, a single family of MLPs swept from width 256 to 8192 shows a different best learning rate for every width. The intuition hides in the "coherence" of wide matrices: when a hidden-weight update acts in the forward pass, the $n$ input dimensions contribute with the same sign and add coherently, an $O(n)$ amplification rather than the $O(\sqrt{n})$ cancellation of random signs; keeping the per-step feature update the same size at every width then forces the learning rate to shrink as $1/n$. So the optimal learning rate found on a small model is necessarily too large or too small for a wide one.

μP writes the required scaling directly into the parametrization. Fix a cheap base width $d_{\text{base}}$, and let the target width $d$ be a multiple

$$
m = \frac{d}{d_{\text{base}}}, \qquad \eta_{\text{hidden}} = \frac{\eta_{\text{base}}}{m}, \qquad \eta_{\text{output}} = \eta_{\text{base}}, \qquad \text{logits} \mapsto \frac{\text{logits}}{m}
$$

For Adam, the full recipe reads: hidden weights keep initialization variance $1/\text{fan\_in}$ (PyTorch's default already does this), but their learning rate is divided by $m$; the output layer (readout) keeps its learning rate, while its forward logits are multiplied by $1/m$ to cancel the growth with width; the embedding and biases have fan-ins that do not grow with width and stay unchanged; attention logits scale by $1/d_{\text{head}}$ instead of $1/\sqrt{d_{\text{head}}}$. The combined effect is what Tensor Programs V verified repeatedly: **the optimal hyperparameters tuned at the base width remain approximately optimal at large widths under μP** — the best learning rate of a width-128 network is still best at width 8192, which fails under SP.

```python
# muP: tune once at base width, then rescale learning rates by width ratio
base_width, base_lr = 256, 1e-3          # tuned once on a cheap proxy model
for width in (256, 1024, 4096):
    m = width / base_width               # width multiplier
    hidden_lr = base_lr / m              # hidden weights: Adam lr scales as 1/m
    print(f"width={width:5d}  m={m:5.0f}  hidden Adam lr={hidden_lr:.2e}")
# width=  256  m=    1  hidden Adam lr=1.00e-03
# width= 1024  m=    4  hidden Adam lr=2.50e-04
# width= 4096  m=   16  hidden Adam lr=6.25e-05
```

In practice this is packaged in Microsoft's `mup` library: swap the output layer for `MuReadout`, record the base shapes with `set_base_shapes`, and replace the optimizer with `mup.optim.MuAdam`, which rescales every parameter tensor by `globalLR / width_mult()`, where `width_mult()` is `fan_in / base_fan_in`. The small model becomes a wind tunnel for the large one: sweep the learning rate and scalar multipliers in the tunnel, and the wide model takes off. The official repo's coord check verifies, after a few training steps, that activations and updates keep a stable scale across widths — the standard tool for catching a misconfigured μP.

### Learning-rate schedules: what is wrong with cosine, and WSD

GPT-3, Chinchilla, and LLaMA share the canonical recipe: a linear warmup (about 1–3% of steps), then cosine decay all the way down to roughly 10% of the peak:

$$
\eta(t) = \eta_{\min} + \frac{1}{2}\left(\eta_{\max} - \eta_{\min}\right)\left(1 + \cos\left(\pi \frac{t}{T}\right)\right)
$$

The problem is $T$ — the total step count is baked into the schedule. If training halts at half the plan (compute reclaimed, bad data discovered, budget cut), the learning rate has only decayed halfway and the loss sits far from convergence; more insidiously, even without interruption, mid-run comparisons like "check model quality at 50% of the tokens" are polluted by the still-high learning rate. Extending a cosine run means either restarting the schedule from scratch or grafting on a new one — neither is clean.

WSD (warmup-stable-decay) decouples "when to finish" from the schedule: a short warmup climbs to the peak $\eta_{\max}$, then a **stable phase** holds it constant for as long as you like; when it is time to ship, a short **decay phase** (MiniCPM's experiments: 10% of the steps is enough) brings the learning rate down to $\eta_{\min}$ and the loss drops quickly onto the converged envelope. Any checkpoint taken in the stable phase is "one decay short of final": resume training from it, or run the decay tail to finalize it. MiniCPM designed WSD precisely for un-predefined token budgets, reusable intermediate checkpoints, and continuous training with domain adaptation.

```python
# Cosine vs WSD schedule values (eta_max=3e-4, eta_min=3e-5, 3% warmup, 10% decay)
import math

def cosine(f, eta_max=3e-4, eta_min=3e-5):
    return eta_min + 0.5 * (eta_max - eta_min) * (1 + math.cos(math.pi * f))

def wsd(f, warm=0.03, decay=0.10, eta_max=3e-4, eta_min=3e-5):
    if f < warm:                                            # warmup: linear to peak
        return eta_max * f / warm
    if f <= 1 - decay:                                      # stable: hold peak, stop/resume freely
        return eta_max
    return eta_min + (eta_max - eta_min) * (1 - f) / decay  # final short decay

for f in (0.0, 0.25, 0.5, 0.9, 1.0):
    print(f"t/T={f:4.2f}  cosine={cosine(f):.2e}  wsd={wsd(f):.2e}")
# t/T=0.00  cosine=3.00e-04  wsd=0.00e+00
# t/T=0.25  cosine=2.60e-04  wsd=3.00e-04
# t/T=0.50  cosine=1.65e-04  wsd=3.00e-04
# t/T=0.90  cosine=3.66e-05  wsd=3.00e-04
# t/T=1.00  cosine=3.00e-05  wsd=3.00e-05
```

The numbers make the contrast concrete: cosine is already down to $1.65\times 10^{-4}$ (about half the peak) at $t/T=0.5$, so stopping there leaves the loss far from converged; WSD still holds the peak $3.0\times 10^{-4}$ at $t/T=0.9$ and decays all the way only in the final 10%. The two curves meet at $t/T=1$: WSD's stable phase tracks slightly behind cosine at equal progress, and the decay phase pays back the difference, ending at the same loss.

### Weight averaging and EMA

The decay phase's essence is letting the parameters average out their noise directions at low learning rates, leaving the net displacement. That suggests a cheaper approximation: arithmetically averaging several adjacent checkpoints from the end of the stable phase (checkpoint averaging) often captures most of the "decay completed" gain with zero extra training. EMA (exponential moving average) is its online version: maintain a running average $\theta_{\text{ema}} \leftarrow \beta\,\theta_{\text{ema}} + (1-\beta)\,\theta$ throughout training ($\beta$ on the order of 0.999), and evaluate or deploy the EMA weights instead of the current ones. This is standard practice in diffusion models and traces back to Polyak averaging: late in optimization the parameters oscillate around the optimum, and their mean sits closer to it than any single iterate.

### Common pitfalls

- **Migrating before the proxy is tuned**: μP transfer assumes the base-width sweep actually converged, and that depth, vocabulary, and data pipeline match between the two scales; an un-tuned wind tunnel amplifies its own error into the large model.
- **Changing only the learning rate is not μP**: it is a coupled recipe — hidden learning rates divided by $m$, output logits multiplied by $1/m$, attention scaled by $1/d_{\text{head}}$; miss one and transfer fails, which is exactly what the coord check exists to catch.
- **Truncating a cosine run**: the schedule hard-codes $T$, so stopping halfway strands the learning rate mid-air with the loss unconverged; either start with WSD, or design the schedule to tolerate extension.
- **Copying hyperparameters across scales under SP**: without μP rescaling, different widths genuinely have different optimal learning rates; pasting a 150M model's best learning rate into a 7B run forfeits the sweep entirely.
- **Treating the WSD decay as optional**: shipping the stable-phase checkpoint without decay leaves the loss a notch above convergence; MiniCPM's rule of thumb is that the final 10% of steps cannot be skipped.

### Practice and self-check

Complete [Assignment 3, Task 3, "Power-Law Fit of Scaling Laws"](/workspace/cs336/a3-scaling) in the workspace: least-squares fit of the final losses of several scales into the $L(N,D)$ power law — the curve you fit is exactly the quantity every tuning experiment in this lecture tries to push down. Then return to [this lecture's item](/courses/cs336/learn/scaling-laws-2) for the comprehension questions: which kind of hyperparameters μP transfers, and what flexibility WSD buys over cosine. Answer both before moving on.

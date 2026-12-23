# Deep generative models and the probabilistic view

> This page follows the official CMU 10-708 lecture notes (Spring 2019, Lecture 17, Deep Generative Models (Part 1), and Lecture 18, Deep Generative Models (Part 2), © the CMU 10-708 course staff and SAILING Lab, for study only). The Chinese translation was machine-assisted and human-revised; technical terms, formulas, and code correspond to the original paragraph by paragraph, and the English original is authoritative. This unofficial translation is for internal, non-commercial study only.

## Deep learning meets graphical models

GANs and VAEs are often counted among the most exciting developments of the decade in deep learning; yet the official notes open by saying that mathematically they are not so complicated. The deeper claim: almost every piece of deep learning connects to a statistical method invented decades ago — deepening the computation graph of a one-layer restricted Boltzmann machine (RBM) indefinitely yields a deep neural network, and widening a neural network without bound converges to a Gaussian process. A deep generative model (DGM) defines a probability distribution over a set of variables, and "deep" means multiple layers of hidden variables — so a DGM is first of all a graphical model, and the entire first half of this course (latent variables, conditionals, partition functions, inference and learning) applies verbatim. The energy view is the running dictionary of this lecture: undirected models write distributions as $p(x) \propto \exp(-E(x))$ (Ising, RBM), the RBM is the building block of deep belief networks, and every model to come can be read as a new answer to "how to handle the energy/likelihood, how to sample, and how to dodge the partition function.\"

The notes first inventory the early forms. The hierarchical-Bayes branch: sigmoid belief networks (Neal 1992) — upper layers feed lower ones through a conditional defined by a sigmoid, the lower variables being Bernoulli with sigmoid-determined parameters. The neural-network branch: the Helmholtz machine (Dayan 1995) — its generative model is a multi-layer directed graphical model (like a multi-layer sigmoid belief network); what is special is the learning. Inference in large graphical models is usually two-pass (EM approximates hidden variables and re-estimates parameters; variational inference introduces an approximate posterior, imputes hidden variables, and still runs the M-step), whereas the Helmholtz machine learns a separate inference model $q$ and imputes with it — an alternative inference/learning method (parallel to MCMC), not a different model.

The same branch includes predictability minimization (Schmidhuber 1996): ideally hidden variables should be mutually independent; one way to quantify dependence is to let some variables predict the others while the predicted ones push toward being unpredictable — Schmidhuber saw the GAN idea as no different, a game about truthfully telling a real source from a fake one. The notes also post a sign here: by this point the word "model" is no longer rigorous — the same model equipped with different techniques yields completely different things. As for training, DGM learning is cast into this course's EM-style framework (the notes list three routes): sampling/data augmentation — block-wise alternating imputation of hidden variables; variational inference — introduce $q_\phi(z \mid x)$ and alternately maximize the bound; and wake-sleep — variational inference performs one relaxation of the true loss, wake-sleep performs one more, minimizing two losses that converge somewhere unguaranteed — more a procedure than an algorithm.

## The resurgence and a dictionary of synonyms

The resurgence roster (per the official notes): RBMs as building blocks of deep probabilistic models; deep belief networks (DBN, Hinton 2006) — hybrid graphical models whose inference is problematic due to explaining away; deep Boltzmann machines (DBM) — fully undirected; then variational autoencoders (VAE) with their forerunner NVIL, generative adversarial networks (GAN), generative moment matching networks (GMMN), and autoregressive neural networks. The literature wears many hats for the same concepts, and the notes provide a dictionary to wire old and new papers together:

| Concept | Aliases in the literature | When parameterized as neural nets |
| --- | --- | --- |
| Inference model $q_\phi(z \mid x)$: the approximate posterior | Variational approximation, recognition model | Inference network, (probabilistic) encoder |
| Generative model $p_\theta$: prior plus conditional (the likelihood model) | The (data) likelihood model | Generative network, generator, (probabilistic) decoder |

Encoder and decoder form a natural pair: encoding maps visible to latent, decoding maps latent to visible.

## Recap of variational inference: the ELBO again

The posterior approximated by the inference model $q_\phi(z \mid x)$ is defined variationally, as the solution of an optimization problem: define and maximize a lower bound on the log-likelihood (derivation verbatim from the official notes):

$$
\log p(x) = \mathrm{KL}\!\left(q_\phi(z \mid x)\,\|\,p_\theta(z \mid x)\right) + \int_z q_\phi(z \mid x)\,\log\frac{p_\theta(x, z)}{q_\phi(z \mid x)}\,dz \;\geq\; \int_z q_\phi(z \mid x)\,\log\frac{p_\theta(x, z)}{q_\phi(z \mid x)}\,dz \;:=\; \mathcal{L}(\theta, \phi; x)
$$

Equivalently, minimize the free energy $F(\theta, \phi; x) = -\log p(x) + \mathrm{KL}(q_\phi(z \mid x)\,\|\,p_\theta(z \mid x))$; the KL term vanishes when the approximation equals the true posterior. Solving by EM: the E-step maximizes $\mathcal{L}$ over $\phi$ with $\theta$ fixed (in closed form $q_\phi^*(z \mid x) \propto \exp[\log p_\theta(x, z)]$ when available), the M-step over $\theta$ with $\phi$ fixed. The notes' verdict: variational inference remains numerically and algebraically difficult in complex settings, and wake-sleep, VAEs, and GANs are all relaxations or surrogates of it.

A binary toy example (all numbers computed in Python): $z \in \{0, 1\}$, prior $p(z) = (0.3,\, 0.7)$, likelihood $p(x \mid z) = (0.2,\, 0.6)$, approximate posterior $q(z) = (0.5,\, 0.5)$. Then the evidence is $p(x) = 0.3 \times 0.2 + 0.7 \times 0.6 = 0.48$, $\log p(x) = -0.7340$, and the true posterior is $p(z \mid x) = (0.06,\, 0.42)/0.48 = (0.125,\, 0.875)$. The ELBO is $\sum_z q(z)\,\log\frac{p(x, z)}{q(z)} = 0.5\log\frac{0.06}{0.5} + 0.5\log\frac{0.42}{0.5} = -1.1473$; the gap to the log evidence is $\mathrm{KL}(q\,\|\,p(z \mid x)) = 0.4133$, and the identity $\mathcal{L} + \mathrm{KL} = \log p(x)$ checks: $-1.1473 + 0.4133 = -0.7340$. Moving $q$ toward the true posterior raises the ELBO and shrinks the KL — the entire E-step is written in this one line.

## The wake-sleep algorithm

Variational inference performs one relaxation of the true loss; wake-sleep performs one more. The wake phase corresponds to the variational M-step: with $\phi$ fixed, minimize the $\theta$-part of the free energy, which equals maximizing the data likelihood

$$
\max_{\theta}\;\mathbb{E}_{q_\phi(z \mid x)}\!\left[\log p_\theta(x \mid z)\right]
$$

In practice: use $q_\phi$ to infer hidden-variable samples bottom-up, and use them as targets for updating the generative model $p_\theta$; it is called "wake" because sampling is conditioned on real observed $x$. The sleep phase corresponds to the variational E-step: now $\phi$ is being updated, and trouble appears immediately — the parameter sits under the expectation, and $\log p_\theta$ has arbitrary scale, so errors in $\theta$ are amplified through the log into high-variance, unstable updates. Wake-sleep's trick is to invert the KL: write the free energy as $F(\theta, \phi; x) = -\log p(x) + \mathrm{KL}(p_\theta(z \mid x)\,\|\,q_\phi(z \mid x))$, and instead maximize

$$
\max_{\phi}\;\mathbb{E}_{p_\theta(z, x)}\!\left[\log q_\phi(z \mid x)\right]
$$

The procedure flips: "dream" samples top-down from the generative model and use them as targets for updating the inference model. The price is in the contract: inverting the KL has no theoretical guarantee, and wake-sleep is a heuristic without convergence assurance. For memory: variational inference = one relaxation + alternating optimization of a single objective; wake-sleep = two relaxations + two different objectives.

## Variational autoencoders: the reparameterization trick

VAEs solve the same ELBO as wake-sleep; the difference is how the inference model is handled. Wake-sleep swaps the loss (KL inversion); the VAE swaps the sampling — the reparameterization trick moves the randomness out of the parameter's path, attacking the variance at its source. The notes position it as "not a new model but an inference algorithm": constrain the inference model to make it tractable while still solving the same lower bound of the data likelihood. The alternative variance-reduction route is control variates, as in NVIL and in Paisley et al.'s stochastic-search variational inference.

Reparameterization: assume the latent variable is a deterministic transformation of the input plus noise —

$$
z = g_\phi(x, \epsilon), \qquad \epsilon \sim p(\epsilon)
$$

with $\epsilon$ independent of the parameters (in the Gaussian case, $z = \mu_\phi(x) + \sigma_\phi(x) \odot \epsilon$). Then $\mathbb{E}_{q_\phi(z \mid x)}[h(z)] = \mathbb{E}_{p(\epsilon)}[h(g_\phi(x, \epsilon))]$: the randomness inside the expectation is now exogenous noise, gradients with respect to $\phi$ flow through $g_\phi$ by ordinary backpropagation, and Monte Carlo estimation and backprop become genuinely compatible.

The ELBO accordingly becomes the differentiable "reconstruction + regularizer" form, optimized alternately over $\phi$ and $\theta$:

$$
\mathcal{L}^{\mathrm{VAE}} = \mathbb{E}_{q_\phi(z \mid x)}\!\left[\log p_\theta(x \mid z)\right] - \mathrm{KL}\!\left(q_\phi(z \mid x)\,\|\,p(z)\right)
$$

The reconstruction term is estimated by reparameterized Monte Carlo; the KL term has a closed form under the common "Gaussian $q$ + standard normal prior" choice: with $q = \mathcal{N}(\mu, \sigma^2)$ and $p(z) = \mathcal{N}(0, 1)$,

$$
\mathrm{KL} = \tfrac{1}{2}\left(\sigma^2 + \mu^2 - 1 - \log \sigma^2\right)
$$

With $\mu = 1$ and $\sigma^2 = 0.25$: KL $= \frac{0.25 + 1 - 1 + 1.3863}{2} = 0.8181$ (computed in Python; closed form matches numerical quadrature). On generated samples (the notes' contrast): VAE images are always somewhat blurred — the price of mode-covering behavior, celebrity-face generation being the canonical example — while in NLP the blurriness is welcome: language tolerates ambiguity, interpolated "blurred sentences" can be interesting, and images do not forgive vagueness.

## Generative adversarial networks: the game and its instability

A GAN composes two models. The generator draws noise $z$ from a prior $p(z)$ and maps it deterministically to data $\mathbf{x} = G_\theta(\mathbf{z})$ — defining an implicit distribution $p_{g_\theta}(x)$ with intractable likelihood. The discriminator $D_\phi(x)$ outputs the probability that $x$ came from the training data, telling real from generated. The learning objective is a minimax game:

$$
\min_{G}\;\max_{D}\;V(D, G) = \mathbb{E}_{\mathbf{x} \sim p_{\text{data}}}[\log D(\mathbf{x})] + \mathbb{E}_{\mathbf{z} \sim p(\mathbf{z})}\!\left[\log\!\left(1 - D(G(\mathbf{z}))\right)\right]
$$

The discriminator learns to label truthfully (a cross-entropy-like objective), and the generator learns to fool it: $\min_G\,\mathbb{E}_{\mathbf{z}}[\log(1 - D(G(\mathbf{z})))]$ — but this saturates early in training, when $G$ is poor and the discriminator separates easily, so practice uses the equivalent non-saturating form

$$
\max_{G}\;\mathbb{E}_{\mathbf{z} \sim p(\mathbf{z})}[\log D(G(\mathbf{z}))]
$$

The global optimum of the game sits at $p_{g_\theta}(x) = p_{\text{data}}(x)$, where the optimal discriminator is everywhere

$$
D^{*}(x) = \frac{p_{\text{data}}(x)}{p_{\text{data}}(x) + p_{g_\theta}(x)} = \frac{1}{2}
$$

Real and fake become indistinguishable, and the generator wins. Numeric example (computed in Python): at some point during training $p_{\text{data}}(x) = 0.8$ and $p_{g_\theta}(x) = 0.2$, so $D^{*}(x) = \frac{0.8}{0.8 + 0.2} = 0.8$ — the whole tension of training is pushing that 0.8 toward 0.5. Instability is GAN's signature problem: the alternating minimax has no joint convexity, an overly strong discriminator kills gradients while an overly weak one corrupts the signal, and saturation is common — the next section's variants and the later unified view both start from these diseases.

## GAN variants: WGAN, Progressive GAN, and BigGAN

One root disease of the vanilla GAN: when the data manifold and the model manifold barely intersect in practice, KL-type losses are discontinuous and gradients ill-behaved — wherever $P_g(x) = 0$ but $P_d(x) > 0$, the KL is already infinite. WGAN swaps the "distance" itself: the objective becomes the Wasserstein (earth mover) distance — the minimum cost of transporting one pile of dirt into the shape of the other:

$$
W(p_d, p_g) = \frac{1}{K}\,\sup_{\|D\|_L \leq K}\;\mathbb{E}_{x \sim p_d}[D(x)] - \mathbb{E}_{x \sim p_g}[D(x)]
$$

The hard part is keeping the discriminator (now called a critic) $K$-Lipschitz; the original paper uses weight clipping — acknowledged by the authors as a terrible way to do it, yet simple, effective, and more stable than the vanilla GAN (later replaced by gradient penalty in WGAN-GP). The notes' side-by-side: when learning to separate two Gaussians, the traditional discriminator saturates and kills the gradient, while the WGAN critic supplies clean gradients everywhere.

Progressive GAN treats the instability of large images: directly generating high resolution is impractical, so it starts low-resolution and grows the network layer by layer — the model first captures large structure, then shifts attention to fine details, and quality improves accordingly. BigGAN takes the scaling route (official numbers, verbatim): 2–4 times the parameters and 8 times the batch size, with GANs found to benefit dramatically from scaling; to avoid mode collapse, a strong discriminator is used early and relaxed toward the end of training.

## Flow models: invertible transformations and change of variables

GANs give an implicit density (you can sample but cannot read off $p(x)$); normalizing flows go to the opposite extreme: explicit density and efficient sampling, both. The idea maps a simple base distribution $p_Z(z)$ (say, a standard Gaussian) into the data space through a chain of **invertible transformations**: $x = f(z)$, $z = f^{-1}(x)$. Because the map is invertible, the two distributions are tied together exactly by the change-of-variables formula:

$$p_X(x) = p_Z\!\left(f^{-1}(x)\right)\left|\det\; \frac{\partial f^{-1}}{\partial x}\right|$$

The determinant term corrects for "volume scaling": when the transformation squeezes probability mass densely or stretches it thin, the density changes by the inverse factor. Training maximizes the data log-likelihood (log of the formula above, summed along the chain). The engineering challenge is to design $f$ so the determinant is cheap to compute (coupling layers, autoregressive flows) or to reduce it via matrix identities. A one-dimensional warm-up: with $z \sim \mathcal{N}(0,1)$ and $x = 2z$, $p_X(2) = p_Z(1) \cdot \left|\tfrac{1}{2}\right| \approx 0.242 \times 0.5 = 0.121$ — stretching thins the density by half.

## A unified view: the generative-model spectrum

Placing this lecture's four families side by side, the three threads — explicit or implicit, objective, cost — snap into focus:

| Family | Density | Training objective | Strength / weakness |
| --- | --- | --- | --- |
| VAE | explicit (bound) | maximize the ELBO | stable training, tidy latent space; likelihood only bounded |
| GAN | implicit | adversarial min-max | sharp samples; unstable training, mode collapse |
| Flow | explicit (exact) | log-likelihood | exact, evaluable likelihoods; constrained architecture, heavy compute |
| Diffusion | explicit (approx.) | denoising / score matching | quality plus diversity; many sampling steps |

These four rows are the main line of deep generative modeling over the past decade: starting from the VAE/GAN split (stable lower bound vs. sharp samples), flows add exact likelihoods, and diffusion pushes quality to today's state of the art through iterative denoising. The graphical-model lens runs through it all — every family answers the same question: how to build a bridge between $x$ and $z$ that is both easy to sample and gives a usable likelihood.

## Connection to score-based / diffusion models (site extension)

(This section is a site extension: the 2019 course predates diffusion models; the connections below follow the community consensus, to bridge into later study.)

Diffusion models (DDPM and its relatives) connect the two pillars of this lecture — **sampling** and **denoising**. The forward process gradually noises the data: $x_t = \sqrt{\alpha_t}\, x_0 + \sqrt{1-\alpha_t}\,\epsilon$ (with Gaussian $\epsilon$); at training time the network learns to predict that noise back, and the simplified objective is a re-weighted squared error:

$$L_{\text{simple}} = \mathbb{E}_{t,\, x_0,\, \epsilon}\Big[\big\|\epsilon - \epsilon_\theta(x_t,\, t)\big\|^2\Big]$$

The score view reads this as "learning $\nabla_x \log p_t(x)$" — the gradient field of the log density. Once the score is learned, sampling runs Langevin dynamics (a close cousin of last lecture's MCMC): $x \leftarrow x + \tfrac{\eta}{2}\nabla_x \log p(x) + \sqrt{\eta}\, \xi$, climbing the score field toward high density with just enough noise to keep from getting stuck. The VE/VP-SDE line of work further shows that DDPM's discrete denoising chain and score matching's stochastic differential equation are two discretizations of one object. This course is thus a direct prerequisite for diffusion models: variational inference supplies the language of bounds, sampling supplies the language of Langevin — and the two reunite inside diffusion.

## Summary

The takeaways of this lecture:

- Deep learning and graphical models meet in the "energy view": discriminative models learn conditionals, generative models learn joints, and inference over latents (the wake and sleep steps of wake-sleep) glues them together.
- The VAE turns "sampling" into "a deterministic map plus external noise" via the reparameterization trick, so the ELBO's gradient can flow through; reparameterization does not change the objective.
- A GAN is a min-max game between generator and discriminator: the discriminator learns to tell real from fake, the generator learns to fool it — sharp samples, unstable training, mode collapse as the classic disease.
- WGAN swaps JS for the Wasserstein distance to regain a continuous, geometric meaning; Progressive GAN and BigGAN show GANs also benefit from scaling.
- Flow models obtain an **exact likelihood** via invertible transformations: the change-of-variables formula locks the two densities together with a Jacobian determinant.
- Diffusion models (site extension) = iterative denoising + score matching + Langevin sampling — where the two preceding lectures meet again in 2020.

## Further reading

- Kingma & Welling: [Auto-Encoding Variational Bayes](https://arxiv.org/abs/1312.6114) (the VAE paper).
- Goodfellow et al.: [Generative Adversarial Nets](https://arxiv.org/abs/1406.2661) (the GAN paper).
- Arjovsky et al.: [Wasserstein GAN](https://arxiv.org/abs/1701.07875).
- Song & Ermon: [Generative Modeling by Estimating Gradients of the Data Distribution](https://arxiv.org/abs/1907.05600) (the score view); Ho et al.: [Denoising Diffusion Probabilistic Models](https://arxiv.org/abs/2006.11239) (DDPM).

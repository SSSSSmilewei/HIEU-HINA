# Dependency Parsing

> This page follows the official Stanford CS224n course notes (2019 Note 4, Dependency Parsing) and the Winter 2023 Lecture 4 slides, Dependency Parsing (© the Stanford CS224n course staff; the official policy welcomes use with acknowledgment). The Chinese translation was machine-assisted and human-revised; technical terms, formulas, and code correspond paragraph by paragraph. The English original is authoritative. This unofficial translation is for internal, non-commercial study only.

## Why we need sentence structure

Humans communicate complex ideas by composing words into bigger units, and listeners must work out what modifies [attaches to] what; a model that wants to interpret language correctly cannot dodge sentence structure either. Ambiguity is everywhere, and the classic case is prepositional phrase attachment: in "Scientists count whales from space", does "from space" attach to "count" (counting whales from space) or to "whales" (counting whales that come from space)? Only one reading is right; the wrong reading draws an arc from whales to from space. And attachment decisions concern more than PPs — adverbial or participial phrases, infinitives, coordinations, and so on.

Ambiguities multiply. Coordination scope ambiguity: "Shuttle veteran and longtime NASA executive Fred Gregory appointed to board" — is Fred Gregory both "a shuttle veteran and a longtime NASA executive", or does only the latter modify him? The slides give further examples of adjectival/adverbial modifier ambiguity and verb-phrase attachment ambiguity. The number of possible parses grows as the Catalan numbers, $C_n = \frac{(2n)!}{(n+1)!\, n!}$: for $n = 1, \dots, 5$ the values are $1, 2, 5, 14, 42$ — an exponentially growing series that shows up in many tree-like contexts (triangulations of a polygon, triangulation of probabilistic graphical models, etc.).

Dependency structure also has direct practical value: **semantic relations can be extracted along dependency paths**. The real example in the official slides is protein-protein interaction extraction: in the sentence "The results demonstrated that KaiC rythmically interacts with SasA with KaiA and KaiB", the dependency paths leaving interacts — `nsubj ← interacts → nmod:with → SasA`, extended along `conj:and` to KaiA and KaiB — recover exactly "who interacts with whom" (Erkan et al., EMNLP 2007; Fundel et al., 2007, among others).

## Two views of syntax: constituency and dependency

There are two main lines for representing syntactic structure in NLP. **Constituency structure** uses phrase-structure grammar (i.e., context-free grammars, CFGs) to organize words into nested constituents: words combine into phrases (the cuddly cat, by the door), and phrases combine into bigger phrases (the cuddly cat by the door), bottom-up all the way. **Dependency structure** instead answers a different question directly: which words depend on (modify, attach to, or are arguments of) which other words — deciding, for "Look in the large crate in the kitchen by the door", which word each prepositional phrase hangs on is exactly the job of dependency parsing.

Dependency grammar postulates that syntactic structure consists of relations between lexical items: typically binary, asymmetric "arrows" called dependencies. The two ends have names — the head (also governor, superior, regent) and the dependent (also modifier, inferior, subordinate). Arrows are usually typed with the names of grammatical relations (subject, prepositional object, apposition, etc.), and overall the arcs form a tree.

Historically, dependency is the old tradition and constituency the new-fangled invention: dependency ideas go back to Pāṇini's grammar (c. 5th century BCE) and the approach of the first-millennium Arabic grammarians, while constituency/context-free grammar is a 20th-century creation (R. S. Wells 1947, then Chomsky and others). Modern dependency work is usually traced to Tesnière (1959), and it dominated in the 20th-century "East" (Russia, China, …) — dependency suits languages with freer word order and rich inflection (Russian, or Latin). David Hays, one of the founders of U.S. computational linguistics, built an early (perhaps the first) dependency parser as far back as 1962.

## Dependency trees: arrows, ROOT, and projectivity

Which way the arrows point varies by tradition: Tesnière drew them from the **head to the dependent**, and this page follows that convention. Every word is a dependent of exactly one node — for which a fake ROOT node is usually added as the root of the whole tree, not itself a word of the sentence. Two constraints hold: only one word is a dependent of ROOT, and there must be no cycles such as A → B, B → A. With these, the dependency graph is a (connected, acyclic, single-root) tree. Take the official example sentence "Bills on ports and immigration were submitted by Senator Brownback, Republican of Kansas": submitted is the main verb (attached under ROOT), Bills depends on it as the passive subject nsubj:pass, were is an aux, and "by Senator Brownback" attaches as an obl; the prepositions on, by, of attach to their nouns with case, and connects with cc, immigration is coordinated with ports by conj, Republican is in apposition to Brownback with appos, and Kansas hangs under Republican as an nmod — the arc labels (nsubj:pass, aux, obl, case, cc, conj, appos, nmod, flat, …) are exactly Universal-Dependencies-style relation names.

**Projectivity**: lay the words out in their linear order with all arcs drawn above the words; if no two arcs cross, the parse is projective. Dependencies derived from a CFG tree are necessarily projective, and most syntactic structure is — but dependency theory normally does allow **non-projective** structures to account for displaced constituents: in sentences like "Who did Bill buy the coffee from yesterday?" the semantics cannot be expressed correctly without crossing arcs, so non-projectivity cannot be banned outright.

## Treebanks: the value of annotated data

Parsers must learn from data. A treebank is a large corpus annotated with syntactic structure by hand: from the Brown corpus (1967; POS-tagged in 1979) and the Lancaster-IBM treebank to the Penn Treebank (Marcus et al. 1993), and onward to the cross-linguistically uniform Universal Dependencies. At first, building a treebank looks slower and less useful than writing a grammar by hand; but a treebank gives you four things: **reuse of the labor** (many parsers and taggers can be built on it, and it is a resource for linguistics), **broad coverage** (real data at scale, not just a few intuitional examples), **frequency and distributional information**, and an **evaluation resource** (NLP systems become comparable). The statistical parsers on this page are precisely products of "learning on a treebank".

So when parsing a sentence, what information actually helps decide "who attaches to whom"? The official notes list four **dependency conditioning preferences**: bilexical affinities (the dependency [discussion → issues] is plausible); dependency distance (most dependencies connect nearby words); intervening material (dependencies rarely span intervening verbs or punctuation); and the valency of heads (how many dependents on each side are usual for a head).

## Four approaches to dependency parsing

The main modeling approaches are four: **dynamic programming** — Eisner (1996) gives a clever algorithm that composes items with heads at the ends, in $O(n^3)$; **graph algorithms** — score each candidate dependency independently and compute a minimum spanning tree over the sentence, as in McDonald et al.'s (2005) MSTParser with online learning (MIRA) in $O(n^2)$, with the neural biaffine scorer of Dozat & Manning (2017) very successful; **constraint satisfaction** — edges violating hard constraints are eliminated one by one (Karlsson 1990, etc.); and **transition-based parsing** — greedily choosing each attachment action guided by good machine-learned classifiers, the MaltParser line of Nivre and colleagues, effective and fast. This page follows the fourth.

## The arc-standard transition system

Transition-based dependency parsing (introduced by Nivre in 2003, radically different from other methods of the time) is built on a state machine: the **learning** problem is to induce, from sentences annotated with dependency trees, a model that predicts the next transition from the transition history; the **parsing** problem is, given the model, to construct the optimal transition sequence for an input sentence; most transition-based systems use no formal grammar. For a sentence $S = w_0 w_1 \dots w_n$ ($w_0$ being ROOT), a state is a triple $c = (\sigma, \beta, A)$: a stack $\sigma$ (written with the top on the right; initially just ROOT), a buffer $\beta$ (written with the front on the left; initially the whole sentence), and a set $A$ of dependency arcs (initially empty). The initial state is $c_0 = ([w_0]_{\sigma}, [w_1, \dots, w_n]_{\beta}, \varnothing)$, and a state with an empty buffer is terminal. The three transitions (in the notation $\sigma \mid w_i \mid w_j$ the top of the stack is $w_j$ with $w_i$ just below; $r$ is the arc label):

$$\begin{aligned} \text{SHIFT:} && \sigma,\ w_i \mid \beta,\ A &\to \sigma \mid w_i,\ \beta,\ A \\ \text{LEFT-ARC}_r: && \sigma \mid w_i \mid w_j,\ \beta,\ A &\to \sigma \mid w_j,\ \beta,\ A \cup \{r(w_j \to w_i)\} \\ \text{RIGHT-ARC}_r: && \sigma \mid w_i \mid w_j,\ \beta,\ A &\to \sigma \mid w_i,\ \beta,\ A \cup \{r(w_i \to w_j)\} \end{aligned}$$

Preconditions: SHIFT requires a non-empty buffer; LEFT-ARC and RIGHT-ARC both require at least two items on the stack, and the second item in LEFT-ARC must not be ROOT (ROOT cannot be a dependent). In a typed system the number of candidates per step is twice the number of relation labels plus one ($|R| \times 2 + 1$); untyped, just 3 actions.

### A step-by-step walkthrough: "I ate fish" (simulated in Python)

A caveat: every step in the table below is the "correct" transition, but a parser facing a state must work out which step to take — by exploring or inferring — which is exactly what the next section's classifier learns. First, let the transition system itself run in Python:

```python
def arc_standard(sentence, actions):
    # Simulate the arc-standard transition system.
    # sentence: list of words; actions: ("shift",) | ("left", r) | ("right", r)
    sigma, beta, arcs = ["ROOT"], list(sentence), []
    trace = [(list(sigma), list(beta), [])]
    for act in actions:
        if act[0] == "shift":              # buffer front -> stack top
            sigma.append(beta.pop(0))
        elif act[0] == "left":              # top is head, second is dependent
            arcs.append((sigma[-1], act[1], sigma[-2]))
            sigma.pop(-2)
        else:                               # second is head, top is dependent
            arcs.append((sigma[-2], act[1], sigma[-1]))
            sigma.pop()
        trace.append((list(sigma), list(beta), list(arcs)))
    return arcs, trace

words = ["I", "ate", "fish"]
acts = [("shift",), ("shift",), ("left", "nsubj"),
        ("shift",), ("right", "obj"), ("right", "root")]
arcs, trace = arc_standard(words, acts)
```

The table below is the actual state-by-state trajectory this code produces (stack with top on the right, buffer with front on the left):

| Step | Action | Stack σ | Buffer β | Arc set A |
| --- | --- | --- | --- | --- |
| 0 | init | [ROOT] | [I, ate, fish] | $\varnothing$ |
| 1 | SHIFT | [ROOT, I] | [ate, fish] | $\varnothing$ |
| 2 | SHIFT | [ROOT, I, ate] | [fish] | $\varnothing$ |
| 3 | LEFT-ARC nsubj | [ROOT, ate] | [fish] | nsubj(ate → I) |
| 4 | SHIFT | [ROOT, ate, fish] | [] | nsubj(ate → I) |
| 5 | RIGHT-ARC obj | [ROOT, ate] | [] | nsubj(ate → I), obj(ate → fish) |
| 6 | RIGHT-ARC root | [ROOT] | [] | nsubj(ate → I), obj(ate → fish), root(ROOT → ate) |

The final arc set is $A = \{\text{nsubj}(\text{ate} \to \text{I}),\ \text{obj}(\text{ate} \to \text{fish}),\ \text{root}(\text{ROOT} \to \text{ate})\}$: ate is the head of the sentence, I its subject, fish its object. Two observations: a 3-word sentence takes 6 steps — each word is pushed at most once and popped at most once, so the total number of steps is linear in sentence length, which is why transition-based parsing is fast; and the action space at each step is tiny (only 3 candidates untyped), which is what makes "one classifier per step" practical.

## A neural dependency parser (Chen & Manning 2014)

Before Chen & Manning, transition-based parsers scored with hand-engineered indicator features: sparse 0/1 vectors encoding templates like "is the stack-top word X and the buffer-front POS Y?". The official slides name three problems: **sparsity** (dimensions of $10^6$ to $10^7$, essentially orthogonal one-hot concatenations), **incompleteness** (no template set enumerates everything; most word combinations have never co-occurred), and **expense** (feature computation eats over 95% of parsing time).

The neural parser's first win is **distributed representations**: words, POS tags, and dependency labels all become $d$-dimensional dense vectors (word embeddings plus two small embedding tables), with similar things close together — the vector of plural NNS should be near singular NN, and nummod near amod. The second win is the **non-linear classifier**: Naïve Bayes, SVMs, logistic regression, and even a softmax classifier give only linear decision boundaries, while a feed-forward network learns complex non-linear boundaries with multiple layers (the previous lecture).

What features? For a configuration $c = (\sigma, \beta, A)$, the official notes' example takes: $S_{\text{word}}$ — the top 3 stack words $s_1, s_2, s_3$, the first 3 buffer words $b_1, b_2, b_3$, the leftmost/second-leftmost and rightmost/second-rightmost children $lc_1, lc_2, rc_1, rc_2$ of $s_1, s_2$, plus the leftmost-of-leftmost and rightmost-of-rightmost (grandchildren) $lc_1(lc_1(s_i)), rc_1(rc_1(s_i))$, for $6 + 8 + 4 = 18$ word slots; $S_{\text{tag}}$ — the 18 corresponding POS tags; $S_{\text{label}}$ — the relation labels on those children other than the 6 stack/buffer words, $18 - 6 = 12$ of them. Non-existent elements (stack/buffer too short, children not yet built) are padded with a special Null token. Each feature group looks up its own embedding matrix — $E_w \in \mathbb{R}^{d \times N_w}$ (with $N_w$ the vocabulary size), $E_t \in \mathbb{R}^{d \times N_t}$, $E_l \in \mathbb{R}^{d \times N_l}$ — and the results are concatenated into the input $[x^w, x^t, x^l]$.

The network itself is the previous lecture's window classifier with a different input: one hidden layer re-represents the concatenated vector, then a softmax output layer with one unit per candidate transition. The 2019 notes write the non-linearity as a cube; the 2023 slides draw a ReLU with a second affine layer — the two are isomorphic:

$$h = \left( W_1^w x^w + W_1^t x^t + W_1^l x^l + b_1 \right)^{3}, \qquad p = \mathrm{softmax}(W_2 h)$$

The point of the hidden layer is to **re-represent the input** — to move it around in an intermediate vector space so that a linear softmax can cut it apart. Training uses the cross-entropy loss, and the error is backpropagated all the way into the three embedding groups (the word vectors learn too). That is the whole "neural scorer": at each step, the configuration goes into the network, the $3$ (or $|R| \times 2 + 1$) candidates come out as probabilities, and the parser greedily takes the highest-scoring legal action until the buffer is empty. Because it is greedy with no search, it is extremely fast.

The results (official numbers on English parsed to Stanford Dependencies) — dense features plus a non-linear classifier won on accuracy and on speed at the same time, by two orders of magnitude:

| Parser | UAS | LAS | Sentences/s |
| --- | --- | --- | --- |
| MaltParser | 89.8 | 87.2 | 469 |
| MSTParser | 91.4 | 88.1 | 10 |
| TurboParser | 92.3 | 89.6 | 8 |
| Chen & Manning 2014 | 92.0 | 89.7 | 654 |

Here **UAS (unlabeled attachment score)** checks only whether the head is right: the number of words whose head is correct divided by the total number of words; **LAS (labeled attachment score)** requires both head and relation label to be right. Assignment 2 on this site decomposes the core algorithms of this system: Task 1 implements the arc-standard transition system's state updates, and Task 2 implements the forward pass and backpropagation gradients of a single-hidden-layer neural window classifier.

Later developments: Google scaled this line up — bigger, deeper networks with better-tuned hyperparameters, beam search (keeping k good parse prefixes per step), and global CRF-style inference over the whole transition sequence; the 2016 SyntaxNet ("Parsey McParseFace") was billed as "The World's Most Accurate Parser". On the graph side, the biaffine neural parser of Dozat & Manning (2017) posted the best numbers. The official slides' comparison (PTB WSJ SD 3.3):

| Method | UAS | LAS |
| --- | --- | --- |
| Chen & Manning 2014 | 92.0 | 89.7 |
| Weiss et al. 2015 | 93.99 | 92.05 |
| Andor et al. 2016 | 94.61 | 92.79 |
| Dozat & Manning 2017 | 95.74 | 94.08 |

Note that graph-based parsers score every candidate head for every word — a sentence of $n$ words has $n^2$ candidate dependencies — so the fast-and-accurate biaffine graph parser is still slower than the transition-based one.

## Evaluation: a worked UAS/LAS example

Let's compute UAS and LAS on the official slides' mini example. The sentence "ROOT She saw the video lecture", with positions numbered 0–5; the gold arcs and one parser's output (per row: word, position of its head, relation label):

| Word | Gold head | Gold label | Parsed head | Parsed label |
| --- | --- | --- | --- | --- |
| She | 2 | nsubj | 2 | nsubj |
| saw | 0 | root | 0 | root |
| the | 5 | det | 4 | det |
| video | 5 | nn | 5 | nsubj |
| lecture | 2 | obj | 2 | ccomp |

Check heads word by word: She correct (2), saw correct (0), the wrong (gold 5 vs. output 4), video correct (5), lecture correct (2) — UAS $= 4/5 = 80\%$. Now the labels: only She (nsubj) and saw (root) are right in both head and label; video's label nsubj ≠ gold nn, and lecture's ccomp ≠ obj — LAS $= 2/5 = 40\%$. That is the division of labor: UAS measures "attached to the right head?", LAS measures "with the right relation too?".

## What about non-projective structures?

The arc-standard system on this page produces only projective trees. To cope with non-projective dependencies, the official notes list five escape routes:

- Concede defeat: accept the loss on non-projective arcs when the task tolerates it.
- Change formalism: use a dependency formalism that only has projective representations (a CFG allows only projective structures; promote the head of projectivity violations).
- Postprocess: run a projective parser, then use a postprocessor to identify and re-attach the non-projective links.
- Add transitions: give the system extra transitions such as SWAP (analogous to bubble sort), which covers any non-projectivity.
- Change mechanism: move to a parsing method with no projectivity constraint at all (MSTParser, Dozat & Manning 2017).

## Summary

The takeaways of this lecture:

- Sentence structure is unavoidable: PP attachment, coordination scope, and modifier attachment ambiguities multiply at Catalan-number rates with sentence length; dependency paths are also a practical tool for extracting semantic relations.
- Constituency structure (CFG, nested phrases) and dependency structure (directed arrows between words) are two views of syntax; arrows point from head to dependent, and a fake ROOT makes every word a dependent of exactly one node; under the projectivity constraint arcs do not cross, while displaced constituents need non-projectivity.
- Treebanks bring reusability, coverage, frequency information, and evaluation; four families of methods: dynamic programming (Eisner $O(n^3)$), graph/MST ($O(n^2)$; the neural biaffine parser the most successful), constraint satisfaction, and transition-based (greedy, linear time).
- Arc-standard: states $(\sigma, \beta, A)$ with SHIFT/LEFT-ARC/RIGHT-ARC and their preconditions; "I ate fish" finishes in six steps, with the step count linear in sentence length.
- The neural scorer (Chen & Manning 2014): concatenate embeddings of stack/buffer/children words, POS, and labels → feed-forward + softmax scores each transition; dense representations cure sparsity, incompleteness, and expense; UAS 92.0 at 654 sentences/s, winning accuracy and speed together.
- UAS checks heads only; LAS requires both head and label: in the mini example, 4 of 5 heads right → UAS 80%, and only 2 with correct labels too → LAS 40%.

## Further reading

- Chen & Manning: [A Fast and Accurate Dependency Parser using Neural Networks](https://nlp.stanford.edu/pubs/chen_manning_EMNLP2014.pdf) (EMNLP 2014; the source of this page's neural parser).
- Kuebler, McDonald & Nivre: [Dependency Parsing](https://link.springer.com/book/10.1007/978-3-031-02127-3) (Synthesis Lectures; the textbook cited by the official notes).
- Dozat & Manning: [Deep Biaffine Attention for Neural Dependency Parsing](https://arxiv.org/abs/1611.01304) (the representative neural graph-based parser).
- Nivre et al.: the MaltParser papers (2008), the engineering of transition-based parsing.
- [Universal Dependencies](https://universaldependencies.org/) (the cross-lingual treebank and annotation standard).

> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 17 (Alignment - multimodality, taught by Percy Liang). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 17: Alignment III — Multimodality

Language is only one slice of the world: a user screenshots an error dialog and asks "what do I do", a clinician holds up a scan and asks "does this look like a fracture". Multimodal alignment has two jobs: make the model "see" images, and align visual information into the language model's semantic space. This lecture moves from CLIP's contrastive learning through the minimal ViT and LLaVA architectures to high-resolution slicing and two-stage training — and it is also the closing lecture of the course.

### CLIP: contrastive image-text alignment

CLIP trains on hundreds of millions of image-caption pairs, with a twin-tower encoder on each side: the image encoder emits a vector, the text encoder emits a vector, and paired vectors should end up close while unpaired ones stay apart. In a batch of $N$ pairs the similarities form an $N \times N$ matrix: the diagonal holds the positive pairs, everything else is negative. The loss is a **symmetric InfoNCE** — the average of the cross-entropy in the image-to-text direction and in the text-to-image direction:

$$
\mathcal{L}_{\mathrm{CLIP}} = -\frac{1}{2N}\sum_{i=1}^{N}\left(\log \frac{\exp\!\left(\mathrm{sim}(I_i, T_i)/\tau\right)}{\sum_{j=1}^{N} \exp\!\left(\mathrm{sim}(I_i, T_j)/\tau\right)} + \log \frac{\exp\!\left(\mathrm{sim}(T_i, I_i)/\tau\right)}{\sum_{j=1}^{N} \exp\!\left(\mathrm{sim}(T_j, I_i)/\tau\right)}\right)
$$

Here $\tau$ is the temperature. The first log term is the cross-entropy of "query with image $i$ and classify among $N$ texts", with the diagonal as the labels; the second runs in the opposite direction. A trained CLIP does zero-shot classification: write each class as "a photo of a {class}", encode those texts, and pick whichever is closest to the image vector. Run a two-pair miniature of the symmetric InfoNCE below:

```python
# Toy CLIP: symmetric InfoNCE loss over N=2 image-text pairs (pure Python)
import math

I = [[1.0, 0.0], [0.0, 1.0]]    # image embeddings (one row per image)
T = [[0.9, 0.1], [0.1, 0.9]]    # text embeddings, correctly paired by row
tau = 0.5                       # temperature

def norm(v):
    d = math.sqrt(sum(x * x for x in v))
    return [x / d for x in v]

def clip_loss(I, T):            # symmetric InfoNCE
    I, T = [norm(v) for v in I], [norm(v) for v in T]
    s = [[sum(a * b for a, b in zip(i, t)) / tau for t in T] for i in I]  # cosine/tau
    def ce(rows, labels):       # cross-entropy of labels under softmax rows
        out = []
        for r, y in zip(rows, labels):
            m = max(r)
            out.append(m + math.log(sum(math.exp(v - m) for v in r)) - r[y])
        return out
    i2t = ce(s, range(len(I)))                              # image -> text direction
    t2i = ce([list(c) for c in zip(*s)], range(len(T)))     # text -> image direction
    return sum(i2t + t2i) / (2 * len(I))

print("aligned  :", round(clip_loss(I, T), 4))
print("mismatched:", round(clip_loss(I, T[::-1]), 4))        # texts swapped
```

Correctly paired, the loss is 0.1577; swap the two texts and it jumps to 1.9246 — the penalty for a mismatch scales exponentially, exactly the contrastive mechanism of pulling positives together and pushing negatives apart. Both directions must be computed: with only "image finds text", nobody guarantees that "each text also finds its own image", and the geometric constraints on the other tower are incomplete.

### ViT and LLaVA: feeding images to a language model

A ViT treats the image as a sequence: a 224×224 image is cut into 16×16 = 256 patches of 14×14 pixels; each patch is flattened and linearly projected into a vector — one "visual token" — and the whole string, plus a classification token, goes into a standard Transformer. Apart from seeing the whole image at once (global attention), it shares the architecture and kernels of a language model.

LLaVA's recipe is minimal: the vision tower is an off-the-shelf CLIP ViT, the language model is an off-the-shelf pretrained one, and the only new part is a linear projection $W$ mapping each visual feature $h_v$ to the word-embedding dimension: $z_v = W h_v$. The projected vectors enter the token sequence as a run of "visual tokens", and the language model treats them as a foreign language — the pretrained knowledge on both sides is already there; all that remains to learn is this short translation from vision to language.

Resolution is the unavoidable bill: a 336×336 image is already 576 visual tokens under ViT-L/14, and high-resolution documents or multi-page screenshots multiply that, exploding both the context and the quadratic attention bill. AnyRes (LLaVA-NeXT) slices the large image into grid crops, runs each crop through the vision tower separately, concatenates the visual tokens in grid order, and appends one overview pass on a downscaled whole image — detail preserved, spatial order preserved, and the count capped (say a 2×2 grid plus the overview: 5×576 = 2880 visual tokens).

### Two-stage training: align first, instruct second

LLaVA trains in two stages. Stage one is alignment pretraining: with hundreds of thousands of image-caption pairs, freeze both towers and train only the linear projection, teaching the visual tokens "to speak the language of word vectors". Stage two is multimodal instruction tuning: SFT on "look at the image and answer" style conversations generated by a stronger model, with the loss over the response only, exactly as in Lecture 15. Stage one teaches seeing; stage two teaches answering. Skip stage one and go straight to instruction data: the projection trains unstably and hallucinations get worse.

### Common pitfalls

- **Visual token explosion**: a single high-resolution image can cost thousands of tokens, and the attention bill grows quadratically; control it with sliced encoding, pooling, or a per-image token budget instead of feeding the whole image raw.
- **The single-image assumption**: training data is mostly one image per turn, so the model never learns multi-image layout and reference; when a user sends several images, "the left one" is pure guesswork — put explicit multi-image examples in training.
- **Evaluating hallucination**: vision-language models happily describe objects that are not in the image; fluency metrics will not catch this, so use probing evaluations such as POPE that ask "is this object actually present".
- **Resolution mismatch**: train at 336×336 but serve 1024×1024, and both the positional extrapolation and the visual token distribution shift; slicing and scaling at inference must match training.
- **Unfreezing the vision tower rashly**: the tower carries CLIP's learned alignment, and a full unfreeze during instruction tuning invites catastrophic forgetting; keep it frozen, or tune it separately with a small learning rate.

### Practice and self-check

With this lecture the course closes: from tokenization and language modeling in Lecture 1, through architecture, systems, scaling laws, data, and evaluation, to these three lectures on alignment — every ring of "building a language model from scratch" has been walked once. The practice questions on the [Lecture 17 page](/courses/cs336/learn/multimodality) check whether you really read this page: how LLaVA feeds images to a language model, and how AnyRes caps the visual token count. Once the self-check passes, enter the [final exam](/courses/cs336/exam/exam-final): a timed test with a 70% passing line.

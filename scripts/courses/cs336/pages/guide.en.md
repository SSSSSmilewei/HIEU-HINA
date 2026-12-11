> This is the on-site study guide for Stanford CS336 (Language Modeling from Scratch), written by the HINA Association. Course materials © the Stanford CS336 teaching staff (GitHub stanford-cs336, MIT License; cs336.stanford.edu). These English notes are an unofficial synthesis prepared from the official Spring 2026 schedule and lecture materials, for internal, non-commercial study use by members of this association only; where wording differs from the official materials, the official version prevails.

## What this course is

Stanford CS336 (Language Modeling from Scratch) is co-taught by Percy Liang and Tatsunori Hashimoto. Its design philosophy mirrors an OS course that builds an entire operating system from scratch: along the single storyline of building a large language model end to end, you implement the tokenizer, the Transformer architecture, the optimizer, GPU kernels, distributed training, scaling laws, data engineering, evaluation, and alignment — all with your own hands. **This is one of the most engineering-heavy AI courses anywhere**: the official prerequisites list strong Python and PyTorch experience, linear algebra and probability, and a machine-learning background.

How this on-site edition is organized:

- **Term**: Stanford Spring 2026 (cs336.stanford.edu). The official schedule lists 19 lectures (17 core lectures + 2 guest lectures), all recorded on the Stanford Online YouTube channel; a Chinese-dubbed, Chinese-subtitled mirror of Spring 2026 is on Bilibili (BV12gLx6xEcq, part number = lecture number), and an English mirror of Spring 2025 is also linked (BV14X41zZEPh).
- **Official assignments**: Assignment 1 Basics (tokenizer, architecture, optimizer), 2 Systems (profiling, FlashAttention, distributed training), 3 Scaling (scaling laws), 4 Data (Common Crawl cleaning), 5 Alignment (SFT and RL) — all public in the stanford-cs336 GitHub organization under the MIT license.

## Study order

Follow the official schedule; the five modules build on each other:

1. **Module 1 (Lectures 1–4)**: tokenization (BPE) → PyTorch and compute/memory accounting → Transformer architecture (RMSNorm, RoPE, SwiGLU, pre-norm) → attention alternatives and MoE. Finish Assignment 1 (pure-Python BPE, RMSNorm, RoPE, attention, AdamW) before moving on.
2. **Module 2 (Lectures 5–8)**: the GPU execution model → Triton kernels and FlashAttention → data parallelism and ZeRO → tensor and pipeline parallelism. Assignment 2 turns online softmax and memory accounting into programs.
3. **Module 3 (Lectures 9–11)**: scaling laws (Kaplan, Chinchilla) → inference and the KV cache → scaling continued (μP, learning-rate schedules). Assignment 3 computes allocations and fits laws.
4. **Module 4 (Lectures 12–14)**: evaluation (perplexity, benchmarks, contamination) → data I (sources and licensing) → data II (filtering, dedup, mixing). Assignment 4 implements dedup and quality filters.
5. **Module 5 (Lectures 15–17)**: SFT and RLHF → RLVR and GRPO → multimodal alignment. Assignment 5 implements the three alignment losses.

For each lecture item: watch the video (or read the notes) → read the on-site notes (with derivations, code samples, and pitfalls) → do the comprehension-check questions → move to the matching assignment pack.

## Assignments and judging

This site ships **5 OJ assignment packs with 17 problems** for the course, all adapted from the core components of official Assignments 1–5. You can write, run, and submit them right in the workspace:

- **The judging environment is pure Python 3.11** (the sandbox has no NumPy or PyTorch). The official assignments train with PyTorch on GPUs; the on-site problems shrink the data and ask you to implement the same math with **plain lists and loops** — if a formula is off, the numbers will not let it slide. That is the point of "from scratch": get every step right where there is no framework to hide behind, then go read the industrial versions in the official repos.
- Floating-point results are judged with a $10^{-4}$ or $10^{-6}$ tolerance (the statement states the output precision); integer problems compare byte-exact.
- Each problem has 2 public cases and 2 hidden cases: both run on submit; hidden cases show only their numbers. **Passing (AC) code is committed to your course repository automatically**, with full history.
- Every problem has three levels of hints (direction → key step → pseudocode). When stuck, read the hints first, then ask the workspace AI assistant, or pin a question on the paragraph.
- The full official assignments (GPU training, Triton kernels, real data cleaning) are meant for the official repos with cloud GPUs; after passing the on-site versions, the official tests will feel very familiar.

## Final exam

After finishing all modules, take the timed exam on the "Final Assessment" item: multiple-choice and numeric questions covering the core points of all 17 lectures, open-book but no AI. The pass line is 70%, the best attempt counts, and each question has an explanation after submission. Skim the lecture-page comprehension checks and the assignment formulas before starting.

## Videos and external links

- **Recommended source in China**: the Bilibili Spring 2026 collection ([BV12gLx6xEcq](https://www.bilibili.com/video/BV12gLx6xEcq), Chinese dub + subtitles); each lecture item already links the right part. The Spring 2025 collection ([BV14X41zZEPh](https://www.bilibili.com/video/BV14X41zZEPh), English with Chinese subtitles) is the backup.
- **Official recordings**: the YouTube playlists (Spring 2026 and Spring 2025, Stanford Online channel) are linked on each item too.
- The executable lectures (lecture_01.py and friends) run in the browser at cs336.stanford.edu/lectures; the official PDF decks live in the stanford-cs336/lectures repository.
- If a link dies: switch video sources in the item's source picker; if an official-repo link breaks, find the freshest branch in the stanford-cs336 GitHub organization.

## Three language modes

Every page is bilingual: pick "Chinese", "English", or "side-by-side" in settings. In side-by-side mode each paragraph shows English above Chinese; code, math, and filenames are not translated. The English side is an English edition written from the official lecture outline; if the two languages disagree, trust whichever reads closer to the official materials.

## Copyright and disclaimer

Official lecture materials, assignment scaffolds, and code © the Stanford CS336 teaching staff (GitHub stanford-cs336, MIT License). The on-site notes are written by the HINA Association from public course materials, and the problem statements are adaptations of the official assignments (pure Python, scaled-down data) — all **unofficial**, for internal, non-commercial study use by this association's members only, and not for redistribution. Official assignment answers are not published in this public repository. Content will be taken down immediately upon a rights-holder's request.

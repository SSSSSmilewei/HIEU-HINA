> This lab guide was compiled into prose by the HIANA Association from the official handout of MiniLab M6 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lectures; the handout is an outline and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## [M6] GPT-2 Parallel Inference gpt.c (Local Lab)

### Background: Inference of Large Language Models

The GPT (Generative Pre-trained Transformer) family opened the new era of artificial intelligence: from chatbots to multimodal models, Agentic AI and embodied intelligence, large language models mark the starting point of a new epoch. Multimodal models can even align text, images, sound and touch onto the vector space a language model is trained on, achieving "intelligence" comparable to humans. At heart, a large language model is a function f: it takes a piece of text and outputs "a plausible next token for that text". The application space of this "intelligent" function is astonishingly broad — a copilot for everything (coding, using an operating system, even classroom learning), and intelligent agents that can substitute for humans.

After f is trained, it is deployed in the cloud (on supercomputers) or on the edge (phones, watches) and serves requests as an API. AI inference has become a civil infrastructure like water, electricity and cloud computing; Richard Sutton's Bitter Lesson keeps proving itself: compared with exquisitely hand-crafted heuristics, mechanisms that truly harness compute and data win in the end. The gpt.c of this lab implements "text completion" for generative AI: the framework provides a complete neural-network inference implementation cut down from llm.c, which works with the small 124M-parameter GPT-2 model (a 2019 model, no match for today's models, yet still able to generate "legal", readable sentences) once you download the model file into the lab directory. Parallelization is one of the key techniques for raising the computational efficiency of large models — and it is the subject of this lab.

### The Official Requirements

gpt.c is serial code that can only use a single processor. Your task is to find the parts of the code that can be parallelized (and profit from it), and parallelize them for the corresponding performance gain:

- **Behavior unchanged**: the parallelized program must behave exactly like the serial one. For example, the completion process with n = 10 tokens in and out stays the same; reordering brought by parallelism may slightly perturb activation values, but as long as the final token sequence matches, it is judged correct;
- **Speedup**: on a machine with k processors, excluding model-loading time, with many inference rounds you should observe a near-linear (k-times) speedup; on the Online Judge, k is at most 4;
- **Synchronization**: you may use the course thread library (thread.h and thread-sync.h) — thread creation and reclamation, mutexes, semaphores, and condition variables — with whatever mechanism you like;
- **Thread layout**: threads must be allocated statically (say 4 workers) and carry out the computation; the library used by the judge is exactly the one in your lab code.

If you simply want to feel how text generation works, you may also head straight to the official repository, run the parallel parts as a black box, sense the generation quality and inference speed, and then come back to do it yourself.

### AIGC Policy: Do Not Consult llm.c

Pay special attention to the academic-integrity red line of this lab: **do not consult the implementation of llm.c**. Inspired by llama.cpp before the 2024 semester, jyy had long planned a "gpt-2.c" as the parallel-programming lab; unexpectedly, Andrej Karpathy personally built llm.c, parallelized with OpenMP. If you "peek" at how it parallelizes, the lab loses its point. The lab is not difficult; work on it independently and honor academic integrity.

The course AIGC policy applies here as elsewhere: parts unrelated to operating systems (say, performance-testing scripts, trace analysis) may lean on AI; but choosing what to parallelize, designing thread synchronization, and observing the speedup — the core of concurrent programming — must be done with your own hands. Before you start, reread the full AIGC policy in the official lab notes.

### Why There Is No In-Site Judging

This is one of the few "local labs" among the nine MiniLabs: the model file is about 500 MB and must be downloaded manually; the in-site judging sandbox cannot hold a file that large, so there is no in-site judged version — set up the environment on your machine and finish it locally. This does not change the nature of the lab: gpt.c compiles as a single file with no external library dependencies, so any UNIX environment that can compile C (bare-metal Linux/macOS, WSL, or a VM) will do. If you want the original lab on the official Online Judge (token issued to your Nanjing University email), follow the official repository's submission procedure.

### The Complete Local Workflow

Step one, fetch the framework:

```bash
git clone https://git.nju.edu.cn/jyy/os2026.git
cd os2026
git pull origin M6
```

Step two, download the model: fetch gpt2_124M.bin (about 500 MB) from the course share into the lab directory — the file is neither tracked by git nor uploaded anywhere.

Step three, get it running: build and run the gpt command-line tool; feed it a token sequence (integers) and it prints the plausible continuation. The framework also ships a Python script chat.py: type a sentence, it tokenizes and calls gpt to complete — yes, you are really using a text-generating large language model in an OS lab. In the classroom demo, the token sequence "31373 612" stands for the text "Ladies and", and the model indeed continued it into readable English. Even a model this small strains a single-threaded CPU implementation, let alone the GPT-3 that followed with 175 billion parameters — neural-network inference optimization is a deeply complex subject, and this lab takes only the first step of parallelization.

Step four, parallelize: rewrite gpt.c with the course thread library, profile to locate the hotspots, parallelize them one by one, until you approach linear speedup on 4 processors.

### How GPT-2 Works

The gpt.c source is the best teacher: it is a genuinely mathematically rigorous description of a neural network — PyTorch code is full of built-in operators whose implementations you do not fully understand, while C is semantically flat enough that you truly can understand all of it. The program is a machine: feed it a sequence of integers, it emits "the most likely next integer"; append the new integer and compute the next, over and over — that is autoregressive generation. The model knows no letters, only numbers; text is chopped into tokens (integer ids) before entering the model. The program runs in four steps (for further reading, Jay Alammar's illustrated essay The Illustrated GPT-2 and the textbook Understanding Deep Learning):

- **Table lookup into vectors**: each token is looked up into a floating-point vector (768 dimensions in this model), added to a per-position "position vector", yielding a representation that carries both word meaning and position — pure lookup and addition, very fast;
- **Through L identical processing blocks**: each block does two things. First, positions in the sequence "talk" to each other: a word's meaning depends on context (whether a "bank" is a bank or a riverbank depends on the surrounding words), so each position produces a query Q, a key K and a value V, matches its query against the keys at or before its own position, and adopts the corresponding values weighted by match strength — attention guarantees the model sees only the past, never the future, since it is predicting the future. Second, each position independently passes through a nonlinearity: expand, GELU activation, project back — that gives the model expressive power; without nonlinearity, stacking layers still collapses into one linear map. Residual connections and layer normalization wrap each part, letting information bypass blocks and keeping numbers from exploding or vanishing;
- **From vector back to integer**: after L blocks and one final normalization, the 768-dim vector is mapped by a matrix multiply into 50257 (vocabulary size) scores; softmax turns them into a probability distribution — each score is the plausibility of "the next token is this one";
- **Sample, then loop**: the program samples from the distribution (this implementation takes the token where the cumulative probability just crosses 0.5), appends the new integer, and repeats until enough tokens are generated.

From the systems view, the bottleneck of naive autoregressive inference is plain: every generated token re-runs a forward pass over the entire sequence, and the sequence keeps growing. All tensors are allocated by a single malloc; matrix products are naive triple loops; there are no external dependencies — the teaching implementation lays out, in the plainest way, what "predicting the next token" actually does, and equally plainly, where the parallelism is.

### Finding the Parallelism

Before any optimization, remember D. E. Knuth: Premature optimization is the root of all evil. "Premature" cuts both ways: do not optimize arbitrarily while implementing (the gains are often tiny and the readability damage large), and do not hack on code without measuring — off-the-cuff optimizations often do nothing. By the 80/20 rule, most time is spent in a small fraction of operations; optimizing code that takes one percent of the time to zero still buys you almost nothing.

So step one is always profiling: sample where the program spends time — dense sampling yields a per-function time profile — then parallelize those hotspots. Linux perf is a powerful analysis tool: part of the kernel and built on its performance-counter subsystem, it measures software events (function calls, execution time) as well as hardware events (CPU cycles, instructions, cache hits and misses), and traces context switches, system calls and page faults in real time — ideal for tuning and bottleneck hunting.

If you do not know how to start, begin from the classroom code: the producer-consumer problem. As taught in class, producer-consumer solves 99% of your parallel-programming problems — handing matrix tiles to workers and synchronizing "ready" and "done" with semaphores is one of its variants. The course returns to this in Lecture 18.

### Practical Tips

- gpt.c is a single file with zero external dependencies; reading it takes no machine-learning background, and the loops of vectorization and matrix products are the natural units of parallelism;
- allocate 4 workers statically — do not create and destroy threads on the inference path; the course thread library offers thread creation and reclamation, mutexes, semaphores and condition variables, take whatever fits;
- after touching each hotspot, rerun the completion with a fixed input and regression-test against the serial version's output; measure performance "excluding model loading", averaged over several runs, so loading time and machine jitter do not pollute the speedup;
- do not over-synchronize: dense barriers turn parallelism back into serialization; when the speedup stalls, count the synchronizations per inference round before blaming the parallelization itself.

### Summary

gpt.c is "parallelization you can watch": with behavior unchanged, turn every hotspot of the serial inference into multi-thread cooperation until the speedup hugs the processor count. It is also a reminder: for real neural-network training and inference systems, massively parallel SIMT processors such as GPUs have an enormous energy-efficiency edge over CPUs — the subject of Lectures 20 and 21. First make CPU parallelism solid on your own machine, then understand why GPUs are faster.

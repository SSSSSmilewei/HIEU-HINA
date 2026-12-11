> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 20 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 20: CPUs, GPUs, and the SIMT Programming Model

### 20.1 Parallelism Inside the CPU: A Carefully Maintained Illusion

The coroutines and event loops of the previous two lectures all run on the CPU, so let us first ask "what exactly is a CPU": a machine that relentlessly executes instructions — fetch, decode, execute, one after another. But "sequential execution" is a carefully maintained illusion — logic gates are parallel by nature, and every program is in fact a parallel program. A modern processor decodes several instructions per cycle and analyzes the data dependencies between them: two instructions that do not depend on each other, served by a multi-ported register file, can execute simultaneously; push further and the CPU has a built-in dynamic data-flow analyzer doing out-of-order issue with in-order commit. This is instruction-level parallelism (ILP). perf will tell you the IPC (instructions per cycle) any real program achieves — usually well above 1. A fun corroboration is the BogoMips field in /proc/cpuinfo: it counts how many idle loops the CPU runs per second, measuring precisely the throughput of the issue machinery.

The price of ILP is energy efficiency. Every toggling gate emits heat; the invisible "compiler" inside the CPU — instruction scheduling, register renaming, branch prediction — itself burns enormous energy. What that energy buys is "finish this computation as soon as possible", not "complete as much computation per unit time": the higher the frequency and the deeper the pipeline, the more is wasted. The faster it runs, the more it wastes, until the power wall: dynamic power roughly scales with capacitance times voltage squared times frequency, and cooling capacity caps performance — the industry calls this the Dark Silicon era: even where transistors still fit, we dare not light them all up at once.

### 20.2 SIMD: Amortizing the Cost of Instruction Scheduling

The number of gates that can toggle per unit area is finite — how do we squeeze out more performance per watt? The first idea: let one instruction process more data. The energy "wasted" on scheduling one instruction is roughly constant — the energy to do one addition is far less than the bookkeeping overhead of fetching, decoding, queueing, and data-flow analysis. If one instruction does many things at once, that fixed cost is spread across every piece of data.

This is SIMD (Single Instruction, Multiple Data): treat an extra-wide register as a packed container of smaller operands. Starting from Intel's MMX (the MultiMedia eXtension, packing 64-bit registers as four 16-bit integers), the registers kept widening: %mm (64-bit), %xmm (SSE), %ymm (AVX), %zmm (AVX-512, 512 bits); the data types grew from integers to float32 and float64, and the operations grew from add/sub to FMA (a*b+c in one instruction) and shuffle (the gather c[i]=a[b[i]]). In fact you have long been writing SIMD ideas in plain code — bitsets and popcount are the classics:

```c
inline int popcount(uint32_t x) {
    x = (x & 0x55555555) + ((x & 0xaaaaaaaa) >> 1);
    x = (x & 0x33333333) + ((x & 0xcccccccc) >> 2);
    x = (x & 0x0f0f0f0f) + ((x & 0xf0f0f0f0) >> 4);
    x = (x & 0x00ff00ff) + ((x & 0xff00ff00) >> 8);
    x = (x & 0x0000ffff) + (x >> 16);
    return x;
}
```

The masks and shifts pair up the 32 bits, add them, and fold the sums level by level — the same mask-and-shift runs on all bit lanes simultaneously, doing by hand what vector instructions do. But SIMD did not solve the whole problem: vector instructions still ride the CPU's dynamic pipeline, fighting ordinary instructions for cache and power, and AVX-512 already brushes the limit of heat density. A more radical attempt existed — VLIW (Very Long Instruction Word), letting the compiler statically schedule everything and eliminating the dynamic pipeline entirely — but it failed for general-purpose computing; amusingly, in today's LLM compilation stacks the idea of handing scheduling back to static compilers is stirring again. The second idea won instead: make the processor simple and buy performance with count — ARM's big.LITTLE and Intel's P-core/E-core all point this way. If "many small CPUs" work, can they be even smaller?

### 20.3 The Other Timeline: From Game Consoles to GPUs

Rewind to 1972, when the first home console, the Magnavox Odyssey, appeared: no sound, and the picture was just dots of light. By 1983 the NES ran on a 1.79 MHz MOS 6502 with an IPC of about 0.43, yet its screen had 256×240 — some 61 thousand pixels — in 64 colors at 60 frames per second: roughly ten thousand instructions per frame to paint the whole screen. The trick is that the CPU does not compute pixel by pixel; it maintains a "scene description": Tile ROM, Name Tables, and Attribute Tables built from 8×8 tiles, plus 64 sprites for the dynamic foreground, each carrying position, tile, and attribute bytes. A dedicated graphics chip, the PPU, paints every pixel in a "fixed loop": take the background color, take the sprite color, compose — doing exactly the same thing for every pixel. That is the ancestor of the GPU: the fixed-function pipeline.

The history since is the history of ever-richer scene descriptions: the 2D era pieced scenes together from textures; the 3D era extended the description to vertices, faces, textures, materials, lights, and cameras — the triangulation theorem promises that everything you see can be triangles, and 3D-space transforms become linear in 4D homogeneous coordinates; the pipeline went from fixed loops to programmable vertex shaders (bend the geometry — ripples on water, swaying hair) and fragment shaders (recolor the pixels — normal mapping "fools" the lighting at a distance). "Execute the same piece of code for a huge pile of things" — after a full circle, we are back to the very first lesson of concurrency. So people started hacking shaders into general computing, for example fast matrix multiplies on graphics hardware; NVIDIA simply promoted it into a real programming model:

```c
__device__ int *screen;

void T_kernel(int row, int col) {
    int color = f(row, col);  // arbitrary C/C++ code
    screen[row * 1920 + col] = color;
}

for (int row = 0; row < 1080; ++row) {
    for (int col = 0; col < 1920; ++col) {
        spawn(T_kernel, row, col);
    }
}
```

Launch over two million threads on the GPU, one per pixel, allowed to touch shared memory — congratulations, you have re-invented the CUDA programming model.

### 20.4 SIMT: One Program Counter for a Gang of Threads

Only on review does the brilliance show. In a multiprocessor, every CPU needs its own full fetch, decode, and execution units, each running its own program — yet what we want here is: two million threads executing exactly the same code! Could we keep just one fetch-decode unit and share it among a group of arithmetic units? That is SIMT (Single Instruction, Multiple Threads): one core manages many threads with a single program counter. The first CUDA-capable GPU — the GeForce 8800 of 2006 (G80, 65 nm) — arrived with 128 cores (a contemporary Intel desktop CPU had 2 cores and 4 threads), was the first GPU to support C, and used a scalar thread processor so programmers no longer hand-managed vector registers; in today's RTX 5080 the CUDA-core count has reached 10,752.

Single-step a SIMT program. Suppose the 32 threads (3,0)...(3,31) of pixel row 3 land on the same core: they form a warp sharing one instruction stream; row, col, and color live in their own registers, but fetch and decode happen only once:

```text
screen[3 * 1920 + 0] = color_0;
screen[3 * 1920 + 1] = color_1;
screen[3 * 1920 + 2] = color_2;
...
```

And something magical happens — these 32 tiny independent stores physically merge into one 128-byte write (memory coalescing). Threads in a warp always execute in lockstep: at a branch they go separate ways and a mask switches off the lanes that disagree with the current instruction; when the warp waits on memory, the streaming multiprocessor switches to other resident warps and fills the gap with someone else's threads. This also means CUDA is hard to write:

```c
map[row * 1920 + col] = t;
map[row + col * 1080] = t;  // equivalent indexing, drastically slower
```

Two perfectly equivalent indexings can perform worlds apart: the first walks a row contiguously and coalesces into wide transactions; the second strides down a column and shatters the accesses. The in-class benchmark renders the 25600×25600 Mandelbrot set — admittedly not CUDA-friendly: inside an iteration-count-unknown while loop, the slowest thread drags the whole warp. Measured results:

| Hardware | Render time | Power |
| --- | --- | --- |
| AMD Ryzen 5 9600X (CPU) | 25.1 s | 65 W |
| NVIDIA RTX 4060 Ti (GPU) | 6.1 s | 42 W |

Even on an "unfriendly" workload, the GPU wins with about a quarter of the time at lower power — that efficiency-per-watt edge is exactly why data centers were willing to rebuild their entire software stack around it. It is also a reminder: what GPUs are good at is masses of homogeneous numeric computation, not branchy business logic.

### 20.5 Takeaways

- Sequential execution on the CPU is an illusion; ILP spends enormous energy buying "finish sooner" — the power wall ended the endless growth of single-thread performance;
- SIMD processes multiple pieces of data per instruction, amortizing the fixed cost of scheduling; from MMX to AVX-512 the wider the register the thinner the amortization, yet vector instructions still jostle inside the CPU's pipeline;
- GPUs descended from the consoles' fixed-function pipelines; "execute the same code for a huge pile of things" is exactly where it meets the first lesson of concurrency;
- SIMT gives a gang of threads one program counter: lockstep execution, masks for divergence, memory coalescing as the dividend — fail to write coalesced accesses and you pay the tuition;
- The real deciding factor is performance per watt: with the same silicon area, simple cores can outnumber complex ones by one to two orders of magnitude.

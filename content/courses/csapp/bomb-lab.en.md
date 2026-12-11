> This page was written by the HINA Association based on the official CMU 15-213 lab handouts (csapp.cs.cmu.edu/3e/labs.html) for bilingual teaching on our platform; the labs belong to and are copyrighted by the original course staff, and are used only for non-commercial learning within our school.

## Bomb Defusal Guide: From Disassembly to Six Phases

Bomb Lab is the most famous 15-213 lab: you receive a 'bomb'—an executable containing six phases, phase_1 through phase_6. Each phase reads one line of your answer from standard input; a correct line advances to the next phase, a wrong one detonates the bomb instantly (printing BOOM!!!). The goal is to use reverse-engineering tools to work out what each phase expects and defuse all six. It is the practical exam for Lectures 5–8 (machine-level programming): you are not writing assembly, you are reading it—exactly what systems programmers do every day when debugging someone else's binary.

This site does not distribute bombs: official bombs are generated as a unique copy per student and report to CMU's scoring server. The on-site substitute is to treat this page as the methods course and work through the accompanying code-reading exercises; if you have a Linux machine at home, download the official self-study distribution (see this item's resources) and defuse a real bomb yourself. The six-phase walkthrough below follows the classic structure of the official self-study bomb; your own copy will differ in the concrete constants, but what to look for first is identical in every phase.

### 1. What Exactly Is a Bomb

Unpacking `bomb.tar` yields two things: the executable `bomb`, and a `bomb.c` that contains only comments (no answers—just copyright and rules). Run `./bomb` and it prints a short banner, then walks through the six phases one by one, reading one line from stdin per phase. The verdict is issued inside each `phase_N` function; a wrong line calls `explode_bomb`, which prints BOOM!!! and terminates. A fully defused bomb (all six lines correct) prints a success message.

The official scoring rule (for enrolled students) deducts 1/4 point per explosion, capped at 20 points, with full credit for a clean defusal—so blind guessing is a strategically bad move; the grading exists precisely to force you to read the code before answering. You can feed input interactively line by line, or put all answers in a file and run `./bomb answer.txt`, which consumes the file line by line as each phase's input. That is the standard way to verify a complete answer set.

One more anti-defusal design detail worth knowing: a hidden `<phase_defuse>` stub records which phases you have already defused; when the earlier lines of your answer file are verified-correct, rerunning the bomb sails through those phases without re-detonating. Build the habit of only appending to answer.txt, never churning earlier lines.

### 2. How to Do This Lab on This Site

The lab item on this site has no detonating bomb; we substitute 'learn the method, drill the reading':

- Work through Sections 3 to 5 of this page: the toolchain, the general workflow, and the 'what to look for first' checklist for every phase.
- Finish the accompanying exercises under this lab item: you get real disassembly fragments and must determine what the code compares and what input it expects—the exact same muscle used in bomb defusal.
- With a local Linux setup: download the official self-study `bomb.tar` from the item resources and defuse a real bomb; the methodology on this page applies unchanged, only the constants differ.
- Afterward, reread the original `bomblab.pdf` (in English) to check whether you truly understand the teaching intent behind each design.

To be explicit: this page deliberately contains no answers for any particular bomb—strings, coefficients, and jump tables differ across bombs, so copying answers is both useless and against the point of the lab. What you should take away is a reusable code-reading process.

### 3. The Toolchain: Three Essentials

First, `objdump -d`: dump the entire bomb's disassembly to a file and read it through once for the big picture. Before diving in, you can already pick out the symbols main, the six phase_N functions, explode_bomb, and phase_defuse—that is the entire cast.

```bash
tar xf bomb.tar            # unpack: bomb (executable) + bomb.c (comments only)
./bomb                     # interactive mode: one line per phase
./bomb answer.txt          # feed all six answers from a file
objdump -d bomb > bomb.asm # full disassembly, saved for reading
```

Second, `gdb`: the interactive debugger and your main weapon. Where static reading fails, run the program, stop at a breakpoint, and inspect what is actually in the registers and memory. The frequently used commands:

| Command | What it does |
| --- | --- |
| `gdb ./bomb` | Load the bomb under gdb |
| `b phase_2` | Break at the entry of phase_2 |
| `run answer.txt` | Run with the answer file, stop at the breakpoint |
| `x/s $rdi` | Print the string at the address in rdi |
| `x/s 0x402400` | Inspect a string constant by address directly |
| `x/6dw $rsp` | Print 6 ints on the stack in decimal |
| `x/8gx 0x4024a0` | Print 8 64-bit words in hex (jump tables, list pointers) |
| `info registers` | Show all registers |
| `ni` / `si` | Step one instruction (si steps into calls) |
| `disassemble` | Disassemble the current function |
| `print $eax` | Show a single register's value |

Third, `answer.txt`: the answer file, one line per phase, in order from phase 1 to phase 6. Inside gdb, `run answer.txt` works the same way—phases before your breakpoint pass automatically, so you are always debugging only the phase you care about.

### 4. The Universal Defusal Workflow

Whatever the phase, run the same pipeline. Drill it into muscle memory and the six phases become six repetitions:

1. Locate the current `phase_N` in `bomb.asm`, read its assembly, and first figure out what it reads and what it compares.
2. Determine the input shape: `strings_not_equal` means a sentence; `sscanf` or `read_six_numbers` means numbers—check the format string for how many.
3. Follow the data flow and write 'what the input must satisfy' as a mathematical relation—the comparison targets are usually immediates or constants in .rodata.
4. Solve the relation to get candidate answers; substitute back on paper to verify every comparison.
5. Verify in gdb: set a breakpoint at phase_N, `run answer.txt`, single-step and watch which way each conditional branch goes, confirming your reading.
6. Once confident, write the answer into the matching line of answer.txt and move to the next phase.

About explosions: official scoring deducts per explosion, so the principle is 'read first, guess never; verify instead of guessing'. Repeatedly running a candidate in gdb causes no explosion (nothing wrong was entered); interactive trial-and-error is what costs points. The on-site exercises carry no explosion penalty, but keep the good habit when a real bomb is under your hands.

### 5. How to Read the Assembly

Before the phase walkthrough, tune the act of 'reading' itself. `objdump -d` emits AT&T syntax by default: operands are 'source first, destination second', registers carry a `%` prefix and immediates a `$` prefix—`mov $0x8,%eax` means 'load 8 into eax', not the other way. Also note the bomb's symbol table is not stripped, so function names (phase_1, func4, node1, ...) survive intact, which is itself the biggest hint; a stripped binary would force you to reconstruct function boundaries and the call graph first.

| Idiom | Meaning |
| --- | --- |
| `mov $0x8,%eax` | Load the immediate 8 into eax |
| `mov (%rax),%ecx` | Load the memory pointed to by rax (indirect access) |
| `lea 0x20(%rsp),%rdi` | Compute the address `rsp+0x20` without touching memory—usually to pass a pointer |
| `xor %eax,%eax` | Fastest way to zero a register |
| `movzbl` / `movsbl` | Byte load, zero-extended / sign-extended |
| `cmp` / `test` + `j*` | Compare then conditional jump; `test` checks bitwise-AND against zero |
| `call` / `ret` | Call and return (return address pushed/popped on the stack) |
| `cmovne %rsi,%rax` | Conditional move—branches are not the only way programs choose |

Pin the argument registers on your cheat sheet too: on x86-64 the first six integer arguments travel in `%rdi %rsi %rdx %rcx %r8 %r9`, return values come back in `%rax`, and the callee-saved set is `%rbx %rbp %r12`–`%r15`—the bomb's loop counters almost always live in those callee-saved registers precisely because they survive function calls. When hunting a loop, watch `%rbx` and `%r12` first.

One final habit: keep a private copy of `bomb.asm` and annotate the lines of each phase_N with your translated pseudocode. Half of bomb defusal is spent on 'translation'; writing it down means you never re-derive it from scratch on the second pass.

### 6. Phase-by-Phase Methodology

The six phases of the official self-study bomb each test one assembly pattern, with difficulty climbing. For each phase below you get two things: what the assembly looks like (methodology), and a 'what to find first' checklist. The concrete constants come from your own bomb.

#### 6.1 Phase 1: The String Comparison

This phase is essentially a single call: it compares your input against a string hidden in .rodata. The assembly shows a call to `strings_not_equal`, and right before it the program loads 'the address of that string' into the second argument register via `mov $0x……,%esi` or `lea 0x……(%rip),%rsi`. That immediate is the key: `x/s` the address in gdb and the answer prints itself.

- Confirm the callee is `strings_not_equal` (input shape: one sentence).
- Find the immediate loaded into `%esi`/`%rsi`, or the target of the `lea`.
- `x/s` the string; spaces, punctuation, and capitalization must match exactly.
- Check that nothing else is tested (phase 1 is usually just this).

#### 6.2 Phase 2: Six Numbers and a Pattern

This phase calls `read_six_numbers`, which uses `sscanf` with a format string to split the line into six integers stored in an on-stack array (typically `%rsp+0x0` through `%rsp+0x14`). Then comes a small loop: starting from the second element it checks a relation between neighboring entries—a common shape is 'each element equals the previous times (or plus) some immediate'. Find the comparison and the coefficient immediate in the loop, then compute all six numbers starting from the first element (often compared on its own).

- `x/s` the sscanf format string to confirm: 6 integers, and what separators.
- Locate the stack array: the loop addresses it as `%rsp` plus small offsets (`0x0`, `0x4`, `0x8`, …).
- Read the loop bound (the counter register being compared) and the relation between adjacent elements.
- The first element is compared separately, outside the loop—it is usually the seed.
- In gdb, `x/6dw $rsp` shows your six numbers laid out on the stack; verify the relation one by one.

#### 6.3 Phase 3: The Switch Jump Table

This phase also uses `sscanf`, but the first input number indexes a jump table (the compiled form of a switch). The assembly signature: a `cmp` against an upper bound (say, at most 7), then `jmp *0x……(,%rax,8)`—an indirect jump through 8-byte table entries. The table sits in .rodata; `x/8gx` reveals a list of code addresses, one per case. Inside a case there is usually a single `cmp` checking the second input number. Picking the branch with the shortest jump target and solving backwards for the two inputs is the cheapest route.

- First `x/s` the format string: two integers, or 'number, character, number' in some versions.
- Confirm the switch upper-bound check (`cmp` immediate, conditional jump to the explosion).
- Find the base of `jmp *(base,index,8)` and print the table with `x/8gx`.
- Pick a case, read its comparisons on the second/third inputs, and solve backwards for concrete values.
- Remember: any input satisfying some case is legal; the answer is not unique.

#### 6.4 Phase 4: The Recursive Function

This phase has you negotiate with a recursive function called `func4`. Recognition points: the function calls itself (the call target is its own address), it has a base case (returns a constant for arguments below 2) and a recursive step (calls itself twice on shrunk arguments—classically Fibonacci-style f(n) = f(n-1) + f(n-2), or a halving 'binary search' structure). Your input parameter feeds func4, and the program requires the return value to equal some immediate. No need to gnaw the assembly raw: from gdb, call `print (int)func4(3)` with small arguments to probe the input-output table, then work backwards to the required parameter.

- Pin down `func4`'s base case and recurrence, and write down its mathematical form.
- See which recursion it is: two self-calls (Fibonacci-style) or one halving call (binary-search style).
- Probe with `print (int)func4(n)` in gdb to confirm your formula.
- Watch for an input-range check (`cmp` upper bound) in the caller—both conditions must hold together.
- There is often a second input compared outside func4; do not miss it.

#### 6.5 Phase 5: The Table Lookup

This phase takes each character of your input, masks off its low 4 bits (typically with `0xf`), uses that as an index into a 16-entry byte table, and concatenates the looked-up bytes into a target string that is finally compared against a constant. Solve it backwards: first `x/s` the target string, then `x/16bx` the lookup table, and for each target byte find its index in the table—that index is the low-4-bit constraint on the corresponding input character. Note that one low-4-bits value maps to many ASCII characters (same low nibble, free high nibble); some bombs additionally require the whole word to exist in a built-in dictionary, in which case you must pick candidates that spell a real English word.

- Confirm the mask: something like `and $0xf,%al` (versions with 5 bits and a 64-entry table exist).
- Find the table base and print all entries with `x/16bx`; find and print the target string with `x/s`.
- Reverse-look-up the index for each target byte, giving the low-nibble constraint per input character.
- Check for a dictionary validation beyond `strings_not_equal` (every extra `call` is an extra constraint).
- Verify character by character: the answer length must match the target string.

#### 6.6 Phase 6: The Linked-List Sort

The finale. The program contains 6 linked-list nodes (a struct: a 4-byte value plus an 8-byte next pointer), and your input is six distinct integers from 1 to 6, meaning 'arrange the list into the order you specify by value'. The assembly has two parts: the first validates that the input is a permutation of 1..6 (a double loop comparing every pair); the second relinks the nodes in your indexed order and then walks the chain checking that values increase (or decrease). The unlocking move: from gdb, start at the head node and walk with `x/2gx` per node (glancing at value and next), copy down the 6 values, sort them, and the answer is 'each sorted node's original position in the list'.

- Find the list head: a `lea`/`mov` loading some address (usually near node1) into a register.
- Confirm the node layout: value at offset 0, next at offset 8; one node per `x/2gx` glance.
- Follow next pointers and copy down all 6 values.
- Read the comparison direction in the second loop (`jl` ascending / `jg` descending).
- The answer is each node's original index (a permutation of 1..6), not the values themselves.

### 7. Common Sticking Points

- Signed vs. unsigned jumps: `jg`/`jl` compare signed, `ja`/`jb` unsigned; misreading the direction yields a completely wrong relation.
- Immediates vs. addresses: `mov $0x402400,%esi` passes the address value itself; for the content use `x/s 0x402400`. `lea` takes an address; both forms appear.
- The idiomatic x86-64 way to reference a constant is `lea 0x……(%rip),%rdi` (position-independent code); don't hunt only for `mov $imm`.
- Endianness: gdb's hex output is already little-endian-interpreted—copy answers as displayed; only hand-built byte sequences need byte reversal.
- Running `run answer.txt` in gdb before restoring earlier phases' verified answers needlessly detonates the bomb.
- `sscanf`'s return value is checked (too few parsed fields explodes), so a 'two numbers' phase will not accept one.
- Jump-table entries are 8-byte addresses—inspect with `x/8gx`; dumping them as raw bytes reads crooked.
- In phase 6, next pointers are 8 bytes—use `x/gx`; `x/dw` would split a pointer into two integers.
- Separators in answers must match the sscanf format string—one space more or fewer may fail to split six numbers.
- Off-by-one in loop bounds: `cmp $0x5` paired with `jle` means 6 iterations; count carefully.

### 8. Self-Check Checklist

- answer.txt holds all six lines in order; `./bomb answer.txt` runs through cleanly with zero BOOM.
- For every phase you can explain on paper to a classmate 'what the program reads and what it compares'—if not, go reread that phase's assembly.
- At least one or two phases were verified by single-stepping in gdb, not by static inference alone.
- Every explosion you caused has a known exact cause (which relation failed); nothing was brute-forced by luck.
- You annotated the key lines of every phase_N in your copy of bomb.asm.
- In review, you can name the skill each phase drills (calling conventions; arrays and loops; jump tables; recursion; table lookup; structs and linked lists).

The official writeup `bomblab.pdf` and the self-study `bomb.tar` are in this lab item's resources. The accompanying exercises live in this item's assignment page—they do not explode, but you still cannot pass them without reading the disassembly.

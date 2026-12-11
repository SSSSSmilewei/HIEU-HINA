> This page was written by the HINA Association based on the official CMU 15-213 lab handouts (csapp.cs.cmu.edu/3e/labs.html) for bilingual teaching on our platform; the labs belong to and are copyrighted by the original course staff, and are used only for non-commercial learning within our school.

## Attack Guide: RTARGET, Stack Defenses, and ROP

Attack Lab is the sequel to Bomb Lab, with the roles reversed: you read assembly not to 'understand the program' but to 'attack it'. You get two targets: CTARGET (an old-school system with an executable stack) and RTARGET (a modern system with a non-executable stack and randomized stack addresses), five phases in total. Using a buffer-overflow bug, you hijack control flow into functions of the lab's choosing (touch1, touch2, touch3), gaining hands-on experience with the two core attack techniques: code injection and ROP. It accompanies Lecture 9 (buffer overflow).

This site does not host the targets: both binaries require the lab's build scripts on your own machine. This page follows the official writeup's structure and covers the attack principles, the toolchain, per-phase idea checklists, and debugging experience—after reading it you can go hands-on the moment you have the targets locally; without an environment it still works as a deep-dive companion to Lecture 9. This page deliberately contains no usable answer bytes for any specific target.

### 1. Background and Rules

Both targets share the same vulnerable function: `getbuf` allocates a small buffer (40 bytes in the classic build) and reads one line into it with `Gets`—and `Gets` performs no bounds check, so overflowing bytes march up the stack and overwrite the saved return address of the current frame. The function `test` calls `getbuf`; normally it returns and prints a line, but your job is to turn that 'normal return' into a jump into one of the touch functions. Reaching the right touch with the right argument clears the phase; anything else ends with a failure message.

Each phase also requires your personal random value—the cookie—to take part in the attack (it is the argument to touch2 and touch3); the handout provides `make cookie` to produce it. Attack inputs are not plain text: `hex2raw` converts your ASCII hex file into a raw byte stream for the target. With `-q` (quiet mode) the target does not report to CMU's server—always run locally with `-q`.

The five phases map out as follows—where they run and which function they target, then which weapon applies and where the difficulty sits:

| Phase | Target | Technique | Key difficulty |
| --- | --- | --- | --- |
| Phase 1, touch1 | CTARGET | Overwrite the return address | Counting bytes from buffer to the return slot |
| Phase 2, touch2 | CTARGET | Code injection + argument | Machine code avoiding 0a; loading the cookie into `%rdi` |
| Phase 3, touch3 | CTARGET | Injection + string on the stack | String must sit outside the `hexmatch` wipe zone |
| Phase 4 (into touch2) | RTARGET | ROP chain + `pop %rdi` gadget | Little-endian addresses; exact chain slots |
| Phase 5 (into touch3) | RTARGET | ROP chain + `%rsp`-relative address | Computing the string address from `%rsp`; 16-byte alignment |

The difference between the two targets is the whole pedagogical point: CTARGET emulates an ancient system—an executable stack and a fixed stack address (identical every run)—so you can place machine-code bytes on the stack and point the return address at them. RTARGET emulates a modern system: the stack is non-executable (the NX bit) and stack addresses are randomized (ASLR) on every run, so code injection is off the table and only ROP (return-oriented programming) remains—chaining existing, `ret`-terminated instruction snippets (gadgets) from the program into a 'necklace' using addresses you place on the stack.

This arms-race history explains why the lab ships two targets. In the late 1990s 'overflow the stack, inject code' was the dominant attack: stuff machine code into a buffer, rewrite the return address, done. Defenders counterattacked along three lines—stack canaries (a sentinel value checked before return), the non-executable stack (the NX bit: stack bytes are data, never code), and address-space randomization (ASLR: stack addresses change every run). This lab's CTARGET is the defenseless ancient era; RTARGET models NX plus stack randomization simultaneously—forcing you to invent ROP, which is exactly what real-world attackers did after the mid-2000s. The canary defense is deliberately absent so you can focus purely on control flow.

### 2. Preparation and Building the Byte Sequence

After unpacking, run `make` first (it builds the targets and `hex2raw`), then pin down your target's constants: `make cookie` for your 8-hex-digit cookie; disassemble to read the buffer size in `getbuf` and the addresses of the touch functions; for CTARGET also find where your injected bytes will land on the stack. The usual commands:

```bash
make                        # build ctarget, rtarget, hex2raw
make cookie                 # print your personal cookie
objdump -d ctarget > ctarget.asm
objdump -d rtarget > rtarget.asm
./hex2raw < phase1.txt > raw1.txt   # ASCII hex -> raw bytes
./ctarget -q < raw1.txt             # quiet mode: no report to server
```

Probe the constants with gdb: under `gdb ./ctarget`, break just after the `Gets` call inside `getbuf` (e.g., `b *getbuf+39`; trust your own disassembly for the offset), run to it, and `print $rsp`—your injected bytes land right around there; `x/48bx $rsp` shows which stack slots your last input actually occupies. The same applies to RTARGET, except its stack address changes every run, so the concrete value is worthless—what matters is the concept of the offset itself.

The answer file is ASCII hex: two characters per byte (`48 c7 c7 ……`), line breaks and spaces allowed. Three iron laws: first, input is read line by line, so no byte may be `0a` (newline)—any 0a inside your injected code, addresses, or cookie forces a rewrite; second, x86-64 is little-endian, so an 8-byte address stored on the stack goes low byte first; third, the sequence must be exact to the byte—generate it with a script, never by hand:

```bash
python3 -c 'print("90"*40 + ADDRESS_LITTLE_ENDIAN)' > phase1.txt
# "90" is the NOP opcode; ADDRESS_LITTLE_ENDIAN = 8 hex bytes of the
# target address written low byte first, e.g. for 0x5561ca78: 78 ca 61 55
```

The final `hex2raw` conversion is mandatory—forgetting it and feeding the ASCII text straight to the target is the number-one rookie crash.

### 3. CTARGET: The Three Code-Injection Phases

#### 3.1 touch1: Redirect the Return Address to touch1

Phase 1 only needs control flow: read the buffer size N from `getbuf` in `ctarget.asm` (a 40-byte buffer means N+8 filler bytes before the saved return address—there are 8 bytes of saved state above the buffer), find touch1's entry address, and lay out the sequence: N+8 filler bytes followed by touch1's address in little-endian. Once the saved return address is overwritten, `getbuf`'s `ret` jumps straight into touch1. Filling with NOP (`90`) is safest—a landing anywhere on the sled slides to the target.

- Read the line `lea -0x28(%rsp),%rdi` in `getbuf` from the disassembly to compute the actual buffer size.
- Count precisely the bytes from buffer top to the saved-return-address slot (including saved `%rbp`-style state—don't blindly assume 40+8).
- Copy touch1's address from the symbol table and convert to little-endian.
- Nothing but filler and the address belongs in the answer—no `0a` byte allowed.

#### 3.2 touch2: Inject Code and Pass the Cookie

touch2 checks that the first argument `%rdi` equals your cookie. Jumping there is not enough—you must load the cookie into `%rdi` first. The injection play: place a few machine-code bytes in the buffer, aim the overwritten return address at them; the snippet loads the cookie into `%rdi`, pushes touch2's address (or places it in a register and uses `push`/`jmp`), then `ret`s or jumps into touch2. The most reliable pipeline is: write an assembly source → assemble it → `objdump -d` it to get the bytes → transcribe the hex into the answer. Sketch (placeholders, not a submittable answer):

```asm
mov  $COOKIE, %rdi      # load your personal cookie into %rdi
push $TOUCH2             # push the entry address of touch2
ret                      # 'return' into touch2
```

- Find where the injected code lands: breakpoint after `Gets` in gdb on CTARGET, `print $rsp`, and the code's address is the buffer start (or any point on the NOP sled).
- If a `0a` byte sneaks into the machine code, reorder instructions or use an equivalent encoding.
- The overwritten return address must point at 'the start of your code', not remain where it was.
- touch2 compares the full 64 bits; one digit wrong in the cookie fails the phase.

#### 3.3 touch3: Pass the Address of a String

touch3 demands the address of a string (the hex form of your cookie). The tricky part is placement: touch3 internally calls `hexmatch`, which grabs a large chunk of stack and wipes out whatever sits in your buffer region—so the string must live somewhere the wipe cannot reach, typically above the return address slot (the tail of your answer bytes). As in touch2, inject a small snippet that loads 'the string's address' into `%rdi` before jumping to touch3. The string bytes themselves (ASCII of the cookie) must avoid `0a`, and remember to terminate with a `00` byte.

- Draw the stack layout on paper first: buffer, return address, string—each in its slot.
- The string's address = its position in the answer converted back into a stack address (buffer start + offset).
- Check how much stack `hexmatch` grabs (look at its `sub $…,%rsp`) to make sure your string sits above the wipe zone.
- The answer's total length covers through the terminating `00` of the string—not one byte short.

### 4. RTARGET: The Two ROP Phases

On RTARGET code injection is dead: the stack is non-executable (executing your bytes faults immediately) and stack addresses are randomized each run (you never know where they land). The ROP idea is 'don't inject code—borrow it': the program already contains countless short instruction snippets ending in `ret` (gadgets). Lay several gadget addresses on the stack in execution order; after `getbuf`'s `ret` pops the first gadget address, the gadget's trailing `ret` pops the next—control flow runs down the chain like beads on the `ret` string. The rules require every gadget to come from the farm region of the target (between `start_farm` and `end_farm`)—the official 'legal parts bin' set aside for teaching.

The gadget-hunting procedure: `objdump -d rtarget > rtarget.asm`, search the farm region for every `ret` (opcode `c3`), and walk backwards from each `ret` to see whether the preceding bytes decode into something useful—the key insight: instruction boundaries do not have to be aligned! Decoding can begin at any byte of a gadget sequence, so mid-stream bytes of 'garbage' may decode into exactly `pop %rdi` (`5f`) followed by `c3`. For instance, if some line of the disassembly reads `…… 5f c3 ……`, then decoding from the 5f yields a perfect pop-then-ret gadget.

#### 4.1 RTARGET Phase 4: ROP into touch2

The goal matches CTARGET's touch2: load the cookie into `%rdi` and enter touch2—but this time only with farm gadgets. The minimal chain needs just one `pop %rdi; ret` gadget: the stack holds gadget address → cookie → touch2 address. When `getbuf` returns, `ret` pops the gadget; the `pop` consumes the cookie into `%rdi`; the gadget's `ret` then pops touch2's address and jumps. Before coding, confirm three things: which gadgets your farm offers, how many padding slots your chain needs, and that every address comes from RTARGET (CTARGET's addresses are worthless here).

- Comb the farm for `pop %rdi`-style gadgets (also consider whether a `mov`/`pop` combination achieves the same in two steps).
- Draw the stack diagram: how many filler bytes separate the buffer top from the first gadget address.
- The chain ends with touch2's address, not the address of a `ret` instruction.
- The cookie is data consumed by the `pop`; it sits in the stack slot right after the gadget address.

#### 4.2 RTARGET Phase 5: A String on the Stack

The final boss: touch3 needs a string's address, but stack randomization means you cannot hardcode 'where the string is'. The way out is to compute the string's position relative to `%rsp`: the farm supplies gadget combinations that move `%rsp`-derived values into registers and onward as arguments (`mov %rsp,%rax`, `mov %rax,%rdi`, `pop %rax` plus arithmetic, and so on), letting you compute 'where the string actually lands' into `%rdi` at runtime—the string itself sits as plain data in a stack slot at the end of the chain, its address = `%rsp` at chain entry plus a known offset. Two extra traps: first, instruction alignment—touch functions issue SSE instructions demanding 16-byte alignment, and a chain off by 8 bytes dies with a `movaps` fault; fixing it is as easy as inserting one bare `ret` gadget (pop-and-return only) as padding; second, every byte of the whole chain still avoids `0a`.

- Count the chain first: where `%rsp` points on entry, how many slots each gadget pops—so the string's landing offset is a known constant.
- Assemble a 'read %rsp → relay register → %rdi' three-step combination from the farm; more than one assembly works.
- Check `movaps`'s position in touch3's disassembly and whether your chain enters 16-byte aligned; if not, pad with a bare `ret`.
- The string data is part of the chain: its slot must come after all gadget addresses and must not be consumed by any later pop.

Why must a gadget end in `ret`? Because the 'engine' of a ROP chain is a single instruction: `ret` (pop and jump). Without a `ret`, no baton can be passed to the next gadget; conversely, any instruction sequence ending in `ret`—even a single instruction, even one decoded from an odd boundary—works as a part. Once this clicks, gadget hunting reduces to two kinds of bytes: the useful prefix, and the `c3`.

### 5. Why It Crashes

- A stray `0a` in the byte sequence: `Gets` reads by line, hits 0a, and truncates—everything after it never takes effect.
- Big-endian addresses: x86-64 is little-endian; an 8-byte address must go low byte first or control jumps into the void.
- Filler length off by 8 bytes: too short never reaches the return-address slot; too long overwrites the next slot.
- Forgetting `hex2raw` and feeding the ASCII text straight to the target.
- Forgetting `-q`: the target cannot reach the scoring server and exits at once.
- A mis-copied cookie (CTARGET and RTARGET share the cookie, but their addresses are not interchangeable).
- A ROP chain containing addresses outside the farm, or addresses borrowed from CTARGET.
- The alignment trap: entering a touch function with the stack not 16-byte aligned faults on `movaps`—pad with one `ret` gadget.
- Injected bytes disagreeing with the source: hand-copied machine code typos; always transcribe via `objdump -d`, never assemble by hand.
- A gadget chosen at an ambiguous decode point: the bytes you read as one instruction decode as another—trust the actual disassembly.

### 6. Self-Check Checklist

- You can draw the stack layout of both targets and point at the return-address slot and the wipe zone.
- You can explain which defense (NX, randomization) blocks which attack, and why ROP walks between them.
- Every answer file is generated by a script; `hex2raw` conversion and `-q` are never skipped.
- You can walk your own ROP chain slot by slot: 'where %rsp is now, what instruction runs next'.
- On a crash you read the target's last output line (often the reason) before touching the bytes; never retry blindly more than once.
- The answer bytes are verified free of `0a`, big-endian addresses, and any CTARGET address inside RTARGET chains.

A necessary boundary note: the targets here are teaching binaries built by the course staff with the bug planted deliberately; performing the same operations against real-world software without authorization is illegal in any setting. The value of this skill is defensive—only by knowing how attackers use the stack layout will you check lengths proactively and appreciate what each layer of compiler and OS defense actually blocks.

The official writeup `attacklab.pdf` and the release notes are in this lab item's resources. Strongly consider finishing all three CTARGET phases locally before touching ROP—the first builds your stack intuition, and the second merely swaps 'writing code' for 'snapping blocks together'.

> These lecture notes were written by the Haina Association (INAA) based on the official CMU 15-213/18-213 Fall 2015 slides and the textbook *Computer Systems: A Programmer's Perspective* (3rd edition) for bilingual instruction on this site; concepts and examples are the property of the original course staff and textbook authors, and are used for non-commercial study within our school only.

## Lecture 9: Machine-Level Programming V: Advanced Topics and Buffer Overflow

The spine of machine-level programming (data movement, arithmetic, control, procedures, data layout) is complete; this lecture wraps up with two advanced topics. First, pointers go back under the machine-level microscope — what they really are, and why out-of-bounds writes are silent. Second, riding directly on that fact, we head into security: the moment a stack buffer can be written past its end, the return address lies exposed to an attacker, and the whole evolutionary chain of "attack, defense, counter-attack" unfolds. gets and worms, canaries and non-executable stacks, ROP and data-driven attacks — this lecture covers the key turning points of that history in one pass. Every assembly fragment and experimental observation was reproduced and checked with gcc on this machine; the "out-of-bounds write clobbers the neighbor variable" experiment can be re-run by hand.

### The Machine-Level View of Pointers

Strip away the abstraction and a pointer is exactly two things: a memory address, plus a type that interprets it. The address is a 64-bit unsigned number (8 bytes on x86-64); the type decides how many bytes a dereference reads, how they are encoded, and what step pointer arithmetic takes. Lecture 8 pushed "type determines step" to its limit with D(Rb,Ri,s); what this lecture pins down is the more primitive fact: at machine level there is no such thing as a "legal range".

The compiler emits no bounds check whatsoever. a[i] is just the one address computation "value of a + i×sizeof(T)", whatever i happens to be:

```asm
oob:                        # void oob(long i) { int a[3]; ... a[i] = 17; }
    subq    $40, %rsp
    movq    %rdi, 8(%rsp)   # spill i
    movl    $99, 28(%rsp)   # int j = 99
    movq    8(%rsp), %rax
    movl    $17, 16(%rsp,%rax,4)   # a[i] = 17: no check, any i is accepted
    movl    28(%rsp), %eax  # read j back
    ...
```

In this real -O0 output, a sits at 16(%rsp) and j at 28(%rsp), directly adjacent. Do the arithmetic: a[3] lands at 16 + 3×4 = 28 — exactly on j. The consequence of "one element out of bounds" is overwriting a neighboring variable. Measured on this machine:

```bash
$ cat oob_run.c
int main(void) {
    int a[3];
    int j = 99;
    a[3] = 17;   /* out of bounds: one slot past the end */
    printf("j = %d\n", j);
    return 0;
}
$ gcc -O0 oob_run.c && ./a.out
j = 17
```

j started at 99 and prints as 17 — a program that never assigned 17 to j outputs 17. That is the full horror of the out-of-bounds write: no error, no crash, no log; the program smiles and keeps running on corrupted data. A negative index (index underflow) works the same way: a[-1] merely moves 4 bytes down, landing on whoever lives below the array in the stack frame. C delegates all boundary responsibility to the programmer; the machine just does the addition.

### Buffer Overflow: The Mechanism

Move an out-of-bounds write into a stack frame, and the matter escalates from "silent logic bug" to "weaponizable vulnerability". The canonical culprit is the C standard library function gets: it reads from standard input up to the newline — as many bytes as arrive — and stuffs them all into the small array the caller provided; how large the destination buffer is, it never asks. An entire generation of security vulnerabilities dates from it (modern C has removed gets, which makes it the cleanest teaching example):

```c
void echo(void)
{
    char buf[4];
    gets(buf);
    puts(buf);
}
```

gcc -O0 (real output on this machine):

```asm
echo:
    subq    $24, %rsp       # 24-byte frame: 16 usable + 8 for alignment
    leaq    12(%rsp), %rax
    movq    %rax, %rdi      # rdi = &buf
    call    gets            # reads as many bytes as the user types
    leaq    12(%rsp), %rax
    movq    %rax, %rdi
    call    puts
    addq    $24, %rsp
    ret
```

Draw the stack frame (addresses decrease downward):

```text
%rsp+24  ┌──────────────────────┐  saved return address (pushed by call)
%rsp+16  │ padding (unused)      │  ← overwriting these 8 bytes changes
%rsp+12  │ buf[4]  (echo's)      │    nothing; 16 bytes are harmless
%rsp+0   └──────────────────────┘
```

buf is only 4 bytes, but gets fills every input byte into buf in order and keeps writing upward past the end. Against this layout: the first 12 input bytes land in buf and the padding, harmlessly; from the 13th byte on, the writes hit the return address, and by the 20th byte the entire return address has been replaced. The ret instruction then pops the new address and jumps without a flicker of suspicion — the attacker is now directing the CPU.

Where does the attacker jump? The classic injected-code attack packs "malicious code + a new return address" into ordinary input: the code portion is a carefully built byte sequence of machine instructions (say, a tiny snippet that invokes execve to spawn a shell), laid out inside the buffer; at the end sits an address pointing back at that code. gets writes the whole string onto the stack in one stroke, ret jumps into the buffer, and the CPU starts executing the instructions the attacker left there.

```text
             bytes of the attack string written into buf and beyond
             ┌─────────────────────────────────────────────┐
             │ [ injected code ] [ padding ] [ addr of buf ]│
             └─────────────────────────────────────────────┘
                                     └── ret jumps here: into buf
```

"Inject code, and point the return address at it" — that is the complete anatomy of the mass exploits of 1998–2010. Its power comes from the collapse, at that moment, of the boundary between data and instructions: the bytes on the stack are both the input and the program.

The practical consequences entered history. The 1988 Morris worm abused a gets-style flaw in fingerd to infect roughly ten percent of the then-Internet (about six thousand hosts), giving birth to CERT; the 2001 Code Red worm used a buffer overflow in an IIS indexing component to infect over three hundred thousand servers within a day. Neither carried a single file — just a piece of input that crossed the network and copied itself: the best footnote to "data is program".

### Defense 1: The Stack Canary (Stack Protector)

The first line of defense laid down by default in modern toolchains is a "canary" buried between the buffer and the return address — an 8-byte value randomly generated each time the process starts. The function prologue stores it at the top edge of the buffer area; the epilogue verifies it before ret: if the value changed, something wrote past the buffer, and the program aborts immediately. The name is a tribute to the canary in the coal mine: the bird dies first, the miners live.

```asm
echo:                       # compiled with -fstack-protector
    subq    $24, %rsp
    movq    %fs:40, %rax    # fetch the random canary
    movq    %rax, 8(%rsp)   # store it just above buf
    xorl    %eax, %eax
    leaq    4(%rsp), %rax
    movq    %rax, %rdi      # rdi = &buf (buf at %rsp+4, canary at %rsp+8)
    call    gets
    leaq    4(%rsp), %rax
    movq    %rax, %rdi
    call    puts
    movq    8(%rsp), %rax
    subq    %fs:40, %rax    # compare against the saved copy
    je      .L2             # unchanged: safe to return
    call    __stack_chk_fail   # changed: abort instead of returning
.L2:
    addq    $24, %rsp
    ret
```

Compared with the unprotected version, three changes: the frame stores an extra 8-byte value; buf has been moved to sit directly below the canary (so any write past buf hits the canary first); and a verification plus failure branch precede ret. The canary lives at %fs:40, a segment-register offset written cooperatively by the kernel and dynamic loader, out of reach of ordinary program code. An attacker who wants to overwrite the return address must first cross the canary, and to cross it undetected must know its value to restore it — which is precisely what randomness forbids. Incidentally, mainstream distributions have long enabled -fstack-protector-strong by default; the assembly above is real default behavior, not a special option.

### Defense 2: The Non-Executable Stack (NX)

The second line of defense treats the root: the final hop of an injected-code attack points control flow at data bytes on the stack. So make stack pages never executable — that is the NX bit's job (AMD later marketed it as Enhanced Virus Protection; the Windows family calls it DEP). The page table gains one attribute bit per page; data pages are marked "not executable"; the moment the CPU's fetch unit takes an instruction from such a page, it raises an exception — the program crashes instead of becoming an attack vehicle.

The effect on the classic injection is immediate and total: the attack code is indeed written into the buffer and the return address indeed points at it, but the first instruction fetch jumps straight into a SIGSEGV. Data is restored to its station as data. The cost is nearly zero, which is why this defense spread fastest, riding hardware adoption.

### Defense 3: Address Space Layout Randomization (ASLR)

The first two defenses block "overwriting the return address" and "executing injected code" respectively; the third blocks the aiming step: the attack string must end with a concrete address — where the buffer sits, where library functions live, both used to be constants. Address Space Layout Randomization (ASLR) makes the stack's starting position and the shared libraries' load addresses shift randomly on every run, so the attacker must either guess blindly, over and over, or steal a real layout first. Linux controls the strength through /proc/sys/kernel/randomize_va_space, measured as 2 (full randomization) on this machine:

```bash
$ cat /proc/sys/kernel/randomize_va_space
2
```

The strength of randomization is measured in "how many bits are randomized". On 32-bit systems the stack's drift range was limited, and attackers amplified their hit rate with a "NOP sled": thousands of single-byte NOP instructions are prepended to the attack code, so any return address landing on the sled slides down into the attack code, and a few thousand retries suffice. On x86-64 the address space grew tens of thousands of times larger, and blind guessing became statistically hopeless — unless the attacker first leaks a genuine address (information leaks thus became the opening move of modern exploitation).

### Escalation: Return-to-libc and ROP

With the three defenses stacked, the "put code on the stack and jump to it" route is closed; but the pivot — hijacking the return address — still exists. The attackers simply changed ammunition: no injected code, only code already in memory.

The first-generation variant is return-to-libc: overwrite the return address with an existing libc function, such as system. The tail of the attack string is no longer a code address but the address of system plus an address of the string "/bin/sh" — when ret fires, it is as if the attacker's behalf called system("/bin/sh"). No non-instruction page is ever executed, so NX is bypassed entirely; if the canary has been defeated (or the function has no exploitable buffer), and libc's address is known (ASLR off, or already leaked), the attack still stands.

The second-generation variant systematizes "reusing existing code" into ROP (Return-Oriented Programming): the attacker treats every instruction fragment ending in ret (called a gadget, e.g. pop %rdi; ret) as a building block, and by laying out a crafted chain of return addresses, each ret pops the next address off the stack, and the CPU hops from gadget to gadget like following a script — popping stack values to set arguments, making system calls, exiting. There are no instruction bytes on the stack, only a chain of addresses; the instructions themselves all come from the program's existing, legitimate code segments, so NX and the canary do not stop it.

```text
stack after the overflow (no code, only addresses):
 ┌────────────────────────────┐
 │ addr of gadget 1 (pop %rdi; ret)  ┐
 │ value for %rdi ("sh" string addr) ┤ gadget 1 sets the argument
 │ addr of system                    ┤ gadget 1's ret goes here
 │ ...                              ┘
 └────────────────────────────┘
```

ROP's historical significance is proving that "non-executable" treats the symptom, not the disease — as long as "data can be interpreted as control flow" remains true at the root, attacks can escalate forever. The site's Attack Lab is the official replay of this duel: CTARGET reproduces the injected-code attack and a gentle introduction to ROP, while RTARGET asks you to assemble a ROP chain under full randomization, NX, and canaries, feeling firsthand what each defense blocks.

### Data-Driven Attacks

One more class of attacks does not even need control-flow hijacking: execute no new code, change no instruction address — just overwrite adjacent data out of bounds and let the program keep running "normally" with attacker-chosen values. The a[3]=17-clobbers-j experiment at the top of this lecture is the minimal version. A canonical sketch:

```c
int login(const char *user)          /* sketch: stack-adjacent flag */
{
    int auth = 0;                    /* must become 1 to pass */
    char name[8];
    strcpy(name, user);              /* no bound: an overlong name... */
    if (check_password(user)) auth = 1;
    return auth;                     /* ...can overwrite auth itself */
}
```

The compiler places auth and name in the same stack frame, so an over-long user strides straight over name onto auth — flipping 0 to 1, and the authorization function opens the door for the attacker. Not a single new instruction executed; the return address and canary untouched. Real-world variants abound: overwrite the neighboring boolean flag; overwrite the neighboring pointer (free releases a block nobody malloc'd, or the file-path pointer points elsewhere); overwrite the adjacent string (an ordinary user's login name becomes an administrator's).

These attacks are immune to the canary (the return address is untouched), indifferent to NX (no new code runs), and blind to ASLR (no addresses to guess). The only defense left is the original one: get the bounds right at the source. It is the reminder that defenses are depth, not absolution — the bounds check in the first line of code has no substitute.

### A Secure-Coding Checklist

Collect the defenses into enforceable engineering habits:

- Never use gets (modern libc has removed it); use fgets(buf, sizeof buf, stdin) and check the return value.
- Use memcpy when the length is known, and size-limited APIs like snprintf, strncpy, or strlcpy when it is not; always prefer snprintf over sprintf for building strings.
- Turn on the compiler's built-in defenses: -fstack-protector-strong (default on mainstream distributions) and -D_FORTIFY_SOURCE (requires -O; it intercepts provable overflows at compile time or before they run). Measured here, -D_FORTIFY_SOURCE=3 stops a 21-byte sprintf into an 8-byte buffer dead in its tracks:

```bash
$ gcc -O2 -D_FORTIFY_SOURCE=3 -c fort.c
.../stdio2.h: warning: '__builtin___sprintf_chk'
  writing 21 bytes into a region of size 8
  overflows the destination [-Wstringop-overflow=]
```

- Write explicit bounds checks at loops and subscripts; validate lengths of external input (network, files, users) before using them.
- Keep a reflex for the dangerous APIs: strcpy, strcat, sprintf, vsprintf, scanf("%s"), gets — on sight, ask "where is the limit?"
- Draw a line around every array in your head: every write must land inside it; the offsetof and sizeof knowledge from Lecture 8 is a security tool here, not just a layout tool.

Finally, lay out the 32-bit versus 64-bit differences; each is a corollary of this lecture's mechanisms. First, the return address and canary grow from 4 to 8 bytes, doubling the cost of overwriting them. Second, the canary source moves from %gs:20 to %fs:40, still kernel-written. Third, stack arguments are rare on 64-bit (the first 6 arguments ride registers), whereas 32-bit piled arguments on the stack where overflows easily reached. Fourth, ASLR's random range jumps from a small slice of 32-bit space to 40-odd bits of entropy, defeating blind guessing and NOP sleds wholesale. Fifth, non-executable stacks are the factory default on mainstream 64-bit systems. The 64-bit world did not eliminate vulnerabilities, but it shut most of the "script kiddie" route — what remains is the main stage of ROP and information leaks.

### Try It Yourself

Buffer overflow is no legend; both defenses' effects can be reproduced in full on this machine. Replace gets with its modern stand-in — unbounded scanf("%s") — and write the echo:

```c
#include <stdio.h>

void echo(void)
{
    char buf[4];
    scanf("%s", buf);       /* unbounded %s: today's gets */
    puts(buf);
}

int main(void) { echo(); return 0; }
```

Compiled without the canary (gcc -O0 -fno-stack-protector) and fed 40 A's: the return address is overwritten with 0x4141414141414141, and ret jumps straight into a segmentation fault. With the canary on (gcc -O0 -fstack-protector-all), the same input earns a dignified abort:

```bash
$ python3 -c "print('A'*40)" | ./ovf_noprot     # no canary
Segmentation fault (core dumped)                # exit code 139
$ python3 -c "print('A'*40)" | ./ovf_prot       # canary enabled
*** stack smashing detected ***: terminated     # exit code 134
```

In the first experiment the program "jumps to the overwritten return address and dies" — imagine the address swapped for the real address of buf (check with p buf in gdb) with injected instructions laid out behind it, and you have a successful hijack, exactly the gameplay of Attack Lab's CTARGET. In the second, the canary intercepts the out-of-bounds write before ret, and the program dies with a clear message. Run both commands by hand, then inspect %rip at crash time in gdb — it holds exactly the 0x41s you typed. No lesson makes "control flow is just pointers" more visceral.

### Summary

- A pointer is an address plus a type; the machine performs no bounds checking, a[i] is address arithmetic for any i, and out-of-bounds writes and underflow happen silently.
- Unbounded gets is the prototype of buffer overflow: past the buffer lie saved registers, then the return address, and ret faithfully jumps wherever the attacker chose.
- The classic injected-code attack packs "code + a new return address" into input; the Morris worm and Code Red are its historical footnotes.
- The modern three defenses: the canary buries a random value above the buffer and verifies it before ret; NX marks data pages non-executable; ASLR randomizes stack and library addresses.
- The countermeasures: return-to-libc reuses library functions, and ROP chains "gadgets ending in ret" into arbitrary logic even under NX; the Attack Lab's RTARGET is exactly this.
- Data-driven attacks touch no control flow, only data, and are immune to all three defenses; the only remedy is correct bounds.
- Engineering habits: fgets/snprintf, bounds checks, -fstack-protector-strong, -D_FORTIFY_SOURCE, and suspicion of dangerous APIs on sight.

With bounds written right, a program merely risks being slow; written wrong, it risks belonging to someone else. The next lecture leaves attack and defense behind and returns to performance: the principles of program optimization, measurement (CPE), instruction-level parallelism, and SIMD — making a correct program fast.


> These lecture notes were written by the Haina Association (INAA) based on the official CMU 15-213/18-213 Fall 2015 slides and the textbook *Computer Systems: A Programmer's Perspective* (3rd edition) for bilingual instruction on this site; concepts and examples are the property of the original course staff and textbook authors, and are used for non-commercial study within our school only.

## Lecture 8: Machine-Level Programming IV: Data

The previous two lectures settled "control": jumps, procedures, recursion. This lecture settles "data": what arrays, multidimensional arrays, pointers, structs, and unions actually look like in memory. C programmers write a[i], p->x, and sizeof every day, yet rarely consider their full machine-level meaning — most of it fits in a single addressing instruction. After this lecture you should be able to draw the memory layout of any declaration by hand, reconstruct the source data structure from the addressing expression of one mov, and answer the classic interview question "why is sizeof(that struct) 24 instead of 17". Every assembly fragment and sizeof figure in this lecture was verified with gcc on this machine.

### One-Dimensional Arrays

The C declaration T A[N] packs two meanings into one line. First, it reserves a contiguous block of N × sizeof(T) bytes in memory; second, the name A is a constant pointer to the first element — the value of A is the address of A[0], and it cannot be assigned. That is the only real difference between an array name and a pointer (besides sizeof behavior); in every other context the array name "decays" into a pointer.

$$\text{sizeof}(A) = N \times \text{sizeof}(T)$$

Pointer arithmetic T *p + i is scaled by the type: advancing p by i elements advances the address by i × sizeof(T) bytes. Adding 1 to an int *p moves the address by 4; to a double *p, by 8; only a char *p truly moves by 1. Conversely, subtracting two pointers into the same array yields "how many elements apart", not bytes. A verified example:

```c
long poffset(int *a, long i)
{
    return (long)(a + i);
}
```

gcc -O1 emits a single address-computation instruction:

```asm
poffset:
    leaq    (%rdi,%rsi,4), %rax   # a + 4*i, ready to be returned as a long
    ret
```

sizeof(int) = 4 is baked straight into the scale factor s=4. The compiler reads the scale from the type and the array size from the declaration, then dissolves this information into the addressing fields of every instruction — yet another case of "types never appear in machine code, but types determine machine code".

a[i] is exactly equivalent to *(a+i), and both compile to "base plus scaled index". x86-64 generalizes this into one addressing grammar, D(Rb,Ri,s), read as "address = Rb + Ri·s + D":

| Addressing form | Effective address |
| --- | --- |
| (Rb) | Reg[Rb] |
| D(Rb) | Reg[Rb] + D |
| D(Rb,Ri) | Reg[Rb] + Reg[Ri] + D |
| (Rb,Ri,s) | Reg[Rb] + Reg[Ri]·s |
| D(Rb,Ri,s) | Reg[Rb] + Reg[Ri]·s + D |

You have already seen it everywhere: movzbl 4(%rdi,%rsi,8),%eax (the struct array of Lecture 7), jmp *.L4(,%rsi,8) (the jump table of Lecture 6), movq %fs:40,-8(%rbp) (stack protection). One-dimensional subscripting with D=0 and s=sizeof(T) is the simplest special case.

Two more standard facts about pointers. First, subtracting two pointers into the same array yields a count of elements, of type ptrdiff_t: the raw byte difference of p2 − p1 is divided by sizeof(T). Second, the idiom sizeof(A)/sizeof(A[0]) for the element count works precisely because of the two meanings above: total array bytes divided by one element's bytes.

And a trap every beginner steps in: an array passed to a function decays into a pointer, and sizeof stops working. After `int a[10]` reaches `f(int a[])`, sizeof(a) inside f is the 8 bytes of the pointer, not 40. Any function that receives an array must receive the size separately — in `f(int a[], long n)`, n comes along. C arrays are second-class citizens in the type system: their size evaporates at the function boundary, the institutional root of countless out-of-bounds bugs, and the first backdrop for the security topic of Lecture 9.

### Multidimensional Arrays

The two-dimensional array int P[6][8] is simply 48 ints laid out in sequence; C uses row-major order: all 8 elements of row 0, then row 1. There is no "row" entity — "two-dimensional" exists only in the compiler's multiplication:

$$\text{Addr}(P[i][j]) = P_0 + (i \cdot N + j) \cdot \text{sizeof}(T)$$

where N is the number of columns. The type of P[i] is int *, with value P_0 + i·N·4; P[i][j] is then an ordinary one-dimensional access. Verified:

```c
long get(int P[6][8], long i, long j)
{
    return P[i][j];
}
```

gcc -O1 output:

```asm
get:
    salq    $5, %rsi          # i * 32  (one row = 8 * 4 bytes)
    addq    %rsi, %rdi       # P + row offset
    movslq  (%rdi,%rdx,4), %rax   # load P[i][j], scale 4 for int
    ret
```

Note that the i·N·4 multiplication is strength-reduced into a shift and an add: the row size 8×4=32 is a compile-time constant, and salq $5 computes i·32 in one step. This trick requires N to be known at compile time; the moment N becomes a runtime value (the variable-length arrays coming next), the multiplication must be done honestly with an imul instruction at run time.

Higher dimensions follow: the address of Q[i][j][k] in int Q[2][3][4] is Q_0 + ((i·3 + j)·4 + k)·4, row-major expanded level by level. No formula to memorize — just remember "the rightmost subscript varies fastest" as "k is contiguous in memory, then j, then i". Verify one concrete element: the offset of Q[1][2][3] is ((1·3+2)·4+3)·4 = (5·4+3)·4 = 92 bytes; counting through a 2×3×4 grid gives the same answer.

When traversing multidimensional arrays, the loop order directly determines performance: i outermost, then j, then k innermost follows the direction in which addresses grow, so each cache block fetched gets fully used; with k outermost, every access skips whole rows and the cache thrashes. Lectures 11 and 12 take up this topic formally; for now store "row-major plus loop order" as intuition.

### Pointer Arrays and Multiple Levels of Pointers

int *U[3] and int U2[3][3] are completely different animals: the former is an array of three pointers, occupying 3×8=24 bytes; the latter is nine ints, 36 bytes. Each element of the former can point anywhere; the latter's elements are welded into one contiguous table. The standard library's main parameter char *argv[] is a pointer array — an array of string addresses, with NULL as the final element.

```text
int *U[3]                     int U2[3][3]
U ──▶ [U[0] ──▶ 7 ]           U2 ──▶ [ 1  2  3 ]
      [U[1] ──▶ 9 ]                  [ 4  5  6 ]
      [U[2] ──▶ 2 ]                  [ 7  8  9 ]
      24 bytes total            36 bytes, contiguous
```

A multilevel pointer `int **pp` is "a pointer to a pointer"; it takes two dereferences to reach an int. Accessing U[i] takes one addressing step (loading U[i]), and then *U[i] takes a second (loading the pointed-to integer); accessing U2[i][j] always remains a single D(Rb,Ri,s). At assembly level the two "two-dimensional structures" are distinguishable at a glance: single addressing means a true two-dimensional array, two loads mean a pointer array — an important clue when reverse-engineering data structures.

The most common practical pointer array is the command line: in main(int argc, char *argv[]), argv is an array of string addresses, with argv[argc] equal to NULL as a sentinel. Traversing it means walking the pointer array, dereferencing one entry at a time, until hitting NULL:

```c
for (char **p = argv; *p != NULL; p++)
    printf("%s\n", *p);   /* p is char**, *p is one string */
```

Note the type of p is `char **`: p walks the pointer array in steps of 8; *p is a `char *`, and what it hands to %s is a string's first address. Two levels of pointer doing their own jobs in one line — the confluence of this section's two concepts.

### Variable-Length Arrays

C99 allows declaring arrays with values determined at run time: long a[n], where n is a variable. Such variable-length arrays (VLAs) still allocate their storage in the stack frame (%rsp is reduced by the then-current n at function entry), but the "column count" is no longer a compile-time constant, so the multiplication the compiler quietly elided must return to the code:

```c
long vget(long n, long m, long a[n][m], long i, long j)
{
    return a[i][j];
}
```

gcc -O1 output:

```asm
vget:
    imulq   %rcx, %rsi       # m * i   (m is a runtime value: real multiply)
    salq    $3, %r8          # j * 8
    leaq    (%r8,%rsi,8), %rax   # (i*m + j) * sizeof(long)
    movq    (%rdx,%rax), %rax   # load a[i][j]
    ret
```

Compared with the fixed-size get, there is one genuine imulq: since m is a parameter, the compiler cannot precompute the row stride. VLAs are convenient but hazardous: stack space is limited, sizes are uncontrolled, and a large array punches straight through the stack (remember "no bounds checking" from Lecture 7). Production code usually replaces VLAs with malloc plus manual indexing, but you must recognize them in interviews and in others' code.

### Structs: Member Layout

A struct packs members of different types into one contiguous block, and the compiler records an offset for each member. A member access r->i compiles to "base plus constant offset" — simpler than arrays, since offsets are fixed at compile time. Verified:

```c
struct rec {
    int a[3];
    int i;
};

int geta(struct rec *r, long k) { return r->a[k]; }
int geti(struct rec *r)        { return r->i; }
```

gcc -O1 output:

```asm
geta:
    movl    (%rdi,%rsi,4), %eax   # r->a[k]: base + 4*k, offset 0
    ret
geti:
    movl    12(%rdi), %eax       # r->i: offset = 3 * sizeof(int) = 12
    ret
```

r->a[k] lands on the D=0 addressing form; the offset 12 of r->i falls out of "the preceding array occupies 3×4 bytes". Nested structs and arrays of structs are the same addition: A[i].c appeared in Lecture 7 as 4(%rdi,%rsi,8), and a deeper chain p->q.r.s is just the successive accumulation of offsets — at machine level there is no "chain".

The alignment rules keep applying recursively through nesting. A verified two-level example:

```c
struct inner { char c; int i; };          /* size 8, align 4 */
struct outer { char a; struct inner in; long d; };
```

outer has size 24, with member offsets a at 0, in at 4, and d at 16. The derivation: a takes 0; in has alignment 4 (inherited from the int inside inner), so it starts at 4, with c at 4 and i at 8, spanning 4–11; d needs alignment 8 and occupies 16–23; total 24. The inner struct's "own alignment" thus propagates into the outer layout — treat the rules as a recursive definition and you can hand-compute layouts of any depth.

### Alignment: The Hidden Rules Behind sizeof

Why aren't struct members packed tightly? Why does sizeof always come with a "remainder"? The answer is alignment: x86-64 requires (more precisely, strongly prefers) every K-byte object to sit at an address divisible by K — ints at multiples of 4, pointers and doubles at multiples of 8, chars anywhere. The compiler therefore imposes three rules on structs:

- Every member of size K must sit at an offset that is a multiple of K (self-alignment);
- The total size of the struct must be rounded up to a multiple of its largest member's alignment (tail rounding);
- A struct's overall alignment equals its largest member's alignment, inherited upward through nesting.

Three classic examples (measured on this machine):

```c
struct S1 { char c; int i[2]; double v; };
struct S2 { double v; int i[2]; char c; };
struct S3 { short s[3]; char c; };
```

| Struct | sizeof | Key offsets | Layout reading |
| --- | --- | --- | --- |
| S1 | 24 | i at 4, v at 16 | c at 0, pad 1–3; i at 4–11; pad 12–15; v at 16–23 |
| S2 | 24 | i at 8, c at 16 | v at 0–7; i at 8–15; c at 16, tail pad 17–23 |
| S3 | 8 | c at 6 | s at 0–5; c at 6, rounded up to 8 by alignment 2 |

S1 and S2 contain the same members in different declaration order, both exactly 24 bytes, but the padding sits in different places; S3's tail padding is the easiest to miss — after c the struct seems to use only 7 bytes, yet the size must round up to a multiple of the largest alignment, 2. Two more for practice: struct {char c; int i; char d;} has size 12 (0, 4–7, 8, tail pad to 12); struct {double v; int i; char c;} has size 16 (0–7, 8–11, 12, tail pad to 16). The method is drawing boxes: place each member at the earliest position satisfying its own alignment, then pad the tail to the largest alignment.

Why does hardware care? Memory systems fetch "aligned words": modern interfaces transfer 8 or 16 bytes at a time, naturally in aligned blocks; a 4-byte int straddling two aligned blocks costs two accesses plus assembly. SIMD vector instructions (used in Lecture 10) strictly demand 16/32-byte alignment and fault otherwise. "Alignment buys performance" is a constraint written into the instruction set, and struct padding is the tax the compiler pays on your behalf. This is also why declaring members from largest to smallest (doubles first, then ints, then chars) usually minimizes padding — one of the most widely circulated rules of thumb in systems programming.

To query a type's alignment, C11 provides _Alignof: _Alignof(struct S1) is 8 and _Alignof(struct S3) is 2 (measured here). To force packed layouts the other way, #pragma pack(1) or __attribute__((packed)) strips the padding — genuinely needed for protocol parsing and file formats where every byte is exact, but the price is possibly misaligned members: on x86-64 it merely costs a split access, while on strictly-aligned architectures (some ARMs, older MIPS) it raises a hardware exception. For packed structs, avoid dereferencing members directly; memcpy into a normal struct first — the robust posture for portable code.

### Unions: One Memory, Many Interpretations

All members of a union share the same memory; its size equals its largest member (rounded for alignment), and only one member's value is meaningful at any moment. Its killer feature is "bit-level reinterpretation": the same bits, read as a different type. C formally forbids converting int to float directly, but routing around through a union is legal and widely relied upon:

```c
union U { float f; unsigned u; };

float u2f(unsigned u) { union U x; x.u = u; return x.f; }
unsigned f2u(float f) { union U x; x.f = f; return x.u; }
```

gcc -O1's translation is unambiguous — not even a move, just a register-class rename:

```asm
u2f:
    movd    %edi, %xmm0     # the same 32 bits, now a float
    ret
f2u:
    movd    %xmm0, %eax     # the same 32 bits, now an unsigned
    ret
```

movd carries the 32 bits verbatim between the integer registers and the XMM registers. This is the machine-level key to the floating-point experiments of Lecture 4: the 0x3FC00000 that f2u(1.5f) yields is exactly the IEEE 754 sign, exponent, and mantissa bits in their places. One caveat: byte order. Reinterpreting by bytes (say, reading an int through a char array) depends on endianness — little-endian puts the low byte first — so byte-grained union tricks are not portable.

Endianness is not for memorizing either: a union probes it in one step (measured here; the output proves this machine is little-endian):

```bash
$ cat endian.c
#include <stdio.h>
int main(void) {
    union { unsigned u; unsigned char c[4]; } x;
    x.u = 0x11223344;
    printf("c[0]=%02x c[1]=%02x c[2]=%02x c[3]=%02x\n",
           x.c[0], x.c[1], x.c[2], x.c[3]);
    return 0;
}
$ gcc endian.c && ./a.out
c[0]=44 c[1]=33 c[2]=22 c[3]=11
```

The lowest byte 0x44 of x.u lands in c[0]: the low byte sits at the lowest address — a little-endian machine. Run the same program on a big-endian machine and it prints c[0]=11. Network transmission sends the high byte first (network byte order is big-endian), which is exactly the job of the htonl/htons family of conversion functions in socket programming.

The more everyday use of unions is the "tagged record": a tag member declares which reading is currently valid, and one region of space plays different roles at different times. For example, a field that holds either an integer or a pointer:

```c
enum tag_t { T_INT, T_PTR };

struct value {
    enum tag_t tag;         /* which member is live right now */
    union {
        long i;
        void *p;
    } as;
};
```

Check the tag before each access: T_INT means read as.i, T_PTR means read as.p and use it as a pointer. Every runtime with "type tags" (interpreter value stacks, JSON objects, variables of dynamically typed languages) is this pattern underneath. The space saving is incidental; the essence is buying type safety with the information "who interprets".

Combining the tag and the union in one struct is a high-frequency sizeof variant. Measured example: struct tagged { char tag; union { double v; char s[9]; } u; } has size 24 and alignment 8. Derivation: tag takes 0; u's alignment is 8 (dictated by the double), so bytes 1–7 pad and u starts at 8; the union's own size is 9 rounded to 16 (alignment 8), spanning 8–23; total 24. Note that "union size = largest member rounded to alignment" applies internally just as for structs, which is why char s[9] inflates the union to 16. The general recipe for such problems: first compute the inner (union or nested struct) size and alignment, then treat the inner as an ordinary member of known size and alignment and lay out the outer layer a second time.

### Arrays Inside Structs and Flexible Array Members

A struct member can be an array: int a[3] inside a struct is a 12-byte embedded region, and r->a[k] is still one addressing step. But C also has an "unfixed-size" array spelling — the flexible array member (C99): the last member is declared with empty brackets:

```c
struct line {
    long len;
    char chars[];
};

struct line *mkline(long n)
{
    struct line *p = malloc(sizeof(struct line) + n);
    p->len = n;
    return p;
}
```

sizeof(struct line) counts only up to chars (8 bytes measured here); the real character area is appended by asking malloc for n extra bytes. gcc -O1's mkline states the relationship plainly:

```asm
mkline:
    pushq   %rbx
    movq    %rdi, %rbx       # save n
    leaq    8(%rdi), %rdi    # sizeof(struct line) + n
    call    malloc
    movq    %rbx, (%rax)     # p->len = n
    popq    %rbx
    ret
```

The 8 in leaq 8(%rdi),%rdi is sizeof(struct line): a long header, with the data area glued right behind it, its length recorded in len. Variable-length buffers, zero-copy protocol headers, database row records — all follow the "fixed header + flexible tail" pattern. Accessing chars[k] compiles to the plain addition 8(%rdi) + k: the array does not exist; only the convention does.

### A Bird's-Eye View of Memory Layout

Put this lecture's objects into one picture, x86-64 little-endian:

```text
int a[4]              struct T { int x; char c; }    union V { int i; float f; char s[8]; }

0 : [ a[0] ]          0 : [ x        ]               0 : [ i | f ]  <- all overlap
4 : [ a[1] ]          4 : [ c  | pad ]               4 : [ s[4..7] ]
8 : [ a[2] ]            sizeof = 8, align 4          sizeof = 8, align 4
12: [ a[3] ]            (3 bytes of tail padding)
  sizeof = 16, align 4
```

Three objects, three personalities: an array is "equal spacing of one type", addressed forever as base + s·i; a struct is a "mixed platter", with offsets uniquely determined by declaration order and alignment; a union is "many actors, one stage", the current role decided by the tag. In disassembly, movl (%rdi,%rsi,4),%eax means an int array or int member array; movl 12(%rdi),%eax means the Nth member of a struct; two loads separated by a store usually means a pointer array. The machine hides no data — it waits for you to follow the map.

### Try It Yourself

Every sizeof and offset claim in this lecture is reproducible. Put the three structs into one program and print them:

```bash
$ gcc align.c && ./a.out
S1 24 8
S2 24 8
S3 8 2
P1 12 P2 24 P3 24 P4 8
offsets: S1.i=4 S1.v=16 | S2.i=8 S2.c=16 | S3.c=6
```

Each line is sizeof followed by _Alignof. Reorder the members, recompile, and watch the padding move: change S1 to {double v; int i[2]; char c;} (which is S2) — same size, all offsets changed. Then cross-check the addressing expressions in gcc -S or objdump (say movq 16(%rdi),%rax fetching v) to confirm the offset table and the instructions correspond one to one. Data Lab trained you on bits; this lecture trains you on byte layout — together they close every dead angle in how data lives in the machine.

### Summary

- T A[N] is both N·sizeof(T) bytes of contiguous memory and "a constant pointer to the first element"; pointer arithmetic scales by sizeof(T).
- Every subscript access becomes one D(Rb,Ri,s) addressing step: address = base + index × scale + displacement.
- Multidimensional arrays are flattened in row-major order, Addr(P[i][j]) = P₀ + (i·N + j)·sizeof(T); with constant N the compiler strips the multiplication down to shifts.
- A pointer array is not a two-dimensional array: the former stores one pointer per row (two addressing steps), the latter is one flat block (one step).
- VLAs defer array sizes to run time, at the price of a real imul in addressing and a dynamic stack allocation.
- The three alignment rules (self-alignment, tail rounding, alignment inheritance) decide sizeof; "declare members from largest to smallest" minimizes the padding tax.
- Unions share storage — with a tag they become discriminated records, and with movd they become bit-level reinterpretation; flexible array members implement "fixed header + variable tail".

With data layouts mapped precisely, what happens when a stack buffer gets written out of bounds becomes a matter of geometry — the next lecture carries this map into security: the mechanics of buffer overflow, the modern operating system's three lines of defense, and the long duel between attackers and defenders.


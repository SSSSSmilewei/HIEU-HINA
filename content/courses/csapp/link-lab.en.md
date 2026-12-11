> This page was written by the HINA Association based on the official CMU 15-213 lab handouts (csapp.cs.cmu.edu/3e/labs.html) for bilingual teaching on our platform; the labs belong to and are copyrighted by the original course staff, and are used only for non-commercial learning within our school.

## Lab Notes: Parsing ELF by Hand

The linker glues a pile of `.o` files into one executable through a data format both sides speak—ELF (Executable and Linkable Format). We usually inspect it with tools like `readelf` and `objdump`, but what those tools do internally is no mystery: an ELF file is just a set of tables organized by byte offsets. This lab takes the tools away: you may not call any ready-made ELF parsing library; instead, with plain C, you must parse the file header, the section header table, and the symbol table of a given ELF64 file, and print a standard dump. Afterwards, every column of `readelf -S` and `readelf -s` will be traceable by you to a specific byte of the file. It accompanies Lecture 13 (linking), and it is also one of the few labs in the course about reading a file format—format parsing is a systems-programming fundamental, and config files, object code, and image formats all follow the same pattern of thinking.

On-site judging: the read-only header `elf_hiana.h` provides the three struct definitions (`Elf64_Ehdr`, `Elf64_Shdr`, `Elf64_Sym`), and you implement six functions in `symtab.c`; the judge driver `test_symtab_hiana.c` links your implementation, embeds one real relocatable object file `sample.elf` (written into the working directory at runtime), and byte-compares your parsed output against the standard dump. All you do is fetch fields at offsets—so the difficulty is not algorithmic; it is building a precise feel for the difference between 'an offset in the file' and 'a pointer in memory'.

The 'standard dump' is simply the parsed result of `sample.elf` arranged in a fixed human-readable format: first the section count and one row per section (index, name, size, offset), then the symbol count and one row per symbol (index, name, value, size). Your six functions turn raw bytes into these counts, pointers, and strings, while the driver handles formatting and byte-for-byte comparison—a division of labor that makes each layer easy to debug independently. If anything here diverges from the site's problem statement, the statement wins; the judge does not care how you organize internals, only what the six functions return.

### 1. What You Implement

The six functions in `symtab.c` cover the two index chains for sections and symbols:

- `elf_num_sections`: read `e_shnum` from the ELF header and return the number of section-table entries.
- `elf_section`: locate and return the $i$-th section header (`Elf64_Shdr *`) at `e_shoff + i * e_shentsize`.
- `elf_section_name`: locate `.shstrtab` via `e_shstrndx`, then return the section name string at that section's `sh_name` offset.
- `elf_num_symbols`, `elf_symbol`, `elf_symbol_name`: scan the section table for the section with `sh_type == 2` (`SHT_SYMTAB`), compute the symbol count via `sh_size / sh_entsize`, return the $i$-th symbol entry (`Elf64_Sym *`), and follow `sh_link` to `.strtab` to resolve each symbol's name from `st_name`.

The exact prototypes follow the read-only `elf_hiana.h` and starter `symtab.c` on the problem page, while the chain 'read the header → locate the section table → index out section names → locate the symbol table and walk symbols and names' stays the same. During judging, the driver calls these six functions in turn and assembles your returned values into the standard dump.

Before writing any code, 'peek at the answer key' first: run `readelf -h` on a real executable (on any Linux box) and line the output up with what this lab does. Focus on these lines:

```text
ELF Header:
  Magic:   7f 45 4c 46 02 01 01 00 00 00 00 00 00 00 00 00
  Class:                             ELF64
  ...
  Start of section headers:          4128 (bytes into file)
  Number of section headers:         31
  Section header string table index: 30
```

Those three lines map to `e_shoff`, `e_shnum`, and `e_shstrndx`—in other words, this lab asks you to write a mini version covering the key lines of `readelf -h` plus the name columns of `readelf -S` and `readelf -s`. Then look at the section table with `readelf -S`: each section's name, type, offset, size—that is exactly what your dump should look like.

### 2. What an ELF File Looks Like

First, load the global map into your head. An ELF64 file, top to bottom, is roughly these regions (byte offsets starting at 0):

```text
0x0      +----------------------+
         | Elf64_Ehdr           |  file header: 64 bytes
         +----------------------+
         | program headers     |  (for loading; not needed here)
         | sections' content   |  .text, .rodata, .data, ...
         +----------------------+
e_shoff  | Elf64_Shdr[0]        |  section header table
e_shoff  | Elf64_Shdr[1]        |
         | ...                  |  e_shnum entries
         +----------------------+
         | .shstrtab content    |  section-name strings
         | .symtab (Elf64_Sym[]) |  symbol entries
         | .strtab content      |  symbol-name strings
         +----------------------+
```

Two facts dominate the picture. First, the file header tells you where the section table lives and how many entries it has, via `e_shoff` (table offset) and `e_shnum` (entry count). Second, names are never stored inside the entries—section names and symbol names live in separate string tables (`.shstrtab` and `.strtab`), and each entry stores only an offset into its table. That is how ELF saves space, and it is precisely the core mechanism this lab asks you to implement by hand.

### 3. The File Header: Three Things First

The file header (`Elf64_Ehdr`) occupies the first 64 bytes; you need only four and a half fields:

| Field | Type | Meaning |
| --- | --- | --- |
| `e_ident[16]` | bytes | The first 16 bytes: magic `7f 45 4c 46` (elf), then class (64-bit), endianness, version |
| `e_shoff` | `Elf64_Off` (8 bytes) | Byte offset of the section header table—an offset, not a pointer |
| `e_shnum` | `Elf64_Half` (2 bytes) | Number of section header entries |
| `e_shstrndx` | `Elf64_Half` (2 bytes) | The index of the section holding the name strings—itself a subscript into the section table |

The validation is plain: if the first 4 bytes are not `\x7fELF`, declare the file invalid. You never need to memorize offsets—the struct definition in the header file IS the layout: read an `Elf64_Ehdr` from the start of your file buffer and let C field access do the rest.

Peel the 16 bytes of `e_ident` apart and recognizing an ELF header becomes concrete: bytes 0-3 hold the magic (`0x7f` plus the letters `ELF`), byte 4 marks the class (1 for 32-bit, 2 for 64-bit), byte 5 the endianness (1 for little), byte 6 the version, followed by padding and OS identification. A general-purpose ELF parser checks at least the 4 magic bytes and the class byte; on-site, the given `sample.elf` is already a valid 64-bit little-endian relocatable object file so the focus is offset-based table indexing, but knowing the `e_ident` layout is still an essential habit.

The header also carries fields this lab never touches—`e_type` (file type), `e_entry` (entry point), `e_phoff`/`e_phnum` (the program header table, the loader's view)... All can be ignored for now. The judged dump does not require them, but reading their definitions once and knowing who consumes each field deepens your grasp of 'one file, two views'.

### 4. The Section Table and Section Names

Starting at `e_shoff` sit `e_shnum` consecutive `Elf64_Shdr` entries (64 bytes each), laid out like an array. The fields you need:

| Field | Meaning |
| --- | --- |
| `sh_name` | Byte offset of this section's name inside `.shstrtab` |
| `sh_type` | Section type (`SHT_SYMTAB = 2` is a symbol table, `SHT_STRTAB = 3` a string table) |
| `sh_offset` / `sh_size` | Offset and length of this section's content in the file |
| `sh_link` | Index of a related section (the symbol table uses it to point at its companion string table) |
| `sh_entsize` | Entry size—step through a symbol table by this amount |

The name-lookup flow: first fetch section-table entry number `e_shstrndx`—that entry describes `.shstrtab` itself, and its `sh_offset`/`sh_size` locate the string table in the file; afterwards any section's name is the C string at 'start of `.shstrtab` plus that section's `sh_name`'. In code:

```c
/* buf: the whole file in memory; shdr: the section table */
const char *shstrtab = (const char *)(buf + shdr[ehdr.e_shstrndx].sh_offset);
/* name of section i: */
const char *name = shstrtab + shdr[i].sh_name;   /* a C string ends with \0 */
```

Watch the two 'index, not offset' traps: `e_shstrndx` is a subscript into the section table—first fetch that entry, then read its `sh_offset`; and `sh_name` is an offset inside `.shstrtab`. The two levels of induction differ; keep them straight and this lab cannot go wrong.

### 5. The Symbol Table: The Real Star of Linking

Lecture 13 taught it: linking is fundamentally symbol resolution. The `.symtab` holds one `Elf64_Sym` (24 bytes) per function and per global variable. Finding it does not rely on names—it relies on type: scan the section table for the section with `sh_type == SHT_SYMTAB` (value 2). Its `sh_link` gives the section index of the companion string table `.strtab` (never assume `.strtab` immediately follows—always go through `sh_link`); its `sh_size / sh_entsize` is the number of symbols, and you step through by `sh_entsize`. The key fields:

| Field | Meaning |
| --- | --- |
| `st_name` | Byte offset of the symbol's name inside `.strtab` |
| `st_info` | One byte, two nibbles: high 4 bits the binding (`LOCAL = 0`, `GLOBAL = 1`, `WEAK = 2`), low 4 bits the type (function, object, ...) |
| `st_value` | The symbol's address or offset (virtual address in executables, section-relative in relocatable files) |
| `st_size` | Size of what the symbol points to |

Extract binding and type with plain bit operations—no library macros needed: binding = `st_info >> 4`, type = `st_info & 0xf`. The traversal skeleton:

```c
for (off = 0; off + sh_entsize <= sh_size; off += sh_entsize) {
    const Elf64_Sym *sym = (const Elf64_Sym *)(buf + symtab_off + off);
    /* sym->st_name: offset into .strtab for the name
       sym->st_info >> 4: binding;  sym->st_info & 0xf: type
       sym->st_value / st_size: value and size columns        */
}
```

Laying the 24 bytes of `Elf64_Sym` out makes it concrete:

```text
Elf64_Sym (24 bytes)
+---------+---------+---------------------+---------+
| st_name | st_info | (unused)            | st_shndx|
| 4 bytes | 1 byte  | (1+2) bytes         | 2 bytes |
+---------+---------+---------------------+---------+
| st_value                        | st_size            |
| 8 bytes                         | 8 bytes            |
+---------------------------------+-------------------+
```

One more field outside the must-do list but worth a glance: `st_shndx`—the 2-byte index of the section the symbol lives in; the special `SHN_UNDEF = 0` means 'not defined in this file; the linker must fetch it from elsewhere', and `SHN_ABS` marks absolute symbols. When you see `UND`, think of the 'undefined reference' link error—that is where it comes from.

Two conventions worth knowing: entry zero of the symbol table is always the 'null symbol' (empty name, all zeros)—dump it faithfully; and byte zero of every string table is the empty string, so a symbol with `st_name = 0` has an empty name—not a bug, but by design.

### 6. On-Site Judging

The judge driver `test_symtab_hiana.c` compiles against your `symtab.c`, writes the embedded real relocatable object file `sample.elf` (15 sections and 9 symbols, including `.text`, `.data`, `.bss`, `.rodata`, `.symtab`, `.strtab`, `.shstrtab`) into the working directory, calls your six functions in sequence, and byte-compares your output with the standard dump (1 public test case, no hidden cases).

The recommended order of attack:

1. First implement `elf_num_sections` and `elf_section`, confirming the section count is 15 and each section's `sh_size` and `sh_offset` look right.
2. Next implement `elf_section_name`, locating `.shstrtab` via `e_shstrndx` and printing all section names to compare against expectations.
3. Then implement `elf_num_symbols` and `elf_symbol`, scanning the section table for `sh_type == 2` (`SHT_SYMTAB`) and stepping by `sh_entsize`.
4. Finally implement `elf_symbol_name`, following the symbol-table section's `sh_link` to `.strtab` and resolving each symbol's name.
5. Verify each stage in order so any mismatch is immediately narrowed down to the current function.

### 7. Debugging Tips

Nine out of ten bugs in this lab are 'read the wrong byte'. Three habits rescue you:

- Print intermediates at every layer: as soon as you have `buf`, print `e_shoff`, `e_shnum`, `e_shstrndx` and compare against `readelf -h`; only proceed when all three lines agree.
- Inspect raw bytes with `od -Ax -tx1z file`: line the hexdump up with your struct fields—the magic, the class byte, the eight bytes of `e_shoff` are all visible to the naked eye.
- Test name lookup in isolation: once the shstrtab indexing works, print all section names and compare with `readelf -S`; only touch the symbol table after they all match—verify in stages, never debug everything at once. This lab has no algorithmic difficulty—slowing down is the fastest route.

Another trick is 'learning in reverse': feed another locally compiled `.o` file or deliberately tweak an offset in a local test copy—where your code crashes or prints nonsense exposes exactly which layer's assumptions are broken.

### 8. Common Pitfalls

- Using an offset as a pointer: `buf + e_shoff` is the table's address; dereferencing `e_shoff` directly segfaults. Add `buf` before treating any field as a pointer.
- Mixing up the two levels of indirection: `e_shstrndx` is a section-table subscript and `sh_name` is a string-table offset—each needs one hop before reaching the target.
- Assuming `.strtab` follows `.symtab`: you must read `sh_link`; the placement is not fixed.
- Stepping by `sizeof(Elf64_Sym)` instead of `sh_entsize`: they happen to be equal today, but the semantics of the lab follow `sh_entsize`; get used to reading the field.
- Forgetting to open the file in binary mode (text mode mangles bytes on Windows; use `"rb"` on Linux too, to state intent).
- Printing an empty name for symbol zero or section zero and thinking it is your bug—it is the spec-mandated empty string.
- Second-guessing struct alignment: use the provided definitions as-is—no reordering, no `#pragma pack`; the platform ABI decides, and the given definitions are correct.
- Checking only the first 3 magic bytes (`elf`) and missing the leading `0x7f`.
- Output formatting: misaligned spaces, a missing column, mixing decimal and hexadecimal—the judge compares byte-for-byte, so copy the standard dump's look first.
- Confusing the two coordinate systems: section-table indices count from 0, but useful name-table offsets start at 1—mixing them leaves you off by one.
- Bringing 32-bit intuitions (`Elf32_*` sizes) from a 32-bit build: this lab is fixed on ELF64 with struct sizes 64/64/24—print `sizeof` to verify before you start.

### 9. Putting the Tables Back into the Linking Story

So the lab does not degenerate into an 'offset-fetching exercise', put the three tables back into the Lecture 13 story: the compiler emits one `.o` per `.c`, each carrying its own `.symtab`—symbols this file defines (offered outward) and external symbols it references (wanted inward, marked `UND`). When the static linker performs symbol resolution, it is literally matching each file's `UND` entries against other files' `GLOBAL` definitions; the strong/weak rule (`WEAK` yields to `GLOBAL`; duplicate strong definitions are an error) is exactly the binding column you are dumping. So 'reading the symbol table' means more than counting offsets—it means being able to answer: whose functions does this file reference, and who defines them?

Now the section table: relocation is the second half of linking—the linker merges code sections into the final `.text` and data into `.data`, which is impossible without each section's `sh_offset`/`sh_size`/alignment; and the symbol values you dump are still section-relative in a `.o`, only becoming runtime virtual addresses after linking. Having parsed it by hand, you can claim every column of `nm` and `objdump -t`; and when an 'undefined reference to ...' error appears, what surfaces in your mind is no longer a black-box message but a symbol table with an unmatched entry.

To walk a bit farther: the system header `/usr/include/elf.h` is the authoritative source of every constant here (`man elf` documents the whole format), and the starter header is a subset of it; take a dynamically linked program and contrast its `.dynsym`/`.dynstr` (the dynamic symbol table the loader uses at runtime) with this lab's `.symtab`, and you will be able to explain why the 'static linking view' and the 'execution view' are two different sets of tables.

### 10. Self-Check Checklist

- For `sample.elf`, your dump matches the standard output line by line (including empty names and entry zero).
- You can draw the pointer chain 'buf → Ehdr → Shdr[] → shstrtab → name' with your own hand.
- Your code contains no hard-coded offsets about the file layout (no guesses like '.symtab is probably around 0x300').
- Every section resolves a name, including `.shstrtab` itself.
- You tested on another locally compiled `.o` file (even one with `.shstrtab` at a different index) to confirm your code relies solely on header fields and `sh_link` rather than hard-coded indices.
- Each of the six functions (`elf_num_sections`, `elf_section`, `elf_section_name`, `elf_num_symbols`, `elf_symbol`, `elf_symbol_name`) handles its boundary conditions cleanly.
- You ran your implementation on a real system binary like `/bin/true` (or any small executable) without a crash and with sensible output.
- Your code contains zero calls to `readelf`, `libelf`, or `elfutils`—the judge scans for this statically.

After this lab, the 'symbol resolution' and 'relocation' slides of Lecture 13 read much more smoothly—the concepts operate on exactly the tables you just handled by hand. The official lecture slides are in the item resources; to go deeper, give this lab a front end of your own—a 'mini readelf' that pretty-prints the information you parsed.

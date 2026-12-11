# Discussion 2: C & Memory Management — Worksheet (selected)

> This page is a selection from the official UC Berkeley CS61C (Fall 2026) Discussion 2 materials, transcribed by the HINA Association for in-site study: the precheck with the official answers, plus a guide to the official worksheet. The complete official PDFs (worksheet, precheck, and solutions) are linked from this entry. © UC Berkeley CS61C course staff; for internal, non-commercial study use within our school only. The Chinese translation of this page is machine-assisted; in case of any discrepancy the English original prevails. Formatting of code snippets, tables and memory diagrams is simplified here—work from the official PDFs linked from this entry.

## Precheck — C & Memory Management (official)

**1.1** The correct way of declaring a character array is char[] array.

<details><summary>Official answer</summary>

**False.** The correct way is char array[].

</details>

**1.2** True or False: C is a pass-by-value language.

<details><summary>Official answer</summary>

**True.** If you want to pass a reference to anything, you should use a pointer.

</details>

**1.3** In compiled languages, the compile time is generally pretty fast, however the run-time is signif- icantly slower than interpreted languages.

<details><summary>Official answer</summary>

**False.** Reasonable compilation time, excellent run-time performance. It optimizes for a given processor type and operating system.

</details>

**1.4** What is a pointer? What does it have in common with an array variable?

<details><summary>Official answer</summary>

1.4 What is a pointer? What does it have in common with an array variable? As we like to say, “everything is just bits.” A pointer is just a sequence of bits, interpreted as a memory address. An array acts like a pointer to the first element in the allocated memory for that array. However, an array name is not a variable, that is, &arr = arr whereas &ptr != ptr unless some magic happens (what does that mean?).

</details>

**1.5** If you try to dereference a variable that is not a pointer, what will happen? What about when you free one?

<details><summary>Official answer</summary>

1.5 If you try to dereference a variable that is not a pointer, what will happen? What about when you free one? It will treat that variable’s underlying bits as if they were a pointer and attempt to access the data there. C will allow you to do almost anything you want, though if you attempt to access an “illegal” memory address, it will segfault for reasons we will learn later in the course. It’s why C is not considered “memory safe”: you can shoot yourself in the foot if you’re not careful. If you free a variable that either has been freed before or was not malloced/calloced/realloced, bad things happen. The behavior is undefined and terminates execution, resulting in an “invalid free” error.

</details>

**1.6** Memory sectors are defined by the hardware, and cannot be altered. 2 Memory Management C does not automatically handle memory for you, so it’s up to you, the programmer, to allocate, use, and free memory correctly. In each program, an address space is set aside, separated into 2 dynamically changing regions and 2 ‘static’ regions. • The Stack: Stores local variables inside of functions. Data on the stack is garbage collected immediately after the function in which it was defined returns. Each function call creates a stack frame that holds the function’s arguments and local variables. The stack grows downwards with nested function calls (LIFO structure), and shrinks upwards as functions return. • The Heap: Stores memory manually allocated by the programmer with malloc, calloc, or realloc. Used for data that needs to persist after the function returns. Grows upwards in memory to ‘meet’ the stack. Memory on the heap is only freed when the programmer explicitly frees it. Careful heap management is necessary to avoid tricky bugs called Heisenbugs! • Data: Stores data that is a fixed size, like global variables and string literals. Does not grow or shrink through function execution. • Text: Is loaded at the start of the program and does not change after, contains executable instructions and any pre-processor macros. There are a number of functions in C that can be used to dynamically allocate memory on the heap. The following are the ones we use in this class: • malloc(size_t size) allocates a block of size bytes and returns the start of the block. The time it takes to search for a block is generally not dependent on size. • calloc(size_t count, size_t size) allocates a block of count * size bytes, sets every value in the block to zero, then returns the start of the block. • realloc(void *ptr, size_t size) “resizes” a previously-allocated block of memory to size bytes, returning the start of the resized block. • free(void *ptr) deallocates a block of memory which starts at ptr that was previously allocated by the three previous functions. 3 Endianness Machines are byte-addressable, meaning memory is organized as a large array of 1-byte cells, each with its own unique address. A 32b architecture uses 32-bit memory addresses, allowing the addresses to range from 0x00000000 to 0xFFFFFFFF. Typed variables: • Variables have a data type (ex: int, char, float) which determines the kind of data they can store • sizeof(dataType) returns the number of bytes required to store a particular data type in memory Pointers: • A pointer is a variable that stores the memory address of another variable • Declaration: dataType *name; • Dereference operator (*): Fetches the data stored at the memory address the pointer points to. The pointer’s type tells the compiler how many bytes to read. For instance, if p is a pointer to a 4-byte integer variable x, then *p involves fetching 4 bytes starting from the address of x, which is the value of p. Therefore, the value of x and the value of *p are equal. Endianness: • Recall that each data type occupies a fixed number of contiguous bytes in memory. The order in which these bytes are stored depends on the system’s endianness. • Big Endian: the most significant byte of the value of a variable is stored in memory at the lowest address of the chunk of byte cells allocated for that variable • Little Endian: the least significant byte of the value of a variable is stored in memory at the lowest address of the chunk of byte cells allocated for the variable

<details><summary>Official answer</summary>

**False.** The four major memory sectors, stack, heap, data, and text for any given process (appli- cation) are defined by the operating system and may differ depending on what kind of memory is needed for it to run. What’s an example of a process that might need significant stack space, but very little text, data, and heap space? (Almost any basic deep recursive scheme, since you’re making many new function calls on top of each other without closing the previous ones, and thus, stack frames.) What’s an example of a text and data heavy process? (Perhaps a process that is incredibly complicated but has efficient stack usage and does not dynamically allocate memory.) What’s an example of a heap-heavy process? (Maybe if you’re using a lot of dynamic memory that the user attempts to access.)

</details>

**3.1** Fill in the memory contents for each system after initializing arr. Assume arr begins at memory address 0x1000. uint32_t arr[2] = {0xD3ADB33F, 0x61C0FFEE}; (a) Little-Endian System +0 +1 +2 +3 … 0x1000 0x1004 … (b) Big-Endian System +0 +1 +2 +3 … 0x1000 0x1004 …

<details><summary>Official answer</summary>

3.1 Fill in the memory contents for each system after initializing arr. Assume arr begins at memory address 0x1000. uint32_t arr[2] = {0xD3ADB33F, 0x61C0FFEE}; (a) Little-Endian System +0 +1 +2 +3 … 0x1000 0x3F 0xB3 0xAD 0xD3 0x1004 0xEE 0xFF 0xC0 0x61 … (b) Big-Endian System +0 +1 +2 +3 … 0x1000 0xD3 0xAD 0xB3 0x3F 0x1004 0x61 0xC0 0xFF 0xEE …

</details>

## The full worksheet

The full worksheet covers C pointers and memory diagrams, malloc/free pairing, and stack vs heap. The memory-drawing exercises are the exam blueprint; do them on paper before opening the solutions.

Do the precheck first without unfolding the answers, then work through the worksheet from the official PDFs (worksheet + solutions) linked from this entry. The in-site practice questions on this entry re-test the same points interactively.

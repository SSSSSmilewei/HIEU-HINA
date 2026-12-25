> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Introduction

### Learning Outcomes

* Learn characteristics of the C memory layout.
* Differentiate between storage allocation and variable declaration.
* Know where variables are stored in C, i.e., which memory segment data is allocated in.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 05.3 - C Memory Management: Memory Locations" <https://www.youtube.com/embed/Keducx5bp-g?si=tat-NaUsgv7fdlRy>

>
> until 8:37

### C Memory Layout

So far, we have discussed how different data types occupy space (i.e., how the compile-time operator `sizeof` works with different declarations of local variables), but we haven't discussed where all C things live in memory.

#### Memory allocation

In C, there are three ways of allocating storage space in memory:

* **Local variable declaration**: To specify a local variable, declare it inside a function, e.g., in `main()`. Local variables are accessible within the function they are declared in; put another way, a C compiler will only recognize a local variable in its function's **namespace**. These are declared and allocated at compile-time (hence why `sizeof` works).
* **Global variable declaration**: Global variables are declared outside a function. Variables declared in the global **namespace** are accessible to every subroutine (`main()`, `foo()`, etc.). Warning: Do not overuse global variables! While they are useful for accessing shared constants or big tables, you can write the worst code in the world by having a billion globals: you risk accidental edits by different routines, and you remove the power of abstraction between functions. Global variables are declared and allocated at compile-time.
* **Dynamic memory allocation**: Sometimes we won't know how much space we need until we start running a program. For example, we may need to load in data from a file, and we only know how much data is in the file until we read all of its bytes. In this case, we can dynamically allocate memory storage at runtime by calling allocation functions: `malloc` is a common one. Read more [when we discuss heaps](#learning-outcomes-2).

Based on the descriptions above, note that **storage allocation** involves setting aside a block of memory to put data in. **Variable declaration** means allocating a block of memory and also specifying a name with which to refer to that memory. Because variables are typed, variable declaration implicitly specifies the size of the memory block to allocate. While variable declaration always implies storage allocation, the converse is not true (e.g., with dynamic memory allocation).

#### Four regions of memory layout

A C program’s address space contains 4 regions as shown in the figure below.

![Diagram of the C address space with text at the lowest addresses, data above text, heap above data growing upward, and stack at high addresses growing downward. The shaded gap between heap and stack indicates free space available for runtime growth.](/learn/cs61c/assets/c-memory-management-c-mem-layout.webp)

*C program memory layout.*

| Memory Segment | Contents | Memory Management |
| :--- | :--- | :--- |
| **Stack** | local variables, parameters, and return addresses [^stack-info] | automatic; grows _downward_[^stack-sec] |
| **Heap** | dynamically allocated storage | resizes on demand (e.g. `malloc` to allocate storage, `free` to free storage); grows _upward_[^heap-sec] |
| **Data** (aka **Static**)[^data-rodata] | global variables | size is fixed ("static") throughout the whole program |
| **Text** (aka **Code**)[^text] | program code | size is fixed throughout the whole program; data is loaded when program starts |

The names of these four memory segments are hard to memorize at first, so we apologize on behalf of all computer scientists. While the **stack** operates very much like the stack data structure you learned in a Data Structures course, the **heap** is NOT a heap data structure; it is just a "heap of memory." Also, everything is technically data, but the **data** segment specifically refers to global data[^data-rodata]. Finally, the **text** can be remembered because program code should be read-only data, just like how many texts you read in real life are read-only.

Programming in C requires knowing where data is in memory[^java-python-mem]. Otherwise things don’t work as expected. In particular, memory in each of the four regions is **managed** differently. The biggest source of bugs in C is from incorrect assumptions about memory. This lecture is all about learning how memory is managed in order to avoid common bugs. We focus our discussion on the stack and the heap.

[^stack-info]: Because parameters and return addresses are critical to function call and return, they are often stored directly in the CPU where possible—on special hardware called registers (which we talk about later). Because there are only a limited number of such registers, additional parameters and return addresses are stored in memory on the stack until they are needed.
[^stack-sec]: Read more about [the stack](#learning-outcomes-1).

[^heap-sec]: Read more about [the heap](#learning-outcomes-2).

[^data-rodata]: We refer only to the `.data` segment in this course and ignore read-only data. Read more on [Wikipedia](https://en.wikipedia.org/wiki/Data_segment).

[^text]: Read more on [Wikipedia](https://en.wikipedia.org/wiki/Code_segment).

[^java-python-mem]: By contrast, Java and Python both hide locations of objects.

## The Stack

### Learning Outcomes

* Understand how the stack pointer automatically allocates and deallocates stack frames.
* Understand when it is safe to pass pointers into the stack between functions.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 05.3 - C Memory Management: Memory Locations"<https://www.youtube.com/embed/Keducx5bp-g>

>
> 8:37 onwards

### How the Stack Works

The Stack is a contiguous block of memory that starts from high addresses and grows downwards. Every time a function is called, a new **stack frame** is allocated on the stack as a contiguous block of memory. This stack frame includes space for the following:

* local variables declared within the function
* a **return address**, i.e., the instruction address in the text segment that should be next accessed after this function finishes execution [^stack-info]
* function arguments [^stack-info]

[^stack-info]: (same exact footnote as in an [earlier section](#learning-outcomes)) Because parameters and return addresses are critical to function call and return, they are stored directly in the CPU where possible–on special hardware called registers (which we talk about later). Because there are only a limited number of such registers, additional parameters and return addresses are stored in memory on the stack until they are needed.

Allocation and deallocation is incredibly fast on the stack thanks to the **stack pointer**. The **stack pointer** is an internally tracked value[^sp-reg] that tells us the address of the "top of the stack", i.e., the start of the current frame, and thereby determines allocation and deallocation on the stack.

[^sp-reg]: The stack pointer itself must live somewhere. Instead of living in memory, it lives on the CPU in a special hardware register, so that it can be read and updated quickly. This is a detail we handwave for now and discuss in detail later.

The Stack segment manages stack frames like a stack data structure: **Last In, First Out (LIFO)**.
"_Grow_" the stack by moving the stack pointer down to a lower address, thereby pushing on a "new stack frame" (i.e., a new block of memory). "_Shrink_" the stack by moving the stack pointer back up to a higher address, thereby popping off the current stack frame.

In the figure below, notice the stack's **downward** growth means that `fooB()`’s local variables have lower byte addresses than the variables in its caller `fooA()`, and so on.

![Call chain fooA to fooB to fooC is shown beside stacked frames. The stack is built downward as the call chain executes, having fooA on top, followed by fooB and then fooC, and finally the stack pointer sp at the lowest current frame boundary. A downward arrow indicates that new stack frames are allocated toward lower addresses.](/learn/cs61c/assets/c-memory-management-c-stack.webp)

*The stack grows downward. The stack pointer (`sp`) points to the top of the stack, i.e., the address of the current stack frame.*

The slidedeck in the figure above animates allocation and deallocation on the stack via the stack pointer.

> 🎥 Official Lecture Video (YouTube): "Animation that steps through the enumerated text in this section about how the memory stack works. Access [original Google Slides](https://docs.google.com/presentation/d/12ZVT3XK4WGY7nm_Z_9FKaTT1h6YxtwCu-sZMBnAROCc/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vT4VF2QQM8HQDb84y2sg6Bie_PURuJfOZ5yyrFh3AWCJY2lay45Vqy33iN7XIrV1fO2tIb3G7590KcW/pubembed?start=false&loop=false>

*An extended animation of stack memory management in C.*

> **Note:** Explanation of the figure above
>
> 1. `main()` is called as soon as the program loads. One stack frame for `main` is allocated by moving stack pointer `sp` down to the start of this new frame (recall: blocks of memory are referred to by their lowest address).
> 2. `a(0)` is called by `main`. `sp` moves down. Local variables for `a` are initialized in stack memory starting from `sp` and going upwards. `sp` creates enough space to store local variables, whose sizes are known at compile-time. So there is no risk that initializing these variables will spill into `main`'s frame.
> 3. `b(1)` is called by `a`. Stack frame for `b` is allocated right below stack frame of `a`. Stack pointer `sp` moves down to the start of this new frame.
> 4. `c(2)` is called by `b`, etc.
> 5. `d(3)` is called by `c`, etc.
> 6. When `d` finishes executing, "return" control to the caller function `c` by (1) setting the next instruction to execute to the return address[^stack-info], and (2) popping off the stack frame, i.e., updating `sp` to the end of stack frame for `d`, which is also the start of the stack frame for `c`. `c` is now the function to continue executing.
> 7. When `c` finishes executing, return control to `b`, etc.
> 8. When `b` finishes executing, return control to `a`, etc.
> 9. When `a` finishes executing, return control to `main`, etc.
> 10. When `main` finishes executing, `sp` now points to the highest address of the stack, and there are no stack frames left on the stack. End the program.
>

> **Note:** The stack's secret to fast memory management
>
> When a function returns and the stack pointer moves up, the system _**does not** erase the memory_. There is "no time" to zero it out; C is too busy.

Consider the figure above. If you had a secret password like `"Bosco"` stored in a local variable in function `d()`, and function `d()` returns, that `"Bosco"` string is still in memory even though you aren't supposed to access it. You can see this if you follow a pointer to a returned local variable; the first time you print it, it might still show the old value (like `3`), but the next time you call a function like `printf`, that new function call creates its own stack frame and clobbers the old data.

### Passing pointers into the stack

At this point in your programming livelihoods, you have likely found it useful to pass data from one function to another function. We now also know that pointers into the stack may point to _stale data_, if the corresponding local variable's function has already finished executing! In these cases, C will not throw an error, but your program may have undefined behavior.

> **Note:** Declared array names only refer to arrays in their local scope.
>
> Recall that [arrays in C](/courses/cs61c/learn/lec04#learning-outcomes-2) are a way of locally declaring a large block of memory. Now we know that this local declaration means that array declarations allocate space on the stack, and therefore must factor into the fixed size of a function's stack frame. Locally-declared arrays must have known size at compile-time, as shown in [this `sizeof` example](/courses/cs61c/learn/lec04#sizeof-with-arrays).
>
> When array names are passed as arguments to other functions, they **decay** to pointers to memory. Now, we know that arrays will decay to pointers to memory on the _stack_.

> **Tip:** Addresses higher in the stack
>
> It is fine to use pointers into the stack as _function arguments_.

The code snippet below corresponds to the stack memory layout in the figure below. This code structure is common when `load_buf` loads data from, say, a file into a particular memory **buffer**. `main` first allocates `len` bytes of space[^size_t-info] for the buffer in its local variable `buf`, then calls `load_buf`, then processes the data in `buf`.

[^size_t-info]: unsigned integer type big enough to "count" memory bytes.

```c
void load_buf(char *ptr, size_t len) {
  ...
}

int main() {
  ...
  char buf[...];
  load_buf(buf, BUFLEN);
  ...
}
```

![Safe stack-buffer pattern: main allocates local array buf in its own frame and passes a pointer to load_buf in a callee frame below. Because main remains active during the call, load_buf can write into buf safely.](/learn/cs61c/assets/c-memory-management-c-stack-buf-ok.webp)

*`main` passes its own local variable `buf` into a function call `load_buf`.*

All stack frames currently on the stack correspond to function calls that have not finished executing. In the figure above, the `main` stack frame exists until `load_buf` (which `main` calls) returns, and then some. `load_buf` can "trust" that the `len` bytes of stack memory starting at `ptr` will persist throughout execution of the function and can confidently write to this area of the stack.

> **Warning:** Addresses lower in the stack
>
> It is catastrophic to return a pointer into the stack!

The code snippet below corresponds to the perilous stack memory layout in the figure below. Here, `main` still wants to load and process data from a file, but it does so by first making the buffer in a `make_buf` function call, then calls `foo` to process the data.

```c
char *make_buf(size_t len) {
    char buf[len];
    return buf;
}
void foo(char *ptr2, size_t len) { ... }
int main(){
   char *ptr = make_buf(BUFLEN); 
   foo(ptr, BUFLEN);
   ...
}
```

![Unsafe returned-stack-pointer pattern shown in two panels: on the left, make_buf creates local buf and returns its address to main; on the right, a later call to foo reuses that lower stack region. Pointer ptr in main now dangles and may reference overwritten data.](/learn/cs61c/assets/c-memory-management-c-stack-buf-bad.webp)

*Left: Stack layout when `make_buf` returns. Right: Stack layout when `foo` is executing.*

`main` has a local variable pointer `ptr`. In Line 7, `ptr` is updated to an address within `make_buf`, which has _already returned_. We call this a **dangling reference**, because `ptr` points to deallocated memory.

The address stored in `ptr` is a location of the stack _below_ the `main` stack frame. When `foo` gets called in Line 8, the `foo` stack frame will reference the memory below the `main` stack frame, right where `ptr` supposedly points to! There is no guarantee that the `len` bytes at the address `ptr` will not be used for other data. 

While we _could_ hack together something that works for this toy example, consider that there may be many additional functions called between `main` and `foo`. If `foo` itself calls a system function, say, `printf`, then there is even less chance that `ptr` is not corrupted by other function calls.

Above all, remember that memory lower in the stack is overwritten when other functions are called.

## The Heap

### Learning Outcomes

* Contrast the heap's dynamic memory with stack memory.
* `free` every block allocated with `malloc`, `realloc`, or `calloc`
* Practice reading Linux `man` pages to determine specific behavior of C `stdlib` functions.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 05.1 - C Memory Management: Dynamic Memory Allocation" <https://www.youtube.com/embed/J6mhHw7UTPM?si=uK2zpU_N6wkfs5zv>

>
> Until 9:36

### Dynamic memory allocation on the heap

Dynamic storage on the heap comes in handy when we must maintain persistent, resizable memory across function calls, such as when we write programs to build data structures through different function calls.

The closest analogy in Java is use of the Java keyword `new`, which dynamically allocates memory for an object. However, Java has a background garbage collector which frees dynamically allocated objects when they are unused. In C, we need to manually free space on the heap; we even need to manually resize space if we run out. These key differences lead to the biggest source of C memory leaks and bugs in more complex programs beyond the scope of this course.

Memory on the heap is managed with the help of standard C library functions in `stdlib.h`:

* `malloc`: **m**emory **alloc**ation, i.e., allocate a memory block on the heap
* `free`: free memory on the heap
* `realloc`: reallocate previously allocated memory blocks to a larger or smaller memory block on the heap.

Let's first describe heap operation at a high-level, then dive into the function signatures for each of these functions. This will inform potential pitfalls and details that we did not need to consider with stack memory.

### Heap operation

Let's first describe the heap in contrast to the stack. Dynamic memory (that is, storage in the heap) can be allocated (`malloc`-ed), resized (`realloc`-ed), and deallocated (`free`-d) during program runtime. We therefore do not necessarily need to know all sizes of memory blocks on the heap at compile-time; contrast this with the stack, where each local variable size must be determined first in order to determine the size of each stack frame.

The stack is a relatively small pool of memory, and memory blocks are allocated as stack frames, which are adjacent to one another. By contrast, the heap is typically **huge**–much larger than the stack—and memory blocks are not necessarily allocated in contiguous order.

The precise location of heap memory blocks is delegated to a built-in heap allocator implemented in the C standard library (read more in this chapter's [optional section](#learning-outcomes-3)). The figure below visualizes how a heap allocator might handle four memory requests.

1. Request R1: `malloc` 100 bytes of space. The heap allocator finds a block low in the heap.
1. Request R2: `malloc` 10 bytes of space. The heap allocator finds a block close to R1.
1. `free` the 100 bytes of space from request R1. The heap allocator marks the original block deallocated and available for future requests.
1. Request R3: `malloc` 50 bytes of space. The heap allocator may choose to allocate part of the block originally allocated for R1, or it may choose to put it somewhere entirely new. Both of these risk **fragmenting** the heap, preventing contiguous blocks for future requests.

![Four-step heap-allocation timeline: request R1 allocates 100 bytes, request R2 allocates 10 bytes, R1 is freed, then request R3 for 50 bytes may be placed in either a reused lower hole or a separate upper region. The figure illustrates allocator choice and potential fragmentation.](/learn/cs61c/assets/c-memory-management-c-heap.webp)

*A heap allocator handling requests R1, R2, R3 and a `free`, potentially fragmenting the heap.*

We do not expect you to know how a heap allocator decides where to allocate memory (see this chapter's [optional section](#learning-outcomes-3) if you are curious). Instead, know that we must be careful: Don't assume *anything* about the memory locations we get back from heap functions. We can only trust that a single request will return a contiguous block of memory; however, back-to-back heap memory requests can result in blocks that are quite far apart.

### C `stdlib` functions for heap management

#### `void *malloc(size_t n)`

`malloc` is a function that takes in the number of bytes you want and returns a pointer to **uninitialized space**. In other words, the `n` bytes starting at that pointer initially contains garbage.

* **Parameter** `size_t n`: An unsigned integer type big enough to "count" memory bytes.
* **Return**: `void *` pointer, i.e., a pointer to generic space (read more in a [future section](#learning-outcomes)). A return value `NULL` indicates there is no more memory available on the heap.

Assuming size of objects can lead to misleading, unportable code, so we use `sizeof` in the below examples[^explicit-typecast].

```c
typedef struct { ... } treenode_t; 
treenode_t *tp = malloc(sizeof(treenode_t)); 
if (!tp) { ... }
```

```c
uint32_t *ptr = malloc(20*sizeof(uint32_t));
if (!ptr) { ... }
```

[^explicit-typecast]: The **implicit typecast** shown in this section casts the return value of `malloc` from type `(void *)` to, say, `(treenode_t *)` and assumes it works. In **modern C, the implicit typecast is fine**. In pre-ANSI C, however, implicit pointer typecasting produces a warning, so **explicit** typecast syntax like `treenode_t *tp = (treenode_t *) malloc(sizeof(treenode_t)` is preferred. Finally, C++ is a different language entirely, and such implicit pointer typecasts will produce errors. These differences are important to keep in mind when you are porting C code between systems. Read more on [StackOverflow](https://stackoverflow.com/questions/605845/should-i-cast-the-result-of-malloc-in-c/33047365#33047365).

**Check for `NULL`**: We always want to check if `malloc` succeeds, so that we can safely exit instead of crashing. Contrast this failure mode with that of `main`, where returning a zero is success. Here, we know there is precisely one value that will never be a valid memory address: `NULL`, which upon access crashes your program.

**Typecast `malloc`'s return value**. Generally, we will **typecast** the returned generic pointer to a typed pointer. This means we will interpret the address returned by `malloc` as the location of a particular variable type. For example, if we are allocating heap space for a `uint32_t` array, typecasting to a `uint32_t *` pointer will facilitate pointer arithmetic, array access, and integer operations.

> **Tip:** Quick Check
> Consider the struct allocation code above. What is allocated on the heap, if any? What about on the stack, if any?

> **Note:** Show Answer
>
> * Line 1: `typedef struct` does not allocate memory. It simply defines `treenode_t`.
> * Line 2, RHS (right-hand side): `malloc(sizeof(treenode_t))` allocates `sizeof(treenode_t)` bytes of memory on the heap.
> * Line 2, LHS (left-hand side): `treenode_t *tp` is a **local variable**. This declaration allocates at least `sizeof(tp)` (i.e., the size of a pointer) onto the stack frame. Based on just the C code, we can't specify exactly how much data is allocated for the full stack frame, but it must be at least `sizeof(tp)` unless the C compiler decides to optimize with hardware registers (more later).

#### `void free(void *ptr)`

`free` is a function that takes in a pointer on the heap to free.

* **Parameter `void * ptr`**: A pointer containing an address originally returned by `malloc`/`realloc`.
* **Returns**: No return value.

Because the C heap does not do automatic garbage collection, as C programmers we must always `free` memory that we allocate on the heap. A good analogy draws from the film [_Godfather_ (1972)](https://www.imdb.com/title/tt0068646/)[^godfather]:

> ... It's almost like going to the Godfather and asking for a favor.
> 
> You: [_clasps hands_] Godfather...I would like some some memory from you...
> 
> Godfather: [_strokes pet cat_] Some day–and that day may never come–I may call on you to do a favor for me. But until that day, I will give you this with `malloc` under the contract that you must free it when you are done...

[^godfather]: Watch the lecture video for a good [_Godfather_ (1972)](https://www.imdb.com/title/tt0068646/) impression. Timestamp 3:24

```c
uint32_t *ptr = malloc(20*sizeof(uint32_t));
...
free(ptr); // implicit typecast to (void *)
```

If you do not `free` memory, you risk **memory leaks**–meaning that memory is allocated but never accessed on the heap, and you will eventually run out of memory. For long-running programs like servers, memory leak errors may lead to hard-to-debug crashes way, way into runtime.

If you do not `free` memory _properly_, your program will crash or behave very strangely later on, causing bugs that are VERY hard to figure out. Here's the corresponding segment of the Linux manual page (type in the command `man free`):

```
The free() function shall cause the space pointed to by ptr to be
deallocated; that is, made available for further allocation. If
ptr is a null pointer, no action shall occur. Otherwise, if the
argument does not match a pointer earlier returned by a function
in POSIX.1‐2008 that allocates memory as if by malloc(), or if the
space has been deallocated by a call to free() or realloc(), the
behavior is undefined.
```

In other words, when you free memory: pass in the original address returned from `malloc`, and do not "double free". These arguments will produce undefined behavior. Above, the start of the `malloc`-ed heap block is the address stored in `ptr`. While passing in `ptr+1` to `free` would still technically point to somewhere within this memory block, depending on how `free` is implemented, `free(ptr+1)` may crash the program...or worse...

Why does the heap not check for these mistakes in runtime? In C, memory allocation is simply so performance-critical that there just isn't time to do this. The usual result is that you somehow corrupt the memory allocator's internal structure, and you won't find out until much later on in a totally unrelated part of your code. It's like not brushing your teeth regularly; you'll pay for it years later, and via symptoms not related to your teeth...

#### `void *realloc(void *ptr, size_t size)`

`realloc` is a function that resizes a previously allocated block at ptr to a new size. In doing so, it _may_ need to copy all data to a new location.

* **Parameter `void *ptr`**: A pointer containing an address originally returned by `malloc`/`realloc`, OR the value `NULL`.
* **Parameter `size_t size`**: An unsigned integer type big enough to "count" memory bytes.
* **Return**: `void *` pointer, i.e., a pointer to generic space. A return value `NULL` indicates there is no more memory available on the heap.

From the Linux `man` page:

```
If ptr is a null pointer, realloc() shall be equivalent to
malloc() for the specified size.

If ptr does not match a pointer returned earlier by calloc(),
malloc(), or realloc() or if the space has previously been
deallocated by a call to free() or realloc(), the behavior is
undefined.

The order and contiguity of storage allocated by successive calls
to realloc() is unspecified. The pointer returned if the
allocation succeeds shall be suitably aligned so that it may be
assigned to a pointer to any type of object and then used to
access such an object in the space allocated (until the space is
explicitly freed or reallocated). Each such allocation shall yield
a pointer to an object disjoint from any other object. The pointer
returned shall point to the start (lowest byte address) of the
allocated space. If the space cannot be allocated, a null pointer
shall be returned.

...

RETURN VALUE
Upon successful completion, realloc() shall return a pointer to
the (possibly moved) allocated space. If size is 0, either:

*  A null pointer shall be returned and, if ptr is not a null
    pointer, errno shall be set to an implementation-defined
    value.

*  A pointer to the allocated space shall be returned, and the
    memory object pointed to by ptr shall be freed. The
    application shall ensure that the pointer is not used to
    access an object.
```

The below code discusses each of these points:

```c
uint32_t *ip;

/* 1 */
ip = realloc(NULL, 10*sizeof(uint32_t));
if(!ip) { ... } // check for NULL
...

/* 2 */
ip = realloc(ip, 20*sizeof(uint32_t));
if(!ip) { ... } // check for NULL
...

/* 3 */
realloc(ip, 0);
```

> **Note:** Explanation
>
> As with `malloc`, we always want to check if the pointer returned from `realloc` is `NULL`, which would mean we've run out of memory. We do this for both Cases 1 and 2.
>
> 1. Line 4: Equivalent to `ip = malloc(10*sizeof(uint32_t));`
> 1. Line 9: Reallocate the original 10-`uint32_t`-sized block to a block that can store 20 `uint32_t`'s. In doing so, the updated block retains the contents of the first 10 elements, or whatever was in the original block. Because the address of the updated block may be different from the original block, update `ip` to the new address. The heap allocator will free the original block if relocation occurs, so the programmer is simply responsible for freeing the new block.
> 1. Line 14: Equivalent to `free(ip);` for some implementations of `free`.

#### `void *calloc(size_t nelem, size_t elsize);`

Many C programmers prefer to use `calloc` for allocating memory because, unlike `malloc`, it **initializes** all bits in the allocated block to zero. From the `man` page:

```
The calloc() function shall allocate unused space for an array of
nelem elements each of whose size in bytes is elsize.  The space
shall be initialized to all bits 0.
```

Like with `malloc` and `realloc`, any pointer returned by `calloc` should be always checked for `NULL` first.

### When Heap Memory Goes Bad

Working with the heap is tricky. Memory can be allocated / deallocated at any time! Some pitfalls:

* **Memory leak**: You forget to deallocate unused heap memory.
* **Use after free**: You free a memory block but still use that pointer somewhere later.
* **Double free**: You free the same memory twice.

> **Tip:** Quick Check
>
> How many memory management errors are in this code? 0, 1, 2, 3, or something else?
>

```c
void free_mem_x() {
  int fnh[3];
  ...
  free(fnh); 
}

void free_mem_y() {
  int *fum = malloc(4*sizeof(int));
  free(fum+1);
  ...
  free(fum);
  ...
  free(fum);
  }
```

> **Note:** Show Answer
>
> There are 3 errors:
>
> * Line 4: `free()` on stack-allocated memory
> * Line 9: `free()` on memory that isn’t the pointer from `malloc()`
> * Line 13: Double `free()`

#### Memory leak / Failure to `free()`

The runtime does not check for the programmer’s failure to manage memory. Memory is so performance-critical that early C language designers effectively decided there isn’t time to check and manage memory in the background. The usual result of failing to manage your own memory is that you corrupt heap allocator’s internal structure, and you find out much later in a totally unrelated part of your code!

A **memory leak** is a failure to `free()` allocated memory.

* Initial symptoms. Nothing. Until you hit a critical point, memory leaks aren’t actually a problem.
* Later symptoms: Performance mysteriously falls off a cliff. Memory hierarchy behavior tends to be great just up until it isn’t, then it hits several cliffs.
* …and then your program is killed off! Because the operating system (OS) says "no" when you ask for more memory. We discuss this when we talk about virtual memory.

#### Use after free

Recall that a **dangling reference** is when you keep using a pointer, even after it has been deallocated. In the below code, Line 7 has a dangling reference because it uses `foo` after it has already been freed in Line 5.

```c
int *foo;
… 
foo = malloc(sizeof(int));
…
free(foo);
…
bar(foo); // !!!
```

Reads after the free may be corrupted! If something else takes over that memory, your program will probably read the wrong information. A dangling reference to already-freed memory can also corrupt other data, causing your program to crash _much_ later.

#### Double Free

From the `man` pages (`man malloc`):

```
The  free() function frees the memory space pointed to by ptr,
which must have been returned by a previous call to malloc(),
calloc(),  or realloc().  Otherwise, or if free(ptr) has 
already been called before, undefined behavior occurs.  If 
ptr is NULL, no operation is performed.
```

The precise nature of the so-called "undefined behavior" depends on your program and your architecture but can include use-after-free (as before) or corrupting internal heap data (depending on how the heap allocator is implemented on your machine).

#### Forgetting realloc() Can Move Data

From the `man` pages (`man malloc`):

```
The realloc() function returns a pointer to the newly allocated 
memory, which is suitably aligned for any built-in type, or 
NULL if the request failed.  The returned pointer may be the 
same as ptr if the allocation was not moved (e.g., there was 
room to expand the allocation in-place), or different from ptr 
if the allocation was moved to a new address.
```

**Example**: The following code calls `realloc` in Line 3 without reassigning the `nums` pointer. In this case, if `realloc` reassigns the block, then `nums` could now point to invalid memory; furthermore, we would also no longer have a pointer to the newly allocated block.

```c
int *nums = malloc(10*sizeof(int));
int *g = nums;
realloc(nums, 20*sizeof(int));
```

The following code tries to fix the issue above by correctly reassigning `nums` in Line 3. However, because `g` still has the old value of `nums`, now `g` could point to invalid memory, since there is now no guarantee that `g == nums`.

```c
int *nums = malloc(10*sizeof(int));
int *g = nums;
nums = realloc(nums, 20*sizeof(int));
```

### Valgrind

In general, to catch memory management errors, use tools like [Valgrind](https://valgrind.org/). Valgrind slows down your program by an order of magnitude, but is invaluable for testing and debugging C code. It adds many checks to catch most errors (but not all), including the most common cases described in this chapter: memory leaks, misusing `free()`, and writing over the ends of the arrays.

## Implementing Heap Memory

### Learning Outcomes

This section is included as bonus content and is not tested. If you are curious about implementing your own heap allocator, take CS 162: Operating Systems!

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 05.4 - C Memory Management: Memory Management" <https://www.youtube.com/embed/Sq5tSeWfnGY?si=lhSSc2EofyEeO4ar>

>

> The official notes here embed content from another section (#sec-os-overview), which is not duplicated on this site; see the original course notes:<https://notes.cs61c.org/content/c-memory-management/>

### Designing a Heap Allocator

Managing the heap is tricky. While you don't have to worry about the OS moving things around, you do have to manage your own size requests and how you work with that memory.

An ideal design:

* Has fast implementations of `malloc` and `free`
* Produces minimal overhead, i.e., the "bookkeeping" required to track memory.
* Avoids **fragmentation**, i.e., where most of free memory is in many small chunks. This implies many free bytes but an inability to satisfy a large request since the free bytes are not contiguous in memory.

**External fragmentation**: If you request 100 bytes (R1) and then 1 byte (R2), and then you free R1, your memory is now fragmented into two separate areas. When a third request (R3) comes in, the system has to be smart about where to put it based on past patterns.

### The K&R Malloc/Free Implementation

One implementation of a heap allocator is from Section 8.7 of K&R. This code uses some C language features we haven’t discussed and is written in a very terse style; don’t worry if you can’t decipher the code.

Bookkeeping: Each block of memory has a header that contains the **size** of the block and a **pointer to the next block**. This creates a **circular linked list** of all free blocks.

`malloc()`: When you make a request, the system searches this free list to see if it can serve the memory you want. If it walks the whole list and finds nothing, more memory is requested from the operating system. If the OS can’t satisfy the request, it returns `NULL`, signaling that the request failed.

`free()`: Checks if the blocks adjacent to the freed block are also free. If so, the adjacent free blocks are merged (**coalesced**) into a single, larger free block. Otherwise, the freed block is just added to the free list.

It’s important to realize that malloc is not "instant" like a stack array allocation, which takes about one clock cycle. malloc is a function call, meaning the stack has to grow just to call it, and then malloc has to perform the internal mechanics of walking that circular list. In the worst case, it might take a long time to search the entire list only to return `NULL`, causing your program to stall.

### Choosing a block in `malloc`

If there are multiple free blocks of memory that are big enough for some request, how do we choose which one to use? There are three common strategies:

1. **Best Fit**: This searches the entire list to find the block whose size is closest to what you asked for. While this provides the tightest fit, it often leaves behind tiny "slivers" of memory (like a 4-byte gap if you asked for 100 bytes from a 104-byte block), which makes the free list grow longer and longer.
2. **First Fit**: You grab the first block you find that is big enough. It’s fast, but it tends to create a lot of small "pebbles" or slivers at the beginning of the list that you have to skip over later.
3. **Next Fit**: This is like First Fit, but instead of starting at the beginning of the list every time, it resumes searching from where it stopped last time. This helps distribute the "pebbles" more evenly throughout the list.

## Summary

### And in Conclusion$\dots$

C does not automatically handle memory for you, so it’s up to you, the programmer, to allocate,
use, and free memory correctly. In each program, an address space is set aside, separated into 2
dynamically changing regions and 2 ‘static’ regions.

* **The Stack**: Stores local variables inside of functions. Data on the stack is automatically reclaimed—
immediately after the function in which it was defined returns. Each function call creates a stack
frame that holds the function’s arguments and local variables. The stack grows downwards with
nested function calls (LIFO structure), and shrinks upwards as functions return.
* **The Heap**: Stores memory manually allocated by the programmer with malloc, calloc, or
realloc. Used for data that needs to persist after the function returns. Grows upwards in
memory to ‘meet’ the stack. Memory on the heap is only freed when the programmer explicitly
frees it. Careful heap management is necessary to avoid tricky, hard-to-reproduce bugs (Heisenbugs).
* **Data (or Static)**: Stores data that is a fixed size, like global variables and string literals. Does not
grow or shrink through function execution.
* **Text (or Code)**: Is loaded at the start of the program and does not change after, contains
executable instructions and any pre-processor macros.

There are a number of functions in C that can be used to dynamically allocate memory on the
heap. The following are the ones we use in this class:

* `malloc(size_t size)` allocates a block of size bytes and returns the start of the block. The time it takes to search for a block is generally not dependent on size.
* `calloc(size_t count, size_t size)` allocates a block of `count * size` bytes, **sets every value in the block to zero**, then returns the start of the block.
* `realloc(void *ptr, size_t size)` "resizes" a previously-allocated block of memory to
`size` bytes, returning the start of the resized block.
* `free(void *ptr)` deallocates a block of memory which starts at `ptr` that was previously
allocated by the three previous functions.

Be careful when allocating buffers on the stack and heap! The heap is the biggest source of subtle bugs in C code.

Take CS 162 for more!

### Textbook Reading

K&R 7.8.5, 8.7

### Additional References

* Professor Emeritus Brian Harvey's [notes on C](https://inst.eecs.berkeley.edu/~cs61c/resources/HarveyNotesC1-3.pdf)
* Professor Emeritus Paul Hilfinger's [notes on memory management](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/pnh.stg.mgmt.pdf)

### Exercises

Check your knowledge!

#### Conceptual Review

**Official exercises (think it through yourself first, then expand the solution to compare)**

1. **True/False**: Memory sectors are defined by the hardware, and cannot be altered.

<details>
<summary>Official Solution</summary>

**False.** The four major memory sectors, stack, heap, static/data, and text/code for any given process (application) are defined by the operating system and may differ depending on what kind of memory is needed for it to run.

</details>

**Official exercise (think for yourself first, then expand the solution to compare)**

2. What's an example of this process that might need significant stack space, but very little text, static data, and heap space?

<details>
<summary>Official Solution</summary>

(Almost any basic deep recursive scheme, since you're making many new function calls on top of each other without closing the previous ones, and thus, stack frames.)

</details>

**Official exercise (think for yourself first, then expand the solution to compare)**

3. What's an example of a text- and static data- heavy process?

<details>
<summary>Solution (official)</summary>

(Perhaps a process that is incredibly complicated but has efficient stack usage and does not dynamically allocate memory.)

</details>

**Official exercise (think for yourself first, then expand the solution to compare)**

4. What's an example of a heap-heavy process?

<details>
<summary>Solution (official)</summary>

(Maybe if you're using a lot of dynamic memory that the user attempts to access.)

</details>
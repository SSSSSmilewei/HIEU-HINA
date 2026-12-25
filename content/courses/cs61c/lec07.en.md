> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Introduction

> **Note:** ⚠️⚠️⚠️ Looking for IEC Prefixes?
> IEC Prefixes like MiB, GiB are not technically C material but were covered in this lecture. They are linked in the sidebar at the bottom: [IEC and Base-10 Prefixes](#learning-outcomes-3).

### Learning Outcomes

* Identify generic functions used in heap memory management.
* Understand why generics support general-purpose code in C.

In this chapter, we practice our C memory skills with two more concepts involving pointers.

As mentioned in a [previous chapter](/courses/cs61c/learn/lec04#learning-outcomes-1), normally pointers can only point to one type. Declaring `int *p;` tells us that `p` should point to an `int` value, and it also determines `p`'s operation with operators like pointer arithmetic (what byte stride to adjust by) and dereferencing (how many bytes to read).

In this section, we discuss the `void *` pointer, a **generic pointers** that can point to anything. Generics support general-purpose code by reducing **code duplication**. Generics are used throughout C to sort an array of any type, search an array of any type, free memory containing data of any type, and more.

By defining one function for each of these use cases, we can call that function across variable types. This helps us make improvements in a single place, instead of multiple very similar places. In doing so, we must further understand memory so that we avoid bugs when writing our own generics.

We have two goals for generics:

1. Generics should generally regardless of argument type.
1. Generics should work by accessing blocks of memory, regardless of the data type stored in those blocks.

The first of these is self-evident; the second will become clear [later](#learning-outcomes-1).

### Generic functions in standard C libraries

While we said that we would use generics sparingly to avoid program bugs, you have already encountered your first generics! Check out the `stdlib.h` heap memory management functions:

* `void *malloc(size_t n)`
* `void free(void *ptr)`
* `void *realloc(void *ptr, size_t size)`

These functions are **generic functions** (or **generics**[^java] for short) because they do not assume anything about the type of the memory being allocated or freed. As described in a [previous section](/courses/cs61c/learn/lec05#learning-outcomes-2), we cast the return values of `malloc` and `realloc` calls to the appropriate pointer types and use them in local, typed pointer variables.

[^java]: Java also supports generics to (among other things) support the creation of data structures that can hold any reference type, e.g.,  `DataStructure<T>`

### Motivation: `swap_int`, `swap_short`, `swap_string`

#### `swap_int`

Suppose we write a function `swap_int` for swapping integers:

```c
void swap_int(int *ptr1, int *ptr2) {
  int temp = *ptr1;
  *ptr1 = *ptr2;
  *ptr2 = temp;
}
```

Because C is pass-by-value, in order to swap integers declared in a different function scope, we pass in arguments as pointers. For example, we could call `swap_int` as follows:

```c
int x = 2;
int y = 5;
swap_int(&x, &y);
```

The slidedeck below traces through a toy example that assumes that initially, `x` stores `2` at address `0x100` and `y` stores `5` at `0x104`. After the `swap_int` call, `x` and `y` are still at the same addresses but have swapped values to `5` and `2`, respectively.

> 🎥 Official Lecture Video (YouTube): "Animation that steps through the enumerated text in this section motivating swap_int, swap_short, and swap_string. Access [original Google Slides](https://docs.google.com/presentation/d/1pjgFhJh-Rx3CapS7gbUSkjjqCC3OrL9k7MMT14lau8o/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vSPi9zeMb9_6MHbefYmj3qLUG360ZXXl6jFvy4nCSf5dhSJN7BmIVoT5x2LWBnNAUktlzvhtYoNuZ2G/pubembed?start=false&loop=false>

Click below to show the explanation of the animation.

> **Note:** Explanation
>
> The function `swap_int` leverages pointer dereferencing and its own `temp` local variable to update the correct values in memory.
>
> * Function call: The _addresses_ of the local variables `x` and `y` are passed to the `swap_int` function call as `ptr1` and `ptr2`, respectively. `ptr1` stores address `0x100`, and `ptr2` stores address `0x104`.
> * [Line 2](#swap_int): The local variable `temp` makes a copy of the value at `ptr1`, which is `2` (currently stored at address `0x100`).
> * [Line 3](#swap_int): Set the value at `ptr1` to a copy of the value at `ptr2`. The right-hand side, `*ptr2`, dereferences `ptr2` and evaluates to `5` (because those are the `int` bytes at the address `0x104`). The left-hand side, `*ptr1`, denotes the target location—the integer bytes at address `0x100`.
> * [Line 4](#swap_int): Set the value at `ptr2` to a copy of `temp`. The right-hand side evaluates to an `int`—the value `2`. The left-hand side, `*ptr2`, denotes the target location to store these bytes—at address `0x104`.

#### `swap_short`

Next we write a function `swap_short` for swapping shorts (the integer type, not the fashion statement):

```c
void swap_short(short *ptr1, short *ptr2) {
  short temp = *ptr1;
  *ptr1 = *ptr2;
  *ptr2 = temp;
}
```

Aside from the type declarations of `ptr1`, `ptr2`, and `temp`, the logic remains similar.

#### `swap_string`

The logic is still similar with `swap_string`, which "swaps strings". 

```c
void swap_string(char **ptr1, char **ptr2) {
  char *temp = *ptr1;
  *ptr1 = *ptr2;
  *ptr2 = temp;
}
```

Instead of making copies of `char` bytes, this function swaps the addresses of two `char *` variables (i.e., pointers to C strings). We could call `swap_string` with the below code.

```c
char *s1 = "CS";
char *s2 = "61C";
swap_string(&s1, &s2);
```

fig-swap-string-before illustrates a toy example of memory at the start of the call to `swap_string`; fig-swap-string-after illustrates the memory right before the call returns.

![Initial swap_string state: ptr1 and ptr2 point to variables s1 and s2, where s1 stores address 0x0FACE0 for string CS and s2 stores address 0x0ABBA0 for string 61C, both with a null terminator.](/learn/cs61c/assets/c-generics-swap-string-before.webp)

*`swap_string` is called.*

![Final swap_string state before return: s1 now stores 0x0ABBA0 and points to string 61C, while s2 stores 0x0FACE0 and points to string CS; the string data in memory is unchanged.](/learn/cs61c/assets/c-generics-swap-string-after.webp)

*Right before `swap_string` call returns.*

Click below to show the explanation of fig-swap-string-before and fig-swap-string-after.

> **Note:** Explanation
>
> fig-swap-string-before:
>
> * [Function call](#swap_string): The _addresses_ of the variables `s1` and `s2` are passed to the `swap_string` function call as `ptr1` and `ptr2`, respectively. The variables are of type `char *`, therefore pointers to these variables are of type `char **`. `ptr1` stores address `0x7F...F0`; `ptr2` stores address `0x7F...F4`.
> * `s1` is a pointer to a string located at `0x0FACE0`. `s1` stores the value `0x0FACE0` at address `0x7F...F0`.
> * `s2` is a pointer to a string located at `0x0ABBA0`. `s2` stores the value `0x0ABBA0` at address `0x7F...F4`.
>
> fig-swap-string-after:
>
> * [Line 2](#swap_string): The local variable `temp` makes a copy of the value at `ptr1`, which is `0x0FACE0`.
> * [Line 3](#swap_string): Set the value at `ptr1` to a copy of the value at `ptr2`. The right-hand side, `*ptr2`, dereferences `ptr2` and evaluates to `0x0ABBA0` (because those are the bytes at the address `0x7F...F4`). The left-hand side, `*ptr1`, denotes the target location–the bytes at address `0x7F...F0`.
> * [Line 4](#swap_string): Set the value at `ptr2` to a copy of `temp`. The right-hand side evaluates to the value `0x0FACE0`. The left-hand side, `*ptr2`, denotes the target location to store these bytes–at address `0x7F...F4`.
>

#### Can we write a generic swap?

These three functions demonstrate that at a high level, swapping two values of the same data type follow the same logic. We would like to write a function that can perform a **generic swap**. Let's read on!

## Generics

> **Note:** ⚠️⚠️⚠️ Looking for IEC Prefixes?
> IEC Prefixes like MiB, GiB are not technically C material but were covered in this lecture. They are linked in the sidebar at the bottom: [IEC and Base-10 Prefixes](#learning-outcomes-3).

### Learning Outcomes

* Understand why generic pointers (`void *`) cannot be dereferenced
* Use `memcpy` and `memmove` to access memory in generic functions

In this section, we focus on implementing **generic** swap. Recall our goals for generic functions from the [introduction](#learning-outcomes):

1. Generics should work regardless of argument type.
1. Generics should work by accessing blocks of memory, regardless of the data type stored in those blocks.

We translate these high-level ideas into pseudocode for generic swap:

```c
void swap(void *ptr1, void *ptr2) {
  // 1. store a copy of data1 in temporary storage

  // 2. copy data2 to location of data1

  // 3. copy data in temporary storage to location of data2
}
```

The above parameters approximately achieve the first of our goals for generic functions. By declaring `ptr1` and `ptr2` as generic pointers with `void *`, we effectively assume there is some data at the locations that `ptr1` and `ptr2` point to that need to be swapped. (We will see later that some adjustments to this function signature are necessary.)

What about the function body? Our [`swap_int` function](#swap_int) function from earlier uses the dereference operator (`*`) to read and write data to and from the memory pointed to by `ptr1` and `ptr2`. We will see in this section that dereferencing generic pointers _will not work_, and we must use explore other operations for accessing memory.

### You cannot dereference `void *`

It is natural to want to write a generic swap function following the pattern of `swap_int`, `swap_short`, and `swap_string` from [earlier](#motivation-swap_int-swap_short-swap_string). However, the following code will _not_ work:

```c
/* produces compiler errors */
void swap_faulty(void *ptr1, void *ptr2) {
  void temp = *ptr1;
  *ptr1 = *ptr2;
  *ptr2 = temp;
}
```

When we attempt to compile with `gcc`, the compiler is _not happy_:

```
$ gcc -c -o swap.o swap.c -Wall -std=c99 -g
swap.c: In function ‘swap_faulty’:
swap.c:10:8: error: variable or field ‘temp’ declared void
   10 |   void temp = *ptr1;
      |        ^~~~
swap.c:10:15: warning: dereferencing ‘void *’ pointer
   10 |   void temp = *ptr1;
      |               ^~~~~
swap.c:10:15: error: void value not ignored as it ought to be
   10 |   void temp = *ptr1;
      |               ^
swap.c:11:3: warning: dereferencing ‘void *’ pointer
   11 |   *ptr1 = *ptr2;
      |   ^~~~~
swap.c:11:11: warning: dereferencing ‘void *’ pointer
   11 |   *ptr1 = *ptr2;
      |           ^~~~~
swap.c:11:9: error: invalid use of void expression
   11 |   *ptr1 = *ptr2;
      |         ^
swap.c:12:3: warning: dereferencing ‘void *’ pointer
   12 |   *ptr2 = temp;
      |   ^~~~~
swap.c:12:9: error: invalid use of void expression
   12 |   *ptr2 = temp;
      |         ^
```

There are two main reasons this code won't work. First, we cannot declare untyped variables, so a declaration like `void temp;` errors. Second, dereferencing `void *` pointers _does not yield_ [_anything usable_](https://www.gnu.org/software/c-intro-and-ref/manual/html_node/Void-Pointers.html).

Consider what it means to dereference a pointer, say, declared and initialized as `int32_t *p = ...;`. This means that `p` is an address of an `int32_t` value, so dereferencing with `*p` _accesses those 4 bytes of memory_. This allows the compiler to translate later statements like `(*p) + 4` into integer arithmetic, _because it knows that `*p` is an `int32_t`-typed value_.

> **Tip:** You can only dereference typed pointers!
> To dereference a pointer, we must know the number of bytes to access in memory at **compile time**. Generic pointers (`void *`) **cannot** use the dereference operator!

> **Note:** You _can_ dereference `void **`!
>
> By contrast, `void **` is **not** a generic pointer, because it points to a known type. It is terribly confusing that the following code compiles and runs fine:
>

```c
void **doubleptr = …;
printf("%p\n", *doubleptr);
```

>
> Note that the size of _any_ pointer is known at compile-time, because all pointers are word-sized. `sizeof(*doubleptr)` is `sizeof(void *)` which is the size of an address. In this case, dereferencing `doubleptr` in the `printf` call evaluates to a generic pointer, i.e., an address. _Generic pointers are typed_—they have type `void *`!
>

### Generic memory access with `memcpy`, `memmove`

Generics cannot use the dereference operator (`*`) because the type of the data pointed to by generic pointers is unknown. Instead, generics use two functions from the C standard library: `memcpy` and `memmove`.

```c
void *memcpy(void *dest, const void *src, size_t n); 
void *memmove(void *dest, const void *src, size_t n); 
```

These `string.h` generic functions **copy** `n` bytes from memory area `src` to memory area `dest`. In other words, they allow read/write access to data in memory using a `void *` pointer!

> **Tip:** Use `memcpy` for performance reasons, unless you know memory areas overlap.
>
> From the Linux `man` pages for `memcpy`: "The memory areas must not overlap."
>
> By contrast, `memmove`: "The memory areas may overlap: copying takes place as though the bytes in `src` are first copied into a temporary array that does not overlap `src` or `dest`, and the bytes are then copied from the temporary array to dest."
>
> Because of the above, `memcpy` is generally faster[^memmove-slow]
>
> [^memmove-slow]: [Some implementations](https://clc-wiki.net/wiki/memmove) of memmove actually employ temporary storage (like in C99), which risks running out of memory. Read more on [StackOverflow](https://stackoverflow.com/questions/4415910/memcpy-vs-memmove).
>

### Generic Swap

Let's consider how the generic `memcpy` will replace dereferencing in one of the statements in our [`swap_int` function](#swap_int) function:

```c
// in swap_int:
// ptr1, ptr2 are both declared int *
*ptr1 = *ptr2; 
```

This statement is simply a `memcpy`—it copies the bytes of the `int` at `ptr2` into the corresponding bytes at `ptr1`!

```c
// equivalent to swap_int's *ptr1 = *ptr2;
memcpy(ptr1, ptr2, sizeof(int));
```

`memcpy` requires knowing how many bytes to copy from a source to a destination. Recall from [an earlier chapter](/courses/cs61c/learn/lec04#array-names-decay-with-functions) that with pointer parameters, functions _will not know_ how much data is pointed to. We must therefore update our [pseudocode](#learning-outcomes-1) to add an additional size parameter:

```c
void swap(void *ptr1, void *ptr2, size_t nbytes) {
  // 1. store a copy of data1 in temporary storage

  // 2. copy data2 to location of data1

  // 3. copy data in temporary storage to location of data2
}
```

#### Implementation

Finally, we are ready to implement our **generic swap** function, `swap`!

Generic swap function

```c
void swap(void *ptr1, void *ptr2, size_t nbytes) {
  // 1. store a copy of data1 in temporary storage
  char temp[nbytes];
  memcpy(temp, ptr1, nbytes);

  // 2. copy data2 to location of data1
  memcpy(ptr1, ptr2, nbytes);

  // 3. copy data in temporary storage to location of data2
  memcpy(ptr2, temp, nbytes);
}
```

The `swap` function above uses `memcpy` and therefore assumes that `ptr1` points to `nbytes` of memory and `ptr2` points to nbytes of memory, and that there is no overlap in these two memory areas.

> **Note:** What's up with that `char temp[nbytes]` declaration?
>
> Our non-generic [`swap_int` function](#swap_int) declared `temp` to be a local variable large enough to hold `sizeof(int)` bytes. To do the same in a generic function, we must declare a similar temporary "generic" storage.
>
> Because `sizeof(char)` is defined as one byte in C, we can achieve this generic storage by declaring a local `char` array, i.e., a **buffer**.

Now, let's use this new generic `swap` to swap two `int`s:

```c
int data1 = 22;
int data2 = 61; 
swap(&data1, &data2, sizeof(data1));
```

The function call looks near-identical to [our non-generic call to `swap_int`](#swap_int)! Just like before, we pass in the locations of the two values we want to swap. The only modification is that we now additionally pass in the size of the value(s), which we assume to be identical.

The below slidedeck traces through `swap` in action using a toy example. Initially, `data1` stores `22` at address `0x100`, and `data2` stores `61` at address `0x104`. Assume `sizeof(int)` is 4.

> 🎥 Official Lecture Video (YouTube): "Animation that steps through the enumerated text in Section C Generics Implementation. Access [original Google Slides](https://docs.google.com/presentation/d/1pIqociLW0G65W5Bm4kPh9Kjq7UB64VdcOkhaA1zStxg/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vTd9HX8X0gtVYXfqM9Fv7-BkzzX7HHsRTjQLMV8zu9FqBTT0-NKepc9RWIJW9lKReYLZAPo16cX3G4V/pubembed?start=false&loop=false>

### Application: `swap_ends`

Finally, let’s consider generics that operate on a generic array of values. We will need to do pointer arithmetic!

We would like to use the `swap` function to write a function `swap_ends`, that swaps the first and last elements in an array.

The [code below](#application-swap_ends) will update the array `arr` as shown in fig-swap-ends:

```c
int main() {
  ...
  int32_t arr[] = {1, 2, 3, 4, 5};
  int32_t n = sizeof(arr)/sizeof(arr[0]);
  swap_ends(arr, n, sizeof(arr[0])); // to implement
  ...
}
```

![Array example after swap_ends: five consecutive integers at addresses 0x100 through 0x110 now read 5, 2, 3, 4, 1, showing that the first and last elements were exchanged.](/learn/cs61c/assets/c-generics-swap-ends.webp)

*`swap_ends` swaps the elements `1` and `5` in the `arr` array.*

The function `swap_ends` has the following inputs and output:

```c
void swap_ends(void *arr, size_t nelems, size_t nbytes);
```

* `arr`: A generic pointer to a memory block (recall that all "array" arguments decay to pointers)
* `size_t nelems`: Number of elements in the array
* `size_t nbytes`: Size of each element, in bytes

The last two parameters specify (1) how large the block of memory ("array") at `arr` is and (2) how to access sequential elements within the block. Combined, `nelems` and `nbytes` should help us access the last element in the array.

> **Tip:** Fill in the blank
>
> Consider the partial implementation of `swap_ends` below. What goes in the blank?
>

```c
void swap_ends(void *arr, size_t nelems, size_t nbytes) {
    swap(arr, ______ , nbytes); 
}
```

>
> * **A.** `arr + nelems - 1`
> * **B.** `arr + (nelems - 1)*nbytes`
> * **C.** `(char *) arr + (nelems - 1) * nbytes`
> * **D.** `(char *) (arr + (nelems - 1) * nbytes)`
> * **E.**  Something else
>

**Answer**: Let's consider what `swap` does. It takes two pointers and swaps `nbytes` at those positions. To swap the ends of the array in fig-swap-ends, we would like to pass in `0x100` and `0x110` to swap.

Option C does this explicitly:

* `(char *) arr`: Cast generic `arr` to a `char *` to perform **bytewise arithmetic**.
* Add `(nelems - 1) * nbytes` to the `(char *) arr` pointer.
  * Here, because the pointer is to a `char`, pointer arithmetic is **effectively bytewise**.
  * To point to the last element, we jump to the end of the array (in bytes), then go back by one element's length, in bytes.

The final implementation of `swap_ends`:

```c
void swap_ends(void *arr, size_t nelems, size_t nbytes) {
    swap(arr, (char *) arr + (nelems - 1) * nbytes, nbytes); 
}
```

> **Note:** Other options: Non-standard C
>
> Options B and D also work (without the `(char *)` cast) but are [not standard C](https://stackoverflow.com/questions/10058234/void-vs-char-pointer-arithmetic), which does not define pointer arithmetic on `void *` pointers. However, these options will compile and run fine on the course machines with `gcc`, which is a compiler to _GNU_ C.
>

### More Generics in `string.h`

The `string.h` header in the C standard library contains string functions _and_ functions that handle memory, like `memcpy`, `memmove`, and `memset`.

At first glance, you may then find the header name a bit misleading. However, as we have seen, memory handling functions operate byte-by-byte. Furthermore, by definition strings are byte arrays that happen to be null-terminated! Because byte arrays can be accessed with `char *` pointers, many implementations of string functions simply assume `char *` operands.

For example, the glibc implementation of `strncpy` uses `memset` and `memcpy`. From the Linux `man` pages:

```
... at most n bytes of src are copied. Warning: If there is no null byte among
the first n bytes of src, the string placed in dest will not be 
null-terminated. If the length of src is less than n, strncpy() writes 
additional null bytes to dest to ensure that a total of n bytes are written.

...[returns] a pointer to the destination string dest.
```

 Here is a simplified version of the [full implementation](https://codebrowser.dev/glibc/glibc/string/strncpy.c.html) in glibc:

```c
char *strncpy(char *dest, const char *src, size_t n) {
  size_t size = strnlen(src, n); // min(strlen(src), n)
  if (size != n) 
    memset(dest + size, '\0', n - size);
  return memcpy(dest, src, size);
}
```

> **Note:** Explanation
>
> Each line, explained:
>
> 1. Function declaration.
> 1. `size` is set to $\min ($`strlen(src)`, `n` $)$. From the Linux `man` pages: "The `strnlen()` function returns `strlen(s)`, if that is less than  `maxlen`, or `maxlen` if there is no null terminating (`'\0'`) among the first `maxlen` characters pointed to by `s`."
> 1. Recall that conditional statements without curly braces treat the next statement as the singular statement of the conditional body (here, Line 4).
> 1. Write in null terminators beyond the length of `src`. If `n` is at least `strlen(src) + 1` bytes, this line null-terminates the result.
> 1. Copy `size` bytes from `src` to `dest`.
>

## Function Pointers

> **Note:** ⚠️⚠️⚠️ Looking for IEC Prefixes?
> IEC Prefixes like MiB, GiB are not technically C material but were covered in this lecture. They are linked in the sidebar at the bottom: [IEC and Base-10 Prefixes](#learning-outcomes-3).

### Learning Outcomes

* Understand function pointer syntax.
* Declare and initialize function pointers, and call functions pointed to by function pointers.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “Lecture 04.4 - C Intro: Pointers, Arrays, Strings: Function Pointer Example”<https://www.youtube.com/embed/PlIYbp0fgY4>

#### Function Pointers

In a [previous chapter](/courses/cs61c/learn/lec04#learning-outcomes-1) we briefly mentioned **function pointers**.

```c
int (*fn) (void *, void *) = &foo;
(*fn)(x, y);
```

In the first line, `fn` is a function that accepts two `void *` pointers and returns an `int`. With this declaration, we set it to pointing to the function `foo`. The second line then calls the function with arguments `x` and `y`.

Function pointers allow us to define **higher-order functions**, such as map, filter, and generic sort.

Normally a pointer can only point to one type. In a [future chapter](#learning-outcomes) we discuss the `void *` pointer, a **generic pointer** that can point to anything. In this course we will use the generic pointer sparingly to help avoid program bugs...and security issues...and other things... That being said, we will encounter generic pointers when working with memory management functions in the C standard library (`stdlib`).

### Example Code and Output

This program implements `mutate_map`, which maps a given function onto each element of an `int` array. Notably, `mutate_map` defines a function pointer parameter.

Example program `map_func.c`

```c
#include <stdio.h>

/* map function onto int array */
void mutate_map(int arr[], int n, int(*fp)(int)) {
    for (int i = 0; i < n; i++)  
        arr[i] = (*fp)(arr[i]);
}

/* prints int arrays */
void print_array(int arr[], int n) {
    for (int i = 0; i < n; i++)  
        printf("%d ", arr[i]);
    printf("\n");
}

int multiply2 (int x) {  return  2 * x;    }
int multiply10(int x) {  return 10 * x;   }

int main() {
    int arr[] = {3,1,4}, n = sizeof(arr)/sizeof(arr[0]);
    print_array(arr, n);

    mutate_map(arr, n, &multiply2);
    print_array(arr, n);

    mutate_map(arr, n, &multiply10);
    print_array(arr, n);

    return 0;
}
```

This code multiplies the integer array `arr` by two, then multiplies `arr` again by ten, with two successive calls to `mutate_map`. The two `mutate_map` calls pass in different function pointers to `multiply2` and `multiply10`, respectively.

Running the compiled `map_func` executable produces the following output:

```bash
$ ./map_func
3 1 4 
6 2 8 
60 20 80 
```

> **Note:** More explanation
>
> * **Line 4: Declare parameter `fp`.** The `fp` parameter is a function pointer. It accepts one `int` argument and returns an `int`.
> * **Lines 23, 26: Pass in function pointer argument**. The function calls in Lines 23 and 26 pass in `multiply2` and `multiply10`, respectively as function pointer arguments. The address operator (`&`) is used for readability but is technically not needed.[^fn-reference]
> * **Line 6: Call `fp`**. The syntax `(*fp)(arr[i])` calls the function pointed to by `fp` and passes in the argument `arr[i]`. Like before, the dereference operator (`*`) is used for readability but is technically not needed for function pointers.[^fn-reference]
>

[^fn-reference]: `(*fp)(arg)` and
`fp = &fname` are stylistic choices and are not required by the C standard. However, their use is strongly recommended for readability. StackOverflow has [multiple](https://stackoverflow.com/questions/7518815/function-pointer-automatic-dereferencing) [articles](https://stackoverflow.com/questions/7518815/function-pointer-automatic-dereferencing) on this topic.

## Summary

> **Note:** ⚠️⚠️⚠️ Looking for IEC Prefixes?
> IEC Prefixes like MiB, GiB are not technically C material but were covered in this lecture. They are linked in the sidebar at the bottom: [IEC and Base-10 Prefixes](#learning-outcomes-3).

### And in Conclusion$\dots$

* Generic functions (i.e., generics), use void * pointers to operate on memory.
  * Generics are widely present in the C standard library! (`malloc`, ...)
  * Generics require a solid understanding of memory; by manipulating arbitrary bytes, you risk violating data boundaries, e.g., “Frankenstein”-ing two halves of ints.

* When writing generics:
  * Generic pointers do not support dereferencing.
  * Instead, use byte handling functions (`memcpy`, `memmove`).
  * Pointer arithmetic: first cast to byte arrays with (`char *`).

* Function pointers enable higher-order functions in C, e.g., map, filter, sorting, etc.

### Textbook Readings

K&R 7.8.5, 8.7

## IEC and Base-10 Prefixes

### Learning Outcomes

* Use base-10 prefixes to characterize powers of ten.
* Use binary prefixes to characterize powers of two.
* Get comfortable with mathematics involving powers of two.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 24.1 - Caches I: Binary Prefix” <https://www.youtube.com/embed/IObh0p5Qe_A>

>

It is unwieldy to use numbers like 4,294,967,296 to describe the $2^{32}$ bytes of address space on 32-bit architectures. Instead, we much prefer terminology like 2 GiB ("gibibytes").

This short reference introduces prefixes for numbers in powers of ten and two This terminology helps us describe quantities, from sizes of caches and hard drives to network transmission rates.

#### Base-10 Prefixes

We will find it very convenient to use prefixes like "kilo", "giga", etc. to refer to large base-10 numbers.  tab-base-10-prefixes describes the base-10 prefixes commonly used in this class.

| Prefix | Abbreviation | Power |Value |
| :--- | :--- | :--- | :--- |
| Kilo | K | $10^3$ | 1,000 |
| Mega | M | $10^6$ | 1,000,000 |
| Giga | G | $10^9$ | 1,000,000,000 |
| Tera | T | $10^{12}$ | 1,000,000,000,000 |
| Peta | P | $10^{15}$ | 1,000,000,000,000,000 |
| Exa | E | $10^{18}$ | 1,000,000,000,000,000,000 |
| Zetta | Z | $10^{21}$ | 1,000,000,000,000,000,000,000 |
| Yotta | Y | $10^{24}$ | 1,000,000,000,000,000,000,000,000 |

The abbreviations are then used as prefixes to units: 4 KB (four kilobytes), 10 Mbps (ten megabits per second), etc.

These "Common-use prefixes" are close to those used by SI (the [International System of Units](https://en.wikipedia.org/wiki/International_System_of_Units)), with the exception of "kilo" (which is lowercase "k" in SI but uppercase "K" in computing).

> **Tip**: Quick Check
>
> What is 4 KB?

> **Note**: Show answer
>
> 4,000 bytes. 4 KB = $ 4 \times 10^3 $ B

### IEC (Binary) prefixes

The IEC (International Electrotechnical Commission) defined binary prefixes like "kibi", "mebi", etc., to describe large binary numbers. tab-binary-prefixes describes the binary prefixes commonly used in this class.

| Prefix | Abbreviation | Power | Numeric Value |
| :--- | :--- | :--- | :--- |
| Kibi | Ki | $2^{10}$ | 1,024 |
| Mebi | Mi | $2^{20}$ | 1,048,576 |
| Gibi | Gi | $2^{30}$ | 1,073,741,824 |
| Tebi | Ti | $2^{40}$ | 1,099,511,627,776 |
| Pebi | Pi | $2^{50}$ | 1,125,899,906,842,624 |
| Exbi | Ei | $2^{60}$ | 1,152,921,504,606,846,976 |
| Zebi | Zi | $2^{70}$ | 1,180,591,620,717,411,303,424 |
| Yobi | Yi | $2^{80}$ | 1,208,925,819,614,629,174,706,176 |

Like before, abbreviations can be used as prefixes to units: 4 GiB (four _gibi_-bytes, pronounced "ghee-bee"). The "bi" in each prefix likely stands for binary but is pronounced "bee." 

> **Tip:** Quick Check
>
> What is 4 KiB?

> **Note:** Show answer
>
> 4,096 bytes. 4 KiB = $ 4 \times 2^{10} $ B

### Get familiar with conversions

At small numbers, base-two and base-ten are comparable because one thousand (kilo, $10^3$) is close to 1,024 (kibi, $2^{10}$). This 2.4% difference compounds exponentially, with the binary prefix always indicating larger numbers than its base-ten counterpart.[^comparison].

[^comparison]: See [Wikipedia](https://en.wikipedia.org/wiki/Binary_prefix#Comparison_of_binary_and_decimal_prefixes)

In any case, to remember which binary prefixes correspond to which base-ten prefixes, we recommend remembering the approximation:

$$ 2^{10} \approx 10^3 $$

> **Tip:** Quick Check
>
> What is $2^{34}$ B?
>

> **Note:** Show answer
>
> $$
> \begin{align}
> 2^{34} &= 2^{4} \times 2^{30} \\
> &= 16 \times 2^{30}
> \end{align}
> $$
>
> $2^{34}$ B is 16 GiB.

Knowing your prefix conversions helps identify the amount of memory or storage you will need for a particular application.

> **Tip:** Quick Check
>
> How many bits are needed at minimum to address 2.5 TiB of memory?

> **Note:** Show Answer
>
> 2.5 TiB is:
>
> \begin{align}
> 2.5 \times 2^{40} &= 2^{40+x} \\
> &= 2^x \times 2^{40}
> \end{align}
>
> The total number of bits we need is the sum of the following:
>
> * 40 bits, to address bytes within each tibibyte chunk; and
> * $x$ bits, to specify which of the 2.5 chunks we are in. To represent 0 to 2.5 with the smallest number of bits, we round up to the closest power of 2, $2.5 \leq 4 = 2^2$ chunks. So $x = 2$ (the power of two).
>
> We need 42 bits at minimum to address 2.5 TiB of memory.

### Mnemonics

You should become very familiar with both base-10 and binary prefixes. Here are some mnemonics, courtesy of previous students and instructors:

* Kid meets giant Texas people exercising zen yoga. – Rolf O
* Kind men give ten percent extra, zestfully, youthfully. – Hava E
* Kindness means giving, teaching, permeating excess zeal yourself. – Hava E
* Kindergarten means giving teachers perfect examples (of) zeal (&) youth
* Kissing Mel Gibson, Teddy Pendergrass exclaimed: “Zesty, yo!” – Dan G
* Kissing mom gives ten percent extra zeal & youth!

### Which to use?

**Base-10** prefixes are often used by hard disk manufacturers & telecommunications. For example, a Mbit/s connection transfers $10^6$ bits per second.

**Binary** prefixes are often used for RAM and Caches because they are conceptually closer to the architecture.

Operating Systems alternate between the two but seem to have settled on base-10.

Aside: Remember, base-10 numbers are smaller than their binary counterparts, e.g., 1TB is about 90% of 1TiB. This numeric difference has been the subject of numerous lawsuits against storage manufacturers accusing them of [false advertising](https://en.wikipedia.org/wiki/Vroegh_v._Eastman_Kodak_Co.), among other things.

In this course, we will specify numbers with the abbreviations in tab-base-10-prefixes and tab-binary-prefixes.

### Short Exercises

**Conversions**: Convert the following numbers into the quantity of bytes each term represents (you may leave
your answer in terms of powers of 2).

**Official exercise (think it through yourself first, then expand the solution to compare)**
**a) 4 KiB**

<details>
<summary>Solution (official)</summary>

One KiB is $2^{10}$ and $4 = 2^2$, so $4 \text{ KiB} = 2^2 \times 2^{10} = 2^{12}$ bytes.

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**
**b) 2 MiB**

<details>
<summary>Solution (official)</summary>

One MiB is $2^{20}$ and $2 = 2^1$, so $2 \text{ MiB} = 2^1 \times 2^{20} = 2^{21}$ bytes.

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**
**c) 8 Kib**

<details>
<summary>Official Solution</summary>

Notice how the unit is Kib (Kibibits) and not KiB (Kibibytes). One Kib is $2^{10}$ bits, so $8 \text{ Kib} = 2^3 \times 2^{10} = 2^{13}$ bits. Because there are $8 = 2^3$ bits in one byte, we divide our answer to get $8 \text{ Kib} = 2^{10}$ bytes.  
*(Note that $8 \text{ Kib} = 1 \text{ KiB}$)*

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**
**d) 24 GiB**

<details>
<summary>Solution (official)</summary>

We can factor $24 = 4 \times 6 = 2^2 \times 2 \times 3 = 2^3 \times 3$. One GiB = $2^{30}$, so we can write $24 \text{ GiB} = 2^3 \times 3 \times 2^{30} = 3 \times 2^{33}$ bytes (alternatively, just $24 \times 2^{30}$ bytes).

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**
**e) 19 TiB**

<details>
<summary>Official Solution</summary>

Note that 19 cannot be factored or easily representable in powers of 2. Following the same process as above, we can simplify to $19 \text{ TiB} = 19 \times 2^{40}$ bytes $\approx 19$ trillion bytes.

</details>
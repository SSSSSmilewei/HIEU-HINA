# Hello, World

> Adapted from Harvard [CS50x 2026](https://cs50.harvard.edu/x/) (CC BY-NC-SA 4.0); Chinese translation by HIANA (unofficial translation for non-commercial study).

[https://www.youtube.com/embed/ufB53UE2Cvo?modestbranding=0&rel=0&showinfo=0&end=191&start=103](https://www.youtube.com/embed/ufB53UE2Cvo?modestbranding=0&rel=0&showinfo=0&end=191&start=103)

## Problem to Solve

Thanks to Professor [Brian Kernighan](https://en.wikipedia.org/wiki/Brian_Kernighan) (who taught CS50 when David took it!), “hello, world” has been implemented in hundreds of languages. Let’s add your implementation to the list!

In a file called `hello.c`, in a folder called `world`, implement a program in C that prints `hello, world\n`, and that’s it!

<details markdown="1"><summary>Hint</summary>

Here’s the actual code you should write! (Quite the hint, huh?) Best to type it yourself, though, rather than copy/paste, so that you start to develop some “muscle memory” for writing code.

```
#include <stdio.h>

int main(void)
{
    printf("hello, world\n");
}
```

</details>

## Demo

Here’s a demo of what should happen when you compile and execute your program.

## How to Begin

Execute `cd` by itself in your terminal window. You should find that your terminal window’s prompt resembles the below:

```
$
```

Next execute

```
mkdir world
```

to make a folder called `world` in your codespace.

Then execute

```
cd world
```

to change directories into that folder. You should now see your terminal prompt as `world/ $`. You can now execute

```
code hello.c
```

to create a file called `hello.c` in which you can write your code.

## How to Test

Recall that you can compile `hello.c` with:

```
make hello
```

If you don’t see an error message, it compiled successfully! You can confirm as much with

```
ls
```

which should list not only `hello.c` (which is source code) but also `hello` (which is machine code).

If you do see an error message, try to fix your code and try to compile it again. If you don’t understand the error message, though, look just below it: `help50` will offer a hint in yellow if it recognizes the error, or a <strong>help50</strong> button atop your terminal window that you can click to ask the duck about it.

Once your code compiles successfully, you can execute your program with:

```
./hello
```

### Correctness

Execute the below to evaluate the correctness of your code using `check50`, a command-line program that will output happy faces whenever your code passes CS50’s automated tests and sad faces whenever it doesn’t!

```
check50 cs50/problems/2026/x/world
```

### Style

Execute the below to evaluate the style of your code using `style50`, a command-line program that will output additions (in green) and deletions (in red) that you should make to your program in order to improve its style. If you have trouble seeing those colors, `style50` supports other [modes](https://cs50.readthedocs.io/style50/) too!

```
style50 hello.c
```

## How to Submit

No need to submit this one! Just a practice exercise!

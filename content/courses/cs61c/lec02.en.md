> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## 1.1 Introduction

### Learning Outcomes

* Know the terms: bits, bytes, bitstrings
* Compute how many bits you need to represent $k$ items.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 02.0 - Number Representation: Intro, Bits can be anything" <https://www.youtube.com/embed/mGgOK9ShS6g?si=OJZv82-TwMgnC-KY>

>

### Digital data

Data live all around us.

#### Example: Storing data as digital

The real world is analog—everything you hear and see and smell is all analog. For example, real numbers are a great way to represent the world, but in order for us to use a computer to work with these numbers, we typically need to convert or find equivalent numbers that can be represented digitally.

![Four sequential line graphs demonstrate the process of converting an original analog wave into a digital representation through time discretization and amplitude quantization. The diagrams illustrate how continuous signals are sampled at specific intervals and mapped to discrete values to create a final digital data set.](https://notes.cs61c.org/content/number-rep/images/a2d-signal.png)

*Translating an analog signal to a digital representation.*

In order to convert analog data to digital data, we must do two things:

1. **Sample**: We ask the signal at every time step: "What's your value?" This usually occurs at a regular interval. For example, for music on CDs, that's 44,100 times a second we're asking it what its height is.
2. **Quantize**: Because the height might come out at some fractional number, we need to divide it up in its amplitude using a "yardstick." We divide it up into a 16-bit number, which is $2^{16} = 65,536$ possible tick marks. Then, the sample "snaps" to the closest tick mark.

When we're all done, we have a set of 16-bit samples that we can work with. There is a *lot* of engineering that goes into this process. In other classes, you will learn how to sample signals, build analog-to-digital converters, and more. In this class, we focus on designing systems to represent real numbers with a limited number of bits.

#### Example: Inherently digital data

Not all digital data are necessarily boring analog; sometimes you can create art, music, or videos completely without any analog reference. For example, the software [POV-Ray](https://www.povray.org/) is a rendering software that creates beautiful digital images that existed only in the artist's head. Nowadays, there are entire fields of artificial intelligence around generating digital images and video, often entirely from digital data sources.

**[The Last Guardian, Johnny Yip]**

![A digital illustration depicts an underwater scene with a large marine reptile swimming past a shipwreck on a coral reef. Shafts of sunlight penetrate the deep blue water, illuminating a massive school of fish above the wreckage.](https://notes.cs61c.org/content/number-rep/images/guardian.jpg)

**[My First CGSphere, Robert McGregor]**

![A digital rendering illustrates a metallic gold sphere with circular perforations nested inside a larger, translucent amber-colored lattice. The structure is situated on a reflective tiled surface within a curved gray grid environment and is surrounded by wisps of white vapor.](https://notes.cs61c.org/content/number-rep/images/rwmcgsphere2_final.jpg)

### Bits, Bytes, and Nibbles

A **bit** is a *binary digit*. It takes on the value `0` or `1`. 
We use the phrases **binary string**, **bitstring**, **bit sequence**, etc. to refer to sequences of binary digits. For example, the set of length-four binary strings refers to the $2^4 = 16$ bitstrings `0000`, `0001`, `0010`, ..., `1111`.

A **byte** is a bitstring of length 8. We will find that it is useful to have a standard grouping of bits, so that groups of bits can represent more information. A byte can represent $2^8 = 256$ things.

How should we colloquially discuss bytes? Instead of always writing out eight bits (and having to say, "zero zero one zero one one one one" for `00101111`), we can write two hexadecimal digits for shorthand (and simply say `2F`). Read the [next section](#bin-dec-hex) to learn about how to convert between hexadecimal vs binary values, and why having a hexadecimal shorthand is useful.

If you're curious, 4 bits is called a "nibble" (or "nybble") and can represent $2^4 = 16$ things. This is equivalent to one hexadecimal digit.

### BIG IDEA: Bits can represent anything!

The big idea in this first lecture is:

> Bits can represent _anything_.

**Logical Values**: Commonly, `0` is false and `1` is true.

**Characters**: We have 26 characters (A-Z). If we use 5 bits, $2^5 = 32$, so we can have a bit pattern for each character, with six left over for other information.

* The [ASCII](https://en.wikipedia.org/wiki/ASCII) standard is an expanded 8-bit representation that can represent uppercase, lowercase, and punctuation as used in standard American English.
* The [Unicode](http://www.unicode.com) standard represents all the world's symbols and languages, including emojis. There are 8-bit, 16-bit, and 32-bit versions of Unicode.

**Colors**: HTML color codes are 24-bit (3-byte) representations. fig-hex-colors shows the HTML color code for [California Gold](https://brand.berkeley.edu/visual-identity/colors/), `0xFDB515`. You will read more about hexadecimal and binary in the [next section](#bin-dec-hex).

![A diagram features a horizontal gold abstraction line separating the word Numeral at the top from the word Number at the bottom. This visual layout reinforces the caption by positioning numerals as the symbolic representations above the line and numbers as the underlying abstract concepts below it.](https://notes.cs61c.org/content/number-rep/images/hex-colors.png)

*HTML Color Codes*

> **Tip:** Explaining color codes
>
> Revisit this explanation once you've read more about hexadecimal and binary in the [next section](#bin-dec-hex). You can use this example as practice for converting between hexadecimal, binary, and decimal.
>
> * `FDB515` is hexadecimal shorthand (as denoted by the prefix `0x`) for the bitstring `0b111111011011010100010101` (as denoted by the prefix `0b`). We insert spacing below for readability, grouping bits by nibbles:
>
>   `1111 1101 1011 0101 0001 0101`
>
> * These 32 bits are then grouped together into three groups of eight bits to represent the amount of red, green, and blue, respectively, in California Gold. These _RGB_ values are each on a scale of 0 to 255.
>   * Red: "Leftmost" byte, `0xFD` or `0b11111101` or 253.
>   * Green: "Middle" byte, `0xB5` or `0b10110101` or 181.
>   * Blue: "Rightmost" byte, `0x15` or `0b00010101` or 21.
>

**Locations/Addresses**: IPv4 and IPv6 are 32-bit and 64-bit representations of device addresses on the Internet, also known as Internet Protocol addresses. Read more about [IP Addresses](https://en.wikipedia.org/wiki/IP_address) if you're curious.

**Many types of data** You can even represent emotions, like "happy" as `00` or "grumpy" as `01`. We note that a 2-bit representation is likely not sufficient for representing the diverse range of human emotions. In fact, attempts to quantify human emotions (often for the purpose of processing data via computers) is a huge area of research. What are the implications of using computers to sample and discretize human experience? For more, we recommend you look into sociotechnical coursework that explores the human contexts and ethics of data.

### Anything you can itemize, you can digitize

The big idea of this lecture to memorize:

> With N bits, you can represent at most $2^N$ things.

Put another way, you can represent $k$ things in at minimum $N$ bits, where $N = \lceil \log_2 k \rceil$.

**How many bits are needed to represent lowercase letters in English?**
There are 26 lowercase letters in the English language:  `a`, `b`, ..., `z`.

$\log_2 (26) = \log_{10}(26)/\log_{10}(2) \approx 4.7$

We therefore need at least **5 bits**.

_Double check_: 5 bits represents $2^5 = 32$ things, so we can definitely represent 26 letters (and six other things, if you want). 32 is the smallest power of 2 bigger than the number of things we want to store.

> **Tip:** Quick Check
> How many “things” can be represented by 4 bits?
>
> * 4
> * 8
> * 16
> * 64
> * Something else

> **Note:** Answer
>
> $2^4 = 16$

> **Tip:** Quick Check
> How many bits do you need to represent $\pi$ (pi)?
>
> * 1
> * 9 ($\pi=3.14$, so `0.011 "." 001100`)
> * 64 (Macs are 64-bit machines)
> * Every bit the machine has
> * $\infty$
>

> **Note:** Answer
>
> Trick question (sorry). We use bits to represent *sets* of things, not just a single thing. All answers are possible, depending on how many things beyond $\pi$ you are looking to represent.
>
> To use 1 bit, consider representing the two things:
>
> * $\pi$
> * not $\pi$

## 1.2 Binary, Decimal, Hex

### Learning Outcomes

* Translate between binary, decimal, and hexadecimal number representations
* Use hexadecimal as shorthand for binary
* Know when each representation is useful

> **Note**: 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 02.2 - Number Representation: Conversions”<https://www.youtube.com/embed/5rmB4SvfDPo?si=7YF8BXMnDpFCQiCH>

>

### Introduction

In this section, we discuss how computer architects and computer scientists translate between the rich world that humans see and information that computers store. The former is framed by how humans think—after all, we have ten fingers, also known as "digits". The latter is in bits.

### Numerals as a representation of Numbers

Let's discuss the idea of formally representing a **number** with many possible **numerals**, i.e., symbols.

* **Numeral**: A symbol (or series of symbols) or name that stands for a number, e.g., 4 , four , quatro , IV , IIII , …. Numerals are composed of multiple symbols called **digits**.
* **Number**: The “idea” in our minds, e.g., the concept of "4". There is only ONE concept of a number, but there can be many possible numeric representations via many possible numerals.

![A diagram features a horizontal gold abstraction line separating the word Numeral at the top from the word Number at the bottom. This visual layout reinforces the caption by positioning numerals as the symbolic representations above the line and numbers as the underlying abstract concepts below it.](https://notes.cs61c.org/content/number-rep/images/numeral-number.png)

*Numerals (and therefore digits) are representations of numbers.*

fig-every-base-is-base-10 is a motivating (and humorous) example. An alien and an astronaut are discussing how to represent the number of rocks in a pile.

![An astronaut talking to an alien with 2 fingers per hand and there are 4 rocks on the ground. Alien says 'There are 10 rocks.' Astronaut says 'Oh, you must be using base 4. See, I use base 10.' Alien says 'No. I use base 10. What is base 4?' Caption reads 'Every base is base 10'](https://notes.cs61c.org/content/number-rep/images/every-base-is-base-10.png)

*Every base is base 10 ([web.archive.org](https://web.archive.org/web/20160505151914/http://cowbirdsinlove.com/43))*

The alien, the astronaut, and the pile of rocks use three different representations of the number *four*. The astronaut uses the numeral 4 to represent four as a base-10 integer. The alien uses the numeral 10 to represent four as a base-4 integer. The pile of rocks uses four rocks to represent four as, well, a pile of rocks.

### Binary, Decimal, and Hexadecimal Representations

While there are an infinite number of bases with which to represent numbers, we discuss three that will be the most useful to us, as computer scientists: **decimal**, **binary**, and **hexadecimal** representations.

tab-dec-hex-bin probably makes little sense to you at the moment, but we present it first so you can make some educated guesses.

| System | \# Digits | Digits |
| :--- | :-: | :--- |
| Decimal | 10 | `0, 1, 2, 3, 4, 5, 6, 7, 8, 9` |
| Binary | 2 | `0, 1` |
| Hexadecimal | 16 | `0, 1, 2, 3, 4, 5, 6, 7, 8, 9, A, B, C, D, E, F` |

#### Decimal: Base 10 (Ten) Numbers

First, consider **decimal** numerals. The decimal numeral $3271$ is written in that order, because it describes how to count powers of **ten** corresponding to the equation below (note the superscript $10$ denotes a base-10 numeral):

$$
\begin{align}
3271
&= 3271_{10} \\
&=  (3 \times 10^3) + (2 \times 10^2) + (7 \times 10^1) + (1 \times 10^0)
\end{align}
$$

Each of the four digits specify a *count* of a power of ten. We add these up to get the number three thousand, two hundred seventy-one.

> **Note:** Explanation
>
> * The **rightmost** digit, *1*, corresponds to the **smallest** power of 10 that composes a non-negative integer. This is the zero-th power, or $10^0 = 1$. We include *one*.
> * The next digit, $7$, corresponds to the next smallest power of 10, which is $10^1 = 10$, or ten. We include *seven* tens.
> * The next digit, $2$, corresponds to the next smallest power of 10, which is $10^2 = 100$, or one hundred. We include *two* hundreds.
> * The final **leftmost** digit, corresponds to the **largest** power of 10 for this number, which is $10^3 = 1000$, or one thousand. We include *three* thousands.

This process will seem natural to you—because we humans think in base ten—but we will see that we can apply this understanding to represent numbers in other bases. Nevertheless, we highlight a few implicit assumptions:

* For now, we only consider powers of 10 needed to compose non-negative integers; we will discuss how to represent fractions later. The smallest such power of 10 is $10^0 = 1$.
* The "largest" power of 10 for this number can be more precisely defined as the largest power of 10 corresponding to a non-zero digit. In other words, the decimal $0 \dots 03271$ with leading zeros (on the left) and the decimal $3271$ represent the same number.
* Base ten uses the ten digits `0` to `9` to create unique decimal representations. In other words, to form the decimal $10$, instead of using ten of $10^0$, we use one $10^1$ and zero $10^0$. [Wikipedia](https://en.wikipedia.org/wiki/Radix) provides a more formal discussion of uniqueness.

#### Base 2 (Two) Numbers, Binary

Binary numbers like `1101` are written in that order to describe how to count powers of **two**. Notably, the two **bi**nary digi**ts**, `0` and `1`, are the namesake of the **b**it (which takes on those two values).

> What does the binary numeral `1101` represent? 

Because humans think in decimal, we convert this binary value to decimal with a similar process as above: 

$$
\begin{align}
\texttt{0b1101}
&= 1101_{2}	\\
&= (1 \times 2^3) + (1 \times 2^2) + (0 \times 2^1) + (1 \times 2^0) \\
&=  8         +  4        +  0         +  1 \\
&=  13
\end{align}
$$

> **Note:** Explanation
>
> * The **rightmost** digit, *1*, corresponds to the **smallest** power of **2** that composes a non-negative integer. This is *still* the zero-th power, or $2^0 = 1$. We include *one* one.
> * The next digit, *0*, corresponds to $2^1 = 2$, or two. We include *zero* twos.
> * The next digit, *1*, corresponds to $2^2 = 4$, or four. We include *one* four.
> * The final **leftmost** digit, *1* corresponds to $2^3 = 8$, or eight. We include *one* eight.
>
> Adding up one one, zero twos, one four, and one eight gives thirteen, or the decimal $13$.

Other notes:

* We prepend the prefix `0b` to denote that the numeral `1101` should be interpreted in base 2; the **shorthand** `0b1101` is equivalent to the mathematical notation $1101_2$ but can be written with a standard keyboard.
* Like before, `0b0...01101` and `0b1101` represent the same number, thirteen.
* Because there are just two binary digits `0` and `1`, in binary we are always either including a value (here, a specific power of two), or not including it. `1` or `0`, `True` or `False`. This idea of binary representing "inclusion" or "exclusion" will show up repeatedly in this course.

#### Base 16 (Sixteen) #s, Hexadecimal

Finally, we consider hexadecimal numbers.

> What does the hexadecimal numeral `A5` represent? 

Convert to decimal:

$$
\begin{align}
\texttt{0xA5}
&= A5_{16} \\
& = (10 \times 16^1) + (5 \times 16^0) \\
& =  160        +  5 \\
& =  165
\end{align}
$$

We prepend the prefix `0x` to denote that the numeral `A5` should be interpreted in base 16. Like before, the shorthand `0xA5` is equivalent to $A5_{16}$ but can be written with a standard keyboard.

Hexadecimal digits are useful as shorthand for representing groups of four binary digits. We discuss more [at the end of this section](#which-base).

### Convert between representations

> **Tip**
> Memorize tbl-dec-hex-bin-16. As you will soon see, it will be useful to quickly convert between decimal, binary, and hexadecimal representations.
>

| Number | Hexadecimal | Binary |
| :--- | :- | :--- | 
| 0 | `0` | `0000` |
| 1 | `1` | `0001` |
| 2 | `2` | `0010` |
| 3 | `3` | `0011` |
| 4 | `4` | `0100` |
| 5 | `5` | `0101` |
| 6 | `6` | `0110` |
| 7 | `7` | `0111` |
| 8 | `8` | `1000` |
| 9 | `9` | `1001` |
| 10 | `A` | `1010` |
| 11 | `B` | `1011` |
| 12 | `C` | `1100` |
| 13 | `D` | `1101` |
| 14 | `E` | `1110` |
| 15 | `F` | `1111` |

Let's discuss conversion in more detail. We only consider "unsigned" numerals, i.e., non-negative numbers.

If we have an $n$-digit unsigned numeral $d_{n-1}$ $d_{n-2}$...$d_0$ in radix (or base) $r$, then the value of that numeral is

$$
\sum_{i=0}^{n-1} r^i d_i,
$$

which is just fancy notation to say that instead of a 10's or 100's place we have an $r$'s or $r^2$'s place. For the three radices binary, decimal, and hex, we just let $r$ be 2, 10, and 16, respectively. 

#### Decimal $\rightarrow$ Binary

The slidedeck below shows how we can convert the decimal $13$ into its binary representation, `0b1101`.

> 🎥 Official Lecture Video (YouTube): "Animation that steps through how to convert the decimal value 13 into its binary equivalent, as shown in this section. Access [original Google Slides](https://docs.google.com/presentation/d/1aihcZDiAEMCarSs-QIzRE_ixW5mACYYTykdmRyqIZUc/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vSRRi1DDwigsxmr5R_fPwZ1uAOKKJ-fblPQg6GFNICf9he20UUYX_gZLwdrMG4HRvrtcD3e9nkBwk29/pubembed?start=false&loop=false>

Let `val` be $13$ in the explanation below. Click to show.

> **Note:** Explanation
>
> Make columns 1, 2, 4, 8, which correspond to increasing integer powers of two. These columns also correspond to a 4-digit binary number, e.g., `0b _ _ _ _`.
>
> 1. Take the largest power of two: $2^3 = 8$, or eight. This "fits" into `val`, so "use" it. "Using" means we need the binary digit `1`. Set the 4th-from-the-right space to `1`, i.e., populate `0b 1 _ _ _`. Because we have now "used up" eight, subtract it and update `val` to 5. This is the remainder we have to represent.
> 1. Take the next power of two: $2^2 = 4$, or four. "Use" it by setting the 3rd-from-the-right space to `1`, i.e., populate `0b 1 1 _ _`. Update `val` to 1.
> 1. Take the next power of two: $2^1 = 2$, or two. We cannot "use" it because it is too big. "Not using" means we need the binary digit `0`. Set the second-from-the-right space to `0`, i.e., populate `0b 1 1 0 _`. `val` is unchanged and is still 1.
> 1. Take the next power of two, which is also the smallest: $2^0 = 1$, or one. "Use" it by setting the rightmost space to `1`, i.e., populate `0b 1 1 0 1`. Update `val` to 0.
>
> The resulting **binary string** is `0b1101`. By yourself, practice going the other way and check that `0b1101` represents the decimal number $13$.
>

The process above relies on a few colloquial observations:

* The largest power of two we could possibly need is less than the number `val` itself.
* The smallest power of two we could possibly need is always the zero-th power, i.e., $2^0 = 1$.
* Start with larger power of twos first. Otherwise you may run into scenarios where you count beyond the number of digits available (here, only `0` and `1`).

Here is one attempt at describing the algorithm to convert a number `val` into its binary representation:

* Make a set of columns, one for each power of two. This corresponds to your $n$-digit binary number, e.g., `0b _ _ ... _ _`, with $n$ blanks.
* Start from the leftmost column and go right (i.e., for $i$ from $n-1$ to $0$, inclusive):
  * For the current column $i$, corresponding to $2^i$:
    * Is the current column less than or equal to `val`?
        * If yes, count how many $2^i$ fit into `val`. For base 2, the count is `1`, so subtract $1 \times 2^i$ from `val`. Keep going.
        * If no, put `0` and keep going.
* Stop this process once `val` hits zero.

The point of this example is to teach you some tricks for converting between bases. Some students find the algorithmic description above more understandable than the mathematical description in eq-unsigned-rep. If the latter makes more sense to you, then go for it.

#### Decimal $\rightarrow$ Hexadecimal

The slidedeck below converts $165$ into its hexadecimal representation, `0xA5`.

> 🎥 Official Lecture Video (YouTube): "Animation that steps through how to convert the decimal value 165 into its hexadecimal representation, as shown in this section. Access [original Google Slides](https://docs.google.com/presentation/d/1rHScPLQLom3OzhZyGzhct8vpXtO-AWRiXyr5C-9Qszs/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vTWgqxt2kl5ip7bRfRY7P81WiQGDJSrAuKmkqE1m3mnrerVBeN2s9PGJVVaIQu0aDlsNfuvcRCK09q9/pubembed?start=false&loop=false>

Let `val` be $165$ in the explanation below. Click to show.

> **Note:** Explanation
>
> Make columns 1, 16, 256, 4096 which correspond to increasing integer powers of sixteen. These columns also correspond to a 4-digit binary number, e.g., `0x _ _ _ _`.
>
> 1. Take the largest power: $16^3 = 4096$. This does not fit into `val`, so we set the 4th-from-the-right space to `0`, e.g., `0x 0 _ _ _`.
> 1. Take the next power: $16^2 = 256$. This does not fit into `val`, so we set the 3rd-from-the-right space to `0`, e.g., `0x 0 0 _ _`.
> 1. Take the next power: $16^1 = 16$. Count how many times you can "use" it; at most ten $16$'s fit into `val`, which is currently $165$. Ten is the hexadecimal digit `A`, so we set the 2nd-from-the-right space to `A`, e.g., `0x 0 0 A _`. Subtract $10 \times 16^1$ from $165$ and update `val` to $5$.
> 1. Take the next power, which is also the smallest: $16^0 = 1$, or one. Count how many times you can "use" it; at most five $1$'s fit into `val`, which is currently $5$. Set the rightmost space to `5`, e.g., `0x 0 0 A 5`. Update `val` to $0$.
>
> The resulting hexadecimal numeral is `0x00A5`, or equivalently, `0xA5` if we dropped leading zeros.
>
> You may have noticed that we included $16^3$ and $16^2$, which are both too large for representing $165$. This is to show you that leading zeros are alright and can be dropped once you have gotten your result.
>

We leave it to you to translate the binary conversion process we described colloquially into a hexadecimal conversion process.

#### Binary $\leftrightarrow$ Hexadecimal Is Straightforward

Given the above, consider the following process for converting to binary to hexadecimal, which composes the processes we've discussed above:

1. Convert binary to decimal.
1. Convert decimal to hexadecimal.

This process is tedious—computing powers of twos is doable, but does every computer architect memorize powers of sixteen? Instead, we can _directly_ convert between binary and hexadecimal with the observation:

> There exists a one-to-one mapping between the set of hexadecimal digits and the set of length-four binary strings.

The above observation implies that a $4k$-length binary string can be translated into a $k$-length hexadecimal string by independently converting each length-4 binary string into a hexadecimal digit, then concatenating the result. (We leave the proof of this to those of you that are enthusiastic mathematicians.) This makes conversion between binary and hexadecimal much easier:

To convert `0x1E` to binary:

* `1` in hexadecimal is `0001` in binary
* `E` in hexadecimal is `1110` in binary
* Concatenate: `0001 1110` (we include the spaces to make visualizing easier)
* Drop leading zeros and compress spaces. (Optional) Add the `0b` prefix to denote binary: `0b11110`

To convert `0b11110` to hexadecimal:

* First group into full 4-bit strings, left-padding with zeros where necessary: `0001 1110`
* `0001` in binary is `1` in hexadecimal
* `1110` in binary is `E` in hexadecimal
* Concatenate: `0x1E` (we add the `0x` prefix to denote hexadecimal)

> **Tip**
> Again, memorize tbl-dec-hex-bin-16!

### The computer knows it, too

At this point, it's worthwhile to remind first-time readers that the two-character prefix `0b` and `0x` denote that the digits should be interpreted as binary and hexadecimal representations, respectfully. The `0` in `0b` and `0x` doesn't mean anything by itself.

These prefixes allow computers to parse strings of digits and interpret them in their intended base.

```c
#include <stdio.h>
int main() {
  const int N = 1234;
  printf("Decimal: %d\n",N);
  printf("Hex: 	  %x\n",N);
  printf("Octal:   %o\n",N);

  printf("Literals (not supported by all compilers):\n");
  printf("0x4d2         = %d (hex)\n", 0x4d2);
  printf("0b10011010010 = %d (binary)\n", 0b10011010010);
  printf("02322         = %d (octal, prefix 0 - zero)\n", 0x4d2);
  return 0;
}
```

Output:

```
Decimal: 1234
Hex:     4d2
Octal:   2322
Literals (not supported by all compilers):
0x4d2         = 1234 (hex)
0b10011010010 = 1234 (binary)
02322         = 1234 (octal, prefix 0 - zero)
```

We don't expect you to understand this code at this time. We will discuss C syntax, compilers, literals, etc. very soon. We also will not cover octal literals in this course; most standard C compilers will recognize hexadecimal and binary literals.

### Which base do we use?

Remember that there is only ever one number; this value that can be represented in multiple ways. The below are all representations of the same number, thirty-two:

* $32_{10}$, or simply $32$. We recommend you write $32_{ten}$ if you're writing by hand.
* `0x20`, or the hexadecimal numeral $20$. Since the latter is already our default base-10 representation, we recommend prefixing with `0x` or (if writing by hand) using subscripts, e.g., $20_{16}$ or $20_{hex}$.
* `0b100000`, or the binary numeral $100000$. Again, we recommend prefixing or (if writing by hand) using subscripts, e.g., $100000_{2}$ or $100000_{two}$.

Different representations serve different purposes:

* **Decimal**: Great for humans, especially when doing arithmetic. We hope you won't ever forget base-10 :-)
* **Binary**: What computers use. To a computer, numbers are stored as binary data, regardless of how numbers are specified.
* **Hex**: Hopefully you have realized by now that long strings of binary numbers are hard to parse. Hexadecimal is terrible for arithmetic on paper, but it is (1) much more compact than binary, and (2) much easier than decimal as a format to convert to and from binary.

We use two strategies in this course to more easily visualize strings of 32 bits, 64 bits, etc.:

  * Group 4 bits at a time, e.g., `0b0011 1010`
  * Convert each group of 4 bits to its hexadecimal digit, e.g., `0x3A`

Above all, remember that computers operate in binary, but humans don't. So it's good to get more comfortable with converting between these representations before we move further.

## 1.3 Integer Representations

### Learning Outcomes

* Understand tradeoffs between integer representations:
  * (unsigned) integers
  * (signed) Sign-Magnitude
  * (signed) Ones' Complement
  * (signed) Two's Complement
  * Bias Encoding
* Translate between decimal numbers and other integer representations
* Identify when and why integer overflow occurs
* Perform simple binary operations like addition

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 02.3 - Number Representation: Overflow, Sign and Magnitude, One's Complement" <https://www.youtube.com/embed/I6USbMvf7vg?si=5QGKCqMvrc4TZLSG>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 02.4 - Number Representation: Two's Complement"<https://www.youtube.com/embed/opFCs4m7pW8?si=u3uolJHtdKzZRsBB>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA26] Lecture 02 - Number Representation: Bias Encoding"<https://www.youtube.com/embed/KC_QTRW0dY0?si=qbTGX8iqN5FRjXDz>

>

### Introduction

Historically, computers were used as scientific calculators. We therefore dedicate most of our time to understanding how a string of bits (a **bit string**) can represent a number.

> How can we use $N$ bits to represent a set of integers?

There are many systems we can use. Not all systems will help us represent $2^N$ unique integers in $N$ bits! We will focus on representing *signed* and *unsigned* integers.

* Signed integers refer to positive integers, negative integers, and zero.
* Unsigned integers refer to non-negative integers, i.e., zero or greater.

### $N$-bit Unsigned Integer Representation

Let's get our standard unsigned integer representation out of the way first. The mathematical scheme discussed [earlier](#bin-dec-hex) is sufficient for representing $2^N$ **unsigned integers** with $N$ bits.

* `0b0...0` ($N$ zeros) represents zero
* `0b1...1` ($N$ ones) represents $2^N - 1$ (why?)
* Everything else: Assume the bitstring is the base-2 representation of a number. Convert.

This representation is supported in C (discussed more later). Built-in types like `unsigned int` can introduce ambiguity because it doesn't specify the width of an `int`. The header `inttypes.h` accommodates typedefs like `uint8_t`, `uint16_t`, `uint32_t`, etc. to specify unsigned integer representations that are 8-bit, 16-bit, 32-bit etc.

> **Note:** How many bits do we need for a system that supports $10 + 7$?
>
> * 10 in binary is $1010_2$, which can be stored as a 4-bit unsigned integer: `1010`
> * 7 in binary is $111_2$, which can also be stored as a 4-bit unsigned integer with some zero-padding: `0111`.
> * 17 in binary is $10001_2$, which at minimum requires **5 bits** of storage.
>
> If we used a 4-bit unsigned integer representation, we wouldn't have enough room to represent the number 17. Instead, our "binary odometer" would truncate the result, cropping off the leftmost `1` and storing `0001`. So binary addition with 4-bit unsigned integers would imply that $10 + 7 = 1$...?!
>
> This is the concept of **integer overflow** ([more later](#sec-integer-overflow)).

### Design Considerations

We will prefer certain systems over others, depending on what sorts of integer operations we want to support.

#### Common number operations

In decimal, we like to add, subtract, multiply, divide, and compare numbers. So we must be able to do the same thing with bit representations of numbers.

It turns out that many arithmetic operations translate reasonably well between decimal and binary.

For example, let’s add $10$ and $7$, which are `1010` and `0111`, respectively, in binary. The result is the number 17, or `10001` in binary. 

$$
\begin{array}{rrl}
  & \texttt{ 11  }\hspace*{0.5em} & \text{carry bits} \\
  & \texttt{ 1010} \\
+ & \texttt{ 0111} \\
\hline
  & \texttt{10001} &
\end{array}
$$

> **Note:** Explanation
>
> Work right-to-left:
>
> 1. `0+1=1`
> 1. `1+1=0` carry `1`
> 1. `1+0+1=0` carry `1`
> 1. `1+0+1=0` carry `1`
> 1. `1`
>
> (Double check that binary math matches decimal math: $10 + 7 = 17$)

Subtraction in binary works similarly. We leave an in-depth discussion of implementing binary comparison (e.g., $X < Y$) to a future project.

#### The Odometer Analogy

In theory, numbers have an infinite number of digits (usually leading zeros), but in computing, we must allocate a _finite_ number of bits. Hardware is limited! Binary bit patterns are therefore **abstractions**: they are simply representatives of numbers. 

In choosing an integer representation, we must consider whether the operations supported will still work within the given **bit width** of an integer representation. One useful analogy for considering edge cases comes from the idea of an odometer:

![Close-up photograph of a mechanical car odometer showing the reading 999999 just before it rolls over. The image illustrates a finite counting device that will wrap back to 000000 after one more tick.](https://notes.cs61c.org/content/number-rep/images/odometer.jpg)

*A car odometer measures mileage. It starts at 0 and slowly ticks up, then wraps around again. At some point, the odometer above will hit 999999; the next number is again 0.*

Two sets of values to consider:

* The binary values `000...000`, `000...001`, `000...010`, ..., `111...111`
* Integers incrementing by one, as placed on a number line

As we will see, there are systems in which the "directions" of these values may diverge.

#### Integer Overflow

> *Integer overflow*: The arithmetic result is outside the representable range of integers.

Suppose we use $N$ bits to represent integers in hardware. If the result of an integer operation ($+, -, \times, \div, <, =, \leq$, etc.) cannot be accurately represented in $N$ bits, we say that *integer overflow* occurred.

![A blue horizontal line marked with 4-bit binary values from 0000 to 1111 illustrates a finite number system. An gold curved line connects the maximum value back to the minimum value to visually represent the concept of arithmetic overflow in digital systems.](https://notes.cs61c.org/content/number-rep/images/overflow.png)

*With unsigned integers, the "binary odometer" wraps around.*

4-bit unsigned integers: Using 4 bits, you can represent 0 through 15.

* *Positive Overflow*: If you are at 15 (`0b1111`) and add 1, the value wraps around to 0 (`0b0000`).
* *Negative Overflow*: If you are at 0 (`0b0000`) and subtract 1, it wraps around to 15 (`0b1111`).

> **Note:** There is no such thing as integer underflow
>
> People often mistakenly call negative overflow "underflow," but underflow is a different concept we will discuss later when we consider representing fractions.

#### $N$-bit Signed Integer Representations

How do you represent negative numbers? More generally, how do you represent _both_ positive _and_ negative numbers (and _zero_) with the same $N$ bits?

Sidebar: There was a king who asked his wise thinkers to teach him economics. They kept bringing him long books, and he kept sending them away to make it shorter. Finally, they came back and said, "Sire, we have the theory of economics in four words: '[Ain’t No Free Lunch](http://en.wikipedia.org/wiki/No_such_thing_as_a_free_lunch).' " It means you can't get something for nothing.

If we want to represent *negative numbers*, you’ve got to give something up; you lose some of the positive numbers you used to have. If we borrow a bit, we can't go as high in the positive range, but now we can do negatives.

Next, we discuss a few reasonable ones and consider tradeoffs. In the [next section](#sec-twos-complement), we'll reveal the standard representation used in modern architectures and supported by the C23 standard.

### Sign-Magnitude

> * Leftmost **sign bit**: the integer's **sign**. `0` is positive; `1` is negative.
> * Rest of bits: **magnitude** of the integer in binary

4-bit Sign-Magnitude

* Positive numbers: $1$ (`0b0001`) to $7$ (`0b0111`)
* Negative numbers: $-1$ (`0b1001`) to $-7$ (`0b1111`)
* Two zeros: $+0$ (`0b0000`) and $-0$ (`0b1000`)

We already see one problem! With a positive and a negative zero, we'd have to check for two different patterns in code, every time we want to compare values to zero.

![Two equations display the hexadecimal values 0x00000000 and 0x80000000 equating to positive and negative zero, respectively. Curved lines map the hexadecimal digits to a binary expansion, illustrating that the leading bit determines the sign while the remaining bits represent the magnitude of zero.](https://notes.cs61c.org/content/number-rep/images/sign-magnitude-two-zeros.png)

*Sign-Magnitude has two representations for zero: "positive zero" and "negative zero."*

Let's examine a subtler problem, revealed via the binary odometer:

![A blue horizontal number line displays 4-bit binary values to illustrate sign-magnitude representation, with 0000 at the center. Two gold arrows point in opposite directions from the center to indicate how values increase in magnitude for both positive and negative binary sequences.](https://notes.cs61c.org/content/number-rep/images/sign-magnitude-number-line.png)

*"Binary odometer" for 4-bit sign-magnitude.*

The problem with Sign and Magnitude is that as the odometer goes up, it goes the wrong way: you go positive, positive, and then suddenly you hit the negative range. Incrementing the binary odometer `0000` to `1111` starts at $0$, then $1$, through to $7$, then wraps to $0$ again, then $-1$, then $-7$. In other words, sometimes integer addition corresponds to adding bits, and sometimes integer addition corresponds to subtracting bits. This would get complicated very quickly!

> **Note:** Further Explanation
>
> Consider adding $5+(-5)$ with 4-bit sign-magnitude integers.
>
> * $+5$: `0101`
> * $-5$: `1101`
>
> If both numbers have the same sign, we keep the sign and perform addition on the magnitudes, accounting for overflow where needed. In this case, the numbers have different signs, so we would have to perform subtraction on the magnitudes. Arithmetic addition is conditional in this representation–it can either be binary addition or subtraction–and circuitry would be more complicated.

Ultimately, Sign-Magnitude is considered a straw man[^strawman] approach for supporting general purpose computing with integers. Nevertheless, it has some reasonable applications in, say, signals processing, where users are more commonly looking to decouple sign from magnitude, much less add numbers together. Ask us for more.

[^strawman]: Wikipedia: [Straw Man](https://en.wikipedia.org/wiki/Straw_man)

### Ones' Complement

> To represent a negative number, complement the bits of its positive representation.

Here, "complement" means that if the bit is `0` change it to `1`, and vice versa. Equivalently, to change the sign of a number, **flip** all bits of its binary representation.

$-7$ with 8-bit Ones' Complement

![A blue horizontal number line displays 4-bit binary values to illustrate ones' complement representation, centered around the values 0000 and 1111. Two gold arrows point to the right to indicate that both positive and negative binary sequences increase in value as the odometer increments from left to right.](https://notes.cs61c.org/content/number-rep/images/ones-complement-number-line.png)

*"Binary odometer" for 4-bit ones' complement.*

> **Note:** Further Explanation
>
> Consider adding $5+(-5)$ with 4-bit one's complement integers.
>
> * $+5$: `0101`
> * $-5$: `1010`
>
> Addition: `0101` + `1010` = `1111`, or $-0$. Arithmetic addition can be implemented with binary addition, regardless of operand sign.

> **Tip:** Quick Check
>
> Suppose you interpret an N-bit pattern as a Ones' Complement integer. How do you determine if the bit pattern represents a positive number? a negative number?

> **Note:** Show Answer
>
> * Positive numbers: leading 0s
> * Negative numbers: leading 1s

> **Tip:** Quick Check
>
> Suppose you use $N$ bits to represent integers with ones' complement. How many positive numbers? negative numbers? zero?

> **Note:** Show Answer
>
> * Zero: 2
> * Positive: $2^{N-1} - 1$
> * Negative: same as positive

Another added benefit of Ones' Complement
The leftmost bit (also known as **most significant bit**) is still effectively the **sign bit**.

...But we still have the problem of two zeros! Historically, one's complement was used for a while, but eventually abandoned for [two's complement](#sec-twos-complement).

### Two's Complement

Ones' complement:

* Problem: Negative mappings “overlap” with the positive ones, creating the two 0s.
* The solution: **Shift the negative mappings left by one.**

![A blue horizontal number line displays 4-bit binary values and their corresponding decimal equivalents from -8 to 7 to illustrate two's complement representation. Two gold arrows point to the right across the entire scale, indicating that adding to the binary value consistently increases the numerical value across both negative and positive ranges.](https://notes.cs61c.org/content/number-rep/images/twos-complement-number-line.png)

*"Binary odometer" for 4-bit twos' complement.*

Of note:

* Like in ones' complement, incrementing the binary odometer corresponds with integer addition by one.
* `0b0000` is still $0$.
* Positive numbers are the same as ones' complement.
* Negative numbers are shifted over! For example, `0b1111` now maps to $-1$. This gives us one extra negative number.
* The most significant bit (leftmost bit) can still be interpreted as the **sign bit**.

> In Two's Complement, a bit pattern of all ones is $-1$.

> **Tip:** Quick Check
>
> Suppose you use $N$ bits to represent integers with two's complement. How many positive numbers? negative numbers? zero?

> **Note:** Show Answer
>
> * Zero: 1
> * Positive: $2^{N-1} - 1$
> * Negative: $2^{N-1}$

#### Arithmetic and conversion

Hardware for two's complement is now simple.

> Addition is exactly the same as with an unsigned number.

The numbers $5$ and $-5$ are represented in 4-bit two's complement with `0b0101` and `0b1011`, respectively. Adding them together should result in $0$, or `0b0000`.

![A diagram compares the decimal addition of positive and negative five with the equivalent operation in two's complement binary, adding 0101 and 1011. The binary calculation displays red carry bits and results in a five-bit sum where the leading bit is discarded to achieve the correct four-bit value of 0000, which is the number zero.](https://notes.cs61c.org/content/number-rep/images/twos-complement-addition.png)

*Addition in two's complement follows the decimal intuition.*

> **Note:** Explanation
>
> Work right-to-left:
>
> 1. `1+1=0` carry `1`
> 1. `1+0+1=0` carry `1`
> 1. `1+1+0=0` carry `1`
> 1. `1+0+1=0` carry `1`
> 1. `1` (is truncated and dropped in 4-bit representation)
>
> (Double check that binary math matches decimal math: $5 + -5 = 0$)

#### Formal definition

We can write the value of an $n$-digit two's complement number as

$$
- 2^{n-1} d_{n-1} + \sum_{i=0}^{n-2} 2^i d_i
$$

Positive and negative numbers can be computed using the same formula. Above, the sign is computed by multiplying the highest bit by $(-2^{n-1})$.

Example: $5$ and $-5$ in 4-bit two's complement

$$
\begin{align}
\texttt{0b1011}
&= (1 \times -2^3)  + (0 \times 2^2)  + (1 \times 2^1)  + (1 \times 2^0) \\
&=  -8    +  0          +  2            +  1 \\
&=  -5 \\
\end{align}
$$

$$
\begin{align}
\texttt{0b0101}
&= (0 \times -2^3)  + (1 \times 2^2)  + (0 \times 2^1)  + (1 \times 2^0) \\
&=  0           +  4            +  0            +  1 \\
&=  5 \\
\end{align}
$$

<!--TODO: there is a pedagogically simpler way to think about this. We discuss later (as in, copy over the formula from precheck summary).-->

#### Two’s Complement: Flip sign

Hardware to convert positive to negative (& vice versa) is simple.

1. Complement all bits
1. Then add 1

![Two procedures illustrate the two's complement sign-change process by converting positive five to negative five and vice versa. Each example demonstrates flipping the bits of the starting binary value and then adding one to obtain the final result with the opposite sign.](https://notes.cs61c.org/content/number-rep/images/twos-complement-flip-shift.png)

*Two's Complement: To change sign, flip the bits and add one.*

At home: Prove algorithm is equivalent to formula!

The intuition comes from a "number wheel" representation of our binary odometer (Figure fig-twos-complement-number-wheel). This wheel also helps us identify where integer overflow occurs:

![A horizontal number line and a circular number wheel visually represent the continuity and overflow points of 4-bit two's complement integers. Yellow warning triangles mark the critical boundary between the maximum positive value 0111 and the minimum negative value 1000 to indicate where arithmetic overflow occurs.](https://notes.cs61c.org/content/number-rep/images/twos-complement-number-wheel.png)

*Top: A number line indicating where integer overflow occurs. Bottom: A number "wheel" indicating the same integer overflow location.*

In fig-twos-complement-number-wheel, 0 through 7 stays the same as it has for every representation. But then it jumps to $-8$. That cool top-level term ($-8$) pulls all negative numbers down by **one** so there is no overlap at zero.

#### Two’s Complement: C standard (as of 2025)

Two’s complement is the C23 standard number representation for signed integers. Again, the built-in `int` is ambiguous because it does not specify bitwidth. And again, the header `stdint.h` accommodates typedefs like `int8_t`, `int16_t`, `int32_t`, etc., for signed integer representations.

### Bias Encoding

**Bias Encoding**:

> * Keep track of a **bias**.
> * To interpret stored binary: Read the data as an unsigned integer, then **subtract** the bias
> * To store an integer as data: **Add** the bias, then store the resulting number as an unsigned integer.

Imagine you are recording an electrical signal wavering between 0 and 31 volts. Wouldn't it be cool to grab that graph and pull it down so it wiggles around zero? That's bias encoding.

We can shift to any arbitrary bias we want to suit our needs. To represent (nearly) as many negative numbers as positive, a **commonly-used bias** for $N$-bits is $(2^{N-1} - 1)$.

![A diagram presents two parallel horizontal number lines. Vertical lines connect specific points on the top line to corresponding values on the bottom line to indicate the mapping between the two systems.](https://notes.cs61c.org/content/number-rep/images/bias-encoding-shift.png)

*A bias-encoded representation effectively shifts the number line to an unsigned representation.*

Example: $N = 4$ with bias $(2^{N-1} - 1)$

* 4-bit integer representation
* Bias: $(2^{4-1} - 1) = 7$

Here are some diagrams in case they are useful. fig-bias-encoding-number-line represents a bias encoding where $N = 4$ and bias $ = 7$. The odometer just does the right thing; it counts up through zero with nothing strange happening.

![A blue horizontal number line displays 4-bit binary values and their corresponding decimal equivalents from -7 (for 0000) to 8 (for 1111) to illustrate bias encoding. A single gold arrow points to the right to indicate that the decimal values increase monotonically as the binary sequence increments from 0000 to 1111.](https://notes.cs61c.org/content/number-rep/images/bias-encoding-number-line.png)

*"Binary odometer" for 4-bit bias-encoded integers, with bias 7.*

You may also find the **number wheel** useful for seeing where overflow happens, and how integers increase with respect to binary incrementing. See fig-bias-encoding-number-wheel.

![A circular number wheel visually represents a 4-bit bias-encoded integer. Values inside and outside the wheel represent the numbers and bit representations, respectively; the wheel has tickmarks going from -7 (0000) to 1 (1000) to 8 (1111).](https://notes.cs61c.org/content/number-rep/images/bias-encoding-number-wheel.png)

*Number wheel for bias encoding.*

We really like biased encoding for some specific applications we'll see later in the course.

## 1.4 Summary

### And in Summary$\dots$

* We represent “things” in computers as particular bit patterns:
  * With $N$ bits, you can represent at most $2^N$ things.
* Today, we discussed five different encodings for integers:
  * Unsigned integers
  * Signed integers:
    * Sign-Magnitude
    * Ones’ Complement
    * Two’s Complement
  * Bias Encoding
* Computer architects make design decisions to make HW simple
  * Unsigned and Two’s complement are C standard. Learn them!!
* Integer overflow: The result of an arithmetic operation is outside the representable range of integers.
  * Numbers have infinite digits, but computers have finite precision. This can lead to arithmetic errors. More later!

Meta takeaway: We make design decisions to make the **hardware simple**. We threw out **sign magnitude** and **ones' complement** because the hardware would be hard. But here's a secret: it's the same hardware for mathematics on **unsigned and two's complement numbers**. The only difference is how you calculate overflow.

<!--For you to consider:
How could we represent -12.75?-->

### Textbook Readings

P&H: 2.4

### Additional References

[Dan Garcia's Binary Slides, Spring 2021](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/garcia_binary_slides.pdf)

Amazing Illustrations by Ketrina (Yim) Thompson: [CS Illustrated](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2009/EECS-2009-79.html) Number Rep Handouts

* [Comparing Binary Integer Representations](https://csillustrated.berkeley.edu/PDFs/handouts/integer-representations-1-handout.pdf)
* [Negation and Zeroes](https://csillustrated.berkeley.edu/PDFs/handouts/integer-representations-2-comparing-handout.pdf)
* [Increments and Monotonicity](https://csillustrated.berkeley.edu/PDFs/handouts/integer-representations-3-comparing-handout.pdf)
* [The Thrilling Conclusion!](https://csillustrated.berkeley.edu/PDFs/handouts/integer-representations-4-comparing-handout.pdf)

### Exercises

Check your knowledge!

#### Conceptual Review

**Official exercise (think it through yourself first, then expand the solution to compare)**

1. What is a bit? How many bits are in a byte? Nibble?

<details>
<summary>Solution (official)</summary>


A bit is the smallest unit of digital information and it can be either 0 or 1. There are 4 bits in a nibble and 8 bits in a byte.



<!--See: [Lecture 2 Slide 13](https://docs.google.com/presentation/d/1dmCk2fZz-P8VedzAXnVmJiYPKszVka5NKmTuLJ6hqZc/edit?slide=id.g2af3b38b3e2_1_154#slide=id.g2af3b38b3e2_1_154)-->

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

2. What is overflow?

<details>
<summary>Solution (official)</summary>


When the result of an arithmetic operation is outside the range of what is representable by given number of bits.



<!--See: [Lecture 2 Slide 26](https://docs.google.com/presentation/d/1dmCk2fZz-P8VedzAXnVmJiYPKszVka5NKmTuLJ6hqZc/edit?slide=id.g2af3b38b3e2_1_186#slide=id.g2af3b38b3e2_1_186)-->

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

3. What is the range of numbers representable by $n$-bit unsigned, sign-magnitude, one's complement, two's complement, and biased notation?

<details>
<summary>Solution (official)</summary>


* **Unsigned**: $[0, 2^n-1]$
* **Sign-Magnitude**: $[-(2^{n-1} - 1), 2^{n-1} - 1]$
* **One's complement**: $[-(2^{n-1} - 1), 2^{n-1} - 1]$
* **Two's complement**: $[-2^{n-1}, 2^{n-1} - 1]$
* **Bias**: $[0-$bias$, 2^n-1-$bias$]$



<!--See:  [Lecture 2](https://docs.google.com/presentation/d/1dmCk2fZz-P8VedzAXnVmJiYPKszVka5NKmTuLJ6hqZc/edit?slide=id.g32e4dda2ba9_0_123#slide=id.g32e4dda2ba9_0_123)-->

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

4. How many ways to represent zero do these representations have, $n$-bit unsigned, sign-magnitude, one's complement, two's complement, and biased notation?

<details>
<summary>Solution (official)</summary>

* **Unsigned**: 1
* **Sign-Magnitude**: 2
* **One's complement**: 2
* **Two's complement**: 1
* **Bias**: 1 or 0 (depending on bias)



<!--See: [Lecture 2](https://docs.google.com/presentation/d/1dmCk2fZz-P8VedzAXnVmJiYPKszVka5NKmTuLJ6hqZc/edit?slide=id.g32e4dda2ba9_0_123#slide=id.g32e4dda2ba9_0_123)-->

</details>

#### Short Exercises

**Official exercise (think it through yourself first, then expand the solution to compare)**

1. **True/False**: Depending on the context, the same sequence of bits may represent different things.

<details>
<summary>Official Solution</summary>

**True.** The same bits can be interpreted in many different ways with the exact same bits! The bits can represent anything from an unsigned number to a signed number or even, as we will cover later, a program. It is all dependent on its agreed upon interpretation.

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

2. **True/False**: If you interpret a $N$-bit Two's complement number as an unsigned number, negative numbers would be smaller than positive numbers.

<details>
<summary>Official Solution</summary>

**False.** In Two’s Complement, the MSB is always 1 for a negative number. This means EVERY
negative number in Two’s Complement, when converted to unsigned, will be larger than the
positive numbers.

</details>

**Official exercise (try it yourself first, then expand the solution to check)**

3. **True/False**: We can represent fractions and decimals in our given number representation formats (unsigned, biased, and Two’s Complement).

<details>
<summary>Official Solution</summary>

**False.** Our current representation formats have a major limitation; we can only represent and do arithmetic with integers. To successfully represent fractional values as well as numbers with extremely high magnitude beyond our current boundaries, we need another representation format.

</details>

**Official exercise (try it yourself first, then expand the solution to check)**

4. How many numbers can be represented by an unsigned, base-4, $n$-digit number.

    **A.** 1

    **B.** $2^n - 1$

    **C.** $4^n$

    **D.** $4^{n-1}$

    **E.** $4^n - 1$

<details>
<summary>Solution (official)</summary>

**C.**

</details>

**Official exercise (try it yourself first, then expand the solution to check)**

5. How many bits are needed to represent decimal number 116 in binary?

<details>
<summary>Solution (official)</summary>

**7 bits**. $(116)_{10} =$ `0b111 0100` or $log{_2}{116} \approx 6.85$ which we round to 7 bits.

</details>
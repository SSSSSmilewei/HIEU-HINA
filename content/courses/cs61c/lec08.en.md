> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## 3.1 Motivation: Fixed Point

### Learning Outcomes

* Understand the limits of a "fixed point" representation of numbers with fractional components.
* Compute range and step size for integer and fixed-point representations.
* Identify limitations of fixed-point representations.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 06.1 - Floating Point: Basics & Fixed Point" <https://www.youtube.com/embed/-nB32FCrlTA>

>

Learning architecture means learning binary abstraction! Let’s revisit number representation. Now, our goal is to use 32 bits to represent numbers with fractional components—like 4.25, 5.17, and so on. We will learn the **IEEE 754 Single-Precision Floating Point** standard.

To start, I want to share a quote from James Gosling (the creator of Java) from back in 1998.[^gosling-cite]

> “95% of the folks out there are completely clueless about floating-point.”

[^gosling-cite]: From a keynote talk delivered by James Gosling on February 28, 1998. The original link is lost, but Professor Will Kahan's ["How Java’s Floating-Point Hurts Everyone Everywhere"](https://people.eecs.berkeley.edu/~wkahan/JAVAhurt.pdf) gives reasonable context for Gosling's talk, proposal, and alternatives.

You will be in the 5% after this chapter :-)

### Metrics: Range and Step Size

Recall that N-bit strings can represent up to $2^\texttt{N}$ distinct  values. We have covered several N-bit systems for representing integers so far, as shown in tab-int-systems.

| System | \# bits | Minimum | Maximum | Step Size |
| :--- | :-: | :---: | :---: | :---: |
| Unsigned integers | 32 | 0 | $2^{32} - 1$, i.e., <br/> $4,294,967,295$ | 1 |
| Signed integers with two's complement | 32 | $-2^{31}$, i.e., <br/> $-2,147,483,648$ | $2^{31} - 1$, i.e., <br/> $2,147,483,647$ | 1 |

The **range** of a number representation system can be quantified by computing the minimum representable and maximum representable numbers. Just like with integer representations we will explicitly compute the range and compare it with some target application. In tab-int-systems, we see that unsigned integers give a maximum that is about twice that of two's complement—because the latter allocates about half of its system to representing negative numbers.

The **step size** of a number representation system is defined as the spacing between two consecutive numbers. For integer representations that we consider in this class, step size is always 1 between consecutive integers. On the other hand, with fractional number representations we will not be able to represent the infinite range of (real) numbers between two consecutive numbers, hence step size becomes an important metric of **precision**.[^precision-footnote]

[^precision-footnote]: We will define precision properly soon; for now, consider precision a metric of our representations's ability to represent small changes in numbers.

### Fixed Point

Let's motivate floating point by first exploring a strawman[^strawman] approach: **fixed point**. A "fixed point" system fixes the number of digits used for representing integer and fractional parts.

[^strawman]: Wikipedia: [Straw Man](https://en.wikipedia.org/wiki/Straw_man)

Think back to when you first learned the **decimal point**. To the left of the point, you have your 1s ($10^0$), 10s ($10^1$), 100s ($10^2$), and so on. To the right of the point, the numbers represent tenths ($10^{-1}$), hundredths ($10^{-2}$), thousandths ($10^{-3}$), and so on. The **binary point** functions similarly for a _string of bits_. To the left of the binary point are powers of two: 1 ($2^{0}$), 2 ($2^{1}$), 4 ($2^{2}$), and so on. To the right of the binary point are negative powers of two: 1/2 ($2^{-1}$), 1/4 ($2^{-2}$), 1/8 ($2^{-3}$), and so on.

A 6-bit fixed-point binary representation fixes the binary point to be a specific location in a 6-bit bit pattern. Consider the 6-bit fixed-point representation shown in fig-fixed-point. This fixes the binary point to be 4 bits in from the right, and assumes that we only represent non-negative numbers.

![Six-bit fixed-point layout with two integer bits and four fractional bits, where the binary point is fixed between them. Labels bit positions to powers 2^1, 2^0, 2^-1, 2^-2, 2^-3, and 2^-4.](https://notes.cs61c.org/content/floating-point/images/fixed-point.png)

*A 6-bit fixed-point representation*

Under this system, the number 2.625 has bit pattern `101010`:

$$
\begin{align}
\texttt{1} × 2^1 + \texttt{0} × 2^0 &+ \texttt{1} \times 2^{-1} +  \texttt{0} \times 2^{-2} + \texttt{1} \times 2^{-3} + \texttt{0} \times 2^{-4} \\
    &= 2 + 	0.5 + 0.125 \\
    &= 2.625_{\text{ten}}
\end{align}
$$

#### Fixed Point: Range and Step Size

> **Tip:** Quick Check
> Using this fixed-point representation, what is the range of representable numbers?

> **Note:** Show Answer
>
> Range:
>
> * Smallest number `000000`: zero.
> * Largest number: `111111`, or 3.9375 = $4 - \texttt{1} \times 2^{-4}$
>

> **Tip:** Quick Check
> Using this fixed-point representation, what is the **step size** between any two consecutive numbers?

> **Note:** Show answer
>
> The smallest fractional step we can take is incrementing the least significant bit, which is $2^{-4} = 1/16$.
>

#### Arithmetic

fig-fixed-point-add shows that fixed-point addition is simple. By lining up the binary points, fixed-point formats can reuse integer adders.

![Fixed-point addition example with aligned binary points: 01.1000 plus 00.1000 equals 10.0000, corresponding to 1.5 + 0.5 = 2.0.](https://notes.cs61c.org/content/floating-point/images/fixed-point-add.png)

*$1.5 + 0.5 = 2$ using the 6-bit fixed point representation from fig-fixed-point.*

However, fig-fixed-point-mul shows that fixed-point multiplication is more complicated. Just like in decimal multiplication, we must shift the binary point based on the number of fractional digits in the factors.

![Fixed-point multiplication example showing partial products for 01.1000 times 00.1000 and a final binary-point adjustment to obtain 00.1100, which represents 0.75.](https://notes.cs61c.org/content/floating-point/images/fixed-point-mul.png)

*$1.5 \times 0.5 = 0.75$ using the 6-bit fixed point representation from fig-fixed-point.*

#### Use Cases

Fixed point representations are very useful in specific domains that prefer very fast computation of values with specific characteristics. Some graphics applications prefer fixed-point for fast calculations when rendering pictures.

### Scientific Numbers

Developers considered what was needed to define a number system that could represent the numbers used in common scientific applications:

* Very large numbers, e.g., the number of seconds in a millennium is $31,556,926,010 = 3.155692610 \times 10^{10}$
* Very small numbers, e.g., Bohr radius is approximately $0.000000000052917710 = 5.2917710 \times 10^{-11}$ meters
* Numbers with both integer and fractional points, e.g., $2.625$

A fixed-point representation that could represent all three of these example values would need to be at least 92 bits[^fp-huge], which is much larger than the 32-bit integer systems discussed in tab-int-systems.

[^fp-huge]: $31,556,926,010 = 3.155692610 \times 10^{10}$ needs 34 bits for the integer part, and $0.000000000052917710 = 5.2917710 \times 10^{-11}$ needs 58 bits for the fractional part.

The problem with fixed point is that once we determine the placement of our binary point, we are stuck. In our six-bit representation from fig-fixed-point, we have no way of representing numbers much larger than $3.9375$ or numbers between, say, $0$ and $1/16$, much less the many numbers in across scientific applications.

What if we had a way to "float" the binary point around and instead choose its location depending on the target number? Developers of the IEEE 754 floating point standard found a solution in a very common scientific practice for denoting decimal numbers: **scientific notation**. Let's read on!

## 3.2 Normalized Numbers

### Learning Outcomes

* Understand how the normalized number representation in the IEEE 754 single-precision floating point standard is inspired by scientific notation.
* Identify how the IEEE 754 single-precision floating point format uses three fields:
  * The sign bit represents sign
  * The exponent field represents the exponent value. 
  * The significand field represents the fractional part of the mantissa value.
* For normalized numbers:
  * The exponent field represents the exponent value as a bias-encoded number
  * The mantissa always has an implicit, leading one.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 06.2 - Floating Point: Floating Point" <https://www.youtube.com/embed/GzOMIRj1yO0>

>
> Omitted (for the purposes of the next section): Overflow and Underflow, 6:54 - 8:40
>

### Intuition: Scientific Notation

Instead of identifying the fixed binary point location across every number in our representation, the **floating point** paradigm determines a binary point location for _each_ number.

Consider the decimal number $0.1640625$ which has binary representation[^exercise]

[^exercise]: We leave this conversion as an exercise to the reader.

$$
\dots\texttt{000000.001010100000}\dots.
$$

There are many zeros in this binary representation. For example, there is no integer component, so everything to the left of the binary point is zero. In fact, there are really only one "interesting" range with some "energy", e.g., varying ones and zeros: `10101`. This bit pattern is located two values right of the binary point.

With these two pieces of information—what the **significant bits** are, and what **exponent** the significant bits are associated with—we can suddenly represent both very large and very small numbers. This is the intuition behind **scientific notation**.

#### Scientific Notation (Base-10)

You may have seen scientific notation in a physics or chemistry course, but we review it here and introduce core terminology that carry over into the binary case. The scientific notation for the number $0.1640625$ is $1.640625 \times 10^{-1}$ (fig-scientific-notation-base10):

![Decimal scientific-notation diagram labeling mantissa and exponent for 1.640625 times 10^-1, with arrows marking the decimal point and base-10 radix.](https://notes.cs61c.org/content/floating-point/images/scientific-notation-base10.png)

*Scientific notation assumes a **normalized** form, where the mantissa has exactly one non-zero digit to the left of the decimal point.*

* **Radix**: The base. In decimal, base 10.
* **Mantissa**: The "energy" of the number, i.e., the [significant figures](https://en.wikipedia.org/wiki/Significant_figures) (1.640625 in  fig-scientific-notation-base10)
* **Exponent**: The power the radix is raised to ($-1$ in fig-scientific-notation-base10).

Scientific notation assumes a **normalized form** of numbers, where the mantissa has exactly one digit to the left of the decimal point.

Every number represented in scientific notation has exactly **one normalized form** for a given number of significant figures. For example, the number $1/1000000000$ has normalized form (for two significant figures) $1.0 \times 10^{-9}$ and non-normalized forms $0.1 \times 10^{-8}, 10 \times 10^{-10}$, and so on.

#### Binary Normalized Form

The number $0.1640625$ in a binary normalized form is $1.0101_{\text{two}} \times 2^{-3}$ (fig-scientific-notation-base2):

![Binary normalized-notation diagram labeling mantissa and exponent for 1.0101 base two times 2^-3, with arrows marking the binary point and base-2 radix.](https://notes.cs61c.org/content/floating-point/images/scientific-notation-base2.png)

*In binary, we also assume a **normalized** form, where the mantissa has exactly one non-zero digit to the left of the binary point.*

* **Radix**: The base in binary is base 2.
* **Mantissa**: $1.0101$ in fig-scientific-notation-base2.
* **Exponent**: $-3$ in fig-scientific-notation-base2.

We close this discussion with two important points:

* A 32-bit **floating point representation** of binary normalized form should allocate two separate fields within the 32 bits—one to represent the mantissa, and one to represent the exponent.
* With binary normalized form, mantissa **always have a leading one**.

> **Note:** Binary normalized form means mantissa is always of the form `1.xyz...`!
>
> Why? Consider the definition of normalized form:
>
> > The mantissa has exactly one non-zero digit to the left of the decimal point.
>
> In binary, there is only one non-zero digit: `1`. This means that a representation like $0.1101_{two} \times 2^{2}$ is not normalized and must be scaled _down_ by a power of 2 to its normalized form, $1.101_{two} \times 2^{1}$.
>

### IEEE 754 Single-Precision Floating Point

This discussion leads us to the definition of the **IEEE 754 Single-Precision Floating Point**, which is used for the C  `float` variable type. This format leverages binary normalized form to represent a wide range of numbers for scientific use using **32 bits**.[^double]

[^double]: The IEEE 754 Double-Precision Floating Point is used for the C `double` variable type, which is 64 bits. Read more in a [bonus section](#sec-double).

This standard was pioneered by UC Berkeley Professor William ("Velvel") Kahan. Prior to Kahan's system, the ecosystem for representing floating points was chaotic, and calculations on one machine would give different answers on another. By leading the effort to centralize floating point arithmetic into the IEEE 754 standard, Professor Kahan [earned the Turing Award in 1988](https://people.eecs.berkeley.edu/~wkahan/ieee754status/754story.html).

The three fields in the IEEE 754 standard are designed to maximize the **accuracy** of representing many numbers using the same limited **precision** of 32 bits (for single-precision, and 64 bits for double-precision). This leads us to two important definitions to help us quantify the efficacy of this number representation:

* **Precision** is a count of the number of bits used to represent a value.
* **Accuracy** is the difference between the actual value of a number and its computer representation.

Without further ado, fig-float defines the three fields in the IEEE 754 single-precision floating point for 32 bits. 

![IEEE 754 single-precision field layout across 32 bits: 1 sign bit at the most significant position, 8 exponent bits, and 23 significand bits.](https://notes.cs61c.org/content/floating-point/images/float.png)

*Bit fields in IEEE 754 single-precision floating point. The least significant bit (rightmost) is indexed 0; the most significant bit (leftmost) is indexed 31.*

### Normalized Numbers

The three fields in fig-float can be used to represent normalized numbers of the form in Equation eq-float-normalized.

$$
(-1)^\text{s} \times (1 + \text{significand}) \times 2^{(\text{exponent}-127)}
$$

This design will seem esoteric at first glance. Why is there a $1+$? Where did the mantissa go—what's a significand? Why is the exponent offset by $-127$? As stated before, these three fields are defined to maximize the accuracy of representable numbers in 32 bits. In other words, _none of the bit patterns in these three fields use two's complement_! Instead, the standard specifies how to interpret each field's bit pattern for representing normalized numbers (tab-float):

| Field Name | Represents | Normalized Numbers[^exp-norm] |
| :--- | :-- | :--- |
| s | Sign | 1 is negative; 0 is positive |
| exponent | Bias-Encoded Exponent | Subtract 127 from exponent field to get the exponent value. |
| significand | Fractional Component of the Mantissa | Interpret the significand as a 23-bit fraction (`0.xx...xx`) and add 1 to get the mantissa value. |

[^exp-norm]: Only valid when exponent field is in the range `0000001` (1) to `1111110` (254), i.e., when it is neither 0 nor 255.

> **Note:** Why use bias-encoded exponents?
>
> Designers wanted floating point numbers to be supported even when specialized floating point hardware didn't exist. For example, it should still be possible to sort floating point numbers using just integer compares, as long as we know which bit fields should be considered.
>
> To support sorting numbers of the same sign with just integer hardware, a bigger exponent field should represent bigger numbers. With two's complement, negative numbers would look bigger (because they lead with `1`, the sign-bit). With bias encoding, on the other hand, all floating point numbers are ordered by the value of the exponent: the `000...000` exponent field represents the smallest exponent value (numbers are $\times 2^{-127}$), and the `111....111` exponent field represents the largest exponent value (numbers are $\times 2^{128}$).
>

> **Note:** Why not directly represent mantissa? Why assume an implicit 1?
>
> Remember that in binary normalized form, the mantissa _always_ leads with a 1. IEEE 754 represents normalized numbers by assuming that there is _always_ an implicit 1, then having the significand explicitly representing the bits bits after the binary point. In other words, it is always true that for normalized numbers, 0 < significand < 1.
>
> This assumption for normalized numbers helps IEEE 754 single-precision pack more representable (normalized) numbers into the same 23 bits, because now we represent 24-bit (normalized) mantissas! In other words, the precision is 24 bits, though we only use 23 bits.

### Zero, Infinity, and More

[Normalized numbers](#sec-normalized) are not the only values that can be represented by the IEEE 754 standard. We discuss zero, infinity, and other numbers in [a later section](#sec-special-floats).

### Use a Floating Point Converter

Check out [our interactive converter](../../tools/ieee754-converter.md) for converting between decimal numbers and their IEEE 754 single- or double-precision floating point format.

### IEEE 754 Double-Precision Floating Point

The IEEE 754 double-precision floating point standard is used for the C `double` variable type. It has three fields, now over 64 bits:

* Sign: Still 1 sign bit (most significant bit, bit index 63)
* Exponent: 11 bits with bias 1023
* Significand: now 52 bits

The primary advantage is greater accuracy due to the larger significand. The normalized form can represent numbers from about $2.0 \times 10^{-308}$ to $2.0 \times 10^{308}$.

While we would love for you to use the converter to understand the comic in fig-smbc-float, it should be noted that the robot is assuming IEEE 754 **double**-precision format (see [another section](#sec-double)).

![SMBC comic where a robot login screen asks 0.1 + 0.2 and accepts 0.30000000000000004, illustrating floating-point rounding behavior.](https://notes.cs61c.org/content/floating-point/images/smbc-float.png)

*Welcome to the Secret Robot Internet ([SMBC Comics](https://www.smbc-comics.com/comic/2013-06-05)).*

Because floating point is based on powers of two, it cannot represent most decimal fractions exactly. Here, 0.3 is inaccurately represented as `0.29999999999`, and $0.1 + 0.2$ with `double`s is `0.30000000000000004`.  Read more about `double`s, addition, and accuracy in [another section](#sec-float-discussion).

## 3.3 Normalized Numbers: Practice

### Learning Outcomes

* Practice converting between IEEE 754 single-precision floating point formats to decimal numbers.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 06.4 - Floating Point: Examples, Discussion" <https://www.youtube.com/embed/7MRtSYK1IOI>

>

In this course, we will expect that you should be able to translate between a number's IEEE 754 Floating Point format and their decimal representation. We give some examples below.

In practice, you can and should use floating point converters. [Our interactive converter](../../tools/ieee754-converter.md) is a great tool that you can and should use to explore numbers beyond those discussed below!

### Example 1: Floating Point to Decimal

> **Tip:** Example 1
>
> What is the decimal number represented by this IEEE 754 single-precision binary floating point format?
>
> | s | exponent | significand |
> | :--: | :--: | :--: |
> | `1` | `1000 0001` | `111 0000 0000 0000 0000 0000` |
>
> * **A.** $-7 \times 2^{129}$
> * **B.** -3.5
> * **C.** -3.75
> * **D.** 7
> * **E.** -7.5
> * **F.** Something else
>

> **Note:** Show Answer
>
> **E.** -7.5.
>
> We separate these 32 bits into the bit fields of sign (1 bit), exponent (8 bits), and significand (23 bits) first and translate each part separately.
>
> * s: 1, so sign is negative
> * exponent: `1000 0001` is $128 + 1 = 129$, so exponent value is $129 - 127 = 2$
> * significand: `1110....0` is `111`, so mantissa value is `1.111` (in base 2)
>
> Plug into our formula, noting that components are decimal unless otherwise noted with subscript:
>
> $$
> \begin{align}
> (-1)^\text{s} \times (1 + \text{significand})_{\text{two}} \times 2^{(\text{exponent}-127)} \\
> = (-1)^1 \times (1 + .111)_{\text{two}} \times 2^{(129-127)} \\
> = -1 \times (1.111)_{\text{two}} \times 2^2 \\
> = -111.1_{\text{two}} \\
> = -7.5
> \end{align}
> $$
>
> * Second to last line: $(1.111)_{\text{two}} \times 2^2$ involves moving the binary point to the left by two spots, e.g., $111.1_{\text{two}}$.
> * Last line: Integer component `111` is $7$; fractional component `.1` is $\texttt{1} \times 2^{-1} = 1/2 = 0.5$.
>
> For those interested, this means that writing the C statement `float x = -7.5;` results in `x` having the bit pattern `0xC0F00000`.
>

### Example 2: Step size with limited precision

Because we have a fixed # of bits (precision), we cannot represent all numbers in a range. With floating point numbers, the exponent field informs our step size.

> **Tip:** Example 2
> Suppose `y` has the floating point format below. What is the **step size** around `y`?
>
> | s | exponent | significand |
> | :--: | :--: | :--: |
> | `0` | `1000 0001` | `111 0000 0000 0000 0000 0000` |
>
> _Hint_: Consider the difference between the bit patterns of `y` and the next representable number after (or before) `y`.
>

> **Note:** Show Answer
>
> We consider the next representable number **after** `y`. This involves incrementing the significand by `1` in the least significant bit, which corresponds to the smallest possible increment ("step size"):
>
> | s | exponent | significand |
> | :--: | :--: | :--: |
> | `0` | `1000 0001` | `111 0000 0000 0000 0000 0001` |
>
> This new number is `y + z`, for some small step size `z`:
>
> $$
> = y + \left( (.0...01)_{\text{two}} \times 2^{(\text{exponent}-127)} \right)\\
> $$
>
> Instead of translating `y` and this new number `y + z`, then taking their difference, we instead note that we are trying to find `z` itself. Let's figure out exactly what power of 2 `z` represents, given the provided exponent.
>
> The least significant bit `.0....01`, for any mantissa of a binary normalized form:
>
> * Implicit leading 1 is not represented by any of 23 bits but corresponds to $2^0$
> * bit 22 (most significant bit) of significand is $2^{-1}$
> * bit 0 (least significant bit) of significand is $2^{-23}$
>
> In other words, for an exponent value of $127 - 127 = 0$ (with no shifts), `z` would be $2^{-23}$. However, with our exponent field, we shift over this bit to the appropriate power.
>
> The exponent value for `10000001` is $129 - 127 = 2$. This shifts over $2^{-23}$  right by two. Our step size `z` is therefore
>
> $$\left(2^{-23} \times 2^2\right) = 2^{-21}.$$
>

Bigger exponents mean bigger step sizes, and vice versa. This is actually the desired behavior: when we have super large numbers, fractional differences become infinitesimal. However, with tiny numbers, smaller step sizes are more valuable and our precision (as represented by the bits of the significand) must go towards representing differences.

### Example 3: Floating Point to Decimal

> **Tip:** Example 3
>
> What is the decimal number represented by this IEEE 754 single-precision binary floating point format?
>
> | s | exponent | significand |
> | :--: | :--: | :--: |
> | `0` | `0110 1000` | `101 0101 0100 0011 0100 0010` |
>

> **Note:** Show Answer
>
> $$1.666115 \times 2^{-23} \approx 1.986 \times 10^{-7}$$

<!-- TODO: change image to translated example -->

>
> Explanation (for now) is by image (fig-float-ex3):
>

![Worked conversion for Example 3 from IEEE 754 binary to decimal, parsing sign, exponent, and significand from 0b00110100010101010100001101000010 and concluding the decimal answer is 1.986 times 10^-7.](https://notes.cs61c.org/content/floating-point/images/float-ex3.png)

*Example 3, explained*

>

### Example 4: Decimal to Floating Point

> **Tip:** Example 4
> What is $-2.340625 \times 10^1$ in IEEE 754 single-precision binary floating point format?

> **Note:** Show Answer
>
> | s | exponent | significand |
> | :--: | :--: | :--: |
> | `1` | `1000 0011` | `011 1011 0100 0000 0000 0000` |
>
> 

<!-- TODO: change image to translated example -->

>
> Explanation (for now) is by image (fig-float-ex4):
>

![Worked conversion for Example 4 from decimal -23.40625 to IEEE 754 binary fields, showing normalization, biasing the exponent, and resulting sign-exponent-significand bit pattern.](https://notes.cs61c.org/content/floating-point/images/float-ex4.png)

*Example 4, explained*

>

### Example 5: Decimal to Floating Point

This exercise shows the limitations of accurate representation using the fixed-_precision_ IEEE 754 standard. After all, fixed precision means we only have 32 bits, and binary representations sometimes fall short.

> **Tip:** Example 5
> What is $\frac{1}{3}$ in IEEE 754 single-precision binary floating point format?

> **Note:** Show Answer
>
> | s | exponent | significand |
> | :--: | :--: | :--: |
> | `0` | `0111 1101` | `010 1010 1010 1010 1010 1010` |
>
> 

<!-- TODO: change image to translated example -->

>
> Explanation (for now) is by image (fig-float-ex5):
>

![Worked example 5 showing representation of one-third in IEEE 754 floating point with repeating binary fraction 0.010101..., normalized form, exponent -2 plus bias, and truncated significand bits.](https://notes.cs61c.org/content/floating-point/images/float-ex5.png)

*Example 5, explained*

>

## 3.4 Special Numbers

### Learning Outcomes

* Understand how the IEEE 754 standard represents zero, infinity, and NaNs
* Understand what overflow or underflow mean with floating point numbers
* Understand how denormalized numbers implement "gradual" underflow
* Convert denormalized numbers into their decimal counterpart

> **Note:** 🎥 Lecture Video (overflow and underflow)
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 06.2 - Floating Point: Floating Point" <https://www.youtube.com/embed/GzOMIRj1yO0>

>
> Overflow and Underflow, 6:54 - 8:40
>

> **Note:** 🎥 Lecture Video (everything else)
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 06.3 - Floating Point: Special Numbers" <https://www.youtube.com/embed/Gs0ARZzY-gM>

>

**Normalized numbers** are only a _fraction_ (heh) of floating point representations. For single-precision (32-bit), IEEE defines tab-float-exp-fields based on the exponent field (here, the "biased exponent"):

| Biased Exponent | Significand field | Description |
| :--- | :--- | :--- |
| 0 (`0000000`) | all zeros | [zero](#sec-zero) |
| 0 (`0000000`) | nonzero | Denormalized numbers, aka [denorms](#sec-denorms) |
| 1 – 254 | anything | [Normalized floating point](#sec-normalized) (mantissa has implicit leading 1) |
| 255 (`1111111`) | all zeros | [infinity](#sec-infty) |
| 255 (`1111111`) | nonzero | [`NaN`s](#sec-nans) |

In this section, we will motivate why these "special numbers" exist by considering the pitfalls of overflow **and** underflow. Then, we'll define each of the special numbers.

### Overflow and Underflow

Because 0 and 255 are reserved exponent fields, the range of **normalized** single-precision floating point is $[-3.4\times 10^{38}, -2^{-126}]$ and $[+2^{-126}, +3.4\times 10^{38}]$. Note $2^{-126} \approx 1.2 \times 10^{-38}$.

> **Note:** Show Explanation
>
> Largest magnitude number: (`1.1…1`) $\times 2^{(254 - 127)} \approx 3.4 × 10^{38}$. Note the largest biased exponent is $254$, because $255$ is reserved for [infinity](#sec-infty) and [NaNs](#sec-nans).
>
> | s | exponent | significand |
> | :--: | :--: | :--: |
> | `s` | `1111 1110` | `111 1111 1111 1111 1111 1111` |
>
> Smallest magnitude number: (`1.0`) $\times 2^{(1-127)} = 2^{-126} \approx 1.2 × 10^{-38}$. Note the smallest biased exponent is $1$, because $0$ (all zeros) is reserved for [zero](#sec-zero) and [denorms](#sec-denorms).
>
> | s | exponent | significand |
> | :--: | :--: | :--: |
> | `s` | `0000 0001` | `000 0000 0000 0000 0000 0000` |
>

Because the floating point standard represents fractional components, it must now consider both **overflow** and **_underflow_** (fig-over-under-flow):

* Overflow: Magnitude of value is too large to represent.
* Underflow: Magnitude of value is too _small_ to represent.

![Number-line sketch of floating-point range showing overflow beyond about plus or minus 3.4 times 10^38 and an underflow gap around zero between approximately minus 1.2 times 10^-38 and plus 1.2 times 10^-38.](https://notes.cs61c.org/content/floating-point/images/over-under-flow.png)

*Floating point representations can encounter both overflow and underflow.*

> **Note:** Why don't _integers_ experience underflow?
>
> In the IEEE 754 normalized floating point representation, underflow refers to the gap between the two disjoint ranges of representable numbers. With integer representations, we can represent all valid numbers (i.e., integers) within a given range [`INT_MIN`, `INT_MAX`] because integer representations have the same step size of "1". There is therefore no "gap" in representation within this representable range.
>

Recall that with integers, integer overflow causes arithmetic results to "wrap around." This means adding large positive integers can result in negative integers. Unlike integer representations, floating point representations similar to the IEEE 754 standards can more “gracefully” handle overflow, underflow, and errors with special numbers, which we discuss next.

When floating point arithmetic causes overflow, we signal [infinity](#sec-infty) or directly represent arithmetic errors with [NaN](#sec-nans). With underflow, we _gradually_ move towards [zero](#sec-zero) with [denorms](#sec-denorms).

### Special Numbers

See the four non-normalized categories shown in tab-float-exp-fields.

#### Zero

Just like in the sign-magnitude zero, IEEE 754 floating point has two zeros (tab-float-zero). Recall that the standard was built for scientific computing! Having two zeros is mathematically useful. Two examples: limits towards zero and computing $\pm \infty$, the latter of which we discuss [next](#sec-infty)).

| value | s | exponent | significand |
| :-- | :--: | :--: | :--: |
| +0 | `0` | `0000 0000` | `000 0000 0000 0000 0000 0000` |
| -0 | `1` | `0000 0000` | `000 0000 0000 0000 0000 0000` |

If we consider its mathematical representation, zero is our first encounter with a floating point representation that is **not normalized**. After all, there $0.0$ in scientific notation has no leading 1!

Floating point hardware often implements zero by reserving the biased exponent value zero `00000000` to signal no normalization, i.e., not to implicitly add 1. If the significand is additionally all zeros, then the hardware knows it is zero. If the significand is _non_ zero, we represent _other non-normalized numbers_, which we discuss below as [denormalized numbers](#sec-denorms).

#### Infinity

The IEEE 754 standard defines positive infinity ($+\infty$) and negative infinity ($-\infty$), as shown in tab-float-zero. To represent infinity, we reserve the biased exponent value `11111111` and set the significand to zero.

| value | s | exponent | significand |
| :-- | :--: | :--: | :--: |
| $+\infty$ | `0` | `1111 1111` | `000 0000 0000 0000 0000 0000` |
| $-\infty$ | `1` | `1111 1111` | `000 0000 0000 0000 0000 0000` |

Because infinity is such an important concept in mathematics, the standard differentiates infinity from other arithmetic errors (which we discuss [next](#sec-nans)). Importantly, dividing by $\pm 0$ yields $\pm \infty$. Computations like $x / 0 > y$ should be representable,[^math] even if not as actual "numbers."

[^math]: We defer to math majors.

#### Not a Number (NaN)

What if we try to compute invalid arithmetic, like $\sqrt{-4}$ or $0/0$? For scientific computing, it may be more valuable to "bubble" these errors up to the user–instead of explicitly crashing the program or computing incorrect values due to wrap-around (e.g., in integer overflow).

**NaNs** (**N**ot **a** **N**umber) are values of the following form (tab-float-nan):

| s | exponent | significand |
| :--: | :--: | :--: |
| either | `1111 1111` | non-zero |

Because these values are triggered upon overflow (note the high exponent), they _contaminate_: $\text{op}(\text{NaN}, x) = \text{NaN}$.

Certain proprietary hardware for floating point go further and use the significand to encode or identify where errors occur. This practice of error codes is not defined in the standard.

#### Denormalized Numbers

##### Gap around zero

In the case of overflow, infinity seems reasonable—after all, it is one step size past the largest representable normalized float (approximately $3.4\times 10^{38}$). Similarly, with underflow, zero is indeed one step size past the _smallest_ representable normalized float ($2^{-126}$).

However, when we consider the mathematical range in question in fig-underflow, we observe a large **gap** around zero.

![Zoomed number line near zero showing the smallest normalized positive value at 2^-126 and a much smaller local spacing of 2^-149 between nearby normalized values.](https://notes.cs61c.org/content/floating-point/images/underflow.png)

*Because of underflow, there is a "gap" of representable numbers around zero.*

Magnitude-wise, this gap is _not huge_—$2^{-126}$ is tiny! However, consider the 23-bit precision of `float`s. For normalized numbers in this area, we can use our precision to take tiny step sizes of $2^{-149}$.

> **Note:** Show Explanation
>
> Smallest normalized number [from before](#sec-float-range): (`1.0`) $\times 2^{(1-127)} = 2^{-126}$
>
> | s | exponent | significand |
> | :--: | :--: | :--: |
> | `0` | `0000 0001` | `000 0000 0000 0000 0000 0000` |
>
> Second smallest normalized number: (`1.00...001`) $\times 2^{(1-127)} = (1 + 2^{-23}) \times 2^{-126} = 2^{-126} + 2^{-149}$
>
> | s | exponent | significand |
> | :--: | :--: | :--: |
> | `0` | `0000 0001` | `000 0000 0000 0000 0000 0001` |
>
> Smallest normalized step size is this difference: $2^{-149}$
>

In this range, we want to maintain high precision to represent tiny steps between said tiny numbers. However, because of the **implicit 1 in the normalized mantissa**—and zero's lack thereof—there is a relatively huge difference in step size between 0 and the smallest normalized number compared to the smallest and the second-smallest normalized numbers.

##### Gradual underflow

Given the above, the IEEE 754 standard specifies a range of numbers that can be still be used when we encounter underflow, so that not all arithmetic is lost. **Denormalized numbers** in the standard help support **gradual underflow**.[^gradual]

[^gradual]: If a denormalized number results from arithmetic of two normalized numbers, we _still say that underflow occured_. Put another way, denorms help preserve arithmetic precision during underflow.

The IEEE 754 standard defines denormalized numbers of the form in Equation eq-float-denorm. 

$$
(-1)^\text{s} \times (\text{significand}) \times 2^{-126}
$$

The standard specifies how to interpret fields for representing denormalized numbers, also known as **denorms** (tab-denorm):

| Field Name | Represents | Denormalized Numbers |
| :--- | :-- | :--- |
| s | Sign | 1 is negative; 0 is positive |
| exponent | `0000 0000` | The exponent for denormalized numbers is always implicitly $-126$. |
| significand | Fractional Component of the Mantissa | Interpret the significand as a 23-bit fraction (`0.xx...xx`). **Do not add implicit 1** to get the mantissa value. |

> **Note:** Why is it called denormalized?
>
> Recall our intuition from scientific notation: normalized numbers in binary must have a leading implicit 1 in the mantissa. By contrast, denormalized numbers got their moniker because they don't have this 1.
>
> Put another way, denorms are definitely the exception. There are only $2^{23}$ of them, and they represent tiny numbers in the unrepresentable underflow range. Normalized numbers are by far the lion's share of representable values, and when we say "float" we often mean normalized numbers.
>

The "implicit exponent" for denorms is the smallest normalized exponent: $2^{1 - 127} = 2^{-126}$. This denormalized exponent therefore enforces a uniform step size of $2^{-149}$ across the denormalized range and the smallest normalized numbers[^at-home]. This consistency also yields the **gradual underflow** we want, as shown in fig-underflow-gradual:

[^at-home]: We leave it to you to work this out.

![Gradual-underflow diagram showing denormalized values filling the region between zero and the smallest normalized value, with uniform tiny steps that connect smoothly to the normalized range.](https://notes.cs61c.org/content/floating-point/images/underflow-gradual.png)

*Gradual underflow by specifying **denormalized numbers** in the IEEE 754 standard.*

## 3.5 Floating Point: More Discussion

### Learning Outcomes

* Understand which floating point formats are used in practice

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 06.5 - Floating Point: Floating Point Discussion" <https://www.youtube.com/embed/VkLcogCQAho>

>

In a previous version of the course, we covered floating point in much more detail over multiple lectures. In recent semesters, we have reduced floating point topics to focus on the core of the standard, and we have not covered more advanced topics like arithmetic, casting, and other floating-point representations. For now, we leave this out-of-scope content below as general reference.

### Floating Point Addition

Let's consider arithmetic with floating point numbers.

Floating point addition is more complex than integer addition. We can't just add significands without considering the exponent value. In general:

* Denormalize to match exponents
* Add significands together
* Keep the matched exponent
* Normalize, possibly changing the exponent
* (Note: If signs differ, just perform a subtract instead.)

Because of how floating point numbers are stored, simple operations like addition are not always associative.

Define `x`, `y`, and `z` as $-1.5 \times 10^{38}$, $1.5 \times 10^{38}$, and $1.0$, respectively.

$$
\begin{align}
\texttt{x + (y + z)} &= -1.5 \times 10^{38} + (1.5 \times 10^{38} + 1.0) \\
&= -1.5 \times 10^{38} + (1.5 \times 10^{38}) \\
&= 0.0
\end{align}
$$

$$
\begin{align}
\texttt{(x + y) + z} &= (-1.5 \times 10^{38} + 1.5 \times 10^{38}) + 1.0 \\
&= 0.0 + 1.0\\
&= 1.0
\end{align}
$$

Remember, floating point effectively **approximates** real results. With bigger exponents, step size between floats gets bigger too. In this example, $1.5 \times 10^{38}$ is so much larger than $1.0$ that $1.5 \times 10^{38} + 1.0$ in floating point representation rounds to $1.5 \times 10^{38}$.

### Floating Point Rounding Modes

When we perform math on real numbers, we have to worry about rounding to fit the result in the significand field. The floating point hardware carries two extra bits of precision, and then rounds to get the proper value.

There are four primary rounding modes:

* **Round towards $+\infty$**. ALWAYS round “up”: 2.001 → 3, -2.001 → -2
* **Round towards $-\infty$**. ALWAYS round “down”: 1.999 →  1, -1.999 →  -2
* **Truncate**. Just drop the last bits (round towards 0)
* **Unbiased**. If midway, round to even.

The unbiased mode is the default, though the others can be specified. Unbiased works _almost_ like normal rounding. Generally, we round to the nearest representable number, e.g., 2.4 rounds to 2, 2.6 to 3, 2.5 to 2, 3.5 to 4, etc. If the value is on the borderline, we round to the nearest even number. In other words, if there is a "tie", half the time we round up; the other half time we round down. This "unbiased" nature ensures fairness on calculation by balancing out inaccuracies.

### Casting and converting

Rounding also occurs when converting between numeric types. In C:

* **`int` to `float`**: There are large integers that a `float` cannot handle exactly because it lacks enough bits in the significand. For instance, $2^{24} + 1$ will "snap" to the closest even float.
* **`float` to `int`**: Floating points with fractional components simply don't have integer representations. C uses **truncation** to coerce and convert floating point to the nearest integer.  For example, `(int) 1.5` gets chopped off to `1`.

Double-casting therefore does not work as expected. Code A and Code B below may not always print `"true"`:

```c
/* Code A */
int i = …;
if (i == (int)((float) i)) {
   printf("true\n");
}

/* Code B */
float f = …;
if (f == (float)((int) f)) {
   printf("true\n");
}
```

### Other Floating Point Representations

#### Precision vs. Accuracy

Recall from before:

* **Precision** is a count of the number of bits used to represent a value.
* **Accuracy** is the difference between the actual value of a number and its computer representation.

High precision permits high accuracy but doesn’t guarantee it.
It is possible to have high precision but low accuracy.

For example, consider `float pi = 3.14;`. `pi` will be represented using all 23 bits of the significand ("highly precise"), but it is only an approximation of $\pi$ ("not accurate").

Below, we discuss other floating point representations that can yield more accurate numbers in certain cases. However, because all of these representations are fixed precision (i.e., fixed bit-width) we cannot represent everything perfectly.

#### Even More Floating Point Representations

Still more representations exist. Here are a few from the IEEE 754 standard:

* **Quad-precision**, or IEEE 754 quadruple-precision format binary128. Defined as 128 bits (15 exponent bits, 112 significand bits) with unbelievable range and precision.
* **Oct-Precision**, or IEEE 754 octuple-precision format binary256. Defined as 256 bits (19 exponent bits, 236 significand bits).
* **Half-Precision**, or IEEE 754 half-precision format binary16. Defined as 16 bits (5 exponent bits, 10 significand bits).

Domain-specific architectures demand different number formats (tab-float-types). For example, the bfloat16[^bf16] on Google's Tensor Processing Unit (TPU) is defined over 16 bits (8 exponent bits, 7 significand bits); because of its wider exponent field, it covers the same range as IEEE 754 single-precision format at the expense of significand precision. This tradeoff is preferred given vanishing gradients towards zero for neural network training.

| Accelerator | int4 | int8 | int16 | fp16 | bf16[^bf16] | fp32 | tf32[^tf32] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Google TPU v1 | | x | | | | | |
| Google TPU v2 | | | | | x | | |
| Google TPU v3 | | | | | x | | |
| Nvidia Volta TensorCore | | x | | x | | x | |
| Nvidia Ampere TensorCore | x | x | x | x | x | x | x |
| Nvidia DLA | | x | x | x | | | |
| Intel AMX | | x | | | x | | |
| Amazon AWS Inferentia | | x | | x | x | | |
| Qualcomm Hexagon | | x | | | | | |
| Huawei Da Vinci | | x | | x | | | |
| MediaTek APU 3.0 | | x | x | x | | | |
| Samsung NPU | | x | | | | | |
| Tesla NPU | | x | | | | | |

[^tf32]: See [Nvidia's TensorFloat-32](https://en.wikipedia.org/wiki/TensorFloat-32).
[^bf16]: See [Google's bfloat16](https://docs.cloud.google.com/tpu/docs/bfloat16).

For those interested, we recommend reading about the proposed [Unum format](https://en.wikipedia.org/wiki/Unum_%28number_format%29), which suggests using _variable_ field widths for the exponent and significand. This format adds a "u-bit" to tell whether the number is exact or in-between unums.

## 3.6 Summary

### And in Conclusion$\dots$

The IEEE 754 standard defines a binary representation for floating point values using three fields.

![Reprint of the 32-bit IEEE 754 single-precision layout: sign bit, exponent field, and fraction bits ordered from most significant to least significant as in the floating-point representation section.](https://notes.cs61c.org/content/floating-point/#fig-float)

*Single-Precision (32-bit) Floating Point Representation (reprint of fig-float from [this section](#sec-fp)). The leftmost bit is the most significant bit; the rightmost bit is the least significant bit.*

* The *sign* determines the sign of the number ($0 $ for positive, $1 $ for negative).
* The *exponent* is in biased notation. For single-precision floating point numbers, the bias is $127$, which comes from $(2^{(8−1)} −1)$. For double-precision floating point numbers, the bias is $1023$.
  * An exponent of `00000000` represents either *zero*, if there is a zero mantissa, or a *denormalized number*, if there is a non-zero mantissa.
  * An exponent of `11111111` represents either *NaN*, if there is a non-zero mantissa, or *infinity*, if there is a zero mantissa.
* The *significand* is used to store a **fraction** instead of an integer and refers to the bits to the right of the leading "`1`" when normalized. For example, if a mantissa is `1.010011`, its significand is `010011`.

* For [normalized floats](#sec-normalized):

$$\text{Value} = (−1)^{\text{Sign}} × 2^{\text{Exp}-\text{Bias}} × 1.\text{Significand}_2$$

* For [denormalized floats](#sec-denorms), including [zero](#sec-zero):

$$\text{Value} = (−1)^{\text{Sign}} × 2^{\text{Exp}-\text{Bias}+1} × 0.\text{Significand}_2$$

When translating between binary and decimal floating point values, we must remember that there is a bias for the exponent.

![Reprint of the table summarizing IEEE 754 single-precision exponent encodings for normalized, denormalized, infinity, and NaN cases from the special floating-point values section.](https://notes.cs61c.org/content/floating-point/#tab-float-exp-fields)

*The IEEE 754 single-precision exponent field has values from $0$ to $255 (reprint of tab-float-exp-fields from [this section](#sec-special-floats)).*

### Textbook Readings

P&H 3.5, 3.9

### Additional References

* [IEEE 754 Converter](../../tools/ieee754-converter.md)

### Exercises

Check your knowledge!

#### Conceptual Review

**Official Practice (think for yourself first, then expand the solution to check)**
**True or False**: The idea of floating point is to use the ability to move the radix (decimal) point wherever to represent a large range of real numbers as exact as possible.

<details>
<summary>Official Solution</summary>


**True.** Floating point:

* Provides support for a wide range of values. (Both very small and very large)
* Helps programmers deal with errors in real arithmetic because floating point can represent $+\infty$, $-\infty$, $\text{NaN}$ (Not a Number)
* Keeps high precision. Recall that precision is a count of the number of bits in a computer word
used to represent a value. IEEE 754 allocates a majority of bits for the significand, allowing for
the use of a combination of negative powers of two to represent fractions.



<!--See: [Lecture 2 Slide 13](https://docs.google.com/presentation/d/1dmCk2fZz-P8VedzAXnVmJiYPKszVka5NKmTuLJ6hqZc/edit?slide=id.g2af3b38b3e2_1_154#slide=id.g2af3b38b3e2_1_154)-->

</details>

**Official Practice (think for yourself first, then expand the solution to check)**
**True or False**: Floating Point and Two’s Complement can represent the same total amount of numbers (any reals, integer, etc.) given the same number of bits.

<details>
<summary>Official Solution</summary>


**False.** Floating Point can represent infinities as well as NaNs, so the total amount of representable
numbers is lower than Two’s Complement, where every bit combination maps to a unique
integer value.

</details>

**Official Practice (think for yourself first, then expand the solution to check)**
**True or False**: The distance between floating point numbers increases as the absolute value of the numbers increase.

<details>
<summary>Official Solution</summary>


**True.** The uneven spacing is due to the exponent representation of floating point numbers. There are a fixed number of bits in the significand. In IEEE $32$-bit storage there are $23 $ bits for the significand, which means the LSB represents $2^{−23}$ times 2 to the exponent. For example, if the exponent is zero (after allowing for the offset) the difference between two neighboring floats will be $2^{−23}$. If the exponent is $8 $, the difference between two neighboring floats will be $2^{−15}$ because the mantissa is multiplied by $2 ^{8}$. Limited precision makes binary floating-point numbers discontinuous; there are gaps between them.


</details>

**Official Practice (think for yourself first, then expand the solution to check)**
**True or False**: Floating Point addition is associative.

<details>
<summary>Official Solution</summary>

**False.** Because of rounding errors, you can find Big and Small numbers such that: `(Small + Big) + Big != Small + (Big + Big)`

FP approximates results because it only has 23 bits for the significand.

</details>

**Official Practice (think it through yourself first, then expand the solution to compare)**
Why does normalized scientific notation always start with a 1 in base-2?

<details>
<summary>Official Solution</summary>

A non-zero digit is required prior to the radix in scientific notation, and since the only non-zero
digit in base-2 is 1, the normalized value will always start with a 1.

</details>
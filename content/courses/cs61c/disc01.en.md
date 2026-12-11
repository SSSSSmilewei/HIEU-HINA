# Discussion 1: Number Representation — Worksheet (selected)

> This page is a selection from the official UC Berkeley CS61C (Fall 2026) Discussion 1 materials, transcribed by the HINA Association for in-site study: the precheck with the official answers, plus a guide to the official worksheet. The complete official PDFs (worksheet, precheck, and solutions) are linked from this entry. © UC Berkeley CS61C course staff; for internal, non-commercial study use within our school only. The Chinese translation of this page is machine-assisted; in case of any discrepancy the English original prevails. Formatting of code snippets, tables and memory diagrams is simplified here—work from the official PDFs linked from this entry.

## Precheck — Number Representation (official)

**2.1** Depending on the context, the same sequence of bits may represent different things.

<details><summary>Official answer</summary>

**True.** The same bits can be interpreted in many different ways! The bits can represent anything from an unsigned number to a signed number or even, as we will cover later, a program. It is all dependent on its agreed upon interpretation.

</details>

**2.2** It is possible to get an overflow error in Two’s Complement when adding numbers of opposite signs.

<details><summary>Official answer</summary>

**False.** Overflow errors only occur when the correct result of the addition falls outside the range of [−2𝑛−1 , 2𝑛−1 − 1]. Adding numbers of opposite signs will not result in numbers outside of this range.

</details>

**2.3** If you interpret an 𝑛-bit Two’s complement number as an unsigned number, negative numbers would be smaller than positive numbers.

<details><summary>Official answer</summary>

**False.** In Two’s Complement, the MSB is always 1 for a negative number. This means EVERY negative number in Two’s Complement, when converted to unsigned, will be larger than the positive numbers.

</details>

**2.4** If you interpret an 𝑛-bit Bias notation number as an unsigned number (assume there are negative numbers for the given bias), negative numbers would be smaller than positive numbers.

<details><summary>Official answer</summary>

**True.** In bias notation, we subtract a bias from the unsigned interpretation to create the value. Regardless of where we ‘shift’ the range of representable values, the negative numbers, when converted to unsigned, will always stay smaller than the positive numbers. This is unlike Two’s Complement (see description above).

</details>

**2.5** We can represent fractions and decimals in our given number representation formats (unsigned, biased, and Two’s Complement).

<details><summary>Official answer</summary>

**False.** Our current representation formats has a major limitation; we can only represent and do arithmetic with integers. To successfully represent fractional values as well as numbers with extremely high magnitude beyond our current boundaries, we need another representation format.

</details>

## The full worksheet

The full worksheet drills radix conversion (binary/hex/decimal), two's complement ranges and overflow, and bias notation. Start with 2.1–2.2 (conversions), then the overflow exercises; the official solutions PDF steps through every answer.

Do the precheck first without unfolding the answers, then work through the worksheet from the official PDFs (worksheet + solutions) linked from this entry. The in-site practice questions on this entry re-test the same points interactively.

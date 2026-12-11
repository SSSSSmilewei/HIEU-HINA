# Note 5: Modular Arithmetic

> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.

## Modular Arithmetic

In several settings, such as error-correcting codes and cryptography, we sometimes wish to work over a smaller range of numbers. Modular arithmetic is useful in these settings, since it limits numbers to a predefined range $\{0, 1, \ldots, N-1\}$ and wraps around whenever you try to leave this range — like the hand of a clock (where $N = 12$) or the days of the week (where $N = 7$).

Example: calculating the time. When you calculate the time, you automatically use modular arithmetic. For example, if you are asked what time it will be 13 hours from 1 pm, you say 2 am rather than 14. Assuming that our clock displays 12 as 0, this entails limiting numbers to the predefined range $\{0, 1, 2, \ldots, 11\}$. Whenever you add two numbers in this setting, you divide by 12 and provide the remainder as the answer. If we wanted to know what the time would be 24 hours from 2 pm, the answer is easy: it would be 2 pm again. This is true not just for 24 hours, but for any multiple of 12 hours (ignoring the detail of am/pm). What about 25 hours from 2 pm? Since the time 24 hours from 2 pm is still 2 pm, after 25 hours it would be 3 pm. Another way to say this is that we add 1 hour, which is the remainder when we divide 25 by 12.

This example shows that under certain circumstances it makes sense to do arithmetic within the confines of a particular number (12 in this example). That is, we only keep track of the remainder when we divide by 12, and when we need to add two numbers, we just add the remainders. This method is quite efficient in the sense of keeping intermediate values as small as possible, and we shall see in later lectures how useful it can be.

More generally, we can define $x \bmod m$ (in words: "$x$ modulo $m$") to be the remainder $r$ when we divide $x$ by $m$. That is, if $x \equiv r \pmod{m}$, then $x = mq + r$ where $0 \le r \le m - 1$ and $q$ is an integer. Thus $29 \equiv 5 \pmod{12}$ and $13 \equiv 3 \pmod{5}$.

### Computation: Reduce Anytime

If we wish to calculate $x + y \pmod{m}$, we would first add $x + y$ and then calculate the remainder when we divide the result by $m$. For example, if $x = 14$ and $y = 25$ and $m = 12$, we would compute the remainder when we divide $x + y = 39$ by 12, and get the answer 3. Notice that we would get the same answer if we first computed $x \equiv 2 \pmod{12}$ and $y \equiv 1 \pmod{12}$ and added the results modulo 12 to get 3.

The same holds for subtraction: $x - y \pmod{12}$ is $-11 \pmod{12}$, which is 1. Again, we could have obtained this directly by simplifying first, i.e., $(x \bmod 12) - (y \bmod 12) \equiv 2 - 1 \equiv 1 \pmod{12}$. This idea saves us even more effort with multiplication: to compute $xy \pmod{12}$, we could first compute $xy = 14 \times 25 = 350$ and then compute the remainder when we divide by 12, which is 2. Notice that we get the same answer much more easily if we first compute $x \equiv 2 \pmod{12}$ and $y \equiv 1 \pmod{12}$ and simply multiply the results modulo 12.

More generally, while carrying out any sequence of additions, subtractions or multiplications mod $m$, we get the same answer if we reduce any intermediate results mod $m$. This can considerably simplify the calculations. We will formally prove the correctness of this claim in Theorem 5.1 below.

## Set Representation: Residue Classes

There is an alternative view of modular arithmetic which helps understand all this better. For any integer $m$, we say that $x$ and $y$ are congruent modulo $m$ if they differ by a multiple of $m$, or in symbols:

$$x \equiv y \ (\mathrm{mod}\ m) \Longleftrightarrow m \mid (x - y).$$

For example, 29 and 5 are congruent modulo 12 because 12 divides $29 - 5$. We can also write $22 \equiv -2 \pmod{12}$. Notice that $x$ and $y$ are congruent modulo $m$ if and only if they have the same remainder modulo $m$; in other words:

$$x \equiv y \ (\mathrm{mod}\ m) \Longleftrightarrow x \bmod m = y \bmod m.$$

What is the set of numbers that are congruent to 0 modulo 12? These are all the multiples of 12: $\{\ldots, -36, -24, -12, 0, 12, 24, 36, \ldots\}$. What about the set of numbers that are congruent to 1 modulo 12? These are all the numbers that give remainder 1 when divided by 12: $\{\ldots, -35, -23, -11, 1, 13, 25, 37, \ldots\}$. Similarly, the set of numbers congruent to 2 modulo 12 is $\{\ldots, -34, -22, -10, 2, 14, 26, 38, \ldots\}$. Notice that in this way we get 12 such sets of integers, and every integer belongs to one and only one of these sets.

In general, if we work modulo $m$, then we get $m$ such disjoint sets whose union is the set of all integers: these are often called residue classes mod $m$. We can think of each set as represented by the unique element it contains in the range $\{0, \ldots, m-1\}$. The set represented by element $i$ consists of all numbers $z$ such that $z = mq + i$ for some integer $q$. Observe that all of these numbers have remainder $i$ when divided by $m$; they are therefore congruent modulo $m$.

We can understand the operations of addition, subtraction and multiplication in terms of these sets. When we add two numbers, say $x \equiv 2 \pmod{12}$ and $y \equiv 1 \pmod{12}$, it does not matter which $x$ and $y$ we pick from the two sets, since the result is always an element of the set that contains 3. The same is true about subtraction and multiplication. It should now be clear that the elements of each set are interchangeable when computing modulo $m$, and this is why we can reduce any intermediate results modulo $m$. Here is a more formal way of stating this observation:

**Theorem 5.1.** If $a \equiv c \pmod{m}$ and $b \equiv d \pmod{m}$, then $a + b \equiv c + d \pmod{m}$ and $a \cdot b \equiv c \cdot d \pmod{m}$.

**Proof.** We know that $c = a + k \cdot m$ and $d = b + \ell \cdot m$ for integers $k, \ell$, so $c + d = a + k \cdot m + b + \ell \cdot m = a + b + (k + \ell) \cdot m$, which means that $a + b \equiv c + d \pmod{m}$. The proof for multiplication is similar and left as an exercise. $\blacksquare$

> **Exercise.** Complete the proof of Theorem 5.1 for multiplication.

What this theorem tells us is that we can always reduce any arithmetic expression modulo $m$ to a number in the range $\{0, 1, \ldots, m-1\}$. As an example, consider the expression $(13 + 11) \cdot 18 \pmod 7$. Using the above theorem several times we can write:

$$(13 + 11) \cdot 18 \equiv (6 + 4) \cdot 4 \equiv 10 \cdot 4 \equiv 3 \cdot 4 = 12 \equiv 5 \ (\mathrm{mod}\ 7).$$

In summary, we can always do basic arithmetic (multiplication, addition, subtraction) calculations modulo $m$ by reducing intermediate results modulo $m$. (Note that we haven't mentioned division — much more on that later!)

## Exponentiation: Repeated Squaring

Another standard operation in arithmetic algorithms (used heavily, e.g., in primality testing and RSA) is raising one number to a power modulo another number. I.e., how do we compute $x^y \pmod m$, where $x, y, m$ are natural numbers and $m > 1$? A naïve approach would be to compute the sequence $x, x^2, x^3, \ldots \pmod m$ up to $y$ terms, but this requires time exponential in the number of bits in $y$. We can do much better using the trick of repeated squaring:

```text
algorithm mod-exp(x, y, m)
  if y = 0 then return 1
  else
    z = mod-exp(x, y div 2, m)
    if y (mod 2) = 0 then return (z * z (mod m))
    else return (x * z * z (mod m))
```

This algorithm uses the fact that any $y > 0$ can be written as $y = 2a$ or $y = 2a + 1$, where $a = \lfloor y/2 \rfloor$ (which we have written as y div 2 in the above pseudo-code), plus the facts:

$$x^{2a} = (x^{a})^{2}; \qquad x^{2a+1} = x \cdot (x^{a})^{2}.$$

> **Exercise.** Use the above facts to prove by induction on $y$ that the algorithm always returns the correct value.

What is the running time? The main task here, as is usual for recursive algorithms, is to figure out how many recursive calls are made. We can see that the second argument, $y$, is (integer) divided by 2 in each call, so the number of recursive calls is exactly equal to the number of bits, $n$, in $y$. (The same is true, up to a small constant factor, if we let $n$ be the number of decimal digits in $y$.) Thus, if we charge only constant time for each arithmetic operation (div, mod etc.), then the running time of mod-exp is $O(n)$. Note that this is very efficient: it means that we can handle exponents with (at least) thousands of bits!

In a more realistic model (where we count the cost of operations at the bit level), we would need to look more carefully at the cost of each recursive call. Note first that the test on $y$ in the if-statement just involves looking at the least significant bit of $y$, and the computation of $\lfloor y/2 \rfloor$ is just a shift in the bit representation. Hence each of these operations takes only constant time. The cost of each recursive call is therefore dominated by the mod operation in the final result. (Since all arithmetic is being done mod $m$, the cost of this operation depends only on the number of bits in $m$ and $x$, and not on $y$.) A fuller analysis of such algorithms is performed in CS170. (You may want to analyze grade-school long division for binary numbers to understand how long a mod operation would take.)

## Inverses

We have so far discussed addition, multiplication and exponentiation. Subtraction is the inverse of addition and just requires us to notice that subtracting $b$ modulo $m$ is the same as adding $-b \equiv m - b \pmod{m}$. What about division? This is a bit harder. Over the reals, dividing by a number $x$ is the same as multiplying by $y = 1/x$; here $y$ is that number such that $x \cdot y = 1$. Of course we have to be careful when $x = 0$, since such a $y$ does not exist. Similarly, when we wish to divide by $x$ modulo $m$, we need to find $y \pmod m$ such that $x \cdot y \equiv 1 \pmod{m}$; then dividing by $x$ modulo $m$ will be the same as multiplying by $y$ modulo $m$. Such a $y$ is called the multiplicative inverse of $x$ modulo $m$. In our present setting of modular arithmetic, can we be sure that $x$ has an inverse mod $m$, and if so, is it unique (modulo $m$) and can we compute it?

As a first example, take $x = 8$ and $m = 15$. Then $2x = 16 \equiv 1 \pmod{15}$, so 2 is a multiplicative inverse of 8 mod 15. As a second example, take $x = 12$ and $m = 15$. Then the sequence $\{ax \pmod m : a = 1, 2, 3, \ldots\}$ is periodic, and takes on the values $(12, 9, 6, 3, 0, 12, 9, 6, \ldots)$. (Exercise: check this!) Thus 12 has no multiplicative inverse mod 15, since the number 1 never appears in this sequence.

This is the first warning sign that working in modular arithmetic might actually be very different from grade-school arithmetic. Two weird things are happening. First, there can be non-zero numbers that have no inverse. (In normal arithmetic, the only number that has no inverse is zero.) Second, the "times table" for a number that isn't zero can have zero showing up in it! So, e.g., 12 times 5 is equal to zero when we are considering numbers modulo 15. (In normal arithmetic, zero never shows up in the multiplication table for any number other than zero.)

So, when does $x$ have a multiplicative inverse modulo $m$? The answer is: if and only if the greatest common divisor of $m$ and $x$ is 1. Moreover, when the inverse exists it is unique. Recall that the greatest common divisor of two natural numbers $x$ and $y$, denoted $\gcd(x, y)$, is the largest natural number that divides them both. For example, $\gcd(30, 24) = 6$. If $\gcd(x, y)$ is 1, it means that $x$ and $y$ share no common factors (except 1). This is often expressed by saying that $x$ and $y$ are relatively prime, or coprime.

**Theorem 5.2.** Let $m, x$ be positive integers such that $\gcd(m, x) = 1$. Then $x$ has a multiplicative inverse modulo $m$, and it is unique (modulo $m$).

**Proof.** Consider the sequence of $m$ numbers $0, x, 2x, \ldots, (m-1)x$. We claim that these are all distinct modulo $m$. Since there are only $m$ distinct values modulo $m$, it must then be the case that $ax \equiv 1 \pmod{m}$ for exactly one $a \pmod m$. This $a$ is the unique multiplicative inverse of $x$. (Another way of expressing this property is that the operation of multiplication by $x$ is a bijection between the set of integers mod $m$ and itself: i.e., multiplication by $x$ maps each integer mod $m$ to a distinct integer mod $m$.)

To verify the above claim, suppose for contradiction that $ax \equiv bx \pmod{m}$ for two distinct values $a, b$ in the range $0 \le b < a \le m - 1$. Then we would have $(a - b)x \equiv 0 \pmod{m}$, or equivalently, $(a - b)x = km$ for some integer $k$ (possibly zero). However, $x$ and $m$ are relatively prime, so $x$ cannot share any factors with $m$. This implies that $a - b$ must be an integer multiple of $m$. This is not possible, since $a - b$ ranges between 1 and $m - 1$. $\blacksquare$

Actually it turns out that $\gcd(m, x) = 1$ is also a necessary condition for the existence of an inverse: i.e., if $\gcd(m, x) > 1$ then $x$ has no multiplicative inverse modulo $m$.

> **Exercise.** Verify this claim. (Hint: assume for contradiction that $x$ does have an inverse, say $a$. Then write down a non-modular equation that $x$, $m$ and $a$ must satisfy. Finally, derive a contradiction from the fact that $x$ and $m$ have a common factor $d > 1$.)

Since we know that multiplicative inverses are unique when $\gcd(m, x) = 1$, we shall write the inverse of $x$ as $x^{-1} \pmod m$. Being able to compute the multiplicative inverse of a number is crucial to many applications, so ideally the algorithm used should be efficient. It turns out that we can use an extended version of Euclid's algorithm, which computes the gcd of two numbers, to compute the multiplicative inverse; we will see how in the next note.

# Note 0: Review of Sets and Mathematical Notation

> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.

## Sets

A set is a well-defined collection of objects. These objects are called the elements or members of the set, and they can be anything: numbers, letters, people, cities, and even other sets. By convention, sets are usually denoted by capital letters, and a set can be described or defined by listing its elements and surrounding the list by curly braces. For example, we can describe the set $A$ as the set of the first five prime numbers, or write it out explicitly:

$$A = \{2, 3, 5, 7, 11\}$$

If $x$ is an element of $A$, we write $x \in A$; similarly, if $y$ is not an element of $A$, we write $y \notin A$. Two sets $A$ and $B$ are said to be equal, written $A = B$, if they have the same elements. The order and repetition of elements do not matter: for instance, $\{\text{red}, \text{white}, \text{blue}\}$, $\{\text{blue}, \text{white}, \text{red}\}$, and $\{\text{red}, \text{white}, \text{white}, \text{blue}\}$ all describe the same set. More complicated sets can be defined using a different notation. For example, the set of all rational numbers, denoted by $\mathbb{Q}$, can be written as:

$$\mathbb{Q} = \left\{\frac{a}{b} \,\middle|\, a, b \in \mathbb{Z},\ b \neq 0\right\}$$

In English, this is read as "the set of all fractions such that the numerator is an integer and the denominator is a non-zero integer."

## Cardinality

We can also talk about the size of a set, or its cardinality. If $A = \{1, 2, 3, 4\}$, then the cardinality of $A$, denoted by $|A|$, is $4$. It is possible for the cardinality of a set to be $0$. There is a unique such set, called the empty set, denoted by the symbol $\emptyset$. A set can also have an infinite number of elements, such as the set of all integers, the set of all prime numbers, or the set of all odd numbers.

## Subsets and Proper Subsets

If every element of a set $A$ is also in a set $B$, then we say that $A$ is a subset of $B$, written $A \subseteq B$. Equivalently, we can write $B \supseteq A$, and say that $B$ is a superset of $A$. A proper subset is a set $A$ that is strictly contained in $B$, written $A \subset B$, meaning that $A$ excludes at least one element of $B$. For example, consider the set $B = \{1, 2, 3, 4, 5\}$: $\{1, 2, 3\}$ is both a subset and a proper subset of $B$, while $\{1, 2, 3, 4, 5\}$ is a subset but not a proper subset of $B$. Here are a few basic properties regarding subsets:

- The empty set, denoted by $\{\}$ or $\emptyset$, is a proper subset of any nonempty set $A$: $\{\} \subset A$.
- The empty set is a subset of every set $B$: $\{\} \subseteq B$.
- Every set $A$ is a subset of itself: $A \subseteq A$.

## Intersections and Unions

The intersection of a set $A$ with a set $B$, written as $A \cap B$, is the set containing all elements which are in both $A$ and $B$. Two sets are said to be disjoint if $A \cap B = \emptyset$. The union of a set $A$ with a set $B$, written as $A \cup B$, is the set of all elements which are in either $A$ or $B$ or both. For example, if $A$ is the set of all positive even numbers and $B$ is the set of all positive odd numbers, then:

$$A \cap B = \emptyset, \qquad A \cup B = \mathbb{Z}^{+}$$

where $\mathbb{Z}^{+}$ denotes the set of all positive integers. Here are a few properties of intersections and unions:

- $A \cup B = B \cup A$
- $A \cup \emptyset = A$
- $A \cap B = B \cap A$
- $A \cap \emptyset = \emptyset$

## Complements

If $A$ and $B$ are two sets, then the relative complement of $A$ in $B$, or the set difference between $B$ and $A$, written as $B - A$ or $B \setminus A$, is the set of elements in $B$ but not in $A$:

$$B \setminus A = \{x \in B \mid x \notin A\}$$

For example, if $B = \{1, 2, 3\}$ and $A = \{3, 4, 5\}$, then $B \setminus A = \{1, 2\}$. For another example, if $\mathbb{R}$ is the set of real numbers and $\mathbb{Q}$ is the set of rational numbers, then $\mathbb{R} \setminus \mathbb{Q}$ is the set of irrational numbers. Here are some important properties of complements:

- $A \setminus A = \emptyset$
- $A \setminus \emptyset = A$
- $\emptyset \setminus A = \emptyset$

## Some Important Sets

In mathematics, some sets are referred to so commonly that they are denoted by special symbols:

- $\mathbb{N}$ denotes the set of all natural numbers: $\{0, 1, 2, 3, \ldots\}$.
- $\mathbb{Z}$ denotes the set of all integers: $\{\ldots, -2, -1, 0, 1, 2, \ldots\}$.
- $\mathbb{Q}$ denotes the set of all rational numbers: $\{a/b \mid a, b \in \mathbb{Z},\ b \neq 0\}$.
- $\mathbb{R}$ denotes the set of all real numbers.
- $\mathbb{C}$ denotes the set of all complex numbers.

A remark on the natural numbers: some people define the natural numbers to be the set $\{1, 2, 3, \ldots\}$, that is, $0$ is not included. This is a matter of convention. In this course, we will assume that $0$ is a natural number.

## Products and Power Sets

The Cartesian product (also called the cross product) of two sets $A$ and $B$, written as $A \times B$, is the set of all pairs whose first component is an element of $A$ and whose second component is an element of $B$. In set notation:

$$A \times B = \{(a, b) \mid a \in A,\ b \in B\}$$

For example, if $A = \{1, 2, 3\}$ and $B = \{u, v\}$, then:

$$A \times B = \{(1, u), (1, v), (2, u), (2, v), (3, u), (3, v)\}$$

And $\mathbb{N} \times \mathbb{N}$ is the set of all pairs of natural numbers:

$$\mathbb{N} \times \mathbb{N} = \{(0, 0), (1, 0), (0, 1), (1, 1), (2, 0), \ldots\}$$

Given a set $S$, the power set of $S$, denoted by $\mathcal{P}(S)$, is the set of all subsets of $S$: $\mathcal{P}(S) = \{T \mid T \subseteq S\}$. For example, if $S = \{1, 2, 3\}$, then the power set of $S$ is:

$$\mathcal{P}(S) = \{\{\}, \{1\}, \{2\}, \{3\}, \{1, 2\}, \{1, 3\}, \{2, 3\}, \{1, 2, 3\}\}$$

Note that, if $|S| = k$, then $|\mathcal{P}(S)| = 2^{k}$. Why? Each subset of $S$ is determined by independently deciding, for every element of $S$, whether to include it; each element offers two choices, so the number of subsets is $2 \times 2 \times \cdots \times 2 = 2^{k}$.

## Sums and Products

There is a compact notation for writing sums or products of large numbers of items. For example, to write $1 + 2 + \cdots + n$ without having to say "dot dot dot," we write $\sum_{i=1}^{n} i$. More generally, we can write the sum $f(m) + f(m + 1) + \cdots + f(n)$ as $\sum_{i=m}^{n} f(i)$. Thus, for example:

$$\sum_{i=5}^{n} i^2 = 5^2 + 6^2 + \cdots + n^2$$

Analogously, to write the product $f(m) f(m + 1) \cdots f(n)$ we use the notation $\prod_{i=m}^{n} f(i)$. For example, $\prod_{i=1}^{n} i$ is the product of the first $n$ positive integers, also known as the factorial $n!$:

$$\prod_{i=1}^{n} i = 1 \cdot 2 \cdots n$$

## Universal and Existential Quantifiers

Consider the statement: for all natural numbers $n$, the number $n^2 + n + 41$ is prime. Here, $n$ is quantified over all elements of the set $\mathbb{N}$ of natural numbers. In notation, we write:

$$(\forall n \in \mathbb{N})\,(n^2 + n + 41 \text{ is prime})$$

Here we have used the universal quantifier $\forall$ ("for all"). Is the statement true? If you try substituting small values of $n$, you will notice that $n^2 + n + 41$ is indeed prime for those values. But if you think harder, you can find larger values of $n$ for which it is not prime — can you find one? So the statement $(\forall n \in \mathbb{N})(n^2 + n + 41 \text{ is prime})$ is false: a single counterexample is enough to refute a universally quantified statement.

The existential quantifier $\exists$ ("there exists") is used in the following statement:

$$(\exists x \in \mathbb{Z})\,(x < 2 \wedge x^2 = 4)$$

The statement says that there is an integer $x$ which is less than $2$, but whose square is equal to $4$. This is a true statement (take $x = -2$).

We can also write statements using both kinds of quantifiers:

- $(\forall x \in \mathbb{Z})(\exists y \in \mathbb{Z})(y > x)$
- $(\exists y \in \mathbb{Z})(\forall x \in \mathbb{Z})(y > x)$

The first statement says that, given an integer, we can find a larger one. The second statement says something very different: that there is a largest integer! The first statement is true, the second is not. The two statements differ only in the order of their quantifiers, yet they mean completely different things — the order of quantifiers matters.

These notations appear throughout the course: the next note (Note 1) takes up mathematical proofs, and the language of sets and quantifiers is the basic toolkit for writing down the statements to be proved.

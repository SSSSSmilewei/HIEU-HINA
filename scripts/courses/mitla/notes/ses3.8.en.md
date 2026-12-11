# Left and Right Inverses; Pseudoinverse

> This page is the original English lecture summary from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the figures.

Although pseudoinverses will not appear on the exam, this lecture will help us to prepare.

## Two Sided Inverse

A **two sided inverse** of a matrix $A$ is a matrix $A^{-1}$ for which $AA^{-1} = I = A^{-1}A$. This is what we've called the inverse of $A$. Here $r = n = m$; the matrix $A$ has full rank.

## Left Inverse

Recall that $A$ has **full column rank** if its columns are independent; i.e. if $r = n$. In this case the nullspace of $A$ contains just the zero vector. The equation $Ax = b$ either has exactly one solution $x$ or is not solvable.

The matrix $A^T A$ is an invertible $n \times n$ symmetric matrix, so $(A^T A)^{-1}A^T A = I$. We say

$$
A^{-1}_{\text{left}} = (A^T A)^{-1}A^T
$$

is a **left inverse** of $A$. (There may be other left inverses as well, but this is our favorite.) The fact that $A^T A$ is invertible when $A$ has full column rank was central to our discussion of least squares.

Note that $AA^{-1}_{\text{left}}$ is an $m \times m$ matrix which only equals the identity if $m = n$. A rectangular matrix can't have a two sided inverse because either that matrix or its transpose has a nonzero nullspace.

## Right Inverse

If $A$ has **full row rank**, then $r = m$. The nullspace of $A^T$ contains only the zero vector; the rows of $A$ are independent. The equation $Ax = b$ always has at least one solution; the nullspace of $A$ has dimension $n - m$, so there will be $n - m$ free variables and (if $n > m$) infinitely many solutions!

Matrices with full row rank have **right inverses** $A^{-1}_{\text{right}}$ with $AA^{-1}_{\text{right}} = I$. The nicest one of these is

$$
A^{-1}_{\text{right}} = A^T(AA^T)^{-1}.
$$

Check: $A$ times $A^T(AA^T)^{-1}$ is $I$.

## Pseudoinverse

An invertible matrix ($r = m = n$) has only the zero vector in its nullspace and left nullspace. A matrix with full column rank $r = n$ has only the zero vector in its nullspace. A matrix with full row rank $r = m$ has only the zero vector in its left nullspace. The remaining case to consider is a matrix $A$ for which $r < n$ and $r < m$.

If $A$ has full column rank and $A^{-1}_{\text{left}} = (A^T A)^{-1}A^T$, then

$$
AA^{-1}_{\text{left}} = A(A^T A)^{-1}A^T = P
$$

is the matrix which projects $\mathbb{R}^m$ onto the column space of $A$. This is as close as we can get to the product $AM = I$.

Similarly, if $A$ has full row rank then $A^{-1}_{\text{right}}A = A^T(AA^T)^{-1}A$ is the matrix which projects $\mathbb{R}^n$ onto the row space of $A$.

It's nontrivial nullspaces that cause trouble when we try to invert matrices. If $Ax = 0$ for some nonzero $x$, then there's no hope of finding a matrix $A^{-1}$ that will reverse this process to give $A^{-1}0 = x$.

The vector $Ax$ is always in the column space of $A$. In fact, the correspondence between vectors $x$ in the ($r$ dimensional) row space and vectors $Ax$ in the ($r$ dimensional) column space is **one-to-one**. In other words, if $x \ne y$ are vectors in the row space of $A$ then $Ax \ne Ay$ in the column space of $A$. (The proof of this would make a good exam question.)

### Proof that if x ≠ y then Ax ≠ Ay

Suppose the statement is false. Then we can find $x \ne y$ in the row space of $A$ for which $Ax = Ay$. But then $A(x - y) = 0$, so $x - y$ is in the nullspace of $A$. But the row space of $A$ is closed under linear combinations (like subtraction), so $x - y$ is also in the row space. The only vector in both the nullspace and the row space is the zero vector, so $x - y = 0$. This contradicts our assumption that $x$ and $y$ are not equal to each other.

We conclude that the mapping $x \mapsto Ax$ from row space to column space is invertible. The inverse of this operation is called the **pseudoinverse** and is very useful to statisticians in their work with linear regression – they might not be able to guarantee that their matrices have full column rank $r = n$.

## Finding the Pseudoinverse A⁺

The pseudoinverse $A^+$ of $A$ is the matrix for which $x = A^+Ax$ for all $x$ in the row space of $A$. The nullspace of $A^+$ is the nullspace of $A^T$.

We start from the singular value decomposition $A = U\Sigma V^T$. Recall that $\Sigma$ is an $m \times n$ matrix whose entries are zero except for the singular values $\sigma_1, \sigma_2, \ldots, \sigma_r$ which appear on the diagonal of its first $r$ rows. The matrices $U$ and $V$ are orthogonal and therefore easy to invert. We only need to find a pseudoinverse for $\Sigma$.

The closest we can get to an inverse for $\Sigma$ is an $n \times m$ matrix $\Sigma^+$ whose first $r$ rows have $1/\sigma_1, 1/\sigma_2, \ldots, 1/\sigma_r$ on the diagonal. If $r = n = m$ then $\Sigma^+ = \Sigma^{-1}$. Always, the product of $\Sigma$ and $\Sigma^+$ is a square matrix whose first $r$ diagonal entries are 1 and whose other entries are 0.

If $A = U\Sigma V^T$ then its pseudoinverse is

$$
A^+ = V\Sigma^+U^T.
$$

(Recall that $Q^T = Q^{-1}$ for orthogonal matrices $U$, $V$ or $Q$.)

We would get a similar result if we included non-zero entries in the lower right corner of $\Sigma^+$, but we prefer not to have extra non-zero entries.

## Conclusion

Although pseudoinverses will not appear on the exam, many of the topics we covered while discussing them (the four subspaces, the SVD, orthogonal matrices) are likely to appear.

> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Summary

### And in Conclusion$\dots$

### Textbook Readings

P&H 1.7, 1.8, 2.11, 4.10, 4.11, 5.10, 6.1-6.3, 6.5, 6.7

### Additional References

### Exercises

Check your knowledge!

#### Conceptual Review

**Official exercise (think it through yourself first, then expand the solution to compare)**

1. **True/False?** Using write-through caches removes the need for cache coherence.

<details>
<summary>Solution (official)</summary>


**False.** You have a copy. I do a write (through, to memory). How do you get updated when you do a read?

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

2. **True/False?** Every processor store instruction must check contents of other caches.

<details>
<summary>Solution (official)</summary>


**False.** That's the point of these protocols, to know if others have copies and whether I need to just do a store or do other work.

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

3. **True/False?** Only one processor can cache any memory location at one time.

<details>
<summary>Solution (official)</summary>


**False.** What if they're all doing reads? That would be inefficient.

</details>

#### Short Exercises
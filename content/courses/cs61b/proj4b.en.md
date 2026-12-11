# Project 4B: Wordnet (Design)

> This page is the original English text of the official CS 61B Spring 2026 project page "Project 4B: Wordnet (Design)" on sp26.datastructur.es, shown alongside the Chinese translation. Code is kept verbatim.

> *Lectures needed for this project:*
>
> - Lecture 17 (Extends, Sets, Maps, and BSTs)
> - Lectures 21 & 22 (Graph Traversals and Implementations)
>
> *Partner policy:* No partners. You are welcome to discuss ideas with other students, but you are not allowed to share code, and the solution you submit should be your own work! See the [course policies page](https://sp26.datastructur.es/policies/#collaboration-policy) for more details.
>
> *LLM policy:* You may not use LLMs to write any code that you submit. See the [LLM policy page](https://sp26.datastructur.es/policies/#llm-policy) for more details.

In this project, you will design your own implementation plan for Wordnet — the rest of the NGordnet tool.

> **Platform supplement (for learners outside Berkeley)**: The two tasks in this phase (the checkpoint and the design document) are both submitted on Gradescope, which is not accessible outside Berkeley. Instead: read the Project 4C and 4D specs carefully, and use the questions under "Design Tips" below to check your understanding of Wordnet (what a synset is, what a hyponym is, what the output is for multiple input words, and what the output is for k > 0); you can still complete the design document locally with the official template — keep it once written, as it will be very useful when you work on Projects 4C and 4D.

## Task 0: Wordnet Spec

> Before you begin, please read the specs for [Project 4C: Wordnet (k == 0)](https://sp26.datastructur.es/proj4/proj4c/) and [Project 4D: Wordnet (k != 0)](https://sp26.datastructur.es/proj4/proj4d). The tasks below will not make sense without understanding the Wordnet spec!

## Task 1: Checkpoint

The [Project 4B: Wordnet Checkpoint](https://www.gradescope.com/courses/1211464/assignments/7764031/) is a conceptual assignment that checks your understanding of Wordnet. We recommend completing it before working on the design.

> Complete the [Project 4B: Wordnet Checkpoint](https://www.gradescope.com/courses/1211464/assignments/7764031/). You have unlimited submissions before the deadline, and solutions will be shown once you answer correctly. The checkpoint cannot be extended$^*$, as it is meant to help you get started with the rest of the project.
>
> $^*$*Students with DSP accommodations may request an extension for the checkpoint.*

## Task 2: Technical Design Doc

The [Project 4B: Wordnet Design](https://www.gradescope.com/courses/1211464/assignments/7764035/) is a design assignment that has you plan out your approach for Wordnet before you start implementing.

Your design document must include every section in the rubric below. For an introduction to design documents and examples, see the [Design Document Guide](https://sp26.datastructur.es/resources/design-doc-guide).

1. **Data (20%)**: Describe how the data will be used.
2. **Data Structures (20%)**: Describe which data structures you will use on the data.
3. **Algorithms (20%)**: Describe which algorithms you will use on the data structures and data.
4. **Complexity (20%)**: Describe the expected runtime and space complexity of your program.
5. **Diagram (20%)**: Describe how the data, data structures, and algorithms work together. This must be a visual representation.

We will grade the design document on completeness and effort, not correctness. The correctness of your eventual design will be checked by running the autograder on your code. We will aim to grade all design documents by the end of the week of the deadline.

Your design document must be readable and formatted for print, except for the diagram. Please submit the diagram as a separate page. If your diagram does not fit on one page, you may split it across multiple pages. Not following these instructions may result in a deduction in formatting points.

If you do not submit the design document by the deadline, we cannot guarantee that it will be graded by the end of that week.

If you plan to work on this project during office hours, we may ask to look at your design document in order to understand your approach. So please take this assignment seriously! Thinking through the project requirements during the design phase will help you enormously in the implementation phase.

> Write a design document for Wordnet and submit it to the [Project 4B: Wordnet Design](https://www.gradescope.com/courses/1211464/assignments/7764035/) assignment.

### Design Tips

Here are some questions to think about as you brainstorm:

#### General Questions

- Look around the `/browser` and `/main` folders to see the existing code. How does the demo in the `/demo` folder use the existing classes and methods?
- How does user input (e.g. the hyponyms of "cat", k > 0) get from the ngordnet webpage to us? How do we send results back to the webpage?

  - *We don't expect you to understand how the website works. But it's important to figure out where the boundaries of your implementation lie.*

- Which tasks overlap? Is there an opportunity to reuse methods across cases? Think about opportunities for helper methods and overloading.
- Can you find groups of data structures and methods that serve a similar, well-defined purpose? If so, consider moving them into a separate class. Building abstraction barriers helps manage code complexity.

#### Consider Edge Cases

- How will your implementation handle words that appear in multiple hyponyms?
- What is the expected output given a list of words? When is a synset a common hyponym of two words? Of multiple words? How will your implementation decide on the correct output?
- What is the expected output when the user provides k > 0? Does this connect to things we've done before?

### Template

If you'd like, we've provided a template. See [Project 4B: Wordnet Design Template](https://docs.google.com/document/d/1OEQTFUXAmjaeBwj6vujUKglEPM9igFzcxRUOS-Im5l8/edit?usp=sharing), also linked in the assignment below.

Alternatively, you can draw out your entire design as a diagram. If you choose to do this, make sure to include every part of the rubric.

## Submission

You've completed this phase once you've submitted the following two assignments!

1. [Project 4B: Wordnet Checkpoint](https://www.gradescope.com/courses/1211464/assignments/7764031/) (10 points)
2. [Project 4B: Wordnet Design](https://www.gradescope.com/courses/1211464/assignments/7764035/) (15 points)

The score you receive on Gradescope is your final score for this assignment (assuming you followed the [collaboration policy](https://sp26.datastructur.es/policies/#collaboration-policy)).

This spec was written by Daniel Wang and Ronnie Beggs as a new assignment in Fall 2025. The provided template was made by Kanav Mittal and Stella Kaval in Spring 2025 and modified by Daniel Wang.

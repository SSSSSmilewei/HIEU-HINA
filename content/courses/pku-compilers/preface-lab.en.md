> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lab Instructions

## Overview

In the compiler principles course practice, you need to develop a compiler that compiles the SysY language to RISC-V assembly. Of course, this step is a bit too large, so we have divided it into two steps:

1. Compile the SysY language to Koopa IR.
2. Generate RISC-V assembly from Koopa IR.

Koopa IR is an intermediate representation (IR) that we designed for the compiler principles course practice. Compared with the IR used in previous compiler practice courses, Koopa IR is more reasonable in design. It is similar in form to LLVM IR, but simplifies a considerable amount of content and focuses only on the parts needed for the practice.

At the same time, we have designed a [supporting runtime library](https://github.com/pku-minic/koopa) for Koopa IR. With this runtime library, your compiler can easily parse/generate/modify/output Koopa IR, and you do not need to consider other useless details at all.

## Code Submission

We have set up an [online judge system (OJ)](https://course.educg.net) to evaluate the compilers you complete. After development, you should upload your code to a Git repository (the OJ comes with a [GitLab](https://gitlab.eduxiji.net)). The OJ will pull the code from the repository and use your compiler to compile various test cases. Based on the execution results of the compiled test cases, it will determine whether your compiler functions properly, and thereby determine your grade for the practice part.

Given the practical situation:

1. Some big shots/great masters/super masters/gods are not satisfied with the IR we provide. They decide to complete everything from SysY to RISC-V themselves, including IR design, and even optimize the code during compilation.
2. Some less expert students have almost forgotten C/C++, and even if they complete the experiments according to the steps we have divided, they find it very difficult.

For the first point, our evaluation system will provide the following submission entries:

* **SysY to Koopa:** The judge will feed SysY code to your compiler and expect your compiler to output Koopa IR. The judge will check the correctness of the output.
* **SysY to RISC-V:** Same as above, but the input and output are SysY and RISC-V assembly respectively. No matter what IR your compiler uses, as long as it outputs correct assembly, it can pass the evaluation.
* **Performance test:** The input and output are SysY and RISC-V assembly respectively. The judge will not only check the correctness of the output, but also record the execution time of the output program to obtain performance data, and set up a performance leaderboard ~(directly open-book)~.

Subsequent chapters of the documentation will further introduce the details of the online evaluation system.

For the second point, our documentation has made many considerations in content organization.

## Content Organization of the Documentation

This online documentation will follow the idea from SysY to Koopa IR and then to RISC-V assembly, further dividing the two steps into ten stages, guiding everyone to start from zero, from easy to difficult, and gradually and incrementally build a real compiler:

* **Lv0 - Lv2:** Become familiar with the lab environment and framework, and build a simple compiler that can only handle `main` functions and `return`.
* **Lv3:** Add support for handling expressions (addition, subtraction, multiplication, division, modulo / comparison operations / logical operations) to your compiler.
* **Lv4:** Add support for handling variables/constants to your compiler.
* **Lv5:** Add support for handling statement blocks to your compiler, that is, a series of statements wrapped by `{` and `}`, and introduce the concept of scope at the same time.
* **Lv6 - Lv7:** Add support for handling `if` statements and `while` statements to your compiler; at this point your compiler can already handle all control flow in programs.
* **Lv8:** Add support for handling functions and global variables to your compiler.
* **Lv9:** Add support for handling arrays to your compiler; at this point your compiler can already conveniently write most practical programs.

Of course, if you have spare capacity, we have also prepared more optional content at the **Lv9+** stage:

* **Lv9+.1:** Enable your compiler to compile some more complex but more interesting programs.
* **Lv9+.2 - Lv9+.5:** Enable your compiler to support advanced features such as register allocation, optimization, and SSA form, and perform performance testing.
* **Lv9+.6:** Some entirely new topics in compilation directions unrelated to the SysY language.

Completing the optional content can earn bonus points.

## Grading Rules

On this site, self-study progress is evaluated via the **4 on-site OJ assignments** (lexer, expression evaluation & 3-address IR, nested-scope symbol table, linear-scan register allocation), the **timed final quiz**, and local Docker `autotest` (Lv1–Lv9 functional & performance tests); official PKU term grading weights follow each semester's syllabus.

## Deadline

> **Note:** The following regulations apply to the spring semester of 2022.

1. The soft deadline for the online judge part is 23:59 Beijing time on June 12, 2022 (Sunday).
2. The hard deadline for the online judge part is 23:59 Beijing time on June 25, 2022 (Saturday); after that, the online judge system will no longer accept any submissions.
3. The deadlines for the report, in-person test, and the performance testing part of the online judge are also scheduled for 23:59 Beijing time on June 25, 2022 (Saturday).

## Academic Integrity

> **Warning:** Academic integrity is far more important than the course practice itself.

Before starting the course practice, we need to clarify the following principles:

* **Strictly prohibited** to plagiarize/copy other students' code/reports.
* **Strictly prohibited** to provide your own code/reports to others.
* **Permitted** to refer to relevant open-source implementations, but you must state in your report what you referred to. **Strictly prohibited** to copy open-source implementations verbatim.

We will check the code/reports submitted by students for plagiarism, and we also accept reports from students. If similarity is found, regardless of whether you are the provider or the one who referred to it, **you will receive the same penalty**.

For serious cases of similarity, after investigation, the course team has the right to report the situation to the academic affairs office and carry out further serious handling in accordance with relevant regulations.

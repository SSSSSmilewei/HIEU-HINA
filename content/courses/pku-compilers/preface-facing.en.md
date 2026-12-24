> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# How to Approach Problems

> **Warning:** Please read this section carefully; these contents may be very useful when you encounter problems.

## Attitude Toward Facing Problems / Completing the Practice

In the process of completing the compiler practice, and even in your daily coding, you may encounter many problems, such as:

* You are not clear about how to use a certain tool.
* You are not clear about the approach to implementing a certain feature.
* Warnings or errors appear when compiling/linking code.
* A segmentation fault occurs when running the program.
* The program's output is far from what you expected.
* Various other problems...

It is not so much that encountering problems is a very normal thing as that not encountering problems is the abnormal thing.

We hope that when completing the course practice, you do not:

* Hold a perfunctory attitude; when you encounter problems, make random changes to your code, and as long as it passes the test cases, that's good enough.
* Find that random changes don't help, so directly ask experts/TAs/instructors for help without any thinking.
* Ask quite worthless questions when seeking help, such as: "My program has an error, what should I do?".
  * Imagine your friend who is a computer novice coming to ask you every few days, "My computer is broken, what should I do?", while not saying at all what actually happened; can you still maintain a healthy life with low blood pressure?
* Search wildly on certain domestic websites, find low-quality content on other domestic websites, and copy it extensively.
  * ~And then you are completely unaware that a problem you encounter a few days later is caused by copying garbage code.~
* Put off starting the course practice until the last minute, find that you cannot finish it, and frantically ask experts/TAs/instructors for help.

You should:

* Do not let any problem slip, **including warnings when compiling code**.
* When encountering a problem, think more about the reasons behind it and find its root cause.
* Solve problems independently, and at the same time **do not be afraid to try, do not be afraid to debug**; you will learn quite a lot in the process.
* When encountering a problem you cannot solve yourself: **STFW** (Search The F... Fantastic Web), **RTFM** (Read The Fantastic Manual), **RTFSC** (Read The Fantastic Source Code). Search engines and documentation/manuals can usually provide answers to the vast majority of problems; if not, the source code definitely will.
* Learn to break your dependence on Baidu, and **search for problems in English on Google/Bing**. I believe each of you has a B-tree in your heart about what the Chinese Internet is like.

> **Note:** If you really cannot hold on any longer while solving a problem, [listen to Uncle Neil's encouragement](https://www.bilibili.com/video/BV1Fi4y1t7uG).

## How to Ask Questions

According to an offhand statistic by TA MaxXing, in previous years' compiler practice courses, as many as 80% of students had no idea how to ask questions at all.

> TA, my compiler crashed. What should I do?

After hearing this question, the TA also crashed. What should we do?

Please do not ask questions like this anymore; such questions are worthless. Also, some problems can be solved by searching the documentation a little, or even by students trying them by hand a little, for example: “Can you write `add t0, t1, 123` in RISC-V assembly?” Rather than spending time asking others, you might as well write an assembly file yourself and let the assembler check it for you.

We hope everyone:

* **Think before asking:** Can you make some attempts to solve this problem yourself? For example, questions related to various language syntax and tool behavior.
* **Learn how to ask questions correctly:** Carefully read [How To Ask Questions The Smart Way](https://github.com/ryanhanwu/How-To-Ask-Questions-The-Smart-Way/blob/main/README-zh_CN.md) and [Don't Ask Questions Like an Idiot](https://github.com/tangx/Stop-Ask-Questions-The-Stupid-Ways/blob/master/README.md).
* If you still don't know how to ask, refer to the following question template:

```
我的编译器在输入为 XXX 的时候出现了 YYY 问题 (附完整的报错信息或截图).
我尝试 AAA, 发现 BBB, 我认为这代表 CCC.
我还尝试 DDD, 发现 EEE, 我认为这代表 FFF.
综上所述, 我觉得问题可能出在 GGG, 但之后我就没思路了, 请问我的分析是否正确? 问题的具体原因是什么呢?
```

## Questions TAs Will Not Answer / Will Answer

TAs will not answer:

* Questions unrelated to the course.
* Any question asked without thinking.
* Questions that can be found in the documentation.
* Questions that can be solved through your own attempts/debugging.

TAs will answer:

* Questions about problems existing in the evaluation platform/lab framework.
* Questions providing feedback that the lab design is unreasonable.
* Questions that describe the cause of the error in detail, include attempts to solve the problem, and also contain your own thinking.

## Why include this section

Why include this section, and why put it at the beginning?

1. These are all lessons learned the hard way.
2. Previous courses not only tormented the students but also tormented the teaching assistants 😭.

> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Online Judge Usage Instructions

To facilitate fair and impartial grading of everyone's assignments, we provide an online judge system for evaluating everyone's compiler implementations.

The online judge system is used in a way similar to other Online Judging systems (such as POJ). To complete one evaluation, you need to:

1. Use the [code hosting platform](https://gitlab.eduxiji.net) we provide to manage the source code of your compiler implementation.
2. Log in to the online judge system with the account we issued, and submit the repository address on the code hosting platform.
3. Wait for the online judge system to complete the following operations:
    * Pull and compile your compiler,
    * Use your compiler to compile all test cases,
    * Check the correctness of the generated test cases.
4. View the evaluation results returned by the online judge system. You may need to modify your compiler according to the results, commit the changes to your repository, and return to step 2 for a new round of evaluation.

## Submitting Code

You can use the issued account to log in to the code hosting platform of the online judge platform ([eduxiji.gitlab.net](https://gitlab.eduxiji.net)), and then create a new repo. After that, you can submit code to the code hosting platform following the general Git workflow.

!> **Warning:** Please be sure to set the visibility of the repo you create to “Private”, otherwise everyone will be able to see the code you submit on the platform!
<br><br>
In addition, the platform's GitLab **does not support SSH login**. When cloning repositories from the platform or submitting code to the platform, please be sure to use HTTPS.

## Logging In to the Online Judge System

You can visit [course.educg.net](https://course.educg.net) to log in to the online judge system. After entering the system, you can choose the submission entry for different stages.

For the evaluation entry and stage division of the compiler practice, please refer to the [Lab Instructions](https://pku-minic.github.io/online-doc/#/preface/lab) section of the documentation. You need to choose the appropriate submission entry and submit your compiler repository there.

## Submit for Evaluation

After selecting and entering the evaluation entry, you will see the following interface:

![Evaluation Entry Interface](https://pku-minic.github.io/online-doc/misc-app-ref/judging-1.png)

On the right side of the interface is the code editing area, but please note that you should fill in the URL of your compiler repository here, **not** the source code of your compiler. For example:

```
https://gitlab.eduxiji.net/MaxXing/pku-minic-test.git
```

If you need to submit a certain branch of the repository, you can use the following format:

```
https://gitlab.eduxiji.net/用户名/仓库名.git 分支名
```

Or:

```
https://gitlab.eduxiji.net/用户名/仓库名.git --branch=分支名
```

After filling it out, click the “Submit” button to submit the code to the system for online judging. The judging results will be displayed in the console window after a few minutes.

![Judging results](https://pku-minic.github.io/online-doc/misc-app-ref/judging-2.png)

## Project requirements/Input and output format

The online judging platform's requirements for the compiler project, as well as the input and output formats, are exactly the same as those for local testing, namely:

* Your compiler needs to support command-line arguments of the form `compiler <mode> <input-file> -o <output-file>`.
* Different judging entry points will invoke your compiler with different `<mode>`:
  * **Generate Koopa IR from SysY**: `-koopa`.
  * **Generate RISC-V assembly from SysY**: `-riscv`.
  * **Performance testing**: `-perf`.

**We strongly recommend that you submit to the online judge only after you are familiar with local testing**.

For specific requirements on the project and input format, please refer to the [Preparing Your Compiler](https://pku-minic.github.io/online-doc/#/misc-app-ref/environment?id=%E5%87%86%E5%A4%87%E4%BD%A0%E7%9A%84%E7%BC%96%E8%AF%91%E5%99%A8) section in the documentation.

The toolchain versions on the judge machine and in the latest `compiler-dev` Docker image are kept consistent.

## Checking the Evaluation Results

After evaluation is complete, the platform will return the evaluation results. The evaluation results include:

* **GPE**: Git Pull Error, the judge machine encountered a problem while pulling your project.
* **CCE**: Compile Compiler Error, the judge machine encountered a problem while compiling the compiler project you submitted.
* **CCTLE**: Compile Compiler Time Limit Exceeded, the judge machine timed out while compiling the compiler project you submitted (exceeded 300s).
* **CTE**: Compile Testcase Error, the judge machine encountered a problem while using the compiler you submitted to compile test cases.
* **CTTLE**: Compile Testcase Time Limit Exceeded, the judge machine timed out while using the compiler you submitted to compile test cases (the time to compile a single case exceeded 120s).
* **ONF**: Output Not Found, while using the compiler you submitted to compile test cases, the judge machine did not detect any content output by your compiler to the specified file.
* **AE**: Assemble Error, the judge machine encountered a problem while assembling the assembly code generated by your compiler.
* **ATLE**: Assemble Time Limit Exceeded, the judge machine timed out while assembling the assembly code generated by your compiler (the time to assemble a single case exceeded 60s).
* **RE**: Runtime Error, the judge machine encountered a problem while running the test cases generated by your compiler.
* **RTLE**: Runtime Time Limit Exceeded, the judge machine timed out while running the test cases generated by your compiler (the time to run a single case exceeded 120s).
* **TIE**: Time Info Error, the judge machine did not find runtime information while running the generated test cases. This error only occurs during performance testing, possibly because your compiler did not correctly handle the `starttime`/`stoptime` library functions.
* **WA**: Wrong Answer, while running the generated test cases, the judge machine detected that the output result did not match the expected output.
* **AC**: Accepted, the results of all functional tests are correct.
* **SKIPPED**: Skipped, the current test case has been skipped.
* **SE**: System Error, the judge machine encountered an expected (?) internal error.
* **UE**: Unexpected Error, the judge machine encountered an unexpected internal error. If this happens, please contact the teaching assistant immediately; the judge machine thinks it can still be saved.

## What If the Evaluation Fails?

Similar to a typical OJ for algorithm competitions, the online judge system for compiler practice also includes several **non-public** test cases.

If your compiler is implemented very rigorously, you should be able to pass all test cases; but if your compiler is written less rigorously and you are not so lucky—your compiler may fail on some hidden test cases, just like when you submit a solution in an algorithm contest and unfortunately get WA, except that the situation in compiler practice is a bit more complicated.

If you encounter this situation, we recommend that you:

* Based on the test point names, test case names, and error details provided by the platform, infer where your compiler has gone wrong.
* Refer to [Instructions for Using the Lab Environment](https://pku-minic.github.io/online-doc/#/misc-app-ref/environment?id=%E4%BD%BF%E7%94%A8%E5%85%B6%E4%BB%96%E6%B5%8B%E8%AF%95%E7%94%A8%E4%BE%8B), and use more test cases to ~torture~ debug your compiler.

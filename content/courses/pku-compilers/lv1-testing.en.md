> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv1.5. Testing

If you have already finished reading the first four sections, you can smoothly obtain a most rudimentary compiler. The next thing to do is testing.

## Local testing

> **Warning:** Local testing is very important! Please be sure to complete it carefully.
<br><br>
Compiler practice is different from other courses that also use an OJ: what you submit to the OJ is not a single code file, but a complete compiler project. If you do not test/debug in advance in the local lab environment, after submitting to the online judge, you may encounter many problems that leave you at a loss.

Assuming you have completed [Docker configuration](https://pku-minic.github.io/online-doc/#/lv0-env-config/docker), you can run:

```
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev \
  autotest -koopa -s lv1 /root/compiler
```

You need to replace `<project-dir>` with the path of your compiler project on the host machine. Also, before running the tests, you need to ensure that your compiler (assuming its name is `compiler`) can handle the following command-line arguments:

```
compiler -koopa 输入文件 -o 输出文件
```

Here, `-koopa` represents the Koopa IR file that your compiler should output, `<input-file>` represents the path of the input SysY source file, and `<output-file>` represents the output file path of the Koopa IR. Your compiler should parse `<input-file>` and output the generated Koopa IR to `<output-file>`.

The test program will use your compiler to compile the input into Koopa IR, and then use LLVM to further compile the Koopa IR into an executable file. Finally, the test program executes the executable file and checks whether the program's return value (that is, the return value of `main`) meets expectations. The test program **will not** check the form of the Koopa IR you output; the IR you output **will pass the test as long as it is functionally correct.**

For detailed usage of the lab environment/test scripts, please refer to [Lab Environment Usage Instructions](https://pku-minic.github.io/online-doc/#/misc-app-ref/environment). For ideas on debugging the compiler, please refer to [Debugging Your Compiler](https://pku-minic.github.io/online-doc/#/misc-app-ref/environment?id=%E8%B0%83%E8%AF%95%E4%BD%A0%E7%9A%84%E7%BC%96%E8%AF%91%E5%99%A8). For the working principle of the test scripts, please [RTFSC](https://github.com/pku-minic/compiler-dev/blob/master/autotest/autotest).

## Upload Code to the Evaluation Platform

At the beginning of the semester, we will send accounts for the online evaluation platform to the PKU email addresses of all students taking the Compilers course. For details, please pay attention to the instructions in class or notifications in the course group.

You can use the issued account to log in to the code hosting platform of the evaluation platform ([eduxiji.gitlab.net](https://gitlab.eduxiji.net)), and then create a new repo. After that, you can submit code to the code hosting platform following the general Git workflow.

> **Warning:** Be sure to set the visibility of the repo you create to “Private”, otherwise everyone will be able to see the code you submit on the platform!
<br><br>
In addition, the platform's GitLab **does not support SSH login**. When cloning repositories from the platform or submitting code to the platform, please be sure to use HTTPS.

## Online Evaluation

PKU's internal OJ is restricted to enrolled students; for self-study on this site, run the `autotest` command above in the local Docker environment and complete the matching on-site OJ assignments and final quiz.

For detailed instructions on using the online judge system, please refer to [Online Judge Usage Instructions](https://pku-minic.github.io/online-doc/#/misc-app-ref/oj).

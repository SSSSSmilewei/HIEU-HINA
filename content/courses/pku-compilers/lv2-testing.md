> 本页是北京大学编译原理实践课程官方在线文档（pku-minic/online-doc，文档 v2.0.0）的中文原文，由生成脚本自官方仓库原样搬运，仅将图片与站内链接改为绝对地址，未改写内容。官方文档由 MaxXing 撰写，采用 CC BY-NC-SA 4.0 许可（署名—非商业性使用—相同方式共享），原文见 pku-minic.github.io/online-doc。本页英文对照由海纳协会借助机器翻译批量生成、经抽查修订，是非官方译文，如有出入以中文原文为准；两者都仅供本校师生内部非商业学习交流使用，不得对外转载。

# Lv2.3. 测试

你已经写出了一个功能简单但初具形态的编译器了, 恭喜! 之后的章节中, 我们会进一步给这个编译器添加新的特性, 直至它能处理所有符合 SysY 语言规范的程序. 但在此之前, 你应该完成编译器的测试工作.

## 本地测试

假设你已经完成了 [Docker 的配置](https://pku-minic.github.io/online-doc/#/lv0-env-config/docker), 你可以执行:

```
docker run -it --rm -v 项目目录:/root/compiler maxxing/compiler-dev \
  autotest -riscv -s lv1 /root/compiler
```

你需要将 `项目目录` 替换为你的编译器项目在宿主机上的路径. 同时, 在运行测试前, 你需要确保你的编译器 (假设名称为 `compiler`) 能处理如下的命令行参数:

```
compiler -riscv 输入文件 -o 输出文件
```

其中, `-riscv` 代表你的编译器要输出 RISC-V 汇编文件, `输入文件` 代表输入的 SysY 源文件的路径, `输出文件` 代表 RISC-V 汇编的输出文件路径. 你的编译器应该解析 `输入文件`, 并把生成的 RISC-V 汇编输出到 `输出文件` 中.

> **提示：**为了同时兼容 Koopa IR 和 RISC-V 的测试, 你的编译器应该能够根据命令行参数的值, 判断当前正在执行何种测试, 然后决定只需要进行 IR 生成, 还是同时需要进行目标代码生成, 并向输出文件中输出 Koopa IR 或 RISC-V 汇编.

关于实验环境/测试脚本的详细使用方法, 请参考[实验环境使用说明](https://pku-minic.github.io/online-doc/#/misc-app-ref/environment).

## 在线评测

北大校内 OJ 仅面向选课同学开放；站内自学请先在本地 Docker 环境跑通上述 `autotest` 命令，同时完成对应阶段的站内判题作业与结课测验。

关于在线评测系统的详细使用方法, 请参考[在线评测使用说明](https://pku-minic.github.io/online-doc/#/misc-app-ref/oj).

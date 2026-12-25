# 实验 0：入门准备

> 本页由海纳协会编写，说明这次实验在站内怎样完成。官方原文见页面下方的链接。本站译文为非官方翻译，仅限本校非商业学习交流使用，版权归原作者所有。

## 这次要做什么

官方的实验 0 是「环境准备 + 热身」：装好 Python 和编辑器、认识课程配套的测验程序 `ok`、再做几道热身题。这次实验的题目已经改编成页面下方的 2 道练手题，可以直接在浏览器里作答：

1. 用表达式拼出 2026
2. 认识 ok：`-q` 和 `-u` 是什么

## 站内学习不需要装环境

整个课程都能在浏览器里完成：讲义、练手题、实验和作业的判题都在站内进行。装环境是**可选**的（见下），想本地写代码的再看。

## 本地装环境（可选）

1. 安装 Python 3（3.10 或更新的版本）。Windows 和 macOS 从 [python.org](https://www.python.org/downloads/) 下载安装包；Ubuntu/Debian 用 `sudo apt install python3`。
2. 安装一个编辑器，推荐 [Visual Studio Code](https://code.visualstudio.com/) 加 Python 扩展。
3. 下载 [lab00.zip](https://raw.githubusercontent.com/lr2933/cs61a-spring-2026/HEAD/lab/lab00/lab00.zip)，解压后在那个文件夹里打开终端，先跑 `python3 ok --local` 确认一切正常。

## ok 是什么

`ok` 是伯克利的自动测评程序：`python3 ok -q problem_name` 运行某一题的测试；`-u`（unlock，解锁）先让你逐行回答「解释器会显示什么」，答对才解锁这道题的测试；`--score` 汇总得分。自学者没有伯克利账号，命令后面要加 `--local`，也不需要提交。在站内做实验时用不到 `ok`，但了解它的用法对读官方材料有帮助。

## 参考答案

官方参考答案见页面下方的链接。建议做完、或者认真想过之后再看。

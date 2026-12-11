# Scheme 递归艺术比赛（选做）

> 本页由海纳协会编写，说明这个选做项目怎样参加。官方原文见页面下方的链接。

## 比赛是什么

官方在 Scheme 项目的解释器之外办的一个**完全选做**的小比赛：用 Scheme 程序画出一幅图（本学期也接受动画），学期末全班投票评奖。官方口号：「The output is art. But what about its source code? It's just as abstract.」——产出的图是艺术，生成它的源代码同样抽象。往届作品见页面下方的 Scheme Gallery 链接，有分形、海浪、像素画，也有纯 ASCII 的创意。

## 参加步骤（本地）

画图要用官方的 `abstract-turtle` 绘图库（海龟图形的 Scheme 版）：

1. 下载 [scheme_contest.zip](https://raw.githubusercontent.com/lr2933/cs61a-spring-2026/HEAD/proj/scheme_contest/scheme_contest.zip) 并解压。它要用到你项目 4 写好的 `scheme` 解释器。
2. 安装绘图库（二选一）：
   - 从 [abstract_turtle.zip](https://raw.githubusercontent.com/lr2933/cs61a-spring-2026/HEAD/assets/interpreter/abstract_turtle.zip) 下载并解压进 `scheme_contest` 目录（里面应有 `canvas.py`、`color_names.py`）；
   - 或者直接 `pip3 install abstract-turtle`。
3. 在 `contest.scm` 里写你的作品，然后渲染：
   `python3 scheme contest.scm --pillow-turtle --turtle-save-path output`
   （如果报错，换 `python3 scheme contest.scm --turtle-save-path output`，改用 tkinter 渲染，效果相同。）
4. 生成 `output.png`。交动画的话提交 PNG/GIF，`contest.scm` 里的 `draw` 过程要画完作品后点一下退出。

想提交投票就把图传到 postimages.org 并按官方说明提交（官方会匿名分发给全班投票，作品里**不要**包含个人信息）；自学者也可以只在自己的仓库里留档，协会内部分享。

## 写什么样的程序

- 用的正是教材 3.2.5 节的海龟图形：`forward`、`begin_fill`、`penup` 之类的过程，加上你自己的递归。
- 从最小可跑的图案开始：先画一个三角形，再让每条边长出更小的自己，改成三份、加上旋转和配色，分形就出来了。
- 这是全学期所学的一次自由发挥：递归结构（第 9–10 讲）、`define` 与 `lambda`（第 26 讲）、你自己的解释器（项目 4）一起工作。

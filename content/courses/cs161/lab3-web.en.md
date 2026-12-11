# 实验 3：Web 与协议安全编程（Python）

> This page is the in-site lab description by the HINA Association. Full problem details, judging, and hints live in the assignment workspace; this page only explains how it fits the course.

## Which Step It Drills

教材 Web 单元的三个判定器：HTML 转义（XSS 的根本防御）、SQL 注入静态判定与参数化查询、同源策略与 CSP 判定——把「上下文转义」「代码与数据分离」「源的三元组」变成能跑的代码。

## Judging

输入输出判题：纯 Python 标准库，在沙箱真实运行、逐字节比对；判定规则在题面里逐条给出，按规则实现即得唯一输出。

## Suggested Order

1. Read the corresponding textbook chapters first (第 17 章 SQL 注入、第 19 章同源策略、第 22 章 XSS);
2. Finish the problems in the workspace (three-level hints each; explanations unlock after passing);
3. Carry the discipline back into your own C / Python projects: **check bounds before touching pointers; check overflow before doing arithmetic**.

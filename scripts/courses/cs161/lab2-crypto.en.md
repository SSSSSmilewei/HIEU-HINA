# 实验 2：现代密码学编程（Python）

> This page is the in-site lab description by the HINA Association. Full problem details, judging, and hints live in the assignment workspace; this page only explains how it fits the course.

## Which Step It Drills

教材第 6—8 章的动手版：在一个纯标准库可实现的 Feistel 玩具分组密码上，完成 CBC/CTR 加解密与字节翻转分析、PKCS#7 与 Padding Oracle 攻击模拟、HMAC 与 Merkle 树完整性校验。

## Judging

输入输出判题：纯 Python 标准库（hashlib/hmac），在沙箱真实运行、逐字节比对；Padding Oracle 题要求实现标准攻击算法（不得直接解密）。

## Suggested Order

1. Read the corresponding textbook chapters first (第 6 章对称加密、第 7 章哈希、第 8 章消息认证码);
2. Finish the problems in the workspace (three-level hints each; explanations unlock after passing);
3. Carry the discipline back into your own C / Python projects: **check bounds before touching pointers; check overflow before doing arithmetic**.

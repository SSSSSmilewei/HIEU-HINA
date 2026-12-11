"""CS161 站内 OJ 作业包生成：lab1-memory（C，ctest）/ lab2-crypto（Python，io）/ lab3-web（Python，io）。

三个实验对应教材的三大实战单元：
- Lab1 内存安全：带边界检查的安全复制/拼接（strlcpy/strlcat 语义）与防整数溢出的运算
  （教材第 2、3 章），ctest 判题——学员 .c 与官方风格测试文件一起 gcc 编译运行；
- Lab2 现代密码学：玩具 Feistel 分组密码上的 CBC/CTR 加解密与字节翻转分析、PKCS#7 与
  Padding Oracle 攻击模拟、HMAC 与 Merkle 树完整性校验（教材第 6—8 章），纯标准库；
- Lab3 Web 与协议安全：HTML 转义、SQL 注入判定与参数化查询校验、同源策略/CSP 判定器
  （教材第 17—19、22 章）。

参考解与测试的信任链（不进公开仓库）：
- C 参考解与官方风格测试在 .staging/cs161-refs/（gitignore）；本脚本现场 gcc 编译测试、
  实跑得出 ctest 期望输出；Python 参考解现场逐用例实跑得出期望输出（绝不手写）。
- 骨架（files/）全部可编译可运行、输出与期望不同（judge 实跑 WA，无 CE）。

用法（仓库根目录）：python3 scripts/courses/cs161/gen_assignments.py
"""

import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/oj/assignments/cs161")
REFS = os.path.join(ROOT, ".staging/cs161-refs")

# ---------------------------------------------------------------- Lab1（C，ctest）

C_SKELETONS = {
"bounded_copy": r"""/* Lab1 练习 1：安全复制（strlcpy 语义）。
 * 最多复制 dstsize-1 字节、总是 NUL 结尾；返回 strlen(src)（源串完整长度）。
 * 教材第 3 章：strcpy 不检查目标大小，是缓冲区溢出的头号来源。
 */
#include <stddef.h>

size_t bounded_copy(char *dst, size_t dstsize, const char *src) {
    /* TODO: 实现。注意 dstsize 为 0 时一个字节都不能写。 */
    return 0;
}
""",
"bounded_append": r"""/* Lab1 练习 2：安全拼接（strlcat 语义）。
 * 把 src 拼到 dst 尾部（最多写到 dstsize-1 处的 NUL）；返回 strlen(dst)+strlen(src)。
 */
#include <stddef.h>

size_t bounded_append(char *dst, size_t dstsize, const char *src) {
    /* TODO: 实现。先算 dst 现有长度（不能越过缓冲区），再拼接。 */
    return 0;
}
""",
"checked_arith": r"""/* Lab1 练习 3：防整数溢出的运算（教材第 3 章）。
 * 成功返回 0 并写 *out；会溢出返回 -1，*out 不被改动。
 */
#include <stddef.h>
#include <stdint.h>

int checked_add(size_t a, size_t b, size_t *out) {
    /* TODO: 无符号溢出判定：a + b > SIZE_MAX <=> b > SIZE_MAX - a */
    return -1;
}

int checked_mul(size_t a, size_t b, size_t *out) {
    /* TODO: 乘法溢出判定：a != 0 且 b > SIZE_MAX / a 时溢出 */
    return -1;
}
""",
}

LAB1 = [
    ("bounded_copy", "练习 1：安全复制（bounded_copy）", "Exercise 1: Bounded Copy"),
    ("bounded_append", "练习 2：安全拼接（bounded_append）", "Exercise 2: Bounded Append"),
    ("checked_arith", "练习 3：防溢出运算（checked_add / checked_mul）", "Exercise 3: Overflow-Checked Arithmetic"),
]

LAB1_ZH = {
"bounded_copy": """## 题目背景

教材第 3 章反复强调：C 标准库的 `strcpy`、`strcat`、`sprintf` 不检查目标缓冲区大小，是缓冲区溢出的头号来源。现代系统用 `strlcpy`（BSD）、`strcpy_s`（C11 附录 K）这类「带边界」的替代品。本实验亲手实现一个。

## 题目描述

实现函数（原型不能改）：

```c
size_t bounded_copy(char *dst, size_t dstsize, const char *src);
```

语义（strlcpy）：把 `src` 复制到 `dst`，最多写入 `dstsize - 1` 个字符，**总是写入 NUL 结尾**；返回 `strlen(src)`（源串的完整长度，不含 NUL）。要求：

- `dstsize == 0` 时一个字节都不写（包括 NUL），仍返回 `strlen(src)`；
- 不越界：只允许写 `dst[0 .. dstsize-1]`；
- 不读过界：`src` 读到 NUL 即止。

判定方式：你的 `.c` 文件和只读的官方风格测试 `test_bounded_copy.c` 一起用 gcc 编译运行，全部断言通过且输出与期望一致才算 AC。

## 样例

`bounded_copy(buf, 8, "abcdefghij")`：`buf` 变成 `"abcdefg"`（7 个字符 + NUL），返回 `10`。""",
"bounded_append": """## 题目背景

`strcat` 同样不检查边界：目标缓冲区装不下就会越界写。`strlcat` 只允许写到 `dstsize - 1` 处，并告诉你「如果缓冲区够大，拼接后会有多长」。

## 题目描述

实现函数（原型不能改）：

```c
size_t bounded_append(char *dst, size_t dstsize, const char *src);
```

语义（strlcat）：把 `src` 追加到 `dst` 里已有的字符串后面，最多把 `dst` 写到 `dstsize - 1` 个字符加 NUL；返回 `strlen(dst) + strlen(src)`（「拼接后的完整长度」，无论装没装得下）。要求：

- 先安全地求出 `dst` 现有长度（扫描时**不能越过缓冲区**）；
- 缓冲区已满或只剩 NUL 位时不追加任何字符；
- 不越界、不读过界。

判定方式：与只读测试 `test_bounded_append.c` 一起编译运行，断言全过即 AC。

## 样例

`char buf[8] = "ab"; bounded_append(buf, 8, "cdefghij")`：`buf` 变为 `"abcdefg"`，返回 `10`。""",
"checked_arith": """## 题目背景

教材第 3 章：无符号整数运算是**模 2^64 回绕**，有符号溢出是未定义行为。分配内存前算 `count * sizeof(T)` 时一旦回绕，malloc 了一个小缓冲区、再按 count 写——就是堆溢出。所以安全代码必须「先检查、后运算」。

## 题目描述

实现两个函数（原型不能改）：

```c
int checked_add(size_t a, size_t b, size_t *out);   /* a + b */
int checked_mul(size_t a, size_t b, size_t *out);   /* a * b */
```

不溢出返回 `0` 并把结果写进 `*out`；会溢出返回 `-1`，**`*out` 保持不变**。判定规则（题面即判据，测试按此判）：

- 加法：`a + b` 溢出当且仅当 `b > SIZE_MAX - a`；
- 乘法：`a != 0` 且 `b > SIZE_MAX / a` 时溢出；`a == 0` 永不溢出。

判定方式：与只读测试 `test_checked_arith.c` 一起编译运行，断言全过即 AC。

## 样例

`checked_add(SIZE_MAX, 1, &out)` 返回 `-1`；`checked_mul(0, SIZE_MAX, &out)` 返回 `0` 且 `out == 0`。""",
}

LAB1_EN = {
"bounded_copy": """## Background

Chapter 3 of the textbook hammers on one point: C's `strcpy`, `strcat`, and `sprintf` never check the size of the destination buffer, making them the top source of buffer overflows. Modern systems use bounded replacements such as `strlcpy` (BSD) or `strcpy_s` (C11 Annex K). In this lab you implement one yourself.

## Problem

Implement the function (the prototype must not change):

```c
size_t bounded_copy(char *dst, size_t dstsize, const char *src);
```

strlcpy semantics: copy `src` into `dst`, writing at most `dstsize - 1` characters, **always NUL-terminating**; return `strlen(src)` (the full source length, without the NUL). Requirements:

- when `dstsize == 0`, write nothing at all (not even a NUL) and still return `strlen(src)`;
- never write out of bounds: only `dst[0 .. dstsize-1]` may be written;
- never read past the end of `src`: stop at its NUL.

Judging: your `.c` file is compiled together with the read-only official-style test `test_bounded_copy.c` and run in the sandbox; all assertions must pass and the output must match exactly.

## Sample

`bounded_copy(buf, 8, "abcdefghij")`: `buf` becomes `"abcdefg"` (7 characters + NUL), and the return value is `10`.""",
"bounded_append": """## Background

`strcat` likewise never checks bounds: if the destination cannot hold the result it writes out of bounds. `strlcat` writes at most up to `dstsize - 1` and tells you how long the concatenation *would* be.

## Problem

Implement the function (the prototype must not change):

```c
size_t bounded_append(char *dst, size_t dstsize, const char *src);
```

strlcat semantics: append `src` after the string already in `dst`, writing at most `dstsize - 1` characters plus NUL; return `strlen(dst) + strlen(src)` (the full concatenated length, regardless of what fit). Requirements:

- first compute the current length of `dst` safely (the scan **must not run past the buffer**);
- when the buffer is full or only the NUL slot remains, append nothing;
- never write out of bounds or read past the end of `src`.

Judging: compiled together with the read-only test `test_bounded_append.c`; all assertions passing is AC.

## Sample

`char buf[8] = "ab"; bounded_append(buf, 8, "cdefghij")`: `buf` becomes `"abcdefg"`, return value `10`.""",
"checked_arith": """## Background

Chapter 3 of the textbook: unsigned arithmetic **wraps around mod 2^64**, and signed overflow is undefined behavior. If `count * sizeof(T)` wraps before a malloc, you get a tiny buffer written `count` times—a heap overflow. Safe code must "check first, operate second".

## Problem

Implement the two functions (prototypes must not change):

```c
int checked_add(size_t a, size_t b, size_t *out);   /* a + b */
int checked_mul(size_t a, size_t b, size_t *out);   /* a * b */
```

Return `0` on success and write the result into `*out`; return `-1` on overflow, leaving `*out` **unchanged**. The rules (the tests judge exactly by them):

- addition: `a + b` overflows iff `b > SIZE_MAX - a`;
- multiplication: overflows when `a != 0` and `b > SIZE_MAX / a`; `a == 0` never overflows.

Judging: compiled together with the read-only test `test_checked_arith.c`; all assertions passing is AC.

## Samples

`checked_add(SIZE_MAX, 1, &out)` returns `-1`; `checked_mul(0, SIZE_MAX, &out)` returns `0` with `out == 0`.""",
}

LAB1_HINTS = {
"bounded_copy": [
    "循环条件把两个出口写在一起：`src[i] != '\\0' && i < dstsize - 1`；出循环后补 `dst[i] = '\\0'`。",
    "返回值是「源串完整长度」，不是复制进去的长度——复制结束还得再数一遍 src 的长度（或边复制边数）。",
    "伪代码：`size_t i = 0; for (; src[i] && i < dstsize-1; i++) dst[i] = src[i]; dst[i] = 0; return strlen(src);`。注意 dstsize==0 时直接返回 strlen(src)。",
],
"bounded_append": [
    "先安全地数 dst 现有长度：`while (dlen + 1 < dstsize && dst[dlen]) dlen++;`——既不会越过缓冲区，也不会在未 NUL 结尾时失控。",
    "能拼的长度是 `dstsize - 1 - dlen`（放 NUL 之前的位置数）；实际拼 `min(strlen(src), 余量)`。",
    "返回值是 `dlen + slen`（拼接后的理论长度）。缓冲区满时（dlen >= dstsize-1）什么都不写。",
],
"checked_arith": [
    "无符号加法没有「负数」，判定溢出只有一种安全写法：先算 `SIZE_MAX - a` 再比较 b（这个减法永不回绕）。",
    "乘法用整除比较：`b > SIZE_MAX / a` 等价于 `a * b > SIZE_MAX`，且除法不会溢出。a == 0 单独短路。",
    "有符号数别用 `a > 0 && b > 0 && a + b < 0` 这种写法（溢出是 UB，编译器可能优化掉）；同样先检查后运算。",
],
}

LAB1_KNOWLEDGE = {
    "bounded_copy": ("第 2 章：x86 汇编与调用栈", "/courses/cs161/learn/sec-x86"),
    "bounded_append": ("第 3 章：内存安全漏洞", "/courses/cs161/learn/sec-vulns"),
    "checked_arith": ("第 3 章：内存安全漏洞", "/courses/cs161/learn/sec-vulns"),
}

# ---------------------------------------------------------------- Lab2 / Lab3（Python，io）

PY_SKELETON = """import sys


def main() -> None:
    for line in sys.stdin:
        parts = line.split()
        if not parts:
            continue
        op = parts[0]
        # TODO: 按题面实现 {OPS} 的语义，每行输出一行结果。
        print("TODO:" + op)


if __name__ == "__main__":
    main()
"""

LAB2_CASES = {
"modes": [
    "E-CBC 0102030405060708090a0b0c0d0e0f10 0011223344556677 48656c6c6f2c20776f726c64\n"
    "D-CBC 0102030405060708090a0b0c0d0e0f10 0011223344556677 3629db4d629e2c0721b5df08fe8622f6\n",

    "E-CTR 0102030405060708090a0b0c0d0e0f10 cafebabe 48656c6c6f2c20776f726c64\n"
    "D-CTR 0102030405060708090a0b0c0d0e0f10 cafebabe 9cf24a43f54726a6989b5e35\n"
    "FLIP-CTR 0102030405060708090a0b0c0d0e0f10 cafebabe 9cf24a43f54726a6989b5e35 0 ff\n",

    "FLIP-CBC 0102030405060708090a0b0c0d0e0f10 0011223344556677 3629db4d629e2c0721b5df08fe8622f6 0 1 01\n"
    "FLIP-CBC 0102030405060708090a0b0c0d0e0f10 0011223344556677 3629db4d629e2c0721b5df08fe8622f6 1 3 01\n"
    "D-CBC 0102030405060708090a0b0c0d0e0f10 0011223344556677 4d11eb6de18497186f736c64\n",

    "E-CBC 2b7e151628aed2a6abf7158809cf4f3c aabbccddeeff0011 00112233\n"
    "E-CTR 2b7e151628aed2a6abf7158809cf4f3c 00000001 00112233\n"
    "E-CBC 2b7e151628aed2a6abf7158809cf4f3c aabbccddeeff0011 00112233445566778899aabbccddeeff\n",

    "E-CBC 0102030405060708090a0b0c0d0e0f10 0011223344556677 \n"
    "D-CBC 0102030405060708090a0b0c0d0e0f10 0011223344556677 6f8ef4a156b9740dc070e250aad6a9c1\n",
],
"padding-oracle": [
    "PAD 61\nUNPAD 6107070707070707\nUNPAD 6102020202020202\nUNPAD 61080808080808080808080808080808\n",

    "ENCRYPT 0102030405060708090a0b0c0d0e0f10 0011223344556677 deadbeefcafebabe01020304\n"
    "ORACLE 0102030405060708090a0b0c0d0e0f10 0011223344556677 c7fb1f17d0f332472331efe7dad70b55\n"
    "ORACLE 0102030405060708090a0b0c0d0e0f10 0011223344556677 c7fb1f17d0f332472331efe7dad70b56\n",

    "ATTACK 0102030405060708090a0b0c0d0e0f10 0011223344556677 c7fb1f17d0f332472331efe7dad70b55\n"
    "UNPAD 0102030404040404\n",

    "ATTACK 0102030405060708090a0b0c0d0e0f10 0011223344556677 3629db4d629e2c0721b5df08fe8622f6\n"
    "ATTACK 2b7e151628aed2a6abf7158809cf4f3c aabbccddeeff0011 52c445209ae33f9e37e67940c70c88b477eca61fdc01e584e7b1eef67b5b3050\n",
],
"hmac-merkle": [
    "HMAC 2b7e151628aed2a6abf7158809cf4f3c 616263\n"
    "HMAC-HAND 2b7e151628aed2a6abf7158809cf4f3c 616263\n"
    "VERIFY 2b7e151628aed2a6abf7158809cf4f3c 616263 a8bb9c7b5472df8334fd3c58cd61b39f6cd2d7ef4637e30481847f2e04446de0\n"
    "VERIFY 2b7e151628aed2a6abf7158809cf4f3c 616263 dead\n",

    "MERKLE-ROOT 61 62 63\n"
    "MERKLE-ROOT 61 62 63 64\n"
    "MERKLE-ROOT 61 62 63 64 65\n"
    "MERKLE-ROOT 61\n",

    "MERKLE-PROOF 1 61 62 63\n"
    "MERKLE-VERIFY 1 e9636069c740c9ff51625b01a0b040396d265a9b920cc6febdfa5ecc9f58ecce 2 "
    "022a6979e6dab7aa5ae4c3e5e45f7e977112a7e63593820dbec1ec738a24f93c "
    "f823659f40f78b119777f292c62ef577fab1c07ebc9df7115a726ee9fc94e7fb 61 62 63\n"
    "MERKLE-VERIFY 1 e9636069c740c9ff51625b01a0b040396d265a9b920cc6febdfa5ecc9f58ecce 2 "
    "022a6979e6dab7aa5ae4c3e5e45f7e977112a7e63593820dbec1ec738a24f93c "
    "f823659f40f78b119777f292c62ef577fab1c07ebc9df7115a726ee9fc94e7fb 61 62 64\n",

    "MERKLE-PROOF 2 61 62 63 64 65\n"
    "MERKLE-ROOT 0a0b 0c0d\n"
    "HMAC 0102030405060708090a0b0c0d0e0f10 0011223344556677\n",
],
}

LAB3_CASES = {
"escape-html": [
    "ESC <script>alert('XSS')</script>\n"
    "ESC Tom & Jerry\n"
    "ESC a < b and c > d\n",

    "ESC <img src=x onerror=\"alert(1)\">\n"
    "ESC It's a \"quote\"\n",

    "ESC <b>bold</b> &amp; already-escaped input\n"
    "ESC plain text no entities\n",

    "ESC ' OR 1=1 --\n"
    "ESC \" onmouseover=\"alert(document.cookie)\n",
],
"sql-injection": [
    'SQL cursor.execute("SELECT * FROM users WHERE name = ?", (name,))\n'
    'SQL cursor.execute("SELECT * FROM users WHERE name = \'" + name + "\'")\n'
    'SQL cursor.execute(f"SELECT * FROM t WHERE a={a}")\n'
    'SQL cursor.execute("SELECT 1")\n',

    'SQL cursor.execute("SELECT * FROM t WHERE id = %s" % user_id)\n'
    'SQL cursor.execute("SELECT * FROM t WHERE id = ?".format(user_id))\n'
    'SQL cursor.execute("INSERT INTO t VALUES (?, ?)", (a, b))\n'
    'SQL cursor.execute("SELECT * FROM t WHERE x = \'" + x + "\' AND y = \'" + y + "\'")\n',

    'SQL cursor.execute("DELETE FROM t WHERE id = ?", (the_id,))\n'
    'SQL cursor.execute("SELECT * FROM t")\n'
    'SQL cursor.execute("UPDATE t SET a = ? WHERE b = ?", (val, key))\n'
    'SQL db.cursor().execute("SELECT * FROM t WHERE c = ?", (c,))\n',
],
"sop-csp": [
    "SOP http://a.com/page http://a.com/other\n"
    "SOP http://a.com https://a.com\n"
    "SOP http://a.com:81/x http://a.com/y\n"
    "SOP http://www.a.com http://a.com\n"
    "SOP https://sub.a.com/x https://sub.a.com/y\n",

    "CSP https://bank.com 'self',https://cdn.bank.com https://cdn.bank.com/app.js\n"
    "CSP https://bank.com 'self',https://cdn.bank.com https://evil.com/app.js\n"
    "CSP https://bank.com 'self',https://cdn.bank.com https://bank.com/page\n",

    "CSP https://bank.com *.bank.com https://login.bank.com/x.js\n"
    "CSP https://bank.com *.bank.com https://bank.com/x.js\n"
    "CSP https://bank.com *.bank.com https://notbank.com/x.js\n",

    "CSP http://a.com 'none' http://a.com/x.js\n"
    "CSP http://a.com https: https://anything.org/lib.js\n"
    "CSP http://a.com https: http://anything.org/lib.js\n",
],
}

LAB2_ZH = {
"modes": """## 题目背景

教材第 6 章讲了一次一密为何不可用、分组密码与工作模式怎么接棒。本实验用一个**纯标准库可实现**的玩具分组密码，把 CBC、CTR 两种模式和它们的「字节翻转」性质亲手算一遍。玩具密码采用 4 轮 Feistel 结构（真分组密码 DES 的同款骨架），轮函数用 SHA-256：

- 分组 **8 字节**，密钥任意长（只作哈希前缀）；
- `E_k(x)`：`L = x[0:4]`，`R = x[4:8]`，第 r 轮（r = 1..4）执行 `(L, R) ← (R, L ⊕ F_k(r, R))`，其中 `F_k(r, R) = SHA256(key ‖ r 的 8 字节大端表示 ‖ R)` 的**前 4 字节**；输出 `L ‖ R`；
- `D_k(y)`：第 r 轮（r = 4..1）执行 `(L, R) ← (R ⊕ F_k(r, L), L)`。

## 题目描述

对每行指令输出一行结果（hex 小写）：

- `E-CTR key nonce pt` → CTR 加密：密钥流第 j 块（j 从 0 起）为 `E_k(nonce ‖ j 的 4 字节大端)`，nonce 固定 4 字节；密文 = 明文 ⊕ 密钥流（截到明文长）；
- `D-CTR key nonce ct` → CTR 解密（同一运算）；
- `E-CBC key iv pt` → CBC 加密：`C_i = E_k(P_i ⊕ C_{i-1})`，`C_0 = IV`（8 字节）；明文先做 **PKCS#7 填充**（补 `n` 个值为 `n` 的字节，n ∈ 1..8，使总长为 8 的倍数）；
- `D-CBC key iv ct` → CBC 解密：`P_i = D_k(C_i) ⊕ C_{i-1}`，再做**严格** PKCS#7 去填充；填充或长度非法输出 `PADDING ERROR`；
- `FLIP-CTR key nonce ct byte xor` → 把密文第 `byte` 字节（0 起）异或 `xor`（1 字节 hex）后做 `D-CTR`；
- `FLIP-CBC key iv ct block byte xor` → 把密文第 `block` 组（0 起）第 `byte` 字节（0 起）异或 `xor` 后做 `D-CBC`。

`FLIP` 两条指令就是教材反复考的**字节翻转分析**：CTR 模式翻转一个密文字节只翻转对应明文字节；CBC 模式翻转 `C_i` 的一个字节会**打乱整个 `P_i`**、并精确翻转 `P_{i+1}` 的同位字节。

## 输入输出

每行一条指令（参数均十六进制小写），输出对应的一行。""",
"padding-oracle": """## 题目背景

教材第 8 章（认证加密）之前有一道经典思考：只保证密文能解密、不认证填充，会怎样？**Padding Oracle 攻击**：服务器对「填充非法」和「填充合法但内容错」返回不同反应，攻击者据此逐字节恢复明文——全程不碰密钥。本实验用与上一题同款的玩具密码（8 字节分组、4 轮 Feistel）完整复现这场攻击。

## 题目描述

对每行指令输出一行（hex 小写）：

- `PAD pt` → PKCS#7 填充（块 8）；
- `UNPAD b` → 严格去填充；非法输出 `PADDING ERROR`（判据：长度非 8 的倍数、末字节 n 不在 1..8、或末 n 字节不全等于 n）；
- `ENCRYPT key iv pt` → CBC 加密（PKCS#7，同上一题）；
- `ORACLE key iv ct` → 模拟 padding oracle：解密并严格校验填充，输出 `VALID` / `INVALID`；
- `ATTACK key iv ct` → **只用上面的 oracle**，恢复最后一个明文块（含填充字节）：标准算法从最后一字节往前进，第 i 轮把「前一块」的对应字节区对齐成 `i` 再穷举 256 个值；i = 1 时有多个值可能通过校验，必须**扰动前一字节再确认**。输出恢复出的整块 hex。

`ATTACK` 的输出与真明文块逐字节一致（判题保证）；你的实现不得直接用 key 解密——写出标准算法才对得上所有用例。

## 输入输出

每行一条指令，输出对应的一行。""",
"hmac-merkle": """## 题目背景

教材第 7、8 章：哈希本身不带密钥、不提供认证；带密钥的哈希是 **HMAC**（教材给出 ipad 0x36 / opad 0x5c 构造）。要保护的块很多时，逐块发 MAC 太浪费——**Merkle 树**用一个根哈希承诺所有块，单块验证只需 O(log n) 的审计路径。

## 题目描述

对每行指令输出一行（hex 小写）：

- `HMAC key msg` → HMAC-SHA256 标签（可以用 `hmac` 模块，也可以手搓）；
- `HMAC-HAND key msg` → 手搓版（教材公式：key 补零到 64 字节，`HMAC = H((K ⊕ opad) ‖ H((K ⊕ ipad) ‖ msg))`，ipad = 0x36、opad = 0x5c；key 超过 64 字节先做一次 SHA-256）；
- `VERIFY key msg tag` → 恒时比较（`hmac.compare_digest`），输出 `VALID` / `INVALID`；
- `MERKLE-ROOT b1 b2 …` → RFC 6962 式 Merkle 根：叶 = `SHA256(0x00 ‖ 块)`，内部节点 = `SHA256(0x01 ‖ 左 ‖ 右)`，每层**奇数个节点时复制末节点**；无块时根 = `SHA256("")`；
- `MERKLE-PROOF i b1 b2 …` → 第 i 块的审计路径：从叶到根每一步的兄弟哈希，空格分隔；
- `MERKLE-VERIFY i root COUNT p1 p2 … b1 b2 …` → 用 COUNT 条审计路径从第 i 块重算到根，与 root 比对，输出 `VALID` / `INVALID`。

## 输入输出

每行一条指令，输出对应的一行。""",
}

LAB2_EN = {
"modes": """## Background

Chapter 6 of the textbook explains why the one-time pad is impractical and how block ciphers and modes of operation take over. This lab computes CBC and CTR—plus their bit-flip properties—by hand with a toy block cipher implementable in the pure standard library. The toy cipher uses a 4-round Feistel structure (the same skeleton as DES), with SHA-256 as the round function:

- block size **8 bytes**; the key is arbitrary-length (used only as a hash prefix);
- `E_k(x)`: with `L = x[0:4]`, `R = x[4:8]`, round r (r = 1..4) does `(L, R) ← (R, L ⊕ F_k(r, R))`, where `F_k(r, R)` is the **first 4 bytes** of `SHA256(key ‖ r as an 8-byte big-endian integer ‖ R)`; the output is `L ‖ R`;
- `D_k(y)`: round r (r = 4..1) does `(L, R) ← (R ⊕ F_k(r, L), L)`.

## Problem

For each command line print one line of output (lowercase hex):

- `E-CTR key nonce pt` → CTR encryption: keystream block j (j from 0) is `E_k(nonce ‖ j as a 4-byte big-endian integer)`, nonce is 4 bytes; ciphertext = plaintext ⊕ keystream (truncated to the plaintext length);
- `D-CTR key nonce ct` → CTR decryption (the same operation);
- `E-CBC key iv pt` → CBC encryption: `C_i = E_k(P_i ⊕ C_{i-1})` with `C_0 = IV` (8 bytes); the plaintext is first **PKCS#7-padded** (append `n` bytes of value `n`, n ∈ 1..8, to a multiple of 8);
- `D-CBC key iv ct` → CBC decryption: `P_i = D_k(C_i) ⊕ C_{i-1}`, then **strict** PKCS#7 unpadding; print `PADDING ERROR` if the padding or length is invalid;
- `FLIP-CTR key nonce ct byte xor` → XOR byte number `byte` (0-based) of the ciphertext with `xor` (a 1-byte hex), then run `D-CTR`;
- `FLIP-CBC key iv ct block byte xor` → XOR byte `byte` (0-based) of block `block` (0-based) of the ciphertext with `xor`, then run `D-CBC`.

The two `FLIP` commands are exactly the **bit-flip analysis** the textbook keeps testing: in CTR, flipping one ciphertext byte flips exactly the corresponding plaintext byte; in CBC, flipping a byte of `C_i` **scrambles all of `P_i`** and flips exactly the same byte of `P_{i+1}`.

## Input/Output

One command per line (all arguments lowercase hex), one output line per command.""",
"padding-oracle": """## Background

Before authenticated encryption, Chapter 8 poses a classic thought experiment: what if a server only decrypts and reports padding errors without authenticating? The **padding-oracle attack**: the server reacts differently to "invalid padding" than to "valid padding, wrong content", and an attacker recovers the plaintext byte by byte—without ever touching the key. This lab reproduces the full attack using the same toy cipher as the previous exercise (8-byte blocks, 4-round Feistel).

## Problem

For each command line print one line (lowercase hex):

- `PAD pt` → PKCS#7 padding (block size 8);
- `UNPAD b` → strict unpadding; print `PADDING ERROR` if invalid (criteria: length not a multiple of 8, last byte n outside 1..8, or the last n bytes not all equal to n);
- `ENCRYPT key iv pt` → CBC encryption (PKCS#7, same as the previous exercise);
- `ORACLE key iv ct` → a simulated padding oracle: decrypt and strictly validate the padding, print `VALID` / `INVALID`;
- `ATTACK key iv ct` → recover the **last plaintext block (including padding bytes)** using *only* the oracle above: the standard algorithm works from the last byte forward; in round i it aligns the corresponding bytes of "the previous block" to `i` and tries all 256 values; at i = 1 several values may pass the check, so you must **perturb the preceding byte and re-confirm**. Print the recovered block as hex.

The `ATTACK` output matches the true plaintext block byte for byte (guaranteed by the test data); your implementation must not decrypt with the key directly—only the standard algorithm matches every case.

## Input/Output

One command per line, one output line per command.""",
"hmac-merkle": """## Background

Chapters 7–8 of the textbook: a bare hash takes no key and provides no authentication; the keyed hash is **HMAC** (the textbook gives the ipad 0x36 / opad 0x5c construction). When there are many blocks to protect, sending a MAC per block is wasteful—a **Merkle tree** commits to all blocks with one root hash, and each block can be verified with an O(log n) audit path.

## Problem

For each command line print one line (lowercase hex):

- `HMAC key msg` → the HMAC-SHA256 tag (you may use the `hmac` module or hand-roll it);
- `HMAC-HAND key msg` → the hand-rolled version (textbook formula: zero-pad the key to 64 bytes, `HMAC = H((K ⊕ opad) ‖ H((K ⊕ ipad) ‖ msg))` with ipad = 0x36, opad = 0x5c; if the key exceeds 64 bytes, hash it first);
- `VERIFY key msg tag` → constant-time comparison (`hmac.compare_digest`), print `VALID` / `INVALID`;
- `MERKLE-ROOT b1 b2 …` → the RFC-6962-style Merkle root: leaf = `SHA256(0x00 ‖ block)`, internal node = `SHA256(0x01 ‖ left ‖ right)`, and each level **duplicates its last node when the count is odd**; with no blocks the root is `SHA256("")`;
- `MERKLE-PROOF i b1 b2 …` → the audit path of block i: the sibling hash at each step from leaf to root, space-separated;
- `MERKLE-VERIFY i root COUNT p1 p2 … b1 b2 …` → recompute up from block i along the COUNT audit-path hashes and compare with root, print `VALID` / `INVALID`.

## Input/Output

One command per line, one output line per command.""",
}

LAB3_ZH = {
"escape-html": """## 题目背景

教材第 22 章（XSS）：防御的第一原则是**输出编码（escaping）**——把不可信数据放进 HTML 前按上下文转义，让浏览器永远把它当数据、不当代码。本实验实现 HTML 文本上下文的标准转义器，并用攻击载荷检验。

## 题目描述

对每行指令 `ESC <原文>` 输出转义结果（原文可以含空格，取 `ESC ` 之后的全部内容）。替换规则（与 Python `html.escape(s, quote=True)` 完全一致）：

| 字符 | 替换为 |
| --- | --- |
| `&` | `&amp;` |
| `<` | `&lt;` |
| `>` | `&gt;` |
| `"` | `&quot;` |
| `'` | `&#x27;` |

注意：`&` 必须最先替换——否则会把前一步产物里的 `&` 再转义一遍（**双重转义 bug**）。

## 输入输出

每行 `ESC <原文>`，输出一行转义结果。""",
"sql-injection": """## 题目背景

教材第 17 章（SQL 注入）：把用户输入直接拼进 SQL 语句，攻击者就能改写查询的语义（`' OR 1=1 --`）。根本防法只有一条——**参数化查询**：SQL 模板与数据彻底分离。

## 题目描述

实现一个静态判定器：对每行 `SQL <一条 cursor.execute 调用>`，输出 `SAFE` 或 `UNSAFE`。

判定规则（按顺序检查，命中即输出）：

1. `execute` 的**第一个参数**是完全由一对引号包住的字符串字面量（引号内不再出现同类引号）→ `SAFE`（占位符 `?` 由第二个参数的元组提供，数据与代码已分离）；
2. 第一个参数里出现**任何一种拼接**：`+` 拼接、f-string（`f"` / `f'` 开头）、`.format(`、`%` 格式化 → `UNSAFE`；
3. 其他情形（不是字面量也没有拼接识别到，例如传入变量）→ `UNSAFE`。

本题只考「能不能一眼看出拼接」，不做完整 SQL 语法分析；`db.cursor().execute(...)` 这类链式调用同样取 `execute(` 之后的第一个参数判定。

## 输入输出

每行 `SQL <代码>`，输出一行 `SAFE` / `UNSAFE`。""",
"sop-csp": """## 题目背景

教材第 19 章（同源策略）与第 22 章（CSP）：浏览器用「三元组（协议、域名、端口）」定义源；内容安全策略（CSP）让页面自己声明「脚本可以从哪里加载」，是 XSS 的第二道防线。本实验实现这两个判定器。

## 题目描述

对每行指令输出一行：

- `SOP <url-a> <url-b>` → 比较两个 URL 的源：三元组（scheme、host 小写、端口——未写明时 http 用 80、https 用 443）全部相同输出 `SAME`，否则 `DIFFERENT`（路径、查询、片段不参与）；
- `CSP <page-origin> <policy> <url>` → 判断 `url` 能否被 `policy` 放行，输出 `ALLOW` / `BLOCK`。`policy` 是逗号分隔的来源表，任一来源放行即 `ALLOW`。来源的匹配规则：

| 来源写法 | 放行条件 |
| --- | --- |
| `'self'` | 与 page-origin 同源（三元组） |
| `'none'` | 什么都不放行 |
| `https:` | scheme 为 https（任意主机） |
| `*.example.com` | host 等于 example.com 或以 `.example.com` 结尾 |
| `https://example.com` | scheme 与 host 都精确匹配 |
| `example.com` | host 精确匹配（不管 scheme） |

## 输入输出

每行一条指令，输出一行判定。""",
}

LAB3_EN = {
"escape-html": """## Background

Chapter 22 of the textbook (XSS): the first principle of defense is **output escaping**—encode untrusted data for its output context before it enters HTML, so the browser always treats it as data, never code. This lab implements the standard escaper for the HTML-text context and checks it with attack payloads.

## Problem

For each input line `ESC <raw text>`, print the escaped result (the raw text may contain spaces; it is everything after `ESC `). Replacement rules (exactly Python's `html.escape(s, quote=True)`):

| Character | Replaced by |
| --- | --- |
| `&` | `&amp;` |
| `<` | `&lt;` |
| `>` | `&gt;` |
| `"` | `&quot;` |
| `'` | `&#x27;` |

Note: `&` must be replaced first—otherwise the `&` introduced by an earlier replacement gets escaped again (the **double-escaping bug**).

## Input/Output

One `ESC <raw text>` per line, one escaped line out.""",
"sql-injection": """## Background

Chapter 17 of the textbook (SQL injection): concatenating user input into a SQL statement lets an attacker rewrite the query's meaning (`' OR 1=1 --`). The only fundamental defense is **parameterized queries**: a strict separation of SQL code from data.

## Problem

Implement a static checker: for each input line `SQL <one cursor.execute call>`, print `SAFE` or `UNSAFE`.

Rules (check in order; the first match decides):

1. the **first argument** of `execute` is a string literal enclosed by a pair of quotes (no same-kind quote inside) → `SAFE` (the `?` placeholders are fed by the tuple in the second argument—code and data are separated);
2. the first argument contains **any form of concatenation**: `+` concatenation, an f-string (starting with `f"` / `f'`), `.format(`, or `%` formatting → `UNSAFE`;
3. anything else (not a literal and no concatenation detected, e.g. a variable) → `UNSAFE`.

This exercise only tests "can you spot concatenation at a glance"; no full SQL parsing. For chained calls like `db.cursor().execute(...)`, take the first argument after `execute(` the same way.

## Input/Output

One `SQL <code>` per line, one `SAFE` / `UNSAFE` out.""",
"sop-csp": """## Background

Chapter 19 (same-origin policy) and Chapter 22 (CSP) of the textbook: the browser defines an origin as the triple (scheme, host, port); the Content-Security-Policy lets a page declare for itself "where scripts may load from", as a second line of defense against XSS. This lab implements both verdict tools.

## Problem

For each input line print one line:

- `SOP <url-a> <url-b>` → compare the origins of two URLs: if the triple (scheme, lowercased host, port—defaulting to 80 for http and 443 for https when absent) matches entirely, print `SAME`, otherwise `DIFFERENT` (path, query, and fragment do not matter);
- `CSP <page-origin> <policy> <url>` → decide whether `policy` allows `url`; print `ALLOW` / `BLOCK`. The policy is a comma-separated list of sources; if any source allows, it is `ALLOW`. Matching rules:

| Source form | Allowed when |
| --- | --- |
| `'self'` | same origin as page-origin (the triple) |
| `'none'` | never |
| `https:` | the scheme is https (any host) |
| `*.example.com` | the host equals example.com or ends with `.example.com` |
| `https://example.com` | scheme and host both match exactly |
| `example.com` | host matches exactly (any scheme) |

## Input/Output

One command per line, one verdict out.""",
}

LAB_HINTS = {
"modes": [
    "先把 Feistel 的 E/D 写对（E 和 D 是逆序轮），CBC/CTR 都是十几行的事；PKCS#7 记住「总长必须是 8 的倍数，空串也要补一整块 0x08」。",
    "FLIP-CBC 翻的是密文第 block 组；按 CBC 公式，`C_i` 变 → `P_i` 整块乱、`P_{i+1}` 同位字节翻转。最后一组没有 P_{i+1}，大概率 PADDING ERROR——这正是练习要你观察的。",
    "严格去填充的判据四条：空、长度非 8 倍数、末字节 n 越界（<1 或 >8）、末 n 字节不全是 n。四条都要查，缺一条就是教学版的「非严格 oracle」。",
],
"padding-oracle": [
    "ORACLE 就是「解密 + 严格 UNPAD + 返回布尔」；ATTACK 时把 iv（或前一块）当 `C_{n-1}`，对最后一组穷举。",
    "第 i 轮：先把前一块的「后 i-1 个字节」按已知 I 值对齐成 `i`，再穷举第 `8-i` 字节的 g，找到一个 oracle 说 VALID 的；P 对应位 = I ^ 前一块对应位。",
    "i = 1 的坑：真填充是 0x02 0x02 之类时，改出末字节 0x01 也会 VALID——对每个候选再扰动它前一个字节查一次 oracle，扰动后仍 VALID 的才是真候选。",
],
"hmac-merkle": [
    "HMAC 手搓版：key 超过 64 字节先 SHA-256 一次；不足补零到 64；ipad=0x36、opad=0x5c 逐字节异或。",
    "Merkle 每层向上合并时，奇数个节点先复制末节点再配对——这一步错了整棵树的根和路径全错。",
    "MERKLE-VERIFY 沿路径重算时，`k % 2` 决定本节点是左还是右：偶数下标节点拼在左边（hash ‖ 兄弟），奇数反之。",
],
"escape-html": [
    "五个替换一次扫过去；注意 `&` 必须最先做。",
    "单引号的转义是 `&#x27;`（带 x 的十六进制实体），不是 `&apos;`——与 Python html.escape 的输出一致。",
    "按字符映射表逐字符输出即可：`{'&': '&amp;', '<': '&lt;', '>': '&gt;', '\"': '&quot;', \"'\": '&#x27;'}`。",
],
"sql-injection": [
    "先找到 `execute(`，切出它的第一个参数（顶层逗号之前的部分；括号和引号里的逗号不算顶层）。",
    "判断「纯字面量」：一对引号包住、引号内没有再出现同类引号。是 → SAFE。",
    "f-string 看 `f\"` / `f'` 开头；第一个参数里出现 `.format(`、`%` 或 `+` → UNSAFE（纯字面量已在规则 1 先判 SAFE，所以这里见到这些就是拼接）。",
],
"sop-csp": [
    "SOP：用 urllib.parse 拿 scheme/hostname/port；hostname 统一转小写；端口缺省 http=80、https=443。",
    "CSP 的 `'self'` 是「和页面同源」，不是「和 URL 同源」——页面源才是参照物。",
    "`*.example.com` 放行 `example.com` 本身和任何子域；`https://example.com` 要 scheme+host 都配；裸 `example.com` 只看 host。",
],
}

KNOWLEDGE = {
    "modes": ("第 6 章：对称加密", "/courses/cs161/learn/sec-symmetric"),
    "padding-oracle": ("第 8 章：消息认证码", "/courses/cs161/learn/sec-macs"),
    "hmac-merkle": ("第 7 章：密码学哈希", "/courses/cs161/learn/sec-hashes"),
    "escape-html": ("第 22 章：跨站脚本攻击（XSS）", "/courses/cs161/learn/sec-xss"),
    "sql-injection": ("第 17 章：SQL 注入", "/courses/cs161/learn/sec-sqli"),
    "sop-csp": ("第 19 章：同源策略", "/courses/cs161/learn/sec-sop"),
}

PY_PROBLEMS = [
    # (pid, lab, zh title, en title, difficulty, zh statement, en statement, ref file)
    ("modes", "lab2-crypto", "练习 1：CBC/CTR 模式与字节翻转分析", "Exercise 1: CBC/CTR Modes and Bit-Flip Analysis", "medium"),
    ("padding-oracle", "lab2-crypto", "练习 2：PKCS#7 与 Padding Oracle 攻击模拟", "Exercise 2: PKCS#7 and a Simulated Padding-Oracle Attack", "hard"),
    ("hmac-merkle", "lab2-crypto", "练习 3：HMAC 与 Merkle 树完整性校验", "Exercise 3: HMAC and Merkle-Tree Integrity", "medium"),
    ("escape-html", "lab3-web", "练习 1：HTML 转义", "Exercise 1: HTML Escaping", "easy"),
    ("sql-injection", "lab3-web", "练习 2：SQL 注入判定与参数化查询校验", "Exercise 2: SQL-Injection Detection and Parameterized Queries", "medium"),
    ("sop-csp", "lab3-web", "练习 3：同源策略与 CSP 判定器", "Exercise 3: Same-Origin Policy and CSP Verdicts", "medium"),
]

REF_FILE = {
    "modes": "modes.py", "padding-oracle": "padding_oracle.py", "hmac-merkle": "hmac_merkle.py",
    "escape-html": "web_security.py", "sql-injection": "web_security.py", "sop-csp": "web_security.py",
}

OPS_FOR_SKELETON = {
    "modes": "E-CTR / D-CTR / E-CBC / D-CBC / FLIP-CTR / FLIP-CBC",
    "padding-oracle": "PAD / UNPAD / ENCRYPT / ORACLE / ATTACK",
    "hmac-merkle": "HMAC / HMAC-HAND / VERIFY / MERKLE-ROOT / MERKLE-PROOF / MERKLE-VERIFY",
    "escape-html": "ESC", "sql-injection": "SQL", "sop-csp": "SOP / CSP",
}


def run_python_ref(fname, stdin):
    r = subprocess.run(["python3", os.path.join(REFS, fname)], input=stdin, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise SystemExit("参考解 %s 运行失败：%s" % (fname, r.stderr[:500]))
    return r.stdout


def ctest_expected(student_file):
    bin_path = os.path.join(REFS, "test_" + student_file)
    subprocess.run(["gcc", "-O2", "-std=c17", "-o", bin_path,
                    os.path.join(REFS, "test_%s.c" % student_file),
                    os.path.join(REFS, student_file + ".c")], check=True)
    r = subprocess.run([bin_path], capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        raise SystemExit("ctest 参考解运行失败（%s）：%s" % (student_file, r.stderr[:500]))
    return r.stdout


def write_assignment(assign_id, title, intro, problems, item, repo_dir, license_note):
    d = os.path.join(OUT, assign_id)
    os.makedirs(os.path.join(d, "files"), exist_ok=True)
    a = {
        "format": "hiana-assignment@1",
        "course": "cs161",
        "id": assign_id,
        "title": title,
        "semester": "fa26",
        "source": "https://fa26.cs161.org/",
        "license": license_note,
        "language": "zh",
        "item": item,
        "repoDir": repo_dir,
        "intro": intro,
        "problems": problems,
    }
    with open(os.path.join(d, "assignment.json"), "w", encoding="utf8") as f:
        json.dump(a, f, ensure_ascii=False, indent=1)


def main():
    if not os.path.isdir(REFS):
        raise SystemExit("参考解目录缺失：%s（参考解不进公开仓库）" % REFS)
    common_license = ("题目与判题规则改编自 UC Berkeley CS161 官方教材（textbook.cs161.org，"
                      "David Wagner 等，CC BY-SA 4.0）与官方课程实验风格（fa26 学期）；"
                      "玩具密码、判定器与测试数据由海纳协会设计与实跑验证，仅供协会内部学习交流")

    # ---- Lab1（ctest）
    lab1_problems = []
    for pid, zh_title, en_title in LAB1:
        expected = ctest_expected(pid)
        test_src = open(os.path.join(REFS, "test_%s.c" % pid), encoding="utf8").read()
        d = os.path.join(OUT, "lab1-memory", "files")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, pid + ".c"), "w", encoding="utf8") as f:
            f.write(C_SKELETONS[pid])
        with open(os.path.join(d, "test_%s.c" % pid), "w", encoding="utf8") as f:
            f.write(test_src)
        lab1_problems.append({
            "format": "hiana-problem@1",
            "id": pid, "title": zh_title, "titleEn": en_title,
            "kind": "function", "languages": ["c"], "difficulty": "medium",
            "source": "https://textbook.cs161.org/memory-safety/",
            "license": common_license,
            "statement": LAB1_ZH[pid], "statementEn": LAB1_EN[pid],
            "editable": [pid + ".c"], "focus": {"file": pid + ".c"},
            "tests": {"kind": "ctest", "testFiles": ["test_%s.c" % pid],
                      "cflags": ["-O2", "-std=c17"],
                      "cases": [{"input": "", "output": expected}], "compare": "exact"},
            "timeMs": 2000, "memoryMb": 256,
            "knowledge": [{"label": LAB1_KNOWLEDGE[pid][0], "href": LAB1_KNOWLEDGE[pid][1]}],
            "hints": LAB1_HINTS[pid],
            "explain": "判据全部来自函数契约（strlcpy/strlcat 语义、溢出判定的数学等价式）；测试文件里缓冲区后面的 'X' 是「不越界写」的 canary 探针。",
            "tags": ["内存安全"],
        })
    write_assignment("lab1-memory", "实验 1：内存安全编程（C 语言）",
                      "三个 C 语言练习：安全复制（strlcpy 语义）、安全拼接（strlcat 语义）、防整数溢出的加法与乘法。"
                      "每题一个文件，只改自己那一个；你的代码和只读的官方风格测试一起编译运行，断言全过即通过。"
                      "教材第 2、3 章是背景阅读。",
                      lab1_problems, "lab1-memory", "lab/lab1", common_license)

    # ---- Lab2 / Lab3（io，Python）
    labs = {}
    for pid, lab, zh_title, en_title, difficulty in PY_PROBLEMS:
        cases_src = LAB2_CASES.get(pid) or LAB3_CASES.get(pid)
        if cases_src is None:
            raise SystemExit("缺用例：%s" % pid)
        cases = [{"input": s, "output": run_python_ref(REF_FILE[pid], s)} for s in cases_src]
        zh = (LAB2_ZH if pid in LAB2_ZH else LAB3_ZH)[pid]
        en = (LAB2_EN if pid in LAB2_EN else LAB3_EN)[pid]
        d = os.path.join(OUT, lab, "files")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "main.py"), "w", encoding="utf8") as f:
            f.write(PY_SKELETON.replace("{OPS}", OPS_FOR_SKELETON[pid]))
        p = {
            "format": "hiana-problem@1",
            "id": pid, "title": zh_title, "titleEn": en_title,
            "kind": "io", "languages": ["python"], "difficulty": difficulty,
            "source": "https://textbook.cs161.org/",
            "license": common_license,
            "statement": zh, "statementEn": en,
            "editable": ["main.py"], "focus": {"file": "main.py"},
            "tests": {"kind": "io", "cases": cases, "compare": "exact"},
            "timeMs": 2000, "memoryMb": 256,
            "knowledge": [{"label": KNOWLEDGE[pid][0], "href": KNOWLEDGE[pid][1]}],
            "hints": LAB_HINTS[pid],
            "explain": "判题输入覆盖该题面的全部边界：往返加解密、空明文、填充边界、字节翻转传播、oracle 与攻击（含 i=1 多解扰动）、HMAC 手搓与库一致、Merkle 奇数叶复制与审计路径正反例、转义顺序、注入判定与 CSP 六种来源。",
            "tags": ["密码学"] if lab == "lab2-crypto" else ["Web 安全"],
        }
        labs.setdefault(lab, []).append(p)

    write_assignment("lab2-crypto", "实验 2：现代密码学编程（Python）",
                     "三个纯 Python 标准库（hashlib/hmac）练习：Feistel 玩具分组密码上的 CBC/CTR 加解密与字节翻转分析、"
                     "PKCS#7 填充与 Padding Oracle 攻击模拟、HMAC 与 Merkle 树完整性校验。教材第 6—8 章是背景阅读。",
                     labs["lab2-crypto"], "lab2-crypto", "lab/lab2", common_license)
    write_assignment("lab3-web", "实验 3：Web 与协议安全编程（Python）",
                     "三个纯 Python 标准库练习：HTML 转义（XSS 的根本防御）、SQL 注入判定与参数化查询校验、"
                     "同源策略与 CSP 判定器。教材第 17—19、22 章是背景阅读。",
                     labs["lab3-web"], "lab3-web", "lab/lab3", common_license)

    n_problems = len(lab1_problems) + sum(len(v) for v in labs.values())
    print("cs161 3 份作业包生成完成（%d 题：lab1 3 题 ctest；lab2 3 题 + lab3 3 题 io）" % n_problems)


if __name__ == "__main__":
    main()

## 题目背景

commit 之间靠父指针连成一张有向无环图：分支是一条链，merge 让图分叉再汇合。回答「谁是谁的祖先」「两条分支在哪里汇合」这类问题，是 rebase、bisect、cherry-pick 背后共同的图算法。本实验（改编自南京大学《生成式软件工程》2026 秋 Lab1 的版本管理部分）给你一张提交图，请你回答若干查询。

## 实验要求

从标准输入读取：

- 第一行一个整数 N（提交数）；
- 接下来 N 行，每行形如 `<oid> <父1> <父2> ...`：提交号是 40 位十六进制（不校验内容，当作标识符即可），后面跟着 0 到 2 个父提交号（普通提交 1 个、merge 提交 2 个、根提交 0 个），空格分隔；
- 再接下来若干查询行，直到文件结束，每行是以下三种之一：
  - `reachable A B`：B 是否从 A 沿父指针可达（A 可达它自己，答 yes）；
  - `merge-base A B`：A、B 的最近公共祖先——同时从 A、B 可达、且没有任何它的子节点同时从 A、B 可达的提交；有多个时输出其中**输入顺序最靠前**的那个；不存在输出 `none`；
  - `count A`：从 A 可达的提交数（含 A 自己）。

输出：每个查询一行——reachable 答 `yes`/`no`，merge-base 答 oid 或 `none`，count 答整数。

## 输入格式

如上。N ≤ 500，查询数 ≤ 500；保证提交号互不相同、父指针都指向已声明的提交、图中无环。

## 输出格式

每查询一行，按输入顺序。

## 样例

输入：

```text
5
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
cccccccccccccccccccccccccccccccccccccccc aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
dddddddddddddddddddddddddddddddddddddddd bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb cccccccccccccccccccccccccccccccccccccccc
eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee dddddddddddddddddddddddddddddddddddddddd
reachable eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
reachable aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
merge-base dddddddddddddddddddddddddddddddddddddddd cccccccccccccccccccccccccccccccccccccccc
count eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee
```

输出：

```text
yes
no
cccccccccccccccccccccccccccccccccccccccc
5
```

## 说明与提示

- reachable 用一次从 A 出发的 DFS/BFS 沿父指针访问；count 同理数集合大小；
- merge-base 的朴素做法：分别求从 A、从 B 可达的两个集合，交集里挑「没有任何子节点也在交集中」的节点；数据规模 500 以内，朴素解足够；
- 图中的边是「孩子 → 父」方向，别把方向搞反。

## 数据范围与约束

- N ≤ 500、查询 ≤ 500；时间限制 2000 毫秒，内存限制 256 MB。

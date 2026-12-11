## 题目背景

Key-Value 数据库（KVDB）是现代系统里最常见的持久化组件之一。数据库提供 ACID 保证，其中**崩溃一致性**（crash consistency）是持久化存储系统设计的核心挑战：系统可能在任意时刻断电、panic 或被 `kill -9`，重启后必须能恢复到一致状态——不损坏、不丢失已提交的操作、不出现「写了一半」的不可恢复状态。本实验（改编自南京大学《操作系统》课程 2026 春季 MiniLab M9）实现带崩溃一致性的嵌入式 KV 数据库 `libkvdb`。

## 实验要求

在起始文件 `kvdb.c` 中实现 `kvdb.h` 声明的四个函数（接口与官方完全一致）：

```c
int kvdb_open(struct kvdb_t *db, const char *path);
int kvdb_put(struct kvdb_t *db, const char *key, const char *value);
int kvdb_get(struct kvdb_t *db, const char *key, char *buf, size_t length);
int kvdb_close(struct kvdb_t *db);
```

- 数据库文件是当前目录下的一个 regular file（名字由驱动指定，为 `judge-db.kv`）；文件格式与 `struct kvdb_t` 内部状态**自由设计**（`kvdb.h` 已把状态藏在 `impl` 指针后面，`kvdb_open` 里分配即可）。
- **进程安全、线程安全**：允许多个进程中的多个线程同时打开同一个数据库并发访问；一个进程（线程）写入的 key 能被另外的进程（线程）读到。
- **崩溃一致性**：`write` 系统调用不保证原子性（数据可能只落盘一部分）。在文件**任意字节位置被截断**之后，`kvdb_open` 必须仍然成功，且每个键读到的值要么是「曾经写入的某个完整值」、要么是「不存在」，绝不能是损坏的垃圾值。
- `kvdb_put` 返回 0 表示提交成功——已提交的操作不能丢（`fsync`/`fdatasync` 是你的朋友）。
- `kvdb_get` 把值拷进 `buf`（最多 length−1 字节、以 `\0` 结尾），返回实际拷贝字节数；键不存在返回 −1。

判题驱动（只读 `test_kvdb_hiana.c`）从标准输入读一个词选阶段：`basic`（单线程最近写可见性、覆盖、重开）、`crash`（6 个键写入后依次截断到 6 个固定位置，每次截断后重开并逐键校验）、`threads`（2 线程各写 60 个键，汇合后全量校验）、`multiproc`（子进程写入、父进程读取）。性质检查在驱动内完成，打印 `xxx ok` / `xxx FAIL`；任何满足规约的实现输出完全一致。

## 输入格式

一行一个词：`basic`、`crash`、`threads` 或 `multiproc`。

## 输出格式

若干行 `检查名 ok`（或 `FAIL`），最后一行 `driver-exit ok`（或 `FAIL`）。单线程语义部分打印的值是唯一确定的（最近写可见性）；并发与崩溃部分是驱动按规约做的性质检查。

## 样例

输入 `basic` 时参考解的输出形如：

```text
open ok
put ok
get ok
...
driver-exit ok
```

## 说明与提示

- 「追加日志 + 每条记录带校验和」是最容易写对的格式：`kvdb_open` 时顺序重放日志，校验和不匹配的尾部记录（正是崩溃撕裂的部分）直接丢弃；每条 `put` 先追加、`fdatasync`、再返回。
- 多进程并发写同一个文件需要 `flock`（或 `fcntl` 记录锁）；多线程还需要进程内的互斥。官方口径「get 返回在全局顺序中最近一次 put 的值」在单线程用例里是确定的，并发用例由驱动的性质检查兜底。
- 把 `kvdb_open` 写成「先重放日志建内存索引、之后 get 走内存」是最常见的架构；注意截断后的重放要在校验失败处**停下来**，而不是崩溃。

## 数据范围与约束

- 键、值均为不超过 100 字节的字符串；每阶段总写入量不超过 200 KB。
- 时间限制 4000 毫秒（编译带 `-pthread`），内存限制 256 MB。

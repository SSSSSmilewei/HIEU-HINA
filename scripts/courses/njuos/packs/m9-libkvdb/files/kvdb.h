#ifndef KVDB_H
#define KVDB_H

#include <stddef.h>

/* 与官方实验 https://jyywiki.cn/OS/2026/labs/M9.md 完全一致的接口。
 * 数据库文件是 cwd 下的一个 regular file；文件格式与内部状态自定，但必须满足：
 *   - 进程安全、线程安全（多进程多线程可同时打开同一数据库并发访问）；
 *   - 崩溃一致性：write 可能只落盘一部分，任意字节截断后数据库仍能打开，
 *     每个键读到的是「曾经写入的某个完整值」或「不存在」，绝不损坏。
 * 内部状态藏在 impl 指针后面：kvdb_open 里分配，kvdb_close 里释放。 */
struct kvdb_t {
  void *impl;
};

int kvdb_open(struct kvdb_t *db, const char *path);
int kvdb_put(struct kvdb_t *db, const char *key, const char *value);
int kvdb_get(struct kvdb_t *db, const char *key, char *buf, size_t length);
int kvdb_close(struct kvdb_t *db);

#endif

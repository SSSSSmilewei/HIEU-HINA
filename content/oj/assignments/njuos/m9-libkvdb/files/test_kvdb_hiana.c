/* 判题驱动（只读，不得修改）：libkvdb 的正确性、线程安全、进程安全与崩溃一致性。
 *
 * 从标准输入读一个词选阶段：basic / crash / threads / multiproc。
 * 单线程语义部分（最近写可见性）打印确定的值；并发/崩溃部分按规约做性质检查，
 * 打印 ok / FAIL——任何满足规约的实现输出完全一致。
 */
#define _GNU_SOURCE
#include <pthread.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>
#include <sys/types.h>
#include <fcntl.h>
#include "kvdb.h"

#define DB "judge-db.kv"
#define VLEN 4096

static struct kvdb_t db;
static int any_fail;

static void chk(int cond, const char *what) {
  if (!cond) any_fail = 1;
  printf("%s %s\n", what, cond ? "ok" : "FAIL");
}

static void put_i(const char *k, int v) {
  char val[32];
  snprintf(val, sizeof(val), "%d", v);
  chk(kvdb_put(&db, k, val) == 0, "put");
}

static void expect_get(const char *k, const char *want) {
  char buf[VLEN];
  int n = kvdb_get(&db, k, buf, sizeof(buf));
  if (n < 0) { chk(0, "get"); return; }
  buf[n] = 0;
  chk(strcmp(buf, want) == 0, "get");
}

static void expect_absent(const char *k) {
  char buf[VLEN];
  chk(kvdb_get(&db, k, buf, sizeof(buf)) == -1, "absent");
}

static int phase_basic(void) {
  remove(DB);
  chk(kvdb_open(&db, DB) == 0, "open");
  put_i("storm", 1);
  expect_get("storm", "1");
  put_i("storm", 2); /* 覆盖写 */
  expect_get("storm", "2");
  put_i("csdiy", 42);
  expect_absent("jyy");
  chk(kvdb_close(&db) == 0, "close");
  /* 重开仍在 */
  chk(kvdb_open(&db, DB) == 0, "reopen");
  expect_get("storm", "2");
  expect_get("csdiy", "42");
  chk(kvdb_close(&db) == 0, "close2");
  return !any_fail;
}

static int phase_crash(void) {
  remove(DB);
  chk(kvdb_open(&db, DB) == 0, "open");
  put_i("k1", 1); put_i("k2", 2); put_i("k3", 3);
  put_i("k4", 4); put_i("k5", 5); put_i("k6", 6);
  chk(kvdb_close(&db) == 0, "close");

  /* 取文件长度，依次截断到几个固定位置，模拟写入只落盘了一部分 */
  long len = 0;
  {
    int fd = open(DB, O_RDONLY);
    if (fd < 0) { chk(0, "stat"); return 0; }
    len = lseek(fd, 0, SEEK_END);
    close(fd);
  }
  long cuts[6];
  int ncuts = 0;
  cuts[ncuts++] = 1;
  cuts[ncuts++] = 7;
  cuts[ncuts++] = 13;
  cuts[ncuts++] = len / 3;
  cuts[ncuts++] = len / 2;
  cuts[ncuts++] = len > 0 ? len - 1 : 0;
  for (int c = 0; c < ncuts; c++) {
    if (truncate(DB, cuts[c]) != 0) { chk(0, "truncate"); return 0; }
    if (kvdb_open(&db, DB) != 0) { chk(0, "crash-open"); return 0; }
    int all_ok = 1;
    for (int k = 1; k <= 6; k++) {
      char key[8], buf[VLEN];
      snprintf(key, sizeof(key), "k%d", k);
      int n = kvdb_get(&db, key, buf, sizeof(buf));
      if (n == -1) continue;          /* 从未读到：合法 */
      if (n < 0) { all_ok = 0; break; } /* 出错：非法 */
      buf[n] = 0;
      char want[32];
      snprintf(want, sizeof(want), "%d", k);
      if (strcmp(buf, want) != 0) { all_ok = 0; break; } /* 读到了垃圾值：非法 */
    }
    kvdb_close(&db);
    chk(all_ok, "crash-reads");
  }
  return !any_fail;
}

#define NTH 2
#define KEYS_PER_TH 60

static void *putter(void *arg) {
  long t = (long)arg;
  struct kvdb_t db2;
  if (kvdb_open(&db2, DB) != 0) return (void *)1;
  for (int i = 0; i < KEYS_PER_TH; i++) {
    char key[32], val[32];
    snprintf(key, sizeof(key), "t%ld-%d", t, i);
    snprintf(val, sizeof(val), "%ld", t * 1000 + i);
    if (kvdb_put(&db2, key, val) != 0) { kvdb_close(&db2); return (void *)1; }
  }
  kvdb_close(&db2);
  return NULL;
}

static int phase_threads(void) {
  remove(DB);
  chk(kvdb_open(&db, DB) == 0, "open");
  chk(kvdb_close(&db) == 0, "close");
  pthread_t th[NTH];
  int bad = 0;
  for (long t = 0; t < NTH; t++)
    if (pthread_create(&th[t], NULL, putter, (void *)t) != 0) bad = 1;
  for (int t = 0; t < NTH; t++) {
    void *r;
    pthread_join(th[t], &r);
    if (r != NULL) bad = 1;
  }
  chk(!bad, "thread-puts");
  if (kvdb_open(&db, DB) != 0) { chk(0, "reopen"); return 0; }
  int all = 1;
  for (long t = 0; t < NTH; t++)
    for (int i = 0; i < KEYS_PER_TH; i++) {
      char key[32], buf[VLEN];
      snprintf(key, sizeof(key), "t%ld-%d", t, i);
      int n = kvdb_get(&db, key, buf, sizeof(buf));
      char want[32];
      snprintf(want, sizeof(want), "%ld", t * 1000 + i);
      if (n < 0 || (size_t)n >= sizeof(buf)) { all = 0; break; }
      buf[n] = 0;
      if (strcmp(buf, want) != 0) { all = 0; break; }
    }
  chk(all, "thread-reads");
  kvdb_close(&db);
  return !any_fail;
}

static int phase_multiproc(void) {
  remove(DB);
  pid_t pid = fork();
  if (pid == 0) {
    struct kvdb_t db2;
    if (kvdb_open(&db2, DB) != 0) _exit(1);
    int bad = 0;
    if (kvdb_put(&db2, "mp1", "a") != 0) bad = 1;
    if (kvdb_put(&db2, "mp2", "b") != 0) bad = 1;
    if (kvdb_close(&db2) != 0) bad = 1;
    _exit(bad ? 1 : 0);
  }
  int st = 0;
  waitpid(pid, &st, 0);
  chk(WIFEXITED(st) && WEXITSTATUS(st) == 0, "child-puts");
  if (kvdb_open(&db, DB) != 0) { chk(0, "reopen"); return 0; }
  int all = 1;
  {
    char buf[VLEN];
    int n = kvdb_get(&db, "mp1", buf, sizeof(buf));
    if (n != 1 || buf[0] != 'a') all = 0;
    n = kvdb_get(&db, "mp2", buf, sizeof(buf));
    if (n != 1 || buf[0] != 'b') all = 0;
  }
  chk(all, "parent-reads");
  kvdb_close(&db);
  return !any_fail;
}

int main(void) {
  char phase[32];
  if (scanf("%31s", phase) != 1) return 1;
  int ok;
  if (!strcmp(phase, "basic")) ok = phase_basic();
  else if (!strcmp(phase, "crash")) ok = phase_crash();
  else if (!strcmp(phase, "threads")) ok = phase_threads();
  else if (!strcmp(phase, "multiproc")) ok = phase_multiproc();
  else return 1;
  printf("driver-exit %s\n", ok ? "ok" : "FAIL");
  return ok ? 0 : 1;
}

#include <stdlib.h>
#include "kvdb.h"

/* 骨架：全部返回失败。文件格式自由设计（追加日志 + 校验和 + fsync 是一条可行的路线）。
 * 内部状态从 db->impl 分配（参考 kvdb.h 的说明）。 */

int kvdb_open(struct kvdb_t *db, const char *path) {
  (void)db; (void)path;
  return -1;
}

int kvdb_put(struct kvdb_t *db, const char *key, const char *value) {
  (void)db; (void)key; (void)value;
  return -1;
}

int kvdb_get(struct kvdb_t *db, const char *key, char *buf, size_t length) {
  (void)db; (void)key; (void)buf; (void)length;
  return -1;
}

int kvdb_close(struct kvdb_t *db) {
  (void)db;
  return -1;
}

/* 判题驱动（只读，不得修改）：按站内规约输出确定性的检查信息。
 *
 * 1. 先让 labyrinth_entry 执行（学员打印的标准输出原样先行出现在最前面）；
 * 2. 打印一行 "==exit <rc>=="，rc 是 labyrinth_entry 的返回值；
 * 3. 若命令行带 --move，把 --map 指定文件在调用后的内容原样打印——
 *    用来检查移动成功后地图文件被正确重写（持久化）。
 * 期望输出由参考解在判题环境实跑生成，逐字节比对。
 */
#include <stdio.h>
#include <string.h>
#include "labyrinth.h"

int main(int argc, char *argv[]) {
  const char *map = NULL;
  int move = 0;
  for (int i = 1; i < argc; i++) {
    if (!strcmp(argv[i], "-m") || !strcmp(argv[i], "--map")) {
      if (i + 1 < argc) map = argv[++i];
    } else if (!strcmp(argv[i], "--move")) {
      move = 1;
    }
  }
  int rc = labyrinth_entry(argc, argv);
  printf("==exit %d==\n", rc);
  fflush(stdout);
  if (move) {
    FILE *f = map ? fopen(map, "r") : NULL;
    if (!f) {
      printf("==map-missing==\n");
      return 0;
    }
    int c;
    while ((c = fgetc(f)) != EOF) putchar(c);
    fclose(f);
  }
  return 0;
}

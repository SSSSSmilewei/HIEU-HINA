/*
 * HIANA lab-util 第 3 题：find（6.S081 Lab util 的 find 官方题改编）。
 *
 * 输入：两行——第一行是要搜索的根目录，第二行是要找的文件名（精确匹配整个文件名）。
 * 输出：所有名字匹配的文件的路径，每行一个，顺序不限（判题忽略行序）。
 *
 * 判题环境里已经放好了一棵目录树（files/a/…，见题目说明页），例如输入：
 *
 *   a
 *   c.txt
 *
 * 输出（顺序任意）：
 *
 *   a/b/c.txt
 *   a/b/e/c.txt
 *   a/d/c.txt
 *
 * 官方要求的实现方式：
 *   - 用 open / fstat（或 stat）判断目录还是文件；
 *   - 对目录用 read（即读目录项）或 opendir/readdir 遍历，注意 "." 和 ".." 要跳过；
 *   - 递归进子目录；路径要用 snprintf/strcat 拼完整路径再打印（不带开头的 ./）。
 */
#include <stdio.h>

int main(void) {
  /* TODO: 读根目录与文件名，递归找，逐行打印路径 */
  return 0;
}

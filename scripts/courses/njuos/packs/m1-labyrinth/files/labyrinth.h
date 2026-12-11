#ifndef LABYRINTH_H
#define LABYRINTH_H

/* 站内改编版接口。
 *
 * 官方实验（https://jyywiki.cn/OS/2026/labs/M1.md）要求你实现独立的命令行工具
 * labyrinth（自己写 main）。站内判题为了能逐条检查退出码与地图文件的持久化结果，
 * 由只读驱动 test_labyrinth_hiana.c 提供 main：驱动把命令行参数原样传给
 * labyrinth_entry，你的实现返回什么，进程退出码就是什么。
 *
 * argv 的含义与命令行完全一致，解析长短选项（-m/--map、-p/--player、--move、
 * --version/-V）是你自己的任务。
 */
int labyrinth_entry(int argc, char *argv[]);

#endif

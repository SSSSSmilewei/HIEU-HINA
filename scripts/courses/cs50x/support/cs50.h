/**
 * cs50.h —— 与哈佛 CS50 库（libcs50）兼容的头文件（海纳协会实现）。
 *
 * 官方 libcs50 以 GPL-3.0 发布，不便直接进入本仓库；本文件与配套的 cs50.c
 * 按官方文档的公开行为重新实现：get_* 会把提示打印到标准输出，输入不合法时
 * 用同样的提示重新提问。学员代码无需改动即可在站内判题环境编译运行。
 * 使用方式与官方一致：#include <cs50.h> 后调用 get_int、get_string 等。
 *
 * 行为对照（官方文档 cs50.readthedocs.io）：提示原样打印；一行读入；非数字
 * 或超范围时重新提示；EOF 时 get_string 返回 NULL、数值函数返回类型上限。
 */

#ifndef CS50_H
#define CS50_H

// 与官方 cs50.h 一并带入的常用标准头（官方文档：cs50.readthedocs.io/libcs50/）
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/**
 * 字符串类型：官方 cs50.h 把 string 定义为 char *。
 */
typedef char *string;

/**
 * 读取一行文本。prompt 是 printf 风格的提示，打印到标准输出。
 * 读不到（EOF）时返回 NULL。
 */
string get_string(const char *format, ...);

/**
 * 读取一个 int（范围 [-2^31, 2^31)）。输入不合法时用原提示重问；EOF 时返回 INT_MAX。
 */
int get_int(const char *format, ...);

/**
 * 读取一个 long。输入不合法时用原提示重问；EOF 时返回 LONG_MAX。
 */
long get_long(const char *format, ...);

/**
 * 读取一个 float。输入不合法时用原提示重问；EOF 时返回 HUGE_VALF 视为失败，返回 0。
 */
float get_float(const char *format, ...);

/**
 * 读取一个 double。输入不合法时用原提示重问；EOF 时返回 0。
 */
double get_double(const char *format, ...);

/**
 * 读取一个字符（输入必须恰好是一个字符）。不合法时用原提示重问；EOF 时返回 CHAR_MAX。
 */
char get_char(const char *format, ...);

#endif // CS50_H

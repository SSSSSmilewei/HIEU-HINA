/**
 * speller 判题用的字典测试（站内自制，替代官方 speller.c 的计时输出）：
 * 装载命令行参数指定的词典，报告词数，检查一组「在/不在词典」的词，再卸载。
 * 学员要实现的正是 load / hash / size / check / unload 这组函数。
 */
#include <ctype.h>
#include <stdio.h>

#include "dictionary.h"

int main(int argc, char *argv[])
{
    if (argc != 2)
    {
        printf("Usage: ./test DICTIONARY\n");
        return 1;
    }

    if (!load(argv[1]))
    {
        printf("load failed\n");
        return 1;
    }
    printf("size: %u\n", size());

    const char *in_dict[] = {"a", "zoo", "pneumonoultramicroscopicsilicovolcanoconiosis"};
    const char *not_in_dict[] = {"zzz", "hellozzz", "C"};
    for (int i = 0; i < 3; i++)
    {
        printf("check %s: %d\n", in_dict[i], check(in_dict[i]));
    }
    for (int i = 0; i < 3; i++)
    {
        printf("check %s: %d\n", not_in_dict[i], check(not_in_dict[i]));
    }
    // 大小写不敏感：CS50 与 cs50 应当都能查到
    printf("check CS50: %d\n", check("CS50"));
    printf("check cs50: %d\n", check("cs50"));

    if (!unload())
    {
        printf("unload failed\n");
        return 1;
    }
    printf("unloaded\n");
    return 0;
}

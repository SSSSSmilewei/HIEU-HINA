/**
 * math_shim.c —— CS50x 判题环境的数学函数垫片（海纳协会）。
 *
 * 判题的 ctest 通道按 `gcc <cflags> -o main <源文件>` 的固定顺序编译，
 * -lm 只能出现在 cflags 里（源文件之前），这种顺序下 Unix 链接器不会用
 * 它解析后面源文件里的符号，数学库因此链接不上。把学员会用到的几个数学
 * 函数直接随题一起编译即可：学员照常 #include <math.h> 并调用 round/fmin，
 * 由本文件提供定义。仅覆盖 CS50x 用得到的场景。
 */

#include <math.h>

double round(double x)
{
    if (x >= 0.0)
    {
        return (double) (long long) (x + 0.5);
    }
    return -(double) (long long) (-x + 0.5);
}

float roundf(float x)
{
    if (x >= 0.0f)
    {
        return (float) (long long) (x + 0.5f);
    }
    return -(float) (long long) (-x + 0.5f);
}

double fmin(double a, double b)
{
    return a < b ? a : b;
}

float fminf(float a, float b)
{
    return a < b ? a : b;
}

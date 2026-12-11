/**
 * cs50.c —— 与官方 libcs50 兼容的实现（海纳协会）。
 * 语义见 cs50.h 头部说明。判题时与学员的 .c 文件一起用 gcc 编译。
 */

#include "cs50.h"

#include <float.h>
#include <limits.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/**
 * 读入一行（不含换行符）。prompt 已由调用者打印。
 * 返回 malloc 出来的字符串（本程序生命周期内不释放，与官方一致），EOF 时返回 NULL。
 */
static string read_line(void)
{
    size_t capacity = 64;
    size_t size = 0;
    string buffer = malloc(capacity);
    if (buffer == NULL)
    {
        return NULL;
    }

    int c;
    while ((c = fgetc(stdin)) != '\n' && c != EOF)
    {
        if (size + 1 >= capacity)
        {
            capacity *= 2;
            string temp = realloc(buffer, capacity);
            if (temp == NULL)
            {
                free(buffer);
                return NULL;
            }
            buffer = temp;
        }
        buffer[size++] = (char) c;
    }

    if (size == 0 && c == EOF)
    {
        free(buffer);
        return NULL;
    }
    buffer[size] = '\0';
    return buffer;
}

/**
 * 公共流程：打印提示 → 读一行 → 返回文本（EOF 时 NULL）。
 */
static string prompt_and_read(const char *format, va_list *args)
{
    if (format != NULL)
    {
        va_list ap;
        va_copy(ap, *args);
        vprintf(format, ap);
        va_end(ap);
        fflush(stdout);
    }
    return read_line();
}

string get_string(const char *format, ...)
{
    va_list ap;
    va_start(ap, format);
    string line = prompt_and_read(format, &ap);
    va_end(ap);
    return line;
}

int get_int(const char *format, ...)
{
    va_list ap;
    va_start(ap, format);
    int result = INT_MAX;
    while (true)
    {
        string line = prompt_and_read(format, &ap);
        if (line == NULL)
        {
            break;
        }
        char *tail;
        long n = strtol(line, &tail, 10);
        if (tail != line && *tail == '\0' && n >= INT_MIN && n < INT_MAX)
        {
            result = (int) n;
            break;
        }
    }
    va_end(ap);
    return result;
}

long get_long(const char *format, ...)
{
    va_list ap;
    va_start(ap, format);
    long result = LONG_MAX;
    while (true)
    {
        string line = prompt_and_read(format, &ap);
        if (line == NULL)
        {
            break;
        }
        char *tail;
        long n = strtol(line, &tail, 10);
        if (tail != line && *tail == '\0' && n < LONG_MAX)
        {
            result = n;
            break;
        }
    }
    va_end(ap);
    return result;
}

float get_float(const char *format, ...)
{
    va_list ap;
    va_start(ap, format);
    float result = 0;
    while (true)
    {
        string line = prompt_and_read(format, &ap);
        if (line == NULL)
        {
            break;
        }
        char *tail;
        float f = strtof(line, &tail);
        if (tail != line && *tail == '\0')
        {
            result = f;
            break;
        }
    }
    va_end(ap);
    return result;
}

double get_double(const char *format, ...)
{
    va_list ap;
    va_start(ap, format);
    double result = 0;
    while (true)
    {
        string line = prompt_and_read(format, &ap);
        if (line == NULL)
        {
            break;
        }
        char *tail;
        double d = strtod(line, &tail);
        if (tail != line && *tail == '\0')
        {
            result = d;
            break;
        }
    }
    va_end(ap);
    return result;
}

char get_char(const char *format, ...)
{
    va_list ap;
    va_start(ap, format);
    char result = CHAR_MAX;
    while (true)
    {
        string line = prompt_and_read(format, &ap);
        if (line == NULL)
        {
            break;
        }
        if (line[0] != '\0' && line[1] == '\0')
        {
            result = line[0];
            break;
        }
    }
    va_end(ap);
    return result;
}

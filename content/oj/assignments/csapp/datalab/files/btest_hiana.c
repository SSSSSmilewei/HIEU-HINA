/*
 * HIANA Data Lab 判题驱动（btest_hiana.c）——只读文件，学员改 bits.c。
 *
 * 用法：./btest_hiana <谜题名> [extra]
 *   默认跑公开用例（固定魔法值 + 小批量确定性随机）；带 extra 参数跑隐藏的扩展随机用例。
 *
 * 行为：
 *   1. 合法性检查：读入 bits.c，定位目标函数体，按官方编码规则扫描——
 *      禁用控制结构（整数题）、禁用运算符、大常量（整数题 > 0xFF）、浮点常量、
 *      函数调用、类型转换等，并核对操作数上限（Max ops）。
 *      违规打印 ILLEGAL: 原因，退出码 1。
 *   2. 正确性：用固定与确定性的输入逐个调用谜题函数，每行打印
 *      name(0x…,0x…)=0x… 的结果；判题器把整份输出与标准行为比对。
 *   （期望输出由参考解在同一批输入上实跑得出；判题服务逐字节比较。）
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

/* ---- 谜题函数（学员在 bits.c 里实现） ---- */
int bitXor(int x, int y);
int tmin(void);
int isTmax(int x);
int allOddBits(int x);
int negate(int x);
int isAsciiDigit(int x);
int conditional(int x, int y, int z);
int isLessOrEqual(int x, int y);
int logicalNeg(int x);
int howManyBits(int x);
unsigned floatScale2(unsigned uf);
int floatFloat2Int(unsigned uf);

/* ---- 每道题的官方规则 ---- */
typedef struct {
  const char *name;
  const char *legal_ops; /* 允许的运算符字符序列，多字符运算符按包含判断 */
  int max_ops;
  int is_float; /* 浮点题：允许 if/while、&&、||、减法等 */
  int nargs;
} Rule;

static const Rule RULES[] = {
    {"bitXor", "~&", 14, 0, 2},
    {"tmin", "!~&^|+<<>>", 4, 0, 0},
    {"isTmax", "!~&^|+", 10, 0, 1},
    {"allOddBits", "!~&^|+<<>>", 12, 0, 1},
    {"negate", "!~&^|+<<>>", 5, 0, 1},
    {"isAsciiDigit", "!~&^|+<<>>", 15, 0, 1},
    {"conditional", "!~&^|+<<>>", 16, 0, 3},
    {"isLessOrEqual", "!~&^|+<<>>", 24, 0, 2},
    {"logicalNeg", "~&^|+<<>>", 12, 0, 1},
    {"howManyBits", "!~&^|+<<>>", 90, 0, 1},
    {"floatScale2", "!~&^|+<<>>-*%/!=<>?():", 30, 1, 1},
    {"floatFloat2Int", "!~&^|+<<>>-*%/!=<>?():", 30, 1, 1},
};

/* ---------------------------------------------------------------- 合法性扫描 */

static char code[1 << 20];

static int read_bits_c(void) {
  FILE *f = fopen("bits.c", "rb");
  if (!f) return -1;
  size_t n = fread(code, 1, sizeof(code) - 1, f);
  code[n] = 0;
  fclose(f);
  return (int)n;
}

/* 去掉注释与字符串字面量，保持行数（用空格与换行替换） */
static void strip_comments(char *s) {
  int i = 0;
  while (s[i]) {
    if (s[i] == '/' && s[i + 1] == '/') {
      while (s[i] && s[i] != '\n') s[i++] = ' ';
    } else if (s[i] == '/' && s[i + 1] == '*') {
      s[i] = s[i + 1] = ' ';
      i += 2;
      while (s[i] && !(s[i] == '*' && s[i + 1] == '/')) {
        if (s[i] != '\n') s[i] = ' ';
        i++;
      }
      if (s[i]) {
        s[i] = s[i + 1] = ' ';
        i += 2;
      }
    } else if (s[i] == '"') {
      s[i] = ' ';
      i++;
      while (s[i] && s[i] != '"') {
        if (s[i] == '\\' && s[i + 1]) s[i++] = ' ';
        if (s[i] != '\n') s[i] = ' ';
        i++;
      }
      if (s[i]) s[i] = ' ';
    } else {
      i++;
    }
  }
}

/* 找 name 的函数体：返回体在 code 里的 [start, end) */
static int find_body(const char *name, int *start, int *end) {
  size_t len = strlen(name);
  for (int i = 0; code[i]; i++) {
    if (strncmp(code + i, name, len) == 0 && !((i && (isalnum((unsigned char)code[i - 1]) || code[i - 1] == '_')) ||
                                                (isalnum((unsigned char)code[i + len]) || code[i + len] == '_'))) {
      int j = (int)(i + len);
      while (code[j] == ' ') j++;
      if (code[j] != '(') continue;
      int depth = 0;
      while (code[j]) {
        if (code[j] == '(') depth++;
        if (code[j] == ')') {
          depth--;
          if (!depth) break;
        }
        j++;
      }
      while (code[j] && code[j] != '{') j++;
      if (!code[j]) return 0;
      int d = 0, k = j;
      while (code[k]) {
        if (code[k] == '{') d++;
        if (code[k] == '}') {
          d--;
          if (!d) break;
        }
        k++;
      }
      if (!code[k]) return 0;
      *start = j + 1;
      *end = k;
      return 1;
    }
  }
  return 0;
}

/* 两字符运算符表（优先识别，避免把 << 里的 < 单独计数） */
static const char *TWO_OPS[] = {"<<", ">>", "&&", "||", "==", "!=", "<=", ">=", "++", "--", "+=", "-=", "*=", "/=", "%=", "&=", "^=", "|=", "->", NULL};

static int op_allowed(const Rule *r, const char *op, int oplen) {
  if (r->is_float) return 1; /* 浮点题允许一切整数运算 */
  /* 整数题：多字符运算符一律不许（&&、||、==、!=、<=、>= 都不在官方允许表里）；
     但允许把 <<、>> 中的字符按单字符判断 */
  if (oplen == 2) {
    if ((op[0] == '<' || op[0] == '>') && op[1] == op[0]) return strstr(r->legal_ops, op) != NULL;
    return 0;
  }
  return strchr(r->legal_ops, op[0]) != NULL;
}

static int is_ident_char(char c) { return isalnum((unsigned char)c) || c == '_'; }

static const char *BANNED_KEYWORDS[] = {"double", "float", "long",  "short", "char",  "struct", "union", "enum",
                                        "typedef", "extern", "static", "const", "sizeof", "switch", "case",  "default",
                                        "goto",   "union",  NULL};

/* 整数题额外禁：if/else/while/do/for/return 之外的控制关键字 */
static const char *CTRL_KEYWORDS[] = {"if", "else", "while", "do", "for", "break", "continue", NULL};

/* 扫描函数体：返回 0 合法；非 0 时往 msg 写原因 */
static int check_body(const Rule *r, int start, int end, char *msg) {
  int ops = 0;
  int i = start;
  while (i < end) {
    char c = code[i];
    if (isspace((unsigned char)c)) {
      i++;
      continue;
    }
    if (isalpha((unsigned char)c) || c == '_') {
      char word[64];
      int w = 0;
      while (i < end && is_ident_char(code[i]) && w < 63) word[w++] = code[i++];
      word[w] = 0;
      if (strlen(word) >= 64) {
        sprintf(msg, "identifier too long");
        return 1;
      }
      if (code[i] == '(' && strcmp(word, r->name) != 0) {
        /* 除递归调用自身（官方也不允许，一并禁止）外，任何函数调用都不行 */
        sprintf(msg, "函数调用 `%s` 不允许（不许调用任何函数）", word);
        return 1;
      }
      for (int k = 0; BANNED_KEYWORDS[k]; k++)
        if (!strcmp(word, BANNED_KEYWORDS[k])) {
          sprintf(msg, "关键字 `%s` 不允许", word);
          return 1;
        }
      if (!r->is_float)
        for (int k = 0; CTRL_KEYWORDS[k]; k++)
          if (!strcmp(word, CTRL_KEYWORDS[k])) {
            sprintf(msg, "控制结构 `%s` 不允许（整数题不许用 if/for/while 等）", word);
            return 1;
          }
      continue;
    }
    if (isdigit((unsigned char)c)) {
      /* 数字常量 */
      char num[32];
      int w = 0;
      int is_float_const = 0;
      while (i < end && (is_ident_char(code[i]) || code[i] == '.') && w < 31) {
        num[w++] = code[i];
        if (code[i] == '.' || (w >= 2 && (code[i] == 'e' || code[i] == 'E'))) {
          /* 粗判浮点常量：数字里出现 . 或 e/E 后缀 */
          char prev = code[i - 1];
          if (code[i] == '.' || ((prev == 'e' || prev == 'E') && 0)) is_float_const = is_float_const || code[i] == '.';
        }
        i++;
      }
      num[w] = 0;
      /* 0x… 与 e/E 常量的浮点判定 */
      for (int k = 0; k < w; k++)
        if (num[k] == '.' || ((num[k] == 'e' || num[k] == 'E') && k > 0 && isdigit((unsigned char)num[k - 1]))) is_float_const = 1;
      /* 去掉 u/U/l/L 后缀 */
      while (w > 0 && (num[w - 1] == 'u' || num[w - 1] == 'U' || num[w - 1] == 'l' || num[w - 1] == 'L')) num[--w] = 0;
      unsigned long v = strtoul(num, NULL, 0);
      if (is_float_const) {
        sprintf(msg, "浮点常量 `%s` 不允许", num);
        return 1;
      }
      if (!r->is_float && v > 0xFFu) {
        sprintf(msg, "常量 %s 超过 0xFF（整数题只许 0–255 的常量）", num);
        return 1;
      }
      continue;
    }
    /* 运算符 */
    int matched = 0;
    for (int k = 0; TWO_OPS[k]; k++) {
      if (code[i] == TWO_OPS[k][0] && code[i + 1] == TWO_OPS[k][1]) {
        const char *op = TWO_OPS[k];
        if (!strcmp(op, "->")) {
          sprintf(msg, "指针运算符 `->` 不允许");
          return 1;
        }
        if (!strcmp(op, "++") || !strcmp(op, "--")) {
          if (!r->is_float) {
            sprintf(msg, "`%s` 不允许（请用 + 1 / - 1）", op);
            return 1;
          }
          ops++;
        } else if (!strcmp(op, "<<") || !strcmp(op, ">>")) {
          if (!op_allowed(r, op, 2)) {
            sprintf(msg, "运算符 `%s` 不在允许列表（%s）", op, r->legal_ops);
            return 1;
          }
          ops++;
        } else if (strchr("+-*/%&^|", op[0]) && op[1] == '=') {
          /* 复合赋值 += -= *= …：按其所含运算符计数并检查合法性 */
          char one[2] = {op[0], 0};
          if (!op_allowed(r, one, 1)) {
            sprintf(msg, "运算符 `%s` 不在允许列表（%s）", op, r->legal_ops);
            return 1;
          }
          ops++;
        } else {
          /* == != <= >= && ||：浮点题允许；整数题一律不许 */
          if (!r->is_float) {
            sprintf(msg, "运算符 `%s` 不在允许列表（%s）", op, r->legal_ops);
            return 1;
          }
          ops++;
        }
        i += 2;
        matched = 1;
        break;
      }
    }
    if (matched) continue;
    {
      if (c == '=') {
        i++; /* 赋值：允许，不计数（官方口径） */
        continue;
      }
      if (strchr("+-*/%&^|~!<>?", c)) {
        char op[2] = {c, 0};
        if (!op_allowed(r, op, 1)) {
          sprintf(msg, "运算符 `%c` 不在允许列表（%s）", c, r->legal_ops);
          return 1;
        }
        ops++;
      } else if (c == '.') {
        sprintf(msg, "`.`（成员访问/浮点）不允许");
        return 1;
      }
      i++;
    }
  }
  if (ops > r->max_ops) {
    sprintf(msg, "操作数 %d 超过上限 %d", ops, r->max_ops);
    return 1;
  }
  return 0;
}

/* ---------------------------------------------------------------- 用例 */

static const unsigned MAGIC[] = {
    0x00000000u, 0x00000001u, 0x00000002u, 0x00000003u, 0x00000004u, 0x00000007u, 0x00000008u, 0x0000000Fu,
    0x00000010u, 0x00000020u, 0x00000030u, 0x00000035u, 0x00000039u, 0x0000003Au, 0x00000040u, 0x00000055u,
    0x0000007Fu, 0x00000080u, 0x000000AAu, 0x000000FFu, 0x00000100u, 0x00000800u, 0x00007FFFu, 0x00008000u,
    0x00010000u, 0x00080000u, 0x00400000u, 0x007FFFFFu, 0x00800000u, 0x3F800000u, 0x40000000u, 0x55555555u,
    0x7F000000u, 0x7F7FFFFFu, 0x7F800000u, 0x7F800001u, 0x7FC00000u, 0x80000000u, 0x80000001u, 0xAAAAAAAAu,
    0xBF800000u, 0xFF000000u, 0xFF7FFFFFu, 0xFF800000u, 0xFF800001u, 0xFFFC0000u, 0xFFFFFFAAu, 0xFFFFFFFDu,
    0xFFFFFFFEu, 0xFFFFFFFFu};
#define NMAGIC (int)(sizeof(MAGIC) / sizeof(MAGIC[0]))

/* 成对用的小集合（覆盖各种组合边界） */
static const unsigned PAIR[] = {0x00000000u, 0x00000001u, 0xFFFFFFFFu, 0x00000002u, 0xFFFFFFFEu, 0x00000003u,
                                0x7FFFFFFFu, 0x80000000u, 0x55555555u, 0xAAAAAAAAu, 0x00000030u, 0x00000039u};
#define NPAIR (int)(sizeof(PAIR) / sizeof(PAIR[0]))

static unsigned lcg(unsigned *s) { return *s = *s * 1664525u + 1013904223u; }

int main(int argc, char **argv) {
  if (argc < 2) {
    fprintf(stderr, "用法: %s <谜题名> [extra]\n", argv[0]);
    return 2;
  }
  const Rule *r = NULL;
  for (int i = 0; i < (int)(sizeof(RULES) / sizeof(RULES[0])); i++)
    if (!strcmp(RULES[i].name, argv[1])) r = &RULES[i];
  if (!r) {
    fprintf(stderr, "没有这题: %s\n", argv[1]);
    return 2;
  }
  int extra = argc > 2 && !strcmp(argv[2], "extra");

  /* ---- 合法性 ---- */
  if (read_bits_c() < 0) {
    printf("ILLEGAL: 读不到 bits.c\n");
    return 1;
  }
  strip_comments(code);
  int start, end;
  if (!find_body(r->name, &start, &end)) {
    printf("ILLEGAL: 在 bits.c 里找不到函数 %s\n", r->name);
    return 1;
  }
  char msg[256];
  if (check_body(r, start, end, msg)) {
    printf("ILLEGAL: %s\n", msg);
    return 1;
  }

  /* ---- 正确性 ---- */
  unsigned seed = extra ? 0xC0FFEEu : 0x1234u;
  if (!strcmp(r->name, "tmin")) {
    printf("tmin()=0x%x\n", tmin());
  } else if (r->is_float || r->nargs == 1) {
    for (int i = 0; i < NMAGIC; i++) {
      unsigned x = MAGIC[i];
      unsigned out = !strcmp(r->name, "floatScale2") ? floatScale2(x) : (unsigned)floatFloat2Int(x);
      if (r->is_float)
        printf("%s(0x%x)=0x%x\n", r->name, x, out);
      else {
        int sx = (int)x;
        int res = !strcmp(r->name, "isTmax") ? isTmax(sx)
                : !strcmp(r->name, "allOddBits") ? allOddBits(sx)
                : !strcmp(r->name, "negate") ? negate(sx)
                : !strcmp(r->name, "isAsciiDigit") ? isAsciiDigit(sx)
                : !strcmp(r->name, "logicalNeg") ? logicalNeg(sx)
                : howManyBits(sx);
        printf("%s(0x%x)=0x%x\n", r->name, x, (unsigned)res);
      }
    }
    int nrand = extra ? 1000 : 200;
    for (int i = 0; i < nrand; i++) {
      unsigned x = lcg(&seed);
      if (r->is_float)
        printf("%s(0x%x)=0x%x\n", r->name, x, !strcmp(r->name, "floatScale2") ? floatScale2(x) : (unsigned)floatFloat2Int(x));
      else {
        int sx = (int)x;
        int res = !strcmp(r->name, "isTmax") ? isTmax(sx)
                : !strcmp(r->name, "allOddBits") ? allOddBits(sx)
                : !strcmp(r->name, "negate") ? negate(sx)
                : !strcmp(r->name, "isAsciiDigit") ? isAsciiDigit(sx)
                : !strcmp(r->name, "logicalNeg") ? logicalNeg(sx)
                : howManyBits(sx);
        printf("%s(0x%x)=0x%x\n", r->name, x, (unsigned)res);
      }
    }
  } else {
    /* 两参（bitXor、isLessOrEqual）与三参（conditional） */
    if (!strcmp(r->name, "conditional")) {
      for (int i = 0; i < NPAIR; i++)
        for (int j = 0; j < NPAIR; j++) {
          int x = (int)PAIR[i], y = (int)PAIR[j], z = (int)PAIR[(i + j) % NPAIR];
          int res = conditional(x, y, z);
          printf("conditional(0x%x,0x%x,0x%x)=0x%x\n", (unsigned)x, (unsigned)y, (unsigned)z, (unsigned)res);
        }
      int nrand = extra ? 500 : 100;
      for (int i = 0; i < nrand; i++) {
        unsigned xu = lcg(&seed), yu = lcg(&seed), zu = lcg(&seed);
        int res = conditional((int)xu, (int)yu, (int)zu);
        printf("conditional(0x%x,0x%x,0x%x)=0x%x\n", xu, yu, zu, (unsigned)res);
      }
    } else {
      for (int i = 0; i < NPAIR; i++)
        for (int j = 0; j < NPAIR; j++) {
          int x = (int)PAIR[i], y = (int)PAIR[j];
          int res = !strcmp(r->name, "bitXor") ? bitXor(x, y) : isLessOrEqual(x, y);
          printf("%s(0x%x,0x%x)=0x%x\n", r->name, (unsigned)x, (unsigned)y, (unsigned)res);
        }
      int nrand = extra ? 500 : 100;
      for (int i = 0; i < nrand; i++) {
        unsigned xu = lcg(&seed), yu = lcg(&seed);
        int res = !strcmp(r->name, "bitXor") ? bitXor((int)xu, (int)yu) : isLessOrEqual((int)xu, (int)yu);
        printf("%s(0x%x,0x%x)=0x%x\n", r->name, xu, yu, (unsigned)res);
      }
    }
  }
  printf("OK %s\n", r->name);
  return 0;
}

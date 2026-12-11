/*
 * HIANA Data Lab：CMU 15-213 经典位运算谜题（站内判题版）
 *
 * bits.c - 在这个文件里实现 12 道官方谜题。每道题的注释里写明了函数语义、
 * 允许使用的运算符（Legal ops）和操作数上限（Max ops）。
 *
 * 整数谜题的编码规则（与官方 Data Lab 相同）：
 *   1. 只能使用 0 到 255（0xFF）之间的整数常量，不允许 0xffffffff 这样的大常量。
 *   2. 只能使用函数参数和局部变量，不允许全局变量。
 *   3. 每道题只允许使用它注释里列出的运算符。
 *   4. 一律禁止：if、do、while、for、switch 等控制结构；宏定义；调用任何函数；
 *      强制类型转换；int 与 unsigned 之外的任何数据类型（不能用数组、结构体、
 *      联合体）；任何浮点常量或运算。
 *
 * 浮点题（floatScale2、floatFloat2Int）的编码规则（与官方相同）：
 *   参数与返回值都是 unsigned，但按单精度浮点数的位级表示来解释。
 *   允许使用任何整数 / 无符号运算（含 || 和 &&），也允许 if 和 while，
 *   但仍然禁止：浮点类型与常量、调用函数、强制类型转换、定义新函数。
 *
 * 判题说明（站内改编，与官方 btest + dlc 对应）：
 *   - 正确性：判题器用一批固定输入（边界值、魔法值与确定性随机值）调用你的函数，
 *     和标准行为比对。公开用例你能看到，提交时还有隐藏的扩展用例。
 *   - 合法性：判题器会扫描你这道题的函数体，出现禁用的运算符、控制结构、
 *     大于 0xFF 的整数常量或超出 Max ops 的操作数都会判 ILLEGAL。
 *   - 想本地自测：在编辑器里点「运行」即可，不需要装任何东西。
 */

/*
 * bitXor - x^y，只允许用 ~ 和 &
 *   Example: bitXor(4, 5) = 1
 *   Legal ops: ~ &
 *   Max ops: 14
 *   Rating: 1
 */
int bitXor(int x, int y) {
  return 2;
}

/*
 * tmin - 返回最小的补码整数
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 4
 *   Rating: 1
 */
int tmin(void) {
  return 2;
}

/*
 * isTmax - x 是补码最大值（0x7FFFFFFF）返回 1，否则 0
 *   Legal ops: ! ~ & ^ | +
 *   Max ops: 10
 *   Rating: 1
 */
int isTmax(int x) {
  return 2;
}

/*
 * allOddBits - 所有奇数位（第 1、3、…、31 位）都为 1 时返回 1
 *   位从 0（最低位）数到 31（最高位）
 *   Examples: allOddBits(0xFFFFFFFD) = 0, allOddBits(0xAAAAAAAA) = 1
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 12
 *   Rating: 2
 */
int allOddBits(int x) {
  return 2;
}

/*
 * negate - 返回 -x
 *   Example: negate(1) = -1
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 5
 *   Rating: 2
 */
int negate(int x) {
  return 2;
}

/*
 * isAsciiDigit - x 是字符 '0' 到 '9' 的 ASCII 码（0x30 <= x <= 0x39）返回 1
 *   Example: isAsciiDigit(0x35) = 1
 *            isAsciiDigit(0x3a) = 0
 *            isAsciiDigit(0x05) = 0
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 15
 *   Rating: 3
 */
int isAsciiDigit(int x) {
  return 2;
}

/*
 * conditional - 等价于 x ? y : z
 *   Example: conditional(2,4,5) = 4
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 16
 *   Rating: 3
 */
int conditional(int x, int y, int z) {
  return 2;
}

/*
 * isLessOrEqual - x <= y 返回 1，否则 0
 *   Example: isLessOrEqual(4,5) = 1
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 24
 *   Rating: 3
 */
int isLessOrEqual(int x, int y) {
  return 2;
}

/*
 * logicalNeg - 实现 ! 运算符，但不许用 !
 *   Examples: logicalNeg(3) = 0, logicalNeg(0) = 1
 *   Legal ops: ~ & ^ | + << >>
 *   Max ops: 12
 *   Rating: 4
 */
int logicalNeg(int x) {
  return 2;
}

/*
 * howManyBits - 用补码表示 x 至少需要多少位
 *   Examples: howManyBits(12) = 5
 *             howManyBits(298) = 10
 *             howManyBits(-5) = 4
 *             howManyBits(0)  = 1
 *             howManyBits(-1) = 1
 *             howManyBits(0x80000000) = 32
 *   Legal ops: ! ~ & ^ | + << >>
 *   Max ops: 90
 *   Rating: 4
 */
int howManyBits(int x) {
  return 0;
}

/*
 * floatScale2 - 返回 2*f 的位级表示（参数与返回值都是 unsigned，按浮点位模式解释）
 *   参数是 NaN 时原样返回
 *   Legal ops: 任何整数 / 无符号运算（含 || 和 &&），允许 if 和 while
 *   Max ops: 30
 *   Rating: 4
 */
unsigned floatScale2(unsigned uf) {
  return 2;
}

/*
 * floatFloat2Int - 返回 (int)f 的位级表示（浮点向零取整）
 *   超出 int 范围（含 NaN 和无穷）返回 0x80000000u
 *   Legal ops: 任何整数 / 无符号运算（含 || 和 &&），允许 if 和 while
 *   Max ops: 30
 *   Rating: 4
 */
int floatFloat2Int(unsigned uf) {
  return 2;
}

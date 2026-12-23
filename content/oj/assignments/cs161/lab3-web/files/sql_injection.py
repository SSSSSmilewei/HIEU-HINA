import sys


def main() -> None:
    for line in sys.stdin:
        parts = line.split()
        if not parts:
            continue
        op = parts[0]
        # TODO: 按题面实现参数化查询模拟与 SQL 注入检测，每行输出一行结果。
        print("TODO:" + op)


if __name__ == "__main__":
    main()

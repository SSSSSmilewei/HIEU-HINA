import sys


def main() -> None:
    for line in sys.stdin:
        parts = line.split()
        if not parts:
            continue
        op = parts[0]
        # TODO: 实现 PKCS#7 填充检查与 Padding Oracle 攻击模拟，每行输出一行结果。
        print("TODO:" + op)


if __name__ == "__main__":
    main()

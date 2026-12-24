import sys


def main() -> None:
    for line in sys.stdin:
        parts = line.split()
        if not parts:
            continue
        op = parts[0]
        # TODO: 实现块密码工作模式（ECB / CBC / CTR 等），每行输出一行结果。
        print("TODO:" + op)


if __name__ == "__main__":
    main()

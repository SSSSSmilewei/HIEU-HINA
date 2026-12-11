import sys

def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        # TODO: 递归下降解析并求值，输出值与线性三地址 IR。
        print("TODO")

if __name__ == "__main__":
    main()

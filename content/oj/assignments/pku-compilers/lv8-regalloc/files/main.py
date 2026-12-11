import sys

def main() -> None:
    data = sys.stdin.read().split()
    if not data:
        return
    k, n = int(data[0]), int(data[1])
    a = [(int(data[2 + i * 3]), int(data[3 + i * 3]), int(data[4 + i * 3])) for i in range(n)]
    # TODO: 线性扫描寄存器分配。
    for iv in a:
        print(f"{iv[0]} -> TODO")

if __name__ == "__main__":
    main()

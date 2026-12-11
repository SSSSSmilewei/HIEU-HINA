# 读入迷你三地址码程序，实现题目要求的分析，输出结果。
# 你只需要修改这个文件；判题用 stdin / stdout。
import sys

def main():
    data = sys.stdin.read().split("\n")
    n = int(data[0])
    stmts = [data[i + 1] for i in range(n)]
    # TODO: 解析语句、构建控制流、运行分析算法，输出结果
    print(n)  # 占位输出：把它换成真正的答案

if __name__ == "__main__":
    main()

package main

// 实验 1 · 单词计数（mr-wordcount）
//
// 把官方 Lab 1 里 MapReduce 的三段核心逻辑写对：
//   Map：把每个输入文件的内容拆成单词，每出现一次就产出一个中间键值对 (word, "1")；
//   Shuffle：把中间键值对按 ihash(word) % R 分到 R 个 reduce 任务；
//   Reduce：同一分区里按字典序，对每个单词输出 "word 出现总次数"。
//
// 输入：第一行两个整数 N R（1 ≤ N ≤ 8，1 ≤ R ≤ 6）；
//      接下来 N 行，第 i 行是第 i 个输入文件的内容（若干个用单个空格分隔的单词）。
// 输出：按分区号 0..R-1 依次输出；每个分区内单词按字典序，每行 "word count"。
//
// ihash 的定义（必须照抄这个，不能用别的哈希）：
//   h = 0；对单词的每个字节 b（从左到右）：h = (h*33 + b) mod 2^31；分区 = h mod R。
//
// TODO：补全 ihash 与主流程。

import (
	"bufio"
	"fmt"
	"os"
)

func ihash(s string) int {
	// TODO: 按题目定义实现
	return 0
}

func main() {
	sc := bufio.NewScanner(os.Stdin)
	sc.Buffer(make([]byte, 1<<20), 1<<20)
	sc.Scan()
	var n, r int
	fmt.Sscan(sc.Text(), &n, &r)
	files := make([]string, n)
	for i := 0; i < n; i++ {
		if sc.Scan() {
			files[i] = sc.Text()
		}
	}
	_ = r
	_ = files
	// TODO:
	//   1) 统计每个单词出现的次数（Map 的汇总结果）；
	//   2) 对每个分区 p = 0..R-1，收集 ihash(word)%R == p 的单词并按字典序排序；
	//   3) 每行输出 "word count"（fmt.Fprintf(os.Stdout, "%s %d\n", w, c)）。
}

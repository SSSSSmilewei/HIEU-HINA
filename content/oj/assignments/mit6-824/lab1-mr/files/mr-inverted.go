package main

// 实验 1 · 倒排索引（mr-inverted）
//
// MapReduce 的第二个经典任务：对每个单词，输出「包含它的文件列表」。
//   Map：对文件 f 里的每个单词 w，产出中间键值对 (w, f)；
//   Shuffle：按 ihash(w) % R 分区；
//   Reduce：对每个单词合并去重出文件列表，按文件名字典序，输出 "w f1,f2,f3"。
//
// 输入：第一行两个整数 N R（2 ≤ N ≤ 8，1 ≤ R ≤ 6）；
//      接下来 N 行，每行是「文件名 单词...」（文件名互不相同）。
// 输出：按分区号 0..R-1 依次输出；每个分区内单词按字典序，每行 "word f1,f2"（文件列表用逗号连接、按文件名字典序、去重）。
//
// ihash 定义与 mr-wordcount 相同：h = 0；对每个字节 b：h = (h*33 + b) mod 2^31；分区 = h mod R。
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
	type file struct {
		name  string
		words []string
	}
	files := make([]file, 0, n)
	for i := 0; i < n; i++ {
		if sc.Scan() {
			parts := splitFields(sc.Text())
			if len(parts) > 0 {
				files = append(files, file{parts[0], parts[1:]})
			}
		}
	}
	_ = r
	_ = files
	// TODO:
	//   1) 统计每个单词出现在哪些文件里（去重）；
	//   2) 按分区输出，分区内单词按字典序，文件列表按文件名字典序；
	//   3) 每行输出 "word f1,f2"。
}

func splitFields(s string) []string {
	var out []string
	i := 0
	for i < len(s) {
		for i < len(s) && s[i] == ' ' {
			i++
		}
		j := i
		for j < len(s) && s[j] != ' ' {
			j++
		}
		if j > i {
			out = append(out, s[i:j])
		}
		i = j
	}
	return out
}

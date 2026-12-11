package main

// 实验 3 · at-most-once 幂等去重表（kv-dedup）
//
// 这是官方 Lab 4（kvraft）里最难写对的部分：客户端会超时重发请求，服务端必须保证
// 同一个 (clerkId, seqId) 的请求「至多执行一次」。你要实现一张去重表：
//
//   - 表里记着每个 clerk 最近一次执行的 (seq, 应答)。
//   - 收到请求 (clerk, seq)：
//       如果表里有这个 clerk 且 seq ≤ 记录的 seq —— 这是重发/过期请求：
//           不执行，直接把记录里的应答原样返回；
//       否则：真正执行，把应答记进表里。
//
// 本服务的操作与应答约定（与官方实验的 Put/Append/Get 对应）：
//   P clerk seq key value：Put(key, value)，应答 = 执行前 key 的旧值（key 不存在则为空）；
//   A clerk seq key value：Append(key, value)（把 value 拼接到 key 现有值末尾），应答同上；
//   G clerk seq key：Get(key)，应答 = key 的当前值。
// 空应答输出为 "-"（例如 key 从未写入过）。
//
// 输入：第一行 Q（1 ≤ Q ≤ 500）。接下来 Q 行，每行一条请求（格式如上，值和键都是小写字母/数字串，不含空格）。
// 输出：Q 行，每行是对应请求的应答（空值输出 "-"）。
//
// TODO：补全去重表与操作执行。

import (
	"bufio"
	"fmt"
	"os"
)

func main() {
	in := bufio.NewReader(os.Stdin)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	var q int
	fmt.Fscan(in, &q)
	kv := map[string]string{}
	type entry struct {
		seq   int
		reply string
	}
	dedup := map[int]*entry{}
	for ; q > 0; q-- {
		var op string
		var clerk, seq int
		fmt.Fscan(in, &op, &clerk, &seq)
		var key, val string
		if op == "P" || op == "A" {
			fmt.Fscan(in, &key, &val)
		} else {
			fmt.Fscan(in, &key)
		}
		_ = kv
		_ = dedup
		// TODO: 判断是否是重复/过期请求；不是才真正执行 Put/Append/Get。
		fmt.Fprintln(out, "-")
	}
}

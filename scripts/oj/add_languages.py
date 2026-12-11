"""给全部 OJ 刷题题（cf-*、abc-*）开放四门之外的全部判题语言（2026-12-06 负责人拍板）。

判题语言全家桶已装进沙箱镜像（judge/src/languages.ts），本脚本把每道刷题题的
problem.json 改成 17 门语言全开：languages 数组、editable、files/ 起始文件三件套
（判题 mergeFiles 只认题目标了可编辑的文件；构建校验要求 editable 里有对应起始文件）。

模板是统一的读入骨架（每题一样），学员换语言时不用从零开始。脚本幂等：重复跑只是重写模板。

用法（仓库根目录）：
    python3 scripts/oj/add_languages.py            # 全部 cf-*/abc* 题
    python3 scripts/oj/add_languages.py cf-1a ...  # 只处理指定题
"""

import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "content", "oj", "problems")

# 17 门语言，顺序即做题页下拉顺序：C 排第一（默认），其余按「编译型 → 解释型」排
LANGS = ["c", "cpp", "java", "python", "rust", "go", "typescript", "lua", "ruby", "php", "pascal", "fortran", "haskell", "nasm", "ocaml", "perl", "bash"]

TEMPLATES = {
    "main.rs": '''use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    // 在这里写代码
}
''',
    "main.go": '''package main

import "fmt"

func main() {
	// 在这里写代码（fmt.Scan 从标准输入读）
}
''',
    "main.ts": '''// Deno 运行时；读入示例：
// const input = await new Response(Deno.stdin.readable).text();
// 在这里写代码
''',
    "main.lua": '''-- 在这里写代码（io.read 逐行读入）
''',
    "main.rb": '''# 在这里写代码（gets 逐行读入）
''',
    "main.php": '''<?php
// 在这里写代码（fgets(STDIN) 逐行读入）
''',
    "main.pas": '''program main;
begin
  { 在这里写代码（read 读入） }
end.
''',
    "main.f90": '''program main
  ! 在这里写代码（read(*, *) 读入）
end program main
''',
    "main.hs": '''main :: IO ()
main = do
  -- 在这里写代码（getContents 读入全部输入）
  return ()
''',
    "main.asm": '''; NASM x86-64 Linux；系统调用读入示例（rax=0 read, rax=1 write, rax=60 exit）：
; section .bss
; buf: resb 65536
; section .text
; global _start
; _start:
;     mov rax, 0
;     mov rdi, 0
;     mov rsi, buf
;     mov rdx, 65536
;     syscall
;     ; 在这里写代码
;     mov rax, 60
;     xor rdi, rdi
;     syscall
section .text
global _start
_start:
    mov rax, 60
    xor rdi, rdi
    syscall
''',
    "main.ml": '''(* 在这里写代码（read_line () 读一行） *)
''',
    "main.pl": '''# 在这里写代码（<STDIN> 读入）
''',
    "main.sh": '''# 在这里写代码（read a b 读一行，echo 输出）
''',
}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if args:
        dirs = [os.path.join(OUT, a) for a in args]
    else:
        dirs = sorted(glob.glob(os.path.join(OUT, "cf-*")) + glob.glob(os.path.join(OUT, "abc[0-9]*")))
    changed = 0
    for d in dirs:
        pj = os.path.join(d, "problem.json")
        if not os.path.exists(pj):
            print("跳过（没有 problem.json）:", d)
            continue
        data = json.load(open(pj, encoding="utf-8"))
        if data.get("kind") != "io":
            continue
        data["languages"] = LANGS
        data["editable"] = sorted(set(data.get("editable", [])) | set(TEMPLATES))
        with open(pj, "w", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        for name, content in TEMPLATES.items():
            with open(os.path.join(d, "files", name), "w", encoding="utf-8") as f:
                f.write(content)
        changed += 1
    print(f"已给 {changed} 道题开放 {len(LANGS)} 门语言")


if __name__ == "__main__":
    main()

import type { Language } from "../../src/shared/problem";

/** 输入输出题每种语言怎么编译、怎么运行。工作目录是沙箱里的 /w。 */
export interface LanguageSpec {
  /** 学员主文件的默认文件名 */
  main: string;
  /** 编译命令；没有就是解释执行 */
  compile?: (main: string) => { args: string[]; output: string };
  run: (main: string, memoryMb: number) => string[];
  /** 运行时额外给的内存（JVM 自己要用） */
  extraMemoryMb?: number;
  /** 编译最多用的 CPU 时间 */
  compileMs?: number;
}

const COMPILE_MS = 10_000;
const JAVA_EXTRA_MB = 256;

export const LANGUAGE_SPECS: Partial<Record<Language, LanguageSpec>> = {
  python: { main: "main.py", run: (m) => ["/usr/bin/python3", m] },
  c: {
    main: "main.c",
    compile: (m) => ({ args: ["/usr/bin/gcc", "-O2", "-std=c17", "-o", "main", m, "-lm"], output: "main" }),
    run: () => ["/w/main"],
    compileMs: COMPILE_MS,
  },
  cpp: {
    main: "main.cpp",
    compile: (m) => ({ args: ["/usr/bin/g++", "-O2", "-std=c++17", "-o", "main", m], output: "main" }),
    run: () => ["/w/main"],
    compileMs: COMPILE_MS,
  },
  java: {
    main: "Main.java",
    // 编译到独立目录并打成 main.jar 缓存，保证内部类（Main$Node.class）、匿名类和同文件辅助类不丢失
    compile: (m) => ({
      args: [
        "/usr/bin/bash",
        "-c",
        'mkdir -p /w/__classes && /usr/bin/javac -encoding UTF-8 -J-Xmx512m -d /w/__classes "./$1" && /usr/bin/jar c -C /w/__classes . > /w/main.jar',
        "_",
        m,
      ],
      output: "main.jar",
    }),
    run: (m, mb) => {
      const cls = m.replace(/\.java$/, "").split("/").pop()!;
      return ["/usr/bin/java", `-Xmx${mb}m`, "-Xss64m", "-cp", "/w/main.jar", cls];
    },
    extraMemoryMb: JAVA_EXTRA_MB,
    compileMs: COMPILE_MS,
  },
  // 下面是 2026-12-06 加的「奇奇怪怪全家桶」（故事 10.5，沙箱镜像同步装的）：
  rust: {
    main: "main.rs",
    compile: (m) => ({ args: ["/usr/bin/rustc", "-O", "-o", "main", m], output: "main" }),
    run: () => ["/w/main"],
    compileMs: 30_000,
  },
  go: {
    main: "main.go",
    // go build 需要 GOCACHE/GOPATH 可写，且单文件用 GOPATH 模式；文件名通过位置参数 "$1" 传入防注入
    compile: (m) => ({
      args: ["/usr/bin/bash", "-c", 'cd /w && GOCACHE=/tmp/gocache GOPATH=/tmp/gopath GO111MODULE=off /usr/bin/go build -o main -- "$1"', "_", m],
      output: "main",
    }),
    run: () => ["/w/main"],
    compileMs: 30_000,
  },
  typescript: { main: "main.ts", run: (m) => ["/usr/local/bin/deno", "run", "--no-prompt", m] },
  lua: { main: "main.lua", run: (m) => ["/usr/bin/lua5.4", m] },
  ruby: { main: "main.rb", run: (m) => ["/usr/bin/ruby", m] },
  php: { main: "main.php", run: (m) => ["/usr/bin/php", m] },
  pascal: {
    main: "main.pas",
    compile: (m) => ({ args: ["/usr/bin/fpc", "-o/w/main", m], output: "main" }),
    run: () => ["/w/main"],
    compileMs: 30_000,
  },
  fortran: {
    main: "main.f90",
    compile: (m) => ({ args: ["/usr/bin/gfortran", "-O2", "-o", "main", m], output: "main" }),
    run: () => ["/w/main"],
    compileMs: 30_000,
  },
  haskell: {
    main: "main.hs",
    compile: (m) => ({ args: ["/usr/bin/ghc", "-O2", "-o", "main", m], output: "main" }),
    run: () => ["/w/main"],
    compileMs: 60_000,
  },
  nasm: {
    main: "main.asm",
    // 汇编两步：nasm 汇编 + ld 链接成静态可执行（入口 _start）；文件名通过位置参数 "./$1" 传入防注入
    compile: (m) => ({
      args: ["/usr/bin/bash", "-c", 'nasm -f elf64 -o main.o "./$1" && ld main.o -o main', "_", m],
      output: "main",
    }),
    run: () => ["/w/main"],
    compileMs: COMPILE_MS,
  },
  ocaml: { main: "main.ml", run: (m) => ["/usr/bin/ocaml", m] },
  perl: { main: "main.pl", run: (m) => ["/usr/bin/perl", m] },
  bash: { main: "main.sh", run: (m) => ["/usr/bin/bash", m] },
};

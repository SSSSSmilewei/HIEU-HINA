import { describe, expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { compareEnvFrame, judge, judgeWwpd, mergeFiles, normalizeEnvValue, okLock, sameOutput, sameOutputFloat, type LoadedProblem } from "../judge/src/judge";
import { loadProblems } from "../judge/src/problems";
import { GoJudge } from "../judge/src/sandbox";
import { ExecRequest } from "../src/shared/judge";
import { Problem, type ProblemInput } from "../src/shared/problem";

/**
 * 判题服务的测试。比较、合并文件的部分直接测；真正判题的部分要本机起了沙箱才跑：
 *   docker compose -f judge/docker-compose.yml up -d
 */
const SANDBOX = process.env.SANDBOX_URL ?? "http://127.0.0.1:5050";
const sandboxUp = await fetch(`${SANDBOX}/version`).then((r) => r.ok, () => false);
const sb = new GoJudge(SANDBOX);

function lp(p: Partial<ProblemInput>, files: Record<string, string>): LoadedProblem {
  const base: ProblemInput = { id: "t", title: "测试", kind: "io", languages: ["python", "c", "cpp", "java"], statement: "测试", editable: Object.keys(files), tests: { kind: "io", cases: [{ input: "1 2\n", output: "3\n" }, { input: "40 2\n", output: "42\n", hidden: true }] } };
  return { problem: Problem.parse({ ...base, ...p }), files };
}

const aplusb = lp({ editable: ["main.py", "main.c", "Main.java"] }, { "main.py": "", "main.c": "", "Main.java": "" });

describe("环境图的比较", () => {
  test("值：引号可写可不写，函数只比名字，lambda 写 λ 或 lambda 都行", () => {
    expect(normalizeEnvValue("'hi'")).toBe(normalizeEnvValue("hi"));
    expect(normalizeEnvValue("func square(x) [parent=Global]")).toBe("func square");
    expect(normalizeEnvValue("func lambda")).toBe("func λ");
    expect(normalizeEnvValue(" 3 ")).toBe("3");
  });

  test("哪里不对就说哪里，不给出正确答案", () => {
    const truth = { name: "square", parent: "Global", bindings: { x: "3" }, ret: "9" };
    expect(compareEnvFrame(truth, { name: "square", parent: "global", bindings: { x: "3" }, ret: "9" }, false)).toEqual([]);
    const wrong = compareEnvFrame(truth, { name: "square", parent: "f1", bindings: { y: "3" }, ret: "6" }, false);
    expect(wrong).toEqual(["父帧不对", "少了名字 x", "这一帧里没有名字 y", "返回值不对"]);
    expect(wrong.join("")).not.toContain("9");
  });
});

describe("比较和合并", () => {
  test("多行的选择题：和 ok 一样先把空白归一再算哈希", () => {
    const choice = "def square(x):\n    return x * x";
    const p = lp(
      { kind: "wwpd", tests: { kind: "ok", question: "q" }, unlock: [{ type: "choice", question: "哪个对？", choices: [choice, "别的"], answer: okLock("Lab 1", "def square(x): return x * x") }] },
      { "lab01.ok": JSON.stringify({ name: "Lab 1", src: ["lab01.py"] }), "lab01.py": "" },
    );
    expect(judgeWwpd(p, p.files, [choice]).verdict).toBe("AC");
    expect(judgeWwpd(p, p.files, ["别的"]).verdict).toBe("WA");
  });

  test("忽略行尾空白和末尾空行", () => {
    expect(sameOutput("3  \n\n", "3\n", "exact")).toBe(true);
    expect(sameOutput("3\r\n4", "3\n4\n", "exact")).toBe(true);
    expect(sameOutput("4\n3", "3\n4", "exact")).toBe(false);
    expect(sameOutput("4\n3", "3\n4", "unordered")).toBe(true);
  });

  test("只认可改的文件", () => {
    const p = lp({ editable: ["a.py"] }, { "a.py": "old", "tests/t.py": "official" });
    expect(mergeFiles(p, { "a.py": "new", "tests/t.py": "hacked" })).toEqual({ "a.py": "new", "tests/t.py": "official" });
  });
});

describe.skipIf(!sandboxUp)("在沙箱里判题", () => {
  const submit = (p: LoadedProblem, language: "python" | "c" | "cpp" | "java", files: Record<string, string>, mode: "run" | "submit" = "submit", stdin?: string) =>
    judge(sb, p, { problem: "t", language, files, stdin }, mode);

  test("Python 正确解：提交跑全部用例（含隐藏）", async () => {
    const r = await submit(aplusb, "python", { "main.py": "a, b = map(int, input().split())\nprint(a + b)\n" });
    expect(r.verdict).toBe("AC");
    expect(r.total).toBe(2);
    expect(r.cases[1]!.hidden).toBe(true);
    expect(r.cases[1]!.input).toBeUndefined();
  });

  test("运行只跑公开用例；自带输入时返回输出", async () => {
    const code = { "main.py": "a, b = map(int, input().split())\nprint(a + b)\n" };
    expect((await submit(aplusb, "python", code, "run")).total).toBe(1);
    const r = await submit(aplusb, "python", code, "run", "5 6\n");
    expect(r.stdout?.trim()).toBe("11");
  });

  test("答案错误给出期望和实际", async () => {
    const r = await submit(aplusb, "python", { "main.py": "print(0)\n" });
    expect(r.verdict).toBe("WA");
    expect(r.cases[0]).toMatchObject({ expected: "3\n", actual: "0\n" });
  });

  test("死循环超时", async () => {
    const r = await submit(lp({ timeMs: 500 }, { "main.py": "" }), "python", { "main.py": "while True: pass\n" });
    expect(r.verdict).toBe("TLE");
  });

  test("运行错误带上报错信息", async () => {
    const r = await submit(aplusb, "python", { "main.py": "raise ValueError('坏了')\n" });
    expect(r.verdict).toBe("RE");
    expect(r.cases[0]!.message).toContain("ValueError");
  });

  test("沙箱里没有网络", async () => {
    const code = "import socket\ntry:\n    socket.create_connection(('1.1.1.1', 80), timeout=2)\n    print('net')\nexcept OSError:\n    print(3)\n";
    const r = await submit(lp({ tests: { kind: "io", cases: [{ input: "", output: "3\n" }] } }, { "main.py": "" }), "python", { "main.py": code });
    expect(r.verdict).toBe("AC");
  });

  test("C：编译错误和正确解", async () => {
    expect((await submit(aplusb, "c", { "main.c": "int main( {" })).verdict).toBe("CE");
    const r = await submit(aplusb, "c", { "main.c": '#include <stdio.h>\nint main(){long a,b;scanf("%ld %ld",&a,&b);printf("%ld\\n",a+b);}\n' });
    expect(r.verdict).toBe("AC");
  });

  test("Java 正确解（含内部类）", async () => {
    const java =
      "import java.util.*;\npublic class Main { static class Adder { long add(long a, long b) { return a + b; } } public static void main(String[] x) { Scanner s = new Scanner(System.in); System.out.println(new Adder().add(s.nextLong(), s.nextLong())); } }\n";
    const r = await submit(aplusb, "java", { "Main.java": java });
    expect(r.verdict).toBe("AC");
  }, 30_000);

  describe("CS61A ok 测试", () => {
    const ok = JSON.stringify({ name: "Lab 1", src: ["lab01.py"] });
    const starter = 'def double(x):\n    """\n    >>> double(2)\n    4\n    >>> double(-1)\n    -2\n    """\n    "*** YOUR CODE HERE ***"\n';
    const okProblem = lp({ kind: "function", languages: ["python"], editable: ["lab01.py"], tests: { kind: "ok", question: "double" } }, { "lab01.py": starter, "lab01.ok": ok });

    test("起始代码：答案错误，逐条给出语句、期望、实际", async () => {
      const r = await judge(sb, okProblem, { problem: "t", language: "python", files: {} }, "submit");
      expect(r.verdict).toBe("WA");
      expect(r.total).toBe(2);
      expect(r.cases[0]).toMatchObject({ input: "double(2)", expected: "4", actual: "" });
    });

    test("正确解：通过", async () => {
      const r = await judge(sb, okProblem, { problem: "t", language: "python", files: { "lab01.py": starter.replace('"*** YOUR CODE HERE ***"', "return 2 * x") } }, "submit");
      expect(r).toMatchObject({ verdict: "AC", passed: 2, total: 2 });
    });

    test("类里的方法（Card.power）、一题几个 ok 问题；别的题的文件没写完不连累这道题", async () => {
      const cls = 'class Card:\n    def __init__(self, n):\n        """\n        >>> Card(3).n\n        3\n        """\n        self.n = n\n\n    def power(self):\n        """\n        >>> Card(3).power()\n        6\n        """\n        return self.n * 2\n';
      const p = lp(
        { kind: "function", languages: ["python"], editable: ["classes.py"], tests: { kind: "ok", question: "Card.__init__ Card.power" } },
        { "classes.py": cls, "other.py": "def other(:\n    ____\n", "lab07.ok": JSON.stringify({ name: "Lab 7", src: ["other.py", "classes.py"] }) },
      );
      const r = await judge(sb, p, { problem: "t", language: "python", files: {} }, "submit");
      expect(r).toMatchObject({ verdict: "AC", passed: 2, total: 2 });
    });

    test("期望输出写成 Traceback（比最后一行）；没有期望输出的用例不报错就算通过", async () => {
      const t = [
        "test = {'name': 'q', 'points': 1, 'suites': [{'type': 'doctest', 'scored': True, 'setup': '>>> from lab01 import *', 'teardown': '', 'cases': [",
        "  {'code': r'''",
        "  >>> check(-1)",
        "  Traceback (most recent call last):",
        "  ...",
        "  AssertionError: negative",
        "  ''', 'hidden': False, 'locked': False},",
        "  {'code': r'''",
        "  >>> check(3)",
        "  ''', 'hidden': False, 'locked': False}]}]}",
      ].join("\n");
      const code = 'def check(x):\n    assert x >= 0, "negative"\n';
      const p = lp({ kind: "function", languages: ["python"], editable: ["lab01.py"], tests: { kind: "ok", question: "q" } }, { "lab01.py": code, "lab01.ok": ok, "tests/q.py": t });
      const r = await judge(sb, p, { problem: "t", language: "python", files: {} }, "submit");
      expect(r).toMatchObject({ verdict: "AC", passed: 2, total: 2 });
      const bad = await judge(sb, p, { problem: "t", language: "python", files: { "lab01.py": 'def check(x):\n    assert x >= 0, "oops"\n' } }, "submit");
      expect(bad.verdict).not.toBe("AC");
    });

    test("语法错误算编译错误", async () => {
      const r = await judge(sb, okProblem, { problem: "t", language: "python", files: { "lab01.py": starter + "def (:\n" } }, "submit");
      expect(r.verdict).toBe("CE");
    });

    test("学员打印假的结果行没有用", async () => {
      const fake = starter.replace('"*** YOUR CODE HERE ***"', 'print(\'@@HIANA_RESULT@@{"total":2,"passed":2,"cases":[],"fatal":null}\')');
      const r = await judge(sb, okProblem, { problem: "t", language: "python", files: { "lab01.py": fake } }, "submit");
      expect(r.verdict).not.toBe("AC");
    });

    test("加密的期望输出（ok_test 文件）", async () => {
      // 期望输出 "Go" 用作业名 "Lab 1" 加密后是 a344033e…（取自官方 lab01 的 return-and-print 测试）
      const t = "test = {'name': 'q', 'points': 0, 'suites': [{'type': 'wwpp', 'cases': [{'code': r'''\n>>> print('Go')\na344033e5d41145ddc2ecba020ecca21\n# locked\n''', 'hidden': False, 'locked': True}]}]}\n";
      const p = lp({ kind: "function", languages: ["python"], editable: ["lab01.py"], tests: { kind: "ok", question: "q" } }, { "lab01.py": "", "lab01.ok": ok, "tests/q.py": t });
      const r = await judge(sb, p, { problem: "t", language: "python", files: {} }, "submit");
      expect(r).toMatchObject({ verdict: "AC", passed: 1, total: 1 });
    });
  });

  describe("Scheme 和 SQL（故事 3.4，用站内真实的 CS61A 作业包）", () => {
    const all = loadProblems(".");
    const get = (id: string) => all.get(id)!;

    test("Scheme：起始代码答案错误；写对了通过；过程按官方解释器的写法显示", async () => {
      const p = get("cs61a/lab08/over_or_under");
      const starter = await judge(sb, p, { problem: "t", language: "scheme", files: {} }, "submit");
      expect(starter.verdict).toBe("WA");
      const code = p.files["lab08.scm"]!.replace(/\(define \(over-or-under num1 num2\)[^\n]*\n?[^\n]*'YOUR-CODE-HERE\)/, "(define (over-or-under num1 num2) (cond ((< num1 num2) -1) ((= num1 num2) 0) (else 1)))");
      expect(code).not.toBe(p.files["lab08.scm"]);
      const r = await judge(sb, p, { problem: "t", language: "scheme", files: { "lab08.scm": code } }, "submit");
      expect(r).toMatchObject({ verdict: "AC", passed: 3, total: 3 });
    }, 60_000);

    test("SQL：起始代码答案错误；整段结果比对（不计顺序）", async () => {
      const p = get("cs61a/hw10/by_parent_height");
      const r = await judge(sb, p, { problem: "t", language: "sql", files: {} }, "submit");
      expect(r.verdict).toBe("WA");
      expect(r.total).toBe(1);
    }, 60_000);
  });

  describe("环境图（故事 3.4）", () => {
    const code = "def make_adder(n):\n    def adder(k):\n        return n + k\n    return adder\n\nadd3 = make_adder(3)\nresult = add3(4)\nsq = lambda x: x * x\ny = sq(2)\n";
    const p = lp({ kind: "envdiagram", languages: ["python"], editable: [], tests: { kind: "envdiagram", code } }, {});
    const frame = (f: object) => JSON.stringify(f);
    const right = [
      frame({ bindings: [["make_adder", "func make_adder"], ["add3", "func adder"], ["result", "7"], ["sq", "func λ"], ["y", "4"]] }),
      frame({ name: "make_adder", parent: "Global", bindings: [["n", "3"], ["adder", "func adder(k) [parent=f1]"]], ret: "func adder" }),
      frame({ name: "adder", parent: "f1", bindings: [["k", "4"]], ret: "7" }),
      frame({ name: "lambda", parent: "Global", bindings: [["x", "2"]], ret: "4" }),
    ];

    test("全对：通过；每一帧一个用例", async () => {
      const r = await judge(sb, p, { problem: "t", language: "python", files: {}, answers: right }, "submit");
      expect(r).toMatchObject({ verdict: "AC", passed: 4, total: 4 });
    }, 30_000);

    test("父帧画错（adder 的父帧是 f1 不是 Global）：答案错误，指出哪里不对", async () => {
      const wrong = [...right];
      wrong[2] = frame({ name: "adder", parent: "Global", bindings: [["k", "4"]], ret: "7" });
      const r = await judge(sb, p, { problem: "t", language: "python", files: {}, answers: wrong }, "submit");
      expect(r.verdict).toBe("WA");
      expect(r.cases[2]).toMatchObject({ verdict: "WA", actual: "父帧不对" });
    }, 30_000);

    test("少画一帧", async () => {
      const r = await judge(sb, p, { problem: "t", language: "python", files: {}, answers: right.slice(0, 3) }, "submit");
      expect(r.verdict).toBe("WA");
      expect(r.cases[3]!.actual).toBe("这一帧还没有画");
    }, 30_000);
  });
});

describe.skipIf(!sandboxUp)("JUnit 作业（CS61B 铺开，官方测试判题）", () => {
  const submit = (p: LoadedProblem, files: Record<string, string>) =>
    judge(sb, p, { problem: "t", language: "java", files }, "submit");

  /** 用一道站内假想的小题测全链路（不拿真实作业，免得答案进公开仓库） */
  const calc = lp(
    { kind: "function", languages: ["java"], editable: ["src/Calc.java"], tests: { kind: "junit", classes: ["CalcTest"] } },
    {
      "src/Calc.java": "public class Calc {\n    public static int add(int a, int b) {\n        return a - b; // 故意写错\n    }\n}\n",
      "tests/CalcTest.java":
        'import org.junit.jupiter.api.DisplayName;\nimport org.junit.jupiter.api.Test;\n\nimport static com.google.common.truth.Truth.assertThat;\n\npublic class CalcTest {\n    @Test\n    @DisplayName("add works")\n    public void addWorks() {\n        assertThat(Calc.add(2, 3)).isEqualTo(5);\n        assertThat(Calc.add(-1, 1)).isEqualTo(0);\n    }\n\n    @Test\n    @DisplayName("add is not subtract")\n    public void addIsNotSubtract() {\n        assertThat(Calc.add(7, 4)).isEqualTo(11);\n    }\n}\n',
    },
  );

  test("好解：官方测试逐方法全过", async () => {
    const r = await submit(calc, { "src/Calc.java": "public class Calc {\n    public static int add(int a, int b) {\n        return a + b;\n    }\n}\n" });
    expect(r.verdict).toBe("AC");
    expect(r.total).toBe(2);
    expect(r.cases.map((c) => c.input)).toEqual(["CalcTest.add works", "CalcTest.add is not subtract"]);
  }, 60_000);

  test("错解：没修的骨架判 WA，用例名带官方 @DisplayName", async () => {
    const r = await submit(calc, {});
    expect(r.verdict).toBe("WA");
    expect(r.passed).toBe(0);
    expect(r.cases[0]!.input).toBe("CalcTest.add works");
    expect(r.cases[0]!.actual).toContain("expected");
  }, 60_000);

  test("语法错误：判 CE，报错信息来自 javac", async () => {
    const r = await submit(calc, { "src/Calc.java": "public class Calc { oops" });
    expect(r.verdict).toBe("CE");
    expect(r.message).toContain("error");
  }, 60_000);

  test("按方法筛（类名#方法名）：只跑指定的一个 @Test，用例名带官方 @DisplayName", async () => {
    const r = await judge(sb, calc, { problem: "t", language: "java", files: { "src/Calc.java": "public class Calc {\n    public static int add(int a, int b) {\n        return a + b;\n    }\n}\n" } }, "submit");
    const one = await judge(
      sb,
      lp({ kind: "function", languages: ["java"], editable: ["src/Calc.java"], tests: { kind: "junit", classes: ["CalcTest#addIsNotSubtract"] } },
         { "src/Calc.java": "public class Calc { public static int add(int a, int b) { return a + b; } }\n", "tests/CalcTest.java": calc.files["tests/CalcTest.java"]! }),
      { problem: "t", language: "java", files: {} },
      "submit",
    );
    expect(r.total).toBe(2);
    expect(one).toMatchObject({ verdict: "AC", passed: 1, total: 1 });
    expect(one.cases[0]!.input).toBe("CalcTest.add is not subtract");
  }, 60_000);

  test("站内 CS61B 作业包真的载入了 JUnit 题（拆开后的题号）", () => {
    const problems = loadProblems(import.meta.dir + "/..");
    const product = problems.get("cs61b/hw01/product");
    expect(product?.problem.tests.kind).toBe("junit");
    expect(product?.files["tests/ArithmeticTest.java"]).toContain("@Test");
    expect(problems.get("cs61b/hw03/incr-recursive-destructive")?.problem.tests.kind).toBe("junit");
    const mystery = problems.get("cs61b/hw03/mystery-first-five");
    expect(mystery?.problem.tests).toMatchObject({ kind: "junit", classes: ["IntListRequiredTests#testFirstFiveNumbers"] });
  });
});

/** CS61C 的 RISC-V 汇编题（官方 Venus 模拟器判题）与 C 官方测试题 */
describe.skipIf(!sandboxUp)("Venus 汇编题（CS61C lab03/04 的判法）", () => {
  const run = (p: LoadedProblem, files: Record<string, string>, mode: "run" | "submit" = "submit") =>
    judge(sb, p, { problem: "t", language: "riscv", files }, mode);

  const hello = (code: string) =>
    lp({ kind: "function", languages: ["riscv"], editable: ["hello.s"], tests: { kind: "venus", entry: "hello.s", output: "42" } }, { "hello.s": code });

  const print42 = ".text\nmain:\n    addi a1 x0 42\n    addi a0 x0 1\n    ecall\n    addi a0 x0 10\n    ecall\n";

  test("正确解：输出一致算 AC；错解判 WA", async () => {
    expect((await run(hello(print42), {})).verdict).toBe("AC");
    expect((await run(hello(print42.replace("42", "24")), {})).verdict).toBe("WA");
  }, 60_000);

  test("「运行」不判对错，带回程序输出", async () => {
    const r = await run(hello(print42), {}, "run");
    expect(r.verdict).toBe("AC");
    expect(r.stdout).toContain("42");
  }, 60_000);

  test("汇编不过算 CE（Venus 的 AssemblerError）", async () => {
    expect((await run(hello(".text\nmain:\n    bogus_op x0, x0\n"), {})).verdict).toBe("CE");
  }, 60_000);

  test("官方调用约定检查器（-cc）：违规判 WA，报告来自 Venus", async () => {
    const cc = lp(
      { kind: "fixbug", languages: ["riscv"], editable: ["cc.s"], tests: { kind: "venus", entry: "cc.s", cc: true, output: "ok" } },
      { "cc.s": ".globl bad\n.text\nmain:\n    jal ra bad\n    li a0 10\n    ecall\nbad:\n    li s0 5\n    jr ra\n" },
    );
    const bad = await run(cc, {});
    expect(bad.verdict).toBe("WA");
    expect(bad.cases[0]!.message).toContain("[CC Violation]");
    const good = lp(
      { kind: "fixbug", languages: ["riscv"], editable: ["cc.s"], tests: { kind: "venus", entry: "cc.s", cc: true, output: "ok" } },
      { "cc.s": ".globl bad\n.data\nmsg: .asciiz \"ok\"\n.text\nmain:\n    jal ra bad\n    li a0 4\n    la a1 msg\n    ecall\n    li a0 10\n    ecall\nbad:\n    addi sp sp -4\n    sw s0 0(sp)\n    li s0 5\n    lw s0 0(sp)\n    addi sp sp 4\n    jr ra\n" },
    );
    expect((await run(good, {})).verdict).toBe("AC");
  }, 60_000);
});

describe.skipIf(!sandboxUp)("C 官方测试题（CS61C lab02 的判法）", () => {
  const submit = (p: LoadedProblem, files: Record<string, string>) =>
    judge(sb, p, { problem: "t", language: "c", files }, "submit");

  const maxTest = 'extern int max2(int a, int b);\n#include <stdio.h>\nint main() {\n    if (max2(1, 2) != 2 || max2(5, 3) != 5) {\n        printf("max wrong\\n");\n        return 1;\n    }\n    printf("max ok\\n");\n    return 0;\n}\n';
  const maxProblem = (starter: string) =>
    lp({ kind: "function", languages: ["c"], editable: ["max.c"], tests: { kind: "ctest", testFiles: ["test_max.c"], cflags: [], cases: [{ input: "", output: "max ok\n" }] } },
       { "max.c": starter, "test_max.c": maxTest });

  test("好解：官方测试通过；错解：退出码非 0 判 WA；语法错判 CE", async () => {
    expect((await submit(maxProblem("int max2(int a, int b) { return a > b ? a : b; }\n"), {})).verdict).toBe("AC");
    const bad = await submit(maxProblem("int max2(int a, int b) { return a; }\n"), {});
    expect(bad.verdict).toBe("WA");
    expect(bad.cases[0]!.actual).toBe("max wrong\n");
    expect((await submit(maxProblem("int max2(int a, int b) { oops }\n"), {})).verdict).toBe("CE");
  }, 60_000);

  test("cflags 生效：-Werror 把警告拦成编译错误", async () => {
    const p = lp({ kind: "fixbug", languages: ["c"], editable: ["warn.c"], tests: { kind: "ctest", testFiles: [], cflags: ["-Werror"], cases: [{ input: "", output: "hi\n" }] } },
                 { "warn.c": "#include <stdio.h>\nint main() {\n    int *p = 3;\n    printf(\"hi\\n\");\n    return 0;\n}\n" });
    expect((await submit(p, {})).verdict).toBe("CE");
  }, 60_000);

  test("args 生效：官方命令行参数传给程序（snek 的 --stdin 模式）", async () => {
    const p = lp({ kind: "function", languages: ["c"], editable: ["echo.c"], tests: { kind: "ctest", testFiles: [], cflags: [], cases: [{ input: "board\n", output: "board\n", args: ["--stdin"] }] } },
                 { "echo.c": "#include <stdio.h>\n#include <string.h>\nint main(int argc, char **argv) {\n    int use_stdin = 0;\n    for (int i = 1; i < argc; i++) if (strcmp(argv[i], \"--stdin\") == 0) use_stdin = 1;\n    if (!use_stdin) { fprintf(stderr, \"need --stdin\\n\"); return 1; }\n    char line[100];\n    while (fgets(line, sizeof line, stdin)) fputs(line, stdout);\n    return 0;\n}\n" });
    expect((await submit(p, {})).verdict).toBe("AC");
  }, 60_000);

  test("contains：累积式官方测试的「通过行」比对", async () => {
    // 官方测试先跑前面的组、失败就停：能打出这一行说明前面的组都过了
    const harness = '#include <stdio.h>\n#include <string.h>\nint main(int argc, char **argv) {\n    printf("\\nTesting group one...\\n");\n    if (argc > 1 && strcmp(argv[1], "bad") == 0) { printf("Not all group one tests passed.\\n"); return 0; }\n    printf("All group one tests passed!\\n");\n    printf("\\nTesting group two...\\n");\n    printf("All group two tests passed!\\n");\n    return 0;\n}\n';
    const p = (bad: string) => lp({ kind: "function", languages: ["c"], editable: ["h.c"], tests: { kind: "ctest", testFiles: [], cflags: [], compare: "contains", cases: [{ input: "", output: "All group two tests passed!", args: bad ? [bad] : [] }] } }, { "h.c": harness });
    expect((await submit(p(""), {})).verdict).toBe("AC");
    const r = await submit(p("bad"), {});
    expect(r.verdict).toBe("WA");
  }, 60_000);

  test("otest：官方测试脚本，退出码就是判定", async () => {
    const p = lp({ kind: "project", languages: ["c"], editable: ["run.sh"], tests: { kind: "otest", command: ["/bin/bash", "run.sh"], output: "ALL OK" } },
                 { "run.sh": "echo ALL OK\n" });
    expect((await submit(p, { "run.sh": "echo ALL OK\n" })).verdict).toBe("AC");
    const bad = await submit(p, { "run.sh": "echo something else\nexit 1\n" });
    expect(bad.verdict).toBe("WA");
    expect(bad.cases[0]!.actual).toContain("something else");
  }, 60_000);

  test("站内 CS61C 作业包真的载入了 Venus / ctest 题", () => {
    const problems = loadProblems(import.meta.dir + "/..") as ReturnType<typeof loadProblems>;
    const discrete = problems.get("cs61c/lab03/discrete-fn");
    expect(discrete?.problem.tests).toMatchObject({ kind: "venus", entry: "ex4_discrete_fn_tester.s" });
    expect(discrete?.files["ex4_discrete_fn_tester.s"]).toContain("output");
    const checker = problems.get("cs61c/lab04/cc-recursive-s0");
    expect(checker?.problem.tests).toMatchObject({ kind: "venus", entry: "ex2.s", cc: true });
    const vec = problems.get("cs61c/lab02/vector");
    expect(vec?.problem.tests).toMatchObject({ kind: "ctest", testFiles: ["ex7_test_vector.c"] });
    expect(vec?.files["ex7_test_vector.c"]).toContain("vector_new");
  });

  test("铺开后的新作业包载入正确（cs61b 全量 + cs61c 两个项目）", () => {
    const problems = loadProblems(import.meta.dir + "/..") as ReturnType<typeof loadProblems>;
    // JUnit 按方法筛 + 带包名的测试类
    expect(problems.get("cs61b/proj0/flow")?.problem.tests).toMatchObject({ kind: "junit", classes: ["TestParticle#testFlow", "TestParticleSimulator#testTickWithFlow", "TestParticleSimulator#testFallingWaterDoesNotFlow"] });
    expect(problems.get("cs61b/hw08/my-hash-map")?.problem.tests).toMatchObject({ kind: "junit", classes: ["hashmap.TestMyHashMap", "hashmap.TestMyHashMapBuckets"] });
    expect(problems.get("cs61b/proj4a/ngram-map")?.problem.editable).toEqual(["src/main/NGramMap.java", "src/main/TimeSeries.java"]);
    // snek：21 个官方集成测试 + 累积式单元测试的通过行 + 排除 snake.c
    const main = problems.get("cs61c/proj1/main-snake");
    expect(main?.problem.tests).toMatchObject({ kind: "ctest", testFiles: ["src/snake_utils.c"] });
    expect((main?.problem.tests as { cases: unknown[] }).cases.length).toBe(21);
    const unit = problems.get("cs61c/proj1/update-game");
    expect(unit?.problem.tests).toMatchObject({ kind: "ctest", exclude: ["src/snake.c", "src/game.c"], compare: "contains" });
    // CS61Classify：官方测试脚本 + 二进制测试数据无损到达判题端。
    // .bin 若含非 UTF-8 字节则挂 base64: 标记；纯 ASCII 字节（小整数矩阵）往返无损，原样走字符串。
    expect(problems.get("cs61c/proj2/matmul")?.problem.tests).toMatchObject({ kind: "otest", command: ["python3", "-m", "unittest", "unittests.TestMatmul"], venus: "tools/venus.jar" });
    expect(problems.get("cs61c/proj2/matmul")?.problem.editable).toEqual(["src/matmul.s", "src/dot.s"]);
    const rawBin = problems.get("cs61c/proj2/classify")?.files["tests/classify-1/input.bin"] ?? "";
    const decoded = rawBin.startsWith("base64:") ? Buffer.from(rawBin.slice(7), "base64") : Buffer.from(rawBin, "utf8");
    expect([...decoded.subarray(0, 12)]).toEqual([3, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]);
    expect(decoded.length).toBe(readFileSync(join(import.meta.dir, "../content/oj/assignments/cs61c/proj2/files/tests/classify-1/input.bin")).length);
  });
});

/** 特判（故事 10.2，PRD 决定 33）：实数容差比较、题目自带 testlib checker */
describe("实数特判的比较", () => {
  test("数字按绝对/相对容差比较，完全相同的 token 按普通比较，数量不同直接错", () => {
    expect(sameOutputFloat("1.4142135\n", "1.4142140\n", 1e-6)).toBe(true);
    expect(sameOutputFloat("1.41\n", "1.42\n", 1e-6)).toBe(false);
    expect(sameOutputFloat("yes 3.0\n", "yes 3.0000001\n", 1e-6)).toBe(true);
    expect(sameOutputFloat("1000000000000.5\n", "1000000000000.0\n", 1e-6)).toBe(true);
    expect(sameOutputFloat("a 1\n", "a 2\n", 1e-6)).toBe(false);
    expect(sameOutputFloat("1 2\n", "1\n", 1e-6)).toBe(false);
  });

  test("ExecRequest 拒绝带 shell 元字符或前导 - 的文件名", () => {
    expect(ExecRequest.safeParse({ language: "go", main: "main.go;id", files: { "main.go;id": "" } }).success).toBe(false);
    expect(ExecRequest.safeParse({ language: "c", main: "-v", files: { "-v": "" } }).success).toBe(false);
    expect(ExecRequest.safeParse({ language: "go", main: "main.go", files: { "main.go": "package main" } }).success).toBe(true);
  });
});

describe.skipIf(!sandboxUp)("沙箱里跑特判", () => {
  test("float checker：误差在容差内算 AC，超了算 WA", async () => {
    const p = lp(
      { tests: { kind: "io", cases: [{ input: "2\n", output: "1.414214\n" }], compare: "exact", checker: { kind: "float", epsilon: 1e-4 } } },
      { "main.py": "" },
    );
    const ok = await judge(sb, p, { problem: "t", language: "python", files: { "main.py": "import math\nprint(math.sqrt(2))\n" } }, "submit");
    expect(ok.verdict).toBe("AC");
    const wrong = await judge(sb, p, { problem: "t", language: "python", files: { "main.py": "print(1.9)\n" } }, "submit");
    expect(wrong.verdict).toBe("WA");
  }, 60_000);

  test("testlib checker：题目自带的 checker 特判（普通比较会判错的输出算 AC）", async () => {
    // 注意：checker 要用 testlib 自己的流（ans / ouf）读文件——testlib 退出时会校验参赛者输出被完整读过，
    // 直接 ifstream 绕过会被判 _pe（presentation error，退出码 2）。
    const checker =
      '#include "testlib.h"\n' +
      "#include <algorithm>\n#include <cctype>\n#include <string>\n" +
      "int main(int argc, char* argv[]) {\n" +
      "    registerTestlibCmd(argc, argv);\n" +
      "    while (true) {\n" +
      "        bool ea = ans.seekEof(), eb = ouf.seekEof();\n" +
      "        if (ea && eb) break;\n" +
      '        if (ea != eb) quitf(_wa, "token count differs");\n' +
      "        std::string a = ans.readWord(), b = ouf.readWord();\n" +
      "        std::transform(a.begin(), a.end(), a.begin(), [](unsigned char c){ return std::tolower(c); });\n" +
      "        std::transform(b.begin(), b.end(), b.begin(), [](unsigned char c){ return std::tolower(c); });\n" +
      '        if (a != b) quitf(_wa, "token mismatch");\n' +
      "    }\n" +
      '    quitf(_ok, "ok");\n' +
      "}\n";
    const p = lp(
      { tests: { kind: "io", cases: [{ input: "1\n", output: "YES\n" }], compare: "exact", checker: { kind: "testlib", path: "checker.cpp" } } },
      { "main.py": "", "checker.cpp": checker },
    );
    const ok = await judge(sb, p, { problem: "t", language: "python", files: { "main.py": 'print("yEs")\n' } }, "submit");
    expect(ok.verdict).toBe("AC");
    const wrong = await judge(sb, p, { problem: "t", language: "python", files: { "main.py": 'print("no")\n' } }, "submit");
    expect(wrong.verdict).toBe("WA");
  }, 120_000);
});

/** 安全：隐藏用例的报错不外泄（2026-12-06 评审实测的泄露口，修后用测试锁死） */
describe.skipIf(!sandboxUp)("隐藏用例不泄露报错", () => {
  test("学员程序把隐藏输入打进 stderr 再崩溃，结果里不带回报错", async () => {
    const p = lp({ tests: { kind: "io", cases: [{ input: "1 2\n", output: "3\n" }, { input: "40 2\n", output: "42\n", hidden: true }] } }, { "main.py": "" });
    // 公开用例正常过；隐藏用例把输入打进 stderr 再崩溃——旧版会把整串隐藏输入带回给学员
    const leak = { "main.py": "import sys\nline = sys.stdin.read()\nif line.startswith('40'):\n    print('LEAK:' + line, file=sys.stderr)\n    raise SystemExit(1)\nprint('3')\n" };
    const r = await judge(sb, p, { problem: "t", language: "python", files: leak }, "submit");
    expect(r.verdict).toBe("RE");
    const hidden = r.cases.find((c) => c.hidden);
    expect(hidden).toBeDefined();
    expect(hidden!.message).toBeUndefined();
    expect(JSON.stringify(r)).not.toContain("LEAK:");
    // 公开用例照常带回输入和实际输出（裁剪只针对隐藏用例）
    const pub = r.cases[0]!;
    expect(pub.input).toBe("1 2\n");
    expect(pub.actual).toBe("3\n");
  }, 30_000);
});

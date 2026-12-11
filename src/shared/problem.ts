import { z } from "zod/v4";
export type { Language } from "./ojMeta";

/**
 * OJ 题目与作业包格式（需求：docs/workspace.md、docs/practice.md）。
 *
 * - hiana-problem@1：一道题。课程作业里的题和独立刷题区的题用同一种格式。
 * - hiana-assignment@1：一份课程作业（如 CS61A lab01），带起始代码文件树和若干道题。
 *
 * 源文件放在 content/oj/：
 *   assignments/<course>/<id>/assignment.json + files/（起始代码，原样）
 *   problems/<id>/problem.json + files/（刷题题目）
 * 不含参考解：对错由测试判，思路和质量由 AI 判（PRD 决定 9）。
 */

export const PROBLEM_FORMAT = "hiana-problem@1";
export const ASSIGNMENT_FORMAT = "hiana-assignment@1";

/** 题型。function：写一个函数；io：读输入写输出；project：多文件项目的一步；wwpd：预测输出；
 *  envdiagram：环境图；scheme / sql：用这两种语言写；writetests：写测试抓 bug；fixbug：改错 */
export const PROBLEM_KINDS = ["function", "io", "project", "wwpd", "envdiagram", "scheme", "sql", "writetests", "fixbug"] as const;
export type ProblemKind = (typeof PROBLEM_KINDS)[number];

export const LANGUAGES = ["python", "c", "cpp", "java", "sql", "scheme", "rust", "go", "typescript", "lua", "ruby", "php", "pascal", "fortran", "haskell", "nasm", "riscv", "ocaml", "perl", "bash"] as const;
export const DIFFICULTIES = ["easy", "medium", "hard"] as const;

/** 判题默认限制 */
export const DEFAULT_TIME_MS = 2000;
export const DEFAULT_MEMORY_MB = 256;
const MAX_TIME_MS = 20_000;
const MAX_MEMORY_MB = 1024;
const MAX_HINTS = 3;

const id = z.string().regex(/^[a-z0-9][a-z0-9_-]{0,47}$/, "只能用小写字母、数字、下划线和连字符，1–48 个字符");
const relPath = z
  .string()
  .min(1)
  .max(200)
  .refine((p) => !p.startsWith("/") && !p.split("/").includes(".."), "要写相对路径，不能含 ..");

const Knowledge = z.object({
  label: z.string().min(1).max(40),
  /** 站内链接：课程条目或讲义段落，如 /courses/cs61a/lecture-03#高阶函数 */
  href: z.string().regex(/^\/\S*$/, "要写站内路径").optional(),
});

/**
 * 官方 ok 测试：question 是 ok 的问题名（源文件里的函数名，类里的方法写成 Card.power，或 tests/<名>.py）。
 * 一道题对应几个 ok 问题时用空格隔开，用例按顺序合在一起判。
 */
const OkTests = z.object({ kind: z.literal("ok"), question: z.string().regex(/^[\w.-]+( [\w.-]+)*$/).max(200) });
/** 输入输出用例：hidden 的用例只在「提交」时跑，结果只显示序号。
 *  上限 1 MiB 与判题沙箱的输出收集上限对齐（故事 10.2：CF 官方用例按此筛选）。 */
const IoCase = z.object({ input: z.string().max(1_048_576), output: z.string().max(1_048_576), hidden: z.boolean().default(false) });
/** 特判（故事 10.2，PRD 决定 33）：不写就是普通比较（exact / unordered）。
 *  float：输出的每个数字按容差比较（默认 1e-6，题目可覆盖）；token 完全相同的按普通比较。
 *  testlib：把 input / expected / actual 三个文件交给题目自带的 testlib checker（files/ 里的 .cpp，
 *  判题服务编译一次缓存复用），退出码 0 算 AC——结果分类仍是 AC/WA，协议不变（力刻式口径）。 */
const IoChecker = z.discriminatedUnion("kind", [
  z.object({ kind: z.literal("float"), epsilon: z.number().positive().max(1).default(1e-6) }),
  z.object({ kind: z.literal("testlib"), path: relPath, timeMs: z.number().int().min(100).max(20_000).default(10_000) }),
]);
const IoTests = z.object({
  kind: z.literal("io"),
  cases: z.array(IoCase).min(1).max(200),
  /** exact：逐字节（忽略行尾空白和末尾空行）；unordered：行的顺序无关（SQL 常用）；
   *  ci：忽略大小写（题面写明「大小写任意」的题，2026-12-06 评审修复） */
  compare: z.enum(["exact", "unordered", "ci"]).default("exact"),
  /** 特判 */
  checker: IoChecker.optional(),
});
/**
 * 环境图：判题服务在沙箱里实际运行 code，记下程序结束时的全部帧（帧名、父帧、绑定、返回值），
 * 和学员填的逐帧比对。每一帧一个用例，全局帧是第 1 个。
 */
const EnvTests = z.object({ kind: z.literal("envdiagram"), code: z.string().min(1).max(20_000) });
/**
 * JUnit 测试（CS61B 的 Java 作业）：classes 是作业起始文件里官方自带的测试类名（不含包名），
 * 按官方题拆开判时可以只挑测试类里的一个方法，写成 类名#方法名（一道官方题 = 一组测试方法）。
 * 判题服务把学员代码和官方测试类一起编译、在沙箱里真跑，一个 @Test 方法算一个用例；
 * 用例数量在判题时才知道，公开版和判题服务拿到的内容一样。
 */
const JUnitTests = z.object({
  kind: z.literal("junit"),
  classes: z.array(z.string().regex(/^[A-Za-z_][A-Za-z0-9_.]*(#[A-Za-z_][A-Za-z0-9_]*)?$/, "测试类名（带包名写全，如 hashmap.TestMyHashMap）；按方法筛写成 类名#方法名").max(100)).min(1).max(10),
});
/**
 * CS61C 的 RISC-V 汇编题：在沙箱里用官方 Venus 模拟器（Java 程序，judge/jars/venus.jar，
 *  61c.8d3e7f0）运行 entry 指定的 .s 文件。entry 是学员要改的文件，或官方测试文件
 * （它 .import 学员的文件，如 lab03 的 ex4_discrete_fn_tester.s）。
 * 通过 = 程序正常结束（退出码 0）且标准输出和期望一致；期望由参考解在沙箱里实跑得出。
 * cc 开启官方调用约定检查器（venus -cc，CS61C lab04 的官方判法）：有调用约定违规时
 * Venus 退出码非 0，官方违规报告进 stderr，判 WA 并把报告带给学员。
 * maxSteps 是 Venus 的步数上限（-ms，官方防死循环的同一机制）：Venus 每步留约 15 KB 状态，
 * 官方默认 50 万步要 3 GB 内存，沙箱会先内存超限；正常实验程序用不到 1000 步，默认 2 万步
 * 余量 20 倍，死循环会以官方的「max allowed steps」报错终止。
 */
const VenusTests = z.object({
  kind: z.literal("venus"),
  entry: relPath,
  cc: z.boolean().default(false),
  output: z.string().max(1_048_576),
  compare: z.enum(["exact", "ci"]).default("exact"),
  maxSteps: z.number().int().min(1_000).max(100_000).default(20_000),
});
/**
 * C 作业的官方测试（CS61C lab02：官方 test_*.c / ex*_test.c 带自己的 main）：
 * 官方测试文件（只读）和学员可改的 .c 文件用 gcc 一起编译运行，cflags 是官方要求的编译选项
 * （如 lab02 ex1 的 -Werror：警告算编译错误）。
 * 通过 = 退出码 0 且每个用例的标准输出和期望一致（期望由参考解实跑得出）。
 * args：程序要带的官方命令行参数（如 snek 官方支持的 --stdin 模式）。
 * compare: "contains"：官方测试是累积式、逐步打印「某某 tests passed」时用——
 * 期望写「通过行」，输出里包含它就算过；前面的测试没过，官方测试就停了，到不了这行。
 */
const CTestCase = IoCase.extend({ args: z.array(z.string().min(1).max(100)).max(10).default([]) });
const CTestTests = z.object({
  kind: z.literal("ctest"),
  testFiles: z.array(relPath).max(10).default([]),
  /** 从编译清单里去掉的文件（如 snek 官方单元测试二进制不含带 main 的 snake.c） */
  exclude: z.array(relPath).max(10).default([]),
  cflags: z.array(z.string().min(1).max(100)).max(20).default([]),
  cases: z.array(CTestCase).min(1).max(200),
  compare: z.enum(["exact", "unordered", "ci", "contains"]).default("exact"),
});
/**
 * 官方测试脚本题（CS61C proj2 CS61Classify：官方 Python 单元测试在沙箱里跑学员的 RISC-V）：
 * command 是官方测试命令（工作目录 /w），venus 填官方框架约定的 venus.jar 路径
 * （如 tools/venus.jar，判题把缓存里的官方 jar 放到那里）。官方测试自己说了算：
 * 退出码 0 算 AC，非 0 算 WA（把官方测试的输出带给学员）；output 可选，写上时还要求
 * 标准输出包含它（官方 unittest 输出带耗时，只能做包含比较）。
 */
const OTestTests = z.object({
  kind: z.literal("otest"),
  command: z.array(z.string().min(1).max(200)).min(1).max(20),
  venus: relPath.optional(),
  output: z.string().max(1_048_576).optional(),
});
export const TestSpec = z.discriminatedUnion("kind", [OkTests, IoTests, EnvTests, JUnitTests, VenusTests, CTestTests, OTestTests]);

/**
 * 预测输出题（wwpd）要学员填的东西，取自官方 ok 测试里加密的用例（ok 的「解锁」）。
 * session：一段交互式会话，每条语句后面是期望显示的若干行，text 是明文（直接给学员看），hash 是加密的（要学员填）；
 * choice：选择题，answer 是正确选项文字加密后的值。加密方式见 judge/harness/ok_judge.py。
 */
const UnlockLine = z.object({ text: z.string().optional(), hash: z.string().regex(/^[0-9a-f]{32}$/).optional() });
const UnlockItem = z.discriminatedUnion("type", [
  z.object({ type: z.literal("session"), steps: z.array(z.object({ code: z.string().max(4000), want: z.array(UnlockLine).max(50) })).min(1).max(60) }),
  z.object({ type: z.literal("choice"), question: z.string().max(4000), choices: z.array(z.string().max(4000)).min(2).max(10), answer: z.string().regex(/^[0-9a-f]{32}$/) }),
]);
export type UnlockItem = z.infer<typeof UnlockItem>;
/** 一道预测输出题里学员要填的空一共有几个（每个加密行一个，每道选择题一个） */
export function unlockBlanks(items: readonly UnlockItem[]): number {
  return items.reduce((n, it) => n + (it.type === "choice" ? 1 : it.steps.reduce((m, s) => m + s.want.filter((w) => w.hash).length, 0)), 0);
}

const ProblemBase = z.object({
  format: z.literal(PROBLEM_FORMAT).default(PROBLEM_FORMAT),
  id,
  title: z.string().min(1).max(80),
  titleEn: z.string().max(80).optional(),
  kind: z.enum(PROBLEM_KINDS),
  /** 允许的语言，第一个是默认 */
  languages: z.array(z.enum(LANGUAGES)).min(1),
  difficulty: z.enum(DIFFICULTIES).optional(),
  /** 原题出处链接（权威真题必写，如 Codeforces 的题目页） */
  source: z.string().url().optional(),
  /** 版权与转载口径（如 CF：非商用、被要求即下架） */
  license: z.string().min(1).max(400).optional(),
  /** 原站的难度值（如 CF rating 800–1600），与 difficulty 档位并存 */
  rating: z.number().int().min(0).max(4000).optional(),
  /** 中文题面（Markdown） */
  statement: z.string().min(1).max(60_000),
  statementEn: z.string().max(60_000).optional(),
  /** 学员能改的文件（相对作业或题目的 files/），其余文件只读 */
  editable: z.array(relPath).max(20),
  /** 打开题目时编辑器定位到的文件和函数 */
  focus: z.object({ file: relPath, symbol: z.string().max(60).optional() }).optional(),
  tests: TestSpec,
  timeMs: z.number().int().min(100).max(MAX_TIME_MS).default(DEFAULT_TIME_MS),
  memoryMb: z.number().int().min(16).max(MAX_MEMORY_MB).default(DEFAULT_MEMORY_MB),
  knowledge: z.array(Knowledge).max(10).default([]),
  /** 预测输出题要学员填的内容（kind 为 wwpd 时必填） */
  unlock: z.array(UnlockItem).max(40).optional(),
  /** 三级提示：方向 → 关键一步 → 伪代码 */
  hints: z.array(z.string().min(1).max(2000)).max(MAX_HINTS).default([]),
  /** 通过后才能看的讲解 */
  explain: z.string().max(20_000).optional(),
  tags: z.array(z.string().min(1).max(20)).max(10).default([]),
});

export const Problem = ProblemBase.refine((p) => p.kind !== "wwpd" || (p.unlock?.length ?? 0) > 0, { message: "预测输出题（wwpd）要有 unlock", path: ["unlock"] }).refine((p) => p.kind === "envdiagram" || p.editable.length > 0, { message: "要写明哪些文件可以改（环境图题除外）", path: ["editable"] }).refine(
  (p) => (p.kind === "envdiagram") === (p.tests.kind === "envdiagram"),
  { message: "环境图题（envdiagram）的 tests 要写成 { kind: \"envdiagram\", code }，反过来也一样", path: ["tests"] },
).refine((p) => p.tests.kind !== "junit" || p.languages.includes("java"), { message: "JUnit 测试的作业要用 Java", path: ["languages"] })
  .refine((p) => p.tests.kind !== "venus" || p.languages.includes("riscv"), { message: "Venus 汇编题的语言要用 riscv", path: ["languages"] })
  .refine((p) => p.tests.kind !== "ctest" || p.languages.includes("c"), { message: "C 官方测试的作业要用 C", path: ["languages"] });

export const Assignment = z
  .object({
    format: z.literal(ASSIGNMENT_FORMAT),
    course: id,
    id,
    title: z.string().min(1).max(80),
    /** 学期，如 sp26 */
    semester: z.string().regex(/^(sp|su|fa)\d{2}$/, "写成 sp26 这样"),
    /** 官方原文地址 */
    source: z.string().url().optional(),
    license: z.string().min(1).max(400),
    /** 题面的语言：zh 是中文（翻译过），en 是英文原文。同一个课程条目有几个版本时，用来标出哪个是中文版 */
    language: z.enum(["zh", "en"]).optional(),
    /** 对应的课程条目 id（课程包里的 item） */
    item: z.string().max(80).optional(),
    /** 进学员仓库的目录，如 lab/lab01 */
    repoDir: relPath,
    /** 中文总说明（Markdown），题目之前显示 */
    intro: z.string().max(60_000).default(""),
    problems: z.array(Problem).min(1).max(60),
  })
  .superRefine((a, ctx) => {
    const seen = new Set<string>();
    a.problems.forEach((p, i) => {
      if (seen.has(p.id)) ctx.addIssue({ code: "custom", path: ["problems", i, "id"], message: `题目编号重复：${p.id}` });
      seen.add(p.id);
    });
  });

export type Problem = z.infer<typeof Problem>;
export type ProblemInput = z.input<typeof Problem>;
export type Assignment = z.infer<typeof Assignment>;
export type TestSpec = z.infer<typeof TestSpec>;

type Parsed<T> = { ok: true; value: T } | { ok: false; errors: string[] };

function issues(error: z.ZodError, what: string): string[] {
  return error.issues.slice(0, 20).map((i) => `${i.path.join(".") || what}：${i.message}`);
}

/**
 * 校验一道题。files 是题目 files/ 目录下实际存在的文件（相对路径）；给了就检查 editable 和 focus 都指向存在的文件。
 */
export function parseProblem(raw: unknown, files?: readonly string[]): Parsed<Problem> {
  const r = Problem.safeParse(raw);
  if (!r.success) return { ok: false, errors: issues(r.error, "题目") };
  const errors = files ? missingFiles(r.data, files, "") : [];
  return errors.length ? { ok: false, errors } : { ok: true, value: r.data };
}

export function parseAssignment(raw: unknown, files?: readonly string[]): Parsed<Assignment> {
  const r = Assignment.safeParse(raw);
  if (!r.success) return { ok: false, errors: issues(r.error, "作业") };
  const errors = files ? r.data.problems.flatMap((p, i) => missingFiles(p, files, `problems.${i}.`)) : [];
  return errors.length ? { ok: false, errors } : { ok: true, value: r.data };
}

function missingFiles(p: Problem, files: readonly string[], prefix: string): string[] {
  const have = new Set(files);
  const errors = p.editable.filter((f) => !have.has(f)).map((f) => `${prefix}editable：起始文件里没有 ${f}`);
  if (p.focus && !have.has(p.focus.file)) errors.push(`${prefix}focus.file：起始文件里没有 ${p.focus.file}`);
  const t = p.tests;
  if (t.kind === "venus" && !have.has(t.entry)) errors.push(`${prefix}tests.entry：起始文件里没有 ${t.entry}`);
  if (t.kind === "ctest") {
    for (const f of t.testFiles ?? []) if (!have.has(f)) errors.push(`${prefix}tests.testFiles：起始文件里没有 ${f}`);
  }
  if (t.kind === "io" && t.checker?.kind === "testlib" && !have.has(t.checker.path)) {
    errors.push(`${prefix}tests.checker.path：起始文件里没有 ${t.checker.path}`);
  }
  return errors;
}

export function problemJsonSchema() {
  return { $id: "https://study.shanmoew-denied.win/schema/problem-v1.json", title: "hiana-problem@1 题目", ...z.toJSONSchema(Problem, { io: "input" }) };
}

export function assignmentJsonSchema() {
  return { $id: "https://study.shanmoew-denied.win/schema/assignment-v1.json", title: "hiana-assignment@1 作业包", ...z.toJSONSchema(Assignment, { io: "input" }) };
}

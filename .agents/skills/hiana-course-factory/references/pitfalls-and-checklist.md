# 踩坑与验收清单（hiana-course-factory）

每条都是本轮实际踩过、或用代码 / 实测确认过的。按阶段分节，出问题先找对应小节。

## §1 多代理与长任务

- **子代理「失败」≠ 没产出**：上游断流（空响应、500）、迭代上限、审批卡死，常发生在文件写完之后。接力法：①按页面 / 题目清单逐个查盘上是否存在、是否过校验；②只把缺的、没过校验的重派；③新任务里写明「已完成的不要碰」。整批重派会覆盖已经对齐的页。
- **要求增量落盘**：每 3–8 页（或每个作业包）落盘并跑一次单页自检；断了按「还缺哪些」续，不从头来。能续原代理就续（上下文还在），不行再开新的。
- **Paseo 权限弹窗卡死**：`create_agent` 不带正确的 `settings.modeId`，子代理第一次写文件就停在审批上。先 `inspect_provider` 查该 provider 的免审批模式 id。
- **子代理会自己上网找料**：素材已在 `.staging/` 时，任务里写「只用本地素材，禁止 web_search」，跑偏立刻纠正。
- **校验报错只看自己名下的 id**：多代理并行时别人的页在半路上，「瞬时不对齐」是常态；隔一会儿重跑。全量测试失败先看失败的是哪门课。
- **`pkill -f 模式` 会杀掉发命令的 shell 自己**（模式串在它自己的命令行里）：写成 `pkill -f "[t]ranslate.py all"`。
- **后台链 `(课A; 课B) && echo done` 只杀父进程**会留下孤儿 python 继续写盘、第二段永不启动：用 `ps --ppid` 找真实 worker。
- **改生成器源码的 heredoc 补丁**：`assert s.count(old) == N` 再 replace，改完 `ast.parse`；否则补丁静默没生效。
- **生成器重跑会清空成果**：build.py 常「删目录里全部 *.md 再重写」，`.en.md` 一起被删；草稿器重跑把已填的 en.json 置回 null。重跑前备份，或让 build.py 接管英文源（放 `scripts/courses/<课>/pages-en/`）。`course.json` 既是输入又是输出，迭代时每次从 `/tmp` 备份恢复再跑。
- **条目 id 是学员进度的键**：重建后条目集合要和旧版一致（diff 为空）。

## §2 三档双语

- **`Path("x.en.md").stem == "x.en"`**：打包脚本写成 `f"{f.stem}{suffix}"` 会产出 `x.en.en.md`，前端认为缺英文。复制用 `f.name`；体检脚本会报 `.en.en.md` 垃圾副本。
- **孤段定位法**：`alignBilingualBlocks(splitMdBlocks(en), splitMdBlocks(zh))` 里 `kind === "pair"` 且一侧为空的行就是孤段；体检脚本打印首个孤段的前 70 字和「仅中 / 仅英」。常见成因：①一侧多了一段解释（cmu10-414 的「本例的 X 恰好对称…」只在中文）；②一侧的「注」引用块没配对（cs61c lec07）；③标题层级不一致导致 LCS 丢锚。修法是**两侧补齐或删掉同一块**，不是改对齐器。
- **计数相等不等于对齐**：段落数碰巧相等时，错位段照样产生孤段。最终判据只有真实对齐器，全量每页跑。
- **块切分的隐形规则**：段落别以 `1. ` / `- ` 开头（会被切成列表）；`<details>` 要整块成对；表格要有 `| --- |` 分隔行；行首 `$$` 开启公式块直到某行以 `$$` 结尾——散文里行内公式折到行首会**吞掉后面整段**（伪数学锚），翻译前先扫 math 块里有没有 `<div`、`<img` 或成串英文虚词。
- **公式里的中文标签**：只允许在 `\text{}` 里；批量前先扫全库（含行内 `$…$`）建 zh→en 映射表，缺一条映射，校验器「公式一致」和「英文零中文」就互相卡死。
- **Python 写 LaTeX 一律 `r'''…'''`**：普通字符串里 `\b`、`\f`、`\t`、`\\` 会被吞成控制字符（如 `\beta` 变 `\x08eta`、`\text`/`\times` 变 `<TAB>ext`/`<TAB>imes`）。写完必扫 `[\x00-\x08\x0b\x0c\x0e-\x1f]` 与 `<TAB>(ext|imes|au|heta|op|o\b)`，以及 JSON 落盘字符串里的字面双反斜杠 LaTeX（`\\frac` 等，源码写 `\\frac` 解析后应为单反斜杠 `\frac`）。
- **`$$` 只能单独成块**：`src/client/markdown.ts` 会把行内 `$$...$$` 当 `displayMode: true` 居中块渲染，破坏段落流；行内公式一律用 `$...$`，独立公式块 `$$` 前后空行；同时禁止保留 Kramdown 的裸 `\(...\)`。
- **散文里别写裸 `$200`**：两个金额会被当成一对行内公式。写成「200 美元」。
- **英文页残留中文只查散文块**：代码 / 公式块里的中文字符串按「两侧逐字相同」合法；页首声明里的「海纳协会」也合法。
- **免责声明关键词是按课写死的**：从别的课抄校验器 / 翻译管线时，中英两个关键词都要换，换完跑一次确认旧报错消失。
- **翻译管线**：不翻的块（code / math / hr / 注释 / 已是目标语言）和要翻的块走同一个队列按原序拼回；行内代码、`$…$`、链接目标换占位符；失败按递增温度重试，4 次不过回退原文并列清单人工补。整页翻译走便宜模型、用后台进程跑，开跑前先发一句话测通路与时延。
- **一页只能有一个 H1**（页标题，渲染时 `dropTitle` 去掉）；一个文件两个 H1 的章，第二个降级。

## §3 OJ 作业包与判题

**沙箱实测（go-judge v1.14.1，2026-12-11 探测）**

| 有 | 没有 |
| --- | --- |
| gcc / g++ 12.2（Debian 12，glibc 2.36），32 线程，pthread、OpenMP（走 ctest cflags）、SSE/AVX | gdb、valgrind、strace、qemu（6.S081 内核实验跑不了，只能自写驱动改编） |
| Python 3.11.2 + 标准库 sqlite3 | numpy、scipy、sympy、pandas、torch（Python 数值题按纯标准库设计） |
| Go 1.19.8（没有 `slices` 包和内建 `min`/`max`，那是 1.21） | — |
| OpenJDK 17 + `judge/jars/`（JUnit 5.9.1、algs4、jh61b、venus.jar） | — |
| node、rustc、ghc、ocaml、lua、ruby、php、fpc、gfortran、nasm、perl、sqlite3 CLI、git、make | — |

重新探测：bun 脚本 import `judge/src/sandbox.ts` 的 `GoJudge`，或直接 `POST 127.0.0.1:5050/run` 跑 `command -v`。偶发 `clone: resource temporarily unavailable` 是瞬时 fork 失败，重试。

**判题方式**

- **`io` 不传 argv**：`IoCase` 只有 input / output / hidden。要命令行参数（`-s 1 -E 1 -t trace1.txt`）、多文件 C、只读驱动、编译参数，一律 `ctest`（用例级 `args`，题级 `cflags`、`testFiles`）。io 的 C++ 固定 `g++ -O2 -std=c++17`。
- **ctest 的 `-lm` 无效**：命令是 `gcc <cflags> -o main <源文件>`，`-lm` 落在源文件之前，链接器不用它。随题编一个 math shim（提供 round / fmin 等）放进 testFiles。
- **gcc 文件级数组大小要常量表达式**：`const unsigned int N = 26; node *table[N];` 直接 CE，起始代码改 `#define N 26` 并在题面注明。
- **期望输出必须在沙箱里生成**：宿主机 gcc 与沙箱对未定义行为、sqlite 对浮点求和结果不同。
- **Venus**：`.s` 注释只能写英文；判题固定 `-ms`（默认 2 万步），否则官方 50 万步上限吃 3GB 内存必 MLE。
- **CE 检查要在运行状态之前**：javac 失败让整条 bash 非零退出，先看 stderr 有没有编译报错，否则 CE 全报成 RE。
- **同一作业包内 starter 文件名必须唯一**：`src/client/ide/Workspace.tsx` 按「整份作业包」持久化代码草稿；若包内多道题共用同一个 `main.py`，学员做第 2 题时会覆盖第 1 题代码。每题应独立命名（如 `hash_object.py`、`tree_parse.py`），体检脚本会对同包多题复用同名可编辑文件告警/拦截。
- **平台上限**：单用例输入 / 输出 ≤ 1 MiB，每题 ≤ 200 用例，提交 ≤ 20 文件 ≤ 256KB。官方 .db 二进制过不了 JSON，做确定性子集导成 SQL 文本。

**隐藏数据**

- **起判题服务必须带 `JUDGE_DATA_DIR=.local/judge-data`**。文件名 `<课>__<包>__<题>.json`（题号里的 `/` 换 `__`），内容 `{ id, tests }`，tests 整体覆盖公开版。
- **公开包的隐藏用例 `output` 必须空**。体检脚本把「隐藏用例带了与公开用例不同的期望」记为泄漏（与公开用例相同的通过行，如 `ALL TESTS PASSED`，不算）。
- **半占位的坑**（读 `judge/src/problems.ts` 确认）：判题数据文件缺失时，只有 input 和 output **都空**的占位会让判题服务报错；只空了 output（input 还在，如 cs336 的写法）**不报错**，直接拿空输出比，参考解反而 WA。所以半占位的题必须有 judge-data 文件，体检脚本按 ERR 查。
- **fill 脚本「跑完了」不可信**：实见过只把期望写进 judge-data、从不回写公开包，退出码 0。回填后核对「公开用例 output 非空」。体检脚本只在**某题全部公开用例都为空**时报 ERR（个别空输出可能是正确答案，如「不是系统调用的行 → 不输出」）。
- **参考解**只放 `.staging/<课>-refs/<包>/`；体检脚本对 `files/` 下名为 ref / solution / answer 的文件报 WARN。

**验证脚本**

- 喂给 `judge()` 的题目必须是 zod 解析过的：裸 JSON 缺 `exclude` 这类默认字段，`judgeCtest` 直接 TypeError。judge-data 覆盖进来的 tests 也要先 `TestSpec.safeParse`。最省事：`loadProblems(仓库根).getWithTests("课/包/题")`。
- `parseAssignment(raw, files)` 的 files 必须是 `files/` 目录的**递归相对路径清单**；传空数组会把每题 editable 报成「起始文件里没有 X」——是传参错，不是包坏了。
- AC 喂 `.staging` 参考解；WA 喂仓库骨架（必然判错，不用专门写错解）；并发题骨架设计成「能编译能运行但输出空」，不赌竞态。
- 浮点输出用 `checker: { kind: "float", epsilon }`；迭代类数值题做扰动对拍（换迭代次数、换求和顺序，差 > 1e-6 就换数据）。

**id 规则**（读 schema 确认）：课程 slug、条目 id、页面 id、**练手题 id** 只许 `[a-z0-9-]`（下划线直接被 `CoursePackage.parse` 打回）；考核 id 同样不许下划线；作业包 id 和 OJ 题 id 允许下划线，但为了统一也别用。`semester` 必须是 `sp26` / `fa25` 这样。

## §4 考核

- **`ExamEntry` 按 `course` + `item` 双键过滤**（`src/client/components/ExamEntry.tsx`）：以前只按 item 过滤，`exam-final` 这种通用 id 在多门课之间串台。所以考核 JSON 的 `course` 必须精确等于课程 slug。
- 考核用 `choices`，练手题用 `options`；考核多选是 `type: "multi"` + `answers`，练手题多选是 `type: "choice"` + `answer` 数组。生成后立刻冒烟一次 `Exam.parse`。
- 新增考核要同时改 `src/worker/examData.ts`（import + `ALL_EXAMS`）和 `tests/exams.test.ts` 的 `EXAMS.size`，体检脚本会核对三者一致。
- **单选答案不能扎堆**：`ExamPage.tsx` 与 `Practice.tsx` 目前按 JSON 原序渲染选项。批产课程极易把正确项全放下标 0（选 A 得 2/3 分）。出完卷必须检定：≥ 3 选项单选（题量 ≥ 6）至少覆盖 3 个不同位置、单位置占比 ≤ 45%；且 `explain` 应直接复述正确含义而非写死「选 A / 选项 B」，方便安全打乱。`ExamPage.tsx` 已支持含 `$`/`\(`/`` ` `` 的选项走 `<Md />` KaTeX 渲染。
- 填空按 `normalizeText` 精确匹配（去首尾空白、合并空白、大小写敏感、不懂数学等价），`accept` 要穷举写法。
- SymPy：负底分数次幂走复分支，实立方根用 `sp.real_root`；别按下标取 `solve()` 结果，代回验证；定积分用 `mpmath.quad` 数值比；带分数次幂的符号加 `positive=True`。

## §5 官方素材获取

- **Next.js / Nextra 站**（如 jyywiki.cn）：curl 拿到的是空壳，内容在页面 HTML 的 `__NEXT_DATA__` 脚本里——讲义页是 `props.pageProps.rawSource`（幻灯片 HTML），实验页是 `props.pageProps.source.compiledSource`（编译后的 MDX，要用桩 JSX 还原成文本）。见 `scripts/courses/njuos/fetch.sh`。
- **Type 3 字体 PDF**：pdftotext 整本输出乱码，任何参数都救不了。`pdftoppm -png -r 300` 整页渲染 + RapidOCR 整页识别；只取散文，公式从中文页逐字复制，不用 OCR 结果。先 `pdftotext -l 1` 看头几行再选路线。
- **大文件走代理会中途断流**：`curl -C -` 循环续传，直到字节数等于官方大小。
- **B 站**：站内搜索对 curl 是 JS 挑战，用搜索引擎找合集；`api.bilibili.com/x/player/pagelist?bvid=` 取分 P，带浏览器 UA + Referer；整季「合集」是每讲一个独立 BV，用 `seasons_archives_list` 枚举。分 P 号和讲次会错位，按日期对。
- **MIT OCW**：课程包 zip 的真实文件名从 `/download/` 页取；逐讲 YouTube id 在 `resources/<rid>/data.json` 的 `video_metadata.youtube_id`；clip 页挂的 PDF 是转录稿不是讲义。
- **伯克利**：旧学期站常被挪到 CAS 认证后，先验可达再定学期；资源链接从缓存的课表 HTML 取真实 href，别按命名规律猜。
- **官方「测试是真测试」要验证**：CS61B 多个学期的本地测试全是注释模板，真判分在 Gradescope。`grep -c '^[[:space:]]*@Test'` 数一下。

## §6 多模型用户视角 Review 提示词模板

派给与产课模型**不同家族**的代理，一门课一个，只读：

```text
你是一名零基础的大一学生，只用海纳学习平台自学 <课程全称>（slug: <slug>）。仓库在 <路径>，只读，不改任何文件。
按课程顺序走一遍：content/courses/<slug>/course.json 的条目 → 每页 <页>.md 与 <页>.en.md →
content/oj/assignments/<slug>/ 的作业包 → content/exams/<slug>-*.json。逐条回答，每条给「文件:行」证据：
1. 能不能自己走通：学习指南（首条目 guide）有没有讲清学期、顺序、怎么交作业、外链打不开怎么办？哪一步会卡住、缺什么先修？
2. 零纯外链：有没有必学条目只给一个外部链接、站内什么都没有？
3. OJ 接入：每个作业条目有没有作业包？题面能不能看懂、样例对不对（手算一个样例核对）？
4. 双语匹配：抽 5 页切到对照模式，英文和中文是不是同一段的意思？有没有某段只有一种语言、翻译明显错误或漏译？
5. 官方参考：讲义 / 题目是不是来自写明的官方学期材料？有没有自编内容冒充官方、虚构的视频链接或 BV 号？
6. 考核：题目和课程内容对得上吗？抽 3 题自己做，答案和标准答案一致吗？
输出：按严重程度排序的问题清单（阻断 / 严重 / 一般），每条「位置 + 现象 + 建议修法」。不要写赞美，不要复述课程内容。
```

收到 Review 后：承重问题（泄漏、判题错、整页错位、虚构链接）协调者自己复验，再交原产课代理实修；修完重跑体检脚本。

## §7 验收清单（逐课，全部打勾才交付）

- [ ] 体检脚本 `--only <课>`：0 ERR；WARN 逐条处理或写进交付说明
- [ ] 首条目 `guide`；每个必学条目有站内页面 / 练习 / 作业包 / 考核之一
- [ ] 每页 `.md` + `.en.md` 齐，真实对齐器 0 孤段，代码 / 公式块两侧逐字相同，页首有声明
- [ ] 全课 MD 与 JSON 无非法控制字符（`\x08`/`\t` 吞公式）、无双反斜杠 LaTeX（`\\frac`）、无行内 `$$...$$` 或裸 `\(...\)`
- [ ] 视频是真实可播的 B 站 / YouTube（API 验过），没有编造的 BV
- [ ] 每道官方编程题是 OJ 题，原语言判；同作业包内各题 starter 文件名唯一不覆盖；`verify_assignments.ts` 参考解全 AC、骨架全非 AC
- [ ] 隐藏用例只在 `.local/judge-data/`，公开包里是空占位；参考解只在 `.staging/<课>-refs/`
- [ ] 考核：`Exam.parse` 过，`course` / `item` 对得上，数值题验算脚本过，答案键自答满分，单选分布均衡（≥ 3 位置、单位置 ≤ 45%）且解析不写死选项字母
- [ ] 协调者已接线：`order.json`、`examData.ts`、`tests/exams.test.ts`、`docs/learning.md`
- [ ] 不同模型家族的用户视角 Review 做过，问题已实修并复验
- [ ] `npm run build` / `npx tsc --noEmit -p .` / `npx -y bun@1.4.4 test` 三道门禁全绿
- [ ] 无头 Chromium 截图：课程页、讲义三档、作业台提交、考核入口；桌面、手机、深色
- [ ] 交付汇报给实际数字；没验证的明说；没有负责人同意不 commit / push / deploy

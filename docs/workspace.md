# 分支：做题与仓库（做题界面、判题服务、Forgejo 仓库、VSCode 插件、热力图、卡点看板）

> 架构位置：底座的一部分，学习线和刷题线共用（总图见根目录 `README.md`）。
> 最后整理：2026-12-06。改这份文档时在文末「变更记录」加一行，不另起新文件。

## 1. 定位与边界

一套做题界面 + 一套服务器判题，课程作业和刷题共用；一切回到仓库：学员做的东西最后都在自己的 Forgejo 仓库里。平台是「本地的 GitHub」，要工业化、不像玩具。题目内容归学习线（`learning.md`）和刷题线（`practice.md`），AI 助教在 `ai.md`，判题服务和 Forgejo 的部署在 `deploy.md`。

## 2. 负责人的决定

| 日期 | 决定 |
| --- | --- |
| 11-26 | 做题界面在平台里，要像真正的 OJ 和 IDE，有 coding 感，不能做成玩具 |
| 11-26 | 仓库用学校服务器上的 Forgejo；一切回到仓库 |
| 11-26 | 判题做成可替换的后端；Hydro 先不讨论 |
| 11-28 | VSCode 插件第二版：看到自己所有仓库、一键下载、代码能在服务器上运行；一键装本机环境以后再做 |
| 11-28 | 仓库账号名用用户名 |
| 11-30 | 卡点看板保留现在的样子，以后再完善 |
| 12-02 | 判题必须有真正的服务器（Worker 跑不了判题）；学员仓库公开没关系 |
| 12-06 | **学员仓库只收通过（AC）的代码**；没通过的只留在平台的提交记录里 |
| 12-06 | **热力图就是往协会 Forgejo 仓库提交的热力图**；WakaTime 删掉 |
| 12-06 | 设置页里的外部平台（GitHub、力扣、墨墨等）**暂时不动**，保持现状，不再列为待定 |
| 12-06 | 网站等判题的超时适当放大，不做异步判题 |
| 12-06 | 管理员能查看任何学员的仓库；以后办比赛用 Hydro |

已作废：10-29「热力图 = 协会学习时长 + 其他平台记录」。

## 3. 已有功能

| 功能 | 说明 | 代码 |
| --- | --- | --- |
| 做题界面 | 左边题目（题面、示例、约束、知识点、提交记录、AI 助教）；右上 Monaco 编辑器（多文件标签、本地打包、Python / C / C++ / Java / SQL / Scheme 高亮）；右下终端与结果；面板可拖拽、布局按人记住；Ctrl+Enter 运行、Ctrl+Shift+Enter 提交；默认深色（可关）；手机宽度上下排列 | `src/client/ide/`（`Workspace.tsx`、`ide.css`、`ideTheme.ts`） |
| 判题结果 | AC、WA、TLE、MLE、RE、CE；用时、内存；第一个失败的公开用例的输入、期望、实际；隐藏用例只说第几个没过；提交记录只本人和管理员可见 | `src/shared/judge.ts`、`src/worker/api/oj.ts` |
| 判题服务 | bun 服务 + go-judge 沙箱；题目从构建产物读取；学员文件只覆盖「可改」文件；输出截断 64 KB；日志不记学员代码；并发 4、先来先判；题型：标准输入输出、ok（CS61A）、JUnit（CS61B，可按测试方法筛）、ctest（CS61C 的 C 官方测试，官方 test 文件和学员代码一起编译）、Venus（CS61C 的 RISC-V 汇编，官方模拟器 + 官方调用约定检查器 `-cc`）、环境图跟踪、`/v1/exec` 任意运行 | `judge/`（`judge.ts`、`sandbox.ts`、`server.ts`、`harness/`） |
| 平台接口 | 运行每人每分钟 20 次、任意运行 10 次；请求体上限 256 KB；判题服务不可用回 503 和中文提示；等判题 5 分钟（12-06 从 120 秒放大） | `src/worker/api/oj.ts` |
| Forgejo 仓库 | 第一次需要时自动建账号和仓库；**只收 AC**：作业第一次通过时先提交官方起始代码，再提交学员代码到 `<用户>/<课程>`，刷题 AC 写 `<用户>/oj-practice`；没通过的只留在平台提交记录里；多文件一次提交、作者显示为学员；写不进去进重试队列 | `src/worker/forgejo.ts`、`deploy/forgejo/` |
| 平台内仓库页 | 文件树、历史、改动对比、README、可见性；数据从 Forgejo 接口读，平台不另存 | `pages/Repos.tsx` |
| VSCode 插件 0.2.0 | 平台令牌一键登录（可撤销）、看到自己所有仓库、下载更新、服务器运行；退出登录时删掉本机的 Git 凭据文件 | `vscode/` |
| 热力图 | 个人主页的贡献图读 Forgejo 的提交热力图（仓库服务不可用时退回站内学习记录，接口带 `contributionSource`）；设置页的热力图还合并协会学习时长、站内学习和外部平台（GitHub、力扣、Codeforces、AtCoder、墨墨、不背单词、多邻国；WakaTime 已删） | `src/worker/api/profile.ts`、`src/worker/heatmap/` |
| 卡点看板 | 后台按作业 / 刷题两栏：开始和全部通过的人数、通过率、平均尝试、卡住人数、最常见的失败用例、卡住的同学名单 | `src/shared/ojBoard.ts`、`api/ojBoard.ts` |

## 4. 规划功能

| 功能 | 说明 | 计划 |
| --- | --- | --- |
| 安全修复 | 见第 7 节「评审遗留」：隐藏用例不回传报错、插件改用只授权 Git 的令牌、文件名校验 `..`、沙箱请求超时、go-judge 固定版本并开令牌 | 合并大 PR 前 |
| 求助入口 | 做题界面加「向同学和管理员提问」，预填题号和最近一次判题结果（钉子要能定位到题目） | 评审遗留第二批，先出方案 |
| AC 之后 | 刷题 AC 后推下一题，并告诉学员「代码已进你的仓库」 | 随 `practice.md` 10.4 |
| 管理员看仓库 | 管理员能查看任何学员的仓库 | 阶段 B-7 |
| 一键镜像到 GitHub | 现在只有说明，没有按钮 | 阶段 B-7 |
| 工具栏和状态栏 | 「本次改动」「在 VSCode 中打开」、状态栏、命令面板 | 阶段 B-7 |
| 比力扣多一步 | 最小反例、复杂度判定、失败链回讲义、提示跟着失败的测试点走、通过后的代码评审 | 以后 |
| 判题扩语言 | Rust、TypeScript（特判、实数误差、输出上限已在刷题线 10.2 做完） | `practice.md` 10.5 |
| 出题材料私有 | 隐藏测试、错解、评分要点放开发者私有仓库，判题服务从那里读；判题服务按需加载题目，上新题不用重启 | 阶段 E-6 |
| 比赛 | 以后办比赛另搭 Hydro | 以后单开 |
| 插件 | Windows、Mac 实机测试；侧栏外观 | 以后 |

## 5. 待定、AI 自定待复核

- AI 自定：卡点看板把管理员自己的做题记录也算进去。
- 技术风险：ok 题的判题脚本和学员代码在同一个 Python 进程里，理论上能被篡改；正式比赛不用这种题型。多文件 C / C++ / Java 输入输出题判不了（只编译单 main）。
- AI 自定（2026-12-24，待复核）：这台设备没有草稿、以前提交过的题，自动载入最近一次提交的代码并提示；点过「恢复初始代码」的不再自动载入。预测输出题、环境图题的作答不在此列（提交记录里没有存作答）。

## 6. 代码备忘与坑

- 题目源文件在 `content/oj/`，构建时全部校验，不合法就构建失败；限制默认 2 秒、256 MB。
- JUnit：`TestSpec` 的 `{ kind: "junit", classes: [...] }`；`classes` 里可以写 `类名#方法名` 只跑官方测试类里的一个 `@Test`（一道官方题 = 一组测试方法，拆开判）；`judge/harness/HianaJUnitRunner.java` 用 JUnit Platform Launcher 逐类（或逐方法）跑，一个 `@Test` 一个用例，按 `@@HIANA_RESULT@@<nonce>` 回 JSON；依赖 jar 在 `judge/jars/`（16 个官方依赖），第一次判时经 go-judge 的 `/file` 传进缓存——**`/file` 只收 multipart**；先看 stderr 有没有 `error:` 再看运行状态，反了会把 CE 报成 RE；JUnit 5.9.1 的 `TestExecutionListener` 在 `org.junit.platform.launcher` 包，用 `LauncherFactory.create()`。
- ctest（CS61C 的 C 官方测试）：`{ kind: "ctest", testFiles, cflags, cases }`——学员可改的 `.c` 和只读的官方测试文件（自带 `main`）一次 `gcc` 编译，通过 = 退出码 0 且每个用例的标准输出和期望一致；官方测试的非零返回算 WA，段错误 / assert 中止算 RE，`cflags` 可以加 `-Werror`（警告即错误）。期望输出由参考解实跑得出。多文件 C 的 io 题仍判不了（只编译单 main），要多文件就用 ctest。
- Venus（CS61C 的 RISC-V 汇编）：`{ kind: "venus", entry, cc?, output, maxSteps }`——在沙箱里跑官方 Venus 模拟器（`judge/jars/venus.jar`，kvakil/venus 的 CS61C 构建 61c.8d3e7f0，GPL-3.0，第一次判题时传进文件缓存），程序正常结束（退出码 0）且标准输出和期望一致算 AC。`cc: true` 开官方调用约定检查器（lab04 的官方判法）：违规时 Venus 退出码非 0、官方违规报告在 stderr，判 WA。退出码 255 的三种情况：汇编错误（`Could not assemble program`）算 CE、`[CC Violation]` 算 WA、其余（模拟器错误、超过步数上限）算 RE。
- Venus 的坑：①**`.s` 文件里注释只能写英文**，非 ASCII 字符汇编器直接报错；②官方默认步数上限 50 万步，Venus 每步留约 15 KB 状态（约 3 GB 内存），沙箱会先内存超限——判题固定传 `-ms maxSteps`（默认 2 万步，正常实验程序不到 1000 步），死循环会以官方的「max allowed steps」报错终止；③`.import` 按被导入文件所在目录解析，官方 tester 能直接 `.import` 学员文件。
- ok 题：setup / teardown 只执行不比对；期望输出是整段 Traceback、没有期望输出、`# choice:` 注释、`DEBUG:` 行都有处理；别的题文件有语法错误不连累这道题。
- 环境图的执行数据由判题服务在沙箱里跑出（记录每一步的帧）。
- Cats、Ants 的图形界面改成浏览器 Pyodide 运行（`ide/pyRunner.ts`），文件没变时 Python 状态保留。
- 判题服务启动时一次性加载题库，上新题要重启；io 题的完整测试数据按需从 `JUDGE_DATA_DIR` 读（`practice.md` 第 7 节）。
- 判题三件（刷题线 10.2）：`tests.checker` 写 `{ kind: "testlib", path: "checker 源文件" }` 时用题目自带的 testlib checker（`judge/harness/testlib.h`，编译一次缓存）；**checker 的退出码是协议信号**，0 = AC、1 / 2 = WA、3 且带 FAIL = 判题系统错误，不能沿用学员程序「非零即 RE」的判法；checker 必须用 testlib 自己的流（`ans` / `ouf`）读文件，用 `ifstream` 绕过会在退出时被判 `_pe`。`{ kind: "float", epsilon }` 按容差比较数字（默认 1e-6），非数字 token 严格比较。输出上限 `MAX_OUTPUT_BYTES` = 1 MiB。
- `a || b ?? c` 是语法错误（`||` 和 `??` 不能混用）：tsc 不报，bun 运行时才炸，判题服务直接起不来。

## 7. 判题服务手册（原 `judge/README.md`）

**组成**
- `judge/sandbox/`：沙箱镜像，开源 go-judge（Hydro 底下用的同一个）加 Python 3.11、gcc、g++、Java 17、SQLite；每次运行在独立的 Linux 命名空间里，没有网络，限 CPU 时间、内存、进程数。
- `judge/src/server.ts`：服务入口；`judge.ts` 编译、运行、比对，返回 OJ 式结果（格式在 `src/shared/judge.ts`）；`sandbox.ts` 调 go-judge；`problems.ts` 读题；`languages.ts` 语言表；`exec.ts` 任意运行。
- `judge/harness/ok_judge.py`：在沙箱里跑 CS61A 官方 ok 测试（doctest 和加密的期望输出），不需要 ok 客户端，也不需要参考答案；`HianaJUnitRunner.java` 跑 JUnit；`testlib.h` 特判。RISC-V 汇编题不进 harness，直接跑官方 Venus 模拟器（`judge/jars/venus.jar`）；C 官方测试题（ctest）用 gcc 编译运行，无 harness。

**本机运行**
```bash
docker compose -f judge/docker-compose.yml up -d     # 沙箱，只监听 127.0.0.1:5050
JUDGE_TOKEN=至少16个字符的随机串 JUDGE_DATA_DIR=.local/judge-data npx -y bun@1.4.4 judge/src/server.ts   # 127.0.0.1:8790
```
网站这边在 `.dev.vars` 写 `JUDGE_URL=http://127.0.0.1:8790` 和同一个 `JUDGE_TOKEN`。

环境变量：`JUDGE_TOKEN`（必填）、`PORT`（默认 8790）、`HOST`（默认 127.0.0.1）、`SANDBOX_URL`（默认 http://127.0.0.1:5050）、`JUDGE_CONCURRENCY`（同时判几份，默认 4）、`JUDGE_DATA_DIR`（完整测试数据目录；没有它判不了含隐藏用例的 io 题）。

**接口**

| 接口 | 说明 |
| --- | --- |
| `GET /v1/health` | 服务和沙箱是否正常，不要令牌 |
| `POST /v1/run` | 只跑公开用例；io 题可带 `stdin`，只运行不判对错 |
| `POST /v1/submit` | 跑全部用例（隐藏用例只返回序号和结果） |
| `POST /v1/exec` | 任意运行（VSCode 插件「在服务器上运行」用） |

请求体 `{ problem, language, files: { 路径: 内容 }, stdin? }`。作业题编号 `<课程>/<作业>/<题目>`，刷题题编号 `<题目>`。学员只能覆盖题目里标了可改的文件。

**测试**：`tests/judge.test.ts`；判题部分要本机起了沙箱才跑，没起就跳过。

**换成 Hydro**：只要换掉 `judge/src/judge.ts` 这一层，接口不变。

## 8. VSCode 插件（`vscode/`）

学员看到的说明在 `vscode/README.md`（打包进插件，在 VSCode 的插件详情页显示，属于产品文案，不是开发文档）。要点：
- 侧栏 HIANA → 登录（浏览器确认页核对确认码后「允许」）→「我的仓库」点一下下载，默认放「文档/HIANA」；Git 用户名密码由插件处理。
- 「在服务器上运行」：把当前文件和同目录同类文件发到 `/v1/exec`；输入取同名 `.in` 或 `input.txt`；每次 5 秒、256 MB、每分钟 10 次。「运行公开测试」不留记录；「提交到 OJ」先推送到仓库再判题。
- 预测输出、环境图题只能在网页作业台做。插件令牌只能看仓库、运行、提交；改平台密码后全部令牌失效。
- 构建：`scripts/vsix.mjs` 打 `.vsix`，网站「我的仓库」页下载；类型声明是自写的 `vscode/src/node.d.ts`，用到新的 Node 函数要先在里面声明。

## 9. 评审遗留（12-02 评审，行号以当天代码为准，改前先核对）

**第一批（合并大 PR 前修）**
- [x] P1-4 等判题 120 秒 → 5 分钟（12-06）。
- [x] P1-6 一半：插件退出登录时删本机 Git 凭据文件（12-06）。
- [ ] P1-6 另一半：插件现在拿的是学员 Forgejo 账号本体密码（`vscode/src/extension.ts` 写 `globalStorage/git-credentials`，`src/worker/api/repos.ts`），改成只授权 Git 的令牌。
- [x] P1-3 （已修，12-25 核对：`judge.ts` 两处组结果都对隐藏用例去掉 `message`）隐藏用例的报错（stderr）原样返回（`judge/src/judge.ts` 组 `CaseResult` 处 `message: out.stderr.slice(-4000)`），能靠「把输入打印到 stderr 再抛异常」逐个套出隐藏输入；改成隐藏用例统一裁掉 `message`。测试数据移出公开仓库后这是仅存的泄漏通道。
- [x] P1-8 （已修，12-25 核对：zod 只在按需加载的 `package` 分块里，导入课程包时才下载）zod（约 236 KB）打进做题和题库的公共块：`src/shared/judge.ts`、`ojBank.ts` 顶部引了 zod，客户端只用常量和纯函数；照 `src/shared/light.ts` 的做法把 `VERDICT_TEXT`、`DIFFICULTY_TEXT`、`filterProblems` 等拆到不带 zod 的模块。

**第二批（P2）**
- [x] `JudgeRequest` 的文件键和 `ExecRequest` 用同一套路径校验（12-25）。
- [x] 判题服务对沙箱的 fetch 有超时；`Bun.serve` 有兜底 `error`（12-25）。
- （令牌已支持，设 `SANDBOX_TOKEN`；镜像版本还没核对）go-judge 镜像用 `latest`、没开 `-auth-token`（现在靠只听本机兜底，接隧道后是裸露的）。
- [x] （已有：`MAX_QUEUE`、提交优先、取消即出队）队列没有优先级和上限，`/v1/run` 对游客开放（每分钟 20 次）会挤占提交。
- 多文件 C / C++ / Java io 题判不了（只编译单个 main；`exec.ts` 却处理了子目录）。
- ok 题整题 CPU 预算固定 5 × `timeMs`，用例多的作业会误判 TLE 且不指明哪条。
- [x] （12-25）插件 submit 的 pull 认证失败时不换凭据重试（clone、update 都有）；插件体积限制按 UTF-16 字符数算而不是字节（中文多的文件误报）。
- [x] （12-25：试满 8 次后改成每天试一次，旧的死信自动拉回来）Forgejo 重试队列的死信（`next_at = MAX_SAFE_INTEGER`）永久滞留，后台看不到。
- [x] （12-25：总共最多等 12 秒，超过就入队）提交时在同一个请求里串行同步 Forgejo，慢隧道下会转圈几分钟；改成给总时间预算后入队。
- 做题工具栏缺「本次改动」「在 VSCode 中打开」；平台内没有「OJ 出题」入口（出题要改仓库重新部署）。
- 项目闯关（textarea + Pyodide）和统一做题界面（Monaco + go-judge）两套界面并存，闯关没有 AI 求助。
- `ide/Workspace.tsx` 849 行 17 个 useState；`pages/Repos.tsx` 961 行，`useIdeShell` / `TopBar` 被做题页共用，耦合；Repos 后退回白屏重载（裸 fetch 绕过 `useApi`）；OjBank / OjWorkspace 的加载和报错是全站唯一不用 `ErrorBox` / `Skeleton` 的地方。

## 变更记录

| 日期 | 改了什么 |
| --- | --- |
| 2026-12-24 | 做题页：返回按钮、换设备自动载入上次提交（`GET /api/oj/submissions` 加可选参数 `prefix`）、题面语言按钮有选中态；AI 未开放时的提示不再写配置项名称 |
| 2026-12-25 | 评审第二批修了 6 条（见清单里打勾的）；插件改动只过了类型检查和构建，没在 VSCode 里实测 |
| 2026-12-07 | 统一判题设计（负责人 12-07 指令，三门课向 CS61A lab01 样板对齐）：①JUnit 判题支持 `类名#方法名` 按官方测试方法筛（`HianaJUnitRunner.java` 用 `selectMethod`，schema 只做加法）；②新增判题方式 ctest（C 官方测试：学员代码 + 官方 test 文件一起 gcc 编译运行）和 venus（RISC-V 汇编：官方 Venus 模拟器，`judge/jars/venus.jar` 11.5 MB 进仓库，含官方调用约定检查器 `-cc`），语言表加 `riscv`；③判题数据缺失的防呆从 io 扩到 ctest。配套见 `learning.md` 变更记录 |
| 2026-12-06 | 并入 `judge/README.md`（第 7 节）、插件说明要点（第 8 节）、故事 11.1 里属于本分支的评审遗留（第 9 节）、刷题线 10.2 的判题三件；记下「外部平台暂不动」 |
| 2026-12-06 | 实现：学员仓库只收 AC；主页贡献图读 Forgejo；删 WakaTime；判题等待放大到 5 分钟；插件退出删凭据 |
| 2026-12-06 | 新建：合并原 `hiana-oj-v2.md` 第 3、4、14 节，`platform-v2.md` 第 4、5 节，`code-notes.md` 的 JUnit 判题，故事 1.x–2.x、6.2 的要点，以及 12-06 的决定 |

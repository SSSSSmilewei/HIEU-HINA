# 分支：刷题线（权威真题题库、知识点模块、探险模式）

> 架构位置：三条功能线之一（总图见根目录 `README.md`）。和学习线内容互不引用；做题界面、判题、仓库用底座的「做题与仓库」（`workspace.md`）。
> 最后整理：2026-12-06。改这份文档时在文末「变更记录」加一行，不另起新文件。

## 1. 定位与边界

- 刷题区是一条独立的训练线：入口、数据、内容与学习线互不引用；知识点卡链 OI Wiki，不链站内课程。
- 用户：会 C 语言语法的在校学生，进来就是刷 C 算法题；定位 just for fun，上限目标蓝桥国赛（不是起点）。
- 题池起步难度：CF 800–1600、AtCoder ABC A–C、CSES 入门章节，跑顺后再往上扩。
- 「AI 自编题一道不留」只指刷题区；课程考试、作业包里的题不受影响（本来就是官方来源）。
- 蓝桥考点（枚举、模拟、前缀和、二分、贪心、DP、搜索、图论、数论）体现在模块组织里，OI Wiki 目录是它的超集。

## 2. 负责人的决定

| # | 日期 | 决定 |
| --- | --- | --- |
| 22 | 12-03 | OJ 纯粹为题目训练而生，与学习线**完全分开**，两边内容不互相引用 |
| 23 | 12-03 | 用户是会 C 语法的在校学生；just for fun，上限蓝桥国赛 |
| 24 | 12-03 | 只要权威真题：AtCoder、CSES、Codeforces；**AI 自编题全部下架，一道不留** |
| 25 | 12-03 | 题库像力扣：大而平的题池，标签、难度、通过率、状态筛选 |
| 26 | 12-03 | 按知识点（数据结构 / 算法模块）分类，模块内难度层层累积；知识点卡接 OI Wiki |
| 27 | 12-03 | 力扣探险模式：知识点卡 → 例题 → 题组 → 通关；和学习线的路径页视觉呼应，数据与入口独立 |
| 28 | 12-03 | C 排第一且默认；四语言起步，Rust / TypeScript 随时可加 |
| 30 | 12-03 | 力扣、洛谷、蓝桥真题一律不搬（禁止转载 / 需付费 / 无许可），题单放外链。**洛谷例外（12-06）**：题面翻译校内直搬 + 标注（见第 6 节） |
| 31 | 12-05 | 三个数据源 **Codeforces 先行**，AtCoder、CSES 随后 |
| 33 | 12-05 | 判题三缺口（特判、实数误差、输出上限）并入数据管道一起做 |
| 34 | 12-05 | 校赛题**完全删除**：不放校赛题库；内部比赛用题另行安排，不进公开题池 |
| 35 | 12-06 | AtCoder（ABC A–C）、CSES 随 CF 之后继续导入 |
| 36 | 12-06 | 题面翻译：先找许可干净的现成翻译包；找不到就用便宜模型批量机翻，标「机器翻译」（修订第 29、32 条） |
| 37 | 12-06 | 题目分类和探险模式继续推进，直接开工 |
| — | 12-06 | 谁都能做题，**排行只算校内账号**；游客能做题但不存记录 |
| — | 12-06 | 以后办比赛另搭 Hydro（单开） |

已作废：第 29 条「找现成汉化、找不到不自译」、第 32 条「先不翻译」（都被第 36 条取代）。

第 36 条的边界：抓取自洛谷等社区的翻译许可不明，不用；机翻保留代码块、公式和数据范围；原文进 `statementEn`、中文进 `statement`（站内已有的双语字段），每题标「机器翻译」。

## 3. 已有功能

| 功能 | 说明 | 代码 / 数据 |
| --- | --- | --- |
| 清场 | 14 道 AI 自编题、「入门」「基础算法」两个题单、`scripts/oj/bank.py` 全部移除（12-03） | — |
| 题库 | **490 道 Codeforces 真题**（rating 800–1600）；每题中文题面（英文原文在 `statementEn`）、原题链接、版权口径、rating、四语言起始文件，`languages: ['c','cpp','java','python']`（C 默认）；难度映射 800–1000 easy、1100–1300 medium、1400–1600 hard。**评审后两次收缩**：21 道「大小写任意」题判题改 `compare: "ci"`；26 道「答案任意」题下架（`excluded.json`，归档 `.staging/attic-problems/cf/`）。已知特点：官方测试完整的题里 483/490 输入都短（≤400 字符），缺「大输入、高效算法」题，等 CSES 补 | `content/oj/problems/cf-<场次><题号>/` |
| 题库页 | `/oj`：标签、难度、通过率、状态筛选；做题页 meta 行显示「原题链接」（悬停看版权口径） | `src/client/pages/OjBank.tsx`、`src/shared/ojBank.ts` |
| 测试数据不进公开仓库 | 公开 `problem.json` 只留和题面样例一致的公开用例，其余是空占位（输入输出空串、hidden）；完整数据 490 份在判题数据目录（本机 `.local/judge-data/`，不进 git，备份 `~/1_Shanmoew/600_Coding/judge-data-backup-2026-12-06.tar.gz`）；全量扫描含隐藏答案的 0 个；隐藏用例的报错内容一律不返回（防偷看，测试锁住） | `judge/src/problems.ts` |
| 判题三件 | testlib 特判、实数误差比较、输出上限 1 MiB（细节在 `workspace.md`） | `judge/` |
| 验证链 | 490 题各用数据集自带的人类 AC 提交实跑，490/490 AC；抽错解 29/29 WA（含 21 道 ci 题 AC 复验 + 小写解实测）；Python 解只有 3 题有存货、实测 3/3 AC、C 实交 1 题 AC，其他题型 C/Python 覆盖不到 | `scripts/oj/codeforces.py --verify / --wa` |
| AtCoder 题库 | **356 道 ABC A–C**（2026-12-18 接入 kenkoooo `problem-models.json` 校准等效 CF Rating：500–1400，映射 easy 316 / medium 36 / hard 4，并批量补齐 356+3 题标准英文标签）：生成测试并入隐藏用例（去重、截 200；补齐 `abc146a`/`166a`/`173b` 隐藏用例），**双解对拍**验证 356/356 AC、抽错解 30/30 WA；实数题 7 道打 float 容差特判（`FLOAT_CHECKER`），生成器格式多解的 6 题剔除（excluded-abc.json 共 17 题）；题面中文（洛谷/AI，已清洗裸 LaTeX / 日文人名 / `[problemUrl]` 泄露）+ 英文；Python 解实测 20/20 AC | `scripts/oj/atcoder.py` |
| 题面中文化 | 在库 490 题全部中文：洛谷翻译直搬（含洛谷官方机器翻译，题面顶部标注来源，负责人 12-06 拍板校内使用）、洛谷没有的 AI 翻译标「海纳协会 AI 翻译」；115+6 张洛谷 CDN 图片已下载本地化（`assets/`，构建复制到 `/oj/assets/`），不再依赖外站 | `scripts/oj/luogu_apply.py`（合并，幂等） |
| 题面中英切换 | 做题页 meta 行「中文 / 英文 / 对照」三档（`statementEn` 存在才显示），选择存 localStorage | `src/client/ide/Workspace.tsx` |
| 标签中文化 | 对照表 38 条（显示层中文、数据层英文原样）：dp→动态规划、implementation→模拟……；筛选下拉与标签 chip 生效 | `src/shared/ojBank.ts` 的 `TAG_ZH` |
| 题库页分页排序 | 每页 50；默认 / 按难度（同档按 `rating` 升序）/ 按通过率排序；筛选、排序、页码写进网址（返回不丢状态）；`index.json` 透出 `rating` | `sortProblems`、`src/client/pages/OjBank.tsx`、`scripts/oj.mjs` |
| 探险模式 | **9 个模块共 174 题（64 ABC + 110 CF，跨岛零重复）**，按三阶路径排：枚举与模拟 22 → 字符串基础 21 → 排序与简单处理 19 → 贪心 22 → 二分查找 15 → 数学与数论 22 → 图论与搜索 16 → 动态规划入门 20 → 组合数学 17；模块 = 知识点 = 一关：C + Python 双语知识点法典（OI Wiki CC BY-SA 4.0 + SATA 署名）→ 温和例题 → 按子专题与等效评分平滑递进题组 → 压轴 Boss；进度环、节点状态；AC 后「下一题」引导 | `scripts/oj/explore.py`、`scripts/oj/module-cards/`、`content/oj/modules/`、`src/client/pages/OjExplore.tsx` |
| 探险世界（像素） | `/oj/explore` 首页改为「算法 · 沙丘遗迹」像素世界地图：一个模块一座岛，知识点卡是入口、例题走支线（星星，可直接点进去做）、全部题目在海上小岛的「题组」大节点（点开进模块页逐题做，模块做完点亮）；同样的迷雾和换场动画；模块页（知识卡 + 题目列表）和做题流程不变 | `src/client/adventure/`、`src/client/pages/OjExplore.tsx` |
| 机翻脚本 | 题面翻成中文，原文挪进 `statementEn`，开头标「机器翻译」；代码围栏和 `$` 数量必须和原文一致，否则重试、仍不一致不落盘；已翻译的跳过。本轮没用到（走了洛谷搬运 + AI 直译），留作以后补充翻译 | `scripts/oj/translate.py` |
| 考试题 | `cs61a-fa25-mt1-patterned` 保留：CS61A 官方期中改编，被 `content/exams/` 引用，构建时标 `exam: true` 不进题库（属学习线） | — |

## 4. 规划功能

| 步骤 | 内容 | 状态 |
| --- | --- | --- |
| 10.1 清场与基线 | 见第 3 节 | 完成（12-03） |
| 10.2 数据管道 | CF 导入 + 判题三件 + 测试数据按需加载 | 完成（12-06） |
| 10.2 续（AtCoder） | `scripts/oj/atcoder.py`（DeepMind `code_contests`，只取 ABC A–C，题号 `abc<场次><题号>`，A/B easy、C medium）；题号映射靠 AtCoder Problems 公开元数据（kenkoooo.com）连 code_contests 的题名。曾导入 362 题并验证，评审发现无隐藏测试后整体下架，**重导方案待负责人定** | 完成后下架（12-06） |
| 10.2 续（CSES） | 官网题面（许可允许搬运），题号 `cses-<编号>`，测试自生成 + 参考解/独立解对拍，按章节定档 | 待做（最大的一块） |
| 题面翻译 | 现成包许可都不干净（洛谷 UGC 除外，负责人拍板校内直搬+标注）；在库 490 题全部完成，AtCoder 部分随下架归档 | **完成（12-06）** |
| 10.3 知识点标签 | 标签中文化对照表、题库页分页（每页 50）、按难度/通过率排序、题面中英切换；`knowledge` 字段留白（模块组织已在 10.4 用模块实现） | **完成（12-06）** |
| 10.4 探险模式 | 模块 = 知识点 = 一关：知识点卡（OI Wiki 摘录，署名 + 原链 + star）→ 例题 → 题组 → 通关标记；格式 `hiana-oj-module@1`（扩展题单，上限 50）；AC 后推下一题（修「AC 死胡同」）；进度环、节点状态 | **完成（12-06）**；完成度接个人主页与排行展示未做，待负责人看过模块页再接 |
| 10.5 判题扩语言 | **全家桶**（12-06 负责人「什么奇奇怪怪的都可以加上」）：rust、go、typescript(deno)、lua、ruby、php、pascal、fortran、haskell、nasm 汇编、ocaml、perl、bash 共 13 门新语言；判题、exec、VSCode 插件、网页 IDE 高亮全链路打通；沙箱镜像装工具链 | **完成（12-06，待镜像 build 后实测）** |
| 10.6 校准与收尾 | 排行刷题分系数（入门 1 / 简单 2 / 中等 4 / 困难 8）在题量扩大后复核（并进 `ranking.md` 的讨论）；本机实开验收：题库页、模块页、判题全链（AC / WA / CE），深色和手机宽度截图 | 待做 |
| 比赛 | 另搭 Hydro | 以后 |
| 排行只算校内 | 现在校外账号单算一届 | 随 `ranking.md` |

全局验收：题库全部是权威真题，每题有全球编号和原题链接，零 AI 自编题；每题用自带 AC 代码实跑全 AC、抽错解确认 WA；测试、类型检查、构建全过；界面截图自查。

## 5. 待定、AI 自定待复核

- 探险模块首批知识点清单与顺序：10.3 提案后定。
- 现成翻译包的候选与许可评估。
- AI 自定（10.1，负责人 12-05 已确认）：自编题实际 14 道（不是 13）全删；考试题保留；题单删文件而不是留空（`hiana-oj-list@1` 至少要 1 题）。
- AI 自定（10.2）：输出上限 1 MiB（和题目格式 `IoCase` 上限、导入筛选三方对齐）；官方时限四语言同限（Python 可能偏紧，暂不放宽）；英文标签原样保留、超 20 字符的丢弃，等 10.3 中文化；不配提示和题解；题面各段拼成 Markdown，段落标题用 CF 原文；模块题单上限 50。

## 6. 版权口径与数据来源

| 来源 | 许可事实 | 处理 |
| --- | --- | --- |
| CSES（400 题，19 章） | 官网明文 CC BY-NC-SA 4.0 | 题面可搬；测试自生成 + 对拍 |
| Codeforces | 版权属出题人；官方 FAQ 禁止搬运，但全球十年容忍惯例（洛谷全量收录） | 走 HuggingFace `open-r1/codeforces`，每题标来源和原题链接，非商用，被要求即下架 |
| AtCoder（ABC） | 版权归 AtCoder / 出题人，无转载许可 | 走 DeepMind `code_contests`，同上标来源 |
| OI Wiki（知识点卡） | CC BY-SA 4.0 + SATA（署名、相同许可、给仓库点 star） | 署名 + 原链 |
| 力扣、洛谷、蓝桥 | 禁止转载 / 需付费授权 / 无许可 | 力扣、蓝桥不搬；**洛谷的题面翻译**经负责人 2026-12-06 拍板校内使用直接搬 + 题面顶部标注来源（847 篇译文进公开仓库，风险由负责人确认承担；其中 599 篇是洛谷官方的机器翻译） |

数据集实情（10.2 查实）：
- 题面和官方测试在 `open-r1/codeforces`；人类 AC 提交在姊妹数据集 `open-r1/codeforces-submissions`（`selected_accepted`，4.2 万条），验证链用它。
- `official_tests` 只收未截断（< 400 字符）的官方用例；只导入 `official_tests_complete=True` 的题。不下载 110 GB 的 AI 生成用例（不符合「权威真题 + 官方测试」）。
- 筛选漏斗（去重后 9433 题）：rating 不在范围 3575、非 CF 型场次 3181、官方测试不完整 1492、有 checker 434、交互题 155、无人类 AC 42、文件输入 20、用例数 > 200 有 5、单用例 > 1 MiB 有 3、全量验证判不过 10。
- 剔除的 10 题（`cf-118b、1818b、1983a、2039a、208a、239a、41c、741a、776b、904b`）：数据集按空白归一比较算「能 AC」，我们逐行精确比较判不了（4 题空白不敏感、6 题多解）。

## 7. 代码备忘与坑

- 刷题题在 `content/oj/problems/<id>/`（编号 `<id>`，如 `cf-1008a`）；课程作业题在 `content/oj/assignments/<课程>/<作业>/`（编号 `<课程>/<作业>/<题>`）。题库页只列刷题题。
- 构建：`scripts/oj.mjs` 校验 `content/oj/` 并生成 `dist/client/oj/`：`index.json`（题库小索引）+ 每题一个 `problems/<id>.json` + 模块 + 本地化图片（`assets/`）。Workers 静态资源免费档上限 2 万文件、单文件 25 MiB；878 题时 dist 共 2029 个文件、index.json 143 KB，约 1.8 万题才触顶，扩题库不用改打包方式。
- **起判题服务必须带 `JUDGE_DATA_DIR`**；公开版隐藏用例是空占位而数据文件缺失时会明确报错，不会拿空用例误判 AC。
- CF 导入：`scripts/oj/codeforces.py`，要 pyarrow（本机用 `.staging/pyenv/bin/python`）；缓存 `.staging/oj-cache/codeforces/`（数据集分片约 2.5 GB、`selected_accepted.parquet`、`excluded.json` 剔除名单**要持久保存**、`import-report.json` / `verify-report.json` 每轮覆盖）。`--verify` 全量 AC 实证、`--wa N` 抽错解、`--prune` 删不再收录的题目录；验证不过的题自动进 `excluded.json`，否则重跑导入会把它收回来。
- 题面 `$$$` → `$`。
- open-r1 的 `executable=True` 是「空白归一后 AC」，不代表逐行精确比较能过；全量验证是唯一可信标准。
- 题目格式只做加法：可选 `license`、`rating`，`tests.checker`；改后跑 `npx tsx scripts/schema.ts`。
- **洛谷抓取**：洛谷对 curl 返回 302 自跳转（JS 反爬），抓题面翻译要用真浏览器取页面内嵌的 `feInjection` JSON（`problem.contenu` 就是当前语言的题面，`content` 是英文原文）；浏览器后台 daemon 的 WebSocket 在 250+ 次连续导航后会断，**50 题一批**分批抓稳定。洛谷官方已用 ChatGPT 批量翻译过 CF 题，覆盖率 ~99%。
- **code_contests 的坑**：`public_tests` / `private_tests` / `solutions` 列都是平行数组（`struct<input: list, output: list>`），要 zip 配对，不是结构体列表；`PYTHON` 是 Python 2，验证别用。
- AtCoder 题号映射：code_contests 题名（`p02613 AtCoder Beginner Contest 173 - Judge Status Summary`）里的场次名 + 官方英文题名，与 kenkoooo.com 的 `contests.json` / `problems.json` 连接；洛谷的 AtCoder 题号是 `AT_abc173_b`。
- code_contests 里部分题原文是俄语（没英译），「英文」档位显示的实际是俄语原文。
- 探险模式模块清单改 `scripts/oj/explore.py` 的 `MODULES` 再重跑；一题最多进两个模块，模块内难度配额按题库池子占比分配（避免截断后全是最简单的）。顺序解锁目前是**客户端视觉引导**（未通过题可点但弱化），没有服务端硬校验。
- **导入脚本的执行顺序**：先 `codeforces.py` / `atcoder.py` 导入，再 `luogu_apply.py` 合并翻译——翻译后**不要再跑导入**（import 会从数据集重建 problem.json，把翻译覆盖掉；踩过一次，靠缓存重跑合并救回）。

## 变更记录

| 日期 | 改了什么 |
| --- | --- |
| 2026-12-25 | 题库列表不再给每道题写一遍二十来种语言，只有限定语言的题（少于 8 种）才写明 |
| 2026-12-18 | **算法试炼题库与探险模式全量 Review 及重构**（负责人拍板 5 项决策）：① 接入 kenkoooo `problem-models.json` 校准 356 道 ABC 的等效 CF Rating（500–1400）与难度档（easy 316 / medium 36 / hard 4，73 道虚高 ABC-C 回调至 easy、4 道偏难调至 hard）；`index.json` 透出 `rating`，`/oj` 按难度排序改为 `(difficulty, rating, id)`；② 轻量模型分批为 356 ABC + 3 CF 补齐标准标签（0 遗漏）；补齐 `abc146a`/`166a`/`173b` 隐藏用例并同步 `.local/judge-data/`（防样例硬编码 AC）；清洗 85 份题面（裸 LaTeX、31 处日文人名、3 处 `[problemUrl]` 泄露、15 处 CRLF），`bilingual_check.py` 847/847 全绿；③ 9 座专题岛按三阶路径重排（枚举模拟→字符串→排序→贪心→二分→数学→图论→DP→组合）并修正 9 段 `outro`（修掉贪心跳过排序、排序自循环 bug）；9 岛全部纳入 ABC 优质题并逐题精选子专题与例题/Boss（共 174 题：64 ABC + 110 CF，跨岛零重复，消除全部 +300 断层，`graph-search` 扩至 16 题并将 `cf-431c` 归位 `dp-intro` Boss，`binary-search` 剔除 5 伪二分、救回 4 经典题扩至 15 题）；④ 9 份 `module-cards/*.md` 统一 `##`/`###` 层级并升级为 C17 + Python 3 双语可运行模板（10 段 C 代码 `gcc -Wall -Wextra` 全过）；⑤ `archipelago.ts` 横屏海图坐标与航路改按 `module.id` 绑定（重排顺序不打乱气候地貌），同步更新 `tests/archipelago.test.ts` 与 `tests/oj-bank.test.ts` |
| 2026-12-12 | ① 界面文案由「刷题」统一改名为「算法试炼 / 试炼」（侧边栏、题库、探险、首页、排行、卡点看板、设置、仓库、主页、插件授权页；路由 `/oj` 与 API、`oj-practice` 仓库名保持不变）。② `/oj/explore` 重构为两级 RPG 大世界群岛探险：9 座专题岛全开放无迷雾无先后锁（独立地貌/地标/局部海色/航路网/完成加冕/支持拖拽缩放与移动端竖排海图），登岛进入 `/oj/explore/:id` 沿 S 形盘山路从 01 闯至 Boss 关（进度与三星取真实通过记录，配知识点法典抽屉与 RPG/清单切换，新增 `tests/archipelago.test.ts`） |
| 2026-12-11 | 847 道刷题库全量双语对齐修复与俄语清理：`Workspace.tsx` 升级为「上英下中」逐段对照；修复 14 道西里尔/俄语题（12 处同形字符 + `cf-646a`/`cf-649b` 整篇英译，全库西里尔残留 0）；819 题 `statementEn` 结构重排（ABC 329 题标题化、CF 490 题 Note 对齐），LCS 标题配对 1392→3535（+154%），14 张外链图本地化，`scripts/oj/bilingual_check.py` 复检 0/847 问题，`parseProblem` 847/847 通过 |
| 2026-12-10 | 刷题世界同步获得：沉浸式浮动面板（标题牌、进度、目录各自浮在海上，小方块浮现）、加粗描边的路线、未解锁海域的小物件、手机海图缩到 2/3（与学习线共用 WorldMap） |
| 2026-12-10 | 刷题世界同步获得：沉浸式布局（海图铺满页）、左目录抽屉、迷雾岛可点开看章节、关卡卡片跟手弹出、进模块页方块换场动画（与学习线共用 WorldMap） |
| 2026-12-09 | 刷题岛场景同样换成演示的手工锚点模板（和课程世界共用 placeScene，沙丘地貌的装饰清单：拱门/石柱/仙人掌/沙丘）；题组分段（每段约 5 题）为主线关卡、例题为星星支线、模块通关在海上小岛的布局不变。三道门禁全绿 |
| 2026-12-09 | 算法 · 沙丘遗迹：岛上主线改为「知识点卡 → 一段段题（每段约 5 题，一座岛最多 7 段，点开进模块页）」，例题是星星支线，海上小岛是「模块通关」（全部题目通过才点亮）；原来一座岛只有知识点卡和题组两个节点。每段题数属 AI 自定、待复核 |
| 2026-12-08 | `/oj/explore` 首页改为「算法 · 沙丘遗迹」像素世界地图（dune 地貌）：一模块一岛，知识点卡 + 例题支线在岛上，「题组」大节点在海上小岛（通到模块页，模块做完点亮）；迷雾 / 换场动画与学习线共用（`src/client/adventure/`）；模块页和做题流程不变。AI 自定待复核：不把全部 846 题铺上地图（演示密度每岛 6–8 个节点），题组入口的形态等负责人看过再定 |
| 2026-12-06 | 新建：合并 `hiana-oj-v4.md`、`hiana-oj-v5.md`、故事 10.0–10.2、`code-notes.md` 的刷题区一节（原文见 git 历史），改成分支文档格式 |
| 2026-12-06（晚） | AtCoder 362 题导入并全量验证（10.2 续）；题面 878/878 中文化（洛谷 847 + AI 31）+ 做题页中英对照三档切换（10.3）；标签中文化、题库页分页排序（10.3）；探险模式 9 模块上线（10.4）。明细见 `docs/story/10.2-done.md` 追记、`10.3-done.md`、`10.4-done.md`（三个 story 文件后已并入本文件并删除） |
| 2026-12-06（深夜，评审修复） | 负责人全量评审后修复：①隐藏用例报错泄露已堵死（judge.ts，含 testlib 路径，测试锁住）②26 道「答案任意」CF 题下架（`excluded.json`，归档 `.staging/attic-problems/`）③21 道「大小写任意」CF 题判题改 `compare: "ci"`（schema 加法），AC 重验 21/21 + 小写解实测 AC ④**AtCoder 362 题整体下架**（照抄样例即过、零隐藏测试；归档 attic，等你定是否改用数据集「生成测试」后重导；atcoder.py 已加裸 LaTeX 包裹修复，重导时题面乱码即解决）⑤CF 490 题全量复验 AC 490/490、抽错解 29/29 WA ⑥探险模式：知识点卡改为 OI Wiki 原文摘录（9 模块重写）、精确模块跳过 implementation 错标题、去掉「解锁」假锁措辞 ⑦题库页筛选/页码进 URL，返回不丢 ⑧翻译标注改诚实（「含洛谷官方的机器翻译」）⑨115 张洛谷 CDN 图片下载本地化（`content/oj/problems/<题号>/assets/`，构建复制到 `/oj/assets/`）⑩判题数据备份 `~/1_Shanmoew/600_Coding/judge-data-backup-2026-12-06.tar.gz` ⑪三个 story 文件已并入本文件后删除（遵守「只用分支文档」） |
| 2026-12-06（深夜第二批，复查反馈） | ①`practice.md` 第 3、4 节正文对齐现状（490 CF / AtCoder 下架 / 探险新数字，此前只有变更记录更新了）②6 张 `cdn.luogu.org` 旧域名图片补下载本地化（累计 121 张，公开仓库零外链图片）③探险页进度环文字改 `currentColor`（深色下「0/10」看不清）④「图论与搜索」改为人工逐题核对的固定题单（`problems_override` 7 题：King Escape 起步→车象王（BFS 练习，数学解法另通）→公共朋友→Two Buttons（BFS）→有向环→雕像 BFS→k-Tree；CF 标签错标太多，题量小等 CSES 图论章节补）⑤**判题语言全家桶**（负责人「什么奇奇怪怪的都可以加上」）：新增 Rust、Go、TypeScript(Deno)、Lua、Ruby、PHP、Pascal、Fortran、Haskell、NASM 汇编、OCaml、Perl、Bash 共 13 门；判题 / exec / VSCode 插件 / 网页 Monaco 高亮全链路；沙箱镜像 2.03→5.99 GB；exec.ts 重构为 `LANGUAGE_SPECS` 驱动（判题、运行一套真相）；实测 13 门 exec 全过 + Rust/Go/TS/Lua 在真 CF 题（cf-1031a，验证后已还原）判 AC 29/29。**给存量题开新语言 = `languages` 数组 + `editable` + `files/` 起始文件三件套**（判题 `mergeFiles` 只认题目标了可编辑的文件，校验会拦） |
| 2026-12-06（深夜第三批） | ①AtCoder 重导（负责人拍板「没问题就加」）：查证生成测试方案——**不是**拼接输入，风险是实数/格式多解题；并入生成测试（去重、截 200）后双解对拍验证 349/362 双 AC、抽错解 30/30 WA；13 题挂（9 实数 + 4 待查），打 float checker(1e-6) 重验后收复/剔除见下；②判题语言时限倍率：解释型 8 门（Python/Java/TS/Lua/Ruby/PHP/OCaml/Perl/Bash）3×，编译型 1×（judge.ts `LANG_TIME_FACTOR`，依据 Hydro/DMOJ/洛谷默认倍率 + ABC Python 解实测）③852 道刷题题全部开放 17 门语言（`scripts/oj/add_languages.py`：languages+editable+files 三件套 + 13 门模板）④探险模式成体系化：模块顺序照 OI Wiki 基础篇重排（枚举→贪心→排序→二分→搜索图论→DP→数学→字符串→组合），每模块加「这一类题的思路」收尾 + 下一站链接（OjModule schema 加 outro/order，oj.mjs 按 order 排）⑤终验：ABC 356/356 双解 AC + 抽错解 30/30 WA，门禁三件全绿，题库 846 题（CF 490 + ABC 356）× 17 门语言，全站构建 1142 道 OJ 题 |
| 2026-12-07 | 探险模式知识卡重写为完整教学讲解（负责人要求：不能只给 OI Wiki 链接，要把知识点直接讲出来）：九个模块各一份讲稿（`scripts/oj/module-cards/*.md`，约 3000 字/份），结构统一为「是什么（生活化引入）→ 怎么想（解题思考流程）→ 核心做法（带可运行代码示例，正确性逐个核过）→ 常见套路 → 常见坑」，以 OI Wiki 为骨架 + 补充讲法，末尾保留 OI Wiki 署名（CC BY-SA 4.0 + SATA）；card 上限 4000→24000（schema 加法）；渲染实测标题/代码块/KaTeX 公式齐全。**给负责人的口径备注**：AtCoder ABC A–C 候选 373 收 356（剔 17 全是判题器判不了的实数/多解题，非「题不好」）；Hydro 不是题库是以后比赛用的自建 OJ 系统；CSES（芬兰）未做，等负责人排期 |

## 待复核（负责人 / 懂算法的同学看一眼）

- **2026-12-18 新版 9 岛精选清单（174 题，含图论 16 题 / 二分 15 题 / DP 20 题 / 组合 17 题）**：已消除全部 +300 断层与跨岛重复，并把 `cf-431c` 归位 DP Boss、用 ABC 优质题补齐图论与低分段缓冲；后续导入 CSES 后可继续扩充图论最短路/并查集/树上算法。
- **三阶路径与 OI Wiki 对应**：枚举与模拟（`basic/enumerate`）→ 字符串基础（`string/basic`）→ 排序与简单处理（`basic/sort-intro`）→ 贪心（`basic/greedy`）→ 二分查找（`basic/binary`）→ 数学与数论（`math/number-theory/gcd`）→ 图论与搜索（`search/dfs` + `search/bfs`）→ 动态规划入门（`dp/basic`）→ 组合数学（`math/combinatorics/combination`）。


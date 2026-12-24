---
name: hiana-course-factory
description: >-
  Production runbook for the HINA (海纳协会) learning platform's in-site courses. Use this skill
  when the agent needs to batch-create or upgrade CSDIY courses on the platform, set up a
  multi-agent parallel course pipeline, produce three-mode bilingual lecture pages
  (中文 / English / 上英下中对照), build OJ assignment packs verified in the go-judge sandbox,
  write timed final exams (hiana-exam@1), or run a whole-site course review and acceptance
  pass from a zero-background student's point of view.
---

# 海纳课程工厂（hiana-course-factory）

本轮把 31 门站内课做成三档双语、接入 OJ 和考核时验证过的做法。质量标准是 `docs/learning.md` 第 9 节（什么叫做完、验收清单），仓库规矩是 `AGENTS.md`，这里不重复，只写生产线怎么跑。坑和验收清单在 [references/pitfalls-and-checklist.md](./references/pitfalls-and-checklist.md)，每个阶段遇到问题先查那里对应的小节。

体检脚本随时可跑（只读，1 秒左右）：

```bash
npx -y bun@1.4.4 run .agents/skills/hiana-course-factory/scripts/audit_courses.ts            # 31 门站内双语课
npx -y bun@1.4.4 run .agents/skills/hiana-course-factory/scripts/audit_courses.ts --only cs336 # 单课；--all 连单语课；--verbose；--json out.json
```

退出码 0 = 没有 ERR。ERR 阻断交付；WARN 是标准缺口，按课逐条决定修不修，写进交付说明。

## 阶段 0：派工与独占文件

- **模型分工**：讲义、翻译、批量填文、出题草稿 = 便宜模型（本轮用 `hermes/custom:glm-5.3`）；架构、前端、判题链路、交叉 Review = 强模型（`claude-opus-5-5`、`openai/gpt-6.2-sol`）。翻译不许用 Opus 这类贵模型（负责人 12-06 定）。provider/model 字符串以 Paseo `list_providers` / `list_models` 实查为准。
- **Paseo 派工**：`create_agent` 的 `settings.modeId` 先用 `inspect_provider` 查出该 provider 的「免审批」模式再填，不要猜；不填或填错，子代理会卡在权限弹窗上，看起来像在跑，其实一行没写。
- **一课一代理，文件独占**：每个代理只写 `scripts/courses/<课>/`、`content/courses/<课>/`、`content/oj/assignments/<课>/`、`content/exams/<课>-*.json`、`.staging/<课>-refs/`、`.local/judge-data/<课>__*`。
- **共享文件禁区**：`content/courses/order.json`、`content/catalog.json`（构建产物）、`src/worker/examData.ts`、`tests/exams.test.ts`、`docs/`，以及任何 `src/` 代码，子代理一律不碰。子代理交付时只报「待接线清单」，由协调者在阶段 5 统一改。
- **派工提示词要写全**：页面清单、样板页路径、两段免责声明原文（中英各一）、对齐规则、字数口径、禁改范围、写盘方式（`cat > 路径 << 'EOF'`）、每对页写完就跑的自检命令、「每 3–8 页落盘一次」。只给目标的派工必然返工。
- 并行代理失败（断流、迭代上限）先**盘点磁盘**再重派缺的部分，见坑清单 §1。

## 阶段 1：官方源侦察与定锚

1. 定学期：选**最新一个已经结课**的学期；材料不齐（测试、起始代码、解答）就退到材料齐全的旧学期，写进 `license` 和学习指南。先实测可达性（伯克利旧学期常被挪到 CAS 后面）。
2. 列官方材料清单：讲义 / 幻灯片 / 视频 / 作业 / 测试 / 往年考试，逐项标「能取到、许可、工作量」。拿不到的先告诉负责人，不用自编内容凑数。
3. 视频：B 站合集用 pagelist / seasons_archives_list API 取真实 BV 与分 P，**按课表日期对讲次**；YouTube 用 oembed 验证。不许编 BV 号；国内不可播的不挂。
4. 课程结构：首条目 `id: guide`（`kind: reading`，写学期、学习顺序、提交与测评、外链打不开怎么办）；每个必学条目都要有站内页面、练习、OJ 作业包或考核之一（零「仅外链」）。
5. 抓取的素材放 `.staging/course-cache/<课>/`，抓取命令写进 `scripts/courses/<课>/` 的脚本头注释，保证换学期能重跑。

## 阶段 2：三档双语讲义

前端怎么对齐（`src/client/bilingual.ts`）：`splitMdBlocks` 切块 → `alignBilingualBlocks` 先按**同层级标题 LCS** 配对，再在小节里用**逐字相同的代码 / 公式块**作锚，剩下的块按顺序 1:1 配对；块数不等时按比例合并（降级路径，不能依赖）。所以写 `<页>.md` + `<页>.en.md` 时：

- 两边**块类型序列完全相同**：标题层级 1:1，段落、列表、表格、引用、`<details>` 逐块对应；增删段落两边同步。
- 代码块、`$$` 公式块**两侧逐字相同**（代码注释用英文；公式里只有 `\text{}` 标签可以翻）——相同块在对照模式只显示一次。
- **公式与控制字符铁律**：`$$` 仅限前后空行的独立块级公式，行内公式一律用 `$...$`（前端 `markdown.ts` 会把行内 `$$...$$` 拆成居中块；同时禁止裸 Kramdown `\(...\)`）；JSON 落盘字符串严禁出现字面双反斜杠 LaTeX（`\\frac` 等）或被吞反斜杠产生的控制字符（`U+0000–U+001F`，如 `\beta`/`\text` 变成 `\x08`/`\t`）。
- 页首第一块是 `>` 免责声明引用块（中英各一，口径：非官方翻译、仅限本校非商业学习交流、版权归原作者、机器翻译要注明）；至多一个页标题 H1，正文用 `##` 起。
- 零单语孤段：判据是真实 `alignBilingualBlocks` 输出里 `kind === "pair"` 且一侧为空的行，**全量每页跑**，计数相等不等于对齐。
- 流程：先做一份人工样板页 → 写/抄对齐校验器 → 便宜模型批量（整页翻译走 `scripts/courses/cs61c/translate.py`，ZH→EN 走 `scripts/courses/pku-compilers/translate.py` 变体）→ 校验器退出码验收。
- 字节口径用 `wc -c`；体检脚本默认下限 3000 字节（`--min-bytes` 可调），新标准课以派单给的区间为准。

- **优先选自带中文版的教材**（Pro Git、动手学深度学习、Hello-Agents 都是）：写 `build.mjs` 用脚本转换，不逐页翻译。没有中文版的课先放一放，或只收英文。
- **图片写绝对路径** `/learn/<课>/img/…`：写成 `img/…` 时页面上全部显示不出来（Pro Git 踩过），体检脚本会报 ERR。
- 翻译和排查对齐用 `scripts/courses/bitext.ts`：`export` 拆出要译的段落，`build` 按编号拼回，`check` 逐段比对漏译、数字、链接和行内代码。

验证：`audit_courses.ts --only <课>` 的「孤段」「缺中/英」列为 0；再跑 `audit_render.ts <课>`，它用网页同一套代码渲染每一页，查漏出来的 HTML、公式错误和没解析的标记。最后在浏览器里看几页，确认图片真的显示。

## 阶段 3：OJ 作业包与沙箱三态实跑

1. **先探沙箱**：写最小样例直接打 go-judge `127.0.0.1:5050`（或 bun 脚本 import `judge/src/sandbox.ts` 的 `GoJudge`），确认要用的库、编译参数、系统调用能跑，再设计题。沙箱已知能力见坑清单 §3。
2. **选判题方式**：每道官方编程题用原语言判（Python / C / C++ / Java / Go / SQL / RISC-V…），不降级成选择填空。`io` 只有 stdin → stdout；要 argv、多文件 C、只读驱动、`-pthread` / `-fopenmp` 这类编译参数一律用 `ctest`；Java 用 `junit`；大二进制夹具用 `otest`。
3. **生成器三件套**放 `scripts/courses/<课>/`：`gen_assignments.py`（公开包，期望输出先留空）→ `fill_outputs.py`（参考解实跑回填）→ `verify_assignments.ts`（判题三态）。模板：`scripts/courses/cs336/verify_assignments.ts`、`scripts/courses/njuos/fill_outputs.py`。
4. **数据放哪**：
   - 公开包 `content/oj/assignments/<课>/<包>/assignment.json`：隐藏用例 `output` 留空占位，不放真答案；`item` 精确等于课程条目 id；**同一作业包内每道题的可编辑 starter 文件名必须唯一**（禁止多题共用 `main.py`，前端按整包存草稿会互相覆盖）。
   - 完整用例 `.local/judge-data/<课>__<包>__<题>.json`（`{ id, tests }`，tests 整体覆盖）。
   - 参考解只放 `.staging/<课>-refs/<包>/`，绝不进公开仓库（仓库公开，学员能读）。
5. **期望输出必须在沙箱里生成**（宿主机 gcc、sqlite 与沙箱行为不同）；并发题连跑 3 次逐字节一致才落盘。
6. **三态验收**：`judge()` 直连 5050，喂 zod 解析过的题目对象（`parseAssignment(raw, files/ 递归清单).value` + judge-data 覆盖 tests）。**参考解 100% AC，骨架 100% 非 AC（WA/RE）**，再抽一道语法错确认 CE。
7. 改了 `content/oj/` 或 `judge/` 后重启 8790 的判题服务，起服务时必须带 `JUDGE_DATA_DIR=.local/judge-data`，否则隐藏占位用例判题报错或被静默误判。

验证：`verify_assignments.ts` 全绿；体检脚本「泄漏」列为 0，OJ 类 ERR 为 0。

## 阶段 4：结课限时考核

1. 课程里先有 `kind: exam` 条目（配一页「要做什么 / 复习指引」），位置照官方考试周。
2. `content/exams/<课>-final.json`（`hiana-exam@1`）：`course` = 课程 slug，`item` = 那个 exam 条目 id（前端 `ExamEntry` 按 course + item 双键过滤）。题源优先官方往年卷 / examprep，答案取自官方解答。
3. 字段别串：考核选项是 `choices`、单选 `answer`、多选 `answers`、填空 `accept`；练手题（course.json）是 `options` + `answer`。`points` 必须是数字。
4. 数值题用 `scripts/courses/<课>/verify_exam.py`（Python / SymPy / mpmath）逐题重算 `accept` 里的值，算对才落盘；程序类答案调 `.staging/<课>-refs/` 参考解实跑取值。填空精确匹配，`accept` 穷举等价写法（`-1`/`−1`、`1/2`/`0.5`、`pi/2`/`π/2`）；复杂公式改选择题（`ExamPage.tsx` 会把含 `$`/`\(`/`` ` `` 的选项走 `<Md />` KaTeX 渲染）。
5. **单选答案分布门禁**：每份考核及每门课练手题里，≥ 3 选项的单选（题量 ≥ 6 时）正确项须覆盖至少 3 个位置、单位置占比 ≤ 45%；`explain` 复述选项内容而非写死「选 A / 选项 B」，避免打乱选项后解析错位。
6. 自检：`Exam.parse` 通过，且用答案键自答 `gradeLocal` 满分（体检脚本自动做）。

## 阶段 5：协调者接线与用户视角 Review

1. 收齐子代理的「待接线清单」后，协调者一次改完：`content/courses/order.json`（新课排位）、`src/worker/examData.ts`（import + `ALL_EXAMS`）、`tests/exams.test.ts`（`EXAMS.size` 计数）、`docs/learning.md`（第 9.9 节现状表 + 文末变更记录）。`catalog.json` 由 `npm run build` 生成，不手改。
2. 多模型用户视角 Review：每门课派**另一个模型家族**的代理（产课用 GLM，就让 Opus / GPT 审），扮零基础学员，按坑清单 §6 的提示词模板走一遍。Review 只出带 `文件:行` 证据的问题清单，由原产课代理或协调者实修，修完重跑体检。
3. Review 结论是自述：承重的（泄漏、判题错、整页错位）协调者自己复验一遍再算数。

## 阶段 6：全站体检、三道门禁、浏览器自查

```bash
npx -y bun@1.4.4 run .agents/skills/hiana-course-factory/scripts/audit_courses.ts   # 0 ERR
npm run build                 # 课程包、作业包过 schema；重生成 catalog.json
npx tsc --noEmit -p .         # 只查 src/，tests/ 的类型错误要靠下一条实跑
npx -y bun@1.4.4 test
```

然后重启判题服务（8790，带 `JUDGE_DATA_DIR`）和本机网站（`DEV_DB=.local/oj-test.sqlite PORT=8788 npx -y bun@1.4.4 scripts/dev.ts`），用无头 Chromium（`~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/`）截图：课程页、讲义三档切换、作业台提交一道题、考核入口；桌面 + 手机宽度 + 深色各一张。

交付汇报照 `docs/learning.md` 9.7：给实际数字（体检表直接贴），没验证的明说。**不经负责人同意不 commit、不 push、不部署。**

# 海纳协会学习平台 · 总览

> 每次开工前先读这一页（sdd 技能的规矩：`/story create | update | start | review` 之前读 `docs/guideline/overview.md`）。
> 这一页只放「平台是什么、代码在哪、规矩、文档在哪、现在到哪了」；需求在 `docs/prd/`，执行在 `docs/story/`。
> 最后整理：2026-11-30（按「主题与配色方案」文档和 OJ 与 CS61A 试点的 PRD 重写全部文档）。

## 1. 平台是什么

智慧算法网络协会（INAA，也叫海纳协会）的学习与管理平台，网址 <https://study.shanmoew-denied.win>，另有安卓 App。定位是通用的高校协会平台，先在本协会做出来。

一句话目标（PRD `hiana-oj-v2` 第 1 节）：一个对编程完全没有基础的人，只用这个平台就能完整学完 CS61A；学员做的所有东西最后都在自己的仓库里。

| 板块 | 内容 | 需求文档 |
| --- | --- | --- |
| 学习 | 118 门课的目录、站内讲义、知识块图谱、蓝色钉子；CS61A 全课（作业台、学习间、深海地图、考核） | `prd/hiana-oj-v2.md`、`prd/platform.md` |
| 刷题 | 独立的 OJ 题库、综合排行 | `prd/hiana-oj-v2.md` |
| 仓库 | 每人在 Forgejo 上的真 Git 仓库、平台内仓库页、VSCode 插件 | `prd/hiana-oj-v2.md` |
| 签到 | 晚自习拍照 + 手写签名、请假、给学校的签到表 | `prd/platform.md` |
| 通知与活动 | 公告、比赛报名组队、招新报名、开场动画 | `prd/platform.md` |
| 个人 | 账号（校内 / 校外 / 游客）、用户名、GitHub 式个人主页、热力图 | `prd/platform.md` |
| 外观 | 两套皮肤（Material You 默认、液态玻璃）、配色、字体、动效、导航栏 | `prd/appearance.md` |
| App | 学员端（Flutter + flutter_miuix，HyperOS 风格） | `prd/platform.md` 第 8 节 |

规划（课表、里课表、早晚一分钟）在负责人自己的 [CourseTable](https://github.com/SSSSSmilewei/course-table) 里做，平台只对接。

## 2. 架构与目录

| 部分 | 在哪 | 技术 | 部署 |
| --- | --- | --- | --- |
| 网站 | `src/client/`（React）、`src/worker/`（接口）、`src/shared/`（前后端共用） | Cloudflare Workers + D1 + R2 | 推到 `main` 自动上线 |
| 判题服务 | `judge/`（说明见 `judge/README.md`） | bun 服务 + go-judge 沙箱（Docker） | 学校服务器（还没部署） |
| 代码仓库 | `deploy/forgejo/` | Forgejo | 学校服务器（本机试装过） |
| VSCode 插件 | `vscode/` | TypeScript，构建时打包 `.vsix` | 网站「我的仓库」页下载 |
| App | `app/` | Flutter + flutter_miuix | GitHub Actions 打包，本站转发下载 |
| 开场动画 | `intro/`（源）→ `public/intro/index.html`（打包结果要提交） | 静态页 | 随网站 |
| 内容 | `content/courses/`、`content/blocks/`、`content/levels/`、`content/oj/`、`content/exams/`、`content/schema/` | JSON + Markdown | 构建时打包 |

数据库结构在 `src/worker/db.ts`，启动时自动迁移，现在到 v25。**迁移只做加法**，不删表、不删列；对外接口路径不改（旧版 App 还在调）。

Worker 的密钥和变量：`FIRST_ADMIN_CODE`、`GITHUB_TOKEN`、`AI_API_KEY`（未填）、`AI_PROVIDER` / `AI_BASE_URL` / `AI_MODEL`、`WXPUSHER_SPT`、`JUDGE_URL` + `JUDGE_TOKEN`、`FORGEJO_URL` + `FORGEJO_TOKEN` + `FORGEJO_PUBLIC_URL`、R2 的 `FILES` / `IMAGES`。`SESSION_SECRET` 自动生成。公网 HTTP 一律 308 跳 HTTPS，`assets.run_worker_first` 必须保持 `true`。

## 3. 常用命令

```bash
npx -y bun@1.4.4 test              # 测试
npx tsc --noEmit -p .              # 类型检查
npm run build                      # 构建
DEV_DB=.local/oj-test.sqlite PORT=8788 npx -y bun@1.4.4 scripts/dev.ts   # 本机网站（8787 留给别的进程）
docker compose -f judge/docker-compose.yml up -d && JUDGE_TOKEN=… npx -y bun@1.4.4 judge/src/server.ts  # 本机判题
docker start hiana-forgejo-dev     # 本机 Forgejo（开机不会自己起）
npx tsx scripts/schema.ts          # 改了课程包 / 知识块 / 题目格式后重新生成 JSON Schema
cd app && flutter analyze && flutter test && bash tool/check_no_material.sh   # App
```

界面改动用无头 Chromium（`~/.cache/ms-playwright`）截图自查：深色、手机宽度、滚动、居中。

## 4. 规矩（必须遵守）

**上线与提交**
- 不经同意不部署。推到 `main` 就是上线，改动先推到功能分支，负责人确认后再合并。
- 不经同意不提交、不推送。`git add` 只加具体文件（仓库公开；本机有 Forgejo 的 `.env` 和数据，`deploy/forgejo/data` 不要动）。
- 隐藏测试、错解、AI 评分要点不进公开仓库（PRD `hiana-oj-v2` 第 6 节）。现在样题的隐藏测试还在公开仓库里，搬判题服务时一起处理。

**和负责人合作**
- 负责人没说「做」，就只讨论、不写代码；想法不是任务，只做被要求的范围，发现别的问题列出来。
- 方向定了以后，小细节自己按推荐默认值定，不要连环提问；AI 自定的细节记进对应 PRD 的「AI 自定、待复核」。
- 新界面先出设计稿或可操作的演示给负责人看，定稿后再写代码。
- 翻译和大量消耗 token 的简单工作（批量搬运、逐条改写）先跳过，在交付说明里列出来（PRD 第 13 节）。翻译暂时不做（11-30）。
- 汇报给实际数字和真实验证情况，没验证的明说；不写「完整」「全文」这类夸大的词。

**文案与外观**
- 回复和界面文案用简体中文；界面文案用正式书面语、写完整，不写口语、不压缩成极简短语；介绍课程写全称并附中文翻译。
- 换皮肤只换样式、不改结构；动效克制，以可读性为先（细则在 `prd/appearance.md`）。
- 改完界面自己截图检查深色、滚动、居中。

**工程**
- 一次只做一类事：搬代码时不改行为，改行为时不搬代码。
- App 里禁止用 Material 控件（`app/tool/check_no_material.sh` 检查）；不要对整个 `app/lib` 跑 `dart format`；App 构建号只能往上加。
- 取色库（`@material/material-color-utilities`）不放进 `package.json`（负责人拦下过），生成配色时临时装在别处。
- 课程内容改 `content/`，不改构建产物；写课程内容前读 `guideline/course-standard.md`。

## 5. 文档地图

| 文档 | 用途 | 什么时候改 |
| --- | --- | --- |
| `docs/guideline/overview.md`（本页） | 入口、规矩、现状 | 结构、规矩、分支状态变了 |
| `docs/guideline/course-standard.md` | 课程制作标准 v2 | 课程制作规则变了 |
| `docs/guideline/code-notes.md` | 代码备忘：各功能在哪些文件、接口、表，踩过的坑 | 做完一个功能、踩到新坑 |
| `docs/prd/platform.md` | 平台底座：账号、签到请假、交流、招新、主页、App、可见范围 | 底座需求变了（出 v2，不覆盖） |
| `docs/prd/hiana-oj-v2.md` | OJ、仓库、CS61A 试点、刷题、排行、AI 评判 | 同上（下一版是 v3） |
| `docs/prd/appearance.md` | 皮肤、配色、字体、动效、导航栏、形状 | 同上 |
| `docs/story/<M>.<N>-<plan/wip/done>.md` | 按 PRD 拆出的故事，验收打勾 | 开工、完成时（改文件名表示状态） |
| `deploy/forgejo/README.md`、`judge/README.md` | Forgejo 和判题服务的安装、选型、运维 | 部署方式变了 |
| `AGENTS.md` | 给 AI 的一页入口，指向本页 | 很少改 |
| Claude Docs「文档总汇」「主题与配色方案」 | 11-30 以前的讨论记录，已停用 | 不再更新 |

旧文档已于 2026-12-01 删除，需要查来龙去脉时看 git 历史（提交 `795248b` 及以前）；有用的内容都已并进上面这些文档。

规矩：需求和决定只写进 PRD（每份 PRD 开头有「负责人的决定」表，末尾有「待定」）；进度只写进故事；本页第 6 节只放一句话的现状和下一步，不重复 PRD 里的细节。

## 6. 现在到哪了（2026-11-30）

**分支**：都没有合并到 `main`，线上还是 11-26 的版本（PR #14 之后）。
- `feat/oj-cs61a`（PR #23，已推送）：OJ、仓库、插件、CS61A、刷题、排行、请假、卡点看板，故事 1.x–6.x。
- `feat/material-you`（已推送）← 上一条：Material You 皮肤、配色、字体，故事 7.1。
- `feat/profile`（已推送）← 上一条：GitHub 式个人主页。
- `feat/motion`（本机，没推送）← 上一条：动效大统一、统一导航栏、圆角、文档重写（故事 8.x），并入了 `fix/small-bugs` 的三个 bug 修复。**这是第 2 版的完整内容**，以后上线就是把它合并到 `main`。

本机只有一个工作目录 `HIANA-oj`（12-02 起；原来的 `HIANA-Association` 目录和 `HIANA-preview` 已删除，仓库本体搬进了 `HIANA-oj`）。本机网站用 8788 端口。

**接下来（按顺序，见各故事）**
1. 负责人看本次整理，定第 7 节的几件事。
2. 推送 `feat/motion`、开总 PR（负责人 12-02 定：先只在本机整理，不推送）。
3. 动效收尾：故事 8.6 组件动效、8.2 令牌扫描、8.7 收尾与录像。
4. 上线准备：故事 9.x（判题服务和 Forgejo 上学校服务器、整条分支链合并、上线检查）。
5. 有空再做的：「AI 自定、待复核」清单里的复核，`prd/platform.md` 第 9 节的零散完善。

## 7. 等负责人定的事（只列会卡住后面工作的）

| # | 事 | 在哪 | AI 的建议 |
| --- | --- | --- | --- |
| 1 | 做题界面的圆角：PRD 决定 1 说「直角或 2px 以内」，外观方案后来给 Material 皮肤加了圆角（面板 16、框 8） | `prd/appearance.md` 第 0 节第 9 条 | Material 皮肤用圆角，液态玻璃保持直角；把 PRD 的这一条改成按皮肤区分 |
| 2 | 「更素一点」的配色：主色彩度 56 → 30、点缀色从青绿改成近橙色的米黄 | `prd/appearance.md` 第 3 节 | 演示里你看过；同意的话 9 套一起调 |
| 3 | 取色库进不进前端（自选颜色、从图片取色要用） | `prd/appearance.md` 第 3 节 | 按需加载，首屏不变大 |
| 4 | 可见范围（外人和游客能看到什么）：你说要回头写 | `prd/platform.md` 第 6 节 | 先写一页规则再做「内外账号」 |
| 5 | 学校服务器：申请、隧道、谁维护 | `prd/hiana-oj-v2.md` 第 8 节 | 上线的前提，越早越好 |
| 6 | 零基础试学找谁（验收第三层） | `prd/hiana-oj-v2.md` 第 1 节 | 2–3 名新生，学前三周 |

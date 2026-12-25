# AGENTS.md · 给接手的人和 AI 的入口

海纳协会（智慧算法网络协会，INAA）的学习平台：网站（Cloudflare Workers + D1 + React）、判题服务（`judge/`）、代码仓库服务（Forgejo，`deploy/forgejo/`）、VSCode 插件（`vscode/`）、跨平台客户端（`app/`，Flutter）。

## 开工前

1. 读根目录 **`README.md`**：平台做什么、功能树（哪个分支对应哪份文档、哪些代码）、目录、命令、现在到哪了、路线图。
2. 动哪一块，先读 **`docs/<分支>.md`**：定位与边界、负责人的决定、已有功能、规划功能（带勾选清单）、待定和 AI 自定、代码备忘与坑。写课程内容前读 `docs/learning.md` 第 9 节「课程制作标准」。
3. 看一眼最近改过的文件（`git status`、按修改时间列文件）：同一目录里可能有别的代理在干活（Paseo 做过刷题区），不碰别人正在改的文件。

## 文档规矩（负责人 2026-12-06 定）

- **仓库里的文档只有三种**：`README.md`、本文件、`docs/` 下每个功能分支一份 `.md`。不要新建别的说明文档、计划书、故事文件、评审记录；各子目录也不放 README（`vscode/README.md` 是插件详情页文案，属于产品内容，例外）。
- 改需求、记决定、记进度都**直接改那个分支的文档**，在文末「变更记录」加一行；不出 `-v2` 这类新文件，旧版看 git 历史。
- 新功能做完，在分支文档里勾掉清单项，或从「规划功能」挪到「已有功能」。阶段划分（A–F）在 README 的路线图里。
- **负责人要「待办清单 / to-do list」时**：在对话里按功能块讲（学习线、刷题线、账号与社区、做题与仓库、AI、排行、部署与工程、外观、App），内容从各 `docs/<分支>.md` 的「规划功能」「评审遗留」和未勾选项现场汇总，每块标出哪些上线前必须做、哪些要负责人拍板或讨论；用大白话讲。不要把清单写成文件。
- 不属于任何分支的新内容先问负责人放哪；真有新分支，就在 README 的功能树里加一行，再新建 `docs/<分支>.md`，格式照现有的。
- 原来的 sdd `story` 技能（`docs/prd/`、`docs/story/`）已不用；历史故事在 git 历史里。
- `content/`、`scripts/courses/` 下的 `.md` 是课程内容，`intro/全部文案.md` 是动画台词，都是数据，照常改。

## 规矩

**上线与提交**
- **不经同意不部署、不提交、不推送。** `main` 连着 Cloudflare 自动构建，推到 `main` 就是上线。
- `git add` 只加具体文件（仓库公开；11-25 曾因 `add -A` 把密钥推上去）。本机 `deploy/forgejo/data` 和 `.env` 不要动。
- 负责人定：工作做完后一次提交；本机合并四条分支后推送、开一个大 PR（`docs/deploy.md` 第 4 节）。
- 出题材料（隐藏测试、错解、AI 评分要点）放开发者私有仓库，不进公开仓库。

**和负责人合作**
- 负责人没说「做」就只讨论；想法不是任务；只做被要求的范围，发现别的问题列出来。
- 方向定了以后，小细节按推荐默认值自己定，记进分支文档的「AI 自定、待复核」。
- 提问时技术名词先用大白话解释，再给选项；服务器、域名这类要手把手教。
- 新界面先出设计稿或能操作的演示，定稿后再写代码。
- **翻译和批量搬运是「低端工作」：用便宜模型做，不用 Opus 这类贵模型**（不是不许翻译）。
- 汇报给实际数字和真实验证情况，没验证的明说；不写「完整」「全文」这类夸大的词。

**文案与外观**
- 界面文案用简体中文，正式书面语、写完整；介绍课程写全称并附中文翻译。对话回复不强制中文，跟随默认语言以省 token。
- 换皮肤只换样式、不改结构；动效克制，可读性优先（`docs/appearance.md`）。
- 改完界面用无头 Chromium（`~/.cache/ms-playwright`）截图自查：深色、手机宽度、滚动、居中。

**工程**
- 一次只做一类事：搬代码时不改行为，改行为时不搬代码。
- 数据库迁移只做加法（`src/worker/db.ts`，现在 v28）；对外接口路径不改（旧版 App 还在调）。
- 课程内容改 `content/`，不改构建产物；改了课程包 / 知识块 / 题目格式后跑 `npx tsx scripts/schema.ts`。
- 取色库 `@material/material-color-utilities` 不进 `package.json`，前端用时按需加载。
- 动 App 时禁止 Material 控件（`app/tool/check_no_material.sh`），不要对整个 `app/lib` 跑 `dart format`，构建号只能往上加。

## 检查

```bash
npx -y bun@1.4.4 test
npx tsc --noEmit -p .
npm run build
npm run e2e        # 网页端到端测试（Playwright：起本地服务，跑划线、讨论、查词、词库、我的笔记）
cd app && flutter analyze && flutter test && bash tool/check_no_material.sh   # 动了 App 时
```

本机网站用 8788 端口（8787 留给别的进程）：`DEV_DB=.local/oj-test.sqlite PORT=8788 npx -y bun@1.4.4 scripts/dev.ts`。判题服务和 Forgejo 的起法见 README「本机运行」。

## 本机状态备忘

- 只有一个工作目录 `HIEU-HINA`，当前分支 `feat/motion`，2026-12-25 本机改动已提交并合并 `origin/main`，未推送。
- 两个旧 stash（`oj work`、`oj work 2`）内容已核对并入，等负责人说「删」。
- 本机、不进仓库的东西：`.staging/`（课程和题库缓存、Python 环境、截图、`docs-archive/` 旧文档存档）、`.local/`（本机数据库、判题数据 `judge-data/`、Forgejo 开发数据）。判题数据备份在 `~/1_Shanmoew/600_Coding/judge-data-backup-2026-12-06.tar.gz`。

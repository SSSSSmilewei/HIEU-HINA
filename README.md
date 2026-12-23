# 海纳协会学习平台

智慧算法网络协会（INAA，也叫海纳协会，湖南涉外经济学院）自主开发的学习与管理平台。网址 <https://study.shanmoew-denied.win>（将来迁到学校服务器，域名 `hina.club`）。

定位是通用的高校协会平台，先在本协会做出来；做成「本地的 GitHub」，要工业化、不像玩具。
一句话目标：**一个对编程完全没有基础的人，只用这个平台就能完整学完 CS61A；学员做的所有东西最后都在自己的仓库里。**

## 平台能做什么

**给学员**
- **学课程**：118 门公开课的目录（来自 csdiy.wiki），其中 CS50x、Missing Semester、CS61A、CS61B、CS61C、MIT 18.01、MIT 18.06 的讲义、视频、练手题都在站内；「知识块」把一个方向的课画成网状路线图。
- **做作业**：CS61A / CS61B 的 lab、homework、讨论课、项目在站内的做题界面（像 VSCode 的编辑器 + 终端）里写、运行、提交，服务器判题，给出 OJ 式结果；也能用 VSCode 插件在自己电脑上写。
- **刷题**：独立的刷题区，现有 516 道 Codeforces 真题，C 语言优先；以后按知识点做成探险式闯关。
- **代码仓库**：每人在协会的 Forgejo（自建的 GitHub）上有真的 Git 仓库，作业和刷题通过的代码自动提交进去；个人主页 `/u/用户名` 照 GitHub 做，贡献图就是往仓库提交的热力图。
- **划线与讨论**：像读书软件一样在讲义上选中文字划线、写想法、发起讨论，同学和管理员回复，也能请 AI 回答；选中英文单词查词，生词本按间隔重复复习（`docs/annotations.md`）；做题时有分级提示和 AI 助教（考试期间都停用）。
- **协会事务**：晚自习拍照签到、请假、看公告、报名比赛；开场动画介绍协会，结尾是新生报名表。
- **外观**：Material You 和液态玻璃两套皮肤、9 套配色、可换字体、深浅色。

**给管理员**：后台管今日签到、给学校的签到表、请假审批、新生报名、成员与邀请码、钉子收件箱、公告、做题卡点看板、排行系数。

## 系统架构

平台分三条功能线，共用一个底座，外观贯穿全部页面。**功能树上每个分支在 `docs/` 有一份文档**，写这一块的定位、负责人的决定、已有功能、规划功能、待定事项和代码备忘。

```
海纳学习平台
├── 学习线 ─────────── docs/learning.md    课程目录 · 知识块 · 钉子 · 讲义与学习间 · 三档语言 · 作业包
│                                          CS61A/B/C · MIT 数学 · 闯关 · 考核 · 课程制作标准
│   └ 阅读 ────────── docs/annotations.md 划线与讨论（原蓝色钉子） · 查词 · 词库 · 跨平台客户端
├── 刷题线 ─────────── docs/practice.md    权威真题题库 · 知识点模块 · 探险模式（和学习线内容互不引用）
├── 底座
│   ├── 账号与社区 ─── docs/account.md     账号 · 可见范围 · 签到请假 · 公告招新 · 开场动画 · 协会页 · 个人主页 · 后台
│   ├── 做题与仓库 ─── docs/workspace.md   做题界面 · 判题服务 · Forgejo 仓库 · VSCode 插件 · 热力图 · 卡点看板
│   ├── AI ─────────── docs/ai.md          钉子回答 · 作业台提示与辅导 · 评语（改为学生自填密钥）
│   ├── 排行 ───────── docs/ranking.md     暂停，待专题讨论
│   ├── 服务器 ─────── docs/server.md       学校服务器 · 蛟龙预备栈与接管 · 域名备案 · D1 迁移
│   ├── 部署与工程 ─── docs/deploy.md      Cloudflare 部署 · Forgejo 运维 · 合并上线 · 代码健康
│   └── App ────────── docs/app.md         跨平台客户端（安卓、iOS、Windows、Linux、macOS）
└── 外观 ───────────── docs/appearance.md  皮肤 · 配色 · 字体 · 动效 · 导航栏 · 圆角
```

| 分支 | 主要代码 |
| --- | --- |
| 学习线 | `content/courses/`、`content/blocks/`、`content/oj/assignments/`、`content/exams/`、`content/levels/`、`scripts/courses/`、`scripts/oj/cs61a.py`、`cs61b.py`、`src/client/practice/`、`src/client/levels/` |
| 阅读 | `src/client/reader/`、`src/client/components/Pins.tsx`、`src/client/pages/Vocab.tsx`、`src/worker/api/pins.ts`、`src/worker/api/vocab.ts`、`scripts/dict.py`、`public/dict/` |
| 刷题线 | `content/oj/problems/`、`scripts/oj/codeforces.py`、`translate.py`、`src/shared/ojBank.ts`、`src/client/pages/OjBank.tsx` |
| 账号与社区 | `src/worker/api/`（auth、attendance、leaves、applications、notices、profile、admin…）、`src/client/pages/`、`intro/` |
| 做题与仓库 | `src/client/ide/`、`src/worker/api/oj.ts`、`judge/`、`src/worker/forgejo.ts`、`src/worker/heatmap/`、`vscode/` |
| AI | `src/worker/ai.ts`、`src/worker/api/ojAi.ts`、`src/worker/api/pins.ts` |
| 排行 | `src/shared/ranking.ts`、`src/worker/api/ranking.ts` |
| 部署与工程 | `wrangler.jsonc`、`src/worker/db.ts`、`scripts/build.mjs`、`deploy/forgejo/`、`.github/workflows/` |
| 服务器 | `deploy/standby/`、`scripts/dev.ts`（`LOCAL_INTERCEPT_PUSH` 开关） |
| App | `app/` |
| 外观 | `src/client/styles/`、`src/shared/palettes.ts`、`src/client/components/Shell.tsx`、`src/client/router.tsx` |

## 技术组成

| 部分 | 在哪 | 技术 | 现在部署在 |
| --- | --- | --- | --- |
| 网站 | `src/client/`（React 页面）、`src/worker/`（接口）、`src/shared/`（前后端共用） | Cloudflare Workers + D1 数据库 + R2 存储 | 推到 `main` 自动上线 |
| 判题服务 | `judge/` | bun 服务 + go-judge 沙箱（Docker） | 只在本机 |
| 代码仓库 | `deploy/forgejo/` | Forgejo | 只在本机 |
| VSCode 插件 | `vscode/` | TypeScript，打包成 `.vsix` | 网站「我的仓库」页下载 |
| App | `app/` | Flutter + flutter_miuix | GitHub Actions 打包五个平台（推 `app/**`、`claude/**` 分支或 `app-v` 标签） |
| 开场动画 | `intro/`（源）→ `public/intro/index.html`（打包结果要提交） | 原生 JS 静态页 | 随网站 |
| 内容 | `content/` | JSON + Markdown，构建时校验并打包 | 随网站 |

## 目录

```
src/client/          网页（React）：pages/ 页面、ide/ 做题界面、practice/ 练手题判题、levels/ 闯关、styles/ 皮肤和动效
src/worker/          接口（Cloudflare Worker）：api/ 各接口、db.ts 数据库结构（启动时自动迁移）、heatmap/ 热力图来源
src/shared/          前后端共用：课程包、知识块、题目格式、判题结果、排行、配色等
content/             内容源文件：courses/ 课程、blocks/ 知识块、oj/ 作业包和刷题题、exams/ 测验、levels/ 闯关、schema/ 格式定义
scripts/             构建（build.mjs、oj.mjs、blocks.mjs、courses.mjs）、本机开发（dev.ts）、配色生成、插件打包；
                     courses/ 各课的生成脚本和译文源稿；oj/ 作业包和题库导入、翻译脚本
judge/               判题服务（src/）、沙箱镜像（sandbox/）、判题脚本（harness/）、JUnit 依赖（jars/）
deploy/forgejo/      Forgejo 一键安装、判分运行器、示例作业
vscode/              VSCode 插件
app/                 跨平台客户端（Flutter）
intro/               开场动画源文件；全部文案.md 是动画台词的定稿
public/              原样发布的静态文件（字体、开场动画打包结果）
tests/               测试（bun test，39 个文件）
docs/                分支文档（见上面的功能树）
```

`content/` 和 `scripts/courses/` 下的 `.md` 是课程内容，`intro/全部文案.md` 是动画台词，`vscode/README.md` 是插件详情页的文案，`deploy/forgejo/examples/hello-assignment/README.md` 是示例作业的题面，`app/.claude/skills/` 是给 AI 写 App 时查的组件说明——这些都是数据或工具资料，不是开发文档。

## 本机运行

```bash
npm install
npm run dev:bun                    # 构建前端，用 bun:sqlite 模拟 D1，http://localhost:8787
# 或者：DEV_DB=.local/oj-test.sqlite PORT=8788 npx -y bun@1.4.4 scripts/dev.ts

# 判题服务（要 Docker）
docker compose -f judge/docker-compose.yml up -d
JUDGE_TOKEN=至少16个字符 JUDGE_DATA_DIR=.local/judge-data npx -y bun@1.4.4 judge/src/server.ts
# 网站的 .dev.vars 里写 JUDGE_URL=http://127.0.0.1:8790 和同一个 JUDGE_TOKEN

# Forgejo（第一次：cd deploy/forgejo && bash scripts/setup.sh）
docker start hiana-forgejo-dev

npx tsx scripts/schema.ts          # 改了课程包 / 知识块 / 题目格式后重新生成 JSON Schema
```

发布前三道检查（全过才能提交）：

```bash
npx -y bun@1.4.4 test
npx tsc --noEmit -p .
npm run build
```

App：`cd app && flutter analyze && flutter test && bash tool/check_no_material.sh`。

Worker 的密钥和变量、HTTPS 规则、Forgejo 运维见 `docs/deploy.md`；判题服务的接口和环境变量见 `docs/workspace.md` 第 7 节。

## 现在到哪了（2026-12-06）

- **线上**：还是 11-26 的版本。
- **本机**：第 2 版在 `feat/motion` 分支（由 `feat/oj-cs61a` → `feat/material-you` → `feat/profile` → `feat/motion` 一条接一条，都没合并到 `main`），工作区还有大量没提交的内容（CS61C 重建、CS61B 作业包、JUnit 判题、刷题区重建、文档重整）。负责人定：做完后一次提交，本机合并后开一个大 PR。
- **判题和仓库**：只在本机跑过；最终整站迁到学校服务器，不再依赖 Cloudflare。

## 路线图

每个阶段的细节在对应分支文档的「规划功能」一节。【低端】= 交给便宜模型批量做；【负责人】= 要负责人亲手办或点头；【讨论】= 先开专题讨论。

| 阶段 | 内容 | 细节 |
| --- | --- | --- |
| A 第 2 版收尾 | 评审遗留第一批（已修 7 项，还剩隐藏用例报错、zod 拆包、插件令牌）；AI 改学生自填密钥；动效和配色收尾；CS61A 只留 2026 春季；用报名表补班级；查 Cloudflare 预览构建失败 | `workspace.md` 9、`ai.md` 4、`appearance.md` 7、`learning.md` 4、`account.md` 4、`deploy.md` 4 |
| B 内容铺开 | 中文 / 英文 / 中英对照三档切换；翻译流水线【低端】；CS61A 隐藏测试和提示（先做 lab01 样板）；CS61B、CS61C 铺开；学习功能 | `learning.md` 4 |
| C 刷题区 | AtCoder、CSES 导入；题面翻译【低端】；知识点标签；探险模式；判题扩语言 | `practice.md` 4 |
| D 专题讨论【讨论】 | 闯关式学习；排行算法；协会介绍、新生路线、公众号、获奖口径、证书 | `learning.md` 6、`ranking.md` 5、`account.md` 5 |
| E 服务器与迁移 | 预备栈（12-10 已建成，待补数据、密钥、HTTPS）→ 网站可移植改造 → 运行环境自托管 → 申请学校服务器、配 `hina.club`、备案 → 整站迁移 | `server.md` |
| F 合并与大 PR【负责人】 | 一次提交 → 本机合并四条分支 → 开大 PR → 上线逐页检查 → 清理旧分支 | `deploy.md` 4 |

建议顺序：A（和 C 并行）→ D 的闯关讨论尽早插入 → B → E 服务器线（预备栈补齐）→ F → E 其余随学校服务器进度推进。

**等负责人定的事**：闯关学习的具体设计；排行算法；协会介绍等文案；哪些内容仅协会成员可见；过渡环境要不要先对学员开放；两个旧 stash 删不删。

## 许可

代码使用 MIT 许可。内容：

- 课程目录与介绍：[csdiy.wiki](https://github.com/PKUFlyingPig/cs-self-learning)，MIT。
- CS50x 讲义与习题：© Harvard CS50，CC BY-NC-SA 4.0；中文翻译同协议。
- Missing Semester：© MIT，CC BY-NC-SA 4.0；中文翻译与解答来自 missing-semester-cn，同协议。
- CS61A 讲义译文：csfive/composing-programs-zh，CC BY-NC-SA；CS61C 官方笔记 CC BY-NC-ND；MIT 18.01、18.06 来自 MIT OCW，CC BY-NC-SA。
- 刷题题目：Codeforces 题目版权属出题人，经 HuggingFace `open-r1/codeforces` 数据集收录，每题标原题链接，非商用，被要求即下架（`docs/practice.md` 第 6 节）。
- 字体：更纱黑体、Fusion Pixel、Roboto Flex，均为 SIL OFL 1.1。
- 机器翻译的译文为非官方翻译，仅限本校非商业学习，版权归原作者。

非商业使用，仅供协会学习。

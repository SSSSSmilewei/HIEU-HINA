# AGENTS.md · 给接手的人和 AI 的入口

这个仓库是海纳协会（智慧算法网络协会，INAA）的学习平台：网站（Cloudflare Workers + D1 + React）、判题服务（`judge/`）、代码仓库服务（Forgejo，`deploy/forgejo/`）、VSCode 插件（`vscode/`）和学员端 App（`app/`，Flutter + flutter_miuix）。

## 开工前

1. **先读 [`docs/guideline/overview.md`](docs/guideline/overview.md)**：平台全貌、架构、命令、规矩、文档地图、现在到哪了、等负责人定的事。
2. 用 sdd 的 story 技能整理思路（负责人认可的做法）：需求在 `docs/prd/`，执行在 `docs/story/`；`/story update` 改需求（PRD 出新版本，不覆盖旧的），`/story start <编号>` 做一个故事，提交前 `/story review`。
3. 写代码前查 [`docs/guideline/code-notes.md`](docs/guideline/code-notes.md)（各功能在哪些文件、踩过的坑）；写课程内容前读 [`docs/guideline/course-standard.md`](docs/guideline/course-standard.md)。

## 最要紧的几条规矩（全文在 overview 第 4 节）

- 回复和文案一律用简体中文；界面文案正式、完整。
- **不经同意不部署、不提交、不推送。** `main` 连着 Cloudflare 自动构建，推到 `main` 就是上线。`git add` 只加具体文件，仓库是公开的。
- 负责人没说「做」就只讨论；只做被要求的范围；小细节按推荐默认值自己定，记进 PRD 的「AI 自定、待复核」。
- 迁移只做加法；旧接口路径不改（旧版 App 还在调）。
- App 里禁止 Material 控件；不要对整个 `app/lib` 跑 `dart format`。
- 发布前：`npx -y bun@1.4.4 test`、`npx tsc --noEmit -p .`、`npm run build`；App：`flutter analyze`、`flutter test`、`bash tool/check_no_material.sh`。

## 文档放哪

需求和决定只写进 `docs/prd/`，进度只写进 `docs/story/`，规矩和现状写进 `docs/guideline/overview.md`。不要再新建零散的说明文档。旧文档已于 2026-12-01 删除，需要查来龙去脉时看 git 历史（提交 `795248b` 及以前）。

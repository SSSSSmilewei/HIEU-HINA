# 分支：App（学员端，暂停）

> 架构位置：底座的一部分（总图见根目录 `README.md`）。
> 最后整理：2026-12-06。改这份文档时在文末「变更记录」加一行，不另起新文件。

## 1. 定位与边界

安卓学员端，Flutter + flutter_miuix（HyperOS 风格）。**2026-12-06 起暂停**：先做好网页端，App 以后成体系再做。

## 2. 负责人的决定

| 日期 | 决定 |
| --- | --- |
| 11-10 | 不动 App，除非负责人明确要求 |
| 11-30 | 手机 App 暂时不管外观（仍是 HyperOS 风格） |
| 12-06 | **关掉 App 随 `main` 自动发版**；App 代码暂不动；以后成体系再做 |

## 3. 已有功能（0.5.0）

- 课程分类、课程页（介绍与资源 / 课程内容）、条目页（选择和填空原生作答，代码题跳网页）、知识块卡片和大纲、长按段落钉问题、校内 / 校外账号、协会介绍、签到。
- 版本号 0.x.x（内测），构建号只能往上加；服务器 `/api/app/version` 对旧版 1.x 回 `latest: 1.99.0`。
- 本地升级：App 内下载并打开系统安装器；安装包走本站 `/api/app/apk` 转发 GitHub Releases。
- 工作流打通用包和按芯片分的三个小包。12-06 起只有 `app/` 开头的分支、`app-v` 开头的标签或手动运行才打包（`.github/workflows/app.yml`）。

## 4. 以后成体系再做时要处理的

- `app/pubspec.yaml` 没有 `version:` 行（恢复 `0.5.1+8`），删掉 GitHub 上坏的 `app-v` 发布，CI 加检查。
- 删场地签到和 CS50x 证书界面，补「我已完成」。
- 用户名注册和补填、请假入口、显示公式、做标记、选文件导入课程包、平板侧边导航。
- 和网站同步的约 42 处旧文案。
- 网页和 App 怎么统一（AI 建议签到、首页、通知留原生，课程等用网页视图）。
- 评审遗留：巨石文件、测试覆盖、全局错误兜底。

## 5. 代码备忘与坑

- 禁止 Material 控件（`app/tool/check_no_material.sh`）；不要对整个 `app/lib` 跑 `dart format`。
- 发布前：`flutter analyze`、`flutter test`、`bash tool/check_no_material.sh`。
- 钉子位置标记和网页同一套规则（`app/lib/widgets/markdown_view.dart`）。
- 只有 `lib/app/miuix_root.dart` 可以 import `material.dart`（`MaterialApp` 和透明 `Material` 只作底座，flutter_miuix 的输入框依赖它们）；其他文件只 import `flutter/widgets.dart` 和 `flutter_miuix`。
- 写组件参数前先查 `app/.claude/skills/flutter-miuix/references/`（flutter_miuix 官方附带的组件说明，Apache-2.0，给 Claude Code / Codex 读的工具资料，不是项目文档），不要凭记忆猜。

## 6. 开发手册（原 `app/README.md`）

**第一次运行**：仓库里只有 `lib/` 和配置，安卓 / iOS 工程目录本地生成一次（不覆盖已有代码）：
```bash
cd app
flutter create . --org win.shanmoew --project-name hiana_app --platforms=android,ios
flutter pub get
flutter run
# 国内网络：export PUB_HOSTED_URL=https://pub.flutter-io.cn FLUTTER_STORAGE_BASE_URL=https://storage.flutter-io.cn
# 连本机后端：仓库根目录 npm run dev:bun，然后 flutter run --dart-define=HIANA_API=http://10.0.2.2:8787
```
`android/`、`.metadata` 等生成文件已写进 `.gitignore`，CI 每次重新生成，不要提交。

**目录**
```
lib/main.dart
lib/app/          miuix_root.dart 根组件（唯一 import Material 的地方）、hiana_page.dart 页面骨架（可折叠大标题、下拉刷新、安全区）、
                  home_shell.dart 底部导航 + 左右滑动切换（启动时检查强制更新）、page_transition.dart HyperOS 式页面推入
lib/core/heatmap.dart   热力图日期与分档（移植自 src/shared/heatmap.ts）
lib/data/         接口模型、网络客户端、令牌存储、状态；admin.dart 后台接口；local_library.dart 本机导入的课
lib/features/     auth、home、checkin、profile、courses、notices、pins、start、admin、web（内嵌网页）、about
lib/widgets/      分组卡片、提示卡片、热力图；kit.dart 列表行、确认框、要登录才能看的图片
```

**和网站的接口**：App 和网站共用接口。请求头带 `X-Hiana-Client: app` 时，登录接口在返回体里给 `token`，之后用 `Authorization: Bearer <token>`；`GET /learn/<课>/course.json`、`/learn/<课>/<页>.md` 取课程包和讲义原文（发布的课程包走 `GET /api/packages/<课>`）；`GET /api/association` 协会介绍；`GET /api/app/version` 检查更新。只能在浏览器里跑的（代码题、开场动画、签到表、课程包格式说明）在内嵌网页打开，`lib/features/web/web_page.dart` 把令牌写进 `hiana_s` Cookie。

**发布**（暂停中）：工作流打 APK 发 Releases 后，在数据库 `settings` 表改三项：`app_latest_version`（最新版本号）、`app_min_version`（低于它强制更新）、`app_apk_url`（留空，默认走本站 `/api/app/apk`）。版本号内测期间 `0.x.x`，`pubspec.yaml` 的构建号只能往上加（1.3.1+5 之后是 0.4.0+6），否则不能覆盖安装；旧 1.x 版不带 `?scheme=0` 请求 `/api/app/version`，服务器告诉它最新是 `1.99.0`。

## 7. 设计说明（原 `app/DESIGN.md`）

- 以 miuix / HyperOS 规范为准：颜色、字号、圆角、动效都用 flutter_miuix 的主题角色，不自己写色值。
- 只有一个「花力气」的视觉元素：**学习热力图**（首页 17 周迷你版，「我的」页总览加分平台小图，点格子看当天次数；颜色取主色五档深浅）。其余保持 HyperOS 原样：分组卡片、可折叠大标题、底部三个标签；不加渐变、阴影和装饰插图。
- 所有页面套 `HianaPage`：大标题和列表共用一个滚动行为（否则折叠不联动）；两侧让出刘海和挖孔；标签页底部让出导航栏高度。三个标签放在横向分页器里，左右滑动也能切换。
- 文案：按钮写清会发生什么（「打卡」「激活账号」「绑定并同步」），成功提示对应写；错误直接显示后端返回的中文说明；不写「请」「成功地」「简单」，不用感叹号。提示卡片（`NoticeCard`）出错用 error 角色、普通说明用 secondary 角色。
- 参考过（只学结构和交互，没复制代码，它们是 GPL / AGPL，本仓库 MIT）：NexioSchedule（页面骨架、标签分页）、KernelSU 管理器的 Miuix 主题（警告卡片）、Mishka（设置页分组）、awesome-miuix 清单。

## 8. 评审遗留（App 暂停，恢复时处理）

- P1-17：App 里的场地签到（`features/checkin/checkin_page.dart`）和 CS50x 证书表单（`features/start/start_page.dart` 的 `_CertForm`）服务器已回 409 / 410；删证书界面时**必须同时补「我已完成」**（App 里没有调用 `/api/start/done/cs50x`），否则新生任务卡死一项。
- P2：巨石文件（`models.dart` 990 行、`ui.dart` 922、`profile_page` 911、`home_page` 791、`markdown_view` 750）；测试 405 行对 1.9 万行（`api_client` 错误分支、`compareVersion`、签到阶段边界没测）；`kindLabel` 两处定义文案不一（「场地」和「大创场地」）；`check_no_material.sh` 的 Icons 检查按整行排除有漏报；`main()` 没有 `runZonedGuarded` / `FlutterError.onError` 全局兜底。
- 原 README「还没做」：平板和折叠屏用侧边导航栏（`MiuixNavigationRail`）；iOS 只保证模拟器能跑；签到表打印要在浏览器里开；导入课程包只能粘贴 JSON。

## 变更记录

| 日期 | 改了什么 |
| --- | --- |
| 2026-12-06 | 并入 `app/README.md`（第 6 节）、`app/DESIGN.md`（第 7 节）、旧根 README 的 App 接口说明、评审的 App 遗留（第 8 节） |
| 2026-12-06 | 新建：合并原 `platform.md` 第 8 节、`code-notes.md` 的 App 部分、评审的 App 问题，以及 12-06 的决定 |

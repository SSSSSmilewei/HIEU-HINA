# 分支：服务器（学校服务器、蛟龙预备栈与接管、域名与备案、数据迁移）

> 架构位置：底座的一部分（总图见根目录 `README.md`）。
> 最后整理：2026-12-10。改这份文档时在文末「变更记录」加一行，不另起新文件。

## 1. 定位与边界

服务器这条线归这里：学校服务器的申请与上线、蛟龙预备栈（热备与接管）、域名（`hina.club`、备案、旧域名切换）、D1 存量数据迁移。部署与工程方法（Worker 密钥表、HTTPS 规则、Forgejo 运维手册、合并上线、代码健康）仍在 `docs/deploy.md`；判题和 Forgejo 的「功能」在 `workspace.md`。

三个角色（12-10 定）：

| 角色 | 日常 | 挂了的时候 |
| --- | --- | --- |
| 学校服务器（正式，待批 + 备案） | `study.hina.club` 指它，一切跑它上面，校内毫秒级 | 蛟龙顶上 |
| 蛟龙（测试场 + 热备） | 平时就是开发测试机 | 一键点火接管，DNS 一切，最长 10 分钟生效 |
| 旧版 Worker 站（`study.shanmoew-denied.win`） | 24 小时在线的公网门面 | 学校和蛟龙都挂时的最末级兜底 |

## 2. 负责人的决定

| 日期 | 决定 |
| --- | --- |
| 11-30 | 先在本地做成形，再统一上线 |
| 12-02 | 判题必须有真正的服务器 |
| 12-06 | **最终完全不依赖 Cloudflare**：网站、数据库、判题、Forgejo、浏览器运行环境全部放学校服务器 |
| 12-06 | 学校表示全力支持；域名用负责人在阿里云买的 `hina.club` |
| 12-10 | 蛟龙定位为测试场 + 热备：学校服务器不管用时在蛟龙上跑全套顶上；预备栈按最终形态（Bun + SQLite）跑 |
| 12-10 | `hina.club` 的 DNS 托管留在阿里云（不迁 NS）；RAM 子账号只给 `AliyunDNSFullAccess` |
| 12-11 | **公网门走 Cloudflare（修改 12-10 的「DNS 留阿里云」）**：`hina.club` NS 迁到 CF（阿里云只管续费）；`study.hina.club` 走 CF Tunnel 校外门（秒级延迟已接受，根治=学校服务器）；`hieu.hina.club` 直连 10.30.x 校内门；MC 留校内（CF 免费不代理 TCP）；旧 Worker 站降为兜底。双门同一个后端（蛟龙/学校），不坊数据 |

## 3. 现状（2026-12-10 实测）

### 蛟龙预备栈：已建成并实测 ✅

- `deploy/standby/`：4 个**用户级** systemd 单元（沙箱、判题 8790、Forgejo dev 容器 3310、平台 8787 + 专用库 `.local/standby.sqlite`）加 `hiana-standby.target` 总开关。
- 安装 `bash deploy/standby/install.sh`；点火 `systemctl --user start hiana-standby.target`；体检 `bash deploy/standby/status.sh`；熄火 `systemctl --user stop hiana-standby.target`。
- 实测（12-10）：平台 `{"ok":true}`（standby 库自动建 47 张表）、判题 `{"ok":true,"problems":1196}`（判题→沙箱→题库整链路通）、Forgejo HTTP 200；验证完已停、端口已还（8787 是共享端口）。
- `deploy/standby/takeover.py`：切 `study.hina.club` 的 A 记录（阿里云 DNS API，TTL 600）——**尚未联调**，钥匙 `~/.config/hiana-standby/aliyun.env` 未配。
- 不设开机自启；机器是笔记本，关机休眠即服务停，接管期间别合盖。

### 线上（Cloudflare）

- 线上仍是 11-26 的版本（Worker `hiana-association`，推 `main` 即上线）。本机 wrangler 未登录，导 D1 前负责人先跑一次 `npx wrangler login`。
- D1 `hiana-association-db` 是 **v14**（本地代码 v25）：users 45、applications 54、invite_codes 67、files 45（约 3.25 MB，**账号没开通 R2，文件全存在 D1**，导出即全部带走）、attendance 23、unit_progress 11。里面多少是测试账号：不确定；导出文件含个人信息，不进仓库。
- 生产密钥只写不读：`WXPUSHER_SPT`、AI 密钥找负责人手里的原件；`GITHUB_TOKEN` 重新生成；`session_secret` 在 D1 的 settings 表里，随导出带走（意味着用导出数据起预备栈，登录不掉线、bindings 能解密）。

### 域名

- `hina.club`：11-30 阿里云注册，到期 2027-11-30。clientHold **已于 12-11 解除**：实名认证与注册人邮箱（Gmail）验证当日过审，注册局放行，公网解析恢复；`mc.hina.club` 的 A + SRV 已生效（阿里云 DNS 服务中）。
- 旧域名 `study.shanmoew-denied.win`：计划保留并跳转；**VSCode 插件和 App 写死了它**，跳转时要实测接口请求。
- 备案：计划做（.club 在可备案后缀白名单内，以阿里云核验为准），负责人自行办理，大约数周到三个月；备案主体要问学校。域名在境内注册商（阿里云）这一前提已满足。

## 4. 接管流程（学校服务器挂了的那天）

> 12-11 双门方案后：`takeover.py`（阿里云 DNS API）退役，切门改为 Cloudflare 侧操作（隧道指回 / `study` 记录切换）；其余步骤不变。

1. `systemctl --user start hiana-standby.target` —— 全栈点火，不用记别的命令。
2. `python3 deploy/standby/takeover.py --ip <蛟龙当时可达的 IP>` —— 切 `study.hina.club` 解析，最长 10 分钟全网生效。内网 IP（如 10.30.x）只有校园网内能访问；公网访问能不能成立取决于备案和学校公网方案。
3. `bash deploy/standby/status.sh` 三处体检。
4. 学校服务器修好后 `takeover.py --ip <学校服务器 IP>` 归还。

接管前必须补齐三样，缺一样就是「点得着火但接不了班」：

1. **公网 HTTPS**：代码 12-11 起认 `X-Forwarded-Proto`（`src/worker/index.ts`），反代后不再无限 308；校内门由 `deploy/cf/` 的 Caddy（8443）终结 TLS。
2. **生产数据**：`standby.sqlite` 是空库，直接切过去用户看不到账号、还会产生分叉数据。用 `wrangler d1 export` 导出 → 灌入 → 启动时自动从 v14 迁到 v25（迁移纯加法、无 DROP/RENAME）；切换时先停旧站写入，避免两边分叉。
3. **生产密钥**：`.dev.vars` 只有本机值，`WXPUSHER_SPT` 等真实密钥在 Cloudflare 那边（只能写不能读，找原件或重新生成）。注意 `LOCAL_INTERCEPT_PUSH=0` 会让预备栈真发微信推送。

## 5. 待办（按优先级，谁卡着标谁）

| # | 事项 | 谁 |
| --- | --- | --- |
| 1 | 阿里云解除 `hina.club` 的 clientHold（实名认证） | 负责人 |
| 2 | `npx wrangler login` → 导 D1 基线 → 灌 standby.sqlite → v14→v25 迁移实测演练（预备栈当场从空壳变带真实数据） | 负责人点一下，AI 接手 |
| 3 | ✅ 已完成（12-11）：`index.ts` 认反代头（逗号取首值），https 测试 5→8 条，bun 450/0、tsc、build 三道门禁复验全绿 | AI |
| 4 | 收集密钥原件（`WXPUSHER_SPT`、AI key；`GITHUB_TOKEN` 重新生成） | 负责人 |
| 5 | CF API 令牌（`~/.config/hiana-door/`）+ cloudflared 隧道联调；NS 迁 CF 后 `takeover.py` 与阿里云 RAM 钥匙不再需要 | 负责人登录 CF，AI 联调 |
| 6 | 判题对外加固（镜像锁版本、开令牌） | AI，对外暴露前 |
| 7 | 数据热备：学校服务器落地后定时拉库和 Forgejo 仓库到蛟龙 | 学校服务器落地后 |
| 8 | CF 加域名 `hina.club` → 阿里云 NS 切到 CF → CF 上重建/核对记录（mc A+SRV、hieu、study） | 负责人登录 CF，AI 操作 |
| 9 | `deploy/cf/` 门面单元（cloudflared、Caddy、acme.sh 证书）联调 → 路由器 80/443 DNAT → 双门实测 | AI |

## 6. 向学校申请的配置（从 deploy.md 迁来）

按 100–200 名同学、比赛时 50–100 人同时提交估算；占资源的主要是判题，每个同时判的提交约 1 核、几百 MB。最好两台虚拟机，一台跑判题，一台跑网站和 Forgejo；只给一台就按两台之和申请。

| 项目 | 判题 | 网站 + Forgejo |
| --- | --- | --- |
| CPU | 最低 4 核，建议 8 核 | 最低 4 核，建议 8 核 |
| 内存 | 最低 8 GB，建议 16 GB | 最低 8 GB，建议 16 GB |
| 硬盘 | 最低 100 GB SSD，建议 200 GB | 最低 200 GB SSD，建议 500 GB |
| 系统 | Ubuntu 22.04 / 24.04 或 Debian 12，x86_64，root、SSH、能装 Docker | 同左 |

网络：每台一个固定校园网 IP；能访问国内软件镜像源；开 80、443，22 只对校内；争取校外访问（公网端口或学校二级域名，否则走隧道），带宽 10–20 Mbps。其他：每天自动备份、保留 7–30 天；1–2 名同学维护。要问学校：能否开公网端口、能否访问外网、备案主体、是否 7×24 小时。给信息中心的书面方案讲清三件事：只跑判题和代码仓库、沙箱和内网隔离、有人负责维护。

上线日清单（学校服务器就位后）：装系统、Docker → 跑 `deploy/standby/install.sh` 或等价部署 → D1 导出灌入 + v14→v25 迁移 → 所有密钥重新生成（含 Forgejo）→ `takeover.py` 把 `study.hina.club` 指过去 → 旧域名跳转、实测 VSCode 插件和 App → 每日异地备份 → 判题对外加固（deploy.md 第 7 节「正式上线前必办」）。

## 7. 待定与待拍板

- **E-1 过渡环境：作废（12-11 负责人定双门方案）**——CF 只当门面（隧道），网站本体不回 Cloudflare Workers，「网站留 CF」不成立。
- 学校服务器：IP、配置、公网可达性、公网端口或学校二级域名——都要问学校，现在只有「全力支持」一句话。
- 备案主体、备案时间表——负责人与学校定。
- 12-08 列出的过渡环境进度和上线阻塞项，切到服务器线后要重新复核一遍。

## 8. 代码备忘与坑

- 308 重定向豁免 localhost，12-11 起认 `X-Forwarded-Proto`（逗号取首值，`index.ts`）。遗留小坑：`scripts/dev.ts` 对该头是严格等值匹配（不认逗号列表）、`session.ts` 的 Cookie `Secure` 标记依赖 dev.ts 先把 URL 重写成 https——代理若拼逗号列表会漏，双门联调时把三处统一。
- Fedora SELinux 拦 systemd **系统级**单元执行 `~/.local/bin/bun` 和读 `.dev.vars`，所以预备栈用**用户级**单元；`Linger=no`，没登录会话时用户管理器不在。
- 8787 是共享端口（新旧两代本机 dev 都用它）：预备栈验证完 `systemctl --user stop hiana-platform hiana-judge hiana-forgejo` 还端口；停沙箱单元会 `compose down`，别人在用就别停。
- `takeover.py` 必须显式给 IP：本机开着 Clash，自动探测公网 IP 会拿到代理出口，写错记录比不切更糟。
- `scripts/dev.ts` 的推送拦截由 `LOCAL_INTERCEPT_PUSH=0` 关闭（预备栈在用）；开发时默认只打印不真发。
- `git add` 只加具体文件；D1 导出文件含个人信息，不进仓库、不发群里。
- 沙箱镜像还是 `latest` 且没开令牌（`deploy.md` 第 6 节），对外前要改。

## 变更记录

| 日期 | 改了什么 |
| --- | --- |
| 2026-12-10 | 新建（服务器线从 `deploy.md` 分出来）：迁来向学校申请的配置（原 deploy.md 第 5 节）和迁移规划；记入蛟龙预备栈（同日建成、三处实测全绿）、与另一 AI 的对账结论（`hina.club` clientHold、308 重定向、D1 v14 数据量）；接管流程、待办优先级、待拍板事项成文 |
| 2026-12-11 | clientHold 当日解除（实名+邮箱验证过审、注册局放行、mc 记录公网生效）；负责人定双门方案：NS 迁 CF、`study`=CF Tunnel 校外门、`hieu`=校内直连、MC 留校内，三条旧记录随之修改；待办 #3 反代头改造批准开工，新增 #8 NS 切换、#9 门面联调 |
| 2026-12-11（晚） | 反代头改造完成并独立复验（`index.ts` 认 `X-Forwarded-Proto`，https 测试 5→8，复跑 bun 450/0、tsc 零错）；`deploy/cf/` 门面 8 份文件落地（cloudflared 隧道单元、校内门 Caddy 8443、acme.sh 签发+timer、install/status），`bash -n`、`systemd-analyze verify`、真 caddy 二进制实测全过；门面点火等 CF 登录（加域名、切 NS、建隧道） |

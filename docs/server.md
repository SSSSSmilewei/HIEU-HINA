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
- 已设开机自启（linger + enable，12-12 凌晨；尚未做过真重启验证）；机器是笔记本，关机休眠即服务停，接管期间别合盖。

### 线上（Cloudflare）

- 线上仍是 11-26 的版本（Worker `hiana-association`）。12-11 发现：CF Workers Builds 自 PR #16 起在分支上 0 秒失败（PR #24 同样），且线上版本长期未变——「推 `main` 即上线」疑似实际不成立，以合并 #24 后实测为准；0.99 的真正上线在蛟龙双门，CF 侧部署链路待修（或改回手动 `wrangler deploy`）。本机 wrangler 未登录，导 D1 前负责人先跑一次 `npx wrangler login`。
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
| 2 | ✅ 已完成（12-11 深夜）：负责人点过 wrangler 授权；D1 导出 6.69MB（29 表、561 行 INSERT，文件 `.local/d1-export-20261211.sql` 含个人信息不进库）→ 灌入 `standby.sqlite` → API 请求触发 v14→v25 惰性迁移（29→47 表），users 45 / attendance 23 / invite_codes 67 与线上分毫不差；旧空库归档 `.empty.bak` | 负责人点一下，AI 接手 |
| 3 | ✅ 已完成（12-11）：`index.ts` 认反代头（逗号取首值），https 测试 5→8 条，bun 450/0、tsc、build 三道门禁复验全绿 | AI |
| 4 | 收集密钥原件（`WXPUSHER_SPT`、AI key；`GITHUB_TOKEN` 重新生成） | 负责人 |
| 5 | CF API 令牌（`~/.config/hiana-door/`）+ cloudflared 隧道联调；NS 迁 CF 后 `takeover.py` 与阿里云 RAM 钥匙不再需要 | 负责人登录 CF，AI 联调 |
| 6 | 判题对外加固（镜像锁版本、开令牌） | AI，对外暴露前 |
| 7 | 数据热备：学校服务器落地后定时拉库和 Forgejo 仓库到蛟龙 | 学校服务器落地后 |
| 8 | ✅ 已完成（12-12 凌晨）：负责人给 API Token 后全自动——`hina.club` 入 CF（zone `07421918c2f8e621e73d97bb7c786fcf`）、NS 已在注册局切到 `ada/steven.ns.cloudflare.com`+`steven.ns.cloudflare.com`（RDAP 确认生效，阿里云只留注册商身份管续费）、mc A+SRV / hieu A / study CNAME→隧道 四条记录重建 | 负责人给 Token，AI 操作 |
| 9 | ✅ 已完成（12-12 凌晨）：acme.sh DNS-01 证书一次签成（hieu.hina.club，2027-03 到期，timer 每日续期）；两扇门全链路实测 200（hieu 443→路由器 DNAT→Caddy 8443→8787；study→CF 边缘→隧道→8787，真实 DNS 公网 200）；路由器加 DNAT 80→8080/443→8443（照 mc-server 模板，fw4 自动生成回流规则）；蛟龙 firewalld 加开 8080/8443（MC 当年 25565 同款坑）；全部单元 enable + linger，开机自启 | AI |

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
- Fedora SELinux 拦 systemd **系统级**单元执行 `~/.local/bin/bun` 和读 `.dev.vars`，所以预备栈用**用户级**单元；`Linger=yes（12-12 已开：`loginctl enable-linger smilewei`，开机不登录也拉起用户级单元）`，没登录会话时用户管理器不在。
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
| 2026-12-11（深夜） | 0.99 大合并完成：20,628 个文件一次提交（`b58c440`），推送 `feat/motion`，开 **PR #24**（GitHub 检查全绿：Web&Worker 49s、App 1m43s、apk skip）；发现 CF Workers Builds 自 PR #16 起分支构建 0 秒失败、生产疑从未自动部署，待合并后实测；cloudflared 2026.12.0 与 caddy v2.11.9 已装 `~/.local/bin` |
| 2026-12-11（深夜·二） | D1 搬家实测完成：导出 6.69MB → 灌 `standby.sqlite` → 首个 API 请求触发 v14→v25 迁移（29→47 表），数据全对账（users 45 / attendance 23 / invite_codes 67），临时端口 8799 验证后关闭（`LOCAL_INTERCEPT_PUSH=1` 防夜间真发微信）；蛟龙库已带生产数据，`session_secret` 随库走、登录不掉线；注意迁移是惰性的——静态首页不触发，换库后要 curl 一次 `/api/*` |
| 2026-12-12（凌晨） | **双门全通，0.99 上线 hina.club**：CF Token 到手后全自动完成——域名入 CF、NS 注册局切换、四条解析、隧道 hiana-door（QUIC 双连接）、证书一次签成；预备栈四件套点火（平台 8787 挂真实生产数据、判题 8790 加载 1389 题、沙箱收编共享容器、Forgejo 3310），判题的 JUDGE_TOKEN 从 `.dev.vars` 对拷到 `~/.config/hiana-standby/judge.env`；路由器 DNAT、firewalld 开门、linger+enable 自启；`https://study.hina.club` 公网 200、校内门 `https://hieu.hina.club` 全链 200（蛟龙本机用域名测校内门会被自己 Clash 的 fake-ip 劫持，用 `curl --resolve hieu.hina.club:443:10.30.189.221` 才是真路径）。遗留：App/VSCode 插件仍写死 `study.shanmoew-denied.win`、判题真实提交冒烟测试、PR #24 合并 |
| 2026-12-12（夜·审计） | 负责人报「hina.club 打不开」并派 Opus 5.5 + Neon 4（Paseo 托管）双审部署。查实根因＝**裸域没有解析记录**（只建过三个子域）。审计发现并已修：① 裸域补记录后边缘对 apex SNI 拒绝握手（子域正常），改 CF 边缘 301 规则 hina.club/www→study（www 实测 301）+ www CNAME + 裸域占位 A 记录（192.0.2.0，redirect-only 标准姿势），apex 边缘收编挂探测器待同步；② **生产误用 `.dev.vars` 的开发版 SESSION_SECRET**（dev.ts 的 HW_ 前缀环境变量最后加载可覆盖），平台单元加 `HW_SESSION_SECRET=`（空值回落库内生产密钥）+ `HW_SITE_URL=https://study.hina.club`——**上一条「session_secret 随库走、登录不掉线」的说法作废，旧 Worker 会话本就不跨域名、git 凭据须用生产密钥才能解**；③ 判题全链首次冒烟通过：两扇门各跑公开用例 `/api/oj/run`（verdict WA 正常返回，链路门→平台→判题→沙箱全通）；④ 证书续期收敛为 timer 单轨（acme.sh cron 已摘、`SuccessExitStatus=2` 已加，acme.sh「未到期」返回 2 不再标红）；⑤ Caddy `header_up Cf-Connecting-Ip {remote_host}` 防校内门伪造该头（限流绕过/全校共桶）；⑥ 24h 服务器加固：`sleep.target`/`suspend.target` 已 mask、logind 合盖 ignore；⑦ 新增每日 04:30 数据库在线备份 `hiana-backup.timer`（保留 7 份，首跑 3.93MB 已落盘 `.local/backups/`）。审计遗留待办：路由器 OpenClash 给 `*.argotunnel.com` 直连（隧道现走代理节点、有断流）、生产与开发工作区分离（线上跑在开发工作区、任何 build 会动线上）、真重启验证、`WXPUSHER_SPT`/`AI_API_KEY`/`GITHUB_TOKEN` 生产密钥未配 |
| 2026-12-12（夜·收官） | Neon 4 复核确认同两处 P0，并补出独立发现；**裸域最终修法＝把 `hina.club`/`www` 注册进隧道入口**（CF 边缘按隧道通告登记主机名路由，`version=2` 后即刻生效；301 跳转规则兜底）——收官实测 `study`/`www`/`hina.club`（-L 跟随）全部 HTTP 200。其余落地：`issue-cert.sh` reloadcmd 改 `systemctl --user reload`（走 ExecReload 零断连、去掉吞错的 `\|\| true`）；Caddy 关 HTTP/3 通告（路由器只转 TCP，UDP 8443 探测白费）；`.dev.vars`/`.local/standby.sqlite`/`d1-export` chmod 600（本机有其他账户）。Neon 独有发现列入待办：**FORGEJO_PUBLIC_URL 未配——学员拿到的克隆地址是 `http://127.0.0.1:3310`（校外/校内他机均不可用，要定门面方案）**；dev.ts 只调度了 `*/5` cron、wrangler 里的每日热力图同步（23:30）在自托管下永远不触发；go-judge 沙箱无 SANDBOX_TOKEN（待办 #6）；两处文档滞后已纠（Linger、开机自启） |
| 2026-12-13（凌晨·仓库门面） | 负责人要实测仓库服务。Forgejo dev 容器原样重建仅改 `ROOT_URL=http://git.hina.club/`（数据在挂载里不动）；Caddyfile 加 `http://git.hina.club:8080 → 127.0.0.1:3310` 站点（复用路由器 80→8080 DNAT 与既有 firewalld 口子，零新增暴露面）；DNS `git.hina.club` A→10.30.189.221 灰云直连；平台单元加 `HW_FORGEJO_PUBLIC_URL=http://git.hina.club`（审计遗留「克隆地址是 127.0.0.1」就此闭环）。排障中另发现并补齐：Forgejo 用户表为空、`.dev.vars` 的 `FORGEJO_TOKEN` 为空（做题存仓库功能从未真正启用）——建管理员 smilewei、生成 40 位令牌以 `HW_FORGEJO_TOKEN` 注入平台（API 实测 200，建/删仓库 201/204）。模板 `deploy/standby/hiana-platform.service` 同步 HW_ 覆盖说明（令牌不入仓库）。局限：HTTP 无 TLS、校外打不开（灰云指校园 IP，同 mc），日后要走隧道只差一行 DNS+ingress |

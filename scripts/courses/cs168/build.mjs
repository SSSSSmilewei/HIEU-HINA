/**
 * CS168 官方教材（textbook.cs168.io，CC BY-SA 4.0）→ 站内课程包。
 *
 *   git clone --depth 1 https://github.com/berkeley-cs168/textbook .staging/cs168-textbook
 *   npm i --no-save sharp
 *   node scripts/courses/cs168/build.mjs en          写英文页（<页>.en.md）和配图
 *   npx -y bun@1.4.4 scripts/courses/bitext.ts export/build …   翻译（见 scripts/courses/bitext.ts）
 *   node scripts/courses/cs168/build.mjs             写 course.json
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { convertImages } from "../lib/images.mjs";
import { writeCourse } from "../lib/pack.mjs";

const SRC = ".staging/cs168-textbook";
const OUT = "content/courses/cs168";
mkdirSync(OUT, { recursive: true });

// [目录, 单元标题, [[文件, 中文标题, 课时], …]]，顺序照教材的 nav_order
export const UNITS = [
  ["intro", "第 1 单元：互联网概览", [["intro", "互联网简介"], ["layers", "互联网的分层"], ["headers", "首部与封装"], ["architecture", "网络体系结构"], ["sharing-resources", "资源共享的设计"], ["links", "链路"]]],
  ["routing", "第 2 单元：路由", [["intro", "路由简介"], ["model", "域内路由的模型"], ["solutions", "路由状态"], ["distance-vector", "距离向量协议", 2], ["link-state", "链路状态协议"], ["addressing", "IP 编址"], ["router", "路由器硬件"], ["autonomous-systems", "域间路由的模型"], ["bgp", "边界网关协议（BGP）"], ["bgp-implementation", "BGP 的实现与问题"], ["ip-header", "IP 首部"]]],
  ["transport", "第 3 单元：传输层", [["reliability", "传输层的基本原理"], ["tcp-design", "TCP 的设计", 2], ["tcp-implementation", "TCP 的实现"], ["cc-principles", "拥塞控制的原理"], ["cc-design", "拥塞控制的设计"], ["cc-implementation", "拥塞控制的实现", 2], ["throughput-model", "TCP 吞吐量模型"], ["cc-issues", "拥塞控制的问题"], ["router-based-cc", "路由器辅助的拥塞控制"]]],
  ["applications", "第 4 单元：应用层", [["dns", "域名系统（DNS）", 2], ["http", "HTTP", 2]]],
  ["end-to-end", "第 5 单元：端到端", [["ethernet", "以太网"], ["l2-routing", "二层路由（生成树协议 STP）", 2], ["arp", "ARP：连接第 2 层和第 3 层"], ["dhcp", "DHCP：加入网络"], ["nat", "NAT：网络地址转换"], ["tls", "TLS：安全的字节流"], ["end-to-end", "端到端的完整过程"]]],
  ["datacenter", "第 6 单元：数据中心", [["topology", "数据中心拓扑", 2], ["datacenter-cc", "数据中心的拥塞控制"], ["datacenter-routing", "数据中心的路由"], ["datacenter-addressing", "数据中心的编址"], ["virtualization", "网络虚拟化"], ["sdn", "软件定义网络（SDN）", 2], ["host-networking", "主机网络"]]],
  ["beyond-client-server", "第 7 单元：超越客户端—服务器", [["intro", "组播简介"], ["ip-multicast-service-model", "IP 组播的服务模型"], ["dvmrp", "DVMRP"], ["cbt", "核心基准树（CBT）"], ["ip-multicast-challenges", "IP 组播的难点"], ["overlay-multicast", "覆盖网组播"], ["collective-operations", "集合通信操作"], ["collective-implementations", "集合通信的实现"]], { optional: true }],
  ["wireless", "第 8 单元：无线网络", [["wireless-links", "无线链路", 2], ["cellular", "蜂窝网络", 2]], { optional: true }],
];
const short = { intro: "intro", routing: "routing", transport: "transport", applications: "app", "end-to-end": "e2e", datacenter: "dc", "beyond-client-server": "group", wireless: "wireless" };
export const pageId = (dir, f) => (dir === "end-to-end" && f === "end-to-end" ? "e2e-overview" : `${short[dir]}-${f.replace(/^datacenter-|^(?:ip-)?(?=multicast-)/, "")}`);

const HEADER = "> Source: [CS 168 Textbook](https://textbook.cs168.io/), UC Berkeley, licensed under CC BY-SA 4.0. Reformatted by HINA; figures are hosted locally.";

if (process.argv[2] === "en") {
  const images = [];
  const byPath = new Map(UNITS.flatMap(([d, , fs]) => fs.map(([f]) => [`${d}/${f}`, pageId(d, f)])));
  for (const [dir, , files] of UNITS)
    for (const [f] of files) {
      const md = readFileSync(`${SRC}/${dir}/${f}.md`, "utf8")
        .replace(/^---\n[\s\S]*?\n---\n+/, "")
        .replace(/^\{: \.\w+\}\n?/gm, "")
        .replace(/<!--[\s\S]*?-->\n?/g, "")
        .replace(/<img\b[^>]*\bsrc="([^"]+)"[^>]*>/g, (_, u) => {
          const from = `${SRC}${u.startsWith("/") ? "" : "/"}${u}`;
          if (!u.includes("/assets/")) return _; // 代码示例里的 <img>，不是配图
          if (!existsSync(from)) throw new Error(`缺图 ${dir}/${f} ${u}`);
          const name = `${u.split("/").slice(-2).join("-").replace(/\.\w+$/, "").toLowerCase()}.webp`;
          images.push({ src: from, dst: `${OUT}/img/${name}` });
          return `![](/learn/cs168/img/${name})`;
        })
        .replace(/\]\((?:\.\.?)?\/?(?:([\w-]+)\/)?([\w-]+?)(?:\.md|\.html|\/)?(#[^)]*)?\)/g, (m, d, p) => {
          const id = byPath.get(`${d ?? dir}/${p}`);
          return id ? `](/courses/cs168/learn/${id})` : m;
        })
        .replace(/[ \t]+$/gm, "")
        .replace(/\n{3,}/g, "\n\n")
        .trim();
      writeFileSync(`${OUT}/${pageId(dir, f)}.en.md`, `${md.replace(/^(# .*)\n/, `$1\n\n${HEADER}\n`)}\n`);
    }
  if (!process.argv.includes("--no-images")) await convertImages([...new Map(images.map((x) => [x.dst, x])).values()]);
} else {
  const old = JSON.parse(readFileSync(`${OUT}/course.json`, "utf8"));
  const { format, modules, ...meta } = old;
  writeCourse(
    OUT,
    { ...meta, ...JSON.parse(readFileSync("scripts/courses/cs168/meta.json", "utf8")) },
    [
      { id: "start", title: "开始之前", items: [{ id: "guide", kind: "reading", title: "学习指南：怎样走完这门课" }] },
      ...UNITS.map(([dir, title, files, opt]) => ({ id: dir, title, items: files.map(([f, t, periods]) => ({ id: pageId(dir, f), kind: "lecture", title: t, periods: periods ?? 1, optional: opt?.optional })) })),
      ...(existsSync(`${OUT}/exam-final.md`) ? [{ id: "final", title: "结课考核", items: [{ id: "exam-final", kind: "exam", title: "结课限时考核", periods: 2 }] }] : []),
    ],
    "scripts/courses/cs168/practice",
  );
}

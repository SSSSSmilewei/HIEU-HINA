import { useApi } from "../api";
import { Icon } from "../icons";
import { useTitle } from "../ui";

/** GitHub Release 里的稳定文件名，和 .github/workflows/app.yml 的 release 任务、worker 的 RELEASE_ASSETS 一致 */
const BASE = "https://github.com/SSSSSmilewei/HIEU-HINA/releases/latest/download/";

type Platform = "android" | "ios" | "windows" | "linux" | "macos";

const PLATFORMS: { id: Platform; name: string; file: string; format: string; need: string; note: string }[] = [
  { id: "android", name: "安卓", file: "hiana-android.apk", format: "APK 安装包", need: "Android 6.0 及以上", note: "下载后允许“安装未知来源应用”即可安装；通用包，所有手机都能装。" },
  {
    id: "ios",
    name: "iPhone / iPad",
    file: "hiana-ios-unsigned.ipa",
    format: "IPA（未签名）",
    need: "iOS 13 及以上",
    note: "协会没有苹果开发者账号，这个安装包没有签名，不能直接安装。需要你用 AltStore、Sideloadly 等工具，以自己的 Apple ID 重新签名后装入设备；个人账号签名的应用每 7 天要重新签一次。不想折腾可以直接用浏览器打开本站。",
  },
  { id: "windows", name: "Windows", file: "hiana-windows-x64.zip", format: "ZIP 压缩包", need: "Windows 10 及以上，64 位", note: "解压后运行其中的 hiana_app.exe，无需安装；未做代码签名，系统可能弹出“未知发布者”提示。" },
  { id: "macos", name: "macOS", file: "hiana-macos.zip", format: "ZIP 压缩包", need: "macOS 10.15 及以上", note: "解压后把应用拖进“应用程序”。应用未经苹果公证，首次打开请右键选择“打开”，或在“系统设置 → 隐私与安全性”里点“仍要打开”。" },
  { id: "linux", name: "Linux", file: "hiana-linux-x64.tar.gz", format: "tar.gz 压缩包", need: "64 位发行版，需要 GTK 3 和 libsecret", note: "解压后运行其中的 hiana_app。没有系统钥匙串服务时，登录信息会保存在本机应用目录。" },
];

const FEATURES = [
  { title: "划线与讨论", text: "在讲义上选中文字，可以私人划线、写想法，也可以发起公开讨论，和同学一起把问题弄明白。" },
  { title: "查词", text: "阅读时选中英文单词即可查释义、听发音，加入生词本。" },
  { title: "词库", text: "生词本、复习和词表放在一起，按记忆程度安排复习。" },
  { title: "学习与签到", text: "课程进度、公告与活动、协会签到和网页端同步；换设备登录同一账号即可。" },
];

/** 判断访问者的系统，用来把对应的卡片标成“适合你的设备”（只是提示，五个平台都列出） */
function guess(): Platform | null {
  if (typeof navigator === "undefined") return null;
  const ua = navigator.userAgent;
  if (/Android/i.test(ua)) return "android";
  if (/iPhone|iPad|iPod/i.test(ua)) return "ios";
  if (/Windows/i.test(ua)) return "windows";
  if (/Mac/i.test(ua)) return "macos";
  if (/Linux|X11/i.test(ua)) return "linux";
  return null;
}

/** 客户端下载：游客也能看。链接指向 GitHub 最新一次发布里的固定文件名。 */
export function DownloadPage() {
  useTitle("客户端下载");
  const ver = useApi<{ latest: string }>("/api/app/version?scheme=0");
  const mine = guess();
  const latest = ver.data?.latest && ver.data.latest !== "0.0.0" ? ver.data.latest : null;
  return (
    <div className="page">
      <header className="page-head">
        <div className="stack" style={{ gap: 6 }}>
          <h1 className="h1">客户端下载</h1>
          <p className="sub">
            海纳协会客户端支持安卓、iOS、Windows、macOS 和 Linux。网页端的全部内容都可以直接在浏览器里使用，客户端是可选的。
            {latest && `当前版本 ${latest}。`}
          </p>
        </div>
      </header>

      <section className="section" aria-label="下载">
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(min(100%, 280px), 1fr))", gap: 12 }}>
          {PLATFORMS.map((p) => (
            <article key={p.id} className="card stack" style={{ gap: 10 }} aria-label={p.name}>
              <div className="row" style={{ justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                <h2 className="h3">{p.name}</h2>
                {mine === p.id && <span className="tag tag-accent">适合你的设备</span>}
              </div>
              <p className="small sub">
                {p.format} · {p.need}
              </p>
              <p className="small grow">{p.note}</p>
              <a className={`btn ${p.id === "ios" ? "btn-soft" : "btn-primary"} btn-block`} href={BASE + p.file} rel="noopener noreferrer">
                <Icon name="download" size={18} />
                下载 {p.file}
              </a>
            </article>
          ))}
        </div>
        <p className="small sub" style={{ marginTop: 12 }}>
          链接指向 GitHub 上最新一次发布。国内网络打不开 GitHub 时，安卓用户可以改用本站转发的{" "}
          <a href="/api/app/apk" rel="noopener noreferrer">
            安卓安装包
          </a>
          ；其他平台可以稍后重试，或在网页端使用。
        </p>
      </section>

      <section className="section" aria-labelledby="dl-features">
        <h2 className="h2" id="dl-features">
          客户端能做什么
        </h2>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(min(100%, 240px), 1fr))", gap: 12 }}>
          {FEATURES.map((f) => (
            <article key={f.title} className="card stack" style={{ gap: 6 }}>
              <h3 className="h3">{f.title}</h3>
              <p className="small sub">{f.text}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="section" aria-labelledby="dl-need">
        <h2 className="h2" id="dl-need">
          系统要求与说明
        </h2>
        <ul className="card stack small" style={{ gap: 6, paddingLeft: 28 }}>
          <li>需要联网使用，账号与网页端通用，进度和笔记会同步。</li>
          <li>客户端检测到新版本时会提示；桌面端和 iOS 的更新需要重新下载安装包。</li>
          <li>安装包由协会成员自动构建，没有应用商店审核，也没有代码签名；请只从本页链接下载。</li>
        </ul>
      </section>
    </div>
  );
}

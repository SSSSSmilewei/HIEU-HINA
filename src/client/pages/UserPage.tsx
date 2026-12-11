import { useEffect, useMemo, useRef, useState } from "react";
import { buildGrid } from "../../shared/heatmap";
import { api, useApi } from "../api";
import { Avatar, squareImage } from "../components/Avatar";
import { HeatGrid } from "../components/Heatmap";
import { MarkdownEditor } from "../components/MarkdownEditor";
import { Icon } from "../icons";
import { Link, useLocation } from "../router";
import { useMe } from "../session";
import type { Me } from "../types";
import { Dialog, Empty, useDialogClose, useTitle, useToast } from "../ui";

/**
 * GitHub 式个人主页 /u/用户名（2026-11-30，负责人定：完全照 GitHub 的样子做）。
 * 左栏：头像、名字、@用户名、简介、编辑资料、班级 / 链接 / 加入时间；右边：概览（README、置顶仓库、贡献图、最近动态）和仓库列表两个标签。
 * README 存在仓库服务的「用户名/.profile」仓库里，网页上改就是往这个仓库提交一次。
 */

interface Repo {
  name: string;
  description: string;
  private: boolean;
  updatedAt: string;
  language: string | null;
}
interface FeedItem {
  type: string;
  repo: string;
  ref: string | null;
  text: string;
  at: string;
}
export interface UserProfile {
  id: string;
  username: string;
  name: string;
  avatar: string | null;
  bio: string;
  website: string;
  github: string;
  kind: "campus" | "external";
  className: string | null;
  grade: string | null;
  joinedAt: number;
  isMe: boolean;
  gitOwner: string | null;
  gitAvailable: boolean;
  readme: string | null;
  repos: Repo[];
  pinned: Repo[];
  pinnedCustom: boolean;
  feed: FeedItem[];
  today: string;
  contributions: Record<string, number>;
  /** git：往协会仓库的提交；site：仓库服务不可用时退回站内学习记录 */
  contributionSource?: "git" | "site";
  solved: number;
}

const README_TEMPLATE = (u: string) => `### 你好，我是 ${u} 👋

- 正在学：
- 最近在做：
- 想找人一起：
- 怎么联系我：
`;

const fmtDate = (s: string | number) => {
  const d = new Date(s);
  return `${d.getFullYear()} 年 ${d.getMonth() + 1} 月 ${d.getDate()} 日`;
};

function ago(iso: string): string {
  const ms = Date.now() - Date.parse(iso);
  const m = Math.round(ms / 60000);
  if (m < 60) return m <= 1 ? "刚刚" : `${m} 分钟前`;
  const h = Math.round(m / 60);
  if (h < 24) return `${h} 小时前`;
  const d = Math.round(h / 24);
  if (d < 31) return `${d} 天前`;
  return fmtDate(iso);
}

export function UserPage({ username }: { username: string }) {
  const { data, error, reload } = useApi<UserProfile>(`/api/u/${encodeURIComponent(username)}`);
  const { search } = useLocation();
  const tab = new URLSearchParams(search).get("tab") === "repositories" ? "repositories" : "overview";
  useTitle(data ? `${data.name}（@${data.username}）` : `@${username}`);
  if (error) return <Empty title={error.status === 404 ? "没有这个用户" : "主页加载失败"}>{error.status === 404 ? "这个用户名不存在，或者账号已经停用。" : error.message}</Empty>;
  if (!data) return <div className="page gh-page" aria-busy="true" />;
  const base = `/u/${data.username}`;
  return (
    <div className="gh-page">
      <nav className="gh-tabs" aria-label="主页">
        <Link to={base} className="gh-tab" aria-current={tab === "overview" ? "page" : undefined}>
          <Icon name="book" size={16} />
          概览
        </Link>
        <Link to={`${base}?tab=repositories`} className="gh-tab" aria-current={tab === "repositories" ? "page" : undefined}>
          <Icon name="code" size={16} />
          仓库
          <span className="gh-count">{data.repos.length}</span>
        </Link>
      </nav>
      <div className="gh-layout">
        <ProfileSide p={data} onSaved={reload} />
        <main className="gh-main">{tab === "overview" ? <Overview p={data} onSaved={reload} /> : <RepoList p={data} />}</main>
      </div>
    </div>
  );
}

/* ---------- 左栏 ---------- */

function ProfileSide({ p, onSaved }: { p: UserProfile; onSaved: () => void }) {
  const [editing, setEditing] = useState(false);
  const [busy, setBusy] = useState(false);
  const toast = useToast();
  const file = useRef<HTMLInputElement>(null);
  const { setMe } = useMe();

  const upload = async (f: File | undefined) => {
    if (!f) return;
    setBusy(true);
    try {
      const image = await squareImage(f);
      await api("/api/me/avatar", { method: "POST", body: { image } });
      setMe(await api<Me>("/api/auth/me"));
      toast("头像已更新");
      onSaved();
    } catch (e) {
      toast((e as Error).message, "error");
    } finally {
      setBusy(false);
      if (file.current) file.current.value = "";
    }
  };

  return (
    <aside className="gh-side">
      <div className="gh-avatar-wrap">
        <Avatar src={p.avatar} name={p.name} className="gh-avatar" />
        {p.isMe && (
          <>
            <button type="button" className="gh-avatar-edit" onClick={() => file.current?.click()} disabled={busy} aria-label="更换头像">
              <Icon name="camera" size={16} />
              {busy ? "上传中…" : "更换头像"}
            </button>
            <input ref={file} type="file" accept="image/jpeg,image/png,image/webp" hidden onChange={(e) => void upload(e.target.files?.[0])} />
          </>
        )}
      </div>
      <h1 className="gh-names">
        {/* 校外人员和游客看到的名字就是 @用户名，这时只显示一行 */}
        {p.name === `@${p.username}` ? (
          <span className="gh-name">{p.username}</span>
        ) : (
          <>
            <span className="gh-name">{p.name}</span>
            <span className="gh-login">@{p.username}</span>
          </>
        )}
      </h1>
      {editing ? (
        <EditProfile p={p} onDone={(saved) => (setEditing(false), saved && onSaved())} />
      ) : (
        <>
          {p.bio && <p className="gh-bio">{p.bio}</p>}
          {p.isMe && (
            <button type="button" className="gh-btn gh-btn-block" onClick={() => setEditing(true)}>
              编辑个人资料
            </button>
          )}
          <ul className="gh-meta">
            {(p.className || p.grade) && (
              <li>
                <Icon name="users" size={16} />
                {[p.grade, p.className].filter(Boolean).join(" · ")}
              </li>
            )}
            {p.kind === "external" && (
              <li>
                <Icon name="user" size={16} />
                校外成员
              </li>
            )}
            {p.website && (
              <li>
                <Icon name="external" size={16} />
                <a href={p.website} target="_blank" rel="noopener noreferrer nofollow" className="ellipsis">
                  {p.website.replace(/^https?:\/\//, "")}
                </a>
              </li>
            )}
            {p.github && (
              <li>
                <Icon name="code" size={16} />
                <a href={`https://github.com/${p.github}`} target="_blank" rel="noopener noreferrer nofollow">
                  github.com/{p.github}
                </a>
              </li>
            )}
            <li>
              <Icon name="calendar" size={16} />
              {fmtDate(p.joinedAt)}加入
            </li>
          </ul>
          <div className="gh-side-stats">
            <span>
              <strong className="num">{p.solved}</strong> 道题已通过
            </span>
            <span>
              <strong className="num">{p.repos.length}</strong> 个仓库
            </span>
          </div>
          {p.isMe && (
            <Link to="/settings" className="gh-side-link">
              <Icon name="sliders" size={16} />
              设置
            </Link>
          )}
        </>
      )}
    </aside>
  );
}

function EditProfile({ p, onDone }: { p: UserProfile; onDone: (saved: boolean) => void }) {
  const [bio, setBio] = useState(p.bio);
  const [website, setWebsite] = useState(p.website);
  const [github, setGithub] = useState(p.github);
  const [busy, setBusy] = useState(false);
  const toast = useToast();
  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    try {
      await api("/api/me/profile", { method: "PUT", body: { bio, website, github, pinned: p.pinnedCustom ? p.pinned.map((r) => r.name) : [] } });
      onDone(true);
    } catch (err) {
      toast((err as Error).message, "error");
    } finally {
      setBusy(false);
    }
  };
  return (
    <form className="gh-edit" onSubmit={save}>
      <label className="gh-field">
        <span>简介</span>
        <textarea className="gh-input" rows={3} maxLength={160} value={bio} onChange={(e) => setBio(e.target.value)} placeholder="用一句话介绍自己" />
      </label>
      <label className="gh-field">
        <span>个人网站</span>
        <input className="gh-input" value={website} onChange={(e) => setWebsite(e.target.value)} placeholder="https://" maxLength={200} />
      </label>
      <label className="gh-field">
        <span>GitHub 用户名</span>
        <input className="gh-input" value={github} onChange={(e) => setGithub(e.target.value)} maxLength={39} autoComplete="off" />
      </label>
      <p className="gh-hint">名字和用户名在「设置」里改。</p>
      <div className="row" style={{ gap: 8 }}>
        <button type="submit" className="gh-btn gh-btn-primary" disabled={busy}>
          {busy ? "保存中…" : "保存"}
        </button>
        <button type="button" className="gh-btn" onClick={() => onDone(false)}>
          取消
        </button>
      </div>
    </form>
  );
}

/* ---------- 概览 ---------- */

function Overview({ p, onSaved }: { p: UserProfile; onSaved: () => void }) {
  const [editReadme, setEditReadme] = useState(false);
  const [pinning, setPinning] = useState(false);
  return (
    <>
      {p.readme !== null ? (
        <section className="gh-box gh-readme">
          <header className="gh-box-head">
            <span className="gh-mono">
              {p.username} / README<span className="sub">.md</span>
            </span>
            {p.isMe && (
              <button type="button" className="gh-icon-btn" onClick={() => setEditReadme(true)} aria-label="编辑 README">
                <Icon name="pencil" size={16} />
              </button>
            )}
          </header>
          <MarkdownBody md={p.readme} />
        </section>
      ) : (
        p.isMe &&
        p.gitAvailable && (
          <section className="gh-box gh-blank">
            <strong>写一份 README 介绍自己</strong>
            <span className="small sub">它会显示在主页最上面，保存在你的「{p.gitOwner ?? p.username}/.profile」仓库里，也可以用 git 或 VSCode 插件修改。</span>
            <button type="button" className="gh-btn gh-btn-primary" onClick={() => setEditReadme(true)}>
              创建 README
            </button>
          </section>
        )
      )}

      <section>
        <div className="gh-sec-head">
          <h2 className="gh-h2">{p.pinnedCustom ? "置顶" : "常用仓库"}</h2>
          {p.isMe && p.repos.length > 0 && (
            <button type="button" className="gh-link-btn" onClick={() => setPinning(true)}>
              自定义置顶
            </button>
          )}
        </div>
        {p.pinned.length ? (
          <ol className="gh-pins">
            {p.pinned.map((r) => (
              <li key={r.name} className="gh-box gh-pin">
                <RepoName p={p} r={r} />
                <p className="gh-desc">{r.description || "没有描述"}</p>
                <RepoMeta r={r} />
              </li>
            ))}
          </ol>
        ) : (
          <p className="small sub">{p.isMe ? "还没有仓库。交作业、做算法试炼时会自动建好仓库。" : "还没有公开的仓库。"}</p>
        )}
      </section>

      <Contributions p={p} />

      <section>
        <h2 className="gh-h2">最近动态</h2>
        {p.feed.length ? (
          <ol className="gh-feed">
            {p.feed.map((f, i) => (
              <li key={i}>
                <span className="gh-feed-dot" aria-hidden="true">
                  <Icon name="code" size={14} />
                </span>
                <span className="stack" style={{ gap: 2, minWidth: 0 }}>
                  <span>
                    {f.type === "create_repo" ? "创建了仓库 " : "推送到 "}
                    <strong className="gh-mono">{f.repo}</strong>
                    {f.ref && f.type !== "create_repo" ? <span className="sub"> 的 {f.ref} 分支</span> : null}
                  </span>
                  {f.text && <span className="small sub ellipsis">{f.text}</span>}
                </span>
                <time className="xsmall sub" dateTime={f.at}>
                  {ago(f.at)}
                </time>
              </li>
            ))}
          </ol>
        ) : (
          <p className="small sub">最近没有公开的动态。</p>
        )}
      </section>

      {editReadme && <ReadmeDialog p={p} onClose={(saved) => (setEditReadme(false), saved && onSaved())} />}
      {pinning && <PinDialog p={p} onClose={(saved) => (setPinning(false), saved && onSaved())} />}
    </>
  );
}

function MarkdownBody({ md }: { md: string }) {
  const [html, setHtml] = useState<string | null>(null);
  useEffect(() => {
    let alive = true;
    void import("../markdown").then(({ renderMarkdown }) => alive && setHtml(renderMarkdown(md)));
    return () => {
      alive = false;
    };
  }, [md]);
  if (!md.trim()) return <p className="gh-readme-body small sub">README 是空的。</p>;
  return html === null ? <div className="gh-readme-body small sub">正在显示…</div> : <div className="gh-readme-body prose" dangerouslySetInnerHTML={{ __html: html }} />;
}

function Contributions({ p }: { p: UserProfile }) {
  const grid = useMemo(() => buildGrid(p.contributions, p.today, 53), [p.contributions, p.today]);
  const [sel, setSel] = useState<string | null>(null);
  const total = Object.entries(p.contributions)
    .filter(([d]) => d >= grid.from)
    .reduce((s, [, n]) => s + n, 0);
  const day = sel ?? p.today;
  return (
    <section>
      <h2 className="gh-h2">过去一年 {total} 次贡献</h2>
      <div className="gh-box gh-contrib">
        <HeatGrid grid={grid} today={p.today} selected={sel} onSelect={setSel} label="贡献" describe={(d, n) => `${d}：${n} 次贡献`} />
        <div className="row wrap gh-contrib-foot">
          <span className="xsmall sub">
            {day}：{p.contributions[day] ?? 0} 次贡献（{p.contributionSource === "git" ? "往协会仓库的提交" : "学讲义、做对练习、提问回答、每一次提交"}）
          </span>
          <span className="legend xsmall sub">
            少 <i className="l0" />
            <i className="l1" />
            <i className="l2" />
            <i className="l3" />
            <i className="l4" /> 多
          </span>
        </div>
      </div>
    </section>
  );
}

/* ---------- 仓库 ---------- */

function RepoName({ p, r }: { p: UserProfile; r: Repo }) {
  return (
    <span className="row" style={{ gap: 8, minWidth: 0 }}>
      <Icon name="code" size={16} />
      {p.isMe ? (
        <Link to={`/repos/${encodeURIComponent(r.name)}`} className="gh-repo-name ellipsis">
          {r.name}
        </Link>
      ) : (
        <span className="gh-repo-name ellipsis">{r.name}</span>
      )}
      <span className="gh-label">{r.private ? "私有" : "公开"}</span>
    </span>
  );
}

function RepoMeta({ r }: { r: Repo }) {
  return (
    <span className="gh-repo-meta xsmall sub">
      {r.language && (
        <span>
          <i className="gh-lang" aria-hidden="true" />
          {r.language}
        </span>
      )}
      <span>{ago(r.updatedAt)}更新</span>
    </span>
  );
}

function RepoList({ p }: { p: UserProfile }) {
  const [q, setQ] = useState("");
  const list = p.repos.filter((r) => !q.trim() || r.name.toLowerCase().includes(q.trim().toLowerCase()) || r.description.includes(q.trim()));
  return (
    <section>
      <div className="gh-sec-head">
        <input className="gh-input" style={{ maxWidth: 360 }} value={q} onChange={(e) => setQ(e.target.value)} placeholder="搜索仓库" aria-label="搜索仓库" />
      </div>
      {list.length ? (
        <ul className="gh-repo-list">
          {list.map((r) => (
            <li key={r.name}>
              <RepoName p={p} r={r} />
              {r.description && <p className="gh-desc">{r.description}</p>}
              <RepoMeta r={r} />
            </li>
          ))}
        </ul>
      ) : (
        <p className="small sub">{q ? "没有找到匹配的仓库。" : "还没有公开的仓库。"}</p>
      )}
    </section>
  );
}

/* ---------- 对话框 ---------- */

function ReadmeDialog({ p, onClose }: { p: UserProfile; onClose: (saved: boolean) => void }) {
  return (
    <Dialog title="编辑主页 README" sub={`保存后提交到你的「${p.gitOwner ?? p.username}/.profile」仓库，支持 Markdown`} onClose={() => onClose(false)} wide>
      <ReadmeForm p={p} onSaved={() => onClose(true)} />
    </Dialog>
  );
}

function ReadmeForm({ p, onSaved }: { p: UserProfile; onSaved: () => void }) {
  const [text, setText] = useState(p.readme ?? README_TEMPLATE(p.name));
  const [busy, setBusy] = useState(false);
  const toast = useToast();
  const close = useDialogClose();
  const save = async () => {
    setBusy(true);
    try {
      await api("/api/me/readme", { method: "PUT", body: { content: text } });
      toast("README 已保存");
      onSaved();
      close();
    } catch (e) {
      toast((e as Error).message, "error");
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="stack" style={{ gap: 12 }}>
      <MarkdownEditor value={text} onChange={setText} rows={16} ariaLabel="README 内容" />
      <div className="row" style={{ gap: 8, justifyContent: "flex-end" }}>
        <button type="button" className="gh-btn" onClick={close}>
          取消
        </button>
        <button type="button" className="gh-btn gh-btn-primary" onClick={() => void save()} disabled={busy}>
          {busy ? "提交中…" : "提交更改"}
        </button>
      </div>
    </div>
  );
}

function PinDialog({ p, onClose }: { p: UserProfile; onClose: (saved: boolean) => void }) {
  return (
    <Dialog title="自定义置顶" sub="最多选 6 个仓库，显示在主页上；别人只看得到公开的仓库" onClose={() => onClose(false)}>
      <PinForm p={p} onSaved={() => onClose(true)} />
    </Dialog>
  );
}

function PinForm({ p, onSaved }: { p: UserProfile; onSaved: () => void }) {
  const [picked, setPicked] = useState<string[]>(p.pinnedCustom ? p.pinned.map((r) => r.name) : []);
  const [busy, setBusy] = useState(false);
  const toast = useToast();
  const close = useDialogClose();
  const toggle = (n: string) => setPicked((cur) => (cur.includes(n) ? cur.filter((x) => x !== n) : cur.length >= 6 ? cur : [...cur, n]));
  const save = async () => {
    setBusy(true);
    try {
      await api("/api/me/profile", { method: "PUT", body: { bio: p.bio, website: p.website, github: p.github, pinned: picked } });
      onSaved();
      close();
    } catch (e) {
      toast((e as Error).message, "error");
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="stack" style={{ gap: 12 }}>
      <p className="small sub">已选 {picked.length} / 6{picked.length === 0 ? "，不选就按最近更新显示" : ""}</p>
      <ul className="gh-pick">
        {p.repos.map((r) => (
          <li key={r.name}>
            <label className="row" style={{ gap: 10 }}>
              <input type="checkbox" checked={picked.includes(r.name)} onChange={() => toggle(r.name)} disabled={!picked.includes(r.name) && picked.length >= 6} />
              <span className="gh-mono grow ellipsis">{r.name}</span>
              <span className="gh-label">{r.private ? "私有" : "公开"}</span>
            </label>
          </li>
        ))}
      </ul>
      <div className="row" style={{ gap: 8, justifyContent: "flex-end" }}>
        <button type="button" className="gh-btn" onClick={close}>
          取消
        </button>
        <button type="button" className="gh-btn gh-btn-primary" onClick={() => void save()} disabled={busy}>
          保存置顶
        </button>
      </div>
    </div>
  );
}

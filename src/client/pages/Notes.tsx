import { useEffect, useMemo, useState } from "react";
import { relativeTime, useApi } from "../api";
import { Link, useLocation } from "../router";
import { loginHref, useMe } from "../session";
import { Empty, ErrorBox, Seg, Skeleton, useTitle } from "../ui";
import "../styles/vocab.css";

/** 我的笔记：我在所有课程里的划线、想法和讨论 */

interface NotePin {
  id: string;
  course: string;
  courseTitle: string;
  item: string;
  itemTitle: string;
  page: string;
  anchorLabel: string | null;
  snippet: string | null;
  quote: string | null;
  color: string | null;
  style: string | null;
  kind: "note" | "question";
  isPublic: boolean;
  status: string;
  createdAt: number;
  updatedAt: number;
  messages: { body: string }[];
}

type Type = "highlight" | "thought" | "question";
const TYPE_TEXT: Record<Type, string> = { highlight: "划线", thought: "想法", question: "讨论" };

const PAGE = 100;
const typeOf = (p: NotePin): Type => (p.kind === "question" ? "question" : p.messages[0]?.body?.trim() ? "thought" : "highlight");

export function NotesPage() {
  useTitle("我的笔记");
  const { me } = useMe();
  const { path, search } = useLocation();
  const { data, error, loading, reload } = useApi<NotePin[]>(me.role ? "/api/pins/mine" : null);
  const [limit, setLimit] = useState(PAGE);
  const [type, setType] = useState<"" | Type>("");
  const [course, setCourse] = useState("");
  const [q, setQ] = useState("");

  const courses = useMemo(() => {
    const m = new Map<string, string>();
    for (const p of data ?? []) m.set(p.course, p.courseTitle);
    return [...m];
  }, [data]);

  const groups = useMemo(() => {
    const t = q.trim().toLowerCase();
    const rows = (data ?? []).filter((p) => {
      if (type && typeOf(p) !== type) return false;
      if (course && p.course !== course) return false;
      if (!t) return true;
      return [p.quote, p.snippet, p.messages[0]?.body, p.itemTitle].some((s) => (s ?? "").toLowerCase().includes(t));
    });
    const byCourse = new Map<string, { title: string; items: Map<string, { title: string; pins: NotePin[] }> }>();
    for (const p of rows.slice(0, limit)) {
      const c = byCourse.get(p.course) ?? { title: p.courseTitle, items: new Map() };
      byCourse.set(p.course, c);
      const it = c.items.get(p.item) ?? { title: p.itemTitle, pins: [] };
      c.items.set(p.item, it);
      it.pins.push(p);
    }
    return { rows, byCourse: [...byCourse] };
  }, [data, type, course, q, limit]);
  useEffect(() => setLimit(PAGE), [type, course, q]);

  return (
    <div className="page notes">
      <header className="stack" style={{ gap: 6 }}>
        <h1 className="h1">我的笔记</h1>
        <p className="small sub pretty">汇总你在各门课程讲义里的划线、想法和讨论，点一条回到原文。</p>
      </header>
      {!me.role ? (
        <Empty
          title="需要登录"
          action={
            <Link to={loginHref(path + search)} className="btn btn-primary">
              登录
            </Link>
          }
        >
          登录后，你在讲义里的划线、想法和讨论会汇总在这里。
        </Empty>
      ) : error ? (
        <ErrorBox error={error} onRetry={() => void reload()} />
      ) : loading ? (
        <Skeleton h={260} r={22} />
      ) : !data?.length ? (
        <Empty title="还没有笔记">在讲义里用鼠标选中一段文字，就可以划线、写想法或发起讨论；手机上长按选中即可。</Empty>
      ) : (
        <>
          <div className="vb-tools">
            <Seg
              label="按类型筛选"
              value={type}
              onChange={setType}
              options={[
                { value: "", label: "全部" },
                { value: "highlight", label: "划线" },
                { value: "thought", label: "想法" },
                { value: "question", label: "讨论" },
              ]}
            />
            <select className="input vb-select" aria-label="按课程筛选" value={course} onChange={(e) => setCourse(e.target.value)}>
              <option value="">全部课程</option>
              {courses.map(([id, title]) => (
                <option key={id} value={id}>
                  {title}
                </option>
              ))}
            </select>
            <input className="input vb-search" type="search" placeholder="搜索笔记内容" aria-label="搜索笔记" value={q} onChange={(e) => setQ(e.target.value)} />
          </div>
          {groups.rows.length === 0 ? (
            <Empty title="没有符合条件的笔记" />
          ) : (
            groups.byCourse.map(([cid, c]) => (
              <section key={cid} className="stack" style={{ gap: 10 }}>
                <h2 className="h2">{c.title}</h2>
                {[...c.items].map(([iid, it]) => (
                  <div key={iid} className="stack" style={{ gap: 8 }}>
                    <h3 className="h3 sub">{it.title}</h3>
                    <ul className="stack" style={{ gap: 10 }}>
                      {it.pins.map((p) => (
                        <NoteRow key={p.id} p={p} />
                      ))}
                    </ul>
                  </div>
                ))}
              </section>
            ))
          )}
          {groups.rows.length > limit && (
            <button type="button" className="btn btn-ghost" style={{ alignSelf: "center" }} onClick={() => setLimit(limit + PAGE)}>
              显示更多（还有 {groups.rows.length - limit} 条）
            </button>
          )}
        </>
      )}
    </div>
  );
}

const COLORS: Record<string, string> = {
  yellow: "#e7b416",
  green: "#3e9a73",
  blue: "#3b82d6",
  pink: "#e0568f",
  purple: "#8b5cd6",
};

function NoteRow({ p }: { p: NotePin }) {
  const t = typeOf(p);
  const quote = p.quote || p.snippet;
  const body = p.messages[0]?.body?.trim();
  const color = COLORS[p.color ?? ""] ?? "var(--accent)";
  return (
    <li className="card nt-row">
      <div className="row wrap" style={{ gap: 8 }}>
        <span className={`tag ${t === "question" ? "tag-accent" : t === "thought" ? "tag-ok" : ""}`}>{TYPE_TEXT[t]}</span>
        <span className="xsmall sub">{p.isPublic ? "公开" : "只给自己"}</span>
        {p.kind === "question" && <span className="xsmall sub">{p.status === "resolved" ? "已解决" : "未解决"}</span>}
        <span className="grow" />
        <span className="xsmall sub">{relativeTime(p.updatedAt || p.createdAt)}</span>
      </div>
      {quote && (
        <blockquote className="nt-quote" style={{ borderLeftColor: color }}>
          {quote}
        </blockquote>
      )}
      {body && <p className="nt-body pretty">{body}</p>}
      <div className="row wrap xsmall sub">
        {p.anchorLabel && <span>{p.anchorLabel}</span>}
        <span className="grow" />
        <Link to={`/courses/${p.course}/learn/${p.page}?pin=${p.id}`} className="vb-src">
          回到原文
        </Link>
      </div>
    </li>
  );
}

import { Avatar } from "./Avatar";
import { useEffect, useState } from "react";
import { useApi } from "../api";
import { Icon, type IconName } from "../icons";
import { usePrefs } from "../prefs";
import { Link, goSectionRoot, useLocation } from "../router";
import { loginHref } from "../session";
import { hasLastOj, lastOj } from "./NavRail";
import type { AttendanceState, Me } from "../types";

interface NavItem {
  to: string;
  label: string;
  short?: string;
  icon: IconName;
  match: (p: string) => boolean;
  dot?: boolean;
  /** 右边的数字（比如新报名有几条），0 不显示 */
  count?: number;
  /** 数字的读屏说明，比如“3 条新报名” */
  countLabel?: string;
}

export const MEMBER_NAV: NavItem[] = [
  { to: "/", label: "首页", icon: "home", match: (p) => p === "/" },
  { to: "/courses", label: "学习", icon: "book", match: (p) => p.startsWith("/courses") || p.startsWith("/blocks") || p === "/start" },
  { to: "/oj", label: "算法试炼", short: "试炼", icon: "code", match: (p) => p.startsWith("/oj") },
  { to: "/rank", label: "排行", icon: "chart", match: (p) => p === "/rank" },
  { to: "/checkin", label: "签到", icon: "camera", match: (p) => p.startsWith("/checkin") },
  { to: "/notices", label: "公告与活动", short: "公告", icon: "megaphone", match: (p) => p.startsWith("/notices") },
  { to: "/me", label: "我的", icon: "user", match: (p) => p.startsWith("/me") || p.startsWith("/u/") || p === "/settings" || p === "/password" },
];

/** 协会介绍（含学生成就）、客户端下载：侧边栏单独一组 */
const ASSOC_NAV: NavItem[] = [
  { to: "/about", label: "协会介绍", short: "协会", icon: "flag", match: (p) => p === "/about" },
  { to: "/download", label: "客户端下载", short: "下载", icon: "download", match: (p) => p === "/download" },
];

/** 学习工具：词库（游客也能查词表）、我的笔记（只给成员） */
const TOOLS_NAV: NavItem[] = [
  { to: "/vocab", label: "词库", icon: "vocab", match: (p) => p === "/vocab" },
  { to: "/notes", label: "我的笔记", short: "笔记", icon: "notes", match: (p) => p === "/notes" },
];

/** 游客：只有能看的几页，最后一项是登录 */
export const GUEST_NAV: NavItem[] = [
  MEMBER_NAV[0],
  { to: "/about", label: "协会", icon: "flag", match: (p) => p === "/about" },
  MEMBER_NAV[1],
  MEMBER_NAV[2],
  MEMBER_NAV[3],
  MEMBER_NAV[5],
  { to: "/login", label: "登录", icon: "user", match: (p) => p === "/login" },
];

/** 后台按四块功能分组（排行榜暂缓，所以没有排行一组） */
/** 后台：一组，不再按签到 / 学习 / 通知 / 成员切成几块 */
const ADMIN_NAV: NavItem[] = [
  { to: "/admin", label: "今日签到", icon: "clipboard", match: (p) => p === "/admin" },
  { to: "/admin/report", label: "签到表", icon: "calendar", match: (p) => p === "/admin/report" },
  { to: "/admin/leaves", label: "请假审批", icon: "flag", match: (p) => p.startsWith("/admin/leaves") },
  { to: "/admin/pins", label: "讨论收件箱", icon: "pin", match: (p) => p.startsWith("/admin/pins") },
  { to: "/admin/notices", label: "发公告", icon: "edit", match: (p) => p.startsWith("/admin/notices") },
  { to: "/admin/applications", label: "新生报名", icon: "inbox", match: (p) => p.startsWith("/admin/applications") },
  { to: "/admin/members", label: "成员", icon: "users", match: (p) => p.startsWith("/admin/members") },
  { to: "/admin/oj", label: "卡点看板", icon: "code", match: (p) => p.startsWith("/admin/oj") },
  { to: "/admin/ranking", label: "排行与项目", icon: "chart", match: (p) => p.startsWith("/admin/ranking") },
  { to: "/admin/settings", label: "设置", icon: "sliders", match: (p) => p.startsWith("/admin/settings") },
];

export function BrandMark() {
  return (
    <span className="brand-mark" aria-hidden="true">
      <i style={{ background: "var(--l2)" }} />
      <i style={{ background: "var(--l4)" }} />
      <i style={{ background: "var(--l3)" }} />
      <i style={{ background: "var(--l1)" }} />
    </span>
  );
}

/** 点当前所在块的导航项：回到这一块的第一页（收回）；已经在第一页就滚回顶部 */
export function reselect(e: React.MouseEvent, n: { to: string; match: (p: string) => boolean }, path: string) {
  if (!n.match(path) || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  e.preventDefault();
  goSectionRoot(n.to, n.match);
}

function NavList({ items, path, label, small }: { items: NavItem[]; path: string; label: string; small?: boolean }) {
  return (
    <nav className="nav" aria-label={label}>
      {small && <span className="nav-label">{label}</span>}
      <div className="nav-items">
        {items.map((n) => (
          <Link key={n.to} to={n.to} className="nav-item" aria-current={n.match(path) ? "page" : undefined} onClick={(e) => reselect(e, n, path)}>
            <Icon name={n.icon} />
            <span className="nav-text">{n.label}</span>
            {/* 收起成图标栏时显示在图标下面的短名字 */}
            <span className="nav-short" aria-hidden="true">
              {n.short ?? n.label}
            </span>
            {n.dot && <span className="nav-dot" aria-label="晚自习进行中" />}
            {!!n.count && (
              <span className="nav-count num" aria-label={n.countLabel ?? `${n.count} 条待处理`}>
                {n.count}
              </span>
            )}
          </Link>
        ))}
      </div>
    </nav>
  );
}

/** 导航栏的三种摆法：宽屏挤开内容、中等宽度浮在内容上方、手机上是抽屉 */
export type NavMode = "push" | "overlay" | "drawer";
const WIDE = "(min-width: 1200px)";
const MID = "(min-width: 600px)";
const modeNow = (): NavMode => (matchMedia(WIDE).matches ? "push" : matchMedia(MID).matches ? "overlay" : "drawer");

export interface NavState {
  mode: NavMode;
  expanded: boolean;
  /** 浮在上方 / 抽屉是否打开（宽屏不用） */
  open: boolean;
  setOpen: (v: boolean) => void;
  toggle: () => void;
}

/**
 * 导航栏的状态。宽屏展开 / 收起记在偏好里（换页不变，做题界面也一样）；
 * 窄一些时默认收起，点按钮浮出来，换页、点遮罩、按 Esc 收回。
 */
export function useNav(): NavState {
  const [prefs, setPrefs] = usePrefs();
  const [mode, setMode] = useState<NavMode>(modeNow);
  const [open, setOpen] = useState(false);
  const { path, search } = useLocation();
  useEffect(() => {
    const a = matchMedia(WIDE);
    const b = matchMedia(MID);
    const f = () => setMode(modeNow());
    a.addEventListener("change", f);
    b.addEventListener("change", f);
    return () => {
      a.removeEventListener("change", f);
      b.removeEventListener("change", f);
    };
  }, []);
  useEffect(() => setOpen(false), [path, search, mode]);
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);
  const expanded = mode === "push" ? !prefs.navCollapsed : mode === "drawer" ? true : open;
  const toggle = () => (mode === "push" ? setPrefs({ navCollapsed: !prefs.navCollapsed }) : setOpen(!open));
  return { mode, expanded, open, setOpen, toggle };
}

/** 外框上的标记：rail.css 按它摆导航栏 */
export const navAttrs = (nav: NavState) => ({ "data-nav": nav.expanded ? "expanded" : "collapsed", "data-nav-mode": nav.mode });

/** 导航栏本身：普通页面和做题界面共用 */
export function Sidebar({ me, nav }: { me: Me; nav: NavState }) {
  const { path, search } = useLocation();
  const isMember = me.role === "member";
  const isAdmin = !!me.isAdmin;
  const inAdmin = path.startsWith("/admin");
  // 签到只给校内账号
  const campus = isMember && me.member?.kind !== "external";
  const att = useApi<AttendanceState>(campus ? "/api/attendance" : null, { refreshMs: 120_000 });
  const live = !!att.data && att.data.evening.open && !att.data.evening.record && !att.data.current;
  // 管理员导航上“新生报名”旁边的数字
  const apps = useApi<{ new: number }>(isAdmin ? "/api/admin/applications/count" : null, { refreshMs: 300_000 });
  const leaves = useApi<{ pending: number }>(isAdmin ? "/api/admin/leaves/count" : null, { refreshMs: 300_000 });
  const newApps = apps.data?.new ?? 0;
  const pendingLeaves = leaves.data?.pending ?? 0;
  const fresh = newApps + pendingLeaves;
  const admin = ADMIN_NAV.map((n) =>
    n.to === "/admin/applications" ? { ...n, count: newApps, countLabel: `${newApps} 条新报名` } : n.to === "/admin/leaves" ? { ...n, count: pendingLeaves, countLabel: `${pendingLeaves} 条请假待审批` } : n,
  );
  const member = MEMBER_NAV.filter((n) => campus || n.to !== "/checkin").map((n) => (n.to === "/checkin" ? { ...n, dot: live } : n));
  const guest = GUEST_NAV.filter((n) => n.to !== "/about" && n.to !== "/login");
  const name = me.member?.name ?? "";
  // 没做过题的人看到「开始做题」，去题库
  const fabLabel = hasLastOj() ? "继续做题" : "开始做题";
  const label = nav.mode === "drawer" ? "关闭导航" : nav.expanded ? "收起导航栏" : "展开导航栏";

  return (
    <aside className="sidebar" id="sidebar" data-open={nav.open || undefined}>
      <div className="sidebar-inner">
        <div className="sidebar-scroll">
          <div className="rail-head">
            <button type="button" className="rail-toggle" aria-label={label} title={label} aria-expanded={nav.expanded} aria-controls="sidebar" onClick={nav.toggle}>
              <Icon name="menu" size={22} />
            </button>
            <Link to="/" className="brand" tabIndex={nav.expanded ? undefined : -1}>
              <span className="stack" style={{ gap: 1 }}>
                <span className="brand-name">海纳协会</span>
                <span className="brand-sub">智慧算法网络协会</span>
              </span>
            </Link>
          </div>
          {/* Material 皮肤：「继续做题」浮动按钮，跳到上次做题的地址；没做过题时是「开始做题」（液态玻璃皮肤不显示） */}
          <Link to={lastOj()} className="nav-fab" aria-label={fabLabel} ct="oj:fab">
            <Icon name="code" size={22} />
            <span className="nav-text">{fabLabel}</span>
          </Link>
          {/* 在后台里时，后台菜单放在最上面，不用往下翻 */}
          {isAdmin && inAdmin && <NavList items={admin} path={path} label="管理" small />}
          <NavList items={isMember ? member : guest} path={path} label="主导航" />
          <NavList items={isMember ? TOOLS_NAV : TOOLS_NAV.slice(0, 1)} path={path} label="学习工具" small />
          <NavList items={ASSOC_NAV} path={path} label="协会" small />
          {/* 不在后台时管理只占一项，导航栏不至于太长 */}
          {isAdmin && !inAdmin && <NavList items={[{ to: "/admin", label: "进入后台", short: "后台", icon: "sliders", match: () => false, count: fresh }]} path={path} label="管理" small />}
        </div>
        {/* 头像、设置、登录固定在底部，不跟着菜单滚动 */}
        {isMember ? (
            <div className="me-card">
              <Link to="/me" className="me-card-link" aria-label="我的主页">
                <Avatar src={me.member?.avatar} name={name} />
              </Link>
              <Link to="/me" tabIndex={nav.expanded ? undefined : -1} className="grow stack me-card-link me-card-text" style={{ gap: 0, minWidth: 0 }}>
                <span style={{ fontSize: "var(--fs-sm)", lineHeight: "22px", fontWeight: 600 }} className="ellipsis">
                  {name}
                </span>
                <span className="xsmall sub ellipsis">{[me.member?.className, isAdmin ? "管理员" : null].filter(Boolean).join(" · ") || me.member?.studentNo}</span>
              </Link>
              <Link to="/settings#settings" tabIndex={nav.expanded ? undefined : -1} className="icon-btn me-card-text" aria-label="外观与设置" style={{ border: 0, background: "transparent" }}>
                <Icon name="sun" size={18} />
              </Link>
            </div>
          ) : (
            <div className="me-card guest-card">
              <span className="grow me-card-text" style={{ fontSize: "var(--fs-sm)", lineHeight: "22px", fontWeight: 600 }}>
                游客
              </span>
              <span className="row" style={{ gap: 6 }}>
                <Link to={loginHref(path + search)} className="btn btn-primary btn-sm">
                  登录
                </Link>
                <Link to={loginHref(path + search, "register")} tabIndex={nav.expanded ? undefined : -1} className="btn btn-ghost btn-sm me-card-text">
                  注册
                </Link>
              </span>
            </div>
          )}
      </div>
    </aside>
  );
}

/** 浮在上方或抽屉打开时的遮罩 */
export function NavScrim({ nav }: { nav: NavState }) {
  if (!nav.open || nav.mode === "push") return null;
  return <div className="drawer-scrim" aria-hidden="true" onClick={() => nav.setOpen(false)} />;
}

export function Shell({ me, children }: { me: Me; children: React.ReactNode }) {
  const { path } = useLocation();
  const nav = useNav();
  const isAdmin = !!me.isAdmin;
  const isMember = me.role === "member";
  const campus = isMember && me.member?.kind !== "external";
  const all = [...(isMember ? MEMBER_NAV.filter((n) => campus || n.to !== "/checkin") : GUEST_NAV), ...TOOLS_NAV, ...ASSOC_NAV, ...(isAdmin ? ADMIN_NAV : [])];
  const title = all.find((n) => n.match(path))?.label ?? "海纳协会";
  // 手机顶栏上给管理员看的待处理数（新报名 + 请假），和导航栏里的是同一份数据
  const apps = useApi<{ new: number }>(isAdmin ? "/api/admin/applications/count" : null, { refreshMs: 300_000 });
  const leaves = useApi<{ pending: number }>(isAdmin ? "/api/admin/leaves/count" : null, { refreshMs: 300_000 });
  const fresh = (apps.data?.new ?? 0) + (leaves.data?.pending ?? 0);

  return (
    <div className="shell has-rail" {...navAttrs(nav)}>
      <header className="topbar">
        <button type="button" className="icon-btn" aria-label="打开导航" aria-expanded={nav.open} aria-controls="sidebar" onClick={() => nav.setOpen(true)}>
          <Icon name="menu" size={20} />
        </button>
        <span className="topbar-title ellipsis">{title}</span>
        {isAdmin && !path.startsWith("/admin") && !!fresh && (
          <span className="nav-count num" aria-label={`${fresh} 条待处理`}>
            {fresh > 99 ? "99+" : fresh}
          </span>
        )}
      </header>
      <NavScrim nav={nav} />
      <Sidebar me={me} nav={nav} />
      <main className="main" id="main" data-page-root>
        {children}
      </main>
    </div>
  );
}

import { Avatar } from "./Avatar";
import { useEffect, useState } from "react";
import { useApi } from "../api";
import { Icon, type IconName } from "../icons";
import { Link, useLocation } from "../router";
import { loginHref } from "../session";
import { lastOj } from "./NavRail";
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
  { to: "/oj", label: "刷题", icon: "code", match: (p) => p.startsWith("/oj") },
  { to: "/rank", label: "排行", icon: "chart", match: (p) => p === "/rank" },
  { to: "/checkin", label: "签到", icon: "camera", match: (p) => p.startsWith("/checkin") },
  { to: "/notices", label: "公告与活动", short: "公告", icon: "megaphone", match: (p) => p.startsWith("/notices") },
  { to: "/me", label: "我的", icon: "user", match: (p) => p.startsWith("/me") || p.startsWith("/u/") || p === "/settings" || p === "/password" },
];

/** 协会介绍（含学生成就）：侧边栏单独一组 */
const ASSOC_NAV: NavItem[] = [{ to: "/about", label: "协会介绍", short: "协会", icon: "flag", match: (p) => p === "/about" }];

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
  { to: "/admin/pins", label: "蓝色钉子", icon: "pin", match: (p) => p.startsWith("/admin/pins") },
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

function NavList({ items, path, label, small }: { items: NavItem[]; path: string; label: string; small?: boolean }) {
  const i = items.findIndex((n) => n.match(path));
  return (
    <nav className="nav" aria-label={label}>
      {small && <span className="nav-label">{label}</span>}
      <div className="nav-items">
        <span className="nav-pill" aria-hidden="true" hidden={i < 0} style={{ "--i": i } as React.CSSProperties} />
        {items.map((n) => (
          <Link key={n.to} to={n.to} className="nav-item" aria-current={n.match(path) ? "page" : undefined} vt={n.to === "/oj" ? "oj-hero" : undefined}>
            <Icon name={n.icon} />
            <span className="nav-text">{n.label}</span>
            {n.short && (
              <span className="nav-short" aria-hidden="true">
                {n.short}
              </span>
            )}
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

export function Shell({ me, children }: { me: Me; children: React.ReactNode }) {
  const { path, search } = useLocation();
  const isMember = me.role === "member";
  const isAdmin = !!me.isAdmin;
  const inAdmin = path.startsWith("/admin");
  // 手机上侧栏收起来，点左上角 ☰ 从左边滑出；换页、点遮罩、按 Esc 都会收起
  const [open, setOpen] = useState(false);
  useEffect(() => setOpen(false), [path, search]);
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);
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
  const all = [...(isMember ? member : guest), ...ASSOC_NAV, ...(isAdmin ? admin : [])];
  const title = all.find((n) => n.match(path))?.label ?? "海纳协会";
  const name = me.member?.name ?? "";

  return (
    <div className="shell">
      <header className="topbar">
        <button type="button" className="icon-btn" aria-label="打开导航" aria-expanded={open} aria-controls="sidebar" onClick={() => setOpen(true)}>
          <Icon name="menu" size={20} />
        </button>
        <span className="topbar-title ellipsis">{title}</span>
        {isAdmin && !inAdmin && !!fresh && (
          <span className="nav-count num" aria-label={`${fresh} 条待处理`}>
            {fresh > 99 ? "99+" : fresh}
          </span>
        )}
      </header>
      {open && <div className="drawer-scrim" aria-hidden="true" onClick={() => setOpen(false)} />}
      <aside className="sidebar" id="sidebar" data-open={open || undefined}>
        <div className="sidebar-inner">
          <div className="sidebar-scroll">
            <Link to="/" className="brand">
              <BrandMark />
              <span className="stack" style={{ gap: 1 }}>
                <span className="brand-name">海纳协会</span>
                <span className="brand-sub">智慧算法网络协会</span>
              </span>
            </Link>
            {/* Material 皮肤：顶部「继续做题」浮动按钮，跳到上次做题的地址（液态玻璃皮肤不显示） */}
            <Link to={lastOj()} className="nav-fab" aria-label="继续做题" vt="oj-hero">
              <Icon name="code" size={22} />
              <span className="nav-text">继续做题</span>
            </Link>
            <NavList items={isMember ? member : guest} path={path} label="主导航" />
            <NavList items={ASSOC_NAV} path={path} label="协会" small />
            {isAdmin &&
              (inAdmin ? (
                <NavList items={admin} path={path} label="管理" small />
              ) : (
                // 不在后台时管理只占一项，侧栏不至于太长；宽屏、手机一样
                <NavList items={[{ to: "/admin", label: "进入后台", short: "后台", icon: "sliders", match: () => false, count: fresh }]} path={path} label="管理" small />
              ))}
            {isMember ? (
              <div className="me-card">
                <Link to="/me" className="me-card-link" aria-label="我的主页">
                  <Avatar src={me.member?.avatar} name={name} />
                </Link>
                <Link to="/me" className="grow stack me-card-link" style={{ gap: 0, minWidth: 0 }}>
                  <span style={{ fontSize: "var(--fs-sm)", lineHeight: "22px", fontWeight: 600 }} className="ellipsis">
                    {name}
                  </span>
                  <span className="xsmall sub ellipsis">
                    {[me.member?.className, isAdmin ? "管理员" : null].filter(Boolean).join(" · ") || me.member?.studentNo}
                  </span>
                </Link>
                <Link to="/settings#settings" className="icon-btn" aria-label="外观与设置" style={{ border: 0, background: "transparent" }}>
                  <Icon name="sun" size={18} />
                </Link>
              </div>
            ) : (
              <div className="me-card guest-card">
                <span className="grow" style={{ fontSize: "var(--fs-sm)", lineHeight: "22px", fontWeight: 600 }}>
                  游客
                </span>
                <span className="row" style={{ gap: 6 }}>
                  <Link to={loginHref(path + search)} className="btn btn-primary btn-sm">
                    登录
                  </Link>
                  <Link to={loginHref(path + search, "register")} className="btn btn-ghost btn-sm">
                    注册
                  </Link>
                </span>
              </div>
            )}
          </div>
        </div>
      </aside>
      <main className="main" id="main">
        {children}
      </main>
    </div>
  );
}

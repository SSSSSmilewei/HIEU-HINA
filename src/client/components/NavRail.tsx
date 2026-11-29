import { Icon } from "../icons";
import { usePrefs } from "../prefs";
import { Link, useLocation } from "../router";
import { useMe } from "../session";
import { BrandMark, GUEST_NAV, MEMBER_NAV } from "./Shell";

const LAST_OJ = "hiana.oj.last";

/** 记下最近一次做题的地址，导航栏的「继续做题」跳回去 */
export function rememberOj(path: string) {
  try {
    localStorage.setItem(LAST_OJ, path);
  } catch {
    /* 存不了就算了 */
  }
}

export function lastOj(): string {
  try {
    const p = localStorage.getItem(LAST_OJ);
    if (p && /^\/(oj|courses)\//.test(p)) return p;
  } catch {
    /* 读不了就去题库 */
  }
  return "/oj";
}

/**
 * 做题界面（题库、做题、作业台、仓库）左边的图标栏（Material 皮肤，宽度 ≥ 600px 时显示）。
 * 液态玻璃皮肤和手机上不显示，做题界面仍用顶栏左上角的 HI·NA 返回。
 */
export function NavRail() {
  const { path } = useLocation();
  const { me } = useMe();
  const isMember = me.role === "member";
  const campus = isMember && me.member?.kind !== "external";
  const items = (isMember ? MEMBER_NAV : GUEST_NAV.filter((n) => n.to !== "/about" && n.to !== "/login")).filter((n) => campus || n.to !== "/checkin");
  return (
    <nav className="md-rail" aria-label="主导航">
      <Link to="/" className="md-rail-brand" aria-label="海纳协会首页">
        <BrandMark />
      </Link>
      {items.map((n) => {
        const on = n.match(path) || (n.to === "/oj" && (path.startsWith("/repos") || /^\/courses\/[^/]+\/hw\//.test(path)));
        return (
          <Link key={n.to} to={n.to} className="md-rail-item" aria-current={on ? "page" : undefined}>
            <span className="md-rail-icon">
              <Icon name={n.icon} size={22} />
            </span>
            <span className="md-rail-label">{n.short ?? n.label}</span>
          </Link>
        );
      })}
    </nav>
  );
}

/** 做题界面套一层：Material 皮肤下左边多一条图标栏，.ide 右移让出位置 */
export function IdeFrame({ children }: { children: React.ReactNode }) {
  const [prefs] = usePrefs();
  return (
    <div className={`ide-frame${prefs.ideDark ? " md-force-dark" : ""}`}>
      <NavRail />
      {children}
    </div>
  );
}

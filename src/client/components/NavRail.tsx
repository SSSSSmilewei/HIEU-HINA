import { usePrefs } from "../prefs";
import { useMe } from "../session";
import { NavScrim, Sidebar, navAttrs, useNav } from "./Shell";

const LAST_OJ = "hiana.oj.last";

/** 记下最近一次做题的地址，导航栏的「继续做题」跳回去 */
export function rememberOj(path: string) {
  try {
    localStorage.setItem(LAST_OJ, path);
  } catch {
    /* 存不了就算了 */
  }
}

function savedOj(): string | null {
  try {
    const p = localStorage.getItem(LAST_OJ);
    if (p && /^\/(oj|courses)\//.test(p)) return p;
  } catch {
    /* 读不了就当没有 */
  }
  return null;
}

/** 这台设备上有没有做过题 */
export const hasLastOj = () => savedOj() !== null;

/** 上次做题的地址；没做过就是题库 */
export const lastOj = (): string => savedOj() ?? "/oj";

/**
 * 做题界面（题库、做题、作业台、仓库）套一层：左边是和普通页面同一个导航栏（宽度 ≥ 600px 时），
 * 展开 / 收起跟普通页面一样，不会自动收起；.ide 的左边跟着导航栏的宽度。
 * 手机上不显示导航栏，做题界面仍用顶栏左上角的 HI·NA 返回。
 */
export function IdeFrame({ children }: { children: React.ReactNode }) {
  const [prefs] = usePrefs();
  const { me } = useMe();
  const nav = useNav();
  return (
    <div className={`ide-frame has-rail${prefs.ideDark ? " md-force-dark" : ""}`} {...navAttrs(nav)}>
      <NavScrim nav={nav} />
      <Sidebar me={me} nav={nav} />
      {children}
    </div>
  );
}

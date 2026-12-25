import { lazy, useEffect, useMemo, useState } from "react";
import { api, clearCache, onUnauthorized } from "./api";
import { playHandoff } from "./handoff";
import { IdeFrame, rememberOj } from "./components/NavRail";
import { BrandMark, Shell } from "./components/Shell";
import { PageContent } from "./components/PageContent";
import { StartPage } from "./pages/Start";
import { HomePage } from "./pages/Home";
import { DeviceLinkPage, LoginPage, PasswordPage } from "./pages/Login";
import { Onboarding, needsOnboarding } from "./components/Onboarding";
import { NoticeGate } from "./components/NoticeGate";
import { shouldPlayIntro } from "./intro";
import { Link, matchPath, navigate, setPrefetcher, useLocation } from "./router";
import { MeContext, loginHref, safeNext } from "./session";
import type { Me } from "./types";
import { Empty } from "./ui";

const AdminMembersPage = lazy(() => import("./pages/admin/Members").then((m) => ({ default: m.AdminMembersPage })));
const AdminNoticesPage = lazy(() => import("./pages/admin/Notices").then((m) => ({ default: m.AdminNoticesPage })));
const AdminSettingsPage = lazy(() => import("./pages/admin/Settings").then((m) => ({ default: m.AdminSettingsPage })));
const AdminTodayPage = lazy(() => import("./pages/admin/Today").then((m) => ({ default: m.AdminTodayPage })));
const AboutPage = lazy(() => import("./pages/About").then((m) => ({ default: m.AboutPage })));
const AdminApplicationsPage = lazy(() => import("./pages/AdminApplications").then((m) => ({ default: m.AdminApplicationsPage })));
const AdminPinsPage = lazy(() => import("./pages/AdminPins").then((m) => ({ default: m.AdminPinsPage })));
const AttendancePage = lazy(() => import("./pages/Attendance").then((m) => ({ default: m.AttendancePage })));
const CoursePage = lazy(() => import("./pages/Course").then((m) => ({ default: m.CoursePage })));
const CoursesPage = lazy(() => import("./pages/Courses").then((m) => ({ default: m.CoursesPage })));
const DownloadPage = lazy(() => import("./pages/Download").then((m) => ({ default: m.DownloadPage })));
const FormatPage = lazy(() => import("./pages/Format").then((m) => ({ default: m.FormatPage })));
const BlockPage = lazy(() => import("./pages/BlockDetail").then((m) => ({ default: m.BlockPage })));
const SiteGraphPage = lazy(() => import("./pages/BlockDetail").then((m) => ({ default: m.SiteGraphPage })));
const LessonPage = lazy(() => import("./pages/Lesson").then((m) => ({ default: m.LessonPage })));
const LevelPage = lazy(() => import("./pages/Level").then((m) => ({ default: m.LevelPage })));
const LevelMapPage = lazy(() => import("./pages/LevelMap").then((m) => ({ default: m.LevelMapPage })));
const OjWorkspacePage = lazy(() => import("./pages/OjWorkspace").then((m) => ({ default: m.OjWorkspacePage })));
const RankingPage = lazy(() => import("./pages/Ranking").then((m) => ({ default: m.RankingPage })));
const AdminRankingPage = lazy(() => import("./pages/admin/Ranking").then((m) => ({ default: m.AdminRankingPage })));
const AdminOjBoardPage = lazy(() => import("./pages/admin/OjBoard").then((m) => ({ default: m.AdminOjBoardPage })));
const AdminLeavesPage = lazy(() => import("./pages/admin/Leaves").then((m) => ({ default: m.AdminLeavesPage })));
const OjBankPage = lazy(() => import("./pages/OjBank").then((m) => ({ default: m.OjBankPage })));
const OjExplorePage = lazy(() => import("./pages/OjExplore").then((m) => ({ default: m.OjExplorePage })));
const CourseWorldPage = lazy(() => import("./pages/CourseWorld").then((m) => ({ default: m.CourseWorldPage })));
const ExamPage = lazy(() => import("./pages/ExamPage").then((m) => ({ default: m.ExamPage })));
const VocabPage = lazy(() => import("./pages/Vocab").then((m) => ({ default: m.VocabPage })));
const NotesPage = lazy(() => import("./pages/Notes").then((m) => ({ default: m.NotesPage })));
const NoticesPage = lazy(() => import("./pages/Notices").then((m) => ({ default: m.NoticesPage })));
const UserPage = lazy(() => import("./pages/UserPage").then((m) => ({ default: m.UserPage })));
const ProfilePage = lazy(() => import("./pages/Profile").then((m) => ({ default: m.ProfilePage })));
const ReportPage = lazy(() => import("./pages/Report").then((m) => ({ default: m.ReportPage })));
const ReposPage = lazy(() => import("./pages/Repos").then((m) => ({ default: m.ReposPage })));
const RepoPage = lazy(() => import("./pages/Repos").then((m) => ({ default: m.RepoPage })));

/** 鼠标移到链接上就先下载那一页的代码，点下去时换页动画不用等（router.tsx 的 prefetch） */
const PREFETCH: [string, () => Promise<unknown>][] = [
  ["/courses", () => import("./pages/Courses")],
  ["/courses/:slug/learn/:page", () => import("./pages/Lesson")],
  ["/courses/:slug/hw/:assignment/:problem?", () => import("./pages/OjWorkspace")],
  ["/courses/:slug", () => import("./pages/Course")],
  ["/blocks/:slug", () => import("./pages/BlockDetail")],
  ["/oj", () => import("./pages/OjBank")],
  ["/oj/p/:id", () => import("./pages/OjWorkspace")],
  ["/oj/explore/:id?", () => import("./pages/OjExplore")],
  ["/notices", () => import("./pages/Notices")],
  ["/vocab", () => import("./pages/Vocab")],
  ["/notes", () => import("./pages/Notes")],
  ["/rank", () => import("./pages/Ranking")],
  ["/u/:username", () => import("./pages/UserPage")],
  ["/settings", () => import("./pages/Profile")],
  ["/repos/:name?", () => import("./pages/Repos")],
];
setPrefetcher((path) => {
  const hit = PREFETCH.find(([pattern]) => matchPath(pattern, path));
  hit?.[1]().catch(() => {
    /* 预加载失败不要紧，真正打开时还会再下载 */
  });
});

function Boot() {
  return (
    <div className="boot" aria-busy="true" aria-label="正在打开">
      <BrandMark />
    </div>
  );
}

function Redirect({ to }: { to: string }) {
  useEffect(() => navigate(to, { replace: true }), [to]);
  return null;
}

/** 要登录才能看的页面。其余的游客也能看；网址写错了就显示「没有这个页面」，不带去登录。 */
const MEMBER_ONLY = ["/admin", "/checkin", "/link", "/me", "/notes", "/password", "/repos", "/settings"];
const needsLogin = (path: string) => MEMBER_ONLY.some((p) => path === p || path.startsWith(`${p}/`));

const homeButton = (
  <Link to="/" className="btn btn-primary">
    回到首页
  </Link>
);

export function App() {
  const { path, search } = useLocation();
  const [me, setMe] = useState<Me | null>(null);
  const [onboardingDone, setOnboarding] = useState(false);

  useEffect(() => {
    api<Me>("/api/auth/me")
      .then(setMe)
      .catch(() => setMe({ role: null }));
  }, []);

  // 登录过期：只在本来是登录状态时处理（游客点到要登录的功能回 401 是正常的），单次登录周期只处理一次，清缓存并带原地址去登录页
  const loggedIn = !!me?.role;
  useEffect(() => {
    if (!loggedIn) return;
    let handled = false;
    return onUnauthorized(() => {
      if (handled) return;
      handled = true;
      clearCache();
      setMe({ role: null });
      const here = location.pathname + location.search;
      const href = loginHref(here);
      navigate(`${href}${href.includes("?") ? "&" : "?"}expired=1`, { replace: true });
    });
  }, [loggedIn]);

  const onboarding = !onboardingDone && needsOnboarding(me?.member?.id);

  const ctx = useMemo(() => ({ me: me ?? { role: null }, setMe: (m: Me) => setMe(m) }), [me]);
  // 从开场动画「进入平台」过来：账号信息到了、页面画出来以后，揭开接住动画的白屏（平时不会播）
  useEffect(() => {
    if (me) playHandoff();
  }, [me]);

  // 以前发出去的激活链接 /k/口令：旧口令现在当重置码用
  const k = matchPath("/k/:code", path);
  if (k) return <Redirect to={`/login?mode=reset&code=${encodeURIComponent(k.code)}`} />;
  if (!me) return <Boot />;

  const loggedOut = () => {
    setMe({ role: null });
    navigate("/", { replace: true });
  };
  const next = safeNext(new URLSearchParams(search).get("next"));

  // 游客第一次打开首页：先去看开场动画（只自动跳这一次；登录的成员不跳）
  if (path === "/" && !me.role && shouldPlayIntro()) {
    location.replace("/intro/");
    return <Boot />;
  }

  if (path === "/admin/login") return <Redirect to={me.role ? "/admin" : loginHref("/admin")} />;
  if (path === "/honors") return <Redirect to="/about#honors" />;
  if (path === "/login") {
    if (me.role) return <Redirect to={next} />;
    return <LoginPage onLogin={(m) => (setMe(m), navigate(next, { replace: true }))} />;
  }

  // 游客打开要登录的页面：先去登录，登录完回来
  if (!me.role && needsLogin(path)) return <Redirect to={loginHref(path + search)} />;
  if (path === "/password" && me.role) return <PasswordPage me={me} />;
  if (path === "/link" && me.role) return <DeviceLinkPage me={me} />;

  const isAdmin = !!me.isAdmin;
  let page: React.ReactNode;
  const course = matchPath("/courses/:slug", path);
  const lesson = matchPath("/courses/:slug/learn/:page", path);
  const block = matchPath("/blocks/:slug", path);
  const levelMap = matchPath("/courses/:slug/map", path);
  const seaMap = matchPath("/courses/:slug/sea", path);
  const userPage = matchPath("/u/:username", path);
  const levelPage = matchPath("/courses/:slug/levels/:chapter/:level", path);
  if (path.startsWith("/admin")) {
    if (!isAdmin) page = <Empty title="这里需要管理员账号" action={homeButton}>你的账号没有管理权限。如果需要，请联系会长开通。</Empty>;
    else if (path === "/admin") page = <AdminTodayPage />;
    else if (path === "/admin/members") page = <AdminMembersPage selfId={me.member?.id ?? null} />;
    else if (path === "/admin/notices") page = <AdminNoticesPage />;
    else if (path === "/admin/settings") page = <AdminSettingsPage />;
    else if (path === "/admin/report") page = <ReportPage />;
    else if (path === "/admin/pins") page = <AdminPinsPage />;
    else if (path === "/admin/applications") page = <AdminApplicationsPage />;
    else if (path === "/admin/ranking") page = <AdminRankingPage />;
    else if (path === "/admin/leaves") page = <AdminLeavesPage />;
    else if (path === "/admin/oj") page = <AdminOjBoardPage />;
    else page = <Redirect to="/admin" />;
  } else if (path === "/") page = <HomePage />;
  else if (path === "/start") page = <StartPage />;
  else if (path === "/courses") page = <CoursesPage />;
  else if (path === "/courses/format") page = <FormatPage />;
  else if (path === "/blocks") page = <SiteGraphPage />;
  else if (block) page = <BlockPage key={block.slug} slug={block.slug} />;
  else if (levelMap) page = <LevelMapPage key={levelMap.slug} slug={levelMap.slug} />;
  // 深海地图已并入探险世界（12-10 负责人定）：旧地址重定向过去
  else if (seaMap) page = <Redirect to={`/courses/${seaMap.slug}/world`} />;
  else if (levelPage) page = <LevelPage key={`${levelPage.chapter}/${levelPage.level}`} slug={levelPage.slug} chapter={levelPage.chapter} level={levelPage.level} />;
  else if (course) page = <CoursePage key={course.slug} slug={course.slug} />;
  else if (lesson) page = <LessonPage key={lesson.slug} slug={lesson.slug} page={lesson.page} />;
  else if (path === "/checkin") page = me.member?.kind === "external" ? <Empty title="校外账号不用签到" action={homeButton}>签到只面向校内成员，你可以直接开始学习。</Empty> : <AttendancePage />;
  else if (path === "/download") page = <DownloadPage />;
  else if (path === "/notices") page = <NoticesPage />;
  else if (path === "/rank") page = <RankingPage />;
  else if (path === "/vocab") page = <VocabPage />;
  else if (path === "/notes") page = <NotesPage />;
  // 「我的」就是自己的主页（GitHub 式，/u/用户名）；还没设用户名时先去设置页设一个
  else if (path === "/me") page = me.member?.username ? <Redirect to={`/u/${me.member.username}`} /> : <Redirect to="/settings#username-form" />;
  else if (path === "/settings") page = <ProfilePage me={me} onLogout={loggedOut} />;
  else if (userPage) page = <UserPage username={userPage.username} />;
  else page = <Empty title="没有这个页面" action={homeButton}>网址可能写错了，或者这个页面已经搬走。</Empty>;

  // 做题界面是全屏的 IDE，不套侧边栏
  const ojProblem = matchPath("/oj/p/:id", path);
  const hw = matchPath("/courses/:slug/hw/:assignment", path) ?? matchPath("/courses/:slug/hw/:assignment/:problem", path);
  const exam = matchPath("/courses/:slug/exam/:id", path);
  if (exam) {
    return (
      <MeContext.Provider value={ctx}>
        <PageContent key={path} fallback={<Boot />}>
          <ExamPage course={exam.slug} id={exam.id} />
        </PageContent>
      </MeContext.Provider>
    );
  }
  // 仓库页（要登录）：和做题界面一样是全屏的 IDE 风格
  const repoPage = matchPath("/repos/:name", path);
  if (me.role && (path === "/repos" || repoPage)) {
    return (
      <MeContext.Provider value={ctx}>
        <PageContent key={path} fallback={<Boot />}>
          <IdeFrame>{repoPage ? <RepoPage name={repoPage.name} /> : <ReposPage />}</IdeFrame>
        </PageContent>
      </MeContext.Provider>
    );
  }
  // 算法试炼题库（故事 5.1）：游客也能看，全屏 IDE 风格
  if (path === "/oj") {
    return (
      <MeContext.Provider value={ctx}>
        <PageContent key={path} fallback={<Boot />}>
          <IdeFrame>
            <OjBankPage />
          </IdeFrame>
        </PageContent>
      </MeContext.Provider>
    );
  }
  // 算法试炼 · 探险模式：群岛总览（/oj/explore）和单岛闯关路线（/oj/explore/:id）都是整屏像素页
  const explore = matchPath("/oj/explore", path) ?? matchPath("/oj/explore/:id", path);
  if (explore) {
    return (
      <MeContext.Provider value={ctx}>
        <PageContent key={path} fallback={<Boot />}>
          <OjExplorePage id={explore.id} />
        </PageContent>
      </MeContext.Provider>
    );
  }
  if (ojProblem || hw) {
    rememberOj(path + search);
    return (
      <MeContext.Provider value={ctx}>
        <PageContent key={path.split("/").slice(0, 5).join("/")} fallback={<Boot />}>
          <IdeFrame>{ojProblem ? <OjWorkspacePage problem={ojProblem.id} /> : <OjWorkspacePage course={hw!.slug} assignment={hw!.assignment} problemId={hw!.problem} />}</IdeFrame>
        </PageContent>
      </MeContext.Provider>
    );
  }

  // 协会页是一整张海报（新生介绍书），不套侧边栏和底栏，自己有顶栏回平台
  if (path === "/about") {
    return (
      <MeContext.Provider value={ctx}>
        <PageContent key={path} fallback={<Boot />}>
          <AboutPage />
        </PageContent>
      </MeContext.Provider>
    );
  }

  // 学习线的探险世界：整屏像素页，不套侧边栏
  const courseWorld = matchPath("/courses/:slug/world", path);
  if (courseWorld) {
    return (
      <MeContext.Provider value={ctx}>
        <PageContent key={path} fallback={<Boot />}>
          <CourseWorldPage slug={courseWorld.slug} />
        </PageContent>
      </MeContext.Provider>
    );
  }

  return (
    <MeContext.Provider value={ctx}>
      {me.role && (onboarding ? <Onboarding onDone={() => setOnboarding(false)} /> : <NoticeGate />)}
      <Shell me={me}>
        <div key={path} className="page-wrap">
          <PageContent>{page}</PageContent>
        </div>
      </Shell>
    </MeContext.Provider>
  );
}

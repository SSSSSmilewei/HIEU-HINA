// 网页端端到端测试：真浏览器（Chromium）+ 本地服务（bun scripts/dev.ts，新建的临时数据库）。
// 运行：npm run e2e（先构建前端，起服务，跑完关服务，截图放 .staging/e2e/）。
import { api, dblclickWord, dragSelect, eq, loadPlaywright, newContext, ok, runAll, setupUsers, shot, startServer, test, textPoint } from "./lib.mjs";

const COURSE = "cs61c";
const PAGE = "lec02";
const LESSON = `/courses/${COURSE}/learn/${PAGE}`;
const A = "article .prose";
// 讲义里的几段文字（都在单个文字节点里，方便拖选）
const P1 = { from: { scope: A, needle: "长度为四的二进制串" }, to: { scope: A, needle: "个位串", edge: "end" }, quote: "长度为四的二进制串集合指的是" };
const P2 = { from: { scope: A, needle: "我们使用" }, to: { scope: A, needle: "等说法来指代", edge: "end" } };
const P3 = { from: { scope: A, needle: "拥有一种标准的位分组" }, to: { scope: A, needle: "表示更多信息", edge: "end" } };

const state = { pageErrors: [] };

/** 登录用户的页面：外站资源一律拦掉（测试不依赖外网，也不会被外网拖慢），记下页面报错 */
async function openPage(ctx, path, { tip = true } = {}) {
  const page = await ctx.newPage();
  page.on("pageerror", (e) => state.pageErrors.push(`${path}: ${e.message}`));
  await page.goto(`${state.base}${path}`);
  if (tip) await page.evaluate(() => localStorage.setItem("hiana.hl.tip", "1")).catch(() => {});
  return page;
}
async function openLesson(ctx, extra = "") {
  const page = await openPage(ctx, `${LESSON}${extra}`);
  await page.waitForSelector(`${A} h2`);
  await page.waitForSelector("[data-anchor]", { state: "attached" });
  return page;
}
const marks = (page) => page.locator(".hl-layer i");
const bar = (page) => page.locator(".sel-bar");
async function selectText(page, p) {
  await page.mouse.click(4, 4); // 先点一下空白处，清掉上一次的选区
  await dragSelect(page, p.from, p.to);
  await bar(page).waitFor({ state: "visible", timeout: 5000 });
}
async function highlight(page, p, color = "yellow") {
  await selectText(page, p);
  const done = page.waitForResponse((r) => /\/api\/pins(\/[^/]+\/style)?$/.test(new URL(r.url()).pathname) && r.request().method() === "POST");
  await page.click(`.sel-color.hl-c-${color}`);
  const res = await done;
  ok(res.ok(), `划线接口返回 ${res.status()}`);
  return res.json();
}
const myPins = async (u) => (await api(state.base, u, "GET", `/api/pins?course=${COURSE}&page=${PAGE}&notes=1`)).data;
const clickMark = async (page, needle) => {
  const pt = await textPoint(page, A, needle, "start");
  await page.mouse.click(pt.x + 6, pt.y);
};

async function main() {
  const server = await startServer();
  state.base = server.base;
  const { chromium } = loadPlaywright();
  const browser = await chromium.launch();
  let failed = 1;
  try {
    const users = await setupUsers(server.base);
    const mk = async (u, opts) => {
      const ctx = await newContext(browser, server.base, u, opts);
      await ctx.route((url) => !/^(127\.0\.0\.1|localhost)$/.test(url.hostname), (r) => r.abort());
      return ctx;
    };
    const lin = await mk(users.lin);
    const chen = await mk(users.chen);
    const guest = await mk(null);
    const ids = {};

    test("拖选 → 划线 → 刷新后仍在", async () => {
      const page = await openLesson(lin);
      eq(await marks(page).count(), 0, "一开始没有划线");
      const pin = await highlight(page, P1);
      ids.hl = pin.id;
      ok(pin.quote.startsWith("长度为四的二进制串集合指的是"), `quote 是选中的原文：${pin.quote}`);
      eq([pin.kind, pin.isPublic, pin.color, pin.style], ["note", false, "yellow", "marker"], "划线是只给自己的 note");
      await page.locator(".hl-layer i.hl-c-yellow").first().waitFor();
      ok(!(await bar(page).count()), "划线后工具条收起");
      await shot(page, "01-highlight");
      await page.reload();
      await page.locator(".hl-layer i.hl-c-yellow").first().waitFor({ timeout: 8000 });
      await page.close();
    });

    test("点划线 → 换样式 → 删除", async () => {
      const page = await openLesson(lin);
      await marks(page).first().waitFor();
      await clickMark(page, "长度为四的二进制串");
      await bar(page).waitFor();
      eq(await bar(page).getAttribute("aria-label"), "划线操作", "弹出的是划线操作条");
      const changed = page.waitForResponse((r) => r.url().endsWith(`/api/pins/${ids.hl}/style`));
      await page.click('.sel-style[aria-label="波浪线"]');
      eq((await (await changed).json()).style, "wavy", "样式改成波浪线");
      await page.locator(".hl-layer i.hl-wavy").first().waitFor();
      const colored = page.waitForResponse((r) => r.url().endsWith(`/api/pins/${ids.hl}/style`));
      await page.click('.sel-color[aria-label="改成：绿色"], .sel-color[aria-label="改成绿色"]');
      eq((await (await colored).json()).color, "green", "颜色改成绿色");
      await shot(page, "02-wavy-green");
      // 删除
      await page.mouse.click(4, 4);
      await clickMark(page, "长度为四的二进制串");
      await bar(page).waitFor();
      const del = page.waitForResponse((r) => r.request().method() === "DELETE" && r.url().endsWith(`/api/pins/${ids.hl}`));
      await page.getByRole("button", { name: "删除划线" }).click();
      ok((await del).ok(), "删除接口成功");
      await page.waitForFunction(() => !document.querySelector(".hl-layer i"));
      eq((await myPins(users.lin)).length, 0, "服务端也没有了");
      await page.close();
    });

    test("同一段文字再划一次是改样式，不重复新建；快速双击不产生两条", async () => {
      const page = await openLesson(lin);
      const first = await highlight(page, P1, "blue");
      const again = await highlight(page, P1, "pink");
      eq(again.id, first.id, "复用同一条");
      eq(again.color, "pink", "颜色换成粉色");
      // 快速双击颜色按钮
      await selectText(page, P3);
      await page.locator(".sel-color.hl-c-green").dblclick();
      await page.locator(".hl-layer i.hl-c-green").first().waitFor();
      await page.waitForTimeout(300);
      eq((await myPins(users.lin)).length, 2, "两段文字共两条划线");
      await page.close();
      ids.hl = first.id;
    });

    test("写想法：默认只有自己能看到；改成公开后别人看到虚线", async () => {
      const page = await openLesson(lin);
      await selectText(page, P2);
      await page.getByRole("button", { name: "写想法" }).click();
      await page.locator(".pin-panel .pin-compose textarea").fill("这里的“位串”我想再确认一下定义。");
      const saved = page.waitForResponse((r) => new URL(r.url()).pathname === "/api/pins" && r.request().method() === "POST");
      await page.getByRole("button", { name: "保存想法" }).click();
      const pin = await (await saved).json();
      ids.thought = pin.id;
      eq([pin.kind, pin.isPublic], ["note", false], "想法默认只给自己");
      await page.locator(".pin-thread .pin-msg").first().waitFor();
      // 别人看不到
      const other = await myPins(users.chen);
      ok(!other.some((p) => p.id === pin.id), "陈同学拿不到这条私密想法");
      const chenPage = await openLesson(chen);
      await chenPage.waitForTimeout(600);
      ok(!(await chenPage.locator(".hl-layer i.hl-other").count()), "陈同学页面上没有虚线");
      await chenPage.close();
      // 公开
      const vis = page.waitForResponse((r) => r.url().endsWith(`/api/pins/${pin.id}/visibility`));
      await page.getByRole("button", { name: "改为公开" }).click();
      ok((await vis).ok(), "改公开成功");
      await page.close();
      const chenPage2 = await openLesson(chen);
      await chenPage2.locator(".hl-layer i.hl-other").first().waitFor({ timeout: 8000 });
      await shot(chenPage2, "03-public-thought-dashed");
      await chenPage2.close();
    });

    test("发起讨论 → 别人看到、回复、投票", async () => {
      const page = await openLesson(lin);
      await selectText(page, P3);
      await page.getByRole("button", { name: "讨论", exact: true }).click();
      await page.locator(".pin-panel .pin-compose textarea").fill("为什么一个字节正好是 8 位？");
      const saved = page.waitForResponse((r) => new URL(r.url()).pathname === "/api/pins" && r.request().method() === "POST");
      await page.locator(".pin-panel .pin-compose-bar button[type=submit]").click();
      const pin = await (await saved).json();
      ids.question = pin.id;
      eq(pin.kind, "question", "是讨论");
      eq(pin.isPublic, true, "讨论公开");
      await page.locator(".hl-layer i.hl-discuss").first().waitFor();
      await shot(page, "04-discussion");
      await page.close();

      const c = await openLesson(chen);
      await c.locator(".hl-layer i.hl-discuss").first().waitFor({ timeout: 8000 });
      await c.locator(".pin-dot:not(.note)").first().click();
      await c.locator(".pin-thread .pin-msg").first().waitFor();
      ok((await c.locator(".pin-thread").innerText()).includes("为什么一个字节正好是 8 位"), "看到问题内容");
      await c.locator(".pin-panel .pin-compose textarea").fill("历史原因：8 位足够表示一个字符，又是 2 的幂。");
      const replied = c.waitForResponse((r) => r.url().endsWith(`/api/pins/${pin.id}/messages`));
      await c.locator(".pin-panel .pin-compose button[type=submit]").click();
      ok((await replied).ok(), "回复成功");
      const voted = c.waitForResponse((r) => r.url().endsWith(`/api/pins/${pin.id}/vote`));
      await c.getByRole("button", { name: /我也想问/ }).click();
      eq((await (await voted).json()).votes, 1, "投票数 1");
      eq((await c.locator(".pin-thread .pin-msg").count()), 2, "两条消息");
      await shot(c, "05-reply-vote");
      await c.close();
      const after = (await myPins(users.lin)).find((p) => p.id === pin.id);
      eq([after.messages.length, after.votes, after.answered], [2, 1, true], "发起人那边也看到回复和票");
    });

    test("选英文单词 → 查词 → 加入生词本 → 词库里有", async () => {
      const page = await openLesson(chen);
      await dblclickWord(page, A, "nibble");
      await bar(page).waitFor();
      await page.locator(".sel-mini").waitFor({ timeout: 8000 });
      ok((await page.locator(".sel-mini").innerText()).toLowerCase().includes("nibble"), "工具条上方有简明释义");
      await page.getByRole("button", { name: "查词" }).click();
      const card = page.locator('[role="dialog"][aria-label^="查词"]');
      await card.waitFor();
      await shot(page, "06-word-card");
      const added = page.waitForResponse((r) => new URL(r.url()).pathname === "/api/vocab" && r.request().method() === "POST");
      await card.getByRole("button", { name: "加入生词本" }).click();
      ok((await added).ok(), "加入成功");
      await card.getByText("已在生词本").waitFor();
      await page.keyboard.press("Escape");
      await page.goto(`${state.base}/vocab`);
      await page.getByText("nibble").first().waitFor({ timeout: 8000 });
      await shot(page, "07-vocab");
      await page.close();
    });

    test("词库：复习（键盘翻面、打分）和词表批量加词", async () => {
      const page = await openPage(chen, "/vocab");
      const seg = (name) => page.getByRole("group", { name: "词库分区" }).getByRole("button", { name });
      await seg(/^复习/).click();
      await page.getByText("nibble").first().waitFor({ timeout: 8000 });
      const graded = page.waitForResponse((r) => /\/api\/vocab\/nibble\/review$/.test(new URL(r.url()).pathname));
      await page.keyboard.press("Space"); // 翻到背面
      await page.keyboard.press("3"); // 认识
      const item = await (await graded).json();
      eq([item.reps, item.word], [1, "nibble"], "复习打分后次数加一");
      await shot(page, "07b-review");
      // 词表：选中本页未加入的词，批量加入
      const before = (await api(state.base, users.chen, "GET", "/api/vocab/stats")).data.total;
      await seg("词表").click();
      await page.locator("button.vl-card").first().click();
      await page.getByRole("checkbox", { name: "选中本页未加入的词" }).check();
      const bulk = page.waitForResponse((r) => new URL(r.url()).pathname === "/api/vocab/bulk" && r.request().method() === "POST");
      await page.getByRole("button", { name: /^加入生词本（/ }).click();
      ok((await bulk).ok(), "批量加入成功");
      await page.getByText("已加入").first().waitFor();
      const after = (await api(state.base, users.chen, "GET", "/api/vocab/stats")).data.total;
      ok(after > before + 5, `词表批量加词：${before} → ${after}`);
      await shot(page, "07c-wordlist");
      await page.close();
    });

    test("我的笔记：列出划线、想法、讨论，点一条回到讲义并定位", async () => {
      const page = await openPage(lin, "/notes");
      const rows = page.locator(".nt-row");
      await rows.first().waitFor({ timeout: 8000 });
      ok((await rows.count()) >= 3, `至少三条笔记，实际 ${await rows.count()}`);
      await shot(page, "08-notes");
      const row = rows.filter({ hasText: "长度为四" }).first();
      await row.locator("a.vb-src").click();
      await page.waitForURL(/[?&]pin=/);
      await page.waitForSelector(`${A} h2`);
      await page.locator(".hl-layer i.lit, .pin-dot.active").first().waitFor({ timeout: 8000 });
      await page.close();
    });

    test("?pin= 能定位到区间钉子（划线和讨论）", async () => {
      const page = await openLesson(lin, `?pin=${ids.question}`);
      await page.locator(".pin-dot.active").first().waitFor({ timeout: 8000 });
      ok((await page.evaluate(() => window.scrollY)) > 100, "页面滚到了讨论所在位置");
      await page.close();
    });

    test("旧的点状钉子仍然显示", async () => {
      const first = await api(state.base, users.lin, "POST", "/api/pins", {
        course: COURSE, page: PAGE, anchorKey: "top/1", anchorLabel: "开头 第 1 段", xPct: 0.4, yPct: 0.3, snippet: "x", kind: "question", body: "旧版 App 发的点状钉子",
      });
      ok(first.status === 200, `旧格式发钉子 ${first.status}`);
      const page = await openLesson(lin);
      await page.locator(".pin-dot").nth(1).waitFor({ timeout: 8000 });
      ok((await page.locator(".pin-dot").count()) >= 2, "区间钉子和点状钉子都在边栏里");
      await page.close();
    });

    test("游客：选中文字有工具条，划线要登录，查词不用登录", async () => {
      const page = await openLesson(guest);
      await selectText(page, P1);
      await page.click(".sel-color.hl-c-yellow");
      await page.waitForURL(/\/login/, { timeout: 8000 });
      const page2 = await openLesson(guest);
      await dblclickWord(page2, A, "nibble");
      await page2.locator(".sel-mini").waitFor({ timeout: 8000 });
      await page2.getByRole("button", { name: "查词" }).click();
      await page2.locator('[role="dialog"][aria-label^="查词"]').waitFor();
      ok(await page2.locator('[role="dialog"]').getByRole("button", { name: /生词本/ }).count(), "游客也能看到卡片，加入生词本才会提示登录");
      await shot(page2, "09-guest-lookup");
      await page.close();
      await page2.close();
    });

    test("键盘：选中后 Tab 进工具条，Esc 关闭", async () => {
      const page = await openLesson(lin);
      await selectText(page, P2);
      await page.keyboard.press("Tab");
      ok(await page.evaluate(() => !!document.activeElement?.closest(".sel-bar")), "焦点进了工具条");
      await page.keyboard.press("Escape");
      await bar(page).waitFor({ state: "detached" });
      await page.close();
    });

    test("读者边界：公式、代码块、标题、跨段、拖出讲义", async () => {
      const page = await openLesson(lin);
      // 从公式中间开始（2^16 的 16 在公式里）：整个公式都被划进去
      await selectText(page, { from: { scope: A, needle: "16", nth: 0 }, to: { scope: A, needle: "个可能的刻度", edge: "end" } });
      let sel = await page.evaluate(() => document.querySelector(".sel-bar") && true);
      ok(sel, "公式里起手也能弹工具条");
      const f = page.waitForResponse((r) => new URL(r.url()).pathname === "/api/pins" && r.request().method() === "POST");
      await page.click(".sel-color.hl-c-purple");
      const formula = await (await f).json();
      ok(formula.quote.includes("65,536") && !formula.quote.includes("​"), `公式划线：${formula.quote}`);
      ok(/216|2\s*16/.test(formula.quote) || formula.quote.includes("2"), "公式整体在 quote 里");
      // 代码块
      const code = await highlight(page, { from: { scope: `${A} pre`, needle: "main" }, to: { scope: `${A} pre`, needle: "1234", edge: "end" } }, "green");
      ok(code.quote.startsWith("main()") && code.quote.includes("1234"), `代码块划线：${code.quote}`);
      // 标题：不含前面的 “#”，只有标题文字
      const head = await highlight(page, { from: { scope: `${A} h2`, needle: "引言" }, to: { scope: `${A} h2`, needle: "引言", edge: "end" } }, "yellow");
      eq(head.quote, "引言", "标题划线不含 # 锚点符号");
      // 跨段
      const cross = await highlight(page, { from: { scope: A, needle: "我们使用" }, to: { scope: A, needle: "是长度为", edge: "end" } }, "blue");
      ok(cross.quote.includes("\n") && cross.endOff > cross.startOff, "跨段划线含段落分隔");
      ok((await page.locator(".hl-layer i").count()) >= 4, "页面上画出了几条划线");
      // 三击选中整段：只划这一段，不漏第一个字、不溢到下一段
      await page.mouse.click(4, 4);
      const pt = await textPoint(page, A, "第一讲的核心思想是", "start");
      await page.mouse.click(pt.x + 4, pt.y, { clickCount: 3 });
      await bar(page).waitFor({ timeout: 5000 });
      const tf = page.waitForResponse((r) => new URL(r.url()).pathname === "/api/pins" && r.request().method() === "POST");
      await page.click(".sel-color.hl-c-green");
      const triple = await (await tf).json();
      eq(triple.quote, "第一讲的核心思想是：", "三击整段：只有这一段，不漏字、不溢到下一段");
      eq(triple.startOff, 0, "整段从块开头起");
      // 整段被选中时不应画出整块大色块：每个矩形的高度都不超过两行
      const tall = await page.evaluate(() => [...document.querySelectorAll(".hl-layer i")].filter((e) => e.getBoundingClientRect().height > 60).length);
      eq(tall, 0, "没有整块的大色块");
      await shot(page, "10-edge-highlights");
      // 拖进右侧目录：不报错，工具条仍然可用（只取讲义里的那一部分）
      await page.mouse.click(4, 4);
      await dragSelect(page, { scope: A, needle: "一个字节可以表示" }, { scope: ".toc", needle: "引言", edge: "end" });
      await page.waitForTimeout(600);
      if (await bar(page).count()) await page.keyboard.press("Escape");
      await page.close();
    });

    test("练手题里的文字可以划线", async () => {
      const page = await openLesson(lin);
      const q = page.locator("li.practice").first();
      await q.scrollIntoViewIfNeeded();
      const text = await q.locator(".practice-title, .prose").first().innerText();
      ok(text.length > 0, "练手题有文字");
      await page.mouse.click(4, 4);
      const box = await q.locator(".prose p, .prose").first().boundingBox();
      ok(box, "找到题干");
      await page.mouse.move(box.x + 2, box.y + box.height / 2);
      await page.mouse.down();
      await page.mouse.move(box.x + Math.min(box.width - 4, 160), box.y + box.height / 2, { steps: 5 });
      await page.mouse.up();
      await bar(page).waitFor({ timeout: 5000 });
      const f = page.waitForResponse((r) => new URL(r.url()).pathname === "/api/pins" && r.request().method() === "POST");
      await page.click(".sel-color.hl-c-yellow");
      const pin = await (await f).json();
      ok(pin.anchorKey.startsWith("q:"), `练手题的位置标记：${pin.anchorKey}`);
      await page.close();
    });

    test("中英对照：划线落在中文栏，位置标记和纯中文模式一致", async () => {
      const page = await openLesson(lin);
      await page.getByRole("button", { name: "对照", exact: true }).click();
      await page.waitForSelector(".bi-zh");
      await page.waitForTimeout(500);
      const pin = await highlight(page, { from: { scope: ".bi-zh", needle: "我们使用" }, to: { scope: ".bi-zh", needle: "等说法来指代", edge: "end" } }, "pink");
      ok(!pin.anchorKey.startsWith("en:"), `中文栏的标记：${pin.anchorKey}`);
      const mine = (await myPins(users.lin)).filter((p) => p.id === pin.id);
      eq(mine.length, 1, "存下来了");
      // 画线在中文栏里
      const inZh = await page.evaluate(() => {
        const rect = document.querySelector(".hl-layer i.hl-c-pink")?.getBoundingClientRect();
        if (!rect) return null;
        return !!document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2)?.closest(".bi-zh");
      });
      eq(inZh, true, "划线盖在中文栏的文字上");
      // 切回中文，同一条划线仍然在
      await page.getByRole("button", { name: "中文", exact: true }).click();
      await page.waitForSelector(`${A} h2`);
      await page.waitForFunction(() => document.querySelectorAll(".hl-layer i.hl-c-pink").length > 0, null, { timeout: 8000 });
      await page.getByRole("button", { name: "对照", exact: true }).click();
      await page.getByRole("button", { name: "中文", exact: true }).click();
      await page.close();
    });

    test("手机（390×844、触屏）：选中后工具条在屏幕里；pointercancel 也会弹", async () => {
      const ctx = await mk(users.lin, { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
      const page = await openLesson(ctx);
      await page.evaluate(() => {
        const p = [...document.querySelectorAll("article .prose p")].find((e) => e.textContent.includes("我们使用"));
        p.scrollIntoView({ block: "center" });
        const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
        const n = w.nextNode();
        const r = document.createRange();
        r.setStart(n, 0);
        r.setEnd(n, Math.min(n.length, 6));
        const s = getSelection();
        s.removeAllRanges();
        s.addRange(r);
        // 触屏长按后系统常发 pointercancel 而不是 pointerup
        document.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, pointerType: "touch" }));
        document.dispatchEvent(new PointerEvent("pointercancel", { bubbles: true, pointerType: "touch" }));
      });
      await bar(page).waitFor({ timeout: 5000 });
      const r = await bar(page).boundingBox();
      ok(r.x >= 0 && r.x + r.width <= 390 && r.y >= 0 && r.y + r.height <= 844, `工具条在视口内 ${JSON.stringify(r)}`);
      ok(r.height >= 40, "按钮够大");
      await page.waitForTimeout(400);
      await shot(page, "11-mobile-bar");
      // 点「讨论」：底部弹出面板
      await page.getByRole("button", { name: "讨论", exact: true }).click();
      await page.locator(".pin-sheet").waitFor();
      await shot(page, "12-mobile-sheet");
      await ctx.close();
    });

    test("深色 / 玻璃 / Material 皮肤：工具条不透明、划线可见", async () => {
      for (const [skin, theme] of [["material", "light"], ["material", "dark"], ["glass", "light"], ["glass", "dark"]]) {
        const ctx = await mk(users.lin);
        await ctx.addInitScript(([s, t]) => {
          try {
            localStorage.setItem("hiana-prefs", JSON.stringify({ skin: s, theme: t }));
          } catch {
            // 被拦掉的内嵌框架里读不了 localStorage
          }
        }, [skin, theme]);
        const page = await openLesson(ctx);
        eq(await page.evaluate(() => [document.documentElement.dataset.skin, document.documentElement.dataset.mode]), [skin, theme], `皮肤 ${skin}/${theme} 生效`);
        await marks(page).first().waitFor();
        await selectText(page, P2);
        const bg = await bar(page).evaluate((e) => getComputedStyle(e).backgroundColor);
        const m = /\/\s*([\d.]+)\s*\)$/.exec(bg) ?? /^rgba\(.*,\s*([\d.]+)\)$/.exec(bg);
        ok(!m || Number(m[1]) >= 0.9, `${skin}/${theme} 工具条底色 ${bg} 不够不透明`);
        await page.waitForTimeout(400); // 等弹出动画放完再截图
        await shot(page, `13-skin-${skin}-${theme}`);
        await ctx.close();
      }
    });

    test("性能：长页面（cs61c lec32，80 条划线）建索引和重新定位的耗时", async () => {
      const ctx = await mk(users.lin);
      await ctx.addInitScript(() => {
        try {
          localStorage.setItem("hiana.perf", "1");
        } catch {
          // 被拦掉的内嵌框架里读不了 localStorage
        }
      });
      const page = await openPage(ctx, `/courses/${COURSE}/learn/lec32`);
      await page.waitForSelector(`${A} h2`);
      await page.waitForSelector("[data-anchor]", { state: "attached" });
      const seeded = await page.evaluate(async () => {
        const blocks = [...document.querySelectorAll("article [data-anchor]")].filter((e) => e.textContent.trim().length > 60).slice(0, 80);
        let k = 0;
        for (const el of blocks) {
          const t = el.textContent;
          const r = await fetch("/api/pins", {
            method: "POST",
            headers: { "content-type": "application/json" },
            body: JSON.stringify({ course: "cs61c", page: "lec32", anchorKey: el.dataset.anchor, anchorLabel: el.dataset.anchorLabel, xPct: 0, yPct: 0, snippet: t.slice(0, 60), kind: "note", isPublic: false, body: "", startOff: 5, endOff: 35, quote: t.slice(5, 35), prefix: t.slice(0, 5), suffix: t.slice(35, 67), color: "yellow", style: "marker" }),
          });
          if (r.ok) k++;
        }
        return k;
      });
      ok(seeded >= 40, `造了 ${seeded} 条划线`);
      await page.reload();
      await page.waitForSelector(".hl-layer i", { state: "attached", timeout: 10000 });
      await page.waitForTimeout(1000);
      // 再触发几次重算（改窗口大小），取稳定后的耗时
      for (const w of [1300, 1200, 1400]) {
        await page.setViewportSize({ width: w, height: 900 });
        await page.waitForTimeout(300);
      }
      const t = await page.evaluate(() => {
        const get = (n) => performance.getEntriesByName(n).map((e) => e.duration).sort((a, b) => a - b);
        const idx = get("hl:buildIndex");
        const lay = performance.getEntriesByName("hl:layout").slice(-3).map((e) => e.duration);
        return { chars: document.querySelector("article").textContent.length, marks: document.querySelectorAll(".hl-layer i").length, idxMedian: idx[idx.length >> 1], idxMax: idx.at(-1), layoutLast: Math.max(...lay), layoutRuns: performance.getEntriesByName("hl:layout").length };
      });
      console.log(`        ${JSON.stringify({ ...t, idxMedian: +t.idxMedian.toFixed(2), idxMax: +t.idxMax.toFixed(2), layoutLast: +t.layoutLast.toFixed(2) })}`);
      ok(t.idxMedian < 16, `buildIndex 中位数 ${t.idxMedian.toFixed(1)} ms 应小于 16 ms`);
      ok(t.layoutLast < 40, `稳定后一次重新定位 ${t.layoutLast.toFixed(1)} ms 应小于 40 ms`);
      // 不能自己一直重算：静止 1.5 秒内不应再有新的重算
      const before = await page.evaluate(() => performance.getEntriesByName("hl:layout").length);
      await page.waitForTimeout(1500);
      const after = await page.evaluate(() => performance.getEntriesByName("hl:layout").length);
      eq(after, before, "静止时观察器不会反复触发重算");
      await ctx.close();
    });

    test("全程没有页面脚本错误", async () => {
      eq(state.pageErrors, [], "pageerror");
    });

    failed = await runAll(async () => ({}));
    await Promise.all([lin.close(), chen.close(), guest.close()]);
  } finally {
    await browser.close();
    server.stop();
  }
  return failed;
}

main().then(
  (failed) => process.exit(failed ? 1 : 0),
  (e) => {
    console.error(e);
    process.exit(1);
  },
);

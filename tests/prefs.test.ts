import { describe, expect, test } from "bun:test";
import { monoCjkCss, parsePrefs } from "../src/client/prefs";
import { fontCss } from "../src/client/theme";

/** 外观偏好的读取与迁移（故事 7.1） */
describe("外观偏好", () => {
  test("没选过：Material 皮肤、海纳橙、标准对比度、做题时总用深色", () => {
    expect(parsePrefs({})).toMatchObject({ skin: "material", palette: "hiana", contrast: 0, ideDark: true, theme: "system" });
    expect(parsePrefs({}).migratedFrom).toBeUndefined();
  });
  test("选过液态玻璃的保留", () => {
    expect(parsePrefs({ skin: "glass" }).skin).toBe("glass");
  });
  test("去掉的配色按迁移表换掉，并记下原来的", () => {
    expect(parsePrefs({ palette: "dracula" } as never)).toMatchObject({ palette: "catppuccin", migratedFrom: "dracula" });
    expect(parsePrefs({ palette: "one" } as never)).toMatchObject({ palette: "deep-sea", migratedFrom: "one" });
    expect(parsePrefs({ palette: "kanagawa" } as never).palette).toBe("nord");
    expect(parsePrefs({ palette: "vesper" } as never).palette).toBe("hiana");
    expect(parsePrefs({ palette: "nord" }).migratedFrom).toBeUndefined();
    expect(parsePrefs({ palette: "不存在" } as never)).toMatchObject({ palette: "hiana" });
  });
  test("以前做题界面选了浅色的，迁移成不总用深色；存过新设置的以新设置为准", () => {
    expect(parsePrefs({}, false).ideDark).toBe(false);
    expect(parsePrefs({ ideDark: true }, false).ideDark).toBe(true);
  });
  test("对比度只认 0 / 1 / 2", () => {
    expect(parsePrefs({ contrast: 2 }).contrast).toBe(2);
    expect(parsePrefs({ contrast: 5 } as never).contrast).toBe(0);
  });
});

describe("字体", () => {
  test("代码里的中文和连字", () => {
    expect(parsePrefs({})).toMatchObject({ monoCjk: "sarasa", ligatures: false });
    expect(parsePrefs({ monoCjk: "maple", ligatures: true })).toMatchObject({ monoCjk: "maple", ligatures: true });
    expect(parsePrefs({ monoCjk: "别的" } as never).monoCjk).toBe("sarasa");
    expect(monoCjkCss("wenkai")).toContain('@import url("/api/lib/npm/@chinese-fonts/lxgwwenkai@');
    expect(monoCjkCss("sarasa")).toBe(':root{--font-mono-cjk:"Sarasa Mono SC"}');
  });
  test("字体库里的字体只引入本站转发的 CSS", () => {
    const css = fontCss("reading", { family: "Noto Serif SC", source: "library", css: ["/api/lib/npm/@fontsource/noto-serif-sc@5.3.1/400.css", "https://evil.example/x.css", "/api/lib/x\");}body{color:red}.css"] });
    expect(css).toBe('@import url("/api/lib/npm/@fontsource/noto-serif-sc@5.3.1/400.css");:root{--font-reading-user:"Noto Serif SC"}');
  });
});

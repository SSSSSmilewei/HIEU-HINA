/** 中文版缺失或过时的几处（按中文原文定位）：[上游文件, 原文, 换成] */
export const PATCHES = [
  // 教程的开发者工具一节：中文版仍是旧版 CodeSandbox 的界面和配图，按英文版改
  [
    "tutorial-tic-tac-toe",
    /* 原文起止之间整段替换 */
    { from: "React 开发者工具可以检查 React 组件的 props 和 state。", to: "## 完成这个游戏" },
    `React 开发者工具可以检查 React 组件的 props 和 state。它以浏览器扩展的形式提供，支持 [Chrome](https://chrome.google.com/webstore/detail/react-developer-tools/fmkadmapgofadopljbjfkapdkoienihi?hl=en)、[Firefox](https://addons.mozilla.org/zh-CN/firefox/addon/react-devtools/) 和 [Edge](https://microsoftedge.microsoft.com/addons/detail/react-developer-tools/gpphkfbcpidddadnkolkpfckpihlkkil)。

安装之后，打开使用了 React 的网站，浏览器开发者工具里会多出一个 *Components* 选项卡。如果你是在 CodeSandbox 里跟着做，需要先在新标签页中打开沙盒的预览：

![在新标签页中打开](../images/tutorial/sandbox-new-tab.png)

然后在预览页面上打开浏览器的开发者工具，找到 *Components* 选项卡：

![Components 选项卡](../images/tutorial/components-tab.png)

要检查屏幕上的某个组件，请使用 Components 选项卡左上角的按钮：

![用开发者工具检查组件](../images/tutorial/devtools-inspect.gif)

`,
  ],
  ["updating-arrays-in-state", "`artists.filter(s => s.id !== artist.id)` 表示", "`artists.filter(a => a.id !== artist.id)` 表示"],
  ["updating-arrays-in-state", "ID 与 `artists.id` 不同", "ID 与 `artist.id` 不同"],
  ["updating-arrays-in-state", "仅有两个圆形会向下移动 100 像素", "仅有两个圆形会向下移动 50 像素"],
  ["scaling-up-with-reducer-and-context", "顶层 `Task` 组件中", "顶层 `TaskApp` 组件中"],
  ["removing-effect-dependencies", "通过网络同步 `city` state", "通过网络同步 `cities` state"],
  // 英文版这两段是正文，中文版误加了引用符号（对照模式会错位）
  ["responding-to-events", "> 按照惯例，通常将", "按照惯例，通常将"],
  ["responding-to-events", "> 按照惯例，事件处理函数 props", "按照惯例，事件处理函数 props"],
];

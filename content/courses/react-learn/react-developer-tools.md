# React 开发者工具

> 来源：React 官方文档中文版《[学习 React](https://zh-hans.react.dev/learn/react-developer-tools)》，© Meta Platforms, Inc. 及贡献者，中文版由社区志愿者人工翻译，许可协议 CC BY 4.0（署名 4.0 国际）。海纳协会做了排版转换：交互沙盒改为代码清单，图片转存站内，个别缺译处作了补充。

> 使用 React 开发者工具检查 React [components](/courses/react-learn/learn/your-first-component)，编辑 [props](/courses/react-learn/learn/passing-props-to-a-component) 和 [state](/courses/react-learn/learn/state-a-components-memory)，并识别性能问题。

> **你将会学习到**
>
> * 如何安装 React 开发者工具

## 浏览器扩展

调试 React 构建的网站最简单的办法就是安装 React 开发者工具浏览器扩展。它可用于几种流行的浏览器：

* [安装 **Chrome** 扩展](https://chrome.google.com/webstore/detail/react-developer-tools/fmkadmapgofadopljbjfkapdkoienihi?hl=en)
* [安装 **Firefox** 扩展](https://addons.mozilla.org/zh-CN/firefox/addon/react-devtools/)
* [安装 **Edge** 扩展](https://microsoftedge.microsoft.com/addons/detail/react-developer-tools/gpphkfbcpidddadnkolkpfckpihlkkil)

现在，如果你访问一个用 **React 构建** 的网站，你将看到 **Components** 和 **Profiler** 面板。

![React Developer Tools extension](https://zh-hans.react.dev/learn/react-learn/img/react-devtools-extension.webp)

### Safari 和其他浏览器
为其他浏览器（比如，Safari），安装 [`react-devtools`](https://www.npmjs.com/package/react-devtools) npm 包：
```bash
# Yarn
yarn global add react-devtools

# Npm
npm install -g react-devtools
```

接下来从终端打开开发者工具：
```bash
react-devtools
```

然后通过将以下 `<script>` 标签添加到你网站的 `<head>` 开头来连接你的网站：
```html
<html>
  <head>
    <script src="http://localhost:8097"></script>
```

现在在浏览器里刷新你的网站，你可以在开发者工具里查看它。

![独立的 React Developer Tools](https://zh-hans.react.dev/learn/react-learn/img/react-devtools-standalone.webp)

## 移动端（React Native）

你可以使用 [React Native DevTools](https://reactnative.dev/docs/react-native-devtools) 来检查 [React Native](https://reactnative.dev/) 应用程序，它的内置调试器与 React Developer Tools 进行了深度集成。所有功能与浏览器扩展的工作方式相同，包括本机元素突出显示和选择。

[了解有关调试 React Native 的更多信息](https://reactnative.dev/docs/debugging)。

> 对于 React Native 0.76 之前的版本，请按照上面的 Safari and other browsers 指南独立构建 React DevTools。

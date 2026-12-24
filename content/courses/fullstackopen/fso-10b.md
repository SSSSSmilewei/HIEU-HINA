> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

开发环境已经搭好，现在可以进入 React Native 基础知识、开始开发应用了。在本节中，我们将学习如何用 React Native 的核心组件构建用户界面，如何给这些核心组件添加样式属性，如何在视图之间切换，以及如何高效地管理表单状态。

### 核心组件

在前面的部分中我们学过，可以用 React 把组件定义为函数，它接收 props 作为参数，返回一棵 React 元素树。这棵树通常用 JSX 语法表示。在浏览器环境中，我们用 [ReactDOM](https://react.dev/reference/react-dom) 库把这些组件变成浏览器可以渲染的 DOM 树。下面是一个非常简单的组件的具体例子：

```javascript
const HelloWorld = props => {
  return <div>Hello world!</div>;
};
```

<em>HelloWorld</em> 组件返回一个用 JSX 语法创建的 <i>div</i> 元素。我们大概还记得，这种 JSX 语法会编译成 <em>React.createElement</em> 方法调用，比如这样：

```javascript
React.createElement('div', null, 'Hello world!');
```

这行代码创建了一个没有任何 props 的 <i>div</i> 元素，它只有一个子元素，即字符串 <i>"Hello world"</i>。用 <em>ReactDOM.render</em> 方法把这个组件渲染到根 DOM 元素中时，<i>div</i> 元素会渲染成对应的 DOM 元素。

可以看到，React 并不绑定于某个特定环境（例如浏览器环境）。而是有 ReactDOM 这样的库，能在特定环境中渲染<i>一组预定义的组件</i>，比如 DOM 元素。在 React Native 中，这些预定义组件叫作<i>核心组件</i>（core components）。

[核心组件](https://reactnative.dev/docs/intro-react-native-components)是 React Native 提供的一组组件，它们在幕后使用平台的原生组件。我们用 React Native 实现前面的例子：

```javascript
import { Text } from 'react-native'; // highlight-line

const HelloWorld = props => {
  return <Text>Hello world!</Text>; // highlight-line
};
```

我们从 React Native 导入 [Text](https://reactnative.dev/docs/text) 组件，用 *Text* 元素替换 *div* 元素。许多熟悉的 DOM 元素在 React Native 中都有「对应物」。下面是从 React Native 的[核心组件文档](https://reactnative.dev/docs/components-and-apis)中挑出的几个例子：

- [Text](https://reactnative.dev/docs/text) 组件是<i>唯一</i>可以有文本子节点的 React Native 组件。它类似于 _&lt;strong&gt;_、_&lt;h1&gt;_ 等元素。
- [View](https://reactnative.dev/docs/view) 组件是构建用户界面的基本积木，类似于 _&lt;div&gt;_ 元素。
- [TextInput](https://reactnative.dev/docs/textinput) 组件是文本框组件，类似于 _&lt;input&gt;_ 元素。
- [Pressable](https://reactnative.dev/docs/pressable) 组件用于捕获各种按压事件。它类似于 _&lt;button&gt;_ 等元素。

核心组件和 DOM 元素之间有几个值得注意的区别。第一个区别是：<em>Text</em> 组件是<i>唯一</i>可以有文本子节点的 React Native 组件。也就是说，比如前面例子中的 <em>Text</em> 组件不能换成 <em>View</em> 组件。

第二个值得注意的区别和事件处理函数有关。操作 DOM 元素时，我们习惯给 _&lt;div&gt;_、_&lt;button&gt;_ 等几乎任何元素添加 <em>onClick</em> 这样的事件处理函数。在 React Native 中，必须仔细阅读 [API 文档](https://reactnative.dev/docs/components-and-apis)，了解某个组件接受哪些事件处理函数（以及其他 props）。例如，[Pressable](https://reactnative.dev/docs/pressable) 组件提供了监听各种按压事件的 props。比如可以用该组件的 [onPress](https://reactnative.dev/docs/pressable) prop 监听按压事件：

```javascript
import { Text, Pressable, Alert } from 'react-native';

const PressableText = props => {
  return (
    <Pressable
      onPress={() => Alert.alert('You pressed the text!')}
    >
      <Text>You can press me</Text>
    </Pressable>
  );
};
```

现在对核心组件有了基本了解，开始给项目搭点结构。在项目根目录下创建 <i>src</i> 目录，在 <i>src</i> 目录里创建 <i>components</i> 目录。在 <i>components</i> 目录里创建文件 <i>Main.jsx</i>，内容如下：

```javascript
import Constants from 'expo-constants';
import { Text, StyleSheet, View } from 'react-native';

const styles = StyleSheet.create({
  container: {
    marginTop: Constants.statusBarHeight,
    flexGrow: 1,
    flexShrink: 1,
  },
});

const Main = () => {
  return (
    <View style={styles.container}>
      <Text>Rate Repository Application</Text>
    </View>
  );
};

export default Main;
```

接下来，在项目根目录的 <i>App.js</i> 文件中的 <em>App</em> 组件里使用 <em>Main</em> 组件。把该文件现有内容替换为：

```javascript
import Main from './src/components/Main';

const App = () => {
  return <Main />;
};

export default App;
```

### 手动重新加载应用

我们已经看到，修改代码时 Expo 会自动重新加载应用。但有时自动重新加载不起作用，需要手动重新加载。这可以通过应用内的开发者菜单来完成。

摇晃设备，或者在 iOS 模拟器的 Hardware 菜单中选择「Shake Gesture」，就能打开开发者菜单。应用在 iOS 模拟器中运行时也可以用 <em>⌘D</em> 快捷键；在 Android 模拟器中运行时，Mac OS 上用 <em>⌘M</em>，Windows 和 Linux 上用 <em>Ctrl+M</em>。

打开开发者菜单后，按「Reload」即可重新加载应用。重新加载之后，自动重新加载应该就能正常工作，不必再手动操作。

<div class="tasks">

### 练习 10.3

#### 练习 10.3：已评价仓库列表

在这个练习中，我们要实现已评价仓库列表的第一个版本。列表应该包含仓库的全名、描述、语言、fork 数、star 数、评分均值和评价数。幸运的是，React Native 提供了一个显示数据列表的方便组件：[FlatList](https://reactnative.dev/docs/flatlist) 组件。

在 <i>components</i> 目录的 <i>RepositoryList.jsx</i> 和 <i>RepositoryItem.jsx</i> 文件中实现组件 <em>RepositoryList</em> 和 <em>RepositoryItem</em>。<em>RepositoryList</em> 组件渲染 <em>FlatList</em> 组件，<em>RepositoryItem</em> 渲染列表中的单个条目（提示：使用 <em>FlatList</em> 组件的 [renderItem](https://reactnative.dev/docs/flatlist#required-renderitem) prop）。以下面的代码作为 <i>RepositoryList.jsx</i> 文件的基础：

```javascript
import { FlatList, View, StyleSheet } from 'react-native';

const styles = StyleSheet.create({
  separator: {
    height: 10,
  },
});

const repositories = [
  {
    id: 'jaredpalmer.formik',
    fullName: 'jaredpalmer/formik',
    description: 'Build forms in React, without the tears',
    language: 'TypeScript',
    forksCount: 1589,
    stargazersCount: 21553,
    ratingAverage: 88,
    reviewCount: 4,
    ownerAvatarUrl: 'https://avatars2.githubusercontent.com/u/4060187?v=4',
  },
  {
    id: 'rails.rails',
    fullName: 'rails/rails',
    description: 'Ruby on Rails',
    language: 'Ruby',
    forksCount: 18349,
    stargazersCount: 45377,
    ratingAverage: 100,
    reviewCount: 2,
    ownerAvatarUrl: 'https://avatars1.githubusercontent.com/u/4223?v=4',
  },
  {
    id: 'django.django',
    fullName: 'django/django',
    description: 'The Web framework for perfectionists with deadlines.',
    language: 'Python',
    forksCount: 21015,
    stargazersCount: 48496,
    ratingAverage: 73,
    reviewCount: 5,
    ownerAvatarUrl: 'https://avatars2.githubusercontent.com/u/27804?v=4',
  },
  {
    id: 'reduxjs.redux',
    fullName: 'reduxjs/redux',
    description: 'Predictable state container for JavaScript apps',
    language: 'TypeScript',
    forksCount: 13902,
    stargazersCount: 52869,
    ratingAverage: 0,
    reviewCount: 0,
    ownerAvatarUrl: 'https://avatars3.githubusercontent.com/u/13142323?v=4',
  },
];

const ItemSeparator = () => <View style={styles.separator} />;

const RepositoryList = () => {
  return (
    <FlatList
      data={repositories}
      ItemSeparatorComponent={ItemSeparator}
      // other props
    />
  );
};

export default RepositoryList;
```

<i>不要</i>修改 <em>repositories</em> 变量的内容，完成这个练习所需的一切它都包含了。在我们之前添加到 <i>Main.jsx</i> 文件的 <em>Main</em> 组件中渲染 <em>RepositoryList</em> 组件。已评价仓库列表大致应该是这样的：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/5.jpg)

</div>

### 样式

现在对核心组件的工作方式有了基本了解，也能用它们搭建简单的用户界面了，是时候加点样式了。在[第 2 部分](https://fullstackopen.com/en/part2/adding_styles_to_react_app)我们学过，在浏览器环境中可以用 CSS 定义 React 组件的样式属性：要么用 <em>style</em> prop 内联定义，要么写在 CSS 文件里，配上合适的选择器。

给 React Native 核心组件添加样式属性和给 DOM 元素添加样式属性的方式有很多相似之处。在 React Native 中，大多数核心组件接受一个叫 <em>style</em> 的 prop。<em>style</em> prop 接受一个包含样式属性及其值的对象。这些样式属性大多和 CSS 里的相同，但属性名用<i>驼峰命名法</i>（camelCase）。也就是说，<em>padding-top</em>、<em>font-size</em> 这样的 CSS 属性要写成 <em>paddingTop</em> 和 <em>fontSize</em>。下面是一个使用 <em>style</em> prop 的简单例子：

```javascript
import { Text, View } from 'react-native';

const BigBlueText = () => {
  return (
    <View style={{ padding: 20 }}>
      <Text style={{ color: 'blue', fontSize: 24, fontWeight: '700' }}>
        Big blue text
      </Text>
    </View>
  );
};
```

除了属性名，你可能还注意到例子中另一个区别。在 CSS 中，数值型属性值通常带单位，例如 <i>px</i>、<i>%</i>、<i>em</i> 或 <i>rem</i>。在 React Native 中，所有与尺寸相关的属性值（如 <em>width</em>、<em>height</em>、<em>padding</em>、<em>margin</em>）以及字体大小都<i>不带单位</i>。这些无单位数值表示<i>与密度无关的像素</i>（density-independent pixels）。如果想知道某个核心组件有哪些可用的样式属性，请查看 [React Native Styling Cheat Sheet](https://github.com/vhpoet/react-native-styling-cheat-sheet)。

一般来说，直接在 <em>style</em> prop 里定义样式并不是个好主意，因为这会让组件臃肿、不清晰。应该用 [StyleSheet.create](https://reactnative.dev/docs/stylesheet#create) 方法在组件的渲染函数外面定义样式。<em>StyleSheet.create</em> 方法接受一个参数，即由若干命名样式对象组成的对象，并根据它创建一个 StyleSheet 样式引用。下面是用 <em>StyleSheet.create</em> 方法重构前面例子的写法：

```javascript
import { Text, View, StyleSheet } from 'react-native'; // highlight-line

// highlight-start
const styles = StyleSheet.create({
  container: {
    padding: 20,
  },
  text: {
    color: 'blue',
    fontSize: 24,
    fontWeight: '700',
  },
});
// highlight-end

const BigBlueText = () => {
  return (
    <View style={styles.container}> // highlight-line
      <Text style={styles.text}> // highlight-line
        Big blue text
      </Text>
    </View>
  );
};
```

我们创建了两个命名样式对象 <em>styles.container</em> 和 <em>styles.text</em>。在组件内部，可以像访问普通对象的任意键一样访问特定的样式对象。

除了对象，<em>style</em> prop 也接受对象数组。传数组时，对象从左到右合并，后面的样式属性优先。这个规则是递归的，所以数组里还可以包含样式数组，以此类推。如果数组中包含求值为假的值，例如 <em>null</em> 或 <em>undefined</em>，这些值会被忽略。这样就很容易根据某个 prop 的值等来定义<i>条件样式</i>。下面是条件样式的例子：

```javascript
import { Text, View, StyleSheet } from 'react-native';

const styles = StyleSheet.create({
  text: {
    color: 'grey',
    fontSize: 14,
  },
  blueText: {
    color: 'blue',
  },
  bigText: {
    fontSize: 24,
    fontWeight: '700',
  },
});

const FancyText = ({ isBlue, isBig, children }) => {
  const textStyles = [
    styles.text,
    isBlue && styles.blueText,
    isBig && styles.bigText,
  ];

  return <Text style={textStyles}>{children}</Text>;
};

const Main = () => {
  return (
    <>
      <FancyText>Simple text</FancyText>
      <FancyText isBlue>Blue text</FancyText>
      <FancyText isBig>Big text</FancyText>
      <FancyText isBig isBlue>
        Big blue text
      </FancyText>
    </>
  );
};
```

例子中我们使用了 <em>&&</em> 运算符，写成 <em>condition && exprIfTrue</em> 这样的表达式。如果 <em>condition</em> 求值为真，这个表达式得到 <em>exprIfTrue</em>，否则得到 <em>condition</em>，而此时它是一个求值为假的值。这是一种使用极其广泛又方便的简写。另一种选择是像下面这样使用[条件运算符](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Conditional_Operator)：

```js
condition ? exprIfTrue : exprIfFalse
```

### 用主题实现一致的用户界面

继续聊样式，不过视角放宽一点。大多数人都用过各种各样的应用，大概会同意：好用户界面的一个特点是<i>一致性</i>。也就是说，界面组件的外观（如字号、字体和颜色）遵循一致的规律。要做到这一点，就得设法把各种样式属性的值<i>参数化</i>。这种方法通常叫作<i>主题化</i>（theming）。

[Bootstrap](https://getbootstrap.com/docs/4.4/getting-started/theming/) 和 [Material UI](https://material-ui.com/customization/theming/) 等流行界面库的用户，对主题化可能已经很熟悉了。虽然各家主题化的实现不同，核心思想始终是：定义样式时使用 <em>colors.primary</em> 这样的变量，而不是 <em>#0366d6</em> 这样的[「魔法数字」](<https://en.wikipedia.org/wiki/Magic_number_(programming)>)。这能提高一致性和灵活性。

来看看主题化在我们的应用中实际怎么做。我们会用到很多不同样式的文字，比如不同的字号和颜色。由于 React Native 不支持全局样式，应该创建自己的 <em>Text</em> 组件，让文字内容保持一致。先在 <i>src</i> 目录下的 <i>theme.js</i> 文件中添加下面的主题配置对象：

```javascript
const theme = {
  colors: {
    textPrimary: '#24292e',
    textSecondary: '#586069',
    primary: '#0366d6',
  },
  fontSizes: {
    body: 14,
    subheading: 16,
  },
  fonts: {
    main: 'System',
  },
  fontWeights: {
    normal: '400',
    bold: '700',
  },
};

export default theme;
```

接下来，创建使用这个主题配置的 <em>Text</em> 组件。在已经放着其他组件的 <i>components</i> 目录中创建 <i>Text.jsx</i> 文件，写入以下内容：

```javascript
import { Text as NativeText, StyleSheet } from 'react-native';

import theme from '../theme';

const styles = StyleSheet.create({
  text: {
    color: theme.colors.textPrimary,
    fontSize: theme.fontSizes.body,
    fontFamily: theme.fonts.main,
    fontWeight: theme.fontWeights.normal,
  },
  colorTextSecondary: {
    color: theme.colors.textSecondary,
  },
  colorPrimary: {
    color: theme.colors.primary,
  },
  fontSizeSubheading: {
    fontSize: theme.fontSizes.subheading,
  },
  fontWeightBold: {
    fontWeight: theme.fontWeights.bold,
  },
});

const Text = ({ color, fontSize, fontWeight, style, ...props }) => {
  const textStyle = [
    styles.text,
    color === 'textSecondary' && styles.colorTextSecondary,
    color === 'primary' && styles.colorPrimary,
    fontSize === 'subheading' && styles.fontSizeSubheading,
    fontWeight === 'bold' && styles.fontWeightBold,
    style,
  ];

  return <NativeText style={textStyle} {...props} />;
};

export default Text;
```

文本组件实现好了。它有一致的颜色、字号和字重变体，可以在应用的任何地方使用。用不同的 props 就能得到不同的文字样式，比如这样：

```javascript
import Text from './Text';

const Main = () => {
  return (
    <>
      <Text>Simple text</Text>
      <Text style={{ paddingBottom: 10 }}>Text with custom style</Text>
      <Text fontWeight="bold" fontSize="subheading">
        Bold subheading
      </Text>
      <Text color="textSecondary">Text with secondary color</Text>
    </>
  );
};

export default Main;
```

如果愿意，尽管扩展或修改这个组件。创建一些使用 <em>Text</em> 组件的可复用文字组件（例如 <em>Subheading</em>）也可能是个好主意。另外，随着应用的推进，继续扩展和修改主题配置。

### 用 flexbox 布局

样式方面要讲的最后一个概念是用 [flexbox](https://developer.mozilla.org/en-US/docs/Learn/CSS/CSS_layout/Flexbox) 实现布局。比较熟悉 CSS 的人知道，flexbox 并不只和 React Native 有关，它在 Web 开发中也有很多用途。知道 flexbox 在 Web 开发中如何工作的人，大概不会从本节学到太多东西。尽管如此，我们还是来学习或复习一下 flexbox 的基础。

Flexbox 是一种布局实体，由两个独立部分组成：一个<i>弹性容器</i>（flex container）和其中的一组<i>弹性项目</i>（flex item）。弹性容器有一组控制其项目排布方式的属性。要让一个组件成为弹性容器，它的样式属性 <em>display</em> 必须设为 <em>flex</em>，而这正是 <em>display</em> 属性的默认值。下面是一个弹性容器的例子：

```javascript
import { View, StyleSheet } from 'react-native';

const styles = StyleSheet.create({
  flexContainer: {
    flexDirection: 'row',
  },
});

const FlexboxExample = () => {
  return <View style={styles.flexContainer}>{/* ... */}</View>;
};
```

弹性容器最重要的属性大概是下面这些：

- [flexDirection](https://css-tricks.com/almanac/properties/f/flex-direction/) 属性控制弹性项目在容器中的排列方向。可取的值有 <em>row</em>、<em>row-reverse</em>、<em>column</em>（默认值）和 <em>column-reverse</em>。<em>row</em> 方向让弹性项目从左到右排列，<em>column</em> 则从上到下排列。<em>\*-reverse</em> 方向只是把弹性项目的顺序反过来。

- [justifyContent](https://css-tricks.com/almanac/properties/j/justify-content/) 属性控制弹性项目沿主轴（由 <em>flexDirection</em> 属性决定）的对齐方式。可取的值有 <em>flex-start</em>（默认值）、<em>flex-end</em>、<em>center</em>、<em>space-between</em>、<em>space-around</em> 和 <em>space-evenly</em>。
- [alignItems](https://css-tricks.com/almanac/properties/a/align-items/) 属性和 <em>justifyContent</em> 作用相同，但针对的是另一根轴。可取的值有 <em>flex-start</em>、<em>flex-end</em>、<em>center</em>、<em>baseline</em> 和 <em>stretch</em>（默认值）。

接下来看弹性项目。前面说过，一个弹性容器可以包含一个或多个弹性项目。弹性项目有一些属性，控制它们相对于同一容器中其他弹性项目的行为。要让一个组件成为弹性项目，只需把它设为弹性容器的直接子元素：

```javascript
import { View, Text, StyleSheet } from 'react-native';

const styles = StyleSheet.create({
  flexContainer: {
    display: 'flex',
  },
  flexItemA: {
    flexGrow: 0,
    backgroundColor: 'green',
  },
  flexItemB: {
    flexGrow: 1,
    backgroundColor: 'blue',
  },
});

const FlexboxExample = () => {
  return (
    <View style={styles.flexContainer}>
      <View style={styles.flexItemA}>
        <Text>Flex item A</Text>
      </View>
      <View style={styles.flexItemB}>
        <Text>Flex item B</Text>
      </View>
    </View>
  );
};
```

弹性项目最常用的属性之一是 [flexGrow](https://css-tricks.com/almanac/properties/f/flex-grow/) 属性。它接受一个无单位的值，定义弹性项目在需要时伸展的能力。如果所有弹性项目的 <em>flexGrow</em> 都是 <em>1</em>，它们会平分全部可用空间。如果某个弹性项目的 <em>flexGrow</em> 是 <em>0</em>，它只占内容所需的空间，剩下的留给其他弹性项目。

这里可以看到如何用 Flexbox gap 简化布局：[Flexbox gap](https://reactnative.dev/blog/2023/01/12/version-071#simplifying-layouts-with-flexbox-gap)。

接下来，读一读文章 [A Complete Guide to Flexbox](https://css-tricks.com/snippets/css/a-guide-to-flexbox/)，它有关于 flexbox 的详尽图解示例。在 [Flexbox Playground](https://flexbox.tech/) 中摆弄 flexbox 属性，看看不同属性怎样影响布局，也是个好主意。记住，在 React Native 中，除了使用<i>驼峰命名法</i>之外，属性名和 CSS 中的一样。而 <em>flex-start</em>、<em>space-between</em> 这样的<i>属性值</i>则完全相同。

**注意：** React Native 和 CSS 在 flexbox 方面有一些区别。最重要的区别是：在 React Native 中，<em>flexDirection</em> 属性的默认值是 <em>column</em>。还值得注意的是，React Native 中的 <em>flex</em> 简写不接受多个值。关于 React Native 的 flexbox 实现，可以在[文档](https://reactnative.dev/docs/flexbox)中进一步了解。

<div class="tasks">

### 练习 10.4-10.5

#### 练习 10.4：应用栏

我们很快就需要在应用的不同视图之间导航。为此需要一个[应用栏](https://material.io/components/app-bars-top/)（app bar），显示用于切换视图的标签页。在 <i>components</i> 文件夹中创建文件 <i>AppBar.jsx</i>，内容如下：

```javascript
import { View, StyleSheet } from 'react-native';
import Constants from 'expo-constants';

const styles = StyleSheet.create({
  container: {
    paddingTop: Constants.statusBarHeight,
    // ...
  },
  // ...
});

const AppBar = () => {
  return <View style={styles.container}>{/* ... */}</View>;
};

export default AppBar;
```

现在 <em>AppBar</em> 组件能防止状态栏和内容重叠，所以可以删掉之前在 <i>Main.jsx</i> 文件中给 <em>Main</em> 组件添加的 <em>marginTop</em> 样式了。<em>AppBar</em> 组件目前应该包含一个文字为 <em>"Repositories"</em> 的标签。用 [Pressable](https://reactnative.dev/docs/pressable) 组件让这个标签可以按下，但不需要以任何方式处理 <em>onPress</em> 事件。把 <em>AppBar</em> 组件添加到 <em>Main</em> 组件中，使它成为屏幕上最靠上的组件。<em>AppBar</em> 组件应该是这个样子：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/6.jpg)

图中应用栏的背景色是 <em>#24292e</em>，用别的颜色也行。把应用栏的背景色加到主题配置里可能是个好主意，方便需要时修改。另一个好主意是把应用栏的标签单独抽成一个组件，比如 <em>AppBarTab</em>，这样以后添加新标签就很容易。

#### 练习 10.5：美化已评价仓库列表

当前版本的已评价仓库列表看起来相当寒酸。修改 <i>RepositoryItem</i> 组件，让它还显示仓库作者的头像。可以用 [Image](https://reactnative.dev/docs/image) 组件实现。star 数、fork 数等计数大于或等于 1000 时，应该以千为单位显示，保留一位小数，后缀「k」。例如 fork 数 8439 应显示为「8.4k」。另外，把组件的整体外观打磨一下，让已评价仓库列表看起来像这样：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/7.jpg)

图中 <em>Main</em> 组件的背景色设为 <em>#e1e4e8</em>，<em>RepositoryItem</em> 组件的背景色设为 <em>white</em>。语言标签的背景色是 <em>#0366d6</em>，即主题配置中 <em>colors.primary</em> 变量的值。记得利用前面实现的 <em>Text</em> 组件。需要时，把 <em>RepositoryItem</em> 组件拆成更小的组件。

</div>

### 路由

当应用开始扩展时，我们需要一种在不同视图（如仓库视图和登录视图）之间切换的方法。在[第 7 部分](https://fullstackopen.com/en/part7/react_router)中我们熟悉了 [React router](https://reactrouter.com/) 库，学会了用它在 Web 应用中实现路由。

React Native 应用中的路由和 Web 应用中的路由有些不同。主要区别在于：我们没法用在浏览器地址栏里输入的 URL 来指代页面，也没法用浏览器的 [history API](https://developer.mozilla.org/en-US/docs/Web/API/History_API) 在用户的历史记录中前进后退。不过，这只是我们使用的路由器接口的问题。

在 React Native 中，可以使用 React router 的整个核心部分，包括 hook 和组件。和浏览器环境的唯一区别是，必须把 <em>BrowserRouter</em> 换成兼容 React Native 的 [NativeRouter](https://reactrouter.com/en/6.4.5/router-components/native-router)，它由 [react-router-native](https://www.npmjs.com/package/react-router-native) 库提供。先安装 <i>react-router-native</i> 库：

```shell
npm install react-router-native
```

接下来打开 <i>App.js</i> 文件，在 <em>App</em> 组件中添加 <em>NativeRouter</em> 组件：

```javascript
import { StatusBar } from 'expo-status-bar';
import { NativeRouter } from 'react-router-native'; // highlight-line

import Main from './src/components/Main';

const App = () => {
  return (
    // highlight-start
    <>
      <NativeRouter>
        <Main />
      </NativeRouter>
      <StatusBar style="auto" />
    </>
    // highlight-end
  );
};

export default App;
```

路由器就位后，在 <i>Main.jsx</i> 文件的 <me>Main</em> 组件中添加第一个路由：

```javascript
import { StyleSheet, View } from 'react-native';
import { Route, Routes, Navigate } from 'react-router-native'; // highlight-line

import RepositoryList from './RepositoryList';
import AppBar from './AppBar';
import theme from '../theme';

const styles = StyleSheet.create({
  container: {
    backgroundColor: theme.colors.mainBackground,
    flexGrow: 1,
    flexShrink: 1,
  },
});

const Main = () => {
  return (
    <View style={styles.container}>
      <AppBar />
      // highlight-start
      <Routes>
        <Route path="/" element={<RepositoryList />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
      // highlight-end
    </View>
  );
};

export default Main;
```

就这样！<em>Routes</em> 里最后一个 <em>Route</em> 用来捕获和之前定义的任何路径都不匹配的路径。在这里，我们希望导航到首页视图。

<div class="tasks">

### 练习 10.6-10.7

#### 练习 10.6：登录视图

我们很快会实现一个表单，让用户<i>登录</i>应用。在那之前，必须先实现一个可以从应用栏进入的视图。在 <i>components</i> 目录中创建文件 <i>SignIn.jsx</i>，内容如下：

```javascript
import Text from './Text';

const SignIn = () => {
  return <Text>The sign-in view</Text>;
};

export default SignIn;
```

在 <em>Main</em> 组件中为 <em>SignIn</em> 组件设置一个路由。另外，在应用栏的「Repositories」标签旁边添加一个文字为「Sign in」的标签。用户应该能通过按标签在两个视图之间导航（提示：可以使用 React router 的 [Link](https://reactrouter.com/6.4.5/components/link-native) 组件）。

#### 练习 10.7：可滚动的应用栏

应用栏里的标签越来越多，当标签在屏幕上放不下时，最好允许水平滚动。[ScrollView](https://reactnative.dev/docs/scrollview) 组件正适合干这个。

把 <em>AppBar</em> 组件中的标签用 <em>ScrollView</em> 组件包起来：

```javascript
const AppBar = () => {
  return (
    <View style={styles.container}>
      <ScrollView horizontal>{/* ... */}</ScrollView> // highlight-line
    </View>
  );
};
```

把 [horizontal](https://reactnative.dev/docs/scrollview#horizontal) prop 设为 <em>true</em>，内容在屏幕上放不下时 <em>ScrollView</em> 组件就会水平滚动。注意，需要给 <em>ScrollView</em> 组件添加合适的样式属性，让标签在弹性容器里排成<i>一行</i>。可以不断添加标签直到最后一个放不下屏幕，以确认应用栏能水平滚动。记得在应用栏按预期工作后把多余的标签删掉。

</div>

### 表单状态管理

登录视图已经有了占位符，下一步是实现登录表单。在那之前，先从更宽的角度聊聊表单。

表单的实现很大程度上依赖状态管理。对于较小的表单，用 React 的 <em>useState</em> hook 管理状态也许就够了。但表单一复杂，状态管理很快就会变得相当繁琐。幸运的是，React 生态系统中有很多好库可以简化表单的状态管理，[Formik](https://formik.org/) 就是其中之一。

Formik 的主要概念是<i>上下文</i>（context）和<i>字段</i>（field）。不过，做一个简单表单提交最容易的办法是使用 useFormik()。它是一个自定义 React hook，直接返回 Formik 的全部状态和辅助函数。

UseFormik() 的使用有一些限制。阅读下面的内容，熟悉 [useFormik()](https://formik.org/docs/api/useFormik)。

我们做一个计算[身体质量指数](https://en.wikipedia.org/wiki/Body_mass_index)的表单，看看它是怎么工作的：

```javascript
import { Text, TextInput, Pressable, View } from 'react-native';
import { useFormik } from 'formik';

const initialValues = {
  mass: '',
  height: '',
};

const getBodyMassIndex = (mass, height) => {
  return Math.round(mass / Math.pow(height, 2));
};

const BodyMassIndexForm = ({ onSubmit }) => {
  const formik = useFormik({
    initialValues,
    onSubmit,
  });

  return (
    <View>
      <TextInput
        placeholder="Weight (kg)"
        value={formik.values.mass}
        onChangeText={formik.handleChange('mass')}
      />
      <TextInput
        placeholder="Height (m)"
        value={formik.values.height}
        onChangeText={formik.handleChange('height')}
      />
      <Pressable onPress={formik.handleSubmit}>
        <Text>Calculate</Text>
      </Pressable>
    </View>
  );
};

const BodyMassIndexCalculator = () => {
  const onSubmit = values => {
    const mass = parseFloat(values.mass);
    const height = parseFloat(values.height);

    if (!isNaN(mass) && !isNaN(height) && height !== 0) {
      console.log(`Your body mass index is: ${getBodyMassIndex(mass, height)}`);
    }
  };

  return <BodyMassIndexForm onSubmit={onSubmit} />;
};

export default BodyMassIndexCalculator;

```

这个例子不属于我们的应用，所以不需要把这段代码加到应用里。不过可以在 [Expo Snack](https://snack.expo.io/) 之类的地方试一试。Expo Snack 是一个 React Native 在线编辑器，类似 [JSFiddle](https://jsfiddle.net/) 和 [CodePen](https://codepen.io/)。它是快速试代码的好平台。可以用链接把 Expo Snack 分享给别人，或者作为 <i>Snack Player</i> 嵌入网站。你可能已经在本教材和 React Native 文档等地方碰到过 Snack Player。

<div class="tasks">

### 练习 10.8

#### 练习 10.8：登录表单

在之前添加到 <i>SignIn.jsx</i> 文件中的 <em>SignIn</em> 组件里实现一个登录表单。登录表单应该包含两个文本框，一个用于用户名，一个用于密码，还应该有一个提交表单的按钮。不需要实现 <em>onSubmit</em> 回调函数，提交表单时用 <em>console.log</em> 打印表单值就够了：

```javascript
const onSubmit = (values) => {
  console.log(values);
};
```

第一步是安装 Formik：

```shell
npm install formik
```

可以用 <em>TextInput</em> 组件的 [secureTextEntry](https://reactnative.dev/docs/textinput#securetextentry) prop 遮挡密码输入。

登录表单应该是这个样子：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/19.jpg)

</div>

### 表单校验

Formik 提供两种表单校验方式：校验函数或校验模式。校验函数是作为 [validate](https://formik.org/docs/guides/validation#validate) prop 的值传给 <em>Formik</em> 组件的函数。它接收表单的值作为参数，返回一个对象，其中包含可能有的各字段错误信息。

第二种方式是校验模式（validation schema），作为 [validationSchema](https://formik.org/docs/guides/validation#validationschema) prop 的值传给 <em>Formik</em> 组件。校验模式可以用一个叫 [Yup](https://github.com/jquense/yup) 的校验库创建。先安装 Yup：

```shell
npm install yup
```

接下来举个例子，给前面实现的身体质量指数表单创建一个校验模式。我们要校验 <em>mass</em> 和 <em>height</em> 字段都存在且是数值。另外，<em>mass</em> 的值应该大于或等于 1，<em>height</em> 的值应该大于或等于 0.5。模式定义如下：

```javascript
import * as yup from 'yup'; // highlight-line

// ...

// highlight-start
const validationSchema = yup.object().shape({
  mass: yup
    .number()
    .min(1, 'Weight must be greater or equal to 1')
    .required('Weight is required'),
  height: yup
    .number()
    .min(0.5, 'Height must be greater or equal to 0.5')
    .required('Height is required'),
});
// highlight-end

const BodyMassIndexForm = ({ onSubmit }) => {
  const formik = useFormik({
    initialValues,
    // highlight-start
    validationSchema,
    // highlight-end
    onSubmit,
  });

  return (
    <View>
      <TextInput
        placeholder="Weight (kg)"
        value={formik.values.mass}
        onChangeText={formik.handleChange('mass')}
        onBlur={formik.handleBlur('mass')}
      />
      {formik.touched.mass && formik.errors.mass && (
        <Text style={{ color: 'red' }}>{formik.errors.mass}</Text>
      )}
      <TextInput
        placeholder="Height (m)"
        value={formik.values.height}
        onChangeText={formik.handleChange('height')}
        onBlur={formik.handleBlur('height')}
      />
      {formik.touched.height && formik.errors.height && (
        <Text style={{ color: 'red' }}>{formik.errors.height}</Text>
      )}
      <Pressable onPress={formik.handleSubmit}>
        <Text>Calculate</Text>
      </Pressable>
    </View>
  );
};

const BodyMassIndexCalculator = () => {
  // ...

```

注意，要显示校验错误，需要把下面这些 Text 组件放在表单返回的 View 里：

```
 {formik.touched.mass && formik.errors.mass && (
  <Text style={{ color: 'red' }}>{formik.errors.mass}</Text>
 )}
```

```
 {formik.touched.height && formik.errors.height && (
  <Text style={{ color: 'red' }}>{formik.errors.height}</Text>
 )}
```

默认情况下，每当字段值改变以及调用 <em>handleSubmit</em> 函数时都会执行校验。如果校验失败，传给 <em>Formik</em> 组件 <em>onSubmit</em> prop 的函数不会被调用。

<div class="tasks">

### 练习 10.9

#### 练习 10.9：校验登录表单

校验登录表单，使用户名和密码字段都为必填。注意，如果表单校验失败，上一个练习中实现的 <em>onSubmit</em> 回调<i>不应该被调用</i>。

当前实现的 <em>TextInput</em> 组件，应该在已触碰过的字段有错误时显示错误信息。把这条错误信息设为红色，以示强调。

除了红色错误信息外，还要给无效字段加上红色边框，在视觉上提示它出错了。

有一个无效字段时，登录表单大致应该是这个样子：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/8.jpg)

这个实现中使用的红色是 <em>#d73a4a</em>。

</div>

### 平台专属代码

React Native 的一大好处是，我们不需要操心应用运行在 Android 还是 iOS 设备上。但有些情况下可能需要执行<i>平台专属代码</i>，比如在不同平台上使用组件的不同实现。

通过 <em>Platform.OS</em> 常量可以得知用户的平台：

```javascript
import { React } from 'react';
import { Platform, Text, StyleSheet } from 'react-native';

const styles = StyleSheet.create({
  text: {
    color: Platform.OS === 'android' ? 'green' : 'blue',
  },
});

const WhatIsMyPlatform = () => {
  return <Text style={styles.text}>Your platform is: {Platform.OS}</Text>;
};
```

<em>Platform.OS</em> 常量可能的取值是 <em>android</em> 和 <em>ios</em>。定义平台专属代码分支的另一个有用方法是 <em>Platform.select</em>。给它一个键为 <em>ios</em>、<em>android</em>、<em>native</em>、<em>default</em> 之一的对象，<em>Platform.select</em> 方法会返回最适合用户当前所在平台的值。前面例子中的 <em>styles</em> 变量可以用 <em>Platform.select</em> 方法改写成这样：

```javascript
const styles = StyleSheet.create({
  text: {
    color: Platform.select({
      android: 'green',
      ios: 'blue',
      default: 'black',
    }),
  },
});
```

甚至可以用 <em>Platform.select</em> 方法 require 一个平台专属组件：

```javascript
const MyComponent = Platform.select({
  ios: () => require('./MyIOSComponent'),
  android: () => require('./MyAndroidComponent'),
})();

<MyComponent />;
```

不过，实现和导入平台专属组件（或任何其他代码）有一种更高明的方法：使用 <i>.ios.jsx</i> 和 <i>.android.jsx</i> 文件扩展名。注意，<i>.jsx</i> 部分也可以是打包工具认识的其他扩展名，例如 <i>.js</i>。比如可以有文件 <i>Button.ios.jsx</i> 和 <i>Button.android.jsx</i>，然后这样导入：

```javascript
import Button from './Button';

const PlatformSpecificButton = () => {
  return <Button />;
};
```

这样，应用的 Android bundle 中是 <i>Button.android.jsx</i> 定义的组件，而 iOS bundle 中是 <i>Button.ios.jsx</i> 文件定义的组件。

<div class="tasks">

### 练习 10.10

#### 练习 10.10：平台专属字体

目前，应用的字体在 <i>theme.js</i> 文件的主题配置中设为 <i>System</i>。请不用 <i>System</i> 字体，改用平台专属的[无衬线](https://en.wikipedia.org/wiki/Sans-serif)字体。Android 平台使用 <i>Roboto</i> 字体，iOS 平台使用 <i>Arial</i> 字体。默认字体可以是 <i>System</i>。

这是本节的最后一个练习。是时候把代码推送到 GitHub，并在[练习提交系统](https://studies.cs.helsinki.fi/stats/courses/fs-react-native-2020)中标记所有已完成的练习了。注意，本节的练习应该提交到练习提交系统中名为第 2 部分的章节。
</div>

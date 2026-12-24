> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

项目的基础已经打好，是时候扩展它了。在这一节里，你可以把目前学到的 React Native 知识全部用上。扩展应用的同时，我们还会涉及一些新领域，比如测试，以及一些额外的资源。

### 测试 React Native 应用

要开始测试任何一种代码，首先需要一个测试框架，用它来运行一组测试用例并检查结果。测试 JavaScript 应用时，[Jest](https://jestjs.io/) 是很受欢迎的测试框架。要用 Jest 测试基于 Expo 的 React Native 应用，Expo 以 [jest-expo](https://github.com/expo/expo/tree/master/packages/jest-expo) 预设（preset）的形式提供了一套 Jest 配置。为了在 Jest 的测试文件里使用 ESLint，我们还需要 ESLint 的 [eslint-plugin-jest](https://www.npmjs.com/package/eslint-plugin-jest) 插件。先来安装这些包：

```shell
npm install --save-dev jest jest-expo eslint-plugin-jest
```

要在 Jest 中使用 jest-expo 预设，需要在 <i>package.json</i> 文件中添加下面的 Jest 配置，同时添加 <i>test</i> 脚本：

```javascript
{
  // ...
  "scripts": {
    // other scripts...
    "test": "jest" // highlight-line
  },
  // highlight-start
  "jest": {
    "preset": "jest-expo",
    "transform": {
      "^.+\\.jsx?$": "babel-jest"
    },
    "transformIgnorePatterns": [
      "node_modules/(?!((jest-)?react-native|@react-native(-community)?)|expo(nent)?|@expo(nent)?/.*|@expo-google-fonts/.*|react-navigation|@react-navigation/.*|@unimodules/.*|unimodules|sentry-expo|native-base|react-native-svg|react-router-native)"
    ]
  },
  // highlight-end
  // ...
}
```

<em>transform</em> 选项告诉 Jest 用 [Babel](https://babeljs.io/) 编译器转换 <i>.js</i> 和 <i>.jsx</i> 文件。<em>transformIgnorePatterns</em> 选项用于在转换文件时忽略 <i>node_modules</i> 目录下的某些目录。这份 Jest 配置和 Expo [文档](https://docs.expo.dev/develop/unit-testing/)中推荐的几乎一样。

要在 ESLint 中使用 eslint-plugin-jest 插件，需要在 <i>.eslintrc.json</i> 文件的插件（plugins）和扩展（extensions）数组中加上它：

```javascript
{
  "plugins": ["react", "react-native"],
  "settings": {
    "react": {
      "version": "detect"
    }
  },
  "extends": ["eslint:recommended", "plugin:react/recommended", "plugin:jest/recommended"], // highlight-line
  "parser": "@babel/eslint-parser",
  "env": {
    "react-native/react-native": true
  },
  "rules": {
    "react/prop-types": "off",
    "react/react-in-jsx-scope": "off"
  }
}
```

为了确认配置生效，在 <i>src</i> 目录中创建 <i>\_\_tests\_\_</i> 目录，再在里面创建文件 <i>example.test.js</i>。在该文件中添加这个简单的测试：

```javascript
describe('Example', () => {
  it('works', () => {
    expect(1).toBe(1);
  });
});
```

现在运行 <em>npm test</em> 来执行示例测试。命令输出应当显示 <i>src/\_\_tests\_\_/example.test.js</i> 文件中的测试已通过。

### 组织测试

把测试文件统一放在一个 <i>\_\_tests\_\_</i> 目录里，是组织测试的一种方式。采用这种方式时，建议像代码本身那样，把测试文件放进对应的子目录。比如组件相关的测试放在 <i>components</i> 目录，工具函数相关的测试放在 <i>utils</i> 目录，以此类推。这样会得到如下结构：

```bash
src/
  __tests__/
    components/
      AppBar.js
      RepositoryList.js
      ...
    utils/
      authStorage.js
      ...
    ...
```

另一种方式是把测试放在实现代码旁边。比如，包含 <em>AppBar</em> 组件测试的文件与该组件的代码放在同一个目录。这样会得到如下结构：

```bash
src/
  components/
    AppBar/
      AppBar.test.jsx
      index.jsx
    ...
  ...
```

在这个例子里，组件代码在 <i>index.jsx</i> 文件中，测试在 <i>AppBar.test.jsx</i> 文件中。注意，要让 Jest 找到测试文件，你需要把它们放进 <i>\_\_tests\_\_</i> 目录、使用 <i>.test</i> 或 <i>.spec</i> 后缀，或者[手动配置](https://jestjs.io/docs/en/configuration#testmatch-arraystring)全局匹配模式。

### 测试组件

我们已经配置好 Jest，并运行了一个非常简单的测试，接下来看看如何测试组件。我们知道，测试组件需要一种办法把组件的渲染输出序列化，还要能模拟触发各种事件，比如按下按钮。为此有 [Testing Library](https://testing-library.com/docs/intro) 系列，它为不同平台的用户界面组件提供测试库。这些库的 API 都很相似，都以用户为中心来测试界面组件。

在[第 5 部分](https://fullstackopen.com/en/part5/testing_react_apps)里，我们已经熟悉了其中一个库：[React Testing Library](https://testing-library.com/docs/react-testing-library/intro)。可惜它只适合测试 React Web 应用。好在它有一个面向 React Native 的对应版本，即 [React Native Testing Library](https://callstack.github.io/react-native-testing-library/)。测试 React Native 应用的组件时，我们用的就是这个库。好消息是这些库的 API 非常相似，需要学习的新概念并不多。除了 React Native Testing Library，我们还需要一组 React Native 专用的 Jest 匹配器（matcher），例如 <em>toHaveTextContent</em> 和 <em>toHaveProp</em>。这些匹配器由 [jest-native](https://github.com/testing-library/jest-native) 库提供。深入细节之前，先安装这些包：

```shell
npm install --save-dev --legacy-peer-deps react-test-renderer@18.2.0 @testing-library/react-native @testing-library/jest-native
```

**注意：**如果遇到对等依赖（peer dependency）问题，请确认上面 <em>npm install</em> 命令中的 react-test-renderer 版本与项目的 React 版本一致。运行 <em>npm list react --depth=0</em> 可以查看 React 版本。

如果安装因对等依赖问题失败，请给 <em>npm install</em> 命令加上 <em>--legacy-peer-deps</em> 参数再试一次。

要使用这些匹配器，我们需要扩展 Jest 的 <em>expect</em> 对象。这可以通过一个全局初始化文件来完成。在项目根目录（也就是 <i>package.json</i> 所在的目录）创建文件 <i>setupTests.js</i>，在其中添加下面这一行：

```javascript
import '@testing-library/jest-native/extend-expect';
```

接着，在 <i>package.json</i> 文件的 Jest 配置中把这个文件设为初始化文件（注意，路径里的 <em>\<rootDir></em> 是有意这样写的，不需要替换）：

```javascript
{
  // ...
  "jest": {
    "preset": "jest-expo",
    "transform": {
      "^.+\\.jsx?$": "babel-jest"
    },
    "transformIgnorePatterns": [
      "node_modules/(?!(jest-)?react-native|react-clone-referenced-element|@react-native-community|expo(nent)?|@expo(nent)?/.*|react-navigation|@react-navigation/.*|@unimodules/.*|unimodules|sentry-expo|native-base|@sentry/.*|react-router-native)"
    ],
    "setupFilesAfterEnv": ["<rootDir>/setupTests.js"] // highlight-line
  }
  // ...
}
```

React Native Testing Library 的两个主要概念是[查询](https://callstack.github.io/react-native-testing-library/docs/api/queries)和[触发事件](https://callstack.github.io/react-native-testing-library/docs/api#fireevent)。查询用于从经 [render](https://callstack.github.io/react-native-testing-library/docs/api#render) 函数渲染的组件中提取一组节点。当测试期望渲染出的组件里出现某些文本（比如仓库名称）时，查询就派上用场了。下面的例子演示如何用 [ByText](https://callstack.github.io/react-native-testing-library/docs/api/queries/#bytext) 查询来检查组件的 <em>Text</em> 元素是否有正确的文本内容：

```javascript
import { Text, View } from 'react-native';
import { render, screen } from '@testing-library/react-native';

const Greeting = ({ name }) => {
  return (
    <View>
      <Text>Hello {name}!</Text>
    </View>
  );
};

describe('Greeting', () => {
  it('renders a greeting message based on the name prop', () => {
    render(<Greeting name="Kalle" />);

    screen.debug();

    expect(screen.getByText('Hello Kalle!')).toBeDefined();
  });
});
```

测试通过 [screen](https://callstack.github.io/react-native-testing-library/docs/api#screen) 对象对渲染出的组件做查询。

我们用 <em>getByText</em> 函数获取包含特定文本的 <em>Text</em> 节点，再用 Jest 匹配器 [toBeDefined](https://jestjs.io/docs/expect#tobedefined) 确认查询确实找到了元素。

React Native Testing Library 的文档中有一些关于[如何查询各类元素](https://callstack.github.io/react-native-testing-library/docs/guides/how-to-query)的实用建议。另一篇值得一读的是 Kent C. Dodds 的文章 [Making your UI tests resilient to change](https://kentcdodds.com/blog/making-your-ui-tests-resilient-to-change)。

[screen](https://callstack.github.io/react-native-testing-library/docs/api#screen) 对象还有一个辅助方法 [debug](https://callstack.github.io/react-native-testing-library/docs/api#debug)，它以易读的格式打印渲染出的 React 树。如果不确定 <em>render</em> 函数渲染出的 React 树是什么样子，就用它看看。

所有可用的查询见 React Native Testing Library 的[文档](https://callstack.github.io/react-native-testing-library/docs/api/queries)。React Native 专用匹配器的完整列表见 jest-native 库的[文档](https://github.com/testing-library/jest-native#matchers)。Jest 的[文档](https://jestjs.io/docs/en/expect)收录了全部通用的 Jest 匹配器。

React Native Testing Library 的第二个重要概念是触发事件。我们可以用 [fireEvent](https://callstack.github.io/react-native-testing-library/docs/api#fireevent) 对象的方法在指定节点上触发事件。这可以用来在文本框里输入文字或按下按钮。下面的例子演示如何测试提交一个简单的表单：

```javascript
import { useState } from 'react';
import { Text, TextInput, Pressable, View } from 'react-native';
import { render, fireEvent, screen } from '@testing-library/react-native';

const Form = ({ onSubmit }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');

  const handleSubmit = () => {
    onSubmit({ username, password });
  };

  return (
    <View>
      <View>
        <TextInput
          value={username}
          onChangeText={(text) => setUsername(text)}
          placeholder="Username"
        />
      </View>
      <View>
        <TextInput
          value={password}
          onChangeText={(text) => setPassword(text)}
          placeholder="Password"
        />
      </View>
      <View>
        <Pressable onPress={handleSubmit}>
          <Text>Submit</Text>
        </Pressable>
      </View>
    </View>
  );
};

describe('Form', () => {
  it('calls function provided by onSubmit prop after pressing the submit button', () => {
    const onSubmit = jest.fn();
    render(<Form onSubmit={onSubmit} />);

    fireEvent.changeText(screen.getByPlaceholderText('Username'), 'kalle');
    fireEvent.changeText(screen.getByPlaceholderText('Password'), 'password');
    fireEvent.press(screen.getByText('Submit'));

    expect(onSubmit).toHaveBeenCalledTimes(1);

    // onSubmit.mock.calls[0][0] contains the first argument of the first call
    expect(onSubmit.mock.calls[0][0]).toEqual({
      username: 'kalle',
      password: 'password',
    });
  });
});
```

在这个测试中，我们想验证：用 <em>fireEvent.changeText</em> 方法填写表单字段，再用 <em>fireEvent.press</em> 方法按下提交按钮后，回调函数 <em>onSubmit</em> 被正确调用。要检查 <em>onSubmit</em> 函数是否被调用以及调用时传了什么参数，可以使用[模拟函数（mock function）](https://jestjs.io/docs/en/mock-function-api)。模拟函数是带有预设行为（例如返回特定值）的函数。此外，我们还能对模拟函数写断言，比如「期望模拟函数被调用过一次」。所有可用断言的列表见 Jest 的 [expect 文档](https://jestjs.io/docs/en/expect)。

在继续深入测试 React Native 应用之前，先在前面创建的 <i>\_\_tests\_\_</i> 目录里添加一个测试文件，动手试试这些例子。

### 在测试中处理依赖

前面例子里的组件很容易测试，因为它们基本上是<i>纯</i>的。纯组件不依赖<i>副作用（side effect）</i>，例如网络请求或者调用 AsyncStorage 这样的原生 API。<em>Form</em> 组件远不如 <em>Greeting</em> 组件纯，因为它的状态变化可以算作副作用。不过测试它也不算太难。

接下来看一种测试带副作用组件的策略，以应用中的 <em>RepositoryList</em> 组件为例。目前这个组件有一个副作用：用 GraphQL 查询获取被评价过的仓库。<em>RepositoryList</em> 组件现在的实现大致如下：

```javascript
const RepositoryList = () => {
  const { repositories } = useRepositories();

  const repositoryNodes = repositories
    ? repositories.edges.map((edge) => edge.node)
    : [];

  return (
    <FlatList
      data={repositoryNodes}
      // ...
    />
  );
};

export default RepositoryList;
```

唯一的副作用是使用 <em>useRepositories</em> hook，它会发送一个 GraphQL 查询。测试这个组件有几种办法。一种是按照 Apollo Client [文档](https://www.apollographql.com/docs/react/development-testing/testing/)的说明模拟 Apollo Client 的响应。更简单的办法是假定 <em>useRepositories</em> hook 工作正常（最好通过测试来保证），然后把组件中「纯」的代码提取到另一个组件里，比如 <em>RepositoryListContainer</em> 组件：

```javascript
export const RepositoryListContainer = ({ repositories }) => {
  const repositoryNodes = repositories
    ? repositories.edges.map((edge) => edge.node)
    : [];

  return (
    <FlatList
      data={repositoryNodes}
      // ...
    />
  );
};

const RepositoryList = () => {
  const { repositories } = useRepositories();

  return <RepositoryListContainer repositories={repositories} />;
};

export default RepositoryList;
```

现在 <em>RepositoryList</em> 组件只包含副作用，实现非常简单。要测试 <em>RepositoryListContainer</em> 组件，只需通过 <em>repositories</em> prop 给它传入分页的仓库数据，再检查渲染出的内容是否包含正确的信息。

<div class="tasks">

### 练习 10.17. - 10.18

#### 练习 10.17：测试已评价仓库列表

编写一个测试，确保 <em>RepositoryListContainer</em> 组件正确渲染仓库的名称、描述、语言、fork 数、star 数、平均评分和评价数。一种实现办法是给包裹单个仓库信息的元素加上 [testID](https://reactnative.dev/docs/view#testid) prop：

```javascript
const RepositoryItem = (/* ... */) => {
  // ...

  return (
    <View testID="repositoryItem" {/* ... */}>
      {/* ... */}
    </View>
  )
};
```

加上 <em>testID</em> prop 后，就可以用 [getAllByTestId](https://callstack.github.io/react-native-testing-library/docs/api/queries#getallby) 查询获取这些元素：

```javascript
const repositoryItems = screen.getAllByTestId('repositoryItem');
const [firstRepositoryItem, secondRepositoryItem] = repositoryItems;

// expect something from the first and the second repository item
```

拿到这些元素后，可以用 [toHaveTextContent](https://github.com/testing-library/jest-native#tohavetextcontent) 匹配器检查元素是否包含特定的文本内容。[Querying Within Elements](https://testing-library.com/docs/dom-testing-library/api-within/) 这篇指南可能也有帮助。如果不确定渲染出了什么，用 [debug](https://callstack.github.io/react-native-testing-library/docs/api#debug) 函数查看序列化后的渲染结果。

以下面的代码为基础编写测试：

```javascript
describe('RepositoryList', () => {
  describe('RepositoryListContainer', () => {
    it('renders repository information correctly', () => {
      const repositories = {
        totalCount: 8,
        pageInfo: {
          hasNextPage: true,
          endCursor:
            'WyJhc3luYy1saWJyYXJ5LnJlYWN0LWFzeW5jIiwxNTg4NjU2NzUwMDc2XQ==',
          startCursor: 'WyJqYXJlZHBhbG1lci5mb3JtaWsiLDE1ODg2NjAzNTAwNzZd',
        },
        edges: [
          {
            node: {
              id: 'jaredpalmer.formik',
              fullName: 'jaredpalmer/formik',
              description: 'Build forms in React, without the tears',
              language: 'TypeScript',
              forksCount: 1619,
              stargazersCount: 21856,
              ratingAverage: 88,
              reviewCount: 3,
              ownerAvatarUrl:
                'https://avatars2.githubusercontent.com/u/4060187?v=4',
            },
            cursor: 'WyJqYXJlZHBhbG1lci5mb3JtaWsiLDE1ODg2NjAzNTAwNzZd',
          },
          {
            node: {
              id: 'async-library.react-async',
              fullName: 'async-library/react-async',
              description: 'Flexible promise-based React data loader',
              language: 'JavaScript',
              forksCount: 69,
              stargazersCount: 1760,
              ratingAverage: 72,
              reviewCount: 3,
              ownerAvatarUrl:
                'https://avatars1.githubusercontent.com/u/54310907?v=4',
            },
            cursor:
              'WyJhc3luYy1saWJyYXJ5LnJlYWN0LWFzeW5jIiwxNTg4NjU2NzUwMDc2XQ==',
          },
        ],
      };

      // Add your test code here
    });
  });
});
```

测试文件放在哪里都可以，不过建议采用前面介绍的某一种测试文件组织方式。用 <em>repositories</em> 变量作为测试的仓库数据，应该不需要修改它的值。注意，这份数据里有两个仓库，所以你需要检查两个仓库的信息都出现了。

#### 练习 10.18：测试登录表单

编写一个测试，确保填写登录表单的用户名和密码字段并按下提交按钮后，<i>会以正确的参数</i><i>调用</i> <em>onSubmit</em> 处理函数。处理函数的<i>第一个参数</i>应当是表示表单值的对象，其余参数可以忽略。记住，[fireEvent](https://callstack.github.io/react-native-testing-library/docs/api#fireevent) 的方法可以用来触发事件，[模拟函数](https://jestjs.io/docs/en/mock-function-api)可以用来检查 <em>onSubmit</em> 处理函数是否被调用。

<em>useSignIn</em> hook 里与 Apollo Client 或 AsyncStorage 相关的代码不需要测试。和上一个练习一样，把纯代码提取成单独的组件，在测试中测它。

注意，Formik 的表单提交是<i>异步</i>的，所以期望按下提交按钮后 <em>onSubmit</em> 函数立即被调用是行不通的。解决办法是用 <em>async</em> 关键字把测试函数写成异步函数，并使用 React Native Testing Library 的辅助函数 [waitFor](https://callstack.github.io/react-native-testing-library/docs/api#waitfor)。<em>waitFor</em> 函数用来等待断言通过。如果断言在一定时间内没有通过，它会抛出错误。下面是一个大致的用法示例：

```javascript
import { render, screen, fireEvent, waitFor } from '@testing-library/react-native';
// ...

describe('SignIn', () => {
  describe('SignInContainer', () => {
    it('calls onSubmit function with correct arguments when a valid form is submitted', async () => {
      // render the SignInContainer component, fill the text inputs and press the submit button

      await waitFor(() => {
        // expect the onSubmit function to have been called once and with a correct first argument
      });
    });
  });
});
```

</div>

### 扩展应用

现在该把目前学到的东西好好用起来，开始扩展应用了。我们的应用还缺少几个重要功能，比如评价仓库和注册用户。接下来的练习就围绕这些核心功能展开。

<div class="tasks">

### 练习 10.19. - 10.26

#### 练习 10.19：单个仓库视图

实现一个单个仓库的视图，内容与已评价仓库列表中的仓库信息相同，另外加一个在 GitHub 中打开该仓库的按钮。最好复用 <em>RepositoryList</em> 组件中用到的 <em>RepositoryItem</em> 组件，并根据比如一个布尔 prop 来决定是否显示 GitHub 仓库按钮。

仓库的 URL 在 GraphQL schema 中 <em>Repository</em> 类型的 <em>url</em> 字段里。可以用 <em>repository</em> 查询从 Apollo 服务器获取单个仓库。这个查询只有一个参数，即仓库的 id。下面是 <em>repository</em> 查询的一个简单示例：

```javascript
{
  repository(id: "jaredpalmer.formik") {
    id
    fullName
    url
  }
}
```

和往常一样，在应用里使用查询之前，先在 Apollo Sandbox 中测试。如果不清楚 GraphQL schema 或有哪些可用的查询，看看操作编辑器旁边的文档。如果在查询中把 id 作为变量时遇到困难，花点时间研读 Apollo Client 关于查询的[文档](https://www.apollographql.com/docs/react/data/queries/)。

要了解如何在浏览器中打开 URL，请阅读 Expo 的 [Linking API 文档](https://docs.expo.dev/versions/latest/sdk/linking/)。实现在 GitHub 中打开仓库的按钮时会用到它。提示：[Linking.openURL](https://docs.expo.dev/versions/latest/sdk/linking/#linkingopenurlurl) 方法很好用。

这个视图应当有自己的路由。最好把仓库 id 作为路径参数定义在路由路径中，用 [useParams](https://reactrouter.com/6.14.2/hooks/use-params) hook 读取它。用户应当能通过按下已评价仓库列表中的某个仓库进入该视图。实现办法比如：在 <em>RepositoryList</em> 组件中用 [Pressable](https://reactnative.dev/docs/pressable) 组件包裹 <em>RepositoryItem</em>，并在 <em>onPress</em> 事件处理函数里用 <em>navigate</em> 函数切换路由。<em>navigate</em> 函数可以通过 [useNavigate](https://reactrouter.com/api/hooks/useNavigate) hook 获得。

单个仓库视图的最终效果大致如下：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/13.jpg)

**注意**：如果对等依赖问题导致库装不上，试试 *--legacy-peer-deps* 选项：

```bash
npm install expo-linking --legacy-peer-deps
```

#### 练习 10.20：仓库的评价列表

单个仓库的视图已经有了，现在把仓库的评价也显示在里面。仓库的评价在 GraphQL schema 中 <em>Repository</em> 类型的 <em>reviews</em> 字段里。<em>reviews</em> 是一个分页列表，和 <em>repositories</em> 查询中的类似。下面是获取某个仓库评价的示例：

```javascript
{
  repository(id: "jaredpalmer.formik") {
    id
    fullName
    reviews {
      edges {
        node {
          id
          text
          rating
          createdAt
          user {
            id
            username
          }
        }
      }
    }
  }
}
```

评价的 <em>text</em> 字段是评价文字，<em>rating</em> 字段是 0 到 100 之间的数字评分，<em>createdAt</em> 是评价的创建日期。评价的 <em>user</em> 字段包含评价者信息，类型为 <em>User</em>。

我们想把评价显示成可滚动的列表，[FlatList](https://reactnative.dev/docs/flatlist) 组件正适合这项工作。要在列表顶部显示上一个练习中的仓库信息，可以使用 <em>FlatList</em> 组件的 [ListHeaderComponent](https://reactnative.dev/docs/flatlist#listheadercomponent) prop。可以像 <em>RepositoryList</em> 组件那样，用 [ItemSeparatorComponent](https://reactnative.dev/docs/flatlist#itemseparatorcomponent) 在各项之间加一些间距。下面是结构示例：

```javascript
const RepositoryInfo = ({ repository }) => {
  // Repository's information implemented in the previous exercise
};

const ReviewItem = ({ review }) => {
  // Single review item
};

const SingleRepository = () => {
  // ...

  return (
    <FlatList
      data={reviews}
      renderItem={({ item }) => <ReviewItem review={item} />}
      keyExtractor={({ id }) => id}
      ListHeaderComponent={() => <RepositoryInfo repository={repository} />}
      // ...
    />
  );
};

export default SingleRepository;
```

仓库评价列表的最终效果大致如下：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/14.jpg)

评价者用户名下方的日期是评价的创建日期，它在 <em>Review</em> 类型的 <em>createdAt</em> 字段里。日期格式应当便于阅读，例如<i>日.月.年</i>。可以安装 [date-fns](https://date-fns.org/) 库，用它的 [format](https://date-fns.org/v2.28.0/docs/format) 函数格式化创建日期。

评分容器的圆形可以用 <em>borderRadius</em> 样式属性实现。把容器的 <em>width</em> 和 <em>height</em> 样式属性固定下来，再把 border-radius 设为 <em>width / 2</em>，就能得到圆形。

#### 练习 10.21：评价表单

用 Formik 实现一个创建评价的表单。表单应有四个字段：仓库所有者的 GitHub 用户名（例如「jaredpalmer」）、仓库名称（例如「formik」）、数字评分和评价文字。用 Yup schema 校验这些字段，包含以下校验规则：

- 仓库所有者的用户名是必填字符串
- 仓库名称是必填字符串
- 评分是必填数字，范围为 0 到 100
- 评价是可选字符串

查阅 Yup 的[文档](https://github.com/jquense/yup#yup)找到合适的校验器，并给校验器配上合理的错误提示。校验提示可以作为校验方法的 <em>message</em> 参数来定义。使用 <em>TextInput</em> 组件的 [multiline](https://reactnative.dev/docs/textinput#multiline) prop，可以让评价字段扩展为多行。

用 <em>createReview</em> 变更（mutation）创建评价。在 Apollo Sandbox 中查看这个变更的参数。可以用 [useMutation](https://www.apollographql.com/docs/react/api/react/hooks/#usemutation) hook 向 Apollo 服务器发送变更。

<em>createReview</em> 变更成功后，把用户重定向到你在之前练习中实现的仓库视图。通过 [useNavigate](https://reactrouter.com/api/components/Navigate) hook 拿到 <em>navigate</em> 函数后，就可以用它完成跳转。新建的评价带有 <em>repositoryId</em> 字段，可以用它拼出路由路径。

为了避免单个仓库视图的 <em>repository</em> 查询拿到缓存数据，请在查询中使用 *cache-and-network* [获取策略（fetch policy）](https://www.apollographql.com/docs/react/data/queries/#setting-a-fetch-policy)。它可以这样配合 <em>useQuery</em> hook 使用：

```javascript
useQuery(GET_REPOSITORY, {
  fetchPolicy: 'cache-and-network',
  // Other options
});
```

注意，只能评价<i>已经存在的公开 GitHub 仓库</i>，而且同一用户对同一仓库<i>只能评价一次</i>。你不必处理这些错误情况，不过错误的响应内容里带有针对这些错误的特定错误码和提示信息。可以评价你自己的某个公开仓库或任何其他公开仓库来试验你的实现。

评价表单应当能从应用顶栏进入。在顶栏中添加一个标签为「Create a review」的选项卡，只对已登录的用户显示。你还需要为评价表单定义一个路由。

评价表单的最终效果大致如下：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/15.jpg)

这张截图是在提交了无效表单后截取的，用来展示表单处于无效状态时应有的样子。

#### 练习 10.22：注册表单

用 Formik 实现一个用于注册用户的表单。表单应有三个字段：用户名、密码和确认密码。用 Yup schema 校验表单，包含以下校验规则：

- 用户名是必填字符串，长度在 5 到 30 之间
- 密码是必填字符串，长度在 5 到 50 之间
- 确认密码与密码一致

确认密码字段的校验稍微有点棘手，可以像[这个 issue](https://github.com/jaredpalmer/formik/issues/90#issuecomment-354873201) 建议的那样，使用 [oneOf](https://github.com/jquense/yup#schemaoneofarrayofvalues-arrayany-message-string--function-schema-alias-equals) 和 [ref](https://github.com/jquense/yup#refpath-string-options--contextprefix-string--ref) 方法来实现。

用 <em>createUser</em> 变更可以创建新用户。在 Apollo Sandbox 中查阅文档，弄清这个变更怎么用。<em>createUser</em> 变更成功后，像在登录表单里那样，用 <em>useSignIn</em> hook 让新建的用户登录。用户登录后，把他重定向到已评价仓库列表视图。

用户应当能按下应用顶栏中的「Sign up」选项卡进入注册表单。这个选项卡只对未登录的用户显示。

注册表单的最终效果大致如下：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/16.jpg)

这张截图是在提交了无效表单后截取的，用来展示表单处于无效状态时应有的样子。

#### 练习 10.23：对已评价仓库列表排序

目前已评价仓库列表按仓库首次被评价的日期排序。实现一个功能，让用户可以选择仓库的排序规则。可选的排序规则应有：

- 最新仓库。首次评价时间最晚的仓库排在列表最前。这是当前的行为，应作为默认规则。
- 评分最高的仓库。平均评分<i>最高</i>的仓库排在列表最前。
- 评分最低的仓库。平均评分<i>最低</i>的仓库排在列表最前。

用于获取已评价仓库的 <em>repositories</em> 查询有一个 <em>orderBy</em> 参数，用来指定排序依据。它有两个允许值：CREATED\_AT（按仓库首次被评价的日期排序）和 RATING\_AVERAGE（按仓库的平均评分排序）。该查询还有一个 <em>orderDirection</em> 参数，用来改变排序方向。它有两个允许值：<em>ASC</em>（升序，最小值在前）和 <em>DESC</em>（降序，最大值在前）。

所选排序规则的状态可以用 React 的 [useState](https://react.dev/reference/react/useState) hook 来维护。<em>repositories</em> 查询用到的变量可以作为参数传给 <em>useRepositories</em> hook。

排序规则的选择控件可以用 [@react-native-picker/picker](https://docs.expo.io/versions/latest/sdk/picker/) 库，或者 [React Native Paper](https://callstack.github.io/react-native-paper/) 库的 [Menu](https://callstack.github.io/react-native-paper/docs/components/Menu/) 组件来实现。可以用 <em>FlatList</em> 组件的 [ListHeaderComponent](https://reactnative.dev/docs/flatlist#listheadercomponent) prop 给列表加一个包含选择控件的表头。

该功能的最终效果视所用的选择控件而定，大致如下：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/17.jpg)

#### 练习 10.24：过滤已评价仓库列表

Apollo 服务器支持按仓库名称或所有者用户名过滤仓库，方法是使用 <em>repositories</em> 查询的 <em>searchKeyword</em> 参数。下面是在查询中使用该参数的示例：

```javascript
{
  repositories(searchKeyword: "ze") {
    edges {
      node {
        id
        fullName
      }
    }
  }
}
```

实现按关键字过滤已评价仓库列表的功能。用户应当能在文本框中输入关键字，列表随输入实时过滤。文本框可以用简单的 <em>TextInput</em> 组件，也可以用花哨一点的，比如 React Native Paper 的 [Searchbar](https://callstack.github.io/react-native-paper/docs/components/Searchbar/) 组件。把文本框组件放在 <em>FlatList</em> 组件的表头里。

为了避免用户快速打字时发出大量不必要的请求，只在短暂延迟后取最新的输入。这种技术通常叫做[防抖（debouncing）](https://lodash.com/docs/4.17.15#debounce)。[use-debounce](https://www.npmjs.com/package/use-debounce) 库提供了一个方便的 hook，可以对状态变量做防抖。使用时设一个合理的延迟时间，比如 500 毫秒。用 <em>useState</em> hook 保存文本框的值，再把防抖后的值作为 <em>searchKeyword</em> 参数的值传给查询。

你很可能会遇到这样的问题：每敲一个键，文本框就失去焦点。这是因为 <em>ListHeaderComponent</em> prop 提供的内容在不断地被卸载。解决办法是把渲染 <em>FlatList</em> 组件的那个组件改成类组件，并像下面这样把表头的渲染函数定义为类属性：

```javascript
export class RepositoryListContainer extends React.Component {
  renderHeader = () => {
    // this.props contains the component's props
    const props = this.props;

    // ...

    return (
      <RepositoryListHeader
      // ...
      />
    );
  };

  render() {
    return (
      <FlatList
        // ...
        ListHeaderComponent={this.renderHeader}
      />
    );
  }
}
```

过滤功能的最终效果大致如下：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/18.jpg)

#### 练习 10.25：用户的评价视图

实现一个让用户查看自己评价的功能。登录后，用户应当能按下应用顶栏中的「My reviews」选项卡进入这个视图。评价列表视图大致应该是这样：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/20.jpg)

记住，可以用 <em>me</em> 查询从 Apollo 服务器获取已认证的用户。这个查询返回 <em>User</em> 类型，它有一个 <em>reviews</em> 字段。如果你已经在代码里实现了可复用的 <em>me</em> 查询，可以对它做定制，按条件获取 <em>reviews</em> 字段。这可以用 GraphQL 的 [include](https://graphql.org/learn/queries/#directives) 指令实现。

假设当前的查询大致是这样实现的：

```javascript
const GET_CURRENT_USER = gql`
  query {
    me {
      # user fields...
    }
  }
`;
```

可以给查询增加一个 <em>includeReviews</em> 参数，配合 <em>include</em> 指令使用：

```javascript
const GET_CURRENT_USER = gql`
  query getCurrentUser($includeReviews: Boolean = false) {
    me {
      # user fields...
      reviews @include(if: $includeReviews) {
        edges {
          node {
            # review fields...
          }
        }
      }
    }
  }
`;
```

<em>includeReviews</em> 参数的默认值是 <em>false</em>，因为除非明确想要获取已认证用户的评价，否则我们不想给服务器增加额外开销。<em>include</em> 指令的原理很简单：<em>if</em> 参数的值为 <em>true</em> 就包含该字段，否则省略。

#### 练习 10.26：评价操作

用户已经能看到自己的评价了，接下来给评价添加一些操作。评价列表中每条评价的下方应有两个按钮。一个用于查看该评价对应的仓库，按下后跳转到之前练习中实现的单个仓库视图。另一个用于删除评价，按下后应删除这条评价。操作按钮大致应该是这样：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/21.jpg)

按下删除按钮后应弹出确认提示。用户确认后才删除评价，否则放弃删除。确认框可以用 [Alert](https://reactnative.dev/docs/alert) 模块实现。注意，在 Expo 的 Web 预览中调用 <em>Alert.alert</em> 方法不会弹出任何窗口。请用 Expo 手机应用或模拟器查看提示框的样子。

用户按下删除按钮后应弹出的确认提示如下：

![应用预览](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/22.jpg)

用 <em>deleteReview</em> 变更可以删除评价。这个变更只有一个参数，即要删除的评价的 id。执行变更之后，更新评价列表查询最简单的办法是调用 [refetch](https://www.apollographql.com/docs/react/data/queries/#refetching) 函数。

</div>

### 基于游标的分页

当 API 返回某个集合中的有序条目列表时，通常只返回全部条目的一个子集，以减少所需带宽并降低客户端应用的内存占用。想要哪个子集可以通过参数指定，例如客户端可以请求列表中某个位置之后的前二十条。这种技术通常叫做<i>分页（pagination）</i>。如果可以请求某个由<i>游标（cursor）</i>确定的条目之后的条目，就称为<i>基于游标的分页</i>。

所以游标其实就是有序列表中某个条目的序列化表示。我们用下面的查询来看看 <em>repositories</em> 查询返回的分页仓库数据：

```javascript
{
  repositories(first: 2) {
    totalCount
    edges {
      node {
        id
        fullName
        createdAt
      }
      cursor
    }
    pageInfo {
      endCursor
      startCursor
      hasNextPage
    }
  }
}
```

<em>first</em> 参数让 API 只返回前两个仓库。下面是查询结果的示例：

```javascript
{
  "data": {
    "repositories": {
      "totalCount": 10,
      "edges": [
        {
          "node": {
            "id": "zeit.next.js",
            "fullName": "zeit/next.js",
            "createdAt": "2020-05-15T11:59:57.557Z"
          },
          "cursor": "WyJ6ZWl0Lm5leHQuanMiLDE1ODk1NDM5OTc1NTdd"
        },
        {
          "node": {
            "id": "zeit.swr",
            "fullName": "zeit/swr",
            "createdAt": "2020-05-15T11:58:53.867Z"
          },
          "cursor": "WyJ6ZWl0LnN3ciIsMTU4OTU0MzkzMzg2N10="
        }
      ],
      "pageInfo": {
        "endCursor": "WyJ6ZWl0LnN3ciIsMTU4OTU0MzkzMzg2N10=",
        "startCursor": "WyJ6ZWl0Lm5leHQuanMiLDE1ODk1NDM5OTc1NTdd",
        "hasNextPage": true
      }
    }
  }
}
```

结果对象和参数的格式基于 [Relay 的 GraphQL 游标连接规范](https://relay.dev/graphql/connections.htm)。它已经成为相当常见的分页规范，例如 [GitHub 的 GraphQL API](https://docs.github.com/en/graphql) 就广泛采用了它。结果对象中有一个 <em>edges</em> 数组，里面的条目带有 <em>node</em> 和 <em>cursor</em> 属性。我们知道，<em>node</em> 是仓库本身。<em>cursor</em> 则是节点的 Base64 编码表示。这里它包含仓库的 id 和以时间戳表示的仓库创建日期。当条目按仓库创建时间排序时，我们正需要这些信息来定位某个条目。<em>pageInfo</em> 包含数组中第一项和最后一项的游标等信息。

假设我们想获取当前这组最后一项（即「zeit/swr」仓库）<i>之后</i>的下一组条目。可以像这样把查询的 <em>after</em> 参数设为 <em>endCursor</em> 的值：

```javascript
{
  repositories(first: 2, after: "WyJ6ZWl0LnN3ciIsMTU4OTU0MzkzMzg2N10=") {
    totalCount
    edges {
      node {
        id
        fullName
        createdAt
      }
      cursor
    }
    pageInfo {
      endCursor
      startCursor
      hasNextPage
    }
  }
}
```

现在拿到了接下来的两个条目，可以一直这样做下去，直到 <em>hasNextPage</em> 的值变为 <em>false</em>，表示已经到达列表末尾。想深入了解基于游标的分页，可以阅读 Shopify 的文章 [Pagination with Relative Cursors](https://shopify.engineering/pagination-relative-cursors)。它详细讲解了实现本身，以及相比传统的基于索引分页的优势。

### 无限滚动

手机和桌面应用中可纵向滚动的列表，通常用一种叫<i>无限滚动（infinite scrolling）</i>的技术实现。无限滚动的原理很简单：

- 获取初始的一批条目
- 用户到达最后一项时，获取最后一项之后的下一批条目

第二步不断重复，直到用户滚累了，或者超过了某个滚动上限。「无限滚动」这个名称指的是列表看起来无穷无尽：用户可以一直往下滚，新条目不断出现在列表中。

我们用 Apollo Client 的 <em>useQuery</em> hook 看看实际怎么做。Apollo Client 有很好的[文档](https://www.apollographql.com/docs/react/pagination/cursor-based/)介绍如何实现基于游标的分页。下面以已评价仓库列表为例实现无限滚动。

首先需要知道用户什么时候到达了列表末尾。幸好 <em>FlatList</em> 组件有一个 [onEndReached](https://reactnative.dev/docs/virtualizedlist#onendreached) prop，用户滚动到列表最后一项时，它会调用你提供的函数。用 [onEndReachedThreshold](https://reactnative.dev/docs/virtualizedlist#onendreachedthreshold) prop 可以调整 <em>onEndReach</em> 回调触发的早晚。修改 <em>RepositoryList</em> 组件中的 <em>FlatList</em> 组件，让它在到达列表末尾时调用一个函数：

```javascript
export const RepositoryListContainer = ({
  repositories,
  onEndReach,
  /* ... */,
}) => {
  const repositoryNodes = repositories
    ? repositories.edges.map((edge) => edge.node)
    : [];

  return (
    <FlatList
      data={repositoryNodes}
      // ...
      onEndReached={onEndReach}
      onEndReachedThreshold={0.5}
    />
  );
};

const RepositoryList = () => {
  // ...

  const { repositories } = useRepositories(/* ... */);

  const onEndReach = () => {
    console.log('You have reached the end of the list');
  };

  return (
    <RepositoryListContainer
      repositories={repositories}
      onEndReach={onEndReach}
      // ...
    />
  );
};

export default RepositoryList;
```

试着滚动到已评价仓库列表的末尾，应该能在日志中看到那条消息。

接下来，需要在到达列表末尾时获取更多仓库。这可以用 <em>useQuery</em> hook 提供的 [fetchMore](https://www.apollographql.com/docs/react/pagination/core-api/#the-fetchmore-function) 函数实现。要告诉 Apollo Client 如何把缓存中已有的仓库和下一批仓库合并，可以使用[字段策略（field policy）](https://www.apollographql.com/docs/react/caching/cache-field-behavior/)。一般来说，字段策略可以通过 [read](https://www.apollographql.com/docs/react/caching/cache-field-behavior/#the-read-function) 和 [merge](https://www.apollographql.com/docs/react/caching/cache-field-behavior/#the-merge-function) 函数定制缓存在读写操作时的行为。

我们在 <i>apolloClient.js</i> 文件中给 <em>repositories</em> 查询添加一个字段策略：

```javascript
import { ApolloClient, InMemoryCache, createHttpLink } from '@apollo/client';
import { setContext } from '@apollo/client/link/context';
import Constants from 'expo-constants';
import { relayStylePagination } from '@apollo/client/utilities'; // highlight-line

const { apolloUri } = Constants.manifest.extra;

const httpLink = createHttpLink({
  uri: apolloUri,
});

// highlight-start
const cache = new InMemoryCache({
  typePolicies: {
    Query: {
      fields: {
        repositories: relayStylePagination(),
      },
    },
  },
});
// highlight-end

const createApolloClient = (authStorage) => {
  const authLink = setContext(async (_, { headers }) => {
    try {
      const accessToken = await authStorage.getAccessToken();

      return {
        headers: {
          ...headers,
          authorization: accessToken ? `Bearer ${accessToken}` : '',
        },
      };
    } catch (e) {
      console.log(e);

      return {
        headers,
      };
    }
  });

  return new ApolloClient({
    link: authLink.concat(httpLink),
    cache, // highlight-line
  });
};

export default createApolloClient;
```

前面提到，分页结果对象和参数的格式基于 Relay 的分页规范。幸好 Apollo Client 提供了一个现成的字段策略 <em>relayStylePagination</em>，正好可以用在这里。

接下来修改 <em>useRepositories</em> hook，让它返回一个包装过的 <em>fetchMore</em> 函数。这个函数用合适的参数调用真正的 <em>fetchMore</em> 函数，从而获取下一批仓库：

```javascript
const useRepositories = (variables) => {
  const { data, loading, fetchMore, ...result } = useQuery(GET_REPOSITORIES, {
    variables,
    // ...
  });

  const handleFetchMore = () => {
    const canFetchMore = !loading && data?.repositories.pageInfo.hasNextPage;

    if (!canFetchMore) {
      return;
    }

    fetchMore({
      variables: {
        after: data.repositories.pageInfo.endCursor,
        ...variables,
      },
    });
  };

  return {
    repositories: data?.repositories,
    fetchMore: handleFetchMore,
    loading,
    ...result,
  };
};
```

确保你的 <em>repositories</em> 查询像分页示例中那样带有 <em>pageInfo</em> 和 <em>cursor</em> 字段。查询还需要加上 <em>after</em> 和 <em>first</em> 参数。

如果还有更多条目可取（由 <em>hasNextPage</em> 属性决定），<em>handleFetchMore</em> 函数就调用 Apollo Client 的 <em>fetchMore</em> 函数。我们还要避免在请求进行中重复获取，此时 <em>loading</em> 为 <em>true</em>。在 <em>fetchMore</em> 函数中，我们给查询传入 <em>after</em> 变量，它的值是最新的 <em>endCursor</em>。

最后一步是在 <em>onEndReach</em> 处理函数中调用 <em>fetchMore</em> 函数：

```javascript
const RepositoryList = () => {
  // ...

  const { repositories, fetchMore } = useRepositories({
    first: 8,
    // ...
  });

  const onEndReach = () => {
    fetchMore();
  };

  return (
    <RepositoryListContainer
      repositories={repositories}
      onEndReach={onEndReach}
      // ...
    />
  );
};

export default RepositoryList;
```

试验无限滚动时，给 <em>first</em> 参数用一个较小的值，比如 3。这样就不用评价太多仓库。你可能会遇到视图一加载 <em>onEndReach</em> 处理函数就立刻被调用的问题。这多半是因为列表里的仓库太少，一开始就到了末尾。增大 <em>first</em> 参数的值就能避开这个问题。确认无限滚动工作正常后，就可以放心地把 <em>first</em> 参数调大。

<div class="tasks">

### 练习 10.27

#### 练习 10.27：仓库评价列表的无限滚动

为仓库的评价列表实现无限滚动。<em>Repository</em> 类型的 <em>reviews</em> 字段和 <em>repositories</em> 查询一样有 <em>first</em> 和 <em>after</em> 参数。<em>ReviewConnection</em> 类型也和 <em>RepositoryConnection</em> 类型一样有 <em>pageInfo</em> 字段。

下面是一个查询示例：

```javascript
{
  repository(id: "jaredpalmer.formik") {
    id
    fullName
    reviews(first: 2, after: "WyIxYjEwZTRkOC01N2VlLTRkMDAtODg4Ni1lNGEwNDlkN2ZmOGYuamFyZWRwYWxtZXIuZm9ybWlrIiwxNTg4NjU2NzUwMDgwXQ==") {
      totalCount
      edges {
        node {
          id
          text
          rating
          createdAt
          repositoryId
          user {
            id
            username
          }
        }
        cursor
      }
      pageInfo {
        endCursor
        startCursor
        hasNextPage
      }
    }
  }
}
```

缓存的字段策略可以参照 <em>repositories</em> 查询的写法：

```javascript
const cache = new InMemoryCache({
  typePolicies: {
    Query: {
      fields: {
        repositories: relayStylePagination(),
      },
    },
    // highlight-start
    Repository: {
      fields: {
        reviews: relayStylePagination(),
      },
    },
    // highlight-end
  },
});
```

和已评价仓库列表一样，试验无限滚动时给 <em>first</em> 参数用较小的值。你可能需要创建几个新用户，用他们写几条新评价，让评价列表长到可以滚动。<em>first</em> 参数的值要足够大，使视图加载后 <em>onEndReach</em> 处理函数不会立即被调用；又要足够小，使你能看到到达列表末尾时加载了更多评价。一切按预期工作后，就可以把 <em>first</em> 参数调大。

这是本节的最后一个练习。现在把代码推送到 GitHub，并在[练习提交系统](https://studies.cs.helsinki.fi/stats/courses/fs-react-native-2020)中标记所有完成的练习。注意，本节的练习应提交到练习提交系统的第 4 部分。

</div>

### 其他资源

本部分快要结束了，我们花点时间看看另外一些 React Native 相关资源。[Awesome React Native](https://github.com/jondot/awesome-react-native) 是一份内容极其丰富的 React Native 资源精选清单，收录了各种库、教程和文章。清单长得看不完，我们就仔细看看其中几个亮点

#### React Native Paper

> Paper 是一套可定制、可直接用于生产环境的 React Native 组件，遵循 Google 的 Material Design 设计规范。

[React Native Paper](https://callstack.github.io/react-native-paper/) 之于 React Native，就像 [Material-UI](https://material-ui.com/) 之于 React Web 应用。它提供种类丰富的高质量 UI 组件，支持[自定义主题](https://callstack.github.io/react-native-paper/docs/guides/theming/)，在基于 Expo 的 React Native 应用中[配置](https://callstack.github.io/react-native-paper/docs/guides/getting-started)也相当简单。

#### Styled-components

> styled-components 借助带标签的模板字面量（JavaScript 的一项新特性）和 CSS 的强大能力，让你直接编写真正的 CSS 代码来给组件设置样式。它还省去了组件与样式之间的映射：把组件当作底层的样式构造，再简单不过了！

[Styled-components](https://styled-components.com/) 是一个用 [CSS-in-JS](https://en.wikipedia.org/wiki/CSS-in-JS) 技术给 React 组件设置样式的库。在 React Native 中我们已经习惯用 JavaScript 对象定义组件样式，所以 CSS-in-JS 不算太陌生。不过 styled-components 的做法与使用 <em>StyleSheet.create</em> 方法和 <em>style</em> prop 很不一样。

在 styled-components 中，组件样式和组件定义在一起，写法是使用一种叫[带标签的模板字面量（tagged template literal）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Template_literals#Tagged_templates)的特性，或者普通的 JavaScript 对象。Styled-components 可以*在运行时*根据组件的 props 为它定义新的样式属性。这带来很多可能，比如在亮色和暗色主题之间无缝切换。它还有完整的[主题支持](https://styled-components.com/docs/advanced#theming)。下面的例子创建了一个样式随 props 变化的 <em>Text</em> 组件：

```javascript
import styled from 'styled-components/native';
import { css } from 'styled-components';

const FancyText = styled.Text`
  color: grey;
  font-size: 14px;

  ${({ isBlue }) =>
    isBlue &&
    css`
      color: blue;
    `}

  ${({ isBig }) =>
    isBig &&
    css`
      font-size: 24px;
      font-weight: 700;
    `}
`;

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

由于 styled-components 会处理样式定义，属性名可以用类似 CSS 的 snake case 写法，属性值里也可以带单位。不过单位不起任何作用，因为属性值在内部是不带单位的。想进一步了解 styled-components，请看它的[文档](https://styled-components.com/docs)。

#### React-spring

> react-spring 是一个基于弹簧物理模型的动画库，能满足你绝大部分的界面动画需求。它提供的工具足够灵活，让你可以自信地把想法变成动起来的界面。

[React-spring](https://www.react-spring.dev/) 是一个为 React Native 组件制作动画的库，提供简洁的 [API](https://www.react-spring.dev/docs/getting-started)。

#### React Navigation

> 为你的 React Native 应用提供路由与导航

[React Navigation](https://reactnavigation.org/) 是一个 React Native 的路由库。它和我们在本部分及之前部分用的 React Router 库有一些相似之处。不过与 React Router 不同，React Navigation 提供更多原生特性，例如原生手势和视图切换动画。

### 结语

就这样，我们的应用完成了。干得好！一路上我们学到了许多新概念，比如用 Expo 搭建 React Native 应用、使用 React Native 的核心组件并给它们添加样式、与服务器通信，以及测试 React Native 应用。拼图的最后一块是把应用发布到 Apple App Store 和 Google Play Store。

发布应用完全是<i>选做</i>的，而且并不简单，因为你还需要 fork 并部署 [rate-repository-api](https://github.com/fullstack-hy2020/rate-repository-api)。对于 React Native 应用本身，先要按照 Expo 的[文档](https://docs.expo.io/distribution/building-standalone-apps/)生成 iOS 或 Android 的构建产物，然后上传到 Apple App Store 或 Google Play Store。这一步 Expo 也有[文档](https://docs.expo.dev/submit/introduction/)。

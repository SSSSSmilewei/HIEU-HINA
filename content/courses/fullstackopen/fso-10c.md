> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

到目前为止，我们给应用实现功能时还没有做过任何真正的服务器通信。例如，已经实现的已评价仓库列表用的是模拟数据，登录表单也没有把用户凭据发给任何身份认证接口地址。在本节中，我们将学习如何用 HTTP 请求与服务器通信，如何在 React Native 应用中使用 Apollo Client，以及如何在用户设备上存储数据。

我们很快就会学到如何在应用中与服务器通信。在那之前，得先有一个可以通信的服务器。为此，[rate-repository-api](https://github.com/fullstack-hy2020/rate-repository-api) 仓库里有一个做好的服务器实现。在本部分中，rate-repository-api 服务器能满足应用的全部 API 需求。它使用无需任何配置的 [SQLite](https://www.sqlite.org/index.html) 数据库，提供一个 Apollo GraphQL API 和几个 REST API 接口地址。

在继续学习教材之前，按照仓库 [README](https://github.com/fullstack-hy2020/rate-repository-api/blob/master/README.md) 中的安装说明把 rate-repository-api 服务器搭起来。注意，如果用模拟器开发，建议让服务器和模拟器运行在<i>同一台电脑</i>上，这会让网络请求简单很多。

### HTTP 请求

React Native 提供 [Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)，用于在应用中发起 HTTP 请求。React Native 也支持老牌的 [XMLHttpRequest API](https://developer.mozilla.org/en-US/docs/Web/API/XMLHttpRequest)，因此可以使用 [Axios](https://github.com/axios/axios) 等第三方库。这些 API 和浏览器环境中的一样，而且是全局可用的，不需要导入。

Fetch API 和 XMLHttpRequest API 都用过的人大多会同意，Fetch API 更好用、更现代。但这并不意味着 XMLHttpRequest API 没有用武之地。为简单起见，我们的例子只使用 Fetch API。

用 Fetch API 发送 HTTP 请求可以使用 <em>fetch</em> 函数。函数的第一个参数是资源的 URL：

```javascript
fetch('https://my-api.com/get-end-point');
```

默认的请求方法是 <i>GET</i>。<em>fetch</em> 函数的第二个参数是一个选项对象，可以用它指定其他请求方法、请求头或请求体等：

```javascript
fetch('https://my-api.com/post-end-point', {
  method: 'POST',
  headers: {
    Accept: 'application/json',
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    firstParam: 'firstValue',
    secondParam: 'secondValue',
  }),
});
```

注意，这些 URL 是编造的，（很可能）不会对你的请求返回响应。和 Axios 相比，Fetch API 运作在稍低一些的层次上。例如，它不对请求体和响应体做任何序列化和解析。也就是说，你得自己设置 <i>Content-Type</i> 请求头，并用 <em>JSON.stringify</em> 方法序列化请求体。

<em>fetch</em> 函数返回一个 promise，它兑现为一个 [Response](https://developer.mozilla.org/en-US/docs/Web/API/Response) 对象。注意，400、500 这样的错误状态码<i>不会导致 promise 拒绝</i>，这和 Axios 等不同。如果响应是 JSON 格式，可以用 <em>Response.json</em> 方法解析响应体：

```javascript
const fetchMovies = async () => {
  const response = await fetch('https://reactnative.dev/movies.json');
  const json = await response.json();

  return json;
};
```

关于 Fetch API 更详细的介绍，请阅读 MDN web docs 中的文章 [Using Fetch](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch)。

接下来实际试试 Fetch API。rate-repository-api 服务器提供了一个返回已评价仓库分页列表的接口地址。服务器运行起来后，应该可以在 [http://localhost:5000/api/repositories](http://localhost:5000/api/repositories) 访问这个接口地址（除非你改了端口）。数据按常见的[基于游标的分页格式](https://graphql.org/learn/pagination/)分页。实际的仓库数据在 <i>edges</i> 数组中的 <i>node</i> 键下面。

可惜的是，如果使用外部设备，就无法在应用中用 <i>http://localhost:5000/api/repositories</i> 这个 URL 直接访问服务器。要在应用中向这个接口地址发请求，需要用服务器在其局域网中的 IP 地址来访问它。要查出这个地址，运行 <em>npm start</em> 打开 Expo 开发工具。在控制台的二维码下方，「Metro waiting on」文字之后，应该能看到一个以 <i>exp://</i> 开头的 URL：

![metro 控制台输出，高亮显示 exp://<ip> URL](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/26new.png)

复制 <i>exp://</i> 和 <i>:</i> 之间的 IP 地址，本例中是 <i>192.168.1.33</i>。按 <i><http://><IP_ADDRESS>:5000/api/repositories</i> 的格式拼出 URL，在浏览器中打开。应该会看到和访问 <i>localhost</i> URL 时一样的响应。

知道了接口地址的 URL，现在就在已评价仓库列表中使用服务器提供的真实数据。目前用的是存放在 <em>repositories</em> 变量里的模拟数据。删掉 <em>repositories</em> 变量，在 <i>components</i> 目录的 <i>RepositoryList.jsx</i> 文件中，把使用模拟数据的地方换成下面这段代码：

```javascript
import { useState, useEffect } from 'react';
// ...

const RepositoryList = () => {
  const [repositories, setRepositories] = useState();

  const fetchRepositories = async () => {
    // Replace the IP address part with your own IP address!
    const response = await fetch('http://192.168.1.33:5000/api/repositories');
    const json = await response.json();

    console.log(json);

    setRepositories(json);
  };

  useEffect(() => {
    fetchRepositories();
  }, []);

  // Get the nodes from the edges array
  const repositoryNodes = repositories
    ? repositories.edges.map(edge => edge.node)
    : [];

  return (
    <FlatList
      data={repositoryNodes}
      // Other props
    />
  );
};

export default RepositoryList;
```

我们用 React 的 <em>useState</em> hook 维护仓库列表状态，用 <em>useEffect</em> hook 在 <em>RepositoryList</em> 组件挂载时调用 <em>fetchRepositories</em> 函数。实际的仓库提取到 <em>repositoryNodes</em> 变量中，用它替换 <em>FlatList</em> 组件 <em>data</em> prop 中原来使用的 <em>repositories</em> 变量。现在应该能在已评价仓库列表中看到服务器提供的真实数据了。

像 <em>fetchRepositories</em> 函数里那样打印服务器响应以便检查，通常是个好主意。如果按照[调试](https://fullstackopen.com/en/part10/introduction_to_react_native#debugging)一节学过的方法查看设备日志，应该能在 Expo 开发工具中看到这条日志。如果用 Expo 移动应用开发而网络请求失败，请确保运行服务器的电脑和手机<i>连接在同一个 Wi-Fi 网络</i>。如果做不到，要么在运行服务器的同一台电脑上使用模拟器，要么为 localhost 建立隧道，例如使用 [Ngrok](https://ngrok.com/)。

</em>RepositoryList</em> 组件中目前的数据获取代码可以重构一下。比如组件知道网络请求的细节（如接口地址的 URL）。此外，数据获取代码有很大的复用潜力。我们把数据获取代码抽到它自己的 hook 中来重构组件代码。在 <i>src</i> 目录中创建 <i>hooks</i> 目录，在 <i>hooks</i> 目录中创建文件 <i>useRepositories.js</i>，内容如下：

```javascript
import { useState, useEffect } from 'react';

const useRepositories = () => {
  const [repositories, setRepositories] = useState();
  const [loading, setLoading] = useState(false);

  const fetchRepositories = async () => {
    setLoading(true);

    // Replace the IP address part with your own IP address!
    const response = await fetch('http://192.168.1.33:5000/api/repositories');
    const json = await response.json();

    setLoading(false);
    setRepositories(json);
  };

  useEffect(() => {
    fetchRepositories();
  }, []);

  return { repositories, loading, refetch: fetchRepositories };
};

export default useRepositories;
```

现在有了获取已评价仓库的简洁抽象，在 <em>RepositoryList</em> 组件中使用 <em>useRepositories</em> hook：

```javascript
// ...
import useRepositories from '../hooks/useRepositories'; // highlight-line

const RepositoryList = () => {
  const { repositories } = useRepositories(); // highlight-line

  const repositoryNodes = repositories
    ? repositories.edges.map(edge => edge.node)
    : [];

  return (
    <FlatList
      data={repositoryNodes}
      // Other props
    />
  );
};

export default RepositoryList;
```

就这样，现在 <em>RepositoryList</em> 组件不再知道仓库是怎样获取的了。也许将来我们会通过 GraphQL API 而不是 REST API 来获取它们。走着瞧吧。

### GraphQL 与 Apollo Client

在[第 8 部分](https://fullstackopen.com/en/part8)我们学习了 GraphQL，以及如何在 React 应用中用 [Apollo Client](https://www.apollographql.com/docs/react/) 向 Apollo Server 发送 GraphQL 查询。好消息是，在 React Native 应用中使用 Apollo Client 的方法和在 React Web 应用中完全一样。

前面提到，rate-repository-api 服务器提供了一个用 Apollo Server 实现的 GraphQL API。服务器运行起来后，可以在 [http://localhost:4000](http://localhost:4000) 访问 [Apollo Sandbox](https://www.apollographql.com/docs/studio/explorer/)。Apollo Sandbox 是一个用来发 GraphQL 查询、查看 GraphQL API 模式和文档的工具。如果需要在应用中发送某个查询，<i>务必</i>先用 Apollo Sandbox 测试，然后再在代码中实现。在 Apollo Sandbox 中调试查询可能存在的问题，比在应用里容易得多。如果不确定有哪些可用的查询或怎么使用它们，可以看操作编辑器旁边的文档：

![Apollo Sandbox](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/11.png)

在 React Native 应用中，我们使用和第 8 部分相同的 [@apollo/client](https://www.npmjs.com/package/@apollo/client) 库。先安装这个库，以及它要求的对等依赖（peer dependency） [graphql](https://www.npmjs.com/package/graphql) 库：

```shell
npm install @apollo/client graphql
```

开始使用 Apollo Client 之前，需要稍微配置一下 Metro bundler，让它能处理 Apollo Client 使用的 <i>.cjs</i> 文件扩展名。首先安装包含默认 Metro 配置的 <i>@expo/metro-config</i> 包：

```shell
npm install @expo/metro-config@0.17.4
```

然后在项目根目录的 <i>metro.config.js</i> 中添加下面的配置：

```javascript
const { getDefaultConfig } = require('@expo/metro-config');

const defaultConfig = getDefaultConfig(__dirname);

defaultConfig.resolver.sourceExts.push('cjs');

module.exports = defaultConfig;
```

重启 Expo 开发工具，使配置改动生效。

Metro 配置就绪后，我们写一个工具函数，用所需的配置创建 Apollo Client。在 <i>src</i> 目录中创建 <i>utils</i> 目录，在 <i>utils</i> 目录中创建文件 <i>apolloClient.js</i>。在该文件中配置 Apollo Client 连接到 Apollo Server：

```javascript
import { ApolloClient, InMemoryCache } from '@apollo/client';

const createApolloClient = () => {
  return new ApolloClient({
    uri: 'http://192.168.1.100:4000/graphql',
    cache: new InMemoryCache(),
  });
};

export default createApolloClient;
```

连接 Apollo Server 用的 URL 和前面 Fetch API 用的基本相同，只是端口是 <i>4000</i>，路径是 <i>/graphql</i>。最后，需要用 [ApolloProvider](https://www.apollographql.com/docs/react/api/react/hooks/#the-apolloprovider-component) 上下文提供 Apollo Client。我们把它添加到 <i>App.js</i> 文件的 <em>App</em> 组件中：

```javascript
import { NativeRouter } from 'react-router-native';
import { ApolloProvider } from '@apollo/client/react'; // highlight-line

import Main from './src/components/Main';
import createApolloClient from './src/utils/apolloClient'; // highlight-line

const apolloClient = createApolloClient(); // highlight-line

const App = () => {
  return (
    <NativeRouter>
      <ApolloProvider client={apolloClient}> // highlight-line
        <Main />
      </ApolloProvider> // highlight-line
    </NativeRouter>
  );
};

export default App;
```

### 组织 GraphQL 相关代码

应用中 GraphQL 相关代码怎么组织由你决定。不过作为参考结构，来看一种相当简单高效的组织方式。在这种结构中，查询、变更、片段（fragment）以及其他可能的实体分别定义在各自的文件中，这些文件位于同一目录。下面是一个可供起步使用的结构示例：

![GraphQL 结构](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/12.png)

定义 GraphQL 查询用的 <em>gql</em> 模板字面量标签可以从 <i>@apollo/client</i> 库导入。按照上面建议的结构，可以在 <i>graphql</i> 目录中用 <i>queries.js</i> 文件存放应用的 GraphQL 查询。每个查询可以存在一个变量里，像这样导出：

```javascript
import { gql } from '@apollo/client';

export const GET_REPOSITORIES = gql`
  query {
    repositories {
      ${/* ... */}
    }
  }
`;

// other queries...
```

可以导入这些变量，像这样配合 <em>useQuery</em> hook 使用：

```javascript
import { useQuery } from '@apollo/client/react';

import { GET_REPOSITORIES } from '../graphql/queries';

const Component = () => {
  const { data, error, loading } = useQuery(GET_REPOSITORIES);
  // ...
};
```

变更的组织方式也一样，唯一的区别是定义在另一个文件 <i>mutations.js</i> 中。建议在查询中使用[片段](https://www.apollographql.com/docs/react/data/fragments/)（fragment），避免一遍又一遍地重复输入相同的字段。

### 结构的演进

应用变大之后，有时某些文件会大到难以管理。例如，有个组件 <em>A</em> 渲染组件 <em>B</em> 和 <em>C</em>，这些组件都定义在 <i>components</i> 目录的文件 <i>A.jsx</i> 中。我们想在不做大重构的情况下，把组件 <em>B</em> 和 <em>C</em> 抽到各自的文件 <i>B.jsx</i> 和 <i>C.jsx</i> 中。有两种选择：

- 在 <i>components</i> 目录中创建文件 <i>B.jsx</i> 和 <i>C.jsx</i>。得到如下结构：

```bash
components/
  A.jsx
  B.jsx
  C.jsx
  ...
```

- 在 <i>components</i> 目录中创建目录 <i>A</i>，在里面创建文件 <i>B.jsx</i> 和 <i>C.jsx</i>。为了不破坏导入 <i>A.jsx</i> 文件的组件，把 <i>A.jsx</i> 文件移到 <i>A</i> 目录中，并重命名为 <i>index.jsx</i>。得到如下结构：

```bash
components/
  A/
    B.jsx
    C.jsx
    index.jsx
  ...
```

第一种选择还算不错，但如果组件 <em>B</em> 和 <em>C</em> 在组件 <em>A</em> 之外无法复用，把它们作为单独文件放进 <i>components</i> 目录只会白白让目录臃肿。第二种选择模块化程度很高，而且不会破坏任何导入，因为导入 <i>./A</i> 这样的路径既能匹配 <i>A.jsx</i>，也能匹配 <i>A/index.jsx</i>。

<div class="tasks">

### 练习 10.11

#### 练习 10.11：用 Apollo Client 获取仓库

我们想把 <em>useRepositories</em> hook 中的 Fetch API 实现换成 GraphQL 查询。在 [http://localhost:4000](http://localhost:4000) 打开 Apollo Sandbox，看看操作编辑器旁边的文档，查一下 <em>repositories</em> 查询。这个查询有一些参数，但都是可选的，所以不需要指定。在 Apollo Sandbox 中写一个查询，获取仓库以及应用中当前显示的那些字段。结果是分页的，默认最多包含前 30 条结果。目前可以完全不考虑分页。

查询在 Apollo Sandbox 中能用之后，用它替换 <em>useRepositories</em> hook 中的 Fetch API 实现。可以用 [useQuery](https://www.apollographql.com/docs/react/api/react/useQuery) hook 做到。<em>gql</em> 模板字面量标签可以像前面说的那样从 <i>@apollo/client</i> 库导入。GraphQL 相关代码可以考虑使用前面推荐的结构。为避免以后出现缓存问题，在查询中使用 *cache-and-network* [获取策略](https://www.apollographql.com/docs/react/data/queries/#setting-a-fetch-policy)。它可以像这样和 <em>useQuery</em> hook 一起使用：

```javascript
useQuery(MY_QUERY, {
  fetchPolicy: 'cache-and-network',
  // Other options
});
```

<em>useRepositories</em> hook 中的改动不应该以任何方式影响 <em>RepositoryList</em> 组件。

</div>

### 环境变量

每个应用大概都会在不止一个环境中运行。两个显而易见的环境是开发环境和生产环境。现在运行应用用的就是开发环境。不同环境通常有不同的依赖，例如本地开发的服务器可能使用本地数据库，而部署到生产环境的服务器使用生产数据库。要让代码与环境无关，需要把这些依赖参数化。目前应用中有一个非常依赖环境的硬编码值：服务器的 URL。

我们以前学过，可以给运行中的程序提供环境变量。这些变量可以在命令行中定义，也可以用 <i>.env</i> 文件这样的环境配置文件和 <i>Dotenv</i> 这样的第三方库来定义。可惜 React Native 不直接支持环境变量。不过，JavaScript 代码可以在运行时访问 <i>app.json</i> 文件中定义的 Expo 配置。这份配置可以用来定义和访问依赖环境的变量。

像我们以前做过几次的那样，从 <i>expo-constants</i> 模块导入 <em>Constants</em> 常量就能访问配置。导入之后，<em>Constants.expoConfig</em> 属性包含配置内容。在 <em>App</em> 组件中打印 <em>Constants.expoConfig</em> 试试：

```javascript
import { NativeRouter } from 'react-router-native';
import { ApolloProvider } from '@apollo/client/react';
import Constants from 'expo-constants'; // highlight-line

import Main from './src/components/Main';
import createApolloClient from './src/utils/apolloClient';

const apolloClient = createApolloClient();

const App = () => {
  console.log(Constants.expoConfig); // highlight-line

  return (
    <NativeRouter>
      <ApolloProvider client={apolloClient}>
        <Main />
      </ApolloProvider>
    </NativeRouter>
  );
};

export default App;
```

现在应该能在日志中看到配置。

下一步是用配置定义应用中依赖环境的变量。先把 <i>app.json</i> 文件重命名为 <i>app.config.js</i>。重命名之后，就可以在配置文件中使用 JavaScript 了。修改文件内容，把原来的对象：

```javascript
{
  "expo": {
    "name": "rate-repository-app",
    // rest of the configuration...
  }
}
```

改成一个导出，内容是 <em>expo</em> 属性的内容：

```javascript
export default {
   name: 'rate-repository-app',
   // rest of the configuration...
};
```

Expo 在配置中为应用特有的任何配置预留了 [extra](https://docs.expo.dev/guides/environment-variables/#using-app-manifest--extra) 属性。
为了看看它是怎么工作的，我们在应用配置中添加一个 <em>env</em> 变量。注意，旧版本使用的是（现已弃用的）manifest，而不是 expoConfig。

```javascript
export default {
   name: 'rate-repository-app',
   // rest of the configuration...
   // highlight-start
   extra: {
     env: 'development'
   },
   // highlight-end
};
```

如果修改了配置，仅重启可能不够。可能需要用下面的命令清除缓存后启动应用：

```javascript
npx expo start --clear
```

现在重启 Expo 开发工具使改动生效，应该能看到 <em>Constants.expoConfig</em> 属性的值变了，现在包含带有应用特有配置的 <em>extra</em> 属性。于是可以通过 <em>Constants.expoConfig.extra.env</em> 属性访问 <em>env</em> 变量的值。

使用硬编码的配置有点傻，改用环境变量：

```javascript
export default {
   name: 'rate-repository-app',
   // rest of the configuration...
   // highlight-start
   extra: {
     env: process.env.ENV,
   },
   // highlight-end
};
```

我们学过，可以在命令行中通过在实际命令前定义变量名和值来设置环境变量。例如，像这样启动 Expo 开发工具，并把环境变量 <em>ENV</em> 设为 <em>test</em>：

```shell
ENV=test npm start
```

看一下日志，应该能看到 <em>Constants.expoConfig.extra.env</em> 属性变了。

也可以像前面部分学过的那样，从 <em>.env</em> 文件加载环境变量。首先需要安装 [Dotenv](https://www.npmjs.com/package/dotenv) 库：

```shell
npm install dotenv
```

接下来在项目根目录添加 <em>.env</em> 文件，内容如下：

```text
ENV=development
```

最后在 <i>app.config.js</i> 文件中导入这个库：

```javascript
import 'dotenv/config'; // highlight-line

export default {
   name: 'rate-repository-app',
   // rest of the configuration...
   extra: {
     env: process.env.ENV,
   },
};
```

需要重启 Expo 开发工具，才能让对 <i>.env</i> 文件的改动生效。

注意，把敏感数据放进应用配置<i>从来都不是</i>好主意。原因是，用户一旦下载了你的应用，至少在理论上就能对它做逆向工程，找出你存在代码里的敏感数据。

<div class="tasks">

### 练习 10.12

#### 练习 10.12：环境变量

初始化 Apollo Client 时，不要用硬编码的 Apollo Server URL，改用 <i>.env</i> 文件中定义的环境变量。环境变量可以命名为 <em>APOLLO_URI</em> 之类。

<i>不要</i>在 <i>app.config.js</i> 文件之外尝试像 <em>process.env.APOLLO_URI</em> 这样访问环境变量，而要像前面例子那样使用 <em>Constants.expoConfig.extra</em> 对象。另外，不要在 <i>app.config.js</i> 文件之外导入 dotenv 库，否则很可能会出错。

</div>

### 在用户设备上存储数据

有时我们需要在用户设备上持久保存一些数据。一个常见场景是保存用户的身份认证 token，这样即使用户关闭应用后重新打开也能取回它。在 Web 开发中，我们用浏览器的 <em>localStorage</em> 对象实现这类功能。React Native 提供了类似的持久化存储：[AsyncStorage](https://react-native-async-storage.github.io/async-storage/docs/usage/)。

可以用 <em>npx expo install</em> 命令安装与我们的 Expo SDK 版本匹配的 <i>@react-native-async-storage/async-storage</i> 包：

```shell
npx expo install @react-native-async-storage/async-storage
```

<em>AsyncStorage</em> 的 API 在很多方面和 <em>localStorage</em> API 相同。两者都是键值存储，方法也相似。最大的区别正如名字暗示的那样：<em>AsyncStorage</em> 的操作是<i>异步的</i>。

由于 <em>AsyncStorage</em> 在全局命名空间中用字符串作键，给它的操作做一层简单的抽象是个好主意。这层抽象可以用[类](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Classes)等来实现。举个例子，可以实现一个购物车存储，保存用户想买的商品：

```javascript
import AsyncStorage from '@react-native-async-storage/async-storage';

class ShoppingCartStorage {
  constructor(namespace = 'shoppingCart') {
    this.namespace = namespace;
  }

  async getProducts() {
    const rawProducts = await AsyncStorage.getItem(
      `${this.namespace}:products`,
    );

    return rawProducts ? JSON.parse(rawProducts) : [];
  }

  async addProduct(productId) {
    const currentProducts = await this.getProducts();
    const newProducts = [...currentProducts, productId];

    await AsyncStorage.setItem(
      `${this.namespace}:products`,
      JSON.stringify(newProducts),
    );
  }

  async clearProducts() {
    await AsyncStorage.removeItem(`${this.namespace}:products`);
  }
}

const doShopping = async () => {
  const shoppingCartA = new ShoppingCartStorage('shoppingCartA');
  const shoppingCartB = new ShoppingCartStorage('shoppingCartB');

  await shoppingCartA.addProduct('chips');
  await shoppingCartA.addProduct('soda');

  await shoppingCartB.addProduct('milk');

  const productsA = await shoppingCartA.getProducts();
  const productsB = await shoppingCartB.getProducts();

  console.log(productsA, productsB);

  await shoppingCartA.clearProducts();
  await shoppingCartB.clearProducts();
};

doShopping();
```

<em>AsyncStorage</em> 的键是全局的，所以给键加上<i>命名空间</i>通常是个好主意。这里的命名空间就是我们提供给这个存储抽象的键的前缀。使用命名空间可以防止这个存储的键和其他 <em>AsyncStorage</em> 键冲突。在本例中，命名空间通过构造函数的参数定义，键采用 <em>namespace:key</em> 格式。

可以用 [AsyncStorage.setItem](https://react-native-async-storage.github.io/async-storage/docs/api#setitem) 方法向存储中添加条目。方法的第一个参数是条目的键，第二个参数是它的值。值<i>必须是字符串</i>，所以非字符串的值要像我们那样用 <em>JSON.stringify</em> 方法序列化。[AsyncStorage.getItem](https://react-native-async-storage.github.io/async-storage/docs/api/#getitem) 方法可以从存储中读取条目，参数是条目的键，返回的 promise 兑现为该键的值。[AsyncStorage.removeItem](https://react-native-async-storage.github.io/async-storage/docs/api/#removeitem) 方法可以从存储中删除指定键的条目。

**注意：** [SecureStore](https://docs.expo.dev/versions/latest/sdk/securestore/) 是和 <em>AsyncStorage</em> 类似的持久化存储，但它会加密存储的数据。因此它更适合存储比较敏感的数据，比如用户的信用卡号。

<div class="tasks">

### 练习 10.13-10.14

#### 练习 10.13：登录表单的变更

当前的登录表单对提交的用户凭据没做什么处理。这个练习就来解决这个问题。首先阅读 rate-repository-api 服务器的[身份认证文档](https://github.com/fullstack-hy2020/rate-repository-api#-authentication)，在 Apollo Sandbox 中测试其中提供的查询和变更。如果数据库中没有任何用户，可以填充一些初始数据，说明见 README 的 [getting started](https://github.com/fullstack-hy2020/rate-repository-api#-getting-started) 部分。

弄清身份认证的工作方式后，在 <i>hooks</i> 目录中创建文件 *useSignIn.js*。在该文件中实现一个 <em>useSignIn</em> hook，它用 [useMutation](https://www.apollographql.com/docs/react/api/react/hooks/#usemutation) hook 发送 <em>authenticate</em> 变更。注意，<em>authenticate</em> 变更只有<i>一个</i>名为 <em>credentials</em> 的参数，类型是 <em>AuthenticateInput</em>。这个[输入类型](https://graphql.org/graphql-js/mutations-and-input-types)包含 <em>username</em> 和 <em>password</em> 字段。

这个 hook 的返回值应该是一个元组 <em>[signIn, result]</em>，其中 <em>result</em> 是 <em>useMutation</em> hook 返回的变更结果，<em>signIn</em> 是一个函数，它接收 <em>{ username, password }</em> 对象作为参数来执行变更。提示：不要把变更函数直接放进返回值，而是返回一个像这样调用变更函数的函数：

```javascript
const useSignIn = () => {
  const [mutate, result] = useMutation(/* mutation arguments */);

  const signIn = async ({ username, password }) => {
    // call the mutate function here with the right arguments
  };

  return [signIn, result];
};
```

hook 实现好后，在 <em>SignIn</em> 组件的 <em>onSubmit</em> 回调中使用它，例如这样：

```javascript
const SignIn = () => {
  const [signIn] = useSignIn();

  const onSubmit = async (values) => {
    const { username, password } = values;

    try {
      const { data } = await signIn({ username, password });
      console.log(data);
    } catch (e) {
      console.log(e);
    }
  };

  // ...
};
```

当你能在提交登录表单后打印出用户的 <i>authenticate</i> 变更结果时，这个练习就完成了。变更结果应该包含用户的访问 token。

#### 练习 10.14：存储访问 token，第 1 步

现在能拿到访问 token 了，需要把它存起来。在 <i>utils</i> 目录中创建文件 <i>authStorage.js</i>，内容如下：

```javascript
import AsyncStorage from '@react-native-async-storage/async-storage';

class AuthStorage {
  constructor(namespace = 'auth') {
    this.namespace = namespace;
  }

  getAccessToken() {
    // Get the access token for the storage
  }

  setAccessToken(accessToken) {
    // Add the access token to the storage
  }

  removeAccessToken() {
    // Remove the access token from the storage
  }
}

export default AuthStorage;
```

接下来实现方法 <em>AuthStorage.getAccessToken</em>、<em>AuthStorage.setAccessToken</em> 和 <em>AuthStorage.removeAccessToken</em>。像前面的例子那样，用 <em>namespace</em> 变量给键加上命名空间。

</div>

### 增强 Apollo Client 的请求

存储用户访问 token 的存储已经实现，是时候用起来了。在 <em>App</em> 组件中初始化存储：

```javascript
import { NativeRouter } from 'react-router-native';
import { ApolloProvider } from '@apollo/client/react';

import Main from './src/components/Main';
import createApolloClient from './src/utils/apolloClient';
import AuthStorage from './src/utils/authStorage'; // highlight-line

const authStorage = new AuthStorage(); // highlight-line
const apolloClient = createApolloClient(authStorage); // highlight-line

const App = () => {
  return (
    <NativeRouter>
      <ApolloProvider client={apolloClient}>
        <Main />
      </ApolloProvider>
    </NativeRouter>
  );
};

export default App;
```

我们还把存储实例作为参数传给了 <em>createApolloClient</em> 函数。这是因为接下来要在每个请求中把访问 token 发给 Apollo Server。Apollo Server 期望访问 token 以 <i>Bearer <ACCESS_TOKEN></i> 的格式放在 <i>Authorization</i> 请求头中。可以用 [setContext](https://www.apollographql.com/docs/react/api/link/apollo-link-context) 函数增强 Apollo Client 的请求。修改 <i>apolloClient.js</i> 文件中的 <em>createApolloClient</em> 函数，把访问 token 发给 Apollo Server：

```javascript
import { ApolloClient, InMemoryCache, createHttpLink } from '@apollo/client';
import Constants from 'expo-constants';
import { setContext } from '@apollo/client/link/context'; // highlight-line

// You might need to change this depending on how you have configured the Apollo Server's URI
const { apolloUri } = Constants.expoConfig.extra;

const httpLink = createHttpLink({
  uri: apolloUri,
});

// highlight-start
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
    cache: new InMemoryCache(),
  });
};
// highlight-end

export default createApolloClient;
```

### 用 React Context 做依赖注入

登录这道拼图的最后一块，是把存储集成到 <em>useSignIn</em> hook 中。为此，hook 必须能访问我们在 <em>App</em> 组件中初始化的 token 存储实例。React [Context](https://react.dev/learn/passing-data-deeply-with-context) 正是这项工作需要的工具。在 <i>src</i> 目录中创建 <i>contexts</i> 目录，在其中创建文件 <i>AuthStorageContext.js</i>，内容如下：

```javascript
import { createContext } from 'react';

const AuthStorageContext = createContext();

export default AuthStorageContext;
```

现在可以用 <em>AuthStorageContext.Provider</em> 把存储实例提供给上下文的后代组件。把它添加到 <em>App</em> 组件中：

```javascript
import { NativeRouter } from 'react-router-native';
import { ApolloProvider } from '@apollo/client/react';

import Main from './src/components/Main';
import createApolloClient from './src/utils/apolloClient';
import AuthStorage from './src/utils/authStorage';
import AuthStorageContext from './src/contexts/AuthStorageContext'; // highlight-line

const authStorage = new AuthStorage();
const apolloClient = createApolloClient(authStorage);

const App = () => {
  return (
    <NativeRouter>
      <ApolloProvider client={apolloClient}>
        <AuthStorageContext.Provider value={authStorage}> // highlight-line
          <Main />
        </AuthStorageContext.Provider> // highlight-line
      </ApolloProvider>
    </NativeRouter>
  );
};

export default App;
```

现在就可以像这样用 React 的 [useContext](https://react.dev/reference/react/useContext) hook 在 <em>useSignIn</em> hook 中访问存储实例了：

```javascript
// ...
import { useContext } from 'react'; // highlight-line

import AuthStorageContext from '../contexts/AuthStorageContext'; //highlight-line

const useSignIn = () => {
  const authStorage = useContext(AuthStorageContext); //highlight-line
  // ...
};
```

注意，只有当 <em>useContext</em> hook 用在 [Context.Provider](https://react.dev/reference/react/createContext#provider) 组件的<i>后代</i>组件中时，才能用它访问到上下文的值。

用 <em>useContext(AuthStorageContext)</em> 访问 <em>AuthStorage</em> 实例相当啰嗦，还暴露了实现细节。我们改进一下，在 <i>hooks</i> 目录的 <i>useAuthStorage.js</i> 文件中实现一个 <em>useAuthStorage</em> hook：

```javascript
import { useContext } from 'react';
import AuthStorageContext from '../contexts/AuthStorageContext';

const useAuthStorage = () => {
  return useContext(AuthStorageContext);
};

export default useAuthStorage;
```

这个 hook 的实现相当简单，但它提高了使用它的 hook 和组件的可读性和可维护性。可以用它像这样重构 <em>useSignIn</em> hook：

```javascript
// ...
import useAuthStorage from '../hooks/useAuthStorage'; // highlight-line

const useSignIn = () => {
  const authStorage = useAuthStorage(); //highlight-line
  // ...
};
```

能够向组件的后代提供数据，这为 React Context 打开了大量使用场景，就像我们在第 6 部分[最后一章](https://fullstackopen.com/en/part6/react_query_use_reducer_and_the_context)看到的那样。

想进一步了解这些使用场景，可以阅读 Kent C. Dodds 富有启发性的文章 [How to use React Context effectively](https://kentcdodds.com/blog/how-to-use-react-context-effectively)，了解如何把 [useReducer](https://react.dev/reference/react/useReducer) hook 和上下文结合起来实现状态管理。在接下来的练习里，你也许能用上这些知识。

<div class="tasks">

### 练习 10.15-10.16

#### 练习 10.15：存储访问 token，第 2 步

改进 <em>useSignIn</em> hook，让它保存从 <i>authenticate</i> 变更取得的用户访问 token。hook 的返回值不应改变。对 <em>SignIn</em> 组件唯一要做的修改是：登录成功后把用户重定向到已评价仓库列表视图。可以用 [useNavigate](https://reactrouter.com/api/hooks/useNavigate) hook 实现。

执行完 <i>authenticate</i> 变更并把用户访问 token 存入存储后，应该重置 Apollo Client 的 store。这会清空 Apollo Client 的缓存，并重新执行所有活跃的查询。可以用 Apollo Client 的 [resetStore](https://www.apollographql.com/docs/react/api/core/ApolloClient#resetstore) 方法来做。在 <em>useSignIn</em> hook 中可以用 [useApolloClient](https://www.apollographql.com/docs/react/api/react/hooks/#useapolloclient) hook 访问 Apollo Client。注意，执行顺序至关重要，应该如下：

```javascript
const { data } = await mutate(/* options */);
await authStorage.setAccessToken(/* access token from the data */);
apolloClient.resetStore();
```

#### 练习 10.16：退出登录

完成登录功能的最后一步是实现退出登录功能。<em>me</em> 查询可以用来查看已认证用户的信息。如果查询结果是 <em>null</em>，说明用户未认证。打开 Apollo Sandbox，运行下面的查询：

```javascript
{
  me {
    id
    username
  }
}
```

你很可能得到 <em>null</em> 结果。这是因为 Apollo Sandbox 没有经过认证，也就是说它发请求时没有带上有效的访问 token。复习[身份认证文档](https://github.com/fullstack-hy2020/rate-repository-api#-authentication)，用 <em>authenticate</em> 变更取得访问 token，按文档说明把它用在 *Authorization* 请求头中。现在再次运行 <em>me</em> 查询，应该能看到已认证用户的信息了。

打开 <i>AppBar.jsx</i> 文件中的 <em>AppBar</em> 组件，那里目前有「Repositories」和「Sign in」两个标签。修改标签：如果用户已登录，显示「Sign out」标签，否则显示「Sign in」标签。可以用 [useQuery](https://www.apollographql.com/docs/react/api/react/hooks/#usequery) hook 执行 <em>me</em> 查询来实现。

按「Sign out」标签应该从存储中删除用户的访问 token，并用 [resetStore](https://www.apollographql.com/docs/react/api/core/ApolloClient#resetstore) 方法重置 Apollo Client 的 store。调用 <em>resetStore</em> 方法应该会自动重新执行所有活跃的查询，也就是说 <em>me</em> 查询会重新执行。注意，执行顺序至关重要：必须<i>先</i>从存储中删除访问 token，再重置 Apollo Client 的 store。

这是本节的最后一个练习。是时候把代码推送到 GitHub，并在[练习提交系统](https://studies.cs.helsinki.fi/stats/courses/fs-react-native-2020)中标记所有已完成的练习了。注意，本节的练习应该提交到练习提交系统的第 3 部分。
</div>

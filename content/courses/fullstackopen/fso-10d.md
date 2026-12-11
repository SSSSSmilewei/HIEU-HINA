> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

现在我们已经为我们的项目建立了一个良好的基础，是时候开始扩展它了。在这一节中，你可以把你到目前为止获得的所有React Native知识运用起来。在扩展我们的应用的同时，我们将涵盖一些新的领域，如测试，和额外的资源。

### Testing React Native applications

要开始测试任何类型的代码，我们首先需要的是一个测试框架，我们可以用它来运行一组测试案例并检查其结果。对于测试JavaScript应用，[Jest](https://jestjs.io/)是这种测试框架的一个流行的候选人。对于用Jest测试基于Expo的React Native应用，Expo以[jest-expo](https://github.com/expo/expo/tree/master/packages/jest-expo)预设的形式提供了一套Jest配置。为了在Jest的测试文件中使用ESLint，我们还需要ESLint的[eslint-plugin-jest](https://www.npmjs.com/package/eslint-plugin-jest)插件。让我们开始安装这些软件包。

```shell
npm install --save-dev jest jest-expo eslint-plugin-jest
```

为了在Jest中使用jest-expo预设，我们需要在<i>package.json</i>文件中加入以下Jest配置，同时加入<i>test</i>脚本。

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

<em>transform</em>选项告诉Jest用[Babel](https://babeljs.io/)编译器来转换<i>.js</i>和<i>.jsx</i>文件。<em>transformIgnorePatterns</em>选项用于在转换文件时忽略<i>node_modules</i>目录中的某些目录。这个Jest配置与Expo's [document](https://docs.expo.dev/develop/unit-testing/)中提出的配置几乎相同。

为了在ESLint中使用eslint-plugin-jest插件，我们需要把它包含在<i>.eslintrc</i>文件的插件和扩展数组中。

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

要看到这个设置是有效的，在<i>src</i>目录下创建一个目录<i>\_\_tests\_</i>，并在创建的目录下创建一个文件<i>example.js</i>。在该文件中，添加这个简单的测试。

```javascript
describe('Example', () => {
  it('works', () => {
    expect(1).toBe(1);
  });
});
```

现在，让我们通过运行<em>npm test</em>来运行我们的测试实例。该命令的输出应该表明，位于<i>src/_\_tests\_/example.js</i>文件中的测试已经通过。

### Organizing tests

在一个单一的<i>\__tests\_</i>目录中组织测试文件是组织测试的一种方法。当选择这种方法时，建议把测试文件放在其相应的子目录中，就像代码本身一样。这意味着，例如与组件相关的测试放在<i>components</i>目录下，与实用程序相关的测试放在<i>utils</i>目录下，等等。这将导致以下的结构。

```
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

另一种方法是在实现附近组织测试。这意味着，例如，包含<em>AppBar</em>组件测试的测试文件与该组件的代码在同一目录下。这将导致以下的结构。

```
src/
  components/
    AppBar/
      AppBar.test.jsx
      index.jsx
    ...
  ...
```

在这个例子中，组件的代码在<i>index.jsx</i>文件中，测试在<i>AppBar.test.jsx</i>文件中。注意，为了让Jest找到你的测试文件，你必须把它们放到<i>\__tests\_</i>目录下，使用<i>.test</i>或<i>.spec</i>后缀，或者[手动配置](https://jestjs.io/docs/en/configuration#testmatch-arraystring)全局模式。

### Testing components

现在我们已经成功地设置了Jest并运行了一个非常简单的测试，现在是时候了解如何测试组件了。正如我们所知，测试组件需要一种方法来序列化一个组件的渲染输出，并模拟发射不同类型的事件，如按下按钮。为了这些目的，有一个[测试库](https://testing-library.com/docs/intro)系列，它提供了用于测试不同平台上的用户界面组件的库。所有这些库都共享类似的API，用于以用户为中心的方式测试用户界面组件。

在[第五章节](https://fullstackopen.com/en/part5/testing_react_apps)中，我们熟悉了这些库中的一个，即[React Testing Library](https://testing-library.com/docs/react-testing-library/intro)。不幸的是，这个库只适用于测试React网络应用。幸运的是，这个库存在一个与React Native对应的库，那就是[React Native Testing Library](https://callstack.github.io/react-native-testing-library/)。这就是我们在测试React Native应用的组件时要使用的库。好消息是，这些库共享一个非常相似的API，所以没有太多的新概念需要学习。除了React Native测试库，我们还需要一组React Native特定的Jest匹配器，如<em>toHaveTextContent</em>和<em>toHaveProp</em>。这些匹配器由[jest-native](https://github.com/testing-library/jest-native)库提供。在进入细节之前，让我们先安装这些包。

```shell
npm install --save-dev react-test-renderer@17.0.1 @testing-library/react-native @testing-library/jest-native
```

**NB:** 如果你面临同行的依赖问题，请确保react-test-renderer的版本与上述<em>npm install</em>命令中的项目的React版本相匹配。你可以通过运行<em>npm list react --depth=0</em>检查React版本。

如果安装失败是由于对等延迟问题，请使用<em>--legacy-peer-deps</em>标志与<em>npm install</em>命令再次尝试。

为了能够使用这些匹配器，我们需要扩展Jest的<em>expect</em>对象。这可以通过使用一个全局设置文件来完成。在你项目的根目录下创建一个文件<i>setupTests.js</i>，也就是<i>package.json</i>文件所在的同一目录。在该文件中添加以下一行。

```javascript
import '@testing-library/jest-native/extend-expect';
```

接下来，在<i>package.json</i>文件中把这个文件配置为Jest's配置的设置文件（注意，路径中的<em><rootDir></em>是故意的，不需要替换）。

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

React Native测试库的主要概念是[query](https://callstack.github.io/react-native-testing-library/docs/api/queries)和[firing events](https://callstack.github.io/react-native-testing-library/docs/api#fireevent)。查询是用来从使用[render](https://callstack.github.io/react-native-testing-library/docs/api#render)函数渲染的组件中提取一组节点的。查询在测试中非常有用，例如，我们希望一些文本，如仓库的名称，能出现在渲染的组件中。下面是一个例子，如何使用[ByText](https://callstack.github.io/react-native-testing-library/docs/api/queries/#bytext)查询来检查组件的<em>Text</em>元素是否有正确的文本内容。

```javascript
import { Text, View } from 'react-native';
import { render } from '@testing-library/react-native';

const Greeting = ({ name }) => {
  return (
    <View>
      <Text>Hello {name}!</Text>
    </View>
  );
};

describe('Greeting', () => {
  it('renders a greeting message based on the name prop', () => {
    const { debug, getByText } = render(<Greeting name="Kalle" />);

    debug();

    expect(getByText('Hello Kalle!')).toBeDefined();
  });
});
```

React Native Testing Library's documentation有一些关于[如何查询不同种类的元素](https://callstack.github.io/react-native-testing-library/docs/guides/how-to-query)的好提示。另一个值得阅读的指南是Kent C. Dodds的文章[Making your UI tests resilient to change](https://kentcdodds.com/blog/making-your-ui-tests-resilient-to-change)。

<em>render</em>函数返回查询和额外的辅助工具，例如<em>debug</em>函数。[debug](https://callstack.github.io/react-native-testing-library/docs/api#debug)函数以用户友好的格式打印出渲染的React树。如果你不确定<em>render</em>函数所渲染的React树是什么样子的，可以使用它。我们通过使用<em>getByText</em>函数获得包含某些文本的<em>Text</em>节点。关于所有可用的查询，请查看React Native Testing Library's [document](https://callstack.github.io/react-native-testing-library/docs/api/queries)。<em>toHaveTextContent</em>匹配器用于断定节点的文本内容是正确的。可用的React Native特定匹配器的完整列表可以在jest-native库的[文档](https://github.com/testing-library/jest-native#matchers)中找到。Jest's [document](https://jestjs.io/docs/en/expect) 包含了所有通用的Jest匹配器。

第二个非常重要的React Native测试库概念是发射事件。我们可以通过使用[fireEvent](https://callstack.github.io/react-native-testing-library/docs/api#fireevent)对象的方法在所提供的节点中触发一个事件。这对于在文本字段中输入文本或按下按钮是很有用的。下面是一个如何测试提交一个简单表单的例子。

```javascript
import { useState } from 'react';
import { Text, TextInput, Pressable, View } from 'react-native';
import { render, fireEvent } from '@testing-library/react-native';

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
    const { getByPlaceholderText, getByText } = render(<Form onSubmit={onSubmit} />);

    fireEvent.changeText(getByPlaceholderText('Username'), 'kalle');
    fireEvent.changeText(getByPlaceholderText('Password'), 'password');
    fireEvent.press(getByText('Submit'));

    expect(onSubmit).toHaveBeenCalledTimes(1);

    // onSubmit.mock.calls[0][0] contains the first argument of the first call
    expect(onSubmit.mock.calls[0][0]).toEqual({
      username: 'kalle',
      password: 'password',
    });
  });
});
```

在这个测试中，我们要测试在使用<em>fireEvent.changeText</em>方法填充表单字段并使用<em>fireEvent.press</em>方法按下提交按钮后，<em>onSubmit</em>回调函数被正确调用。为了检查<em>onSubmit</em>函数是否被调用，以及使用哪些参数，我们可以使用一个[mock function](https://jestjs.io/docs/en/mock-function-api)。模拟函数是具有预编程行为的函数，例如一个特定的返回值。此外，我们还可以为模拟函数创建期望值，如 "期望模拟函数被调用一次"。可用期望的完整列表可以在Jest's [expect documentation](https://jestjs.io/docs/en/expect)中找到。

在进一步进入测试React Native应用的世界之前，通过在我们之前创建的<i>\__tests\_</i>目录中添加一个测试文件来玩玩这些例子。

### Handling dependencies in tests

前面例子中的组件很容易测试，因为它们或多或少都是<i>纯</i>的。纯粹的组件不依赖于<i>副作用</i>，如网络请求或使用一些本地API，如AsyncStorage。<em>Form</em>组件比<em>Greeting</em>组件更不纯粹，因为它的状态变化可以被算作一个副作用。尽管如此，测试它并不难。

接下来，让我们看一下测试有副作用的组件的策略。让我们从我们的应用中挑选<em>RepositoryList</em>组件作为例子。目前，该组件有一个副作用，即用于获取审查过的存储库的GraphQL查询。目前<em>RepositoryList</em>组件的实现看起来是这样的。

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

唯一的副作用是使用<em>useRepositories</em>钩子，它发送了一个GraphQL查询。有几种方法可以测试这个组件。一种方法是按照Apollo客户端的[文档](https://www.apollographql.com/docs/react/development-testing/testing/)中的指示模拟Apollo客户端的响应。一个更简单的方法是假设<em>useRepositories</em>钩子按预期工作（最好是通过测试），并将组件的 "纯 "代码提取到另一个组件中，如<em>RepositoryListContainer</em>组件。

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

现在，<em>RepositoryList</em>组件只包含副作用，它的实现也很简单。我们可以测试<em>RepositoryListContainer</em>组件，通过<em>repositories</em>prop向它提供分页的仓库数据，并检查渲染的内容是否有正确的信息。

<div class="tasks">

### Exercises 10.17. - 10.18.

#### Exercise 10.17: testing the reviewed repositories list

实现一个测试，确保<em>RepositoryListContainer</em>组件正确渲染版本库的名称、描述、语言、fork数、stargazers数、平均评分和评论数。实现这个测试的一个方法是为包裹单个版本库信息的元素添加一个[testID](https://reactnative.dev/docs/view#testid)prop。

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

一旦添加了<em>testID</em>prop，你可以使用[getAllByTestId](https://callstack.github.io/react-native-testing-library/docs/api/queries#getallby)查询来获得这些元素。

```javascript
const repositoryItems = getAllByTestId('repositoryItem');
const [firstRepositoryItem, secondRepositoryItem] = repositoryItems;

// expect something from the the first and the second repository item
```

有了这些元素，你可以使用[toHaveTextContent](https://github.com/testing-library/jest-native#tohavetextcontent)匹配器来检查一个元素是否有某些文本内容。你可能还会发现[在元素内查询](https://testing-library.com/docs/dom-testing-library/api-within/)指南很有用。如果你不确定正在渲染的内容，使用[debug](https://callstack.github.io/react-native-testing-library/docs/api#debug)函数来查看序列化的渲染结果。

将此作为你测试的基础。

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

你可以把测试文件放在你喜欢的地方。然而，建议遵循前面介绍的组织测试文件的方法之一。使用<em>repositories</em>变量作为测试的仓库数据。应该不需要改变该变量的值。注意，版本库数据包含两个版本库，这意味着你需要检查两个版本库的信息是否存在。

#### Exercise 10.18: testing the sign in form

执行一个测试，确保填写登录表的用户名和密码字段并按下提交按钮后，<i>将调用</i><em>onSubmit</em>处理程序，<i>正确的参数</i>。处理程序的<i>第一个参数</i>应该是一个代表表单值的对象。你可以忽略该函数的其他参数。记住，[fireEvent](https://callstack.github.io/react-native-testing-library/docs/api#fireevent)方法可用于触发事件，[mock function](https://jestjs.io/docs/en/mock-function-api)可用于检查<em>onSubmit</em>处理器是否被调用。

你不需要测试任何Apollo客户端或AsyncStorage相关的代码，这些代码在<em>useSignIn</em>钩子中。就像之前的练习一样，将纯代码提取到它自己的组件中，并在测试中进行测试。

注意，Formik的表单提交是<i>异步的</i>，所以期望<em>onSubmit</em>函数在按下提交按钮后立即被调用是不行的。你可以通过使用<em>async</em>关键字使测试函数成为异步函数并使用React Native测试库的[waitFor](https://callstack.github.io/react-native-testing-library/docs/api#waitfor)辅助函数来解决这个问题。<em>waitFor</em>函数可以用来等待预期通过。如果预期在一定时间内没有通过，该函数将抛出一个错误。下面是一个关于如何使用它的粗略例子。

```javascript
import { render, fireEvent, waitFor } from '@testing-library/react-native';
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

### Extending our application

现在是时候把我们到目前为止所学到的东西都用好，开始扩展我们的应用了。我们的应用仍然缺乏一些重要的功能，如审查一个仓库和注册一个用户。接下来的练习将集中在这些基本功能上。

<div class="tasks">

### Exercises 10.19. - 10.24.

#### Exercise 10.19: the single repository view

为单个仓库实现一个视图，其中包含与审查仓库列表中相同的仓库信息，但也有一个在GitHub中打开仓库的按钮。重用<em>RepositoryList</em>组件中使用的<em>RepositoryItem</em>组件并显示GitHub仓库按钮是个好主意，例如基于一个布尔prop。

仓库的URL在GraphQL模式中的<em>url</em>类型的<em>Repository</em>字段中。你可以用<em>repository</em>查询从Apollo服务器获取一个单一的仓库。该查询有一个参数，就是仓库的id。下面是一个<em>repository</em>查询的简单例子。

```javascript
{
  repository(id: "jaredpalmer.formik") {
    id
    fullName
    url
  }
}
```

一如既往，在你的应用中使用你的查询之前，先在Apollo沙盒中测试你的查询。如果你不确定GraphQL模式或哪些是可用的查询，请看一下操作编辑器旁边的文档。如果你在使用id作为查询中的变量时遇到困难，花点时间研究一下Apollo客户端's [document](https://www.apollographql.com/docs/react/data/queries/) 关于查询的内容。

要学习如何在浏览器中打开一个URL，请阅读Expo's [Linking API documentation](https://docs.expo.dev/versions/latest/sdk/linking/)。在实现GitHub中打开仓库的按钮时，你会需要这个功能。提示：[Linking.openURL](https://docs.expo.dev/versions/latest/sdk/linking/#linkingopenurlurl)方法会派上用场。

视图应该有自己的路由。最好是在路由的路径中定义仓库的id作为路径参数，你可以通过使用[useParams](https://reactrouter.com/api/hooks/useParams)钩子来访问它。用户应该能够通过点击审查过的版本库列表中的版本库来访问该视图。你可以通过例如在<em>RepositoryList</em>组件中用[Pressable](https://reactnative.dev/docs/pressable)组件包装<em>RepositoryItem</em>，并使用<em>navigate</em>函数在<em>onPress</em>事件处理器中改变路线来实现。你可以用[useNavigate](https://reactrouter.com/api/components/Navigate)钩子访问<em>navigate</em>函数。

单一仓库视图的最终版本应该是这样的。

![Application preview](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/13.jpg)

#### Exercise 10.20: repository's review list

现在我们有了一个单一仓库的视图，让我们在这里显示仓库的评论。仓库的评论在 GraphQL 模式中的 <em>reviews</em> 类型的 <em>Repository</em> 字段中。<em>reviews</em> 是一个类似于 <em>repositories</em> 查询中的分页列表。下面是一个获取存储库评论的例子。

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

Review's <em>text</em>字段包含文本评论，<em>rating</em>字段是0-100之间的数字评分，<em>createdAt</em>是创建评论的日期。评论的<em>user</em>字段包含评论者的信息，它的类型是<em>User</em>。

我们想把评论显示为一个可滚动的列表，这使得[FlatList](https://reactnative.dev/docs/flatlist)成为一个合适的组件来完成这项工作。为了在列表的顶部显示前一个练习''版本库的信息，你可以使用<em>FlatList</em>组件[ListHeaderComponent](https://reactnative.dev/docs/flatlist#listheadercomponent)prop。你可以使用[ItemSeparatorComponent](https://reactnative.dev/docs/flatlist#itemseparatorcomponent)来在项目之间添加一些空间，就像在<em>RepositoryList</em>组件中一样。这里's一个结构的例子。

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

最终版本的版本库的评论列表应该是这样的。

![Application preview](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/14.jpg)

评审员用户名下的日期是评审的创建日期，在<em>Review</em>类型的<em>createdAt</em>字段中。日期格式应该是用户友好的，如<i>date.month.year</i>。例如，你可以安装[date-fns](https://date-fns.org/)库并使用[format](https://date-fns.org/v2.28.0/docs/format)函数来格式化创建日期。

评级''的容器的圆形可以通过<em>borderRadius</em>样式属性来实现。你可以通过固定容器的<em>width</em>和<em>height</em>样式属性，并将border-radius设置为<em>width / 2</em>，使其成为圆形。

#### Exercise 10.21: the review form

使用Formik实现一个用于创建评论的表单。该表单应该有四个字：仓库所有者的GitHub用户名（例如 "jaredpalmer"）、仓库的名称（例如 "formik"）、数字评分和文本评论。使用Yup模式验证这些字段，使其包含以下验证。

- 存储库所有者的用户名是一个必要的字符串

- 仓库的名称是一个必要的字符串

- 评价是0到100之间的必要数字

- 评论是一个可选的字符串

探索 Yup's [document](https://github.com/jquense/yup#yup) 以找到合适的验证器。在验证器中使用合理的错误信息。验证信息可以被定义为验证器方法的<em>message</em>参数。你可以通过使用<em>TextInput</em>组件的[multiline](https://reactnative.dev/docs/textinput#multiline)prop使审查字段扩展到多行。

你可以使用<em>createReview</em>改变创建一个评论。在Apollo沙盒中检查这个改变的参数。你可以使用[useMutation](https://www.apollographql.com/docs/react/api/react/hooks/#usemutation)钩子来发送一个改变到Apollo服务器。

在一个成功的<em>createReview</em>改变之后，将用户重定向到你在前面练习中实现的版本库的视图。这可以在你使用[useNavigate](https://reactrouter.com/api/components/Navigate)钩子获得<em>navigate</em>函数后完成。创建的审查有一个<em>repositoryId</em>字段，你可以用它来构建路由's路径。

为了防止在单一版本库视图中通过<em>repository</em>查询获得缓存数据，在查询中使用_cache-and-network_ [fetch policy](https://www.apollographql.com/docs/react/data/queries/#setting-a-fetch-policy)。它可以像这样与<em>useQuery</em>钩子一起使用。

```javascript
useQuery(GET_REPOSITORY, {
  fetchPolicy: 'cache-and-network',
  // Other options
});
```

注意，只有<i>一个现有的公共 GitHub 仓库</i>可以被审查，而且一个用户只能审查同一个仓库<i>一次</i>。你不需要处理这些错误情况，但错误的有效载荷包括这些错误的具体代码和信息。你可以通过审查你自己的一个公共仓库或任何其他公共仓库来尝试你的实现。

评审表应该可以通过应用栏访问。在应用栏中创建一个标签 "创建评论"。这个标签应该只对已经登录的用户可见。你还需要为审查表定义一个路径。

最终版本的评论表应该是这样的。

![Application preview](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/15.jpg)

这张截图是在无效的表单提交后拍摄的，以展示表单在无效状态下的样子。

#### Exercise 10.22: the sign up form

使用Formik实现一个注册用户的表单。这个表单应该有三个字：用户名、密码和密码确认。使用Yup模式验证该表单，使其包含以下验证。

- 用户名是一个长度在1到30之间的必填字符串

- 密码是一个必需的字符串，长度在5到50之间

- 密码确认与密码相符

密码确认字段的验证可能有点棘手，但它可以通过使用[oneOf](https://github.com/jquense/yup#schemaoneofarrayofvalues-arrayany-message-string--function-schema-alias-equals)和[ref](https://github.com/jquense/yup#refpath-string-options--contextprefix-string--ref)方法来完成，就像在[本期](https://github.com/jaredpalmer/formik/issues/90#issuecomment-354873201)中建议的那样。

你可以通过使用<em>createUser</em>改变来创建一个新用户。通过探索Apollo沙盒中的文档来了解这个改变是如何工作的。在<em>createUser</em>改变成功后，通过使用<em>useSignIn</em>钩子将创建的用户签入，就像我们在签入表格中做的那样。在用户登录后，将用户重定向到已审查的存储库列表视图。

用户应该能够通过应用栏按下 "注册 "标签来访问注册表。这个标签应该只对未登录的用户可见。

最终版本的注册表应该如下所示：

![Application preview](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/16.jpg)

这张截图是在无效的表格提交后拍摄的，以渲染表格在无效状态下的样子。

#### Exercise 10.23: sorting the reviewed repositories list

目前，在已审查的软件库列表中，软件库是按照软件库的首次审查日期排序的。实现一个允许用户选择原则的功能，这个原则是用来排序存储库的。可用的排序原则应该是。

- 最新资料库。有最新的第一次审查的仓库在列表的顶部。这是目前的行为，应该是默认的原则。

- 评分最高的软件库。具有<i>最高</i>平均评分的版本库在列表的顶部。

- 评分最低的软件库。具有<i>最低</i>平均评分的仓库在列表的顶部。

用于获取已审核的软件库的<em>repositories</em>查询有一个参数叫<em>orderBy</em>，你可以用它来定义排序原则。该参数有两个允许的值。CREATED\_AT（按版本库第一次评论的日期排序）和RATING\_AVERAGE，（按版本库的平均评分排序）。该查询还有一个参数叫<em>orderDirection</em>，可以用来改变排序方向。该参数有两个允许的值。<em>ASC</em>（升序，最小值在前）和<em>DESC</em>（降序，最大值在前）。

选定的排序原则状态可以通过React's [useState](https://reactjs.org/docs/hooks-reference.html#usestate)钩子来维护。在<em>repositories</em>查询中使用的变量可以作为一个参数给到<em>useRepositories</em>钩子。

你可以使用例如[@react-native-picker/picker](https://docs.expo.io/versions/latest/sdk/picker/)库，或者[React Native Paper](https://callstack.github.io/react-native-paper/)库的[Menu](https://callstack.github.io/react-native-paper/menu.html)组件来实现排序原则'的选择。你可以使用<em>FlatList</em>组件的[ListHeaderComponent](https://reactnative.dev/docs/flatlist#listheadercomponent)prop来为列表提供一个包含选择组件的头。

该功能的最终版本，取决于使用的选择组件，应该是这样的。

![Application preview](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/17.jpg)

#### Exercise 10.24: filtering the reviewed repositories list

Apollo服务器允许使用版本库的名称或所有者的用户名来过滤版本库。这可以通过<em>repositories</em>查询中的<em>searchKeyword</em>参数来完成。下面是一个如何在查询中使用该参数的例子。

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

实现一个基于关键字过滤已审查的存储库列表的功能。用户应该能够在文本输入中键入一个关键词，并且在用户键入时对列表进行过滤。你可以使用一个简单的<em>TextInput</em>组件或更高级的东西，如React Native Paper's [Searchbar](https://callstack.github.io/react-native-paper/searchbar.html) 组件作为文本输入。把文本输入组件放在<em>FlatList</em>组件的头里。

为了避免在用户快速输入关键词时出现大量不必要的请求，只在短暂的延迟后挑选最新的输入。这种技术通常被称为[debouncing](https://lodash.com/docs/4.17.15#debounce)。[use-debounce](https://www.npmjs.com/package/use-debounce)库是一个方便的钩子，用于调试一个状态变量。使用它时要有一个合理的延迟时间，比如500毫秒。通过使用<em>useState</em>钩子来存储文本输入的值，并将去弹的值作为<em>searchKeyword</em>参数的值传递给查询。

你可能面临一个问题，即文本输入组件在每次击键后都会失去焦点。这是因为由<em>ListHeaderComponent</em>prop提供的内容不断地被取消。这可以通过将渲染<em>FlatList</em>组件的组件变成一个类组件，并将标题的渲染功能定义为一个类属性来解决，就像这样。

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

最终版本的过滤功能应该是这样的。

![Application preview](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/18.jpg)

</div>

### Cursor-based pagination

当API从某个集合中返回一个有序的项目列表时，它通常会返回整个项目集的一个子集，以减少所需的带宽，并降低客户端应用的内存使用。所需的项目子集可以被参数化，这样客户端就可以请求例如列表中某个索引后的前20个项目。这种技术通常被称为<i>分页</i>。当项目可以在由<i>游标</i>定义的某个项目之后被请求时，我们谈论的就是<i>基于游标的分页</i>。

所以游标只是一个有序列表中的项目的序列化渲染。让我们看一下由<em>repositories</em>查询返回的分页的存储库，使用以下查询。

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

<em>first</em>参数告诉API只返回前两个存储库。下面是一个查询结果的例子。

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

结果对象和参数的格式是基于[Relay's GraphQL Cursor Connections Specification](https://relay.dev/graphql/connections.htm)，它已经成为一个相当普遍的分页规范，并且已经被广泛采用，例如在[GitHub's GraphQL API](https://docs.github.com/en/graphql)。在结果对象中，我们有一个<em>edges</em>数组，包含有<em>node</em>和<em>cursor</em>属性的项目。正如我们所知，<em>node</em>包含存储库本身。另一方面，<em>cursor</em>是节点的一个Base64编码表示。在这种情况下，它包含版本库的ID和版本库的创建日期作为时间戳。这是我们所需要的信息，当他们按照版本库的创建时间排序时，就可以指向该项目。<em>pageInfo</em>包含诸如数组中第一个和最后一个项目的游标等信息。

假设我们想获得当前集合的最后一个项目之后的下一组项目，即 "zeit/swr "存储库的<i>后</i>。我们可以将查询的<em>after</em>参数设置为<em>endCursor</em>的值，像这样。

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

现在我们有了下两个项目，我们可以继续这样做，直到<em>hasNextPage</em>的值为<em>false</em>，意味着我们已经到达了列表的末端。要深入了解基于游标的分页，请阅读Shopify的文章[Pagination with Relative Cursors](https://shopify.engineering/pagination-relative-cursors)。它提供了关于实现本身和比传统的基于索引的分页更多的细节。

### Infinite scrolling

移动和桌面应用中的垂直滚动列表通常使用一种叫做<i>无限滚动</i>的技术实现。无限滚动的原理非常简单。

- 获取初始项目集

- 当用户到达最后一个项目时，获取最后一个项目之后的下一组项目

第二步重复进行，直到用户厌倦了滚动或超过了某种滚动限制。无限滚动 "这个名字是指列表似乎是无限的--用户可以一直滚动，新的项目不断出现在列表中。

让我们来看看在实践中如何使用Apollo客户端的<em>useQuery</em>钩。Apollo客户端在实现基于光标的分页方面有一个很好的[文档](https://www.apollographql.com/docs/react/pagination/cursor-based/)。让我们以审查过的仓库列表为例，实现无限滚动。

首先，我们需要知道用户何时到达了列表的末尾。幸运的是，<em>FlatList</em>组件有一个prop[onEndReached](https://reactnative.dev/docs/virtualizedlist#onendreached)，一旦用户滚动到列表的最后一项，它将调用所提供的函数。你可以使用[onEndReachedThreshold](https://reactnative.dev/docs/virtualizedlist#onendreachedthreshold)这个prop来改变<em>onEndReach</em>回调的早期调用。改变<em>RepositoryList</em>组件的<em>FlatList</em>组件，使其在达到列表的末端时调用一个函数。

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

试着滚动到审查过的存储库列表的末尾，你应该在日志中看到这个消息。

接下来，我们需要在列表到达终点时获取更多的软件库。这可以通过<em>useQuery</em>钩子提供的[fetchMore](https://www.apollographql.com/docs/react/pagination/core-api/#the-fetchmore-function)函数来实现。为了描述Apollo客户端，如何将缓存中现有的仓库与下一组仓库合并，我们可以使用[field policy](https://www.apollographql.com/docs/react/caching/cache-field-behavior/)。一般来说，字段策略可以用[read](https://www.apollographql.com/docs/react/caching/cache-field-behavior/#the-read-function)和[merge](https://www.apollographql.com/docs/react/caching/cache-field-behavior/#the-merge-function)函数来定制读写操作中的缓存行为。

让我们为<i>apolloClient.js</i>文件中的<em>repositories</em>查询添加一个字段策略。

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

如前所述，分页的结果对象和参数的格式是基于Relay的分页规范。幸运的是，Apollo客户端提供了一个预定义的字段策略，<em>relayStylePagination</em>，它可以在这种情况下使用。

接下来，让我们改变<em>useRepositories</em>钩子，使它返回一个装饰过的<em>fetchMore</em>函数，它用适当的参数调用实际的<em>fetchMore</em>函数，这样我们就可以获取下一组存储库了。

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

确保你的<em>pageInfo</em>和<em>cursor</em>字段在你的<em>repositories</em>查询中，如分页例子中所述。你还需要包括查询的<em>after</em>和<em>first</em>参数。

<em>handleFetchMore</em>函数将调用Apollo客户端的<em>fetchMore</em>函数，如果有更多的项目需要获取，这由<em>hasNextPage</em>属性决定。我们还想防止在获取过程中获取更多的项目。在这种情况下，<em>loading</em>将是<em>true</em>。在<em>fetchMore</em>函数中，我们为查询提供一个<em>after</em>变量，它接收最新的<em>endCursor</em>值。

最后一步是在<em>onEndReach</em>处理器中调用<em>fetchMore</em>函数。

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

在尝试无限滚动时，使用一个相对较小的<em>first</em>参数值，如8。这样你就不需要审查太多的存储库。你可能会面临这样一个问题：<em>onEndReach</em>处理程序在视图加载后被立即调用。这很可能是因为列表中的存储库太少了，以至于马上就到达了列表的末端。你可以通过增加<em>first</em>参数的值来解决这个问题。一旦你确信无限滚动是有效的，可以随意使用更大的<em>first</em>参数值。

<div class="tasks">

### Exercises 10.25.-10.27.

#### Exercise 10.25: infinite scrolling for the repository's reviews list

为版本库的评论列表实现无限滚动。<em>Repository</em>类型的<em>reviews</em>字段有<em>first</em>和<em>after</em>参数，类似于<em>repositories</em>查询。<em>ReviewConnection</em>类型也有<em>pageInfo</em>字段，就像<em>RepositoryConnection</em>类型。

这里有一个查询的例子。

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

缓存的字段策略可以和<em>存储库</em>查询类似。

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

就像审查过的存储库列表一样，当你尝试无限滚动时，使用一个相对较小的<em>first</em>参数值。你可能需要创建一些新的用户，用他们来创建一些新的评论，使评论列表足够长，以便滚动。将<em>first</em>参数的值设置得足够高，以便<em>onEndReach</em>处理程序不会在视图加载后立即被调用，但也要设置得足够低，以便你可以看到一旦你到达列表的末端，就会有更多的评论被取走。一旦一切按计划进行，你就可以为<em>first</em>参数使用一个更大的值。

#### Exercise 10.26: the user's reviews view

实现一个允许用户查看其评论的功能。一旦登录，用户应该能够通过按下应用栏中的 "我的评论 "标签来访问这个视图。在这个练习中，实现评论列表的无限滚动是<i>可选的</i>。以下是评论列表视图的大致样子。

![Application preview](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/20.jpg)

记住，你可以通过<em>me</em>查询从Apollo服务器获取认证用户。这个查询返回一个<em>User</em>类型，它有一个<em>reviews</em>字段。如果你已经在你的代码中实现了一个可重复使用的<em>me</em>查询，你可以定制这个查询，以便有条件地获取<em>reviews</em>字段。这可以使用GraphQL's [include](https://graphql.org/learn/queries/#directives)指令来完成。

比方说，当前的查询大致是以如下方式实现的。

```javascript
const GET_CURRENT_USER = gql`
  query {
    me {
      # user fields...
    }
  }
`;
```

你可以为查询提供一个<em>includeReviews</em>参数，并与<em>include</em>指令一起使用。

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
          cursor
        }
        pageInfo {
          # page info fields...
        }
      }
    }
  }
`;
```

<em>includeReviews</em>参数的默认值为<em>false</em>，因为我们不想造成额外的服务器开销，除非我们明确地想要获取认证用户的评论。<em>include</em>指令的原则很简单：如果<em>if</em>参数的值是<em>true</em>，就包括这个字段，否则就省略它。

#### Exercise 10.27: review actions

现在，用户可以看到他们的评论，让我们为评论添加一些操作。在评论列表的每个评论下，应该有两个按钮。一个按钮是用于查看评论的存储库。按下这个按钮，用户就可以进入前面练习中实现的单一仓库评论。另一个按钮是用来删除评论的。按下这个按钮就可以删除评论。下面是这些动作的大致样子。

![Application preview](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/21.jpg)

在按下删除按钮后，应该有一个确认提示。如果用户确认了删除，评论就被删除了。否则，删除会被丢弃。你可以使用[警报](https://reactnative.dev/docs/alert)模块来实现确认。注意，调用<em>Alert.alert</em>方法将不会在Expo网页预览中打开任何窗口。使用Expo移动应用或模拟器来查看警报窗口的样子。

这是用户按下删除按钮后应该弹出的确认提示。

![Application preview](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/22.jpg)

你可以使用<em>deleteReview</em>改变来删除一个评论。这个改变有一个参数，就是要删除的评论的ID。在执行了改变之后，更新评论列表's 查询的最简单的方法是调用 [refetch](https://www.apollographql.com/docs/react/data/queries/#refetching) 函数。

这是本节的最后一个练习。现在是时候把你的代码推送到GitHub，并把你所有完成的练习标记到[练习提交系统](https://fullstackopen.com/zh/new-platform/)。请注意，本节的练习应提交给练习提交系统中的第4章节。

</div>

### Additional resources

随着我们越来越接近这部分的结束，让我们花点时间看看一些额外的React Native相关资源。[Awesome React Native](https://github.com/jondot/awesome-react-native)是一个非常全面的React Native资源的策划列表，如库、教程和文章。因为这个列表非常长，让我们仔细看看其中的几个亮点吧

#### React Native Paper

> Paper是React Native可定制和可生产的组件的集合，遵循谷歌的Material Design准则。

[React Native Paper](https://callstack.github.io/react-native-paper/)对于React Native来说就像[Material-UI](https://material-ui.com/)对于React网络应用一样。它提供了广泛的高质量UI组件，支持[自定义主题](https://callstack.github.io/react-native-paper/theming.html)和相当简单的[设置](https://callstack.github.io/react-native-paper/getting-started.html)，用于基于世博会的React Native应用。

#### Styled-components

>利用标记的模板字面（最近添加到JavaScript中）和CSS的力量，风格化组件允许你编写实际的CSS代码来风格化你的组件。它还消除了组件和样式之间的映射关系--将组件作为一个低级的样式结构来使用是再简单不过了!

[Styled-components](https://styled-components.com/)是一个使用[CSS-in-JS](https://en.wikipedia.org/wiki/CSS-in-JS)技术为React组件设计样式的库。在React Native中，我们已经习惯于将组件的样式定义为一个JavaScript对象，所以CSS-in-JS并不是一个未知的领域。然而，styled-components的方法与使用<em>StyleSheet.create</em>方法和<em>style</em>prop有很大不同。

在styled-components中，组件的样式是通过使用一个叫做[标签模板字面](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Template_literals#Tagged_templates)的功能或一个普通的JavaScript对象与组件一起定义。风格化组件使得基于组件的prop在运行时为组件定义新的风格属性成为可能。这带来了许多可能性，比如在浅色和深色主题之间无缝切换。它也有一个完整的[主题支持](https://styled-components.com/docs/advanced#theming)。下面是一个创建<em>Text</em>组件的例子，该组件具有基于props的风格变化。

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

因为styled-components处理的是样式定义，所以可以在属性名和属性值中使用类似CSS的蛇形句法。然而，单位没有任何影响，因为属性值在内部是没有单位的。关于styled-components的更多信息，请前往[文档](https://styled-components.com/docs)。

#### React-spring

> react-spring是一个基于弹簧物理学的动画库，应该能满足你大部分的UI相关动画需求。它为你提供了足够灵活的工具，可以自信地将你的想法投射到移动界面中。

[React-spring](https://www.react-spring.dev/)是一个库，为React Native组件的动画化提供了一个干净的[API](https://www.react-spring.dev/docs/getting-started)。

#### React Navigation

> 为你的React Native应用提供路由和导航

[React Navigation](https://reactnavigation.org/) 是一个React Native的路由库。它与我们在本章节和前面部分使用的React Router库有一些相似之处。然而，与React Router不同的是，React Navigation提供了更多的本地功能，如本地手势和动画在视图之间的转换。

### Closing words

就这样，我们的应用已经准备好了。干得好!在我们的旅程中，我们学到了许多新的概念，如使用Expo设置我们的React Native应用，使用React Native's核心组件并为其添加样式，与服务器通信，以及测试React Native应用。最后一块拼图将是把应用部署到苹果应用商店和Google Play商店。

部署应用完全是<i>可选的</i>，而且这也不是很琐碎，因为你还需要分叉和部署[rate-repository-api](https://github.com/fullstack-hy2020/rate-repository-api)。对于React Native应用本身，你首先需要按照Expo's [document](https://docs.expo.io/distribution/building-standalone-apps/)创建iOS或Android构建。然后你可以把这些构建上传到苹果应用商店或谷歌应用商店。Expo也有这方面的[文档](https://docs.expo.dev/submit/introduction/)。

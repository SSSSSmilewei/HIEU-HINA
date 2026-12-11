> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

在第二章节中，我们研究了向我们的应用添加样式的两种不同方式：老式的[单一CSS](https://fullstackopen.com/en/part2/adding_styles_to_react_app)文件和[inline-styles](https://fullstackopen.com/en/part2/adding_styles_to_react_app#inline styles)。在这一部分，我们将看一下其他的一些方法。

### Ready-made UI libraries

一种为应用定义样式的方法是使用一个现成的 "UI框架"。

最早广泛流行的UI框架之一是由Twitter创建的[Bootstrap](https://getbootstrap.com/)工具包，它可能仍然是最流行的框架。最近，进入这个领域的新的UI框架的数量激增。事实上，选择是如此之多，以至于几乎没有希望创建一个详尽的选项清单。

许多UI框架为Web应用的开发者提供了现成的主题和 "组件"，如按钮、菜单和表格。我们用引号来写组件，因为在这种情况下，我们不是在谈论React组件。通常情况下，UI框架的使用是通过在应用中包含框架的CSS样式表和JavaScript代码。

有许多UI框架都有React友好版本，其中框架的 "组件 "已经被转化为React组件。Bootstrap有几个不同的React版本，比如[reactstrap](http://reactstrap.github.io/)和[react-bootstrap](https://react-bootstrap.github.io/)。

接下来，我们将仔细看看两个UI框架，Bootstrap和[MaterialUI](https://mui.com/)。我们将使用这两个框架为我们在教材的[React-router](https://fullstackopen.com/en/part7/react_router)部分制作的应用添加类似的样式。

### React Bootstrap

让我们首先在[react-bootstrap](https://react-bootstrap.github.io/)软件包的帮助下看看Bootstrap。

让我们用命令来安装这个包。

```bash
npm install react-bootstrap
```

然后让我们在应用的<i>public/index.html</i>文件中的<i>head</i>标签内添加一个加载Bootstrap的CSS样式表的链接。

```js
<head>
  <link
    rel="stylesheet"
    href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css"
    integrity="sha384-1BmE4kWBq78iYhFldvKuhfTAU6auU8tT94WrHftjDbrCEXSU1oBoqyl2QvZ6jIW3"
    crossOrigin="anonymous"
  />
  // ...
</head>
```

当我们重新加载应用时，我们注意到它看起来已经有点时尚了。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/5ea.png)

在Bootstrap中，应用的所有内容通常都是在一个[容器](https://getbootstrap.com/docs/4.1/layout/overview/#containers)中渲染的。在实践中，这是通过给应用的根_div_元素加上_container_类属性来实现的。

```js
const App = () => {
  // ...

  return (
    <div className="container"> // highlight-line
      // ...
    </div>
  )
}
```

我们注意到，这已经对应用的外观产生了影响。内容不再像以前那样靠近浏览器的边缘。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/6ea.png)

接下来，让我们对<i>Notes</i>组件做一些修改，使其将笔记列表渲染成一个[表格](https://getbootstrap.com/docs/4.1/content/tables/)。React Bootstrap为此提供了一个内置的[Table](https://react-bootstrap.github.io/docs/components/table/)组件，所以不需要再单独定义CSS类。

```js
const Notes = ({ notes }) => (
  <div>
    <h2>Notes</h2>
    <Table striped> // highlight-line
      <tbody>
        {notes.map(note =>
          <tr key={note.id}>
            <td>
              <Link to={`/notes/${note.id}`}>
                {note.content}
              </Link>
            </td>
            <td>
              {note.user}
            </td>
          </tr>
        )}
      </tbody>
    </Table>
  </div>
)
```

该应用的外观相当时尚。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/7e.png)

注意，React Bootstrap组件必须从库中单独导入，如下图所示。

```js
import { Table } from 'react-bootstrap'
```

#### Forms

让我们在Bootstrap[表单](https://getbootstrap.com/docs/4.1/components/forms/)的帮助下改进<i>Login</i>视图中的表单。

React Bootstrap为创建表单提供了内置的[组件](https://react-bootstrap.github.io/docs/forms/overview/)(尽管它们的文档略显不足)。

```js
const Login = (props) => {
  // ...
  return (
    <div>
      <h2>login</h2>
      <Form onSubmit={onSubmit}>
        <Form.Group>
          <Form.Label>username:</Form.Label>
          <Form.Control
            type="text"
            name="username"
          />
        </Form.Group>
        <Form.Group>
          <Form.Label>password:</Form.Label>
          <Form.Control
            type="password"
          />
        </Form.Group>
        <Button variant="primary" type="submit">
          login
        </Button>
      </Form>
    </div>
)}
```

我们需要导入的组件数量增加了。

```js
import { Table, Form, Button } from 'react-bootstrap'
```

切换到Bootstrap表单后，我们改进后的应用如下所示：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/8ea.png)

#### Notification

现在，登录表单的形状更好了，让我们来看看如何改进我们应用的通知。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/9ea.png)

让我们为用户登录应用时的通知添加一条信息。我们将把它存储在<i>App</i>组件的状态中的_message_变量中。

```js
const App = () => {
  const [notes, setNotes] = useState([
    // ...
  ])

  const [user, setUser] = useState(null)
  const [message, setMessage] = useState(null) // highlight-line

  const login = (user) => {
    setUser(user)
    // highlight-start
    setMessage(`welcome ${user}`)
    setTimeout(() => {
      setMessage(null)
    }, 10000)
    // highlight-end
  }
  // ...
}
```

我们将把消息渲染成一个Bootstrap [Alert](https://getbootstrap.com/docs/4.1/components/alerts/)组件。再一次，React Bootstrap库为我们提供了一个匹配的[React组件](https://react-bootstrap.github.io/docs/components/alerts/)。

```js
<div className="container">
// highlight-start
  {(message &&
    <Alert variant="success">
      {message}
    </Alert>
  )}
// highlight-end
  // ...
</div>
```

#### Navigation structure

最后，让我们改变应用的导航菜单，使用Bootstrap的[Navbar](https://getbootstrap.com/docs/4.1/components/navbar/) 组件。React Bootstrap库为我们提供了[匹配的内置组件](https://react-bootstrap.github.io/docs/components/navbar/#responsive-behaviors)。通过试验和错误，我们最终得到了一个可行的解决方案，尽管文档中的内容很隐晦。

```js
<Navbar collapseOnSelect expand="lg" bg="dark" variant="dark">
  <Navbar.Toggle aria-controls="responsive-navbar-nav" />
  <Navbar.Collapse id="responsive-navbar-nav">
    <Nav className="me-auto">
      <Nav.Link href="#" as="span">
        <Link style={padding} to="/">home</Link>
      </Nav.Link>
      <Nav.Link href="#" as="span">
        <Link style={padding} to="/notes">notes</Link>
      </Nav.Link>
      <Nav.Link href="#" as="span">
        <Link style={padding} to="/users">users</Link>
      </Nav.Link>
      <Nav.Link href="#" as="span">
        {user
          ? <em style={padding}>{user} logged in</em>
          : <Link style={padding} to="/login">login</Link>
        }
      </Nav.Link>
    </Nav>
  </Navbar.Collapse>
</Navbar>
```

得到的布局有一个非常干净和悦目的外观。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/10ea.png)

如果浏览器的视口变窄，我们注意到菜单会 "折叠"，可以通过点击 "汉堡包 "按钮来扩大它。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/11ea.png)

Bootstrap和大部分现有的UI框架都能产生[响应式](https://en.wikipedia.org/wiki/Responsive_web_design)设计，这意味着所产生的应用能在各种不同的屏幕尺寸上渲染良好的效果。

Chrome开发者工具使得在不同的移动客户端的浏览器中模拟使用我们的应用成为可能。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/12ea.png)

你可以找到该应用的完整代码[这里](https://github.com/fullstack-hy2020/misc/blob/master/notes-bootstrap.js)。

### Material UI

作为第二个例子，我们将研究[MaterialUI](https://mui.com/) React库，它实现了谷歌开发的[Material design](https://material.io/)视觉语言。

用以下命令安装该库

```bash
npm install @mui/material @emotion/react @emotion/styled
```

然后在<i>public/index.html</i>文件的<i>head</i>标签中添加以下一行。这一行会加载谷歌的Roboto字体。

```js
<head>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css?family=Roboto:300,400,500,700&display=swap" />
  // ...
</head>
```

现在让我们用MaterialUI来对我们之前用bootstrap做的代码做同样的修改。

在一个[容器](https://mui.com/components/container/)中渲染整个应用的内容。

```js
import { Container } from '@mui/material'

const App = () => {
  // ...
  return (
    <Container>
      // ...
    </Container>
  )
}
```

让我们从<i>Notes</i>组件开始。我们将把笔记的列表渲染成一个[表格](https://mui.com/material-ui/react-table/#simple-table)。

```js
const Notes = ({ notes }) => (
  <div>
    <h2>Notes</h2>

    <TableContainer component={Paper}>
      <Table>
        <TableBody>
          {notes.map(note => (
            <TableRow key={note.id}>
              <TableCell>
                <Link to={`/notes/${note.id}`}>{note.content}</Link>
              </TableCell>
              <TableCell>
                {note.user}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  </div>
)
```

这个表格如下所示：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/63eb.png)

Material UI的一个不太令人愉快的特点是，每个组件都必须单独导入。笔记页的导入列表相当长。

```js
import {
  Container,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableRow,
  Paper,
} from '@mui/material'
```

#### Form

接下来，让我们使用[TextField](https://mui.com/material-ui/react-text-field/)和[Button](https://mui.com/material-ui/api/button/)组件使<i>Login</i>视图中的登录表单变得更好。

```js
const Login = (props) => {
  const navigate = useNavigate()

  const onSubmit = (event) => {
    event.preventDefault()
    props.onLogin('mluukkai')
    navigate('/')
  }

  return (
    <div>
      <h2>login</h2>
      <form onSubmit={onSubmit}>
        <div>
          <TextField label="username" />
        </div>
        <div>
          <TextField label="password" type='password' />
        </div>
        <div>
          <Button variant="contained" color="primary" type="submit">
            login
          </Button>
        </div>
      </form>
    </div>
  )
}
```

最终的结果是。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/64ea.png)

MaterialUI与Bootstrap不同，没有为表单本身提供一个组件。这里的表单是一个普通的HTML [form](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/form)元素。

记住要导入表单中使用的所有组件。

#### Notification

登录时显示的通知可以用[Alert](https://mui.com/material-ui/react-alert/)组件来完成，它与Bootstrap's equivalent组件非常相似。

```js
<div>
// highlight-start
  {(message &&
    <Alert severity="success">
      {message}
    </Alert>
  )}
// highlight-end
</div>
```

Alert是相当时尚的。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/65ea.png)

#### Navigation structure

我们可以使用[AppBar](https://mui.com/material-ui/react-app-bar/)组件实现导航。

如果我们使用文档中的示例代码

```js
<AppBar position="static">
  <Toolbar>
    <IconButton edge="start" color="inherit" aria-label="menu">
    </IconButton>
    <Button color="inherit">
      <Link to="/">home</Link>
    </Button>
    <Button color="inherit">
      <Link to="/notes">notes</Link>
    </Button>
    <Button color="inherit">
      <Link to="/users">users</Link>
    </Button>
    <Button color="inherit">
      {user
        ? <em>{user} logged in</em>
        : <Link to="/login">login</Link>
      }
    </Button>
  </Toolbar>
</AppBar>
```

我们确实得到了有效的导航，但它可以看起来更好一些

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/66ea.png)

我们可以从[文档](https://mui.com/material-ui/guides/composition/#routing-libraries)中找到一个更好的方法。我们可以使用[组件prop](https://mui.com/material-ui/guides/composition/#component-prop)来定义MaterialUI组件的根元素如何被渲染。

通过定义

```js
<Button color="inherit" component={Link} to="/">
  home
</Button>
```

_Button_组件被渲染，所以它的根元素是react-router-dom's _Link_，它的路径被当作prop字段_to_。

导航栏的代码如下。

```js
<AppBar position="static">
  <Toolbar>
    <Button color="inherit" component={Link} to="/">
      home
    </Button>
    <Button color="inherit" component={Link} to="/notes">
      notes
    </Button>
    <Button color="inherit" component={Link} to="/users">
      users
    </Button>
    {user
      ? <em>{user} logged in</em>
      : <Button color="inherit" component={Link} to="/login">
          login
        </Button>
    }
  </Toolbar>
</AppBar>
```

它如下所示：我们希望的那样。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/67ea.png)

应用的代码可以从[这里](https://github.com/fullstack-hy2020/misc/blob/master/notes-materialui.js)找到。

### Closing thoughts

react-bootstrap和MaterialUI之间的区别并不大。这取决于你觉得哪一个更好看。

我自己并没有经常使用MaterialUI，但我的第一印象是积极的。它的文档比 react-bootstrap's 好一点。

根据追踪不同npm-libraries流行度的 https://www.npmtrends.com/ ，MaterialUI在2018年底的流行度超过了react-bootstrap。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/68ea.png)

在之前的两个例子中，我们在React-集成库的帮助下使用了UI框架。

我们没有使用[React Bootstrap](https://react-bootstrap.github.io/)库，而是通过给我们的应用''的HTML元素定义CSS类，直接使用Bootstrap。而不是用<i>Table</i>组件来定义表格。

```js
<Table striped>
  // ...
</Table>
```

我们可以使用一个普通的HTML <i>table</i>，并添加所需的CSS类。

```js
<table className="table striped">
  // ...
</table>
```

从这个例子来看，使用React Bootstrap库的好处不是那么明显。

除了使前端代码更加紧凑和可读之外，使用React UI框架库的另一个好处是，它们包括使特定组件工作所需的JavaScript。一些Bootstrap组件需要一些不愉快的[JavaScript依赖](https://getbootstrap.com/docs/4.1/getting-started/introduction/#js)，我们宁愿不在我们的React应用中包含这些依赖。

通过集成库使用UI框架而不是 "直接 "使用它们的一些潜在缺点是，集成库可能有不稳定的API，而且文档很差。与其他许多UI框架相比，[Semantic UI React](https://react.semantic-ui.com)的情况要好得多，因为它是一个官方的React集成库。

还有一个问题是，首先是否应该使用UI框架库。这取决于每个人形成自己的观点，但对于缺乏CSS和网页设计知识的人来说，它们是非常有用的工具。

### Other UI frameworks

这里有一些其他的UI框架供你考虑。如果你在列表中没有看到你喜欢的UI框架，请向教材提出拉动请求。

- <https://bulma.io/>

- <https://ant.design/>

- <https://get.foundation/>

- <https://chakra-ui.com/>

- <https://tailwindcss.com/>

- <https://semantic-ui.com/>

- <https://mantine.dev/>

- <https://react.fluentui.dev/>

- <https://storybook.js.org>

- <https://www.primefaces.org/primereact/>

- <https://v2.grommet.io>

- <https://blueprintjs.com>

- <https://evergreen.segment.com>

- <https://www.radix-ui.com/>

- <https://react-spectrum.adobe.com/react-aria/index.html>

- <https://master.co/>

- <https://www.radix-ui.com/>

### Styled components

还有一些我们还没有看过的React应用的[其他方式](https://blog.bitsrc.io/5-ways-to-style-react-components-in-2019-30f1ccc2b5b)。

[styled components](https://www.styled-components.com/) 库提供了一种有趣的方法，通过ES6中引入的[标签模板字面](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Template_literals#tagged_templates)来定义样式。

让我们在风格化组件的帮助下对我们应用的风格做一些改变。首先，用命令安装该包。

```bash
npm install styled-components
```

然后让我们定义两个带样式的组件。

```js
import styled from 'styled-components'

const Button = styled.button`
  background: Bisque;
  font-size: 1em;
  margin: 1em;
  padding: 0.25em 1em;
  border: 2px solid Chocolate;
  border-radius: 3px;
`

const Input = styled.input`
  margin: 0.25em;
`
```

上面的代码创建了<i>button</i>和<i>input</i>HTML元素的样式版本，然后将它们分配给<i>Button</i>和<i>Input</i>变量。

定义样式的语法相当有趣，因为CSS规则是在反斜线内定义的。

我们定义的样式组件与普通的<i>button</i>和<i>input</i>元素完全一样，它们可以以同样的方式使用。

```js
const Login = (props) => {
  // ...
  return (
    <div>
      <h2>login</h2>
      <form onSubmit={onSubmit}>
        <div>
          username:
          <Input /> // highlight-line
        </div>
        <div>
          password:
          <Input type='password' /> // highlight-line
        </div>
        <Button type="submit" primary=''>login</Button> // highlight-line
      </form>
    </div>
  )
}
```

让我们再创建几个组件，为该应用定型，它们将是<i>div</i>元素的定型版本。

```js
const Page = styled.div`
  padding: 1em;
  background: papayawhip;
`

const Navigation = styled.div`
  background: BurlyWood;
  padding: 1em;
`

const Footer = styled.div`
  background: Chocolate;
  padding: 1em;
  margin-top: 1em;
`
```

让我们在我们的应用中使用这些组件。

```js
const App = () => {
  // ...

  return (
     <Page> // highlight-line
      <Navigation> // highlight-line
        <Link style={padding} to="/">home</Link>
        <Link style={padding} to="/notes">notes</Link>
        <Link style={padding} to="/users">users</Link>
        {user
          ? <em>{user} logged in</em>
          : <Link style={padding} to="/login">login</Link>
        }
      </Navigation> // highlight-line

      <Routes>
        <Route path="/notes/:id" element={<Note note={note} />} />
        <Route path="/notes" element={<Notes notes={notes} />} />
        <Route path="/users" element={user ? <Users /> : <Navigate replace to="/login" />} />
        <Route path="/login" element={<Login onLogin={login} />} />
        <Route path="/" element={<Home />} />
      </Routes>

      <Footer> // highlight-line
        <em>Note app, Department of Computer Science 2022</em>
      </Footer> // highlight-line
    </Page> // highlight-line
  )
}
```

由此产生的应用的外观如下所示。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/18ea.png)

样式化组件在最近一段时间里持续增长，相当多的人认为它是在React应用中定义样式的最佳方式。

<div class="tasks">

### Exercises

与这里介绍的主题相关的练习，可以在本课程教材部分的末尾找到[扩展博客列表应用](https://fullstackopen.com/en/part7/exercises_extending_the_bloglist)的练习集。

</div>

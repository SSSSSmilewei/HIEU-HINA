> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

开始编程之前，我们先通过考察一个示例应用 <https://studies.cs.helsinki.fi/exampleapp>，过一遍 Web 开发的一些原理。

这个应用只是用来演示课程的一些基本概念，绝不是现代 Web 应用<i>应该怎么写</i>的范例。恰恰相反，它演示了一些 Web 开发的老技术，这些做法在今天甚至可以算作<i>不良实践</i>。

从[第 1 部分](https://fullstackopen.com/en/part1)开始，代码会遵循当代的最佳实践。

在浏览器中打开[示例应用](https://studies.cs.helsinki.fi/exampleapp)。有时需要等一会儿。

课程教材是用 Chrome 浏览器制作的，也是针对它编写的。

**Web 开发第一法则**：始终让浏览器的开发者控制台（Developer Console）开着。在 macOS 上，同时按 _fn_-_F12_ 或 _option-cmd-i_ 打开控制台。在 Windows 或 Linux 上，同时按 _Fn_-_F12_ 或 _ctrl-shift-i_ 打开控制台。也可以通过[右键菜单](https://en.wikipedia.org/wiki/Menu_key)打开。

开发 Web 应用时，记得<i>始终</i>让开发者控制台开着。

控制台长这样：

![浏览器中打开开发者工具的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/1e.png)

确认打开了 <i>Network</i> 标签页，并像图中那样勾选 <i>Disable cache</i> 选项。<i>Preserve log</i> 也很有用（页面重新加载时，它会保留应用打印的日志），还有 "Hide extension URLs"（隐藏浏览器中已安装扩展发出的请求，上图里没有显示）。

**注意：**最重要的标签页是 <i>Console</i>。不过在这篇导论里，我们会经常用到 <i>Network</i> 标签页。

### HTTP GET

服务器和浏览器用 [HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP) 协议互相通信。<i>Network</i> 标签页显示浏览器和服务器是怎么通信的。

重新加载页面时（刷新网页，在 Windows 上按 _Fn_-_F5_，在 macOS 上按 _command_-_R_，或者点浏览器上的 &#8635; 符号），控制台会显示发生了两个事件：

- 浏览器从服务器获取了页面 <i>studies.cs.helsinki.fi/exampleapp</i> 的内容
- 并且下载了图片 <i>kuva.png</i>

![开发者控制台中显示这两个事件的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/2e.png)

屏幕较小时，可能需要把控制台窗口拉宽才能看到它们。

点击第一个事件，可以看到更详细的信息：

![单个事件的详细视图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/3e.png)

上面的 <i>General</i> 部分显示，浏览器用 [GET](https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods/GET) 方法请求了地址 <i><https://studies.cs.helsinki.fi/exampleapp></i>（不过截图之后地址略有变化），并且请求成功了，因为服务器响应的[状态码（Status code）](https://en.wikipedia.org/wiki/List_of_HTTP_status_codes)是 200。

请求和服务器响应都带有若干[标头（header）](https://en.wikipedia.org/wiki/List_of_HTTP_header_fields)：

![响应标头的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/4e.png)

上方的 <i>Response headers</i> 告诉我们响应的字节数、响应的确切时间等信息。一个重要的标头 [Content-Type](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Type) 告诉我们，响应是一个 [utf-8](https://en.wikipedia.org/wiki/UTF-8) 格式的文本文件，内容用 HTML 编排。这样浏览器就知道响应是一个普通的 [HTML](https://en.wikipedia.org/wiki/HTML) 页面，要「像网页一样」把它渲染到浏览器里。

<i>Response</i> 标签页显示响应数据，就是一个普通的 HTML 页面。<i>body</i> 部分决定了渲染到屏幕上的页面结构：

![响应标签页的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/5e.png)

页面包含一个 [div](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/div) 元素，里面又有一个标题、一个指向 <i>notes</i> 页面的链接和一个 [img](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/img) 标签，并显示已创建的笔记数量。

由于有 img 标签，浏览器又发出了第二个 <i>HTTP 请求</i>，从服务器获取图片 <i>kuva.png</i>。请求的详情如下：

![第二个事件的详细视图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/6e.png)

这个请求发往地址 <https://studies.cs.helsinki.fi/exampleapp/kuva.png>，类型是 HTTP GET。响应标头告诉我们，响应大小是 89350 字节，它的 [Content-type](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Type) 是 <i>image/png</i>，也就是一张 png 图片。浏览器据此把图片正确地渲染到屏幕上。

在浏览器中打开页面 <https://studies.cs.helsinki.fi/exampleapp> 引发的一连串事件，可以画成下面这张[时序图](https://www.geeksforgeeks.org/unified-modeling-language-uml-sequence-diagrams/)：

![上述流程的时序图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/7m.png)

时序图把浏览器和服务器随时间通信的过程画了出来。图中时间从上往下流动，所以图从浏览器向服务器发出的第一个请求开始，接着是响应。

首先，浏览器向服务器发送一个 HTTP GET 请求，获取页面的 HTML 代码。HTML 里的 <i>img</i> 标签促使浏览器去获取图片 <i>kuva.png</i>。浏览器把 HTML 页面和图片渲染到屏幕上。

虽然很难察觉，但 HTML 页面在图片从服务器取回之前就开始渲染了。

### 传统 Web 应用

示例应用的首页像<i>传统 Web 应用</i>一样工作。进入页面时，浏览器从服务器获取 HTML 文档，它描述了页面的结构和文字内容。

服务器用某种方式生成了这个文档。文档可以是保存在服务器目录里的<i>静态</i>文本文件。服务器也可以按照应用的代码<i>动态</i>生成 HTML 文档，比如使用数据库里的数据。
示例应用的 HTML 代码是动态生成的，因为它包含已创建笔记数量的信息。

首页的 HTML 代码在服务器上按如下方式动态生成：

```js
const getFrontPageHtml = noteCount => {
  return `
    <!DOCTYPE html>
    <html>
      <head>
      </head>
      <body>
        <div class='container'>
          <h1>Full stack example app</h1>
          <p>number of notes created ${noteCount}</p>
          <a href='/notes'>notes</a>
          <img src='kuva.png' width='200' />
        </div>
      </body>
    </html>
`
}

app.get('/', (req, res) => {
  const page = getFrontPageHtml(notes.length)
  res.send(page)
})
```

现在还不需要看懂这段代码。

HTML 页面的内容保存为一个模板字符串（template string），也就是允许在字符串中间对变量（比如 <em>noteCount</em>）等求值的字符串。首页中动态变化的部分，即已保存的笔记数量（代码里的 <em>noteCount</em>），在模板字符串中会被当前的笔记数量（代码里的 <em>notes.length</em>）替换。

在代码里直接写 HTML 当然不太高明，但对老派的 PHP 程序员来说，这是家常便饭。

在传统 Web 应用里，浏览器是「哑」的。它只从服务器获取 HTML 数据，应用逻辑全部在服务器上。创建服务器可以用 [Java Spring](https://spring.io/projects/spring-framework)、[Python Flask](https://flask.palletsprojects.com/en/2.2.x/) 或 [Ruby on Rails](http://rubyonrails.org/) 等等，这里只举几个例子。

这个示例使用 Node.js 上的 [Express](https://expressjs.com/) 库。本课程会用 Node.js 和 Express 创建 Web 服务器。

### 在浏览器中运行应用逻辑

让开发者控制台保持打开。点击 🚫 符号，或在控制台输入 clear()，清空控制台。
现在访问 [notes](https://studies.cs.helsinki.fi/exampleapp/notes) 页面，浏览器会发出 4 个 HTTP 请求：

![开发者控制台中可以看到 4 个请求的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/8e.png)

这些请求的类型<i>各不相同</i>。第一个请求的类型是 <i>document</i>。它是页面的 HTML 代码，内容如下：

![第一个请求的详细视图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/9e.png)

把浏览器上显示的页面和服务器返回的 HTML 代码对比一下就会发现，代码里并没有笔记列表。
HTML 的 [head](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/head) 部分包含一个 [script](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/script) 标签，它让浏览器去获取一个叫 <i>main.js</i> 的 JavaScript 文件。

JavaScript 代码如下：

```js
var xhttp = new XMLHttpRequest()

xhttp.onreadystatechange = function() {
  if (this.readyState == 4 && this.status == 200) {
    const data = JSON.parse(this.responseText)
    console.log(data)

    var ul = document.createElement('ul')
    ul.setAttribute('class', 'notes')

    data.forEach(function(note) {
      var li = document.createElement('li')

      ul.appendChild(li)
      li.appendChild(document.createTextNode(note.content))
    })

    document.getElementById('notes').appendChild(ul)
  }
}

xhttp.open('GET', '/data.json', true)
xhttp.send()
```

代码细节现在并不重要，里面还加了一些代码让图片和文字更生动。我们会在[第 1 部分](https://fullstackopen.com/en/part1)正式开始写代码。本部分的示例代码其实和本课程的编码技术毫无关系。

> 有人可能会奇怪，为什么用 xhttp 对象而不用现代的 fetch。这是因为我们暂时完全不想涉及 Promise，而且代码在本部分只是配角。[第 2 部分](https://fullstackopen.com/en/part2)会回过头来讲向服务器发请求的现代方法。

浏览器获取到 <i>script</i> 标签引用的文件后，会立即开始执行代码。

最后两行指示浏览器向服务器地址 <i>/data.json</i> 发送 HTTP GET 请求：

```js
xhttp.open('GET', '/data.json', true)
xhttp.send()
```

这就是 Network 标签页里最下面的那个请求。

我们可以直接在浏览器里访问地址 <https://studies.cs.helsinki.fi/exampleapp/data.json> 试试：

![原始 JSON 数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/10e.png)

在这里可以看到 [JSON](https://en.wikipedia.org/wiki/JSON)「原始数据」形式的笔记。基于 Chromium 的浏览器默认不太擅长显示 JSON 数据，可以用插件来处理格式。比如在 Chrome 上安装 [JSONView](https://chromewebstore.google.com/detail/gmegofmjomhknnokphhckolhcffdaihd)，然后重新加载页面，数据就排版得很漂亮了：

![格式化后的 JSON 输出](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/11e.png)

也就是说，上面笔记页面的 JavaScript 代码下载包含笔记的 JSON 数据，再用笔记内容组成一个项目符号列表：

这是由下面这段代码完成的：

```js
const data = JSON.parse(this.responseText)
console.log(data)

var ul = document.createElement('ul')
ul.setAttribute('class', 'notes')

data.forEach(function(note) {
  var li = document.createElement('li')

  ul.appendChild(li)
  li.appendChild(document.createTextNode(note.content))
})

document.getElementById('notes').appendChild(ul)
```

代码先用 [ul](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/ul) 标签创建一个无序列表……

```js
var ul = document.createElement('ul')
ul.setAttribute('class', 'notes')
```

……然后为每条笔记添加一个 [li](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/li) 标签。只有每条笔记的 <i>content</i> 字段成为 li 标签的内容。原始数据里的时间戳在这里没有任何用处。

```js
data.forEach(function(note) {
  var li = document.createElement('li')

  ul.appendChild(li)
  li.appendChild(document.createTextNode(note.content))
})
```

现在打开开发者控制台的 <i>Console</i> 标签页：

![开发者控制台中 console 标签页的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/12e.png)

点击行首的小三角，可以展开控制台上的文本。

![其中一条原先折叠的记录展开后的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/13e.png)

控制台上的这些输出来自代码里的 <em>console.log</em> 命令：

```js
const data = JSON.parse(this.responseText)
console.log(data)
```

也就是说，代码从服务器收到数据后，把它打印到控制台。

在本课程中，你会对 <i>Console</i> 标签页和 <em>console.log</em> 命令非常熟悉。

### 事件处理函数与回调函数

这段代码的结构有点奇怪：

```js
var xhttp = new XMLHttpRequest()

xhttp.onreadystatechange = function() {
  // code that takes care of the server response
}

xhttp.open('GET', '/data.json', true)
xhttp.send()
```

向服务器发请求的代码在最后一行，而处理响应的代码却在前面。这是怎么回事？

```js
xhttp.onreadystatechange = function () {
```

这一行为发请求的 <em>xhttp</em> 对象定义了一个 <i>onreadystatechange</i> 事件的<i>事件处理函数</i>（event handler）。当对象状态改变时，浏览器就调用这个事件处理函数。函数代码检查 [readyState](https://developer.mozilla.org/en-US/docs/Web/API/XMLHttpRequest/readyState) 是否等于 4（表示<i>操作已完成</i>），以及响应的 HTTP 状态码是否为 200。

```js
xhttp.onreadystatechange = function() {
  if (this.readyState == 4 && this.status == 200) {
    // code that takes care of the server response
  }
}
```

调用事件处理函数的这套机制在 JavaScript 中非常常见。事件处理函数被称为[回调函数（callback）](https://developer.mozilla.org/en-US/docs/Glossary/Callback_function)。应用代码并不自己调用这些函数，而是由运行时环境（即浏览器）在<i>事件</i>发生后的适当时机调用它们。

### 文档对象模型（DOM）

我们可以把 HTML 页面看作隐含的树形结构。

```
html
  head
    link
    script
  body
    div
      h1
      div
        ul
          li
          li
          li
      form
        input
        input
```

在控制台的 <i>Elements</i> 标签页上也能看到同样的树状结构。

![开发者控制台 Elements 标签页的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/14e.png)

浏览器的工作方式就建立在把 HTML 元素表示成一棵树的思路上。

文档对象模型（Document Object Model，[DOM](https://en.wikipedia.org/wiki/Document_Object_Model)）是一套应用程序编程接口（<i>API</i>），让程序可以修改网页对应的<i>元素树</i>。

上一节介绍的 JavaScript 代码，就是用 DOM API 把笔记列表添加到页面上的。

下面的代码创建一个新节点，把它赋给变量 <em>ul</em>，并给它添加一些子节点：

```js
var ul = document.createElement('ul')

data.forEach(function(note) {
  var li = document.createElement('li')

  ul.appendChild(li)
  li.appendChild(document.createTextNode(note.content))
})
```

最后，把变量 <em>ul</em> 这根树枝接到整个页面 HTML 树上的合适位置：

```js
document.getElementById('notes').appendChild(ul)
```

### 在控制台操作 document 对象

HTML 文档 DOM 树最顶端的节点叫 <em>document</em> 对象。我们可以用 DOM API 对网页做各种操作。在 Console 标签页里输入 <em>document</em>，就可以访问 <em>document</em> 对象：

![开发者工具 console 标签页中的 document](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/15e.png)

我们来从控制台给页面添加一条新笔记。

首先从页面上拿到笔记列表。列表是页面上的第一个 ul 元素：

```js
list = document.getElementsByTagName('ul')[0]
```

然后创建一个新的 li 元素，并给它添加一些文本内容：

```js
newElement = document.createElement('li')
newElement.textContent = 'Page manipulation from console is easy'
```

再把新的 li 元素添加到列表里：

```js
list.appendChild(newElement)
```

![页面截图，新笔记已添加到列表中](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/16e.png)

虽然浏览器上的页面更新了，但改动并不会保留。重新加载页面后，新笔记就会消失，因为改动没有推送到服务器。浏览器获取的 JavaScript 代码总是根据地址 <https://studies.cs.helsinki.fi/exampleapp/data.json> 返回的 JSON 数据来创建笔记列表。

### CSS

Notes 页面 HTML 代码的 <i>head</i> 元素里有一个 [link](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/link) 标签，规定浏览器必须从地址 [main.css](https://studies.cs.helsinki.fi/exampleapp/main.css) 获取一份 [CSS](https://developer.mozilla.org/en-US/docs/Web/CSS) 样式表。

层叠样式表（Cascading Style Sheets，CSS）是一种样式表语言，用来决定网页的外观。

获取到的 CSS 文件内容如下：

```css
.container {
  padding: 10px;
  border: 1px solid;
}

.notes {
  color: blue;
}
```

这个文件定义了两个[类选择器（class selector）](https://developer.mozilla.org/en-US/docs/Web/CSS/Class_selectors)。它们用来选中页面上的某些部分，并定义这些部分的样式规则。

类选择器的定义总是以点号开头，后面跟类名。

类（class）是可以添加到 HTML 元素上的[属性（attribute）](https://developer.mozilla.org/en-US/docs/Web/HTML/Global_attributes/class)。

可以在控制台的 <i>Elements</i> 标签页里查看 CSS 属性：

![开发者控制台 Elements 标签页的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/17e.png)

最外层的 <i>div</i> 元素带有类 <i>container</i>。包含笔记列表的 <i>ul</i> 元素带有类 <i>notes</i>。

CSS 规则规定，带 <i>container</i> 类的元素要用 1 像素宽的[边框（border）](https://developer.mozilla.org/en-US/docs/Web/CSS/border)框起来。它还给元素设置了 10 像素的[内边距（padding）](https://developer.mozilla.org/en-US/docs/Web/CSS/padding)，在元素内容和边框之间留出一些空白。

第二条 CSS 规则把 <i>notes</i> 类的文字颜色设为蓝色。

除了类以外，HTML 元素还可以有其他属性。包含笔记的 <i>div</i> 元素有一个 [id](https://developer.mozilla.org/en-US/docs/Web/HTML/Global_attributes/id) 属性。JavaScript 代码用这个 id 找到该元素。

控制台的 <i>Elements</i> 标签页可以用来修改元素的样式。

![开发者工具 elements 标签页显示应用于 container 类的 CSS 规则](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/18e.png)

在控制台上做的修改不会保留。如果想让改动永久生效，必须把它保存到服务器上的 CSS 样式表里。

### 回顾：加载一个包含 JavaScript 的页面

我们回顾一下在浏览器中打开页面 <https://studies.cs.helsinki.fi/exampleapp/notes> 时发生了什么。

![浏览器与服务器交互的时序图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/19m.png)

- 浏览器用 HTTP GET 请求从服务器获取定义页面内容和结构的 HTML 代码。
- HTML 代码里的链接让浏览器还要获取 CSS 样式表 <i>main.css</i>……
- ……以及 JavaScript 代码文件 <i>main.js</i>
- 浏览器执行 JavaScript 代码。代码向地址 <https://studies.cs.helsinki.fi/exampleapp/data.json> 发出 HTTP GET 请求，该地址以 JSON 数据的形式返回笔记。
- 数据取回后，浏览器执行一个<i>事件处理函数</i>，它用 DOM API 把笔记渲染到页面上。

### 表单与 HTTP POST

接下来看看添加新笔记是怎么完成的。

Notes 页面包含一个[表单元素（form）](https://developer.mozilla.org/en-US/docs/Learn/HTML/Forms/Your_first_HTML_form)。

![网页和开发者工具中高亮显示的 form 元素](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/20e.png)

点击表单上的按钮时，浏览器会把用户输入发送给服务器。打开 <i>Network</i> 标签页，看看提交表单是什么样子：

![Network 标签页截图，显示提交表单产生的事件](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/21e.png)

出人意料的是，提交表单竟然引发了整整<i>五个</i> HTTP 请求。
第一个是表单提交事件。我们放大看看：

![第一个请求的详细视图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/22e.png)

它是一个发往服务器地址 <i>new\_note</i> 的 [HTTP POST](https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods/POST) 请求。服务器以 HTTP 状态码 302 响应。这是一个 [URL 重定向](https://en.wikipedia.org/wiki/URL\_redirection)，服务器借此要求浏览器向响应标头 <i>Location</i> 中指定的地址（即 <i>notes</i>）发出一个新的 HTTP GET 请求。

于是浏览器重新加载 Notes 页面。重新加载又引发三个 HTTP 请求：获取样式表（main.css）、JavaScript 代码（main.js）和笔记的原始数据（data.json）。

Network 标签页还会显示随表单提交的数据。先选中请求名称，再查看 Payload 标签页，就能看到数据：

![开发者工具中的表单数据下拉项](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/23g.png)

Form 标签有 <i>action</i> 和 <i>method</i> 两个属性，规定提交表单时向地址 <i>new\_note</i> 发送 HTTP POST 请求。

![高亮显示 action 和 method](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/24e.png)

服务器上处理这个 POST 请求的代码相当简单（注意：这段代码在服务器上，不在浏览器获取的 JavaScript 代码里）：

```js
app.post('/new_note', (req, res) => {
  notes.push({
    content: req.body.note,
    date: new Date(),
  })

  return res.redirect('/notes')
})
```

数据作为 POST 请求的[请求体（body）](https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods/POST)发送。

服务器通过访问请求对象 <em>req</em> 的 <em>req.body</em> 字段来读取数据。

服务器创建一个新的笔记对象，并把它添加到名为 <em>notes</em> 的数组里。

```js
notes.push({
  content: req.body.note,
  date: new Date(),
})
```

每个笔记对象有两个字段：<i>content</i> 是笔记的实际内容，<i>date</i> 是笔记的创建日期和时间。

服务器不会把新笔记保存到数据库，所以服务器重启后新笔记就没了。

### AJAX

应用的 Notes 页面采用的是九十年代初风格的 Web 开发，并使用了「Ajax」。这么说来，它正站在 2000 年代初 Web 技术浪潮的浪尖上。

[AJAX](<https://en.wikipedia.org/wiki/Ajax_(programming)>)（Asynchronous JavaScript and XML，异步 JavaScript 与 XML）这个术语是在浏览器技术进步的背景下于 2005 年 2 月提出的，用来描述一种革命性的新做法：用 HTML 中包含的 JavaScript 把内容获取到网页上，而不必重新渲染整个页面。

在 AJAX 时代之前，所有网页都像本章前面看到的[传统 Web 应用](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#traditional-web-applications)那样工作。
页面上显示的所有数据都随服务器生成的 HTML 代码一起获取。

Notes 页面用 AJAX 获取笔记数据。提交表单仍然使用传统的 Web 表单提交机制。

应用的 URL 反映出那个无忧无虑的旧时代。JSON 数据从 URL <https://studies.cs.helsinki.fi/exampleapp/data.json> 获取，新笔记发送到 URL <https://studies.cs.helsinki.fi/exampleapp/new_note>。
如今这样的 URL 是不会被接受的，因为它们不遵循公认的 [RESTful](https://en.wikipedia.org/wiki/Representational_state_transfer#Applied_to_web_services) API 约定，[第 3 部分](https://fullstackopen.com/en/part3)会进一步讲这个。

被称为 AJAX 的东西如今太普遍了，人们觉得它理所当然。这个术语已经被遗忘，新一代开发者甚至从没听说过它。

### 单页应用

在我们的示例应用里，首页像传统网页一样工作：所有逻辑都在服务器上，浏览器只是按指示渲染 HTML。

Notes 页面把一部分职责交给了浏览器，也就是为已有笔记生成 HTML 代码。浏览器执行从服务器获取的 JavaScript 代码来完成这项任务。代码以 JSON 数据的形式从服务器获取笔记，再用 [DOM API](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#document-object-model-or-dom) 添加用于显示笔记的 HTML 元素。

近年来出现了以[单页应用](https://en.wikipedia.org/wiki/Single-page_application)（Single-page application，SPA）风格构建 Web 应用的做法。SPA 风格的网站不像我们的示例应用那样逐个从服务器获取页面，而是只由从服务器获取的一个 HTML 页面组成，页面内容由浏览器中执行的 JavaScript 来操作。

我们应用的 Notes 页面和 SPA 风格的应用有些相似，但还差一点。虽然渲染笔记的逻辑在浏览器上运行，页面添加新笔记用的仍是传统方式。数据通过表单提交发送到服务器，服务器再用<i>重定向</i>指示浏览器重新加载 Notes 页面。

示例应用的单页应用版本在 <https://studies.cs.helsinki.fi/exampleapp/spa>。
乍一看，它和前一个应用一模一样。
HTML 代码几乎相同，但 JavaScript 文件不同（<i>spa.js</i>），form 标签的定义方式也有一点小改动：

![缺少 action 和 method 的表单](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/25e.png)

这个表单没有 <i>action</i> 或 <i>method</i> 属性来规定把输入数据发到哪里、怎么发。

打开 <i>Network</i> 标签页并清空。现在创建一条新笔记，你会发现浏览器只向服务器发了一个请求。

![Network 标签页显示发往 new_note_spa 的一个 POST 请求](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/26e.png)

发往地址 <i>new\_note\_spa</i> 的 POST 请求以 JSON 数据的形式携带新笔记，其中包含笔记内容（<i>content</i>）和时间戳（<i>date</i>）：

```js
{
  content: "single page app does not reload the whole page",
  date: "2019-05-25T15:15:59.905Z"
}
```

请求的 <i>Content-Type</i> 标头告诉服务器，附带的数据是 JSON 格式。

![高亮显示值为 application/json 的 Content-type 标头](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/27e.png)

没有这个标头，服务器就不知道该怎样正确解析数据。

服务器以状态码 [201 created](https://httpstatuses.com/201) 响应。这次服务器没有要求重定向，浏览器停留在原页面，也没有再发出任何 HTTP 请求。

应用的 SPA 版本不按传统方式发送表单数据，而是使用它从服务器获取的 JavaScript 代码。
我们稍微看一下这段代码，不过现在还不必弄懂它的所有细节。

```js
var form = document.getElementById('notes_form')
form.onsubmit = function(e) {
  e.preventDefault()

  var note = {
    content: e.target.elements[0].value,
    date: new Date(),
  }

  notes.push(note)
  e.target.elements[0].value = ''
  redrawNotes()
  sendToServer(note)
}
```

命令 <em>document.getElementById('notes\_form')</em> 让代码获取页面上 ID 为 "notes\_form" 的 HTML 表单元素的引用，并注册一个<i>事件处理函数</i>来处理表单的提交事件。事件处理函数立即调用 <em>e.preventDefault()</em> 方法，阻止表单提交的默认处理。默认行为会把数据发给服务器并引发一个新的 GET 请求，而我们不希望发生这种事。

接着，事件处理函数创建一条新笔记，用命令 <em>notes.push(note)</em> 把它添加到笔记列表，重新渲染页面上的笔记列表，并把新笔记发送给服务器。

把笔记发送给服务器的代码如下：

```js
var sendToServer = function(note) {
  var xhttpForPost = new XMLHttpRequest()
  // ...

  xhttpForPost.open('POST', '/new_note_spa', true)
  xhttpForPost.setRequestHeader('Content-type', 'application/json')
  xhttpForPost.send(JSON.stringify(note))
}
```

这段代码规定数据用 HTTP POST 请求发送，数据类型是 JSON。数据类型由 <i>Content-type</i> 标头指定。然后数据以 JSON 字符串的形式发出。

应用的代码在 <https://github.com/mluukkai/example_app>。
要记住，这个应用只是用来演示课程概念的。代码在某些方面遵循的是糟糕的开发风格，你在编写自己的应用时不应该拿它当范例。所用的 URL 也一样。新笔记发往的 URL <i>new\_note\_spa</i> 并不符合当前的最佳实践。

### JavaScript 库

示例应用是用所谓的[原生 JavaScript（vanilla JavaScript）](https://www.freecodecamp.org/news/is-vanilla-javascript-worth-learning-absolutely-c2c67140ac34/)写的，只用 DOM API 和 JavaScript 来操作页面结构。

人们通常不只用 JavaScript 和 DOM API，而是借助各种库来操作页面，这些库里的工具比 DOM API 好用。其中一个就是长盛不衰的 [jQuery](https://jquery.com/)。

jQuery 诞生时，Web 应用主要还是传统风格：服务器生成 HTML 页面，再在浏览器端用基于 jQuery 编写的 JavaScript 增强功能。jQuery 成功的原因之一是它所谓的跨浏览器兼容性。不管是什么浏览器、哪家公司做的，这个库都能工作，因此不需要针对特定浏览器写解决方案。如今 JavaScript 进步了，最流行的浏览器大多很好地支持基本功能，使用 jQuery 的理由就没那么充分了。

单页应用的兴起带来了好几种比 jQuery 更「现代」的 Web 开发方式。第一波开发者的最爱是 [BackboneJS](http://backbonejs.org/)。Google 的 [AngularJS](https://angularjs.org/) 在 2012 年[发布](https://github.com/angular/angular.js/blob/master/CHANGELOG.md#100rc1-moir%C3%A9-vision-2012-03-13)后，很快几乎成了现代 Web 开发的事实标准。

然而，2014 年 10 月 [Angular 团队宣布版本 1 的支持即将结束](https://web.archive.org/web/20151208002550/https://jaxenter.com/angular-2-0-announcement-backfires-112127.html)，并且 Angular 2 不向后兼容第一版，此后 Angular 的人气一落千丈。Angular 2 及更新的版本并没有受到多热烈的欢迎。

目前，实现 Web 应用浏览器端逻辑最流行的工具是 Facebook 的 [React](https://react.dev/) 库。
本课程中，我们会熟悉 React 和 [Zustand](https://github.com/pmndrs/zustand) 库，这两者经常搭配使用。

React 的地位看起来很稳固，但 JavaScript 的世界瞬息万变。比如最近，一个新秀 [VueJS](https://vuejs.org/) 就引起了一些关注。

### 全栈 Web 开发

课程名称里的<i>全栈 Web 开发</i>（Full stack web development）是什么意思？全栈是个人人都在谈、却没人知道是什么意思的流行词。或者至少可以说，这个术语没有公认的定义。

实际上所有 Web 应用都有（至少）两「层」：更靠近最终用户的浏览器是上层，服务器是底层。服务器下面往往还有一个数据库层。因此我们可以把 Web 应用的<i>架构</i>看作由若干层叠成的<i>栈（stack）</i>。

我们也常常说[前端和后端](https://en.wikipedia.org/wiki/Front_and_back_ends)。浏览器是前端，在浏览器上运行的 JavaScript 是前端代码。服务器则是后端。

在本课程语境下，全栈 Web 开发的意思是我们关注应用的所有部分：前端、后端和数据库。有时服务器上的软件及其操作系统也算作栈的一部分，但我们不会涉及它们。

我们用 JavaScript 编写后端，使用 [Node.js](https://nodejs.org/en/) 运行时环境。在栈的多个层次上使用同一种编程语言，让全栈 Web 开发进入了一个全新的维度。不过，全栈 Web 开发并不要求栈的所有层都使用同一种编程语言（JavaScript）。

过去开发者更常专攻栈中的某一层，比如后端。后端和前端的技术差别很大。随着全栈潮流的兴起，开发者精通应用的所有层和数据库已经很常见。全栈开发者往往还必须具备足够的配置和运维技能，才能运营自己的应用，比如在云上运行。

### JavaScript 疲劳

全栈 Web 开发在很多方面都很有挑战性。事情同时在很多地方发生，调试比普通的桌面应用难得多。JavaScript 的行为并不总如你所料（和很多其他语言相比），它的运行时环境以异步方式工作，这会带来各种各样的难题。在 Web 上通信需要了解 HTTP 协议。还得处理数据库以及服务器的管理和配置。最好还懂点 CSS，让应用至少能看得过去。

JavaScript 的世界发展很快，这本身又带来一系列挑战。工具、库和语言本身都在不断演进。有些人开始厌倦这种没完没了的变化，还给它起了个名字：<em>JavaScript 疲劳</em>（JavaScript fatigue）。参见 [auth0 上的《How to Manage JavaScript Fatigue》](https://auth0.com/blog/how-to-manage-javascript-fatigue/)或 [Medium 上的《JavaScript fatigue》](https://medium.com/@ericclemmons/javascript-fatigue-48d4011b6fc4)。

在本课程中，你自己也会尝到 JavaScript 疲劳的滋味。幸运的是，有几种办法能让学习曲线平缓一些，我们可以从写代码而不是搞配置开始。配置没法完全避开，但接下来几周我们可以绕开最糟的配置地狱，愉快地向前推进。

<div class="tasks">
  <h3>练习 0.1.-0.6.</h3>

练习通过 GitHub 提交，并在[提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)的「my submissions」标签页中把练习标记为已完成。

你可以把所有练习提交到同一个仓库，也可以用多个不同的仓库。如果把不同部分的练习提交到同一个仓库，请给目录起好名字。如果用私有仓库提交练习，请把 _mattiluukkainen_ 添加为协作者。

给提交仓库里的目录命名，一种好办法如下：

```text
part0
part1
  courseinfo
  unicafe
  anecdotes
part2
  courseinfo
  phonebook
  countries
```

也就是说，每个部分有自己的目录，里面为每组练习（比如第 1 部分的 unicafe 练习）各建一个目录。

练习**一次提交一个部分**。某个部分的练习一旦提交，就不能再补交该部分漏掉的练习。

<h4>0.1: HTML</h4>

阅读 Mozilla 的这篇教程，复习 HTML 基础：[HTML 教程](https://developer.mozilla.org/en-US/docs/Learn/Getting_started_with_the_web/HTML_basics)。

<i>本练习不用提交到 GitHub，读完教程就够了</i>

<h4>0.2: CSS</h4>

阅读 Mozilla 的这篇教程，复习 CSS 基础：[CSS 教程](https://developer.mozilla.org/en-US/docs/Learn/Getting_started_with_the_web/CSS_basics)。

<i>本练习不用提交到 GitHub，读完教程就够了</i>

<h4>0.3: HTML 表单</h4>

阅读 Mozilla 的教程 [Your first form](https://developer.mozilla.org/en-US/docs/Learn/HTML/Forms/Your_first_HTML_form)，学习 HTML 表单的基础知识。

<i>本练习不用提交到 GitHub，读完教程就够了</i>

<h4>0.4: 新笔记流程图</h4>

在[回顾：加载一个包含 JavaScript 的页面](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#loading-a-page-containing-java-script-review)一节中，打开页面 <https://studies.cs.helsinki.fi/exampleapp/notes> 引发的一连串事件画成了一张[时序图](https://www.geeksforgeeks.org/unified-modeling-language-uml-sequence-diagrams/)

这张图是用 [Mermaid](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams) 语法写成的 GitHub Markdown 文件，如下：

```text
sequenceDiagram
    participant browser
    participant server

    browser->>server: GET https://studies.cs.helsinki.fi/exampleapp/notes
    activate server
    server-->>browser: HTML document
    deactivate server

    browser->>server: GET https://studies.cs.helsinki.fi/exampleapp/main.css
    activate server
    server-->>browser: the css file
    deactivate server

    browser->>server: GET https://studies.cs.helsinki.fi/exampleapp/main.js
    activate server
    server-->>browser: the JavaScript file
    deactivate server

    Note right of browser: The browser starts executing the JavaScript code that fetches the JSON from the server

    browser->>server: GET https://studies.cs.helsinki.fi/exampleapp/data.json
    activate server
    server-->>browser: [{ "content": "HTML is easy", "date": "2023-1-1" }, ... ]
    deactivate server

    Note right of browser: The browser executes the callback function that renders the notes
```

**画一张类似的图**，描述用户在页面 <https://studies.cs.helsinki.fi/exampleapp/notes> 上往文本框里写点内容、点击 <i>Save</i> 按钮创建新笔记的情形。

如有需要，用注释在图上标出浏览器或服务器上的操作。

不一定要画时序图。只要能合理地呈现这些事件，什么形式都可以。

完成本题和后面两题所需的全部信息，都能在[这一节](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#forms-and-http-post)的正文里找到。
这些练习的用意是让你把正文再读一遍，想清楚其中发生了什么。不必去读应用的[代码](https://github.com/mluukkai/example_app)，当然想读也可以。

画图用什么程序都行，不过最简单、最好的办法大概是用 [Mermaid](https://github.com/mermaid-js/mermaid#sequence-diagram-docs---live-editor) 语法，现在 [GitHub](https://github.blog/2022-02-14-include-diagrams-markdown-files-mermaid/) 的 Markdown 页面已经支持它了！

<h4>0.5: 单页应用流程图</h4>

画一张图，描述用户访问笔记应用的[单页应用](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#single-page-app)版本 <https://studies.cs.helsinki.fi/exampleapp/spa> 时的情形。

<h4>0.6: 单页应用中新建笔记流程图</h4>

画一张图，描述用户用单页版应用创建新笔记的情形。

这是最后一道练习，现在该把答案推送到 GitHub，并在[提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)中把练习标记为已完成了。

</div>

> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

在我们正式开始编程之前，先简单看一个样例应用<https://studies.cs.helsinki.fi/exampleapp>，了解一些 Web 开发的原则。

这个应用只是为了演示课程的一些基本概念，绝不是一个现代 Web 应用应有的样子。

相反，它展示了一些老旧的网络开发技术，这些技术在今天甚至可以被视作是<i>糟糕的实践</i>。

从[第一章节](https://fullstackopen.com/en/part1)开始，代码将符合现代开发的最佳实践。

在浏览器中打开[示例应用](https://studies.cs.helsinki.fi/exampleapp)。有时打开需要等一会儿。

**Web 开发的第一原则**。始终打开你的网络浏览器上的开发者控制台。在macOS上，通过_F12_或同时按下_option-cmd-i_来打开控制台。  在Windows或Linux上，通过_F12_或同时按_ctrl-shift-i_来打开控制台。控制台也可以通过[上下文菜单](https://en.wikipedia.org/wiki/Menu_key)打开。

在开发 Web 应用时，请记住<i>始终</i>保持打开开发者控制台。

开发者控制台如下图所示：

![A screenshot of the developer tools open in a browser](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/1e.png)

确保<i>Network（网络）</i>标签打开，并选中<i>Disable cache（禁用缓存）</i>选项，如图。<i>Preserve log（保存日志）</i>也很有用：它可以在重新加载页面时保存应用打印的日志。

**NB:**在开发中，最重要的标签是<i>Console（控制台）</i>标签。然而，在这个介绍中，我们将大量使用<i>Network</i>标签。

### HTTP GET

服务器和 Web 浏览器使用[HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP)协议相互通信。<i>Network（网络）</i>标签显示了浏览器和服务器的通信方式。

当你重新加载页面时（按F5键或浏览器上的&#8635;符号），控制台将显示有两个事件发生：

- 浏览器已经从服务器获取了<i>studies.cs.helsinki.fi/exampleapp</i>页面的内容

- 并已下载了图片<i>kuva.png</i>。

![Screenshot of the developer console showing these two events](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/2e.png)

在小屏幕上，你可能要放大控制台窗口才能看到这些。

点击第一个事件可以看到更多关于本次请求的细节。

![Detail view of a single event](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/3e.png)

上半部分，<i>General中的内容</i>，显示浏览器使用[GET](https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods/GET)方法向地址<i>https://studies.cs.helsinki.fi/exampleapp</i>发送了一个请求(地址是截图时的，现在已经略有改变)，并且请求是成功的，因为服务器的响应[状态代码](https://en.wikipedia.org/wiki/List_of_HTTP_status_codes) 为200。

浏览器的请求（request）和服务器的响应（response）有几个[头信息](https://en.wikipedia.org/wiki/List_of_HTTP_header_fields)。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/4e.png)

上面的<i>响应头Response headers</i>告诉我们，例如，响应的字节大小，以及响应的确切时间。一个重要的头信息[Content-Type](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Type)告诉我们，响应是一个[utf-8](https://en.wikipedia.org/wiki/UTF-8)格式的文本文件，其内容已经用HTML格式化。这样，浏览器就知道这个响应是一个普通的[HTML](https://en.wikipedia.org/wiki/HTML)页面，并将其 "像一个网页一样" 渲染到浏览器。

<i>Response</i>标签显示了响应数据，是一个普通的HTML页面。<i>body</i>部分决定了渲染到屏幕上的页面的结构。

![Screenshot of the response tab](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/5e.png)

这个页面包含一个[div](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/div)元素，它又包含一个标题，一个指向页面<i>notes</i>的链接，以及一个[img](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/img)标签，并显示创建的笔记数量。

因为有了img标签，浏览器又做了一次<i>HTTP-request</i>，从服务器上获取图片<i>kuva.png</i>。该请求的细节如下。

![Detail view of the second event](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/6e.png)

该请求是向地址<https://studies.cs.helsinki.fi/exampleapp/kuva.png>发出的，方法类型是HTTP GET。响应头告诉我们，响应大小为89350字节，其[内容类型](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Type)为<i>image/png</i>，所以它是一个png图像。浏览器利用这些信息将图像正确地渲染在屏幕上。

在浏览器上打开网页<https://studies.cs.helsinki.fi/exampleap>，所引起的一系列事件构成了以下[时序图](https://www.geeksforgeeks.org/unified-modeling-language-uml-sequence-diagrams/)。

![Sequence diagram of the flow covered above](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/7e.png)

首先，浏览器向服务器发送一个HTTP GET请求，以获取该网页的HTML代码。HTML中的<i>img</i>标签提示浏览器获取图片<i>kuva.png</i>。浏览器将HTML页面和图像渲染到屏幕上。

尽管很难注意到，但在图像从服务器上获取之前，HTML页面就已经开始渲染了。

### Traditional web applications

示例应用的主页运行模式类似<i>传统的Web应用</i>。当进入该页面时，浏览器从服务器上获取描述页面结构的HTML文档，以及文本内容。

服务器以某种方式生成了这个文档。该文档可以是一个保存在服务器目录中的<i>静态</i>文本文件。服务器也可以根据应用代码，例如使用数据库中的数据，动态地形成HTML文档。

示例应用的HTML代码是动态形成的，因为它包含了关于已创建的笔记数量的信息。

主页的HTML代码如下：

```js
const getFrontPageHtml = (noteCount) => {
  return(`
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
`)
}

app.get('/', (req, res) => {
  const page = getFrontPageHtml(notes.length)
  res.send(page)
})
```

你还不需要理解这些代码。

HTML页面的内容已被保存为一个模板字符串，或一个能够运行的字符串，例如，在它中间包含变量。主页中动态变化的部分，即保存的笔记数量（即代码中的<em>notesCount</em>），被模板字符串中的当前笔记数量（即代码中的<em>notes.length</em>）所取代。

在代码中间编写 HTML 当然不是明智的做法，但对于老派的 PHP 程序员来说，这是一种常规操作。

在传统的 web 应用中，浏览器是个“憨憨”。它只从服务器上获取HTML数据，而所有的应用逻辑都在服务器上。服务器可以用Java Spring（如赫尔辛基大学的课程[Web-palvelinohjelmointi](https://courses.helsinki.fi/fi/tkt21007/119558639)）、Python Flask（如课程[tietokantasovellus](https://materiaalit.github.io/tsoha-18/)）或用[Ruby on Rails](http://rubyonrails.org/)来创建，仅举几个例子。

这个例子使用了Node.js的[Express](https://expressjs.com/)。

本课程将使用Node.js和Express来创建网络服务器。

### Running application logic in the browser

保持开发者控制台打开。通过点击🚫符号清空控制台，或者在控制台中输入clear()。

现在当你进入[notes](https://studies.cs.helsinki.fi/exampleapp/notes)页面时，浏览器会做4个HTTP请求。

![Screenshot of the developer console with the 4 requests visible](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/8e.png)

所有的请求都有<i>不同的</i>类型。第一个请求的类型是<i>document</i>。它是页面的HTML代码，看起来如下：

![Detail view of the first request](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/9e.png)

当我们比较浏览器上显示的页面和服务器返回的HTML代码时，我们注意到代码中不包含笔记的列表。

HTML的[head](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/head)部分包含一个[script](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/script)标签，它使浏览器获取了一个名为<i>main.js</i>的JavaScript文件。

该JavaScript代码看起来如下。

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

代码的细节现在并不重要，穿插一些代码，是为了增加图像与文本的趣味性。我们将在[第一章](https://fullstackopen.com/en/part1)中正确地开始编码。这一章节的示例代码实际上与本课程的编码技术完全不相关。

> 有些人可能想问为什么要使用 xhttp 对象而不是使用现代的fetch方法。 这是因为我们不想引入 promise 的概念，而且代码在这一章节只是二等公民。 在第 2 章节中，我们将回过头来用更加现代的方式来向服务器发送请求。

在获取了<i>script</i>标签后，浏览器立即开始执行代码。

最后两行指示浏览器对服务器的地址<i>/data.json</i>进行HTTP GET请求。

```js
xhttp.open('GET', '/data.json', true)
xhttp.send()
```

这是“Network”选项卡上显示的最下面的请求。

我们可以尝试从浏览器直接访问地址<https://studies.cs.helsinki.fi/exampleapp/data.json>。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/10e.png)

在那里我们找到了[JSON](https://en.wikipedia.org/wiki/JSON) "原始数据 "中的笔记。默认情况下，基于Chromium的浏览器在显示JSON数据方面不是太好。可以使用插件来处理格式化问题。例如，在Chrome上安装[JSONVue](https://chrome.google.com/webstore/detail/jsonview/chklaanhfefbnpoihckbnefhakgolnmc)，然后重新加载页面。现在数据已经被很好地格式化了：

![Formatted JSON output](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/11e.png)

因此，上面的笔记页面的JavaScript代码下载了包含笔记的JSON数据，并从笔记内容中形成了一个符号列表。

这是由以下代码完成的：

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

该代码首先创建了一个带有[ul](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/ul)标签的无序列表...

```js
var ul = document.createElement('ul')
ul.setAttribute('class', 'notes')
```

...然后再为每个 Note 加上一个 li-标签。仅将每个 Note 的 content 字段变成了 li-标签 的内容，而原始数据的 timestamps 时间戳在这里并没派上用场。

```js
data.forEach(function(note) {
  var li = document.createElement('li')

  ul.appendChild(li)
  li.appendChild(document.createTextNode(note.content))
})
```

现在在你的开发者控制台打开<i>Console</i>标签。

![Screenshot of the console tab on the developer console](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/12e.png)

通过单击行首的小三角形，可以展开控制台上的文本。

![Screenshot of one of the previously collapsed entries expanded](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/13e.png)

控制台上的这个输出是由代码中的<em>console.log</em>命令引起的：

```js
const data = JSON.parse(this.responseText)
console.log(data)
```

因此，在从服务器接收到数据之后，代码将其打印到了控制台。

在整个课程中，你会经常用到  <i>Console</i> 选项卡和 <em>console.log</em> 命令。

### Event handlers and Callback functions

这段代码的结构有点奇怪。

```js
var xhttp = new XMLHttpRequest()

xhttp.onreadystatechange = function() {
  // code that takes care of the server response
}

xhttp.open('GET', '/data.json', true)
xhttp.send()
```

发送到服务器的请求放在了最后一行，但是处理响应的代码却在上面定义了。这是怎么回事？

```js
xhttp.onreadystatechange = function () {
```

这一行，为进行请求的<em>xhttp</em>对象定义了<i>onreadystatechange</i>事件的<i>event handler</i>。当该对象的状态发生变化时，浏览器会调用事件处理函数。该函数代码检查[readyState](https://developer.mozilla.org/en-US/docs/Web/API/XMLHttpRequest/readyState)是否等于4（描述了<i>操作已经完成</i>的情况），以及响应的HTTP状态代码是否为200。

```js
xhttp.onreadystatechange = function() {
  if (this.readyState == 4 && this.status == 200) {
    // code that takes care of the server response
  }
}
```

调用事件处理程序的机制在JavaScript中非常常见。事件处理函数被称为[回调](https://developer.mozilla.org/en-US/docs/Glossary/Callback_function)函数。应用代码本身并不调用这些函数，但是运行时环境--即浏览器，在适当的时候，即<i>事件</i>发生时，会调用该函数。

### Document Object Model or DOM

我们可以将 html 页面看作隐式树结构。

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

同样的树状结构可以在控制台的<i>Elements元素</i>选项卡上看到。

![A screenshot of the Elements tab of the developer console](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/14e.png)

浏览器的工作，就是基于将HTML元素描绘成一棵树。

文档对象模型Document Object Model，或[DOM](https://en.wikipedia.org/wiki/Document_Object_Model)，是一个应用编程接口(<i>API</i>)，它能够对与网页相对应的<i>元素树</i>进行程序化修改。

上一章介绍的JavaScript代码就是使用DOM-API在页面中添加了一个笔记列表。

下面的代码为变量<em>ul</em>创建了一个新节点，并为其添加了一些子节点。

```js
var ul = document.createElement('ul')

data.forEach(function(note) {
  var li = document.createElement('li')

  ul.appendChild(li)
  li.appendChild(document.createTextNode(note.content))
})
```

最后，变量<em>ul</em>的树枝被连接到整个页面的HTML树中的适当位置。

```js
document.getElementById('notes').appendChild(ul)
```

### Manipulating the document-object from console

一个HTML文档的DOM树的最顶端节点被称为<em>document</em>对象。我们可以使用DOM-API在网页上执行各种操作。你可以通过在控制台标签中输入<em>document</em>来访问<em>document</em>对象。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/15e.png)

让我们从控制台向页面添加一个新的笔记。

首先，我们要从页面上获得笔记的列表。列表在页面的第一个ul-元素中。

```js
list = document.getElementsByTagName('ul')[0]
```

然后创建一个新的li-元素，并在其中添加一些文本内容。

```js
newElement = document.createElement('li')
newElement.textContent = 'Page manipulation from console is easy'
```

然后将新的li-元素加入到列表中。

```js
list.appendChild(newElement)
```

![Screenshot of the page with the new note added to the list](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/16e.png)

虽然页面在你的浏览器上更新，这些变化也不是永久性的。如果页面被重新加载，新的笔记将会消失，因为这些变化没有被推送到服务器上。浏览器获取的JavaScript代码将始终基于来自地址<https://studies.cs.helsinki.fi/exampleapp/data.json>的JSON-数据，来创建笔记列表。

### CSS

笔记页面的HTML代码中的<i>head</i>元素包含一个[link](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/link)标签，它决定了浏览器必须从地址[main.css](https://studies.cs.helsinki.fi/exampleapp/main.css)获取一个[CSS](https://developer.mozilla.org/en-US/docs/Web/CSS)样式表。

层叠样式表Cascading Style Sheets，或称CSS，是一种用来决定网页外观的样式表语言。

获取到的CSS文件看起来如下所示：

```css
.container {
  padding: 10px;
  border: 1px solid;
}

.notes {
  color: blue;
}
```

该文件定义了两个[class selectors类选择器](https://developer.mozilla.org/en-US/docs/Web/CSS/Class_selectors)。这两个选择器用于选择页面的某些部分，并对它们定义样式规则，来装饰它们。

一个类选择器的定义总是以句号开始，并包含类的名称。

这些类是[属性](https://developer.mozilla.org/en-US/docs/Web/HTML/Global_attributes/class)，它可以被添加到HTML元素中。

CSS属性可以在控制台的<i>Elements</i>标签中检查。

![Screenshot of the Elements tab on the developer console](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/17e.png)

最外层的<i>div</i>元素有<i>container</i>类。包含笔记列表的<i>ul</i>元素有<i>notes</i>类。

该CSS规则定义了带有<i>container</i>类的元素，将勾勒出一个1像素宽的[边框](https://developer.mozilla.org/en-US/docs/Web/CSS/border)。它还在元素上设置了10像素的[padding](https://developer.mozilla.org/en-US/docs/Web/CSS/padding)，这在元素的内容和边框之间增加了一些空隙。

第二条CSS规则将笔记的文本颜色设置为蓝色。

除了类之外，HTML元素还可以有其他属性。包含笔记的<i>div</i>元素有一个[id](https://developer.mozilla.org/en-US/docs/Web/HTML/Global_attributes/id)属性。JavaScript代码使用这个id来寻找这个元素。

控制台的<i>Elements</i>标签可以用来改变元素的样式。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/18e.png)

在控制台中所作的改变也不会是永久性的。如果你想做永久的改变，必须把它们保存到服务器上的CSS样式表中。

### Loading a page containing JavaScript - review

让我们回顾一下在浏览器上打开 https://studies.cs.helsinki.fi/exampleapp/notes ，会发生什么。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/19e.png)

- 浏览器使用HTTP GET请求从服务器上获取定义页面内容和结构的HTML代码。

- HTML代码中的链接使浏览器也获取了CSS样式表<i>main.css</i>...

- ...和一个JavaScript代码文件<i>main.js</i>。

- 浏览器执行该JavaScript代码。该代码向地址https://studies.cs.helsinki.fi/exampleapp/data.json 发出HTTP GET请求，该地址

以JSON数据形式返回笔记。

- 当数据被获取后，浏览器执行一个<i>事件处理程序</i>，它使用DOM-API将笔记渲染到页面上。

### Forms and HTTP POST

接下来让我们来看看如何添加一个新的笔记。

笔记页面包含一个[form表单元素](https://developer.mozilla.org/en-US/docs/Learn/HTML/Forms/Your_first_HTML_form)。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/20e.png)

当表单上的按钮被点击时，浏览器将把用户的输入发送到服务器上。让我们打开<i>网络</i>标签，看看提交表单是什么样子。

![Screenshot of the Network tab where the events for submitting the form are shown](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/21e.png)

很惊奇吧，提交表单会引起至少<i>5</i>个HTTP请求。

第一个是表单提交事件。 让我们放大一下:

![Detail view of the first request](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/22e.png)

这是一个[HTTP POST](https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods/POST)请求，指向服务器地址<i>new\_note</i>。服务器回应的是HTTP状态代码302。这是一个[URL重定向](https://en.wikipedia.org/wiki/URL_redirection)，服务器要求浏览器对头信息<i>Location</i>中定义的地址--即地址<i>notes</i>做一个新的HTTP GET请求。

于是，浏览器重新加载了笔记页面。重载又引起了三个HTTP请求：获取样式表（main.css）、JavaScript代码（main.js）和笔记的原始数据（data.json）。

Network选项卡还显示了随表单提交的数据。

注意：对于新版Chrome，Form Data下拉菜单在新的标签Payload内，Payload标签位于Headers标签的右侧。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/23g.png)

表单标签有属性<i>action</i>和<i>method</i>，它们定义了提交表单是以HTTP POST请求的方式完成的，地址为<i>new\_note</i>。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/24e.png)

服务器上负责POST请求的代码非常简单（注意：这个代码在服务器上，而不是在浏览器获取的JavaScript代码上）。

```js
app.post('/new_note', (req, res) => {
  notes.push({
    content: req.body.note,
    date: new Date(),
  })

  return res.redirect('/notes')
})
```

数据被作为POST请求的[body](https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods/POST)发送。

服务器可以通过访问请求对象<em>req</em>的<em>req.body</em>字段来访问这些数据。

服务器创建一个新的Note对象，并将其添加到一个名为<em>notes</em>的数组中。

```js
notes.push({
  content: req.body.note,
  date: new Date(),
})
```

笔记对象有两个字段。<i>content</i>字段包含笔记的实际内容，和<i>date</i>字段包含笔记创建的日期和时间。

服务器不会将新的笔记保存到数据库中，所以当服务器重新启动时，新的笔记会消失。

### AJAX

应用的笔记页面遵循九十年代早期的网络开发风格，"使用Ajax"，它处于2000年初网络技术浪潮的顶峰上。

[AJAX](<https://en.wikipedia.org/wiki/Ajax_（编程）>)(Asynchronous JavaScript and XML)是2005年2月在浏览器技术进步的背景下引入的一个术语，用来描述一种新的革命性的方法，它能够使用包含在HTML中的JavaScript来获取网页内容，而不需要重新渲染网页。

在AJAX时代之前，所有的网页都像我们在本章前面看到的[传统网络应用](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#traditional-web-applications)那样工作。

页面上显示的所有数据都是通过服务器生成的HTML代码获取的。

笔记页面使用AJAX来获取笔记数据。提交表单仍然使用传统的提交网络表单的机制。

应用的URL反映了古老的、无忧无虑的时代。JSON数据从URL <https://studies.cs.helsinki.fi/exampleapp/data.json>中获取，新的笔记被发送到URL <https://studies.cs.helsinki.fi/exampleapp/new_note>中。

现在像这样的URL是不会被接受的，因为它们不遵循公认的[RESTful](https://en.wikipedia.org/wiki/Representational_state_transfer#Applied_to_Web_services)API的惯例，我们将在[第三章](https://fullstackopen.com/en/part3)中进一步研究。

称为AJAX的东西现在已经非常普遍，以至于被认为是理所当然的。这个词已经被遗忘了，新生代甚至没有听说过它。

### Single page app

在我们的示例应用中，主页的工作方式与传统的网页一样。所有的逻辑都在服务器上，而浏览器只按照指示渲染HTML。

笔记页面把生成现有笔记的HTML代码的部分责任交给了浏览器。浏览器通过执行从服务器上获取的JavaScript代码来完成这项任务。这些代码从服务器上获取JSON数据，并使用[DOM-API](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#document-object-model-or-dom)在页面上添加显示笔记的HTML元素。

近年来，出现了创建网络应用的[单页应用](https://en.wikipedia.org/wiki/Single-page_application) (SPA)风格。SPA风格的网站并不像我们的样例应用那样从服务器上单独获取所有的页面，而是只由一个从服务器上获取的HTML页面组成，其内容由在浏览器中执行的JavaScript来操作。

我们应用的笔记页面与SPA风格的应用有一些相似之处，但还没有完全达到目的。尽管渲染笔记的逻辑是在浏览器上运行的，但该页面仍然使用传统的方式来添加新的笔记。数据通过表单提交被发送到服务器，服务器通过<i>redirect</i>指示浏览器重新加载笔记页面。

我们的例子应用的单页应用版本可以在<https://studies.cs.helsinki.fi/exampleapp/spa>找到。

乍看之下，这个应用与之前的应用完全一样。

HTML代码几乎相同，但JavaScript文件不同（<i>spa.js</i>），而且在定义form-tag的方式上有一点变化。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/25e.png)

这个表单没有<i>action</i>或<i>method</i>属性来定义如何和往哪里发送输入数据。

打开<i>网络</i>-标签并清空它。当你现在创建一个新的笔记时，你会发现浏览器只向服务器发送了一个请求。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/26e.png)

发送到地址<i>new\_note\_spa</i>的POST请求包含了新笔记的JSON数据，包含了笔记的内容（<i>content</i>）和时间戳（<i>date</i>）。

```js
{
  content: "single page app does not reload the whole page",
  date: "2019-05-25T15:15:59.905Z"
}
```

请求的<i>Content-Type</i>头告诉服务器，包含的数据是以JSON格式表示的。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/27e.png)

如果没有这个头，服务器将不知道如何正确解析数据。

服务器以状态代码[201 Created](https://httpstatuses.com/201)进行响应。这一次服务器没有要求重定向，浏览器停留在同一个页面上，并且没有再发送HTTP请求。

应用的SPA版本没有以传统方式发送表单数据，而是使用了它从服务器上获取的JavaScript代码。

我们将研究一下这段代码，尽管现在了解它的所有细节并不重要。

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

命令<em>document.getElementById('notes\_form')</em>指示代码从页面上获取表单元素，并注册一个<i>事件处理程序</i>来处理表单提交事件。该事件处理程序立即调用方法<em>e.preventDefault()</em>来阻止表单提交的默认处理。默认方法会将数据发送到服务器并导致一个新的GET请求，这是我们不希望发生的。

然后事件处理函数创建了一个新的笔记，用<em>notes.push(note)</em>命令将其添加到笔记列表中，重新渲染页面上的笔记列表，并将新笔记发送到服务器。

发送笔记到服务器的代码如下。

```js
var sendToServer = function(note) {
  var xhttpForPost = new XMLHttpRequest()
  // ...

  xhttpForPost.open('POST', '/new_note_spa', true)
  xhttpForPost.setRequestHeader(
    'Content-type', 'application/json'
  )
  xhttpForPost.send(JSON.stringify(note))
}
```

该代码确定数据将以HTTP POST请求发送，数据类型为JSON。数据类型由<i>Content-type</i>头决定。然后，数据被作为JSON-字符串发送。

应用代码可在<https://github.com/mluukkai/example_app>中找到。

值得记住的是，这个应用只是为了演示课程的概念。代码在某种程度上遵循了不良的开发风格，在创建你自己的应用时，不应作为一个例子来使用。所用的URL也是如此。发送新笔记的URL <i>new\_note\_spa</i>并不符合当前的最佳实践。

### JavaScript-libraries

这个示例应用是用所谓的[vanilla JavaScript](https://www.freecodecamp.org/news/is-vanilla-javascript-worth-learning-absolutely-c2c67140ac34/)完成的，只使用DOM-API和JavaScript来操作页面的结构。

与其只使用JavaScript和DOM-API，不如使用包含更简易工具的库，与DOM-API相比更容易操作，通常用于操作页面。这些库中一个一直很流行的是[jQuery](https://jquery.com/)。

jQuery是早在网络应用主要遵循服务器生成HTML页面的传统风格时开发的，这种风格的功能通过在浏览器端使用 JavaScript 搭配使用 jQuery 来增强。jQuery成功的原因之一是其所谓的跨浏览器兼容性。这个库无论在哪种浏览器或制造它的公司都能工作，所以不需要针对浏览器的解决方案。如今，考虑到JavaScript的发展，使用jQuery就不那么合理了，最流行的浏览器一般都能很好地支持基本功能。

单页应用的兴起带来了几种比jQuery更 "现代 "的网页开发方式。第一波开发者的最爱是[BackboneJS](http://backbonejs.org/)。之后，2012年谷歌[推出](https://github.com/angular/angular.js/blob/master/CHANGELOG.md#100-temporal-domination-2012-06-13)的[AngularJS](https://angularjs.org/)，迅速成为现代网页开发的事实标准。

然而，2014年10月，在[Angular团队宣布对第一版的支持将结束](https://jaxenter.com/angular-2-0-announcement-backfires-112127.html)且Angular 2将不会向后兼容第一版后，Angular的人气骤降。Angular 2和较新的版本并没有得到太热烈的欢迎。

目前最流行的实现网络应用逻辑的浏览器端的工具是Facebook's [React](https://reactjs.org/)库。

在本课程中，我们将熟悉React和[Redux](https://github.com/reactjs/redux)库，它们经常被一起使用。

React的地位似乎很强大，但JavaScript的世界是不断变化的。例如，最近一个新来者--[VueJS](https://vuejs.org/)--已经吸引了一些人的兴趣。

### Full stack web development

课程名称里的<i>全栈网络开发</i>是什么意思？全栈是一个人人都在谈论的流行语，而没有人真正知道它的含义。或者说，至少对这个词没有一个公认的定义。

实际上，所有的网络应用都有（至少）两个 "层"：浏览器更接近最终用户，是最上面的一层，而服务器是下面的一层。在服务器下面通常还有一个数据库层。因此，我们可以把网络应用的<i>架构</i>看作是一种层的<i>堆栈</i>。

通常，我们还谈论[前端和后端](https://en.wikipedia.org/wiki/Front_and_back_ends)。浏览器是前端，在浏览器上运行的JavaScript是前端代码。另一边，服务器则是后端。

在本课程中，全栈网络开发意味着我们关注应用的所有部分：前端、后端和数据库。有时，服务器上的软件和它的操作系统也被看作是堆栈的一部分，但我们不会去研究这些。

我们将使用[Node.js](https://nodejs.org/en/)运行环境，用JavaScript做后端编码。在堆栈的多个层上使用相同的编程语言给全栈网络开发带来了一个全新的维度。然而，全栈网络开发并不要求所有的栈都使用相同的编程语言（JavaScript）。

过去，开发人员专门从事堆栈的某一层，例如后端，是比较常见的。后端和前端的技术是完全不同的。随着全栈趋势的发展，开发人员熟练掌握应用和数据库的所有层已经成为普遍现象。通常情况下，全栈开发人员还必须有足够的配置和管理技能来操作他们的应用，例如上云。

### JavaScript fatigue

全栈网络开发在许多方面都具有挑战性。在许多地方会有突发情况，并且调试起来比普通桌面应用要困难得多。JavaScript (与许多其他语言相比) 并不总是像你期望的那样工作，其运行时环境的异步工作方式带来了各种各样的挑战。网络中的通信要求对 HTTP 协议的知识储备。另外，还必须处理数据库、服务器管理和配置。了解足够的 CSS 至少在一定程度上能够使应用显得好看。

JavaScript的世界发展迅速，这给它自身带来了一系列的挑战。工具、库和语言本身都在不断发展。有些人开始对这种不断的变化感到厌倦，并为此创造了一个术语：<em>JavaScript疲劳</em>。可以阅读[auth0上的如何管理JavaScript疲劳](https://auth0.com/blog/how-to-manage-javascript-fatigue/) 或[Medium上的JavaScript疲劳](https://medium.com/@ericclemmons/javascript-fatigue-48d4011b6fc4)。

在这个课程中，你自己也会遭受到JavaScript的疲劳。幸运的是，有一些方法可以使学习曲线变得平滑，我们可以从编码而不是配置开始。我们不能完全避免配置，但我们可以在接下来的几周里愉快地推进，同时避开最糟糕的配置地狱。

<div class="tasks">

<h3>练习0.1.-0.6.</h3>

练习通过GitHub提交，并在[提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)中标记练习完成。

你可以将所有的练习提交到同一个仓库，或者使用多个不同的仓库。如果你将不同部分的练习提交到同一个仓库中，请将你的目录命名好。如果你使用一个私人仓库来提交练习，把_mattiluukkainen_作为合作者加入其中。

在你的提交仓库中命名目录的一个好方法如下：

```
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

也就是，每个章节都有自己的目录，其中包含每个练习集的目录（如第一章节的unicafe练习）。

练习是**一次提交一个章节的**。当你提交了一个章节的练习，你就不能再提交该章节任何遗漏的练习。

<h4>0.1: HTML</h4>

通过阅读Mozilla的这个教程来复习HTML的基础知识：[HTML教程](https://developer.mozilla.org/en-US/docs/Learn/Getting_started_with_the_web/HTML_basics)。

这个练习不用提交GitHub，仅仅阅读教程即可。

<h4>0.2: CSS</h4> 

通过阅读Mozilla的这个教程来复习CSS的基础知识：[CSS教程](https://developer.mozilla.org/en-US/docs/Learn/Getting_started_with_the_web/CSS_basics)。

这个练习不用提交GitHub，仅仅阅读教程即可。

<h4>0.3: HTML表单</h4> 

通过阅读Mozilla的教程[你的第一个表单](https://developer.mozilla.org/en-US/docs/Learn/HTML/Forms/Your_first_HTML_form)来了解HTML表单的基础知识。

这个练习不用提交GitHub，仅仅阅读教程即可。

<h4>0.4: 新的笔记</h4>

在[加载含有JavaScript的页面-回顾](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#loading-a-page-containing-java-script-review)一章中，打开页面<https://studies.cs.helsinki.fi/exampleapp/notes>所引起的事件链被描绘成一个[时序图](https://www.geeksforgeeks.org/unified-modeling-language-uml-sequence-diagrams/)。

该图是使用[websequencediagrams](https://www.websequencediagrams.com)服务制作的，如下：

```
browser->server: HTTP GET https://studies.cs.helsinki.fi/exampleapp/notes
server-->browser: HTML-code
browser->server: HTTP GET https://studies.cs.helsinki.fi/exampleapp/main.css
server-->browser: main.css
browser->server: HTTP GET https://studies.cs.helsinki.fi/exampleapp/main.js
server-->browser: main.js

note over browser:
browser starts executing js-code
that requests JSON data from server
end note

browser->server: HTTP GET https://studies.cs.helsinki.fi/exampleapp/data.json
server-->browser: [{ content: "HTML is easy", date: "2019-05-23" }, ...]

note over browser:
browser executes the event handler
that renders notes to display
end note
```

**创建一个类似的图**，描述当用户通过文本框输入一些内容并点击<i>submit</i>按钮后在<https://studies.cs.helsinki.fi/exampleapp/notes>页面上创建一个新笔记的情况。

如果有必要，将浏览器或服务器上的操作显示为图中的注释。

该图不一定是一个时序图，任何合理的呈现事件的方式都是可以的。

做这个练习以及接下来的另外两个练习所必要的信息都可以从[本章](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#forms-and-http-post)的正文中找到。

这些练习的目的是再一次通读文本，并思考其中的内容。阅读应用的[代码](https://github.com/mluukkai/example_app)不是必须的，但当然也可以。

<h4>0.5: 单页应用</h4>

创建一个图表，描述用户进入[单页应用](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#single-page-app)版本的笔记应用的情况，网址为<https://studies.cs.helsinki.fi/exampleapp/spa>。

<h4>0.6: 新的笔记</h4>

创建一个图表，描述用户使用单页版应用创建新笔记的情况。

这是最后一个练习，是时候把你的答案推送到GitHub，并在[提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)中标记练习完成。

</div>

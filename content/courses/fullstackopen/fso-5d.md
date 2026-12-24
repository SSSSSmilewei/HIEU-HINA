> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

到目前为止，我们用集成测试在 API 层面把后端作为整体测试过，也用单元测试测过一些前端组件。

接下来，我们看一种用<i>端到端</i>（End to End，E2E）测试来测试[整个系统](https://en.wikipedia.org/wiki/System_testing)的方法。

我们可以借助浏览器和测试库对 Web 应用做 E2E 测试。可用的库有多个，例如 [Selenium](http://www.seleniumhq.org/)，它几乎可以配合任何浏览器使用。
浏览器方面的另一种选择是所谓的[无头浏览器（headless browser）](https://en.wikipedia.org/wiki/Headless_browser)，即没有图形界面的浏览器。例如 Chrome 就可以以无头模式运行。

E2E 测试可能是最有用的一类测试，因为它通过与真实用户相同的界面来测试系统。

它也确实有一些缺点。配置 E2E 测试比单元测试或集成测试更有挑战性。它往往也相当慢，对于大型系统，执行时间可能长达几分钟甚至几小时。这对开发很不利，因为写代码时，能尽可能频繁地运行测试是有益的，以防代码出现[回归](https://en.wikipedia.org/wiki/Regression_testing)。

E2E 测试还可能[不稳定（flaky）](https://hackernoon.com/flaky-tests-a-war-that-never-ends-9aa32fdef359)。
有些测试可能这次通过、下次失败，哪怕代码完全没变。

目前做端到端测试最容易上手的两个库，大概是 [Playwright](https://playwright.dev/) 和 [Cypress](https://www.cypress.io/)。

从 [npmtrends.com](https://npmtrends.com/cypress-vs-playwright) 的统计可以看到，Playwright 的下载量在 2024 年超过了 Cypress，热度还在持续上升：

![npm trends 上 cypress 与 playwright 的对比](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/pwc.png)

本课程多年来一直使用 Cypress。现在我们选择 Playwright。

[Playwright](https://playwright.dev/) 是端到端测试领域的新秀，从 2023 年末开始热度爆发式增长。就易用性而言，Playwright 与 Cypress 大致相当。两个库的工作方式略有不同。Cypress 与大多数适合做 E2E 测试的库截然不同，因为 Cypress 的测试完全在浏览器内部运行。Playwright 的测试则在 Node 进程中执行，这个进程通过编程接口连接到浏览器。

现在来探索 Playwright。

### 初始化测试

与后端测试或 React 前端的单元测试不同，端到端测试不需要和代码放在同一个 npm 项目里。我们用 _npm init_ 命令为 E2E 测试单独建一个完全独立的项目。然后在新项目目录中运行下面的命令安装 Playwright：

```js
npm init playwright@latest
```

安装脚本会问几个问题，按如下方式回答：

![回答依次为 javascript、tests、false、true](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/play0.png)

注意，安装 Playwright 时，你的操作系统可能不支持它提供的全部浏览器，你可能会看到如下错误信息：

```
Webkit 18.0 (playwright build v2070) downloaded to /home/user/.cache/ms-playwright/webkit-2070
Playwright Host validation warning: 
╔══════════════════════════════════════════════════════╗
║ Host system is missing dependencies to run browsers. ║
║ Missing libraries:                                   ║
║     libicudata.so.66                                 ║
║     libicui18n.so.66                                 ║
║     libicuuc.so.66                                   ║
║     libjpeg.so.8                                     ║
║     libwebp.so.6                                     ║
║     libpcre.so.3                                     ║
║     libffi.so.7                                      ║
╚══════════════════════════════════════════════════════╝
```

如果是这样，可以在 _package.json_ 中用 `--project=` 指定要测试的浏览器：

```js
    "test": "playwright test --project=chromium --project=firefox",
```

或者从 _playwright.config.js_ 文件中删掉有问题的浏览器条目：

```js
  projects: [
    // ...
    //{
    //  name: 'webkit',
    //  use: { ...devices['Desktop Safari'] },
    //},
    // ...
  ]
```

在 _package.json_ 中定义运行测试和查看测试报告的 npm 脚本：

```js
{
  // ...
  "scripts": {
    "test": "playwright test",
    "test:report": "playwright show-report"
  },
  // ...
}
```

安装过程中，控制台会打印如下内容：

```
And check out the following files:
  - ./tests/example.spec.js - Example end-to-end test
  - ./tests-examples/demo-todo-app.spec.js - Demo Todo App end-to-end tests
  - ./playwright.config.js - Playwright Test configuration
```

也就是安装时为项目生成的几个示例测试的位置。

运行测试：

```bash
$ npm test

> notes-e2e@1.0.0 test
> playwright test

Running 6 tests using 5 workers
  6 passed (3.9s)

To open last HTML report run:

  npx playwright show-report
```

测试通过了。要打开更详细的测试报告，可以用输出中建议的命令，或者用我们刚定义的 npm 脚本：

```
npm run test:report
```

也可以用下面的命令通过图形界面运行测试：

```
npm run test -- --ui
```

tests/example.spec.js 文件中的示例测试是这样的：

```js
// @ts-check
import { test, expect } from '@playwright/test';

test('has title', async ({ page }) => {
  await page.goto('https://playwright.dev/'); // highlight-line

  // Expect a title "to contain" a substring.
  await expect(page).toHaveTitle(/Playwright/);
});

test('get started link', async ({ page }) => {
  await page.goto('https://playwright.dev/');

  // Click the get started link.
  await page.getByRole('link', { name: 'Get started' }).click();

  // Expects page to have a heading with the name of Installation.
  await expect(page.getByRole('heading', { name: 'Installation' })).toBeVisible();
});
```

测试函数的第一行表明，测试的是 https://playwright.dev/ 这个页面。

### 测试我们自己的代码

现在删掉示例测试，开始测试我们自己的应用。

Playwright 测试假定执行测试时被测系统已经在运行。与后端集成测试之类不同，Playwright 测试在测试过程中<i>不会启动</i>被测系统。

为<i>后端</i>添加一个 npm 脚本，让它能以测试模式启动，也就是让 <i>NODE\_ENV</i> 取值为 <i>test</i>。

```js
{
  // ...
  "scripts": {
    "start": "cross-env NODE_ENV=production node index.js",
    "dev": "cross-env NODE_ENV=development node --watch index.js",
    "test": "cross-env NODE_ENV=test node --test",
    "lint": "eslint .",
    // ...
    "start:test": "cross-env NODE_ENV=test node --watch index.js" // highlight-line
  },
  // ...
}
```

启动前端和后端，为应用创建第一个测试文件 <code>tests/note\_app.spec.js</code>：

```js
const { test, expect } = require('@playwright/test')

test('front page can be opened', async ({ page }) => {
  await page.goto('http://localhost:5173')

  const locator = page.getByText('Notes')
  await expect(locator).toBeVisible()
  await expect(page.getByText('Note app, Department of Computer Science, University of Helsinki 2024')).toBeVisible()
})
```

测试首先用 [page.goto](https://playwright.dev/docs/writing-tests#navigation) 方法打开应用。然后用 [page.getByText](https://playwright.dev/docs/api/class-page#page-get-by-text) 获取一个[定位器（locator）](https://playwright.dev/docs/locators)，它对应包含文本 <i>Notes</i> 的元素。

[toBeVisible](https://playwright.dev/docs/api/class-locatorassertions#locator-assertions-to-be-visible) 方法确保定位器对应的元素在页面上可见。

第二项检查没有使用辅助变量。

测试失败了，因为测试里写了一个旧的年份。Playwright 在浏览器中打开测试报告，可以清楚看到它实际上用三种不同的浏览器执行了测试：Chrome、Firefox 和 Webkit（即 Safari 使用的浏览器引擎）：

![测试报告显示测试在三种浏览器上都失败](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/play2.png)

点击某个浏览器的报告，可以看到更详细的错误信息：

![测试错误信息](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/play3a.png)

从大局看，用三种常用浏览器引擎都测一遍当然很好，但这样很慢，开发测试时最好主要只用一种浏览器跑。可以用命令行参数指定要使用的浏览器引擎：

```js
npm test -- --project chromium
```

现在把测试改成正确的年份，并给测试加一个 _describe_ 块：

```js
const { test, describe, expect } = require('@playwright/test')

describe('Note app', () => {  // highlight-line
  test('front page can be opened', async ({ page }) => {
    await page.goto('http://localhost:5173')

    const locator = page.getByText('Notes')
    await expect(locator).toBeVisible()
    await expect(page.getByText('Note app, Department of Computer Science, University of Helsinki 2025')).toBeVisible()
  })
})
```

继续之前，我们再把测试弄坏一次。可以注意到，测试通过时执行得相当快，不通过时则慢得多。原因是 Playwright 的策略是一直等待要查找的元素，直到[它渲染出来并且可以操作](https://playwright.dev/docs/actionability)。如果找不到元素，就抛出 _TimeoutError_，测试失败。Playwright 默认等待元素 5 秒或 30 秒，[取决于测试中使用的函数](https://playwright.dev/docs/test-timeouts#introduction)。

开发测试时，把等待时间缩短到几秒可能更明智。根据[文档](https://playwright.dev/docs/test-timeouts)，可以像下面这样修改 _playwright.config.js_ 文件：

```js
export default defineConfig({
  // ...
  timeout: 3000, // highlight-line
  fullyParallel: false, // highlight-line
  workers: 1, // highlight-line
  // ...
})
```

我们还对文件做了另外两处改动，指定所有测试[一次执行一个](https://playwright.dev/docs/test-parallel)。默认配置下测试是并行执行的，而我们的测试要用数据库，并行执行会出问题。

### 填写表单

我们来写一个尝试登录应用的新测试。假设数据库里存有一个用户，用户名 <i>mluukkai</i>，密码 <i>salainen</i>。

先打开登录表单。

```js
describe('Note app', () => {
  // ...

  test('user can log in', async ({ page }) => {
    await page.goto('http://localhost:5173')

    await page.getByRole('button', { name: 'login' }).click()
  })
})
```

测试首先用 [page.getByRole](https://playwright.dev/docs/api/class-page#page-get-by-role) 方法根据文本取到按钮。该方法返回与 Button 元素对应的 [Locator](https://playwright.dev/docs/api/class-locator)。按按钮用 Locator 的 [click](https://playwright.dev/docs/api/class-locator#locator-click) 方法完成。

开发测试时，可以使用 Playwright 的 [UI 模式](https://playwright.dev/docs/test-ui-mode)，即图形界面版本。像下面这样以 UI 模式启动测试：

```
npm test -- --ui
```

现在可以看到测试找到了按钮

![测试笔记应用时 playwright UI 渲染出应用](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/play4.png)

点击之后表单出现

![playwright UI 渲染出笔记应用的登录表单](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/play5.png)

表单打开后，测试应当找到文本框，并在里面输入用户名和密码。先尝试用 [page.getByRole](https://playwright.dev/docs/api/class-page#page-get-by-role) 方法：

```js
describe('Note app', () => {
  // ...

  test('user can log in', async ({ page }) => {
    await page.goto('http://localhost:5173')

    await page.getByRole('button', { name: 'login' }).click()
    await page.getByRole('textbox').fill('mluukkai')  // highlight-line
  })
})
```

结果报错了：

```bash
Error: locator.fill: Error: strict mode violation: getByRole('textbox') resolved to 2 elements:
  1) <input value=""/> aka locator('div').filter({ hasText: /^username$/ }).getByRole('textbox')
  2) <input value="" type="password"/> aka locator('input[type="password"]')
```

现在的问题是 _getByRole_ 找到了两个文本框，调用 [fill](https://playwright.dev/docs/api/class-locator#locator-fill) 方法就会失败，因为它假定只找到一个文本框。一种绕过办法是使用 [first](https://playwright.dev/docs/api/class-locator#locator-first) 和 [last](https://playwright.dev/docs/api/class-locator#locator-last) 方法：

```js
describe('Note app', () => {
  // ...

  test('user can log in', async ({ page }) => {
    await page.goto('http://localhost:5173')

    await page.getByRole('button', { name: 'login' }).click()
    // highlight-start
    await page.getByRole('textbox').first().fill('mluukkai')
    await page.getByRole('textbox').last().fill('salainen')
    await page.getByRole('button', { name: 'login' }).click()
  
    await expect(page.getByText('Matti Luukkainen logged in')).toBeVisible()
    // highlight-end
  })
})
```

在文本框中输入后，测试按下 _login_ 按钮，并检查应用是否在屏幕上渲染出已登录用户的信息。

如果文本框超过两个，光靠 _first_ 和 _last_ 方法就不够了。一种办法是用 [all](https://playwright.dev/docs/api/class-locator#locator-all) 方法，它把找到的定位器变成可以按下标访问的数组：

```js
describe('Note app', () => {
  // ...
  test('user can log in', async ({ page }) => {
    await page.goto('http://localhost:5173')

    await page.getByRole('button', { name: 'login' }).click()
    // highlight-start
    const textboxes = await page.getByRole('textbox').all()

    await textboxes[0].fill('mluukkai')
    await textboxes[1].fill('salainen')
    // highlight-end

    await page.getByRole('button', { name: 'login' }).click()
  
    await expect(page.getByText('Matti Luukkainen logged in')).toBeVisible()
  })  
})
```

这个版本和前一个版本的测试都能工作。但两者都有问题：如果注册表单改动了，测试可能就坏掉，因为它们依赖各字段在页面上按特定顺序排列。

如果某个元素在测试中很难定位，可以给它单独加一个 <i>test-id</i> 属性，然后在测试中用 [getByTestId](https://playwright.dev/docs/api/class-page#page-get-by-test-id) 方法查找。

现在我们利用登录表单中已有的元素。登录表单的输入框都配了唯一的 <i>label</i>：

```js
// ...
<form onSubmit={handleSubmit}>
  <div>
    <label> // highlight-line
      username // highlight-line
      <input
        type="text"
        value={username}
        onChange={handleUsernameChange}
      />
    </label> // highlight-line
  </div>
  <div>
    <label> // highlight-line
      password // highlight-line
      <input
        type="password"
        value={password}
        onChange={handlePasswordChange}
      />
    </label> // highlight-line
  </div>
  <button type="submit">login</button>
</form>
// ...
```

测试中定位输入框，可以也应当借助 <i>label</i>，用 [getByLabel](https://playwright.dev/docs/api/class-page#page-get-by-label) 方法：

```js
describe('Note app', () => {
  // ...

  test('user can log in', async ({ page }) => {
    await page.goto('http://localhost:5173')

    await page.getByRole('button', { name: 'login' }).click()
    await page.getByLabel('username').fill('mluukkai') // highlight-line
    await page.getByLabel('password').fill('salainen')  // highlight-line
  
    await page.getByRole('button', { name: 'login' }).click() 
  
    await expect(page.getByText('Matti Luukkainen logged in')).toBeVisible()
  })
})
```

定位元素时，应尽量利用界面上用户可见的内容，因为这最能模拟用户在使用应用时实际找到目标输入框的方式。

注意，要让测试在这一步通过，后端的 <i>test</i> 数据库里必须有一个用户名为 <i>mluukkai</i>、密码为 <i>salainen</i> 的用户。需要的话先创建一个！

### 测试初始化

两个测试的开头一样，都是打开页面 <i>http://localhost:5173</i>，所以建议把公共部分提取到每个测试之前执行的 <i>beforeEach</i> 块里：

```js
const { test, describe, expect, beforeEach } = require('@playwright/test')

describe('Note app', () => {
  // highlight-start
  beforeEach(async ({ page }) => {
    await page.goto('http://localhost:5173')
  })
  // highlight-end

  test('front page can be opened', async ({ page }) => {
    const locator = page.getByText('Notes')
    await expect(locator).toBeVisible()
    await expect(page.getByText('Note app, Department of Computer Science, University of Helsinki 2025')).toBeVisible()
  })

  test('user can log in', async ({ page }) => {
    await page.getByRole('button', { name: 'login' }).click()
    await page.getByLabel('username').fill('mluukkai')
    await page.getByLabel('password').fill('salainen')
    await page.getByRole('button', { name: 'login' }).click()
    await expect(page.getByText('Matti Luukkainen logged in')).toBeVisible()
  })
})
```

### 测试创建笔记

接下来写一个向应用添加新笔记的测试：

```js
const { test, describe, expect, beforeEach } = require('@playwright/test')

describe('Note app', () => {
  // ...

  describe('when logged in', () => {
    beforeEach(async ({ page }) => {
      await page.getByRole('button', { name: 'login' }).click()
      await page.getByLabel('username').fill('mluukkai')
      await page.getByLabel('password').fill('salainen')
      await page.getByRole('button', { name: 'login' }).click()
    })

    test('a new note can be created', async ({ page }) => {
      await page.getByRole('button', { name: 'new note' }).click()
      await page.getByRole('textbox').fill('a note created by playwright')
      await page.getByRole('button', { name: 'save' }).click()
      await expect(page.getByText('a note created by playwright')).toBeVisible()
    })
  })  
})
```

这个测试定义在自己的 _describe_ 块里。创建笔记要求用户已登录，这在 _beforeEach_ 块中处理。

测试假定创建新笔记时页面上只有一个输入框，所以这样查找它：

```js
page.getByRole('textbox')
```

如果字段更多，测试就会坏掉。因此，给表单输入框加一个 <i>test-id</i>，在测试中按这个 id 查找，可能更好。

**注意：**这个测试只有第一次能通过。原因是它的期望

```js
await expect(page.getByText('a note created by playwright')).toBeVisible()
```

在应用中多次创建同一条笔记时会出问题。下一章会解决。

测试的结构是这样的：

```js
const { test, describe, expect, beforeEach } = require('@playwright/test')

describe('Note app', () => {
  // ....

  test('user can log in', async ({ page }) => {
    await page.getByRole('button', { name: 'login' }).click()
    await page.getByLabel('username').fill('mluukkai')
    await page.getByLabel('password').fill('salainen')
    await page.getByRole('button', { name: 'login' }).click()
    await expect(page.getByText('Matti Luukkainen logged in')).toBeVisible()
  })

  describe('when logged in', () => {
    beforeEach(async ({ page }) => {
      await page.getByRole('button', { name: 'login' }).click()
      await page.getByLabel('username').fill('mluukkai')
      await page.getByLabel('password').fill('salainen')
      await page.getByRole('button', { name: 'login' }).click()
    })

    test('a new note can be created', async ({ page }) => {
      await page.getByRole('button', { name: 'new note' }).click()
      await page.getByRole('textbox').fill('a note created by playwright')
      await page.getByRole('button', { name: 'save' }).click()
      await expect(page.getByText('a note created by playwright')).toBeVisible()
    })
  })
})
```

由于我们禁止了测试并行运行，Playwright 按测试在代码中出现的顺序运行它们。也就是说，先执行 <i>user can log in</i>，用户在其中登录应用。然后执行 <i>a new note can be created</i>，它的 <i>beforeEach</i> 块里也做了一次登录。为什么要这样？前一个测试不是已经让用户登录了吗？不是的，因为<i>每个</i>测试都从浏览器的「零状态」开始执行，之前的测试对浏览器状态所做的一切改动都会被重置。

### 控制数据库状态

如果测试需要能够修改服务器的数据库，情况立刻变得更复杂。理想情况下，每次运行测试时服务器的数据库都应该相同，这样测试才能可靠、方便地重复执行。

和单元测试、集成测试一样，E2E 测试最好在运行前清空数据库，可能还要做些初始化。E2E 测试的难点在于它无法直接访问数据库。

解决办法是在后端为测试创建 API 接口地址。
通过这些接口地址就能清空数据库。
在 <i>controllers</i> 文件夹的 <i>testing.js</i> 文件中为测试创建一个新的路由

```js
const router = require('express').Router()
const Note = require('../models/note')
const User = require('../models/user')

router.post('/reset', async (request, response) => {
  await Note.deleteMany({})
  await User.deleteMany({})

  response.status(204).end()
})

module.exports = router
```

并且<i>只在应用以测试模式运行时</i>把它加到后端：

```js
// ...

app.use('/api/login', loginRouter)
app.use('/api/users', usersRouter)
app.use('/api/notes', notesRouter)

// highlight-start
if (process.env.NODE_ENV === 'test') {
  const testingRouter = require('./controllers/testing')
  app.use('/api/testing', testingRouter)
}
// highlight-end

app.use(middleware.unknownEndpoint)
app.use(middleware.errorHandler)

module.exports = app
```

改完之后，向接口地址 <i>/api/testing/reset</i> 发送 HTTP POST 请求就会清空数据库。用下面的命令启动后端（之前在 package.json 文件中配置过），确保它运行在测试模式：

```js
  npm run start:test
```

修改后的后端代码可以在 [GitHub](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part5-1) 的 <i>part5-1</i> 分支中找到。

接下来修改 _beforeEach_ 块，让它在运行测试前清空服务器的数据库。

目前无法通过前端界面添加新用户，所以我们在 beforeEach 块里向后端添加一个新用户。

```js
describe('Note app', () => {
  beforeEach(async ({ page, request }) => {
    await request.post('http://localhost:3001/api/testing/reset')
    await request.post('http://localhost:3001/api/users', {
      data: {
        name: 'Matti Luukkainen',
        username: 'mluukkai',
        password: 'salainen'
      }
    })

    await page.goto('http://localhost:5173')
  })
  
  test('front page can be opened',  () => {
    // ...
  })

  test('user can login', () => {
    // ...
  })

  describe('when logged in', () => {
    // ...
  })
})
```

初始化时，测试用参数 _request_ 的 [post](https://playwright.dev/docs/api/class-apirequestcontext#api-request-context-post) 方法向后端发送 HTTP 请求。

与之前不同，现在后端的测试总是从同一状态开始：数据库里有一个用户、没有笔记。

写一个测试，检查笔记的重要性可以修改。

写这个测试有几种不同的做法。

下面的做法是先找到一条笔记，点击它上面文字为 <i>make not important</i> 的按钮。然后检查这条笔记上出现了 <i>make important</i> 按钮。

```js
describe('Note app', () => {
  // ...

  describe('when logged in', () => {
    // ...

    // highlight-start
    describe('and a note exists', () => {
      beforeEach(async ({ page }) => {
        await page.getByRole('button', { name: 'new note' }).click()
        await page.getByRole('textbox').fill('another note by playwright')
        await page.getByRole('button', { name: 'save' }).click()
      })
  
      test('importance can be changed', async ({ page }) => {
        await page.getByRole('button', { name: 'make not important' }).click()
        await expect(page.getByText('make important')).toBeVisible()
      })
    // highlight-end
    })
  })
})
```

第一条命令先找到包含文本 <i>another note by playwright</i> 的组件，再找到其中的按钮 <i>make not important</i> 并点击。

第二条命令确保同一个按钮的文字已经变成 <i>make important</i>。

当前测试代码在 [GitHub](https://github.com/fullstack-hy2020/notes-e2e/tree/part5-1) 的 <i>part5-1</i> 分支中。

### 测试登录失败

现在写一个测试，确保密码错误时登录会失败。

测试的第一个版本是这样的：

```js
describe('Note app', () => {
  // ...

  test('login fails with wrong password', async ({ page }) => {
    await page.getByRole('button', { name: 'login' }).click()
    await page.getByLabel('username').fill('mluukkai')
    await page.getByLabel('password').fill('wrong')
    await page.getByRole('button', { name: 'login' }).click()

    await expect(page.getByText('wrong credentials')).toBeVisible()
  })

  // ...
})
```

测试用 [page.getByText](https://playwright.dev/docs/api/class-page#page-get-by-text) 方法验证应用打印出了错误信息。

应用把错误信息渲染在一个带 CSS 类 <i>error</i> 的元素里：

```js
const Notification = ({ message }) => {
  if (message === null) {
    return null
  }

  return (
    <div className="error"> // highlight-line
      {message}
    </div>
  )
}
```

可以改进测试，确保错误信息恰好显示在正确的位置，也就是带 CSS 类 <i>error</i> 的元素中：

```js
test('login fails with wrong password', async ({ page }) => {
  // ...

  const errorDiv = page.locator('.error') // highlight-line
  await expect(errorDiv).toContainText('wrong credentials')
})
```

测试用 [page.locator](https://playwright.dev/docs/api/class-page#page-locator) 方法找到带 CSS 类 <i>error</i> 的组件并存入变量。组件关联的文本是否正确，可以用 [toContainText](https://playwright.dev/docs/api/class-locatorassertions#locator-assertions-to-contain-text) 期望来验证。注意 [CSS 类选择器](https://developer.mozilla.org/en-US/docs/Web/CSS/Class_selectors)以点开头，所以 <i>error</i> 类的选择器是 <i> .error</i>。

可以用匹配器 [toHaveCSS](https://playwright.dev/docs/api/class-locatorassertions#locator-assertions-to-have-css) 测试应用的 CSS 样式。例如，可以确认错误信息是红色的，并且周围有边框：

```js
test('login fails with wrong password', async ({ page }) => {
  // ...

  const errorDiv = page.locator('.error')
  await expect(errorDiv).toContainText('wrong credentials')
  await expect(errorDiv).toHaveCSS('border-style', 'solid') // highlight-line
  await expect(errorDiv).toHaveCSS('color', 'rgb(255, 0, 0)') // highlight-line
})
```

颜色必须以 [rgb](https://rgbcolorcode.com/color/red) 代码的形式告诉 Playwright。

把测试补完整，让它同时确保应用**没有渲染**表示登录成功的文本 <i>'Matti Luukkainen logged in'</i>：

```js
test('login fails with wrong password', async ({ page }) =>{
  await page.getByRole('button', { name: 'login' }).click()
  await page.getByLabel('username').fill('mluukkai')
  await page.getByLabel('password').fill('wrong')
  await page.getByRole('button', { name: 'login' }).click()

  const errorDiv = page.locator('.error')
  await expect(errorDiv).toContainText('wrong credentials')
  await expect(errorDiv).toHaveCSS('border-style', 'solid')
  await expect(errorDiv).toHaveCSS('color', 'rgb(255, 0, 0)')

  await expect(page.getByText('Matti Luukkainen logged in')).not.toBeVisible() // highlight-line
})
```

### 逐个运行测试

默认情况下 Playwright 总是运行所有测试，测试越多就越费时间。开发新测试或调试失败的测试时，可以不用命令 <i>test</i>，而用 <i>test.only</i> 来定义它，这样 Playwright 只运行这一个测试：

```js
describe(() => {
  // this is the only test executed!
  test.only('login fails with wrong password', async ({ page }) => {  // highlight-line
    // ...
  })

  // this test is skipped...
  test('user can login with correct credentials', async ({ page }) => {
    // ...
  })

  // ...
})
```

测试写好后，<i>only</i> 可以而且**应当**删掉。

运行单个测试的另一种办法是使用命令行参数：

```
npm test -- -g "login fails with wrong password"
```

### 测试的辅助函数

我们的应用测试现在是这样的：

```js 
const { test, describe, expect, beforeEach } = require('@playwright/test')

describe('Note app', () => {
  // ...

  test('user can login with correct credentials', async ({ page }) => {
    await page.getByRole('button', { name: 'login' }).click()
    await page.getByLabel('username').fill('mluukkai')
    await page.getByLabel('password').fill('salainen')
    await page.getByRole('button', { name: 'login' }).click()
    await expect(page.getByText('Matti Luukkainen logged in')).toBeVisible()
  })

  test('login fails with wrong password', async ({ page }) =>{
    // ...
  })

  describe('when logged in', () => {
    beforeEach(async ({ page, request }) => {
      await page.getByRole('button', { name: 'login' }).click()
      await page.getByLabel('username').fill('mluukkai')
      await page.getByLabel('password').fill('salainen')
      await page.getByRole('button', { name: 'login' }).click()
    })

    test('a new note can be created', async ({ page }) => {
      // ...
    })
  
    // ...
  })  
})
```

首先测试登录功能。之后另一个 _describe_ 块包含一组假定用户已登录的测试，登录在用于初始化的 _beforeEach_ 块里完成。

前面说过，每个测试都从初始状态开始执行（清空数据库并创建一个用户），所以即使某个测试在代码中定义在另一个测试之后，它也不是从之前执行的测试留下的状态开始的！

测试代码也应当力求不重复。我们把处理登录的代码提取成辅助函数，放在比如 _tests/helper.js_ 文件中：

```js 
const loginWith = async (page, username, password)  => {
  await page.getByRole('button', { name: 'login' }).click()
  await page.getByLabel('username').fill(username)
  await page.getByLabel('password').fill(password)
  await page.getByRole('button', { name: 'login' }).click()
}

export { loginWith }
```

测试变得更简单、更清晰：

```js
const { test, describe, expect, beforeEach } = require('@playwright/test')
const { loginWith } = require('./helper') // highlight-line

describe('Note app', () => {
  // ...

  test('user can log in', async ({ page }) => {
    await loginWith(page, 'mluukkai', 'salainen') // highlight-line
    await expect(page.getByText('Matti Luukkainen logged in')).toBeVisible()
  })

  test('login fails with wrong password', async ({ page }) => {
    await loginWith(page, 'mluukkai', 'wrong') // highlight-line

    const errorDiv = page.locator('.error')
    // ...
  })

  describe('when logged in', () => {
    beforeEach(async ({ page }) => {
      await loginWith(page, 'mluukkai', 'salainen') // highlight-line
    })

    // ...
  })
})
```

Playwright 还提供了一种[方案](https://playwright.dev/docs/auth)：在所有测试之前登录一次，之后每个测试都从应用已登录的状态开始。要利用这个方法，应用测试数据的初始化方式得和现在有些不同。在当前方案中，每个测试之前都会重置数据库，因此无法只在测试前登录一次。要使用 Playwright 提供的测试前登录，用户应当只在所有测试之前初始化一次。为简单起见，我们沿用当前方案。

类似的重复代码其实也出现在创建新笔记上。有一个测试是通过表单创建笔记的；测试修改笔记重要性的那个测试，在它的 _beforeEach_ 初始化块里也是通过表单创建笔记的：

```js
describe('Note app', function() {
  // ...

  describe('when logged in', () => {
    test('a new note can be created', async ({ page }) => {
      await page.getByRole('button', { name: 'new note' }).click()
      await page.getByRole('textbox').fill('a note created by playwright')
      await page.getByRole('button', { name: 'save' }).click()
      await expect(page.getByText('a note created by playwright')).toBeVisible()
    })
  
    describe('and a note exists', () => {
      beforeEach(async ({ page }) => {
        await page.getByRole('button', { name: 'new note' }).click()
        await page.getByRole('textbox').fill('another note by playwright')
        await page.getByRole('button', { name: 'save' }).click()
      })
  
      test('it can be made important', async ({ page }) => {
        // ...
      })
    })
  })
})
```

创建笔记也提取成辅助函数。_tests/helper.js_ 文件扩展如下：

```js
const loginWith = async (page, username, password)  => {
  await page.getByRole('button', { name: 'login' }).click()
  await page.getByLabel('username').fill(username)
  await page.getByLabel('password').fill(password)
  await page.getByRole('button', { name: 'login' }).click()
}

// highlight-start
const createNote = async (page, content) => {
  await page.getByRole('button', { name: 'new note' }).click()
  await page.getByRole('textbox').fill(content)
  await page.getByRole('button', { name: 'save' }).click()
}
// highlight-end

export { loginWith, createNote } // highlight-line
```

测试简化成这样：

```js
const { test, describe, expect, beforeEach } = require('@playwright/test')
const { createNote, loginWith } = require('./helper') // highlight-line

describe('Note app', () => {
  // ...

  describe('when logged in', () => {
    beforeEach(async ({ page }) => {
      await loginWith(page, 'mluukkai', 'salainen')
    })

    test('a new note can be created', async ({ page }) => {
      await createNote(page, 'a note created by playwright') // highlight-line
      await expect(page.getByText('a note created by playwright')).toBeVisible()
    })

    describe('and a note exists', () => {
      beforeEach(async ({ page }) => {
        await createNote(page, 'another note by playwright') // highlight-line
      })
  
      test('importance can be changed', async ({ page }) => {
        await page.getByRole('button', { name: 'make not important' }).click()
        await expect(page.getByText('make important')).toBeVisible()
      })
    })
  })
})
```

我们的测试里还有一个烦人的地方。前端地址 <i>http:localhost:5173</i> 和后端地址 <i>http:localhost:3001</i> 在测试中是写死的。其中后端地址其实用不着，因为前端的 Vite 配置里定义了代理，它把前端发往地址 <i>http:localhost:5173/api</i> 的所有请求转发给后端：

```js
export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:3001',
        changeOrigin: true,
      },
    }
  },
  // ...
})
```

所以可以把测试中所有的 _http://localhost:3001/api/..._ 换成 _http://localhost:5173/api/..._

现在可以在测试配置文件 <i>playwright.config.js</i> 中定义应用的 _baseUrl_：

```js
export default defineConfig({
  // ...
  use: {
    baseURL: 'http://localhost:5173',
    // ...
  },
  // ...
})
```

测试中所有用到应用 url 的命令，例如

```js
await page.goto('http://localhost:5173')
await request.post('http://localhost:5173/api/testing/reset')
```

现在可以改成：

```js
await page.goto('/')
await request.post('/api/testing/reset')
```

当前测试代码在 [GitHub](https://github.com/fullstack-hy2020/notes-e2e/tree/part5-2) 的 <i>part5-2</i> 分支中。

### 再看修改笔记重要性

再来看看之前写的那个测试，它验证可以修改笔记的重要性。

修改测试的初始化块，让它创建两条笔记而不是一条：

```js
describe('when logged in', () => {
  // ...
  describe('and several notes exists', () => { // highlight-line
    beforeEach(async ({ page }) => {
      // highlight-start
      await createNote(page, 'first note')
      await createNote(page, 'second note')
      // highlight-end
    })

    test('one of those can be made nonimportant', async ({ page }) => {
      const otherNoteElement = page.getByText('first note')

      await otherNoteElement
        .getByRole('button', { name: 'make not important' }).click()
      await expect(otherNoteElement.getByText('make important')).toBeVisible()
    })
  })
})
```

测试首先用 _page.getByText_ 方法找到第一条笔记对应的元素并存入变量。然后在该元素内部查找文字为 _make not important_ 的按钮并按下。最后验证按钮文字变成了 _make important_。

这个测试也可以不用辅助变量来写：

```js
test('one of those can be made nonimportant', async ({ page }) => {
  page.getByText('first note')
    .getByRole('button', { name: 'make not important' }).click()

  await expect(page.getByText('first note').getByText('make important'))
    .toBeVisible()
})
```

我们修改 _Note_ 组件，让笔记文本渲染在一个 _span_ 元素里

```js
const Note = ({ note, toggleImportance }) => {
  const label = note.important
    ? 'make not important' : 'make important'

  return (
    <li className='note'>
      <span>{note.content}</span> // highlight-line
      <button onClick={toggleImportance}>{label}</button>
    </li>
  )
}
```

测试坏了！原因是命令 _page.getByText('first note')_ 现在返回的是只包含文本的 _span_ 元素，而按钮在它外面。

一种修复办法如下：

```js
test('one of those can be made nonimportant', async ({ page }) => {
  const otherNoteText = page.getByText('first note') // highlight-line
  const otherNoteElement = otherNoteText.locator('..') // highlight-line

  await otherNoteElement.getByRole('button', { name: 'make not important' }).click()
  await expect(otherNoteElement.getByText('make important')).toBeVisible()
})
```

现在第一行查找包含第一条笔记文本的 _span_ 元素。第二行使用 _locator_ 函数并传入参数 _.._，它取到该元素的父元素。locator 函数非常灵活，我们利用了它[作为参数](https://playwright.dev/docs/locators#locate-by-css-or-xpath)不仅接受 CSS 选择器、也接受 [XPath](https://developer.mozilla.org/en-US/docs/Web/XPath) 选择器这一点。用 CSS 也能表达同样的意思，但这里用 XPath 找父元素最简单。

当然，这个测试也可以只用一个辅助变量来写：

```js
test('one of those can be made nonimportant', async ({ page }) => {
  const secondNoteElement = page.getByText('second note').locator('..')
  await secondNoteElement.getByRole('button', { name: 'make not important' }).click()
  await expect(secondNoteElement.getByText('make important')).toBeVisible()
})
```

修改测试，创建三条笔记，修改第二条笔记的重要性：

```js
describe('when logged in', () => {
  beforeEach(async ({ page }) => {
    await loginWith(page, 'mluukkai', 'salainen')
  })

  test('a new note can be created', async ({ page }) => {
    await createNote(page, 'a note created by playwright', true)
    await expect(page.getByText('a note created by playwright')).toBeVisible()
  })

  describe('and several notes exists', () => {
    beforeEach(async ({ page }) => {
      await createNote(page, 'first note')
      await createNote(page, 'second note')
      await createNote(page, 'third note') // highlight-line
    })

    test('one of those can be made nonimportant', async ({ page }) => {
      const otherNoteText = page.getByText('second note') // highlight-line
      const otherNoteElement = otherNoteText.locator('..')
    
      await otherNoteElement.getByRole('button', { name: 'make not important' }).click()
      await expect(otherNoteElement.getByText('make important')).toBeVisible()
    })
  })
}) 
```

不知为何，测试开始变得不可靠，有时通过、有时不通过。是时候撸起袖子学习如何调试测试了。

### 测试的开发与调试

当测试没有通过、而你怀疑问题出在测试而不是代码时，应当以[调试（debug）](https://playwright.dev/docs/debug#run-in-debug-mode-1)模式运行测试。

下面的命令以调试模式运行有问题的测试：

```
npm test -- -g'one of those can be made nonimportant' --debug
```

Playwright-inspector 一步步展示测试的进展。顶部的箭头加圆点按钮让测试前进一步。定位器找到的元素以及与浏览器的交互会在浏览器中直观显示：

![playwright inspector 在应用中高亮所选定位器找到的元素](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/play6a.png)

默认情况下，调试会逐条命令地单步执行测试。如果测试很复杂，一步步走到关心的位置可能相当费劲。可以用命令 _await page.pause()_ 避免：

```js
describe('Note app', () => {
  beforeEach(async ({ page, request }) => {
    // ...
  })

  describe('when logged in', () => {
    beforeEach(async ({ page }) => {
      // ...
    })

    describe('and several notes exists', () => {
      beforeEach(async ({ page }) => {
        await createNote(page, 'first note')
        await createNote(page, 'second note')
        await createNote(page, 'third note')
      })
  
      test('one of those can be made nonimportant', async ({ page }) => {
        await page.pause() // highlight-line
        const otherNoteText = page.getByText('second note')
        const otherNoteElement = otherNoteText.locator('..')
      
        await otherNoteElement.getByRole('button', { name: 'make not important' }).click()
        await expect(otherNoteElement.getByText('make important')).toBeVisible()
      })
    })
  })
})
```

现在在 inspector 中按绿色箭头图标，就能一步跳到测试中的 _page.pause()_ 处。

现在运行测试并跳到 _page.pause()_ 命令，会发现一个有趣的事实：

![playwright inspector 显示 page.pause 处应用的状态](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/play6b.png)

浏览器似乎<i>没有渲染</i>出 _beforeEach_ 块中创建的全部笔记。问题出在哪里？

原因是：测试创建一条笔记后，服务器还没响应、新笔记还没渲染到屏幕上，它就开始创建下一条了。这可能导致某些笔记丢失（图中丢的是第二条创建的笔记），因为服务器响应时，浏览器是基于该插入操作开始时的笔记状态重新渲染的。

解决办法是「放慢」插入操作：每次插入后用 [waitFor](https://playwright.dev/docs/api/class-locator#locator-wait-for) 命令等待插入的笔记渲染出来：

```js
const createNote = async (page, content) => {
  await page.getByRole('button', { name: 'new note' }).click()
  await page.getByRole('textbox').fill(content)
  await page.getByRole('button', { name: 'save' }).click()
  await page.getByText(content).waitFor() // highlight-line
}
```

除了调试模式，或者配合调试模式，以 UI 模式运行测试也很有用。前面提过，像下面这样以 UI 模式启动测试：

```
npm run test -- --ui
```

和 UI 模式差不多的还有 Playwright 的 [Trace Viewer](https://playwright.dev/docs/trace-viewer-intro)。它的思路是保存测试的「可视化轨迹（trace）」，测试结束后需要时可以查看。像下面这样运行测试即可保存 trace：

```
npm run test -- --trace on
```

需要时可以用下面的命令查看 Trace

```
npx playwright show-report
```

或者用我们定义的 npm 脚本 _npm run test:report_

Trace 看起来和以 UI 模式运行测试几乎一样。

UI 模式和 Trace Viewer 还提供辅助查找定位器的功能。按下方栏左侧的双圆圈，再点击想要的界面元素，Playwright 就会显示该元素的定位器：

![playwright 的 trace viewer，红色箭头指向定位器辅助查找按钮和用它选中的元素，并显示该元素的建议定位器](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/play8.png)

对第三条笔记，Playwright 建议使用如下定位器

```js
page.locator('li').filter({ hasText: 'third note' }).getByRole('button')
```

这里以参数 _li_ 调用 [page.locator](https://playwright.dev/docs/api/class-page#page-locator) 方法，即查找页面上所有 li 元素，一共有三个。然后用 [locator.filter](https://playwright.dev/docs/api/class-locator#locator-filter) 方法缩小到包含文本 <i>third note</i> 的那个 li 元素，再用 [locator.getByRole](https://playwright.dev/docs/api/class-locator#locator-get-by-role) 方法取到其中的按钮元素。

Playwright 生成的定位器与我们测试中使用的定位器有些不同，我们用的是

```js
page.getByText('first note').locator('..').getByRole('button', { name: 'make not important' })
```

哪个定位器更好，大概是见仁见智。

Playwright 还带有一个[测试生成器（test generator）](https://playwright.dev/docs/codegen-intro)，可以通过用户界面「录制」测试。用下面的命令启动测试生成器：

```
npx playwright codegen http://localhost:5173/
```

开启 _Record_ 模式后，测试生成器会在 Playwright inspector 中「录制」用户的操作，可以从那里把定位器和动作复制到测试里：

![playwright 录制模式已开启，用户操作后 inspector 中显示其输出](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/play9.png)

除了命令行，也可以通过 [VS Code](https://marketplace.visualstudio.com/items?itemName=ms-playwright.playwright) 插件使用 Playwright。插件提供很多方便的功能，例如调试测试时使用断点。

为了避免踩坑、加深理解，Playwright 的高质量[文档](https://playwright.dev/docs/intro)绝对值得浏览。最重要的章节列在下面：

- 关于[定位器](https://playwright.dev/docs/locators)的章节给出了在测试中查找元素的很好提示
- [actions](https://playwright.dev/docs/input) 章节讲解如何在测试中模拟与浏览器的交互
- 关于[断言](https://playwright.dev/docs/test-assertions)的章节演示了 Playwright 提供的各种测试期望

深入的细节见 [API](https://playwright.dev/docs/api/class-playwright) 说明，其中特别有用的是对应被测应用浏览器窗口的 [Page](https://playwright.dev/docs/api/class-page) 类，以及对应测试中所查找元素的 [Locator](https://playwright.dev/docs/api/class-locator) 类。

测试的最终版本完整代码在 [GitHub](https://github.com/fullstack-hy2020/notes-e2e/tree/part5-3) 的 <i>part5-3</i> 分支中。

前端代码的最终版本完整代码在 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part5-9) 的 <i>part5-9</i> 分支中。

<div class="tasks">

### 练习 5.17.-5.23.

本部分最后几个练习，我们为博客应用做一些 E2E 测试。上面的教材应该足够完成大部分练习。不过，你一定要读一读 Playwright 的[文档](https://playwright.dev/docs/intro)和 [API 说明](https://playwright.dev/docs/api/class-playwright)，至少读上一章末尾提到的那些章节。

#### 5.17：博客列表端到端测试，第 1 步

为测试创建一个新的 npm 项目，并在其中配置 Playwright。

编写一个测试，确保应用默认显示登录表单。

测试主体应当如下：

```js 
const { test, expect, beforeEach, describe } = require('@playwright/test')

describe('Blog app', () => {
  beforeEach(async ({ page }) => {
    await page.goto('http://localhost:5173')
  })

  test('Login form is shown', async ({ page }) => {
    // ...
  })
})

```

#### 5.18：博客列表端到端测试，第 2 步

编写登录的测试，登录成功和失败都要测。测试所需的用户在 _beforeEach_ 块中创建。

测试主体扩展如下

```js 
const { test, expect, beforeEach, describe } = require('@playwright/test')

describe('Blog app', () => {
  beforeEach(async ({ page, request }) => {
    // empty the db here
    // create a user for the backend here
    // ...
  })

  test('Login form is shown', async ({ page }) => {
    // ...
  })

  describe('Login', () => {
    test('succeeds with correct credentials', async ({ page }) => {
      // ...
    })

    test('fails with wrong credentials', async ({ page }) => {
      // ...
    })
  })
})
```

_beforeEach_ 块必须清空数据库，例如使用[教材](https://fullstackopen.com/en/part5/end_to_end_testing#controlling-the-state-of-the-database)中用过的 reset 方法。

#### 5.19：博客列表端到端测试，第 3 步

编写一个测试，验证已登录用户可以创建博客。测试主体可以像下面这样

```js 
describe('When logged in', () => {
  beforeEach(async ({ page }) => {
    // ...
  })

  test('a new blog can be created', async ({ page }) => {
    // ...
  })
})
```

测试应确保创建的博客在博客列表中可见。

#### 5.20：博客列表端到端测试，第 4 步

编写一个测试，确保可以给博客点赞。

#### 5.21：博客列表端到端测试，第 5 步

编写一个测试，确保添加博客的用户可以删除它。如果删除操作用了 _window.confirm_ 对话框，你可能得 Google 一下如何在 Playwright 测试中处理对话框。

#### 5.22：博客列表端到端测试，第 6 步

编写一个测试，确保只有添加博客的用户能看到该博客的删除按钮。

#### 5.23：博客列表端到端测试，第 7 步

编写一个测试，确保博客按点赞数排序，赞最多的排在最前面。

<i>这道题比前面的题难得多。</i>

</div>

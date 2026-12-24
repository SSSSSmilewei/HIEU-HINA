> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

本课程是用 JavaScript 做现代 Web 开发的入门课。重点是用 React 实现单页应用（single-page application），并用 Node.js 实现的 RESTful 和 GraphQL Web 服务为它们提供支持。课程还有几个部分分别讲 TypeScript、React Native 和持续集成（Continuous integration）。

其他主题还包括应用调试、容器技术、配置、运行时环境管理和数据库。

课程完全免费。你可以免费拿到证书，甚至还能拿到赫尔辛基大学的 ECTS（欧洲学分转换与累积系统）学分。

### 先修要求

学员应当有良好的编程能力，掌握 Web 编程和数据库的基础知识，并了解 Git 版本控制系统的基本用法。你还需要有毅力，能独立解决问题、查找资料。

不要求事先学过 JavaScript 或课程里的其他主题。

需要多少编程经验？这很难说，但你应该能相当熟练地使用*自己常用的*语言。要达到这种熟练程度，通常至少需要 100-200 小时的练习。

### 课程教材

课程教材要按顺序一个部分一个部分地读。

教材里穿插着练习，每道练习之前的内容都提供了足够的信息让你解出它。你可以读到哪里做到哪里，不过先把一个部分的教材全部读完再开始做练习，也会很有好处。

在课程的很多部分里，练习会一小块一小块地搭出一个较大的应用。有些练习应用会跨多个部分持续开发。

教材以逐步扩展的示例应用为基础，各个部分的示例应用不一样。最好跟着敲代码，同时自己动手做些小改动。每个部分每一步的示例应用代码都可以在 GitHub 上找到。

### 如何修读本课程

课程共有十四个部分，为了和往届保持一致，第一个部分编号为 0。一个部分大致相当于一周的学习量（平均 15-20 小时），但完成课程的进度是灵活的。

在还没充分掌握第 *n* 部分的内容之前，就从第 *n* 部分进入第 *n+1* 部分并不明智。从教学法上说，本课程采用[掌握学习法（Mastery Learning）](https://en.wikipedia.org/wiki/Mastery_learning)，只有在上一部分做了足够多的练习后，你才应该进入下一部分。

第 1-4 部分里，你至少应该完成**全部**没有标星号(*)的练习。标星号的练习会计入最终成绩，但跳过它们并不影响你做后面部分的必做练习。第 5-13 部分没有标星号的练习，因为它们不像前面那样依赖之前的部分。

完成课程的进度是灵活的。

练习完成用时的统计数据可以在[提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)里查看。

### Discord 中的课程频道

你可以在我们的 Discord 专属群组 <https://study.cs.helsinki.fi/discord/join/fullstack> 里讨论课程和相关话题。Discord 上有 fullstack_general 频道和按部分划分的频道（频道名带 fullstack 前缀），用于课程相关的讨论。请注意，Discord 的 *chat 频道不适合讨论课程相关的问题*。欢迎加入讨论！

### 如何在 Discord 里求助

在 Discord 群组里就某个问题求助时，提问应当尽量提供充分、准确的信息。如果你的问题是这样的

> *添加新联系人不起作用，能帮帮我吗？*

那很可能没有人回复你。bug 可能出在*任何地方*。

更好的提问可以是这样

> * 在练习 2.15 中，当我尝试向应用添加新联系人时，服务器返回 403，可是在我看来这个请求没有问题。
>
> 代码是这样的
>
> ```js
>   // the relevant part of code is pasted here
>   // code should contain several console.log statements for helping the debugging
> ```
>
> 控制台打印出以下内容
>
> ```bash
>   // data printed to console
> ```
>
> 网络（Network）标签页如下*
>
> [网络控制台的截图]
>
> 全部代码在这里（一个指向 GitHub 的链接）

### 课程部分与结课

Full Stack 课程由一门核心课程和多个扩展课程组成。你可以按需修读，拿到 5 到 15 个学分。

#### 第 0-5 部分（核心课程）：Full Stack Web Development（5 学分，CSM141081）

学分数和课程成绩取决于第 0-5 部分提交的练习总数（包括标星号的练习）。

学分和成绩按下表计算：

| 练习数       | 学分           | 成绩     |
| ------------ | :------------: | :------: |
| 116          |       5        | 5        |
| 105          |       5        | 4        |
| 94           |       5        | 3        |
| 83           |       5        | 2        |
| 72           |       5        | 1        |

完成足够多的练习、达到及格线后，你就可以从[提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)下载课程证书。

如果你想拿大学学分，就必须完成课程考试。考试不计入最终成绩，但必须通过。关于考试的更多信息见[这里](https://fullstackopen.com/en/part0/general_info#the-course-exam)。

只有提交了足以获得五个学分的练习之后，你才能参加考试。实际上，刚刚交够最低题数就马上考试并不明智。修 5-15 学分参加的都是同一场考试，考试也不计入成绩。

*只想拿课程证书的话，不需要参加课程考试，也不需要注册开放大学（Open University）的课程。*

#### 第 6 部分：Full Stack Web Development: State management（1 学分，CSM141082）

第 6 部分的教材已迁移到 <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-state-management">https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-state-management</a>。

#### 第 7 部分：Full Stack Web Development: extension（1 学分，CSM141083）

第 7 部分的教材已迁移到 <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-extension">https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-extension</a>。

#### 第 8 部分：Full Stack Web Development: GraphQL（1 学分，CSM14113）

第 8 部分的教材已迁移到 <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-graphql">https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-graphql</a>。

#### 第 9 部分：Full Stack Web Development: TypeScript（1 学分，CSM14110）

第 9 部分的教材已迁移到 <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-typescript">https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-typescript</a>。

#### 第 10 部分：Full Stack Web Development: React Native（2 学分，CSM14111）

第 10 部分的教材已迁移到 <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-react-native">https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-react-native</a>

#### 第 11 部分：Full Stack Web Development: Continuous Integration / Continuous Delivery（1 学分，CSM14112）

第 11 部分的教材已迁移到 <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-continuous-integration">https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-continuous-integration</a>。所有具体事项都在那里说明。

#### 第 12 部分：Full Stack Web Development: Containers（1 学分，CSM141084）

第 12 部分的教材已迁移到 <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-containers">https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-containers</a>。所有具体事项都在那里说明。

#### 第 13 部分：Full Stack Web Development: Relational databases（1 学分，CSM14114）

第 13 部分的教材已迁移到 <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-relational-databases">https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-relational-databases</a>。所有具体事项都在那里说明。

#### 第 14 部分：Full Stack Web Development: Next.js

教材地址：<a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-nextjs">https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-nextjs</a>

### 课程学习方法速览

#### 如何修读本课程（简要说明）：5 学分核心课程 CSM141081

- 做练习。练习通过 GitHub 提交，并在[提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)中标记为已完成。
    - [课程证书](https://fullstackopen.com/en/part0/general_info#course-certificate)可以在提交系统里获取。
- 如果你想拿赫尔辛基大学的学分
    - 注册课程。完成足够多的练习后，你会通过提交系统拿到注册链接。详见[这里](https://fullstackopen.com/en/part0/general_info#submitting-exercises)
    - 保存学号。注册课程后，把你的赫尔辛基大学学号保存到提交系统里。
    - 在提交系统里参加在线考试。详见[这里](https://fullstackopen.com/en/part0/general_info#the-course-exam)
    - 在提交系统里把课程标记为已完成。详见[这里](https://fullstackopen.com/en/part0/general_info#how-to-get-your-credits)

#### 如何修读本课程（简要说明）：第 6-14 部分

所有具体事项都在新的课程页面上说明

- <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-state-management">第 6 部分</a>
- <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-extension">第 7 部分</a>
- <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-graphql">第 8 部分</a>
- <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-typescript">第 9 部分</a>
- <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-react-native">第 10 部分</a>
- <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-continuous-integration">第 11 部分</a>
- <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-containers">第 12 部分</a>
- <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-relational-databases">第 13 部分</a>
- <a href="https://courses.mooc.fi/org/uh-cs/courses/full-stack-open-nextjs">第 14 部分</a>

### 提交练习

练习通过 GitHub 提交，并在[提交应用](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)的「my submissions」标签页中标记为已完成。

如果你把不同部分的练习提交到同一个仓库，请用合理的方式给目录命名。当然，你也可以为每个部分新建一个仓库。如果用的是私有仓库，请把 *mattiluukkainen* 添加为协作者。

练习**一次提交一个部分**。你要标记自己在该部分完成了多少道练习。某个部分一旦提交，就不能再为它提交更多练习。

提交到 GitHub 的练习会用查重系统检查。如果发现代码来自参考答案，或者多名学生交了同样的代码，将按赫尔辛基大学的[抄袭处理政策](https://guide.student.helsinki.fi/en/article/what-cheating-and-plagiarism)处理。

很多练习是一点一点地搭出一个较大的应用。这种情况只提交完成后的应用就够了。你可以每做完一道练习提交一次 commit，但这不是强制的。

### 课程考试

要拿到正式的大学学分，你需要通过覆盖课程第 1-5 部分的课程考试

- 如果考试没通过，一周后可以重考
- 考试之后可以继续提交练习

考试在练习提交系统中进行。请按下面的说明完成考试。

- 通过开放大学注册课程。
- 完成足够多的练习后，你会通过[提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen/submissions)拿到注册链接。

![注册大学学分](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/enroll1.png)

注册课程后，在[提交系统](https://studies.cs.helsinki.fi/stats/myinfo)里保存你的赫尔辛基大学学号：

![保存学号](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/28b.png)

如何查到自己的学号，见[这里](https://fullstackopen.com/en/part0/general_info#where-do-i-get-my-university-of-helsinki-student-number)。

完成这些步骤后，就可以在提交系统里参加课程考试了：

![开始课程考试](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/enroll3.png)

考试时间为 120 分钟。如果一切顺利，你会看到如下确认信息：

![期末考试确认信息](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/enroll4.png)

如果没通过，必须等一周才能再次考试。

如果你通过了考试，并且不打算再做更多练习，可以回到「my submissions」标签页申请学分：

![申请课程结业学分](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/enroll5a.png)

记得按下那个蓝色大按钮，申请登记学分。

注意，按钮要按两次：

![按确认按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/button2.png)

按两次之后，应该能看到下面这段文字

> *University credit registration in progress...*

### 如何获得学分

如果你想拿赫尔辛基大学的学分，请把你的<b>赫尔辛基大学</b>学号保存到[练习提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)中

![保存学号](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/28b.png)

如果你不是赫尔辛基大学的学生，可以通过[开放大学](https://fullstackopen.com/en/part0/general_info#the-course-exam)注册本课程来获得学号，更多信息见[这里](https://fullstackopen.com/en/part0/general_info#where-do-i-get-my-university-of-helsinki-student-number)。

当你提交了足够及格的练习、通过了考试，并在练习提交系统里告知我们你已完成课程后，就会拿到学分：

![申请课程结业学分](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/enroll5a.png)

记得按下那个蓝色大按钮，申请登记学分。

注意，按钮要按两次：

![按确认按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/0/button2.png)

按两次之后，应该能看到下面这段文字

> *University credit registration in progress...*

**请注意**，要拿到大学学分，每个完成的部分都需要单独注册。请查看[关于注册的更多信息](https://fullstackopen.com/en/part0/general_info#parts-and-completion)。

通知我们大约四周后，你可以在赫尔辛基大学的 Sisu 系统和 [Opintopolku](https://opintopolku.fi/oma-opintopolku/) 上查看成绩。

登记完成后，提交系统里会出现下面这段文字

> *University credits registered, see the course page for how to get a transcript if you need one*

### 在哪里查到我的赫尔辛基大学学号

当你第一次通过开放大学注册课程时，系统会自动生成一个赫尔辛基大学学号。***查学号之前，请先确认自己已经注册了课程。** *

另请注意，拿课程证书**不需要注册**开放大学！

你可以用下面任意一种方式查到自己的学号：

#### A) Sisu

如果你有赫尔辛基大学的用户账号，可以在赫尔辛基大学的学习信息系统 Sisu 的个人资料里查到学号：

- 用你的赫尔辛基大学用户名和密码登录 Sisu。
- 选择：My profile
- 选择：Personal information

#### B) 注册确认邮件

注册课程后，你在注册表单上填写的邮箱会收到一封确认邮件。邮件里要么直接写着你的学号，要么附有一个链接，点开的页面会显示你的赫尔辛基大学学号。

#### C) 联系学生服务中心

如果上面的办法都查不到学号，可以给赫尔辛基大学学生服务中心（Student Services）发邮件。***发邮件之前，请确认你已经通过开放大学注册了课程！***

邮件中请包含以下信息

- 你注册的课程名称，
- 你的姓名
- 你的出生日期。

学生服务中心邮箱地址：avoin-student@helsinki.fi

**再提醒一次：** *发邮件之前，请确认你已经通过开放大学注册了课程*

### 课程证书

即使你不注册开放大学、不参加考试、不要学分，只要完成了足够及格的练习，仍然可以在[提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)的「My submissions」标签页下载课程证书。

课程基础部分（0-7）共有一张证书，之后的每个课程部分各有单独的证书。

### 申请成绩单

*大学学分登记完成后*，你可以申请经过认证的成绩单。成绩单通过学生服务的[电子表单](https://elomake.helsinki.fi/lomakkeet/132797/lomake.html?rinnakkaislomake=Rinnakkaislomake1_en%5Bk%5D)订购。

电子版成绩单会通过邮件发给你。把这份文件提交给你所在的学校，就可以把学分计入你的学位。是否认定这些学分由你的所在学校决定。

### 不再分年度版本

本课程没有「年度版本」，全年开放。每个部分每年更新一到两次。更新大多是小改动：升级库版本、让文字更清楚。不过有时也会有较大的变化。

即使有变化，*已提交的练习仍然全部有效*，你可以继续学习，不必为更新操心。另外，无论发生什么，证书、大学学分等的获取政策都保持不变。

近期的重大变化

- 第 14 部分（2026 年 4 月 25 日）：新增该部分
- 第 10 部分（2026 年 4 月 21 日）：更新 Expo 版本和各个库
- 第 7 部分（2026 年 4 月 5 日）：用 esbuild 替换 Webpack，新增错误边界（error boundary）和在单一仓库中管理前端与后端的内容
- 第 6 部分（2026 年 4 月 5 日）：用 Zustand 替换 Redux
- 第 5 部分（2026 年 3 月 31 日）：React Router 和样式库从第 7 部分移到本部分
- 第 9、11-13 部分（2026 年 3 月）：内容更新，教材迁移到新平台
- 第 8 部分：（2026 年 1 月 3 日）Apollo Server 升级到 v5，Apollo Client 升级到 v4。后端代码重构的内容移到 part8c。还有很多其他小改进。
- 第 4 部分（2025 年 8 月 13 日）：Express 升级到版本 5，part 4b 移除了 express-async-errors 库

### 在已完成的课程基础上继续扩展

如果你已经以 MOOC 或大学课程的形式修过本课程，现在可以在原有基础上继续扩展。

#### 扩展 Full stack open 课程

从上次停下的地方接着学就行！如果你想重新提交某个完整的部分，请通过[邮件](mailto:matti.luukkainen@helsinki.fi)或 Discord（*mluukkai*）联系课程人员，并告知你的 GitHub 用户名以及希望从提交记录中删除哪些部分。

#### 扩展本课程的赫尔辛基大学校内版

这也可以，只需通过[邮件](mailto:matti.luukkainen@helsinki.fi)或 Discord（*mluukkai*）联系课程人员。

### 全栈项目

开放大学提供 5、7 或 10 学分的全栈项目。

项目要求用 React 和/或 Node 实现一个应用，也可以用 React Native 实现移动应用。

学分数取决于投入的工作时长。一个学分大约相当于 17.5 小时的工作。项目只评通过或不通过。

项目可以两人结对或组队完成。

详见[项目的更多信息](https://github.com/fullstack-hy2020/misc/blob/master/project.md)。

### 面试承诺

我们的合作伙伴 [Terveystalo](https://www.terveystalo.com/en/) 和 [Smartly.io](https://www.smartly.io/) 向每一位修完课程和项目并拿满学分（15 + 10）的人给出了*工作面试的承诺*。

也就是说，学生如果愿意，可以向做出承诺的合作伙伴报名参加工作面试。在学生以满学分修完课程后，课程教师 Matti Luukkainen 会把具体说明发给他们。

参加这些面试需要是芬兰居民。

### 开始之前

本课程推荐使用 [Chrome 浏览器](https://www.google.com/chrome/)，因为它提供的 Web 开发工具最好。另一个选择是 [Firefox 开发者版（Developer Edition）](https://www.mozilla.org/en-US/firefox/developer/)，它提供同样的一套功能。

课程练习要提交到 GitHub，所以必须安装 Git，并且会用它。使用说明见[面向初学者的 Git 和 GitHub 教程](https://product.hubspot.com/blog/git-and-github-tutorial-for-beginners)。

安装一个支持 Web 开发的像样的文本编辑器。强烈推荐 [Visual Studio Code](https://code.visualstudio.com/)。

不要用 nano、记事本（Notepad）或 Gedit 写代码。NetBeans 用来做 Web 开发也不太合适，而且和 [Visual Studio Code](https://code.visualstudio.com/) 相比相当笨重。

另外，安装 [Node.js](https://nodejs.org/en/)，至少使用版本 24。安装说明见 [Node.js 官网](https://nodejs.org/en/download/package-manager/)。

Node 包管理器 [npm](https://www.npmjs.com/get-npm) 会随 Node.js 自动安装。整个课程中我们都会频繁使用 npm。Node 还自带 [npx](https://www.npmjs.com/package/npx)，我们也会用到几次。

### 教材中的笔误

如果你在教材里发现笔误，或者某处表达不清、语法有误，请在教材的[仓库](https://github.com/fullstack-hy2020/fullstack-hy2020.github.io)里提交一个 *pull request*。例如，本页的 markdown 源码位于仓库的 <https://github.com/fullstack-hy2020/fullstack-hy2020.github.io/edit/source/src/content/0/en/part0a.md>

教材每个部分的末尾都有一个 <em>propose changes to the material</em> 链接。点击它就可以编辑该页面的源代码。

教材里还有很多指向各类背景资料的链接。如果你发现某个链接失效了（这种事太常发生了……），请提出修改建议；如果找不到可以替代的链接，就在 Discord 上告诉我们。

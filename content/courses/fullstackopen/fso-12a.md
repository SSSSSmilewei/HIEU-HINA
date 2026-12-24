> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

软件开发涵盖整个生命周期：从构想软件、编写程序，到把软件发布给最终用户，乃至后续维护。本部分介绍容器（container），这是一种用于软件生命周期后期阶段的现代工具。

容器把你的应用封装成一个单独的包。这个包里带有应用所需的全部依赖。因此，每个容器都可以与其他容器隔离运行。

容器阻止内部的应用访问设备上的文件和资源。开发者可以授予容器内应用访问文件的权限，并指定它可用的资源。更准确地说，容器是操作系统级的虚拟化。最容易拿来对比的技术是虚拟机（VM）。虚拟机用于在一台物理机器上运行多个操作系统，它们必须运行整个操作系统，而容器直接借助宿主操作系统运行软件。两者由此产生的差别是：运行容器几乎没有额外开销，它们只需要运行一个进程。

由于容器相对轻量（至少与虚拟机相比），它们可以快速扩容。又因为容器把内部运行的软件隔离开来，软件几乎在任何地方都能以相同的方式运行。因此，在任何云环境中，或者任何用户稍多一些的应用中，容器都是首选方案。

AWS、Google Cloud 和 Microsoft Azure 等云服务都以多种形式支持容器。其中包括 AWS Fargate 和 Google Cloud Run，两者都以无服务器（serverless）方式运行容器：应用容器在没有被使用时甚至不必运行。你也可以在大多数机器上安装容器运行时，自己运行容器，包括在你自己的机器上。

可见，容器既用于云环境，也用于开发阶段。使用容器有什么好处呢？下面是两个常见场景：

<i>场景 1：你正在开发一个新应用，它需要和一个旧应用运行在同一台机器上。两者要求安装不同版本的 Node。</i>

你大概可以用 nvm、虚拟机或黑魔法让它们同时运行。不过容器是一个极好的方案，因为两个应用可以分别运行在各自的容器里。它们彼此隔离，互不干扰。

<i>场景 2：你的应用在自己的机器上能运行。现在你需要把它迁移到服务器上。</i>

应用在你的机器上运行得好好的，到了服务器上却跑不起来，这种情况并不少见。原因可能是缺少某个依赖，或环境存在其他差异。这时容器是一个极好的方案，因为你可以让应用在你的机器和服务器上处于同一个执行环境中运行。它并非完美：硬件不同仍可能造成问题，但你可以把环境之间的差异限制到很小。

有时你会听到 <i>「在我的容器里能跑」</i>（Works in my container）这类问题。这句话指的是：应用在你机器上的容器里运行正常，但容器在服务器上启动后就出错了。它是对那个臭名昭著的 <i>「在我的机器上能跑」</i>（Works on my machine）问题的调侃，而人们常常宣称容器可以解决后者。出现这种情况，多半是使用方式有误。

### 本部分简介 ###

在本部分中，我们的关注点不是 JavaScript 代码，而是软件运行环境的配置。因此，练习可能完全不需要写代码：应用会通过 GitHub 提供给你，你的任务是配置它们。练习要提交到<i>一个单独的 GitHub 仓库</i>，其中包含你在本部分中写的全部源代码和配置。

你需要具备 Node、Express 和 React 的基础知识。只要求在学习本部分之前完成核心部分，即第 1 到第 5 部分。

<div class="tasks">

### 练习 12.1

### <i>警告</i>

由于我们正要跨出 JavaScript 开发者的舒适区，开始学习本部分之前，你可能需要先绕个道，熟悉一下 shell / 命令行 / 命令提示符 / 终端。

如果你只用过图形用户界面，从没碰过 Linux 或 Mac 上的终端之类的东西，或者在最初几个练习里就卡住了，我们建议先学习「Computing tools for CS studies」的第 1 部分：<https://tkt-lapio.github.io/en/>。跳过「SSH connection」一节和练习 11。除此之外，它包含了你在这里起步所需的一切！

#### 练习 12.1：使用计算机（不借助图形用户界面）

第 1 步：阅读「警告」标题下面的文字。

第 2 步：下载这个[仓库](https://github.com/fullstack-hy2020/part12-containers-applications)，把它作为你本部分的提交仓库。

第 3 步：运行 <i>curl http://helsinki.fi</i>，把输出保存到文件中。将该文件存入你的仓库，命名为 <i>script-answers/exercise12_1.txt</i>。<i>script-answers</i> 目录已经在上一步中建好了。

</div>

### 提交练习与获得学分 ###

和前面各部分一样，通过[提交系统](https://studies.cs.helsinki.fi/stats/)提交练习。本部分的练习要提交<i>到它[单独的课程实例](https://studies.cs.helsinki.fi/stats/courses/fs-containers)</i>。

完成本部分（容器）可获得 1 个学分。注意，必须完成全部练习才能获得学分或证书。

当你完成练习并想领取学分时，请通过练习提交系统告诉我们你已经完成了课程：

![提交练习以获得学分](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/10/23.png)

点击任意一个国旗图标，即可下载本部分的结业证书。国旗图标对应证书所用的语言。

### 必备工具

所需的基本工具因操作系统而异：

* Windows 上的 [WSL 2 终端](https://docs.microsoft.com/en-us/windows/wsl/install-win10)
* Mac 上的终端
* Linux 上的命令行

### 安装本部分所需的一切 ###

我们从安装所需软件开始。安装这一步可能会是障碍之一。由于涉及操作系统级虚拟化，这些工具需要计算机的超级用户权限。它们将能够访问你操作系统的内核。

本教材围绕 [Docker](https://www.docker.com/) 展开，这是一组我们用来做容器化和管理容器的产品。遗憾的是，如果你无法安装 Docker，大概就无法完成本部分。

安装方法取决于你的操作系统，所以你需要从下面的链接中找到对应的安装说明。注意，针对你的操作系统可能有多个不同的选项。

- [获取 Docker](https://docs.docker.com/get-docker/)

但愿这件头疼事现在已经过去了，让我们确认一下版本是否一致。你的版本号可能比这里的略高：

```bash
$ docker -v
Docker version 20.10.5, build 55c4c88
```

### 容器与镜像

刚接触容器时有两个核心概念，而且很容易把它们混淆：

**容器**（container）是**镜像**（image）的一个运行时实例。

下面两句话都是正确的：

- 镜像包含全部代码、依赖以及如何运行应用的指令
- 容器把软件打包成标准化的单元

难怪它们容易被搞混。

更添混乱的是，几乎所有人都用「容器」这个词来指代两者。但实际上你永远无法构建或下载一个容器，因为容器只存在于运行时。镜像则是**不可变的**（immutable）文件。由于不可变，镜像一旦创建就无法再编辑。不过，你可以在现有镜像之上添加新的层，从而用现有镜像创建<i>一个新镜像</i>。

打个烹饪的比方：

* 镜像是预先做好、冷冻起来的美食。
* 容器是端上桌的那份美味。

[Docker](https://www.docker.com/) 是最流行的容器化技术，当今大多数容器化技术所用的标准也是由它开创的。实际上，Docker 是一组帮助我们管理镜像和容器的产品。借助这组产品，我们能充分利用容器的全部优势。例如，Docker 引擎负责把叫做镜像的不可变文件变成容器。

管理 Docker 容器还有一个叫 [Docker Compose](https://docs.docker.com/compose/) 的工具，它可以同时**编排**（orchestrate，即控制）多个容器。在本部分中，我们将用 Docker Compose 搭建一个复杂的本地开发环境。在最终版本的开发环境里，甚至连在本机安装 Node 都不再需要了。

还有几个概念需要讲解，不过我们先跳过它们，从认识 Docker 开始！

我们从 <i>docker container run</i> 命令开始，它用来在容器中运行镜像。命令结构如下：_container run <i>IMAGE-NAME</i>_，即告诉 Docker 从某个镜像创建一个容器。这个命令有一个特别好的特性：即使要运行的镜像还没有下载到我们的设备上，它也能运行容器。

我们运行这条命令：

```bash
§ docker container run hello-world
```

输出会很多，不过我们把它分成几段，一起来解读。行号是我加的，便于对照讲解。你的输出里不会有这些编号。

```bash
1. Unable to find image 'hello-world:latest' locally
2. latest: Pulling from library/hello-world
3. b8dfde127a29: Pull complete
4. Digest: sha256:5122f6204b6a3596e048758cabba3c46b1c937a46b5be6225b835d091b90e46c
5. Status: Downloaded newer image for hello-world:latest
```

因为本机上找不到镜像 <i>hello-world</i>，这条命令先从一个名为 [Docker Hub](https://hub.docker.com/) 的免费镜像仓库（registry）下载了它。你可以在浏览器里查看这个镜像的 Docker Hub 页面：[https://hub.docker.com/_/hello-world](https://hub.docker.com/_/hello-world)

消息的第一部分说明我们还没有「hello-world:latest」这个镜像。这透露了关于镜像本身的一点细节：镜像名称由多个部分组成，有点像 URL。镜像名称的格式如下：

- _registry/organisation/image:tag_

在本例中，省略的 3 个字段取了默认值：

- _index.docker.io/library/hello-world:latest_

第二行显示了组织名「library」，镜像就从这里获取。在 Docker Hub 的网址里，「library」被缩写为 _。

第 3 行和第 5 行只是显示状态。第 4 行可能比较有意思：每个镜像都有一个唯一的摘要（digest），它基于构建该镜像所用的<i>层</i>（layer）。实际上，构建镜像时用到的每一步或每条命令都会生成一个独立的层。Docker 用摘要来判断两个镜像是否相同，当你试图再次拉取同一个镜像时就会这样比对。

所以，这条命令的结果是先拉取镜像，再输出关于该**镜像**的信息。之后的状态告诉我们，hello-world:latest 的新版本确实已经下载下来了。你可以试着用 _docker image pull hello-world_ 拉取这个镜像，看看会发生什么。

接下来的输出来自容器本身。它也解释了我们运行 _docker container run hello-world_ 时发生了什么。

```bash
Hello from Docker!
This message shows that your installation appears to be working correctly.

To generate this message, Docker took the following steps:
 1. The Docker client contacted the Docker daemon.
 2. The Docker daemon pulled the "hello-world" image from the Docker Hub.
    (amd64)
 3. The Docker daemon created a new container from that image which runs the
    executable that produces the output you are currently reading.
 4. The Docker daemon streamed that output to the Docker client, which sent it
    to your terminal.

To try something more ambitious, you can run an Ubuntu container with:
 $ docker container run -it ubuntu bash

Share images, automate workflows, and more with a free Docker ID:
 https://hub.docker.com/

For more examples and ideas, visit:
 https://docs.docker.com/get-started/
```

输出里有几个需要我们了解的新东西。<i>Docker 守护进程</i>（Docker daemon）是一个后台服务，负责保证容器运行，而我们用 <i>Docker 客户端</i>（Docker client）与守护进程交互。现在，我们已经与第一个镜像打过交道，并从它创建了一个容器。在该容器执行期间，我们收到了这些输出。

<div class="tasks">

### 练习 12.2

其中有些练习不需要你在文件里写任何代码或配置。
在这些练习中，你应该用 [script](https://man7.org/linux/man-pages/man1/script.1.html) 命令记录你用过的命令。你可以亲自试一下：用 _script_ 开始记录，用 _echo "hello"_ 产生一点输出，再用 _exit_ 停止记录。它会把你的操作保存到一个名为「typescript」的文件中。

如果 _script_ 用不了，直接把用过的所有命令复制粘贴到一个文本文件里就行。

#### 练习 12.2：运行你的第二个容器

> 用 _script_ 记录你的操作，把文件保存为 script-answers/exercise12_2.txt

hello-world 的输出给我们布置了一个颇有雄心的任务。请完成以下步骤。

第 1 步：用 hello-world 给出的命令运行一个 Ubuntu 容器

第 1 步会让你直接进入容器中的 bash。你可以访问容器内的所有文件和工具。下面的步骤都在容器内执行：

第 2 步：创建目录 <i>/usr/src/app</i>

第 3 步：创建文件 <i>/usr/src/app/index.js</i>

第 4 步：运行 <i>exit</i> 退出容器

如何创建目录和文件，Google 一下应该就能解决。

</div>

### Ubuntu 镜像

你刚才用来运行 Ubuntu 容器的命令 _docker container run -it ubuntu bash_，比之前运行 hello-world 时多了几样东西。我们看看 --help 来弄清楚。我会删去部分输出，以便集中看相关内容。

```bash
$ docker container run --help

Usage:  docker container run [OPTIONS] IMAGE [COMMAND] [ARG...]
Run a command in a new container

Options:
  ...
  -i, --interactive                    Keep STDIN open even if not attached
  -t, --tty                            Allocate a pseudo-TTY
  ...
```

两个选项（或者叫标志，flag）_-it_ 保证我们能与容器交互。在选项之后，我们指定要运行的镜像是 _ubuntu_。最后是命令 _bash_，它会在容器启动时在容器内执行。

你可以试试 ubuntu 镜像能执行的其他命令。例如运行 _docker container run --rm ubuntu ls_。_ls_ 命令会列出目录中的所有文件，_--rm_ 标志会在执行完毕后删除容器。通常情况下，容器不会自动删除。

我们继续处理第一个 ubuntu 容器，里面放着 **index.js** 文件。自从我们退出之后，这个容器已经停止运行。可以用 _container ls -a_ 列出所有容器，_-a_（即 --all）会把已经退出的容器也列出来。

```bash
$ docker container ls -a
CONTAINER ID   IMAGE     COMMAND   CREATED          STATUS                            NAMES
b8548b9faec3   ubuntu    "bash"    3 minutes ago    Exited (0) 6 seconds ago          hopeful_clarke
```

指定容器时有两种方式。第一列的标识符几乎总是可以用来与容器交互。此外，大多数命令也接受容器名称，这种方式对人更友好。在我这里，容器的名字是自动生成的 **"hopeful_clarke"**。

容器已经退出了，但我们仍可以用 start 命令重新启动它，该命令接受容器的 id 或名称作为参数：_start <i>CONTAINER-ID-OR-CONTAINER-NAME</i>_。

```bash
$ docker start hopeful_clarke
hopeful_clarke
```

start 命令会启动我们之前的同一个容器。不幸的是，启动时忘了加 _--interactive_ 标志，所以无法与它交互。

正如 _container ls -a_ 命令所示，这个容器实际上正在运行，只是我们无法与它通信：

```bash
$ docker container ls -a
CONTAINER ID   IMAGE     COMMAND   CREATED          STATUS                            NAMES
b8548b9faec3   ubuntu    "bash"    7 minutes ago    Up (0) 15 seconds ago            hopeful_clarke
```

注意，我们也可以不带 _-a_ 标志执行该命令，只查看正在运行的容器：

```bash
$ docker container ls
CONTAINER ID   IMAGE     COMMAND   CREATED          STATUS             NAMES
8f5abc55242a   ubuntu    "bash"    8 minutes ago    Up 1 minutes       hopeful_clarke             
```

我们用 _kill <i>CONTAINER-ID-OR-CONTAINER-NAME</i>_ 命令把它杀掉，然后再试一次。

```bash
$ docker kill hopeful_clarke
hopeful_clarke
```

_docker kill_ 向进程发送 [SIGKILL 信号](https://man7.org/linux/man-pages/man7/signal.7.html)，强制它退出，从而使容器停止。我们可以用 _container ls -a_ 查看它的状态：

```bash
$ docker container ls -a
CONTAINER ID   IMAGE     COMMAND   CREATED             STATUS                     NAMES
b8548b9faec3   ubuntu     "bash"   26 minutes ago      Exited 2 seconds ago       hopeful_clarke
```

现在重新启动这个容器，这次使用交互模式：

```bash
$ docker start -i hopeful_clarke
root@b8548b9faec3:/#
```

我们来编辑 <i>index.js</i> 文件，加入一些可执行的 JavaScript 代码。只是我们还缺少编辑文件的工具。眼下 Nano 是个不错的文本编辑器。安装方法是在 Google 搜索的第一条结果里找到的。我们省略 sudo，因为我们已经是 root。

```bash
root@b8548b9faec3:/# apt-get update
root@b8548b9faec3:/# apt-get -y install nano
root@b8548b9faec3:/# nano /usr/src/app/index.js
```

现在装好了 nano，可以开始编辑文件了！

<div class="tasks">

### 练习 12.3 - 12.4

#### 练习 12.3：Ubuntu 101

> 用 _script_ 记录你的操作，把文件保存为 script-answers/exercise12_3.txt

用刚装好的 nano 编辑容器内的 _/usr/src/app/index.js_ 文件，添加下面这一行：

```js
console.log('Hello World')
```

如果你不熟悉 Nano，可以在聊天群里求助，或者 Google 一下。

#### 练习 12.4：Ubuntu 102

> 用 _script_ 记录你的操作，把文件保存为 script-answers/exercise12_4.txt

在容器内安装 Node，并在容器里用 _node /usr/src/app/index.js_ 运行 index 文件。

Node 的安装说明有时不太好找，所以这里给你一段可以直接复制粘贴的内容：

```bash
curl -sL https://deb.nodesource.com/setup_16.x | bash
apt install -y nodejs
```

你需要在容器里安装 _curl_。安装方法和刚才安装 _nano_ 一样。

安装完成后，确认你能在容器内用以下命令运行你的代码：

```
root@b8548b9faec3:/# node /usr/src/app/index.js
Hello World
```

</div>

### 其他 docker 命令

现在容器里装好了 Node，可以在容器中执行 JavaScript 了！我们从这个容器创建一个新镜像。_commit <i>CONTAINER-ID-OR-CONTAINER-NAME</i> <i>NEW-IMAGE-NAME</i>_ 会创建一个包含我们所做修改的新镜像。在此之前，你可以用 _container diff_ 查看原镜像与容器之间的差异。

```bash
$ docker commit hopeful_clarke hello-node-world
```

你可以用 _image ls_ 列出自己的镜像：

```bash
$ docker image ls
REPOSITORY                                      TAG         IMAGE ID       CREATED         SIZE
hello-node-world                                latest      eef776183732   9 minutes ago   252MB
ubuntu                                          latest      1318b700e415   2 weeks ago     72.8MB
hello-world                                     latest      d1165f221234   5 months ago    13.3kB
``` 

现在可以像下面这样运行新镜像：

```bash
docker run -it hello-node-world bash
root@4d1b322e1aff:/# node /usr/src/app/index.js
```

要达到同样的结果有多种办法。我们来看一个更好的方案。先用 _container rm_ 删除旧容器，从头开始。

```bash
$ docker container ls -a
CONTAINER ID   IMAGE     COMMAND   CREATED          STATUS                  NAMES
b8548b9faec3   ubuntu    "bash"    31 minutes ago   Exited (0) 9 seconds ago               hopeful_clarke

$ docker container rm hopeful_clarke
hopeful_clarke
```

在当前目录下创建文件 <i>index.js</i>，在里面写入 _console.log('Hello, World')_。暂时还用不到容器。

接下来，我们干脆跳过安装 Node 这一步。Docker Hub 上有大量现成好用的 Docker 镜像。我们使用镜像 [https://hub.docker.com/_/Node](https://hub.docker.com/_/Node)，它已经装好了 Node。我们只需要选一个版本。

顺便说一下，_container run_ 接受 _--name_ 标志，可以用它给容器命名。

```bash
$ docker container run -it --name hello-node node:16 bash
```

我们在容器内为代码创建一个目录：

```
root@77d1023af893:/# mkdir /usr/src/app
```

在这个终端还处于容器内部时，打开另一个终端，用 _container cp_ 命令把文件从你自己的机器复制到容器中。

```bash
$ docker container cp ./index.js hello-node:/usr/src/app/index.js
```

现在可以在容器里运行 _node /usr/src/app/index.js_ 了。我们可以把它提交成另一个新镜像，但还有更好的办法。下一节将完整介绍如何像专业人士一样构建镜像。

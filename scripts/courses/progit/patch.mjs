/**
 * 两类改动，每条 [页, 语言, 原文（字符串或正则）, 换成]，原文对不上时构建会报出来：
 * 1. 中文版落后于英文版、读者照着做会出错或缺了常用操作的地方，补译（海纳协会完成）；
 * 2. 只有一种语言有、且对学员无用的段落（旧链接、外部推广、master 改名专节），删掉以保证对照模式不错位。
 */
const fence = (s) => `\`\`\`console\n${s}\n\`\`\``;
const after = (page, find, add) => [page, "zh", find, `${find}\n\n${add}`];

export const PATCHES = [
  // Git 2.28 起可以改默认分支名
  [
    "first-time-setup", "zh", "## 检查配置信息",
    `## 默认分支名

用 \`git init\` 创建新仓库时，Git 默认把初始分支叫做 *master*。从 2.28 版起，你可以换一个名字。

比如把默认分支名设成 *main*：

${fence("$ git config --global init.defaultBranch main")}

## 检查配置信息`,
  ],
  // git restore 一节
  after(
    "undoing",
    "然而，任何你未提交的东西丢失后很可能再也找不到了。",
    `## 使用 git restore 撤消操作

Git 2.23.0 版引入了一个新命令：\`git restore\`。它基本上是刚刚介绍的 \`git reset\` 的替代品。从 2.23.0 版起，很多撤消操作 Git 会改用 \`git restore\`，不再用 \`git reset\`。

下面沿着刚才的步骤，用 \`git restore\` 代替 \`git reset\` 再撤消一遍。

### 使用 git restore 取消暂存

接下来两个小节演示怎样用 \`git restore\` 处理暂存区和工作目录里的修改。方便之处在于，查看这两个区域状态的命令同时也会提示你怎样撤消。假设你改了两个文件，想分成两次提交，却不小心输入了 \`git add *\`，把它们都暂存了。怎样取消其中一个的暂存？\`git status\` 会提醒你：

${fence(`$ git add *
$ git status
On branch master
Changes to be committed:
  (use "git restore --staged <file>..." to unstage)
\tmodified:   CONTRIBUTING.md
\trenamed:    README.md -> README`)}

“Changes to be committed” 下面写着：用 \`git restore --staged <file>...\` 取消暂存。照着做，取消 \`CONTRIBUTING.md\` 的暂存：

${fence(`$ git restore --staged CONTRIBUTING.md
$ git status
On branch master
Changes to be committed:
  (use "git restore --staged <file>..." to unstage)
\trenamed:    README.md -> README

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
\tmodified:   CONTRIBUTING.md`)}

\`CONTRIBUTING.md\` 仍是修改过的状态，但已经不在暂存区了。

### 使用 git restore 撤消对文件的修改

如果你不想保留对 \`CONTRIBUTING.md\` 的修改，怎样把它还原成上次提交时（或刚克隆下来时）的样子？\`git status\` 同样给出了提示。上面输出里未暂存的部分是这样的：

${fence(`Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
\tmodified:   CONTRIBUTING.md`)}

它明确告诉了你怎样丢弃修改。照着做：

${fence(`$ git restore CONTRIBUTING.md
$ git status
On branch master
Changes to be committed:
  (use "git restore --staged <file>..." to unstage)
\trenamed:    README.md -> README`)}

> **重要**
>
> \`git restore <file>\` 是一个危险的命令。你在那个文件上做的本地修改会全部消失，因为 Git 用最近一次暂存或提交的版本覆盖了它。除非你确定不要这些未保存的修改，否则不要使用它。`,
  ),
  // 分支改名
  after(
    "branch-management",
    "$ git branch --no-merged master\n>   topicA\n>   featureB\n> ```",
    `## 修改分支名

> **当心**
>
> 不要给还有其他协作者在用的分支改名。

假设有个分支叫 \`bad-branch-name\`，你想把它改名为 \`corrected-branch-name\`，同时保留全部历史，远程仓库（GitHub、GitLab 等）上的名字也要一起改。

先用 \`git branch --move\` 在本地改名：

${fence("$ git branch --move bad-branch-name corrected-branch-name")}

这一步只改了本地。要让别人看到新名字，需要推送到远程：

${fence("$ git push --set-upstream origin corrected-branch-name")}

看看现在的状态：

${fence(`$ git branch --all
* corrected-branch-name
  main
  remotes/origin/bad-branch-name
  remotes/origin/corrected-branch-name
  remotes/origin/main`)}

注意，你现在位于分支 \`corrected-branch-name\` 上，远程上也有了它。但旧名字的分支还在远程上，可以用下面的命令删掉：

${fence("$ git push origin --delete bad-branch-name")}

现在，错误的分支名已经完全换成了正确的名字。`,
  ),
  // git switch
  after(
    "branches-in-a-nutshell",
    "这可以用 `git checkout -b <newbranchname>` 一条命令搞定。",
    `> **注意**
>
> 从 Git 2.23 版起，也可以用 \`git switch\` 代替 \`git checkout\`：切换到已有分支用 \`git switch testing-branch\`；新建并切换用 \`git switch -c new-branch\`（\`-c\` 即 \`--create\`）；回到上一个分支用 \`git switch -\`。`,
  ),
  // git pull 的 pull.rebase 警告
  after(
    "remotes",
    "运行 `git pull` 通常会从最初克隆的服务器上抓取数据并自动尝试合并到当前所在的分支。",
    `> **注意**
>
> 从 Git 2.27 版起，如果没有设置 \`pull.rebase\`，\`git pull\` 会给出警告。想保持默认行为（能快进就快进，否则生成合并提交），运行 \`git config --global pull.rebase "false"\`；想在拉取时变基，运行 \`git config --global pull.rebase "true"\`。`,
  ),
  // 变基做到一半想放弃
  after(
    "rewriting-history",
    "所以要确保列表中的提交还没有推送到共享仓库中。",
    `变基进行到一半如果觉得不对，可以随时停下：输入 \`git rebase --abort\`，仓库会回到变基开始之前的状态。如果变基已经完成才发现结果不是想要的，可以用 \`git reflog\` 找回分支之前的版本，详见 [“数据恢复”](/courses/progit/learn/maintenance-recovery)。`,
  ),
  // 过时或写错的名称
  ["help", "zh", "Freenode IRC 服务器 <https://freenode.net>", "Libera Chat IRC 服务器 <https://libera.chat/>"],
  ["commands", "zh", "`git send-mail` 命令用来", "`git send-email` 命令用来"],
  ["replace", "zh", "`622e882` 占位", "`622e88e` 占位"],
  ["advanced-merging", "zh", "之前在 &lt;[“三点”]", "之前在 [“三点”]"],
  ["commands", "zh", "较长的选项可以。", "较长的选项可以缩写。"],
  ["github-contributing", "zh", "我们在 &lt;[“主题分支”]", "我们在 [“主题分支”]"],
  ["commands", "zh", "在 &lt;_merge_log>> 和", "在 [“合并日志”](/courses/progit/learn/advanced-merging) 和"],
  // —— 以下是删掉单语段落、补齐对照 ——
  ["branch-management", "en", / Do not rename a branch like master\/main\/mainline without having read[^\n]*/, ""],
  ["branch-management", "en", /\n### Changing the master branch name[\s\S]*$/, ""],
  ["distributed-workflows", "en", /## Patterns for Managing Source Code Branches[\s\S]*?(?=## Workflows Summary)/, ""],
  ["contributing", "en", /> \*\*Tip\*\*\n>\n> For help on configuring your system and email[^\n]*\n/, ""],
  ["github-contributing", "zh", "### GitHub 风格的 Markdown\n\n", ""],
  ["installing", "zh", /你也可以将它作为 GitHub for macOS 的一部分来安装[^\n]*\n\n/, ""],
  ["gitlab", "zh", /无论如何，跟着 GitLab 社区版的 readme 文件[^\n]*/, "更多信息请阅读 [GitLab Community Edition (CE) readme](https://gitlab.com/gitlab-org/gitlab-foss/-/blob/master/README.md)。"],
  [
    "viewing-history", "zh", /最后一个很实用的 `git log` 选项是路径（path）[^\n]*/,
    `最后一个很实用的 \`git log\` 过滤选项是路径（path）。如果只关心某些文件或目录的历史，可以在选项的最后指定它们的路径。因为放在最后，要用两个短划线（\`--\`）把前面的选项和后面的路径分开：

${fence("$ git log -- path/to/file")}`,
  ],
  [
    "branches-in-a-nutshell", "zh", /!\[[^\]]*\]\(img\/checkout-master\.webp\)/,
    `> **注意：\`git log\` 并不总是显示所有分支**
>
> 现在运行 \`git log\`，你可能找不到刚建的 testing 分支。分支没有消失，只是 Git 默认只显示当前检出分支之下的提交历史。要看某个分支用 \`git log testing\`，要看所有分支加上 \`--all\`。

![检出时 HEAD 随之移动](img/checkout-master.webp)`,
  ],
  [
    "rewriting-history", "zh", "变基进行到一半如果觉得不对",
    `注意列表中最后一个提交（\`f7f3f6d\`）没有变化：它虽然出现在脚本里，但标记为 “pick”，且在任何改动之前就已应用，所以 Git 保持它原样。

## 删除一个提交

想丢掉某个提交，也可以用 \`rebase -i\`：在列表里把它前面的词改成 “drop”，或者直接删掉那一行。

${fence("pick 461cb2a This commit is OK\ndrop 5aecc10 This commit is broken")}

由于 Git 构造提交对象的方式，删除或修改一个提交会导致它之后的所有提交都被重写。回退得越远，要重建的提交越多；后面的提交如果依赖被删掉的那个，还会产生很多合并冲突。

变基进行到一半如果觉得不对`,
  ],
];

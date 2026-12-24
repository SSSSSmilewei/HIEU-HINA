# 分支管理

> 本页出自《Pro Git》第二版（Scott Chacon、Ben Straub 著），采用 CC BY-NC-SA 3.0 协议。中文为 progit2-zh 项目志愿者翻译的官方中文版（人工翻译），海纳协会只做了排版转换和少量补译。原书的部分输出和界面可能与你安装的版本略有不同。

现在已经创建、合并、删除了一些分支，让我们看看一些常用的分支管理工具。

`git branch` 命令不只是可以创建与删除分支。 如果不加任何参数运行它，会得到当前所有分支的一个列表：

```console
$ git branch
  iss53
* master
  testing
```

注意 `master` 分支前的 `*` 字符：它代表现在检出的那一个分支（也就是说，当前 `HEAD` 指针所指向的分支）。这意味着如果在这时候提交，`master` 分支将会随着新的工作向前移动。如果需要查看每一个分支的最后一次提交，可以运行 `git branch -v` 命令：

```console
$ git branch -v
  iss53   93b412c fix javascript issue
* master  7a98805 Merge branch 'iss53'
  testing 782fd34 add scott to the author list in the readmes
```

`--merged` 与 `--no-merged` 这两个有用的选项可以过滤这个列表中已经合并或尚未合并到当前分支的分支。如果要查看哪些分支已经合并到当前分支，可以运行 `git branch --merged`：

```console
$ git branch --merged
  iss53
* master
```

因为之前已经合并了 `iss53` 分支，所以现在看到它在列表中。在这个列表中分支名字前没有 `*` 号的分支通常可以使用 `git branch -d` 删除掉；你已经将它们的工作整合到了另一个分支，所以并不会失去任何东西。

查看所有包含未合并工作的分支，可以运行 `git branch --no-merged`：

```console
$ git branch --no-merged
  testing
```

这里显示了其他分支。因为它包含了还未合并的工作，尝试使用 `git branch -d` 命令删除它时会失败：

```console
$ git branch -d testing
error: The branch 'testing' is not fully merged.
If you are sure you want to delete it, run 'git branch -D testing'.
```

如果真的想要删除分支并丢掉那些工作，如同帮助信息里所指出的，可以使用 `-D` 选项强制删除它。

> **提示**
>
> 上面描述的选项 `--merged` 和 `--no-merged` 会在没有给定提交或分支名作为参数时，分别列出已合并或未合并到 **当前** 分支的分支。
>
> 你总是可以提供一个附加的参数来查看其它分支的合并状态而不必检出它们。例如，尚未合并到 `master` 分支的有哪些？
>
> ```console
> $ git checkout testing
> $ git branch --no-merged master
>   topicA
>   featureB
> ```

## 修改分支名

> **当心**
>
> 不要给还有其他协作者在用的分支改名。

假设有个分支叫 `bad-branch-name`，你想把它改名为 `corrected-branch-name`，同时保留全部历史，远程仓库（GitHub、GitLab 等）上的名字也要一起改。

先用 `git branch --move` 在本地改名：

```console
$ git branch --move bad-branch-name corrected-branch-name
```

这一步只改了本地。要让别人看到新名字，需要推送到远程：

```console
$ git push --set-upstream origin corrected-branch-name
```

看看现在的状态：

```console
$ git branch --all
* corrected-branch-name
  main
  remotes/origin/bad-branch-name
  remotes/origin/corrected-branch-name
  remotes/origin/main
```

注意，你现在位于分支 `corrected-branch-name` 上，远程上也有了它。但旧名字的分支还在远程上，可以用下面的命令删掉：

```console
$ git push origin --delete bad-branch-name
```

现在，错误的分支名已经完全换成了正确的名字。

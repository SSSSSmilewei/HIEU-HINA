# Study Guide: How to Work Through This Course

> Written by the Hina Association; not part of the book. Text and figures come from *Pro Git*, 2nd Edition (© Scott Chacon, Ben Straub and contributors, CC BY-NC-SA 3.0).

## What This Course Covers

Git is a version control tool: it records what changed in your files and when, lets you go back to any committed version, and lets several people work on one project at the same time.

1. **Getting started** (Chapters 1 and 2): installing and configuring, committing, viewing history, undoing, remotes, tags;
2. **Branching and collaboration** (Chapters 3, 5 and 6): branching, merging, rebasing, common workflows, GitHub;
3. **Going further** (Chapters 7 and 10): `reset`, interactive rebase, stashing, debugging, and what Git actually stores on disk.

## What You Need First

You only need to be able to create folders and edit text files; no programming is required. You need a command line: the terminal on macOS and Linux, or Git Bash, which comes with Git on Windows.

## If You Only Need Git to Hand In Homework

Read “Installing Git” and “First-Time Git Setup” in Chapter 1, then Chapter 2. These are the commands you will use every day (use the repository address your course gives you):

```console
$ git clone <仓库地址>
$ cd <仓库目录>
$ git status
$ git add <改过或新建的文件>
$ git commit -m "说明这次做了什么"
$ git push
```

Run `git status` before handing in: a new file still listed under `Untracked files` has not been committed. After pushing, check on the repository web page that the file is really there. Never commit passwords or keys.

## How to Study Each Section

1. **Type it yourself.** Make a practice directory, follow the commands in the book, and after each step run `git status` and `git log --oneline --graph --all` to see what happened.
2. **Understand pointers through the figures.** For branches, `HEAD`, `reset` and rebase, drawing commits and pointers helps more than memorizing commands.
3. **Try dangerous commands in a practice repository.** Try `reset --hard`, `rebase` and `push --force` somewhere unimportant first.
4. **Do the exercises.** The questions at the end of each section check that you understood it.

## Suggested Pace

The main line takes about 30 hours. At about four sections a week that is roughly two months. If you are short of time, read Chapters 1 and 2 and the first four sections of Chapter 3.

## What You Can Skip

Anything marked optional can be skipped: the short history of Git, aliases, Chapter 4 (running your own server), Chapter 8 (customizing Git), the maintainer parts of Chapters 5 and 6, signing, rerere, submodules, bundling, replace and credential storage in Chapter 7, and the refspec, transfer protocols and environment variables in Chapter 10. The command reference in the appendix is for looking things up.

Chapter 9 (Git and other systems) and the other two appendices of the book are not included.

## While Reading

- **Version differences.** Some command output in the book comes from older Git versions, so messages may differ from yours.
- **`master` and `main`.** The book mostly uses `master` as the default branch name, while many repositories now use `main`. Use the real name in your repository (check with `git branch`).
- **GitHub.** Some of the screens in Chapter 6 are out of date; trust what the website shows. Pushing over HTTPS needs a personal access token, not your password.

## English Version

You can switch between Chinese, English and side-by-side in the top right corner. English is the original. The Chinese edition is a little older: the places that affect what you type have been filled in, but other wording differences were not updated paragraph by paragraph.

## If Images or Links Do Not Open

Text and figures are stored on this site and need no other website. Skip any external link that does not open. The book is also online at [git-scm.com/book](https://git-scm.com/book/en/v2).

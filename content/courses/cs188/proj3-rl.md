# 项目 3：强化学习

> 本页由海纳协会依据 UC Berkeley CS188 官方项目说明改写，仅供本校内部非商业学习交流；做项目时请以官方项目页原文为准。

## 这个项目是什么

官方项目 3：实现值迭代和 Q-learning。先在网格世界（Gridworld）里做离线规划与试错学习，再把学到的 Q-learner 放上吃豆人。9 道题覆盖批量值迭代、桥网格参数分析、优先扫描值迭代（官方附加分题）、epsilon-greedy 探索，以及用特征近似的 Q-learning。

## 怎么开工

- 在本条目打开「作业台」，起始代码已经装好：只有三个文件可改（`valueIterationAgents.py`、`qlearningAgents.py`、`analysis.py`），其余一律只读；所有要填的位置都是 `*** YOUR CODE HERE ***`。
- 在编辑器里写代码，点「提交」后站内用官方 autograder 无头判题：该题官方用例**全部通过**才算 AC，测试输出原样带回，方便照着报错修。
- 判题通过后，代码自动保存进你的代码仓库（`reinforcement` 目录），「我的仓库」里能看到每次通过的版本，也可以下载回来继续改。

## 官方对照

官方项目页（英文）和起始代码 zip 挂在本条目的链接区。官方第 10 题（AI Usage Reflection）只是在 Gradescope 填表，站内不收。站内判题与官方命令 `python3 autograder.py -q qN --no-graphics` 用同一套用例，本地想先自测也可以照这条命令跑。

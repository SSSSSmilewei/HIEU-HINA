> 本页是北京大学编译原理实践课程官方在线文档（pku-minic/online-doc，文档 v2.0.0）的中文原文，由生成脚本自官方仓库原样搬运，仅将图片与站内链接改为绝对地址，未改写内容。官方文档由 MaxXing 撰写，采用 CC BY-NC-SA 4.0 许可（署名—非商业性使用—相同方式共享），原文见 pku-minic.github.io/online-doc。本页英文对照由海纳协会借助机器翻译批量生成、经抽查修订，是非官方译文，如有出入以中文原文为准；两者都仅供本校师生内部非商业学习交流使用，不得对外转载。

# 示例编译器

我们实现了两个基于 Koopa IR, 可以将 SysY 编译到 RISC-V 汇编的示例编译器, 供大家参考:

* **Rust 实现:** [kira-rs](https://github.com/pku-minic/kira-rs), 前端基于 lalrpop.
* **C++ 实现:** [kira-cpp](https://github.com/pku-minic/kira-cpp), 前端基于 Flex/Bison. (暂未完成, 404 是正常现象)

> **警告：**遵守学术诚信, 请勿直接抄袭/拷贝示例编译器的实现!
<br><br>
如发现同学们的代码存在雷同现象, 我们将进行严肃处理. 见[学术诚信](https://pku-minic.github.io/online-doc/#/preface/lab?id=学术诚信)部分的描述.

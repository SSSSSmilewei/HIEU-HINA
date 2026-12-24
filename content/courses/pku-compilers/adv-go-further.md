> 本页原为北京大学编译原理实践课程在线文档（`pku-minic/online-doc`，CC BY-NC-SA 4.0）中的待补充章节；现由海纳协会编写站内双语进阶路线指南，供完成 Lv1–Lv9 主线后的同学继续深入编译系统与语言实现领域。仅供本校师生内部非商业学习交流使用，不得对外转载。

# Lv9+.6. 向着更远处进发

走到这里，你已经从零打造出一台能够将完整 SysY 语言编译为可运行 RISC-V 汇编的编译器，并在选做章节里初探了数据流分析、SSA 形式、中端优化与寄存器分配。完成这门实践课并不是终点，而是真正踏入**编程语言实现与编译系统（PL & Compilers）**大门的起点。下面这份路线图整理了四个最值得继续探索的方向、经典教材与开源实践项目。

## 一、深耕中端优化与 SSA 体系

你在主线中实现的 Koopa IR 已经具备了基本块、控制流与类 LLVM 的结构。如果对「编译器如何把慢代码自动变快」着迷，可以按以下阶梯继续推进：

1. **支配树与完整 SSA 构造**：实现 Lengauer–Tarjan 支配树算法与支配边界（Dominance Frontier）计算，编写标准的 `Mem2Reg` Pass，把栈上局部变量的 `alloc`/`load`/`store` 提升为带 $\phi$ 节点的纯 SSA 值，再配合 **稀疏条件常量传播（SCCP）** 与 **积极死代码消除（ADCE）** 感受 SSA 带来的分析威力。
2. **经典标量与循环优化**：全局值编号（GVN）、公共子表达式消除（CSE）、循环不变量外提（LICM）、归纳变量简化与函数内联（Inlining）。尝试在自己的 SysY 性能测试集上量化每一个 Pass 带来的周期数下降。
3. **现代工业框架 LLVM 与 MLIR**：阅读官方 *Kaleidoscope* 教程，动手写一个自定义 LLVM Pass；若对 AI 编译器或异构计算感兴趣，进一步学习 **MLIR**（多级中间表示），理解方言（Dialect）与渐进式降级（Progressive Lowering）的思想。

## 二、攻克高质量后端与代码生成

从「生成正确汇编」到「生成接近 `clang -O2` 的紧凑高效汇编」，后端是一片极富魅力的工程深水区：

- **指令选择（Instruction Selection）**：从朴素的逐条翻译升级为基于树模式匹配（Maximal Munch / BURS）或 DAG 匹配的选择器，充分利用 RISC-V 的立即数偏移、乘加指令与伪指令折叠。
- **寄存器分配（Register Allocation）**：对比你在站内练过的 **线性扫描（Linear Scan，常用于 JIT 与快速编译）** 与经典的 **图着色算法（Iterated Register Coalescing, George & Appel）**，补全活变量分析、溢出代价估算与移动指令合并（Coalescing）。
- **指令调度与窥孔优化（Peephole）**：消除冗余的 `mv`/`sw`+`lw` 回读，理解现代超标量乱序 CPU 流水线对分支预测与指令级并行（ILP）的偏好。

## 三、扩展语言特性与探索运行时系统

把你的 SysY 编译器继续向前推一步，你会自然触碰到**编程语言设计（PL）与运行时（Runtime）**的核心问题：

- **更丰富的类型系统**：为语言加入结构体（`struct`）、浮点数（RISC-V F/D 扩展）、指针算术、泛型（单态化 vs. 类型擦除）或代数数据类型（ADT）与模式匹配。
- **闭包与一等函数**：思考如何把捕获外部局部变量的嵌套函数编译成底层代码——通过闭包转换（Closure Conversion）与堆分配环境对象打通函数式语言实现。
- **垃圾回收（GC）与 JIT**：实现一个简单的标记-清除（Mark-Sweep）或复制式（Copying）垃圾回收器，或者借助字节码虚拟机体验从解释器 → 基线 JIT → 优化 JIT 的完整演化路径。

## 四、推荐书单与进阶开源项目

| 类别 | 推荐资源 | 适合阶段与特点 |
| --- | --- | --- |
| 入门与直觉 | *Crafting Interpreters*（Robert Nystrom，免费在线） | 手把手写完树遍历解释器与 C 语言字节码虚拟机，行文极佳，适合巩固前端与运行时直觉。 |
| 经典系统实践 | *Modern Compiler Implementation*（虎书，Andrew Appel） | 偏重现代工程实现，图着色寄存器分配与 SSA 章节尤为经典。 |
| 中后端优化 | *Engineering a Compiler*（Cooper & Torczon） | 体系清晰、覆盖数据流分析、SSA、指令选择、调度与寄存器分配，最贴近现代编译工程。 |
| 理论大全 | *Compilers: Principles, Techniques, and Tools*（龙书，Aho 等） | 形式语言、LR/LALR 语法分析与类型论的权威参考书，适合当案头工具书查阅。 |
| 真实代码阅读 | `chibicc`（Rui Ueyama）、`tinycc`、`Cranelift`、`LLVM` | `chibicc` 仅数千行 C 代码即实现完整 C11 编译器，Git 提交记录就是一部活教材；`Cranelift` 是 Rust 编写的现代高性能代码生成后端。 |

祝你在编译与系统的世界里越走越远——当你再打开任意一门语言或工具链的源码仓库时，它对你来说已经不再是一座不可逾越的高山。

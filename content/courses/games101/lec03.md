> 本页是海纳协会依据闫令琪教授 GAMES101《现代计算机图形学入门》官方课程（B 站官方 22 讲全集与官方幻灯片）整理编写的站内讲义，不是官方笔记，力求与课程讲解一一对应；英文对照为机器辅助翻译，如有出入以中文为准。课程 © 闫令琪（加州大学圣巴巴拉分校）与 GAMES 课程组，官方视频与幻灯片见本条目链接。本页仅供本校师生内部非商业学习交流使用，不得对外转载。

## 为什么要用矩阵表示变换

平移、旋转、缩放、投影……图形学里的一切空间操作都希望写成「一个矩阵乘上坐标」。这样复杂变换就能通过矩阵连乘组合起来，GPU 也只需做同一件事：大量的「矩阵 × 向量」。

## 二维变换

设点 $p = (x, y)^T$，变换后为 $p' = M p$。

**缩放**（scale）：把图形沿 $x$、$y$ 方向分别放大 $s_x$、$s_y$ 倍：

$$M_{\text{scale}} = \begin{pmatrix} s_x & 0 \\ 0 & s_y \end{pmatrix}$$

**剪切**（shear）：把图形「推斜」，例如竖直线向右倾：

$$M_{\text{shear}} = \begin{pmatrix} 1 & a \\ 0 & 1 \end{pmatrix}$$

**旋转**（rotate）：绕**原点**逆时针旋转 $\theta$：

$$M_{\text{rotate}} = \begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix}$$

验证：把 $(1,0)^T$ 代进去，得到 $(\cos\theta, \sin\theta)^T$，正是单位圆上转过 $\theta$ 角的位置。注意 $M_{\text{rotate}}$ 是**正交矩阵**（每列都是单位向量且两两垂直），所以它的逆（反向旋转）就是转置。

**平移**（translate）：$p' = p + t = (x + t_x,\ y + t_y)^T$。坏消息：这是加法，**写不成 2×2 矩阵乘法**——平移是线性变换里唯一的例外（仿射变换 affine transformation = 线性变换 + 平移）。

## 齐次坐标：让平移也变成乘法

为了把平移也统一进「乘一个矩阵」，引入**齐次坐标**（homogeneous coordinates）：二维点写成 $(x, y, 1)^T$，二维**向量**写成 $(x, y, 0)^T$（向量没有位置概念，平移不该改变向量——末位的 1 或 0 正好保证了这一点）。

- 点 $+$ 点 $=$ 点的两倍 $(x+x', y+y', 2)^T$，齐次除以 2 后表示 $(x+x')/2$——**两个点的中点**。这是齐次坐标带来的额外好处。
- 点 $+$ 向量 $=$ 点（点沿向量移动）；向量 $+$ 向量 $=$ 向量。

在齐次坐标下平移变成矩阵乘法：

$$T(t_x, t_y) = \begin{pmatrix} 1 & 0 & t_x \\ 0 & 1 & t_y \\ 0 & 0 & 1 \end{pmatrix}, \qquad \begin{pmatrix} x + t_x \\ y + t_y \\ 1 \end{pmatrix} = T \begin{pmatrix} x \\ y \\ 1 \end{pmatrix}$$

缩放、旋转也升成 3×3（左上角放原来的 2×2 矩阵），统称**仿射变换** $M_{3\times3} = \begin{pmatrix} A & t \\ 0 & 1 \end{pmatrix}$，其中 $A$ 是 2×2 线性部分。

## 变换的次序：先乘谁？

把点先平移 $T$ 再旋转 $R$，写成矩阵是 $p' = R\,(T\,p)$——**矩阵从右往左作用**。因此组合矩阵为 $M = R\,T$（旋转矩阵左乘平移矩阵）。顺序一换结果完全不同，这是初学最常踩的坑。

先线性后平移的约定下，仿射组合 $M = T \cdot R \cdot S$ 表示「先缩放、再旋转、最后平移」。

**分解复杂变换**的常用技巧：想绕任意点 $c$ 旋转？先把 $c$ 平移到原点、旋转、再平移回去：$M = T(c)\,R(\theta)\,T(-c)$。三维里同理，任何复杂运动都能拆成基础变换的乘积。

## 三维变换

齐次坐标升到四维：点 $(x,y,z,1)^T$、向量 $(x,y,z,0)^T$。仿射变换矩阵是 4×4。三维旋转分别绕三根坐标轴：

$$R_x(\alpha) = \begin{pmatrix} 1 & 0 & 0 & 0 \\ 0 & \cos\alpha & -\sin\alpha & 0 \\ 0 & \sin\alpha & \cos\alpha & 0 \\ 0 & 0 & 0 & 1 \end{pmatrix}, \quad R_y(\alpha) = \begin{pmatrix} \cos\alpha & 0 & \sin\alpha & 0 \\ 0 & 1 & 0 & 0 \\ -\sin\alpha & 0 & \cos\alpha & 0 \\ 0 & 0 & 0 & 1 \end{pmatrix}, \quad R_z(\alpha) = \begin{pmatrix} \cos\alpha & -\sin\alpha & 0 & 0 \\ \sin\alpha & \cos\alpha & 0 & 0 \\ 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & 1 \end{pmatrix}$$

观察 $R_y$：它的 $\sin$ 位置与另外两个**不同**（符号相反）。原因是 $\vec{x} \times \vec{y} = \vec{z}$、$\vec{y} \times \vec{z} = \vec{x}$，但 $\vec{z} \times \vec{x} = \vec{y}$ 而不是 $\vec{x} \times \vec{z}$——右手系的循环性在 $y$ 轴上断开，考试常考这个细节。

**绕任意轴旋转：罗德里格斯旋转公式**（Rodrigues' rotation formula）。要绕过原点、方向为单位向量 $\vec{n}$ 的轴旋转角度 $\alpha$，把向量 $\vec{v}$ 分解成平行轴的分量与垂直轴的分量，平行分量不变、垂直分量在垂直平面内旋转：

$$R(\vec{n}, \alpha)\,\vec{v} = \vec{v}\cos\alpha + (\vec{n} \times \vec{v})\sin\alpha + \vec{n}\,(\vec{n} \cdot \vec{v})(1 - \cos\alpha)$$

对应的矩阵可以直接查表写出（本站作业「旋转与投影」的选做进阶就实现它）。绕不过原点的轴旋转，用「平移到原点 → 旋转 → 平移回」的三步组合解决。

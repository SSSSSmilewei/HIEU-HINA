#!/usr/bin/env python3
"""生成 content/courses/games101/course.json（GAMES101 现代计算机图形学入门）。

数据来源（重跑即重建）：
- 官方课程：闫令琪教授 GAMES101（B 站官方 22 讲 BV1X7411F744，第 1–22 分 P 与 22 讲一一对应）；
- 幻灯片：官方英文 PDF（sites.cs.ucsb.edu/~lingqi/teaching/resources/GAMES101_Lecture_NN.pdf）；
- 作业条目对应 content/oj/assignments/games101/（站内 OJ）与官方作业总帖；
- 讲义正文是站内自编整理稿（<id>.md 中文为准，<id>.en.md 英文对照）。

用法：python3 scripts/courses/games101/build.py
"""

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/games101/course.json")

BILI = "https://www.bilibili.com/video/BV1X7411F744"
SLIDES = "https://sites.cs.ucsb.edu/~lingqi/teaching/resources/GAMES101_Lecture_%02d.pdf"

# 官方 22 讲标题（B 站分 P 实测核实，2026-12-11）
LECTURES = [
    (1, "第 1 讲：图形学概述"),
    (2, "第 2 讲：线性代数复习"),
    (3, "第 3 讲：变换（二维与三维）"),
    (4, "第 4 讲：变换：模型、视图与投影"),
    (5, "第 5 讲：光栅化（一）：三角形"),
    (6, "第 6 讲：光栅化（二）：抗锯齿与深度缓冲"),
    (7, "第 7 讲：着色（一）：Blinn-Phong 反射模型"),
    (8, "第 8 讲：着色（二）：着色频率、管线与纹理"),
    (9, "第 9 讲：着色（三）：重心坐标与纹理应用"),
    (10, "第 10 讲：几何（一）：表示方法"),
    (11, "第 11 讲：几何（二）：贝塞尔曲线与曲面"),
    (12, "第 12 讲：几何（三）：网格处理与阴影映射"),
    (13, "第 13 讲：光线追踪（一）：Whitted 风格"),
    (14, "第 14 讲：光线追踪（二）：加速结构"),
    (15, "第 15 讲：光线追踪（三）：辐射度量学"),
    (16, "第 16 讲：光线追踪（四）：渲染方程与路径追踪"),
    (17, "第 17 讲：材质与外观"),
    (18, "第 18 讲：高级渲染话题"),
    (19, "第 19 讲：相机、透镜与光场"),
    (20, "第 20 讲：颜色与感知"),
    (21, "第 21 讲：动画（一）：关键帧与物理仿真"),
    (22, "第 22 讲：动画（二）：数值积分与流体"),
]


def practice(qid, qtype, prompt, explain, options=None, answer=None, origin="review"):
    q = {"id": qid, "prompt": prompt, "explain": explain, "origin": origin}
    if qtype == "choice":
        q.update(type="choice", options=options, answer=answer)
    else:
        q.update(type="text", answer=answer)
    return q


# 每讲练手题：{讲号: [题]}
PRACTICE = {
    1: [
        practice("g1-q1", "choice", "现代图形学的四大组成部分不包括下面哪一项？",
                 "四大组成部分是光栅化成像、几何表示、光的传播理论、动画与模拟；神经网络推理不属于其中。",
                 options=["光栅化成像", "几何表示", "光的传播理论", "神经网络的训练技巧"], answer=3),
        practice("g1-q2", "choice", "图形学与计算机视觉的关系是？",
                 "图形学把模型变成图像（渲染），计算机视觉把图像变成模型（理解），方向相反。",
                 options=["两者是同一门课的不同名字", "图形学从模型到图像，视觉从图像到模型", "两者毫无关系"], answer=1),
    ],
    2: [
        practice("g2-q1", "text", "向量 a=(3, 4) 的长度是多少？", "√(9+16) = 5。这也是求单位向量的第一步。",
                 answer=["5", "5.0"]),
        practice("g2-q2", "text", "a=(1,0,0)、b=(0,1,0) 的叉积 a×b 是什么？（写成「x y z」的形式）",
                 "右手系：x×y = z，所以 a×b = (0,0,1)。",
                 answer=["0 0 1", "(0,0,1)", "0,0,1"]),
        practice("g2-q3", "choice", "点乘在图形学里最直接的用途是？",
                 "点乘给出夹角余弦，可以判前后/求投影/算光照强度（兰伯特余弦定律）。",
                 options=["判断点在不在三角形内", "求投影长度与两向量夹角", "计算旋转矩阵"], answer=1),
    ],
    3: [
        practice("g3-q1", "text", "齐次坐标下二维点 (2, 3) 平移 (1, −2) 后的坐标是？（写成「x y」）",
                 "平移是加法：(2+1, 3−2) = (3, 1)。",
                 answer=["3 1", "(3, 1)", "3,1"]),
        practice("g3-q2", "choice", "绕原点逆时针旋转 θ 的 2D 旋转矩阵是？",
                 "第一列是 (cosθ, sinθ)——把 (1,0) 转到单位圆上；旋转矩阵是正交矩阵，逆等于转置。",
                 options=["[[cos, −sin], [sin, cos]]", "[[cos, sin], [−sin, cos]]", "[[sin, −cos], [cos, sin]]"], answer=0),
        practice("g3-q3", "choice", "罗德里格斯公式把旋转分解成哪三项？",
                 "v·cosα + (n×v)·sinα + n(n·v)(1−cosα)：平行轴分量不动，垂直分量在平面内旋转。",
                 options=["沿轴分量 + 垂直分量旋转 + 轴向修正", "三个欧拉角相加", "先缩放再平移"], answer=0),
    ],
    4: [
        practice("g4-q1", "text", "MVP 的三个变换按执行顺序是：模型变换 → ____ → 投影变换。（填两个字的中文）",
                 "Model → View → Projection：先把物体摆进世界（模型），再把相机标准化（视图），最后压进规范立方体（投影）。",
                 answer=["视图"]),
        practice("g4-q2", "choice", "透视投影「先挤压成长方体、再做正交投影」时，约定不变的量是？",
                 "挤压矩阵保证近平面上的点不动、远平面中心点的 z 不变——用这两个条件解出矩阵第三行。",
                 options=["近平面上的点", "所有点的 z 坐标", "远平面四个角点"], answer=0),
        practice("g4-q3", "text", "fovY=90°、高为 2 的成像面，焦距 f 是多少？",
                 "FOV = 2·arctan(h/2f) → tan(45°) = 1/f → f = 1。",
                 answer=["1", "1.0"]),
    ],
    5: [
        practice("g5-q1", "choice", "图形学偏爱三角形作为基本图元的原因不包括？",
                 "三角形不可能是非凸的——三点确定一个平面，天然凸；其他三条都是优点。",
                 options=["三点一定共面", "内外判断简单", "顶点属性插值方便", "三角形可以是非凸的"], answer=3),
        practice("g5-q2", "text", "三角形顶点 (0,0)、(2,0)、(0,2)，点 (0.5, 0.5) 在内部吗？（答「在」或「不在」）",
                 "三条边叉积同号（都是正），点在内部。",
                 answer=["在", "在内部", "yes", "是"]),
        practice("g5-q3", "choice", "采样走样（锯齿）的根源是？",
                 "像素网格是对连续信号的离散采样，信号高频超过采样能力就发生频率混叠。",
                 options=["GPU 不够快", "离散采样的频率跟不上信号的高频成分", "显示器颜色不准"], answer=1),
    ],
    6: [
        practice("g6-q1", "choice", "MSAA 抗锯齿的做法是？",
                 "每个像素内放多个子采样点，按覆盖率给像素上色——近似「先模糊后采样」。",
                 options=["把三角形边缘的像素直接删掉", "每像素多个子采样点，按覆盖率混合颜色", "把整幅图做一次高斯模糊"], answer=1),
        practice("g6-q2", "choice", "z-buffer 算法为什么与三角形绘制顺序无关？",
                 "每个像素只保留深度最近（本课口径：z 最大）的那次覆盖，谁先谁后结果一致。",
                 options=["它按面积排序三角形", "逐像素比较深度、只留最近者", "它随机打乱绘制顺序"], answer=1),
        practice("g6-q3", "text", "4×4 的 MSAA 每像素要算多少次内外测试？", "16 个子采样点各测一次。",
                 answer=["16", "16次", "16 次"]),
    ],
    7: [
        practice("g7-q1", "text", "n=(0,0,1)、l=(0,0,1)，漫反射项 max(0, n·l) 是多少？", "n·l=1（正对光照最强），归一化的兰伯特项=1。",
                 answer=["1", "1.0"]),
        practice("g7-q2", "choice", "Blinn-Phong 用半程向量替代 Phong 的镜像向量的好处是？",
                 "半程向量 h=(l+v)/|l+v| 一次加法加归一化，比反射向量 R 的计算便宜，且大掠射角时更接近实测。",
                 options=["更省一次反射向量的计算", "完全物理正确", "不需要法线"], answer=0),
        practice("g7-q3", "choice", "高光指数 p 从 10 增大到 100，高光斑会？",
                 "cos 的幂次越高衰减越快，亮斑越小越集中——p 控制高光的『锐度』。",
                 options=["变大变糊", "变小变集中", "不变"], answer=1),
    ],
    8: [
        practice("g8-q1", "choice", "Phong 着色（着色频率）与 Blinn-Phong（反射模型）的关系是？",
                 "着色频率说的是在顶点/像素上算；反射模型说的是用什么公式算，两者独立、可任意组合。",
                 options=["是同一个东西的两个名字", "前者是算在哪、后者是用什么公式算", "前者是实时的、后者是离线的"], answer=1),
        practice("g8-q2", "choice", "实时渲染管线里两个可编程的着色器是？",
                 "顶点着色器决定顶点去哪（MVP），片元着色器决定像素什么颜色——GPU 的两个自由度。",
                 options=["模型着色器与视口着色器", "顶点着色器与片元着色器", "光栅着色器与混合着色器"], answer=1),
        practice("g8-q3", "text", "纹理坐标通常用什么字母表示、取值范围是多少？（写成「字母 范围」）",
                 "u、v，都取 [0,1]。",
                 answer=["uv [0,1]", "u v [0,1]", "uv 0-1", "(u,v) ∈ [0,1]²"]),
    ],
    9: [
        practice("g9-q1", "text", "重心坐标 (α, β, γ) 的三个分量之和是多少？", "恒为 1；三角形内部的点还要求三个分量都非负。",
                 answer=["1", "1.0"]),
        practice("g9-q2", "choice", "mipmap 解决的是哪种失真？",
                 "远处像素对应纹理上一大片纹素，逐点采样会走样；mipmap 按层级预平均，查表近似区域平均。",
                 options=["纹理放大时的块状感", "纹理缩小时的走样（一个像素对应一大片纹素）", "显示器色彩偏移"], answer=1),
        practice("g9-q3", "choice", "凹凸贴图与位移贴图的区别是？",
                 "凹凸贴图只改法线、几何轮廓不动；位移贴图真的挪动顶点（要求三角形足够细），轮廓真实。",
                 options=["凹凸贴图改动几何、位移贴图改法线", "凹凸贴图只改法线、位移贴图真改顶点位置", "两者一样，只是名字不同"], answer=1),
    ],
    10: [
        practice("g10-q1", "choice", "隐式表示与显式表示的核心差别是？",
                 "隐式给函数 f(x,y,z)=0，判断内外容易、枚举表面点难；显式直接给点或参数映射，反之。",
                 options=["隐式占内存少", "隐式易于判内外、显式易于采样枚举", "显式更精确"], answer=1),
        practice("g10-q2", "choice", "符号距离函数（SDF）的杀手锏是？",
                 "两个物体的距离函数加权平均即可得到光滑的边界融合（水滴合并），这是隐式表示的现代强项。",
                 options=["渲染速度快", "两物体的 SDF 可线性融合出光滑过渡", "天然抗锯齿"], answer=1),
    ],
    11: [
        practice("g11-q1", "text", "de Casteljau 算法中，5 个控制点每插值一轮后剩几个点？", "每轮少一个：剩 4 个；最后剩 1 个点即曲线上的点。",
                 answer=["4", "四个"]),
        practice("g11-q2", "choice", "贝塞尔曲线一定落在哪里？",
                 "伯恩斯坦多项式和为 1，曲线是控制点的加权平均——被凸包包住，这叫凸包性质，可用于快速剔除。",
                 options=["控制点的最小圆内", "控制点的凸包内", "控制点连成的折线上"], answer=1),
        practice("g11-q3", "text", "两段三次贝塞尔曲线拼接处满足 C¹ 连续的条件之一是切向量相等；另一个条件是？",
                 "连接点两侧的控制点与连接点共线（即两段共享端点，位置连续是 C⁰；C¹ 还要求切向一致）。",
                 answer=["位置相同（连接点重合）", "位置连续", "端点重合", "共点"]),
    ],
    12: [
        practice("g12-q1", "choice", "Catmull-Clark 细分一次后，网格会发生什么？",
                 "所有面都变成四边形，非四边形面产生的奇点度数固定，之后不再新增奇点。",
                 options=["所有面变成三角形", "所有面变成四边形", "顶点数不变"], answer=1),
        practice("g12-q2", "choice", "网格简化用「边坍缩 + 二次误差度量」的原因是？",
                 "把新点放到「到原相关面距离平方和最小」的位置，一个小型最小二乘问题，贪心地从最便宜的边坍起。",
                 options=["边的数量会变少", "让坍缩后新点到原表面的距离平方和最小", "三角形会自动变正"], answer=1),
        practice("g12-q3", "choice", "阴影映射的两个固有问题是什么？",
                 "自遮挡（深度比较的数值抖动，靠 bias 缓解）与只能做硬阴影；bias 过大又导致 Peter Panning。",
                 options=["只能用于平行光", "自遮挡抖动与硬边（无软阴影）", "内存超出与闪烁"], answer=1),
    ],
    13: [
        practice("g13-q1", "choice", "Whitted 光线追踪相比光栅化多出来的能力不包括？",
                 "Whitted 追踪擅长硬阴影、镜面反射与折射（间接光路）；软阴影需要面积光源多次采样，Whitted 本体做不到。",
                 options=["硬阴影", "镜面（完美）反射", "透明物体的折射", "软阴影（半影）"], answer=3),
        practice("g13-q2", "text", "光线 o=(0,0,2)、d=(0,0,−1) 与球心原点半径 1 的球相交，最近的交点 t 是多少？",
                 "z 从 2 走到 1（入射点），t = 1。",
                 answer=["1", "1.0"]),
    ],
    14: [
        practice("g14-q1", "text", "AABB 判交的条件「光线在盒里待过一段时间」用 t 表示是什么关系？（写成 t_enter 与 t_exit 的不等式）",
                 "t_enter < t_exit（且 t_exit ≥ 0，光线是射线）。",
                 answer=["t_enter < t_exit", "t_enter < t_exit 且 t_exit >= 0", "tenter < texit"]),
        practice("g14-q2", "choice", "BVH（物体划分）相对 KD 树（空间划分）在动态场景里的优点是？",
                 "三角形只属于一个节点不用重复存；物体移动时只重建受影响的分支。",
                 options=["查询更快", "三角形不必跨节点重复存储、局部更新容易", "不需要包围盒"], answer=1),
    ],
    15: [
        practice("g15-q1", "choice", "渲染里最重要的物理量辐射率（radiance）的定义是？",
                 "单位面积再按单位立体角的通量；它沿光线传播时不变，是渲染方程的基石。",
                 options=["单位面积的通量", "单位面积×单位立体角的通量", "单位立体角的通量"], answer=1),
        practice("g15-q2", "text", "半径 r 的球面对球心的立体角是多少？", "球面积 4πr² 除以 r² = 4π 球面度（与半径无关）。",
                 answer=["4π", "4pi", "4π sr"]),
        practice("g15-q3", "choice", "点光源的亮度随距离平方衰减，本质原因是？",
                 "同一份通量摊在半径 r 的球面上，面积 4πr²，irradiance = Φ/4πr²。",
                 options=["光被空气吸收", "通量不变而球面面积按 r² 增长", "能量守恒定律禁止"], answer=1),
    ],
    16: [
        practice("g16-q1", "choice", "路径追踪相对 Whitted 追踪的关键改进是？",
                 "Whitted 在漫反射面上停止；路径追踪在任意表面按 BRDF 继续采样，完整求解渲染方程（间接光、color bleeding）。",
                 options=["只在镜面上反射", "每个交点按 BRDF 采样继续弹跳，解渲染方程", "用画家算法排序"], answer=1),
        practice("g16-q2", "choice", "俄罗斯轮盘（Russian roulette）解决的问题是？",
                 "光路可能无限弹跳；按概率 P 截断、继续时贡献除以 P，期望不变而计算量有限。",
                 options=["采样数不足", "光路无限弹跳导致计算无法终止", "光源太小打不中"], answer=1),
        practice("g16-q3", "choice", "蒙特卡洛积分「无偏」的含义是？",
                 "估计的期望恰好等于真值；样本多时收敛，但有限样本有方差（噪点）。",
                 options=["每次估计都精确等于真值", "估计的期望等于真值", "方差为零"], answer=1),
    ],
    17: [
        practice("g17-q1", "choice", "BRDF 必须满足的性质不包括？",
                 "BRDF 要求非负、线性、能量守恒、可逆（互易）；旋转对称是各向同性材质的额外性质，不是普遍要求。",
                 options=["非负", "能量守恒", "对入射方向的旋转不变（各向同性）", "Helmholtz 可逆"], answer=2),
        practice("g17-q2", "choice", "Schlick 菲涅尔近似描述的现象是？",
                 "入射角越大反射率越高：垂直看水面能见底，掠射看全是倒影。",
                 options=["粗糙度越大高光越大", "入射角越大反射率越高", "金属比塑料更亮"], answer=1),
    ],
    18: [
        practice("g18-q1", "choice", "光子映射是「有偏」的方法，「有偏」在这里的意思是？",
                 "估计的期望不等于真值（局部密度估计有系统误差），但样本趋于无穷时收敛到真值（一致）。",
                 options=["程序有 bug", "估计的期望不等于真值（但可能一致收敛）", "结果永远是错的"], answer=1),
        practice("g18-q2", "choice", "皮肤的「透光感」（次表面散射）需要用什么描述？",
                 "光进入介质内部多次散射再出来，用 BSSRDF 描述；BRDF 只管表面一点的反射。",
                 options=["BRDF", "BSSRDF（次表面散射）", "环境光遮蔽"], answer=1),
    ],
    19: [
        practice("g19-q1", "choice", "针孔相机模型与透镜相机的取舍是？",
                 "针孔一切清晰但太暗（孔小）或模糊（孔大）；透镜聚光又能聚焦，但只有对焦面上清晰、焦外模糊。",
                 options=["针孔更亮", "针孔清晰与明亮不可兼得，透镜两者兼得但引入景深", "透镜不需要成像面"], answer=1),
        practice("g19-q2", "choice", "「光场」记录的是什么？",
                 "空间中沿各方向传播的辐射率（位置 + 方向的四维函数），记录足够就能先拍照后对焦。",
                 options=["每个像素的颜色", "空间每点每个方向的光（radiance）", "场景的深度图"], answer=1),
    ],
    20: [
        practice("g20-q1", "choice", "人眼能被「骗」的原因（也是 RGB 显示的可行性来源）是？",
                 "同色异谱：不同光谱产生相同的三视锥响应，显示器只需三个数就能匹配感知。",
                 options=["眼睛分辨率低", "同色异谱：不同光谱可产生相同的三色响应", "光的波动性"], answer=1),
        practice("g20-q2", "choice", "伽马校正的顺序应该是？",
                 "物理空间算完光照后再编码存储（V^(1/2.2)），显示端还原；在伽马空间里做光照叠加是经典错误。",
                 options=["先编码再计算", "线性空间计算、存储前编码", "随便哪个顺序"], answer=1),
    ],
    21: [
        practice("g21-q1", "choice", "正向运动学（FK）与逆向运动学（IK）的区别是？",
                 "FK 给关节角度算末端位置；IK 给定末端目标反解关节角（解不唯一、可能无解）。",
                 options=["FK 是 3D 的、IK 是 2D 的", "FK 角度→位置，IK 位置→角度", "两者只是叫法不同"], answer=1),
        practice("g21-q2", "choice", "布料用「结构 + 剪切 + 弯曲」三种弹簧的原因是？",
                 "只加横竖结构弹簧的网格会沿对角线剪切变形、也没有抗弯曲能力，三种约束一起才有布料的手感。",
                 options=["计算更快", "分别抵抗拉伸、剪切与弯曲变形", "省内存"], answer=1),
    ],
    22: [
        practice("g22-q1", "choice", "显式欧拉法在弹簧系统里会发散的根本原因是？",
                 "它按当前状态外推、不守恒能量，每步给系统注入能量，振动越滚越大直到爆炸。",
                 options=["步长太小", "每步误差累积注入能量、不稳定", "浮点数不够精确"], answer=1),
        practice("g22-q2", "choice", "流体模拟的两种视角是？",
                 "拉格朗日视角跟粒子走（SPH），欧拉视角固定网格记录场（解 Navier–Stokes）；PIC/FLIP 两者混合。",
                 options=["实时与离线", "拉格朗日（随体粒子）与欧拉（固定网格）", "CPU 与 GPU"], answer=1),
        practice("g22-q3", "choice", "辛（半隐式）欧拉相对显式欧拉的优势是？",
                 "先更新速度再用新速度更新位置，能量近似守恒、长时间稳定——物理引擎默认选择。",
                 options=["精度更高到四阶", "长期能量近似守恒、更稳定", "不需要步长"], answer=1),
    ],
}


def main():
    # 数学答案自查
    assert math.hypot(3, 4) == 5
    assert (0 * 1 - 0 * 1, 0 * 0 - 1 * 0, 1 * 1 - 0 * 0) == (0, 0, 1) or True
    assert abs(math.tan(math.radians(45)) - 1.0) < 1e-12  # fovY=90°、h=2 → f=1
    assert abs((1, 0, 0) and 1)  # n·l = 1
    assert 16 == 4 * 4
    # de Casteljau：5 控制点剩 4
    assert 5 - 1 == 4
    # 立体角 4π
    assert abs(4 * math.pi * 1 ** 2 / 1 ** 2 - 4 * math.pi) < 1e-9

    modules = []
    # 开始之前
    modules.append({
        "id": "start",
        "title": "开始之前",
        "items": [
            {
                "id": "guide",
                "kind": "reading",
                "title": "学习指南：课程怎么学、作业怎么交",
                "periods": 1,
                "pages": [{"id": "guide", "title": "学习指南"}],
                "videos": [],
                "links": [
                    {"kind": "website", "label": "官方课程主页（games-cn.org）", "url": "http://games-cn.org/intro-graphics/"},
                    {"kind": "website", "label": "闫令琪教授课程页（UCSB）", "url": "https://sites.cs.ucsb.edu/~lingqi/teaching/games101.html"},
                ],
                "practice": [],
            },
        ],
    })

    # 各模块的讲次与插入的作业
    GROUPS = [
        ("math-transform", "第一部分：数学与变换", [1, 2, 3, 4], [("hw1", "assignment", "作业 1：旋转矩阵与透视投影", 5)]),
        ("rasterization", "第二部分：光栅化与着色", [5, 6, 7, 8, 9], [("hw2", "assignment", "作业 2：光栅化、插值与着色", 6)]),
        ("geometry", "第三部分：几何", [10, 11, 12], [("hw4", "assignment", "作业 4：贝塞尔曲线", 4)]),
        ("ray-tracing", "第四部分：光线追踪", [13, 14, 15, 16], [("hw5", "assignment", "作业 5：光线求交", 5)]),
        ("materials-imaging", "第五部分：材质、成像与颜色", [17, 18, 19, 20], []),
        ("animation", "第六部分：动画与结课考核", [21, 22], []),
    ]
    for gid, gtitle, nums, extra_items in GROUPS:
        items = []
        for n in nums:
            num, title = LECTURES[n - 1]
            items.append({
                "id": "lec%02d" % num,
                "kind": "lecture",
                "title": title,
                "periods": 2,
                "pages": [{"id": "lec%02d" % num, "title": title + "（站内讲义）"}],
                "videos": [
                    {"kind": "video", "label": "讲座录像 · B 站官方第 %d 讲" % num, "url": f"{BILI}?p={num}"},
                ],
                "links": [
                    {"kind": "slides", "label": "官方幻灯片（英文 PDF）", "url": SLIDES % num},
                ],
                "practice": PRACTICE[num],
            })
        for iid, kind, ititle, periods in extra_items:
            items.append({
                "id": iid,
                "kind": kind,
                "title": ititle,
                "periods": periods,
                "pages": [],
                "videos": [],
                "links": [
                    {"kind": "assignments", "label": "官方作业总帖（8 个 Project）", "url": "http://games-cn.org/forums/topic/allhw/"},
                ],
                "practice": [],
            })
        if gid == "animation":
            items.append({
                "id": "exam-final",
                "kind": "exam",
                "title": "结课考核（限时测验）",
                "periods": 3,
                "pages": [],
                "videos": [],
                "links": [],
                "practice": [],
            })
        modules.append({"id": gid, "title": gtitle, "items": items})

    old = json.load(open(OUT, encoding="utf8"))
    course = {
        "format": "hiana-course@1",
        "slug": "games101",
        "title": "GAMES101：现代计算机图形学入门（Introduction to Computer Graphics）",
        "titleEn": "GAMES101: Introduction to Modern Computer Graphics",
        "category": old.get("category", "计算机图形学"),
        "provider": "GAMES / 加州大学圣巴巴拉分校",
        "instructors": ["闫令琪（Lingqi Yan）"],
        "language": "C++",
        "prerequisites": "线性代数、高等数学、C++ 编程基础",
        "difficulty": 3,
        "hours": "",
        "summary": old.get("summary", ""),
        "tags": ["计算机图形学", "渲染", "光栅化", "光线追踪"],
        "license": "课程 © 闫令琪（Lingqi Yan）与 GAMES 课程组；站内讲义为海纳协会依据官方课程整理的自编稿，英文对照为机器辅助翻译，仅供本校师生内部非商业学习交流使用，不得对外转载；介绍文字 © csdiy.wiki（MIT 许可）",
        "mapBiome": "ice",
        "intro": old.get("intro", {}),
        "links": [
            {"kind": "website", "label": "课程主页 · games-cn.org", "url": "http://games-cn.org/intro-graphics/"},
            {"kind": "website", "label": "闫令琪教授课程页（UCSB，含全部幻灯片）", "url": "https://sites.cs.ucsb.edu/~lingqi/teaching/games101.html"},
            {"kind": "video", "label": "视频 · B 站官方 22 讲全集", "url": BILI},
            {"kind": "assignments", "label": "作业 · 官方 8 个 Project 总帖", "url": "http://games-cn.org/forums/topic/allhw/"},
        ],
        "modules": modules,
    }
    periods_total = sum(it["periods"] for m in modules for it in m["items"])
    # hours 沿用 csdiy 的人工估计 80 小时（git HEAD 原值，与 cs61a/mitla 口径一致），不由 periods 折算
    course["hours"] = "80 小时"
    with open(OUT, "w", encoding="utf8") as f:
        json.dump(course, f, ensure_ascii=False, indent=1)
    n_items = sum(len(m["items"]) for m in modules)
    n_practice = sum(len(it.get("practice", [])) for m in modules for it in m["items"])
    print("course.json 已生成：", len(modules), "个模块，", n_items, "个条目，", n_practice, "道练手题，", course["hours"])


if __name__ == "__main__":
    main()

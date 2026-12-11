> 本页是海纳协会依据斯坦福 CS231n 官方课程 Lecture 9（Object Detection, Image Segmentation, Visualizing and Understanding）的幻灯片与相关论文整理编写的站内讲义；官方没有为这一讲发布课程笔记（cs231n.github.io 的 notes 不含检测与分割），本页为自编整理稿，不是官方笔记；英文对照为机器辅助翻译，如有出入以中文为准。课程 © 斯坦福 CS231n 课程组；官方幻灯片与论文见本条目链接。本页仅供本校师生内部非商业学习交流使用，不得对外转载。

## 任务定义：从分类到检测与分割

图像分类（classification）回答「这张图**主要是什么**」；更深一层的三个任务：

- **目标检测**（object detection）：找出图中**所有**目标的位置（矩形边界框 bounding box）和类别。
- **语义分割**（semantic segmentation）：对**每个像素**分类，但不区分同类的不同个体（两只狗都标「狗」）。
- **实例分割**（instance segmentation）：逐像素分类**并且**区分同类个体（两只狗分开标）。
- （全景分割 panoptic = 语义分割 + 实例分割合体。）

## 语义分割：滑动窗口与全卷积

朴素做法：对每个像素取周围窗口做分类——滑动窗口（sliding window）计算量爆炸。

**全卷积网络**（FCN, Fully Convolutional Networks, Long et al. 2015）：整个网络全由卷积层组成，输出一张与输入同尺寸（低分辨率）的**类别热力图**：

1. 主干网络（如 VGG）逐级下采样，得到 1/32 分辨率的深层特征。
2. **上采样**（upsampling，转置卷积 transposed convolution / 反池化）把热力图放大回原图尺寸。
3. **跳跃连接**（skip connections）把浅层的高分辨率特征与深层语义特征融合，兼顾定位精度与语义。

## 目标检测：两阶段与单阶段

**两阶段检测器**（two-stage）：先生成候选区域，再分类+精修。

- **R-CNN**（Girshick et al. 2014）：用选择性搜索生成约 2000 个候选框，每个框抠图缩放、独立过一遍 CNN 分类，再用 SVM/回归微调。准但**慢**（每图几秒）。
- **Fast R-CNN**：对整图**只跑一次** CNN，候选框直接映射到特征图上抠特征（RoI Pooling），共享计算。
- **Faster R-CNN**（Ren et al. 2015）：候选框也交给网络——**区域提议网络 RPN**（Region Proposal Network）用锚框 anchor 在特征图上滑动生成提议，与检测头共享主干。两阶段方法的精度标杆，速度可到准实时。

**单阶段检测器**（one-stage）：跳过提议阶段，直接在网格每个位置回归框与类别。

- **YOLO**（You Only Look Once, Redmon et al.）：把图切成 $S \times S$ 网格，每格预测若干框与置信度，一次前向出全部结果——实时检测的代表。
- **单阶段快、两阶段准**的经典权衡：单阶段样本极不均衡（大量易负样本），精度损失可用难例挖掘（OHEM）、Focal Loss 等缓解。

**DETR**（DEtection TRansformer, Carion et al. 2020）：把检测变成集合预测问题——CNN 主干 + Transformer 编码器-解码器，用**固定数量**的目标查询（object queries）+ 二分图匹配的匈牙利损失直接输出框集合，免掉手工设计的锚框与 NMS，开创「检测即序列生成」的路线。

## 非极大值抑制

同一目标往往被多个框命中。**非极大值抑制**（NMS, Non-Maximum Suppression）：按置信度排序，取最高分框，**抑制**掉与它重叠（IoU 超阈值）的其余框，重复直到处理完。交并比 **IoU**（Intersection over Union）度量两框重叠：$\text{IoU} = \dfrac{\text{交集面积}}{\text{并集面积}}$。

## 实例分割：Mask R-CNN

**Mask R-CNN**（He et al. 2017）：Faster R-CNN 加一个并行分支，对每个 RoI 预测逐像素掩码；关键改进 **RoI Align** 用双线性插值对齐特征（RoI Pooling 的量化会破坏掩码精度）。

## 评价：mAP

**平均精度均值**（mean Average Precision, mAP）：对每个类别按置信度排序算 PR 曲线下的面积，再对类别取平均。IoU 阈值（0.5、0.75、0.5:0.95 平均）与尺度（小/中/大目标）细分出多个口径，COCO 榜单按此报告。

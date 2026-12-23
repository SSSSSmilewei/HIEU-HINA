> This page is an in-site handout compiled by the Haina Association based on the slides and related papers of Stanford CS231n official course Lecture 9 (Object Detection, Image Segmentation, Visualizing and Understanding); the official course has not released course notes for this lecture (the notes on cs231n.github.io do not include detection and segmentation), and this page is a self-compiled handout, not official notes; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version shall prevail. Course © Stanford CS231n course team; official slides and papers are available at the links in this entry. This page is for internal non-commercial learning and exchange among faculty and students of this school only, and may not be reproduced externally.

## Task Definition: From Classification to Detection and Segmentation

Image classification answers “**what is mainly in this image**”; three deeper tasks:

- **Object detection** (object detection): find the locations (rectangular bounding boxes) and categories of **all** objects in the image.
- **Semantic segmentation** (semantic segmentation): classify **each pixel**, but do not distinguish different individuals of the same class (both dogs are labeled “dog”).
- **Instance segmentation** (instance segmentation): classify pixel by pixel **and** distinguish individuals of the same class (the two dogs are labeled separately).
- (Panoptic segmentation = semantic segmentation + instance segmentation combined.)

## Semantic Segmentation: Sliding Window and Fully Convolutional

Naive approach: take a surrounding window for each pixel and classify it—sliding window is computationally explosive.

**Fully Convolutional Networks** (FCN, Fully Convolutional Networks, Long et al. 2015): the entire network consists solely of convolutional layers and outputs a **class heatmap** of the same size as the input (low resolution):

1. The backbone network (e.g., VGG) downsamples progressively to obtain deep features at 1/32 resolution.
2. **Upsampling** (upsampling, transposed convolution / unpooling) enlarges the heatmap back to the original image size.
3. **Skip connections** (skip connections) fuse high-resolution features from shallow layers with deep semantic features, balancing localization accuracy and semantics.

## Object Detection: Two-Stage and One-Stage

**Two-stage detectors** (two-stage): first generate region proposals, then classify + refine.

- **R-CNN** (Girshick et al. 2014): uses selective search to generate about 2000 candidate boxes; each box is cropped and resized, passed independently through a CNN for classification, then fine-tuned with SVM/regression. Accurate but **slow** (a few seconds per image).
- **Fast R-CNN**: runs the CNN **only once** on the whole image; candidate boxes are mapped directly onto the feature map to extract features (RoI Pooling), sharing computation.
- **Faster R-CNN** (Ren et al. 2015): candidate boxes are also handed to the network—the **Region Proposal Network RPN** slides over the feature map using anchor boxes (anchors) to generate proposals, sharing the backbone with the detection head. The accuracy benchmark for two-stage methods, with speed approaching near real-time.

**One-stage detectors** (one-stage): skip the proposal stage and directly regress boxes and classes at each grid position.

- **YOLO** (You Only Look Once, Redmon et al.): divides the image into a $S \times S$ grid, each cell predicts several boxes and confidences, and all results come out in one forward pass—the representative of real-time detection.
- The classic trade-off that **one-stage is fast and two-stage is accurate**: one-stage has extremely imbalanced samples (a large number of easy negative samples); the accuracy loss can be mitigated with hard example mining (OHEM), Focal Loss, etc.

**DETR** (DEtection TRansformer, Carion et al. 2020): turns detection into a set prediction problem—a CNN backbone + Transformer encoder-decoder, using a **fixed number** of object queries + Hungarian loss with bipartite matching to directly output a set of boxes, eliminating hand-designed anchors and NMS, pioneering the “detection as sequence generation” route.

## Non-Maximum Suppression

The same object is often hit by multiple boxes. **Non-Maximum Suppression** (NMS): sort by confidence, take the highest-scoring box, **suppress** the remaining boxes that overlap with it (IoU above threshold), and repeat until all are processed. Intersection over Union **IoU** measures the overlap of two boxes: $\text{IoU} = \dfrac{\text{Area of Overlap}}{\text{Area of Union}}$.

## Instance Segmentation: Mask R-CNN

**Mask R-CNN** (He et al. 2017): Faster R-CNN plus a parallel branch that predicts a per-pixel mask for each RoI; the key improvement **RoI Align** uses bilinear interpolation to align features (the quantization in RoI Pooling would destroy mask accuracy).

## Evaluation: mAP

**mean Average Precision** (mAP): for each class, sort by confidence, compute the area under the PR curve, then average over classes. IoU thresholds (0.5, 0.75, 0.5:0.95 average) and scales (small/medium/large objects) define several variants, and the COCO leaderboard reports according to these.
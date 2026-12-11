#!/bin/bash
# volume 判题脚本：编译学员的 volume.c，用三个缩放系数跑同一份 input.wav，
# 输出文件与参考解实跑得到的期望文件逐字节比对（cmp）。
set -e
gcc -O2 -std=c17 -I/w -o vol volume.c
./vol input.wav output.wav 0.5
cmp -s output.wav expected_half.wav
./vol input.wav output.wav 0.1
cmp -s output.wav expected_tenth.wav
./vol input.wav output.wav 2.0
cmp -s output.wav expected_double.wav
echo PASS

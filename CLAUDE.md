# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目简介

手写数字识别（Python 课程设计），使用 PyTorch 训练 CNN 模型，配合 Tkinter 图形界面，让用户在画板上手写数字并实时识别。

## 技术栈

- **深度学习**：PyTorch（模型训练与推理）
- **GUI**：Tkinter（Python 内置，无需额外安装）
- **数据集**：MNIST（torchvision 自动下载）

## 功能要求

1. 用 MNIST 数据集训练一个 CNN 模型
2. 训练过程可视化：实时绘制损失曲线和准确率曲线（matplotlib）
3. GUI 界面：用户用鼠标在画板上手写数字，点击"识别"按钮显示预测结果和置信度
4. 所有代码必须有详细中文注释
5. 项目根目录提供 `requirements.txt`

## 协作约束

- 用户是 Python 初学者，避免过于复杂的写法（装饰器、元类、复杂推导式等尽量少用）
- 每写完一个文件，用通俗语言讲解其原理和作用
- **不要一次性写完所有代码**，严格按用户指令分步骤进行
- 解释时多用生活化比喻，少用专业术语

## 预期文件结构

```
mnist-project/
├── requirements.txt      # 依赖列表
├── train.py              # 模型训练 + 训练过程可视化
├── model.py              # CNN 网络结构定义
├── app.py                # Tkinter GUI 主程序
└── mnist_cnn.pth         # 训练完成后保存的模型权重（自动生成）
```

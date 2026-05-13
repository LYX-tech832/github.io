import os
import tkinter as tk
from tkinter import messagebox
import torch
from torchvision import transforms
from PIL import Image, ImageDraw
from model import CNN

# ── 1. 常量 ───────────────────────────────────────────────────────────
CANVAS_SIZE  = 280   # 画板像素尺寸（正方形）
BRUSH_RADIUS = 10    # 画笔半径，直径 20px，笔触较粗，模拟 MNIST 风格
MODEL_PATH   = 'mnist_cnn.pth'

# ── 2. 检查模型文件是否存在 ───────────────────────────────────────────
if not os.path.exists(MODEL_PATH):
    # 先弹出一个隐藏的临时窗口，作为 messagebox 的父窗口
    _tmp = tk.Tk()
    _tmp.withdraw()
    messagebox.showerror(
        '缺少模型文件',
        f'找不到 {MODEL_PATH}\n请先运行 train.py 训练并保存模型！'
    )
    _tmp.destroy()
    raise SystemExit(1)

# ── 3. 设备检测与模型加载 ─────────────────────────────────────────────
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

model = CNN()
# map_location=device：不管模型是在哪台机器上训练的，都加载到当前设备
model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
model.to(device)
model.eval()   # 切换到推理模式（关闭 Dropout 等训练专用行为）
print(f'模型加载成功，使用设备：{device}')

# ── 4. 图像预处理流程（必须与 train.py 保持完全一致）─────────────────
transform = transforms.Compose([
    transforms.ToTensor(),                        # PIL 图 → 张量，像素值压缩到 0~1
    transforms.Normalize((0.1307,), (0.3081,))   # 使用 MNIST 官方均值和标准差归一化
])

# ── 5. 主应用程序类 ───────────────────────────────────────────────────
class App:

    def __init__(self, root):
        self.root = root
        self.root.title('手写数字识别')
        self.root.configure(bg='#f0f0f0')
        self.root.resizable(False, False)   # 固定窗口大小

        # 用 PIL 维护一张内存图像，专门用于送入模型
        # Tkinter 画布只是给用户看的，PIL 图像才是实际处理数据
        # 'L' 模式 = 8位灰度，背景黑色（像素值 0）
        self.pil_image = Image.new('L', (CANVAS_SIZE, CANVAS_SIZE), color=0)
        self.pil_draw  = ImageDraw.Draw(self.pil_image)

        self._build_ui()
        self._bind_events()

    # ── 构建界面 ──────────────────────────────────────────────────────
    def _build_ui(self):

        # 整体分左右两个框架
        left  = tk.Frame(self.root, bg='#f0f0f0', padx=16, pady=16)
        right = tk.Frame(self.root, bg='#f0f0f0', padx=16, pady=16)
        left.grid(row=0, column=0, sticky='ns')
        right.grid(row=0, column=1, sticky='ns')

        # ── 左侧：画板 + 按钮 ─────────────────────────────────────────
        tk.Label(
            left, text='用鼠标在画板上书写数字', bg='#f0f0f0',
            font=('Microsoft YaHei', 11)
        ).pack()

        # 黑色画板，cursor='crosshair' 显示十字形光标，更直观
        self.canvas = tk.Canvas(
            left,
            width=CANVAS_SIZE, height=CANVAS_SIZE,
            bg='black', cursor='crosshair',
            highlightthickness=2, highlightbackground='#aaa'
        )
        self.canvas.pack(pady=(8, 14))

        # 三个按钮横排
        btn_row = tk.Frame(left, bg='#f0f0f0')
        btn_row.pack()
        _btn = dict(font=('Microsoft YaHei', 11), width=6,
                    pady=5, relief='flat', cursor='hand2')
        tk.Button(btn_row, text='识别', bg='#4a9eda', fg='white',
                  command=self.predict, **_btn).grid(row=0, column=0, padx=6)
        tk.Button(btn_row, text='清空', bg='#e8774a', fg='white',
                  command=self.clear,   **_btn).grid(row=0, column=1, padx=6)
        tk.Button(btn_row, text='退出', bg='#888',    fg='white',
                  command=self.root.quit, **_btn).grid(row=0, column=2, padx=6)

        # ── 右侧：识别结果 ────────────────────────────────────────────
        tk.Label(
            right, text='识别结果', bg='#f0f0f0',
            font=('Microsoft YaHei', 12, 'bold')
        ).pack(anchor='w')

        # 大字显示预测数字
        self.lbl_digit = tk.Label(
            right, text='?',
            font=('Arial', 90, 'bold'),
            bg='white', fg='#444',
            width=3, relief='groove', pady=10
        )
        self.lbl_digit.pack(fill='x', pady=(8, 4))

        # 置信度一行
        self.lbl_conf = tk.Label(
            right, text='置信度：—',
            bg='#f0f0f0', fg='#555',
            font=('Microsoft YaHei', 11)
        )
        self.lbl_conf.pack(anchor='w', pady=(0, 14))

        # 各数字概率列表（0~9 各一行）
        tk.Label(
            right, text='各数字概率：', bg='#f0f0f0',
            font=('Microsoft YaHei', 10, 'bold')
        ).pack(anchor='w')

        self.prob_labels = []           # 存放 10 个 Label，方便后续更新
        for i in range(10):
            lbl = tk.Label(
                right,
                text=f'{i}：—',
                bg='#f0f0f0', fg='#555',
                font=('Courier New', 10), # 等宽字体，条形图对齐整齐
                anchor='w'
            )
            lbl.pack(fill='x')
            self.prob_labels.append(lbl)

    # ── 事件绑定 ──────────────────────────────────────────────────────
    def _bind_events(self):
        # <B1-Motion>：按住左键拖动时持续触发（画线效果）
        self.canvas.bind('<B1-Motion>', self._draw)
        # <Button-1>：仅单击时也触发一次（画点，不拖动也有笔迹）
        self.canvas.bind('<Button-1>', self._draw)

    def _draw(self, event):
        """在 Tkinter 画布和 PIL 图像上同步绘制白色圆点"""
        x, y = event.x, event.y
        r = BRUSH_RADIUS
        # Tkinter 画布：用户看到的笔迹
        self.canvas.create_oval(x-r, y-r, x+r, y+r, fill='white', outline='white')
        # PIL 图像：用于预处理送入模型的数据
        self.pil_draw.ellipse([x-r, y-r, x+r, y+r], fill=255)

    # ── 识别 ──────────────────────────────────────────────────────────
    def predict(self):
        """将画板内容预处理后送入模型，把结果展示在右侧"""

        # 步骤 1：把 280×280 的 PIL 图像缩放到 28×28
        # LANCZOS 是一种高质量的缩放算法，边缘更平滑
        img_28 = self.pil_image.resize((28, 28), Image.LANCZOS)

        # 步骤 2：图像预处理（与训练时完全一致，否则模型会"不认识"）
        tensor = transform(img_28)      # 形状：[1, 28, 28]
        tensor = tensor.unsqueeze(0)    # 补充批次维度 → [1, 1, 28, 28]
        tensor = tensor.to(device)

        # 步骤 3：送入模型推理
        with torch.no_grad():           # 推理不需要梯度，省内存、速度快
            output = model(tensor)      # 原始得分，形状 [1, 10]
            # softmax：把 10 个原始得分转成概率（10 个加起来 = 100%）
            probs = torch.softmax(output, dim=1)[0]  # 形状 [10]

        predicted  = probs.argmax().item()    # 概率最大的那个数字
        confidence = probs[predicted].item()  # 该数字对应的概率值

        # 步骤 4：更新界面
        self.lbl_digit.config(text=str(predicted), fg='#1a7abf')
        self.lbl_conf.config(
            text=f'置信度：{confidence * 100:.1f}%',
            fg='#1a7abf' if confidence > 0.8 else '#e8774a'  # 高置信度蓝色，低置信度橙色
        )

        # 更新 0~9 各行概率，用 █ 和 ░ 拼出简单条形图（最多 10 格）
        for i, lbl in enumerate(self.prob_labels):
            p      = probs[i].item()
            filled = round(p * 10)             # 填充格数（0~10）
            bar    = '█' * filled + '░' * (10 - filled)
            color  = '#1a7abf' if i == predicted else '#777'
            lbl.config(text=f'{i}：{bar} {p * 100:5.1f}%', fg=color)

    # ── 清空 ──────────────────────────────────────────────────────────
    def clear(self):
        """清空画板和 PIL 图像，重置右侧显示区域"""
        self.canvas.delete('all')   # 删除 Tkinter 画布上的所有图形元素
        # 用黑色矩形把 PIL 图像重新涂黑（恢复初始状态）
        self.pil_draw.rectangle([0, 0, CANVAS_SIZE, CANVAS_SIZE], fill=0)

        # 重置右侧显示
        self.lbl_digit.config(text='?', fg='#444')
        self.lbl_conf.config(text='置信度：—', fg='#555')
        for i, lbl in enumerate(self.prob_labels):
            lbl.config(text=f'{i}：—', fg='#555')

# ── 6. 程序入口 ───────────────────────────────────────────────────────
if __name__ == '__main__':
    root = tk.Tk()
    app  = App(root)
    root.mainloop()   # 启动事件循环：程序在此"等待"用户操作，直到关闭窗口

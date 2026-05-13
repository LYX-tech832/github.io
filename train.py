import torch                              # PyTorch 核心库
import torch.nn as nn                    # 神经网络模块
from torch.utils.data import DataLoader  # 批量数据加载器
from torchvision import datasets, transforms  # 视觉数据集和图像变换
import matplotlib                        # 画图库
matplotlib.use('Agg')                    # 不弹出窗口，直接保存为文件
import matplotlib.pyplot as plt          # 画图接口
from model import CNN                    # 导入我们在 model.py 里定义的网络

# ── 1. 设置随机种子，保证每次运行结果一致 ──────────────────────────────
torch.manual_seed(42)  # 42 是惯用的"幸运数字"，填任意整数都行

# ── 2. 自动检测设备：有 NVIDIA GPU 就用 GPU，否则用 CPU ───────────────
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f'使用设备：{device}')

# ── 3. 定义图像预处理流程 ──────────────────────────────────────────────
# transforms.Compose 把多个处理步骤串联起来，像流水线一样依次执行
transform = transforms.Compose([
    transforms.ToTensor(),  # 把图片从 PIL 格式转换成 PyTorch 张量，
                            # 同时把像素值从 0~255 压缩到 0.0~1.0
    transforms.Normalize(
        mean=(0.1307,),     # MNIST 全数据集的像素均值（官方数值）
        std=(0.3081,)       # MNIST 全数据集的像素标准差（官方数值）
    )                       # 标准化：让数据分布更均匀，训练更稳定
])

# ── 4. 下载并加载 MNIST 数据集 ────────────────────────────────────────
print('正在加载数据集（首次运行会自动下载，请稍候）...')

# 训练集：60000 张图，用于训练模型
train_dataset = datasets.MNIST(
    root='./data',   # 数据保存目录，不存在会自动创建
    train=True,      # True 表示加载训练集
    download=True,   # 如果本地没有，自动从网上下载
    transform=transform
)

# 测试集：10000 张图，用于评估模型好坏（训练时不能用它！）
test_dataset = datasets.MNIST(
    root='./data',
    train=False,     # False 表示加载测试集
    download=True,
    transform=transform
)

print(f'训练集大小：{len(train_dataset)} 张图')
print(f'测试集大小：{len(test_dataset)} 张图')

# ── 5. 创建 DataLoader（批量数据加载器）──────────────────────────────
# DataLoader 每次从数据集里取出 batch_size 张图，打包成一批送给模型
BATCH_SIZE = 64  # 每批次取 64 张图同时训练

train_loader = DataLoader(
    train_dataset,
    batch_size=BATCH_SIZE,
    shuffle=True   # 每个 epoch 开始前把训练集随机打乱，防止模型"背顺序"
)

test_loader = DataLoader(
    test_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False  # 测试集不需要打乱
)

# ── 6. 初始化模型、损失函数、优化器 ──────────────────────────────────
model = CNN().to(device)  # 实例化网络，并把它放到对应设备上（GPU 或 CPU）

# 交叉熵损失函数：专门用于分类任务
# 作用：衡量模型预测的 10 个得分与真实答案之间的差距
criterion = nn.CrossEntropyLoss()

# Adam 优化器：负责根据损失来更新模型的参数
# lr（learning rate）学习率：每次更新参数时迈出的步长，0.001 是常用默认值
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

# ── 7. 定义测试函数（评估模型在测试集上的准确率）────────────────────
def evaluate(model, loader, device):
    model.eval()   # 切换到评估模式（关闭训练时特有的随机行为）
    correct = 0    # 预测正确的图片数量
    total = 0      # 总图片数量

    with torch.no_grad():  # 评估时不需要计算梯度，节省内存
        for images, labels in loader:
            images = images.to(device)  # 把图片移到对应设备
            labels = labels.to(device)  # 把标签移到对应设备

            outputs = model(images)     # 前向传播，得到 10 个得分
            # torch.max 返回每行的最大值和对应的索引
            # 索引就是预测的数字（0~9）
            _, predicted = torch.max(outputs, dim=1)

            total += labels.size(0)                        # 累加总数
            correct += (predicted == labels).sum().item()  # 累加正确数

    model.train()  # 评估完毕，切换回训练模式
    return correct / total  # 返回准确率（0.0~1.0 之间）

# ── 8. 开始训练 ───────────────────────────────────────────────────────
EPOCHS = 5  # 把整个训练集从头到尾训练 5 遍

# 用列表记录每个 epoch 的损失和准确率，方便最后画图
loss_history = []
acc_history = []

print('\n开始训练...')
print('=' * 55)

for epoch in range(1, EPOCHS + 1):  # epoch 从 1 数到 5

    model.train()    # 切换到训练模式
    total_loss = 0   # 记录这个 epoch 所有 batch 的损失总和
    batch_count = 0  # 记录这个 epoch 共处理了多少个 batch

    for batch_idx, (images, labels) in enumerate(train_loader):
        # batch_idx：当前是第几个 batch（从 0 开始）
        # images：这一批图片，形状 [64, 1, 28, 28]
        # labels：这一批图片的真实标签，形状 [64]

        images = images.to(device)  # 把数据移到对应设备
        labels = labels.to(device)

        # ── 训练的 5 个标准步骤 ──────────────────────────────────────

        # 步骤 1：前向传播——把图片送进网络，得到预测得分
        outputs = model(images)

        # 步骤 2：计算损失——对比预测得分和真实标签，算出差距有多大
        loss = criterion(outputs, labels)

        # 步骤 3：清零梯度——每次计算新梯度前，必须先清掉上一次的残留
        optimizer.zero_grad()

        # 步骤 4：反向传播——从损失出发，向后计算每个参数对损失的"贡献度"
        loss.backward()

        # 步骤 5：更新参数——根据每个参数的"贡献度"，朝减小损失的方向调整
        optimizer.step()

        total_loss += loss.item()  # 累加损失值（.item() 把张量转为普通数字）
        batch_count += 1

        # 每处理 100 个 batch，打印一次进度（避免刷屏）
        if (batch_idx + 1) % 100 == 0:
            print(f'  Epoch {epoch}/{EPOCHS} | '
                  f'Batch {batch_idx + 1}/{len(train_loader)} | '
                  f'Loss: {loss.item():.4f}')

    # 这个 epoch 的平均损失
    avg_loss = total_loss / batch_count

    # 在测试集上评估当前模型的准确率
    accuracy = evaluate(model, test_loader, device)

    # 记录到历史列表，用于后面画图
    loss_history.append(avg_loss)
    acc_history.append(accuracy)

    print(f'\nEpoch {epoch}/{EPOCHS} 完成 | '
          f'平均损失: {avg_loss:.4f} | '
          f'测试准确率: {accuracy * 100:.2f}%\n')
    print('-' * 55)

print('训练完成！')

# ── 9. 保存模型权重 ───────────────────────────────────────────────────
# 只保存参数权重（state_dict），不保存整个模型对象，文件更小、更通用
torch.save(model.state_dict(), 'mnist_cnn.pth')
print('模型权重已保存为 mnist_cnn.pth')

# ── 10. 画训练曲线并保存 ─────────────────────────────────────────────
epochs_range = range(1, EPOCHS + 1)  # x 轴：1, 2, 3, 4, 5

# 创建画布，包含两个子图，左右排列
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

# 左图：损失曲线
ax1.plot(epochs_range, loss_history, marker='o', color='tomato', linewidth=2)
ax1.set_title('Training Loss')
ax1.set_xlabel('Epoch')
ax1.set_ylabel('Loss')
ax1.set_xticks(epochs_range)   # x 轴刻度只显示整数 epoch
ax1.grid(True)                 # 显示网格线，方便读数

# 右图：准确率曲线
ax2.plot(epochs_range, [a * 100 for a in acc_history],
         marker='o', color='steelblue', linewidth=2)
ax2.set_title('Test Accuracy')
ax2.set_xlabel('Epoch')
ax2.set_ylabel('Accuracy (%)')
ax2.set_xticks(epochs_range)
ax2.set_ylim(0, 100)  # y 轴范围固定为 0~100%
ax2.grid(True)

plt.tight_layout()                        # 自动调整子图间距，防止重叠
plt.savefig('training_curve.png', dpi=150)  # 保存为图片，150 dpi 清晰度足够
print('训练曲线已保存为 training_curve.png')

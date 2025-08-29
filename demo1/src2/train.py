from src2.data_preprocessing import load_and_preprocess_data
from src2.model import create_model
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import matplotlib.pyplot as plt
from matplotlib import rcParams
# 设置中文字体和解决负号显示问题
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用黑体显示中文
plt.rcParams['axes.unicode_minus'] = False    # 正常显示负号
import os
import numpy as np

class FocalLoss(nn.Module):
    """
    Focal Loss实现，用于处理类别不平衡问题
    """
    def __init__(self, alpha=0.25, gamma=2.0, reduction='mean'):
        super(FocalLoss, self).__init__()
        self.alpha = alpha
        self.gamma = gamma
        self.reduction = reduction

    def forward(self, inputs, targets):
        # 计算BCE loss
        bce_loss = nn.functional.binary_cross_entropy(inputs, targets, reduction='none')

        # 计算p_t
        p_t = inputs * targets + (1 - inputs) * (1 - targets)

        # 计算alpha_t
        alpha_t = self.alpha * targets + (1 - self.alpha) * (1 - targets)

        # 计算focal loss
        focal_loss = alpha_t * (1 - p_t) ** self.gamma * bce_loss

        if self.reduction == 'mean':
            return focal_loss.mean()
        elif self.reduction == 'sum':
            return focal_loss.sum()
        else:
            return focal_loss

def train_model(data_file='your_dataset.csv', epochs=100, batch_size=32, learning_rate=0.001,
                use_focal_loss=True, weight_decay=1e-4):
    """
    改进的训练软件缺陷预测模型函数

    Args:
        data_file: 数据文件名
        epochs: 训练轮次（增加到100）
        batch_size: 批次大小
        learning_rate: 初始学习率
        use_focal_loss: 是否使用Focal Loss处理类别不平衡
        weight_decay: L2正则化系数

    Returns:
        model: 训练好的模型
        history: 训练历史
    """
    # 设置设备
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"使用设备: {device}")

    # 加载和预处理数据
    X_train, X_test, y_train, y_test = load_and_preprocess_data(data_file)

    print(f"训练集形状: {X_train.shape}")
    print(f"测试集形状: {X_test.shape}")
    print(f"训练集正样本比例: {y_train.mean():.3f}")
    print(f"测试集正样本比例: {y_test.mean():.3f}")

    # 转换为PyTorch张量
    X_train_tensor = torch.FloatTensor(X_train).to(device)
    y_train_tensor = torch.FloatTensor(y_train.values).unsqueeze(1).to(device)
    X_test_tensor = torch.FloatTensor(X_test).to(device)
    y_test_tensor = torch.FloatTensor(y_test.values).unsqueeze(1).to(device)

    # 创建数据加载器
    train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
    test_dataset = TensorDataset(X_test_tensor, y_test_tensor)
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)

    # 创建模型
    model = create_model(X_train.shape[1]).to(device)

    # 打印模型结构
    print("模型结构:")
    print(model)
    print(f"模型参数数量: {sum(p.numel() for p in model.parameters() if p.requires_grad)}")

    # 定义损失函数
    if use_focal_loss:
        criterion = FocalLoss(alpha=0.25, gamma=2.0)
        print("使用Focal Loss处理类别不平衡")
    else:
        # 计算类别权重处理不平衡
        pos_weight = torch.tensor([(1 - y_train.mean()) / y_train.mean()]).to(device)
        criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
        print(f"使用加权BCE Loss，正样本权重: {pos_weight.item():.3f}")

    # 定义优化器（添加权重衰减）
    optimizer = optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=weight_decay)

    # 学习率调度器
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='max', factor=0.5, patience=15, min_lr=1e-6
    )

    # 训练历史记录
    history = {
        'train_loss': [],
        'train_acc': [],
        'val_loss': [],
        'val_acc': [],
        'learning_rates': []
    }

    best_val_acc = 0.0
    patience_counter = 0
    patience = 30  # 增加耐心值

    print("开始训练模型...")
    for epoch in range(epochs):
        # 训练阶段
        model.train()
        train_loss = 0.0
        train_correct = 0
        train_total = 0

        for batch_X, batch_y in train_loader:
            optimizer.zero_grad()
            outputs = model(batch_X)

            # 根据损失函数类型调整输出
            if use_focal_loss:
                loss = criterion(outputs, batch_y)
            else:
                # 对于BCEWithLogitsLoss，需要使用logits
                logits = torch.log(outputs / (1 - outputs + 1e-8))  # 转换为logits
                loss = criterion(logits, batch_y)

            loss.backward()

            # 梯度裁剪防止梯度爆炸
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)

            optimizer.step()

            train_loss += loss.item()
            predicted = (outputs > 0.5).float()
            train_total += batch_y.size(0)
            train_correct += (predicted == batch_y).sum().item()

        # 验证阶段
        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_total = 0

        with torch.no_grad():
            for batch_X, batch_y in test_loader:
                outputs = model(batch_X)

                if use_focal_loss:
                    loss = criterion(outputs, batch_y)
                else:
                    logits = torch.log(outputs / (1 - outputs + 1e-8))
                    loss = criterion(logits, batch_y)

                val_loss += loss.item()
                predicted = (outputs > 0.5).float()
                val_total += batch_y.size(0)
                val_correct += (predicted == batch_y).sum().item()

        # 计算平均损失和准确率
        train_loss /= len(train_loader)
        train_acc = train_correct / train_total
        val_loss /= len(test_loader)
        val_acc = val_correct / val_total

        # 记录历史
        history['train_loss'].append(train_loss)
        history['train_acc'].append(train_acc)
        history['val_loss'].append(val_loss)
        history['val_acc'].append(val_acc)
        history['learning_rates'].append(optimizer.param_groups[0]['lr'])

        # 学习率调度
        scheduler.step(val_acc)

        print(f'Epoch [{epoch+1}/{epochs}] - '
              f'Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}, '
              f'Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.4f}, '
              f'LR: {optimizer.param_groups[0]["lr"]:.2e}')

        # 改进的早停机制
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            patience_counter = 0
            # 保存最佳模型
            torch.save(model.state_dict(), 'best_model.pth')
            print(f"新的最佳验证准确率: {best_val_acc:.4f}")
        else:
            patience_counter += 1
            if patience_counter >= patience:
                print(f"早停：验证准确率在{patience}个epoch内没有改善")
                print(f"最佳验证准确率: {best_val_acc:.4f}")
                break

    # 保存最终模型
    torch.save(model.state_dict(), 'defect_prediction_model.pth')
    print("训练完成，模型已保存。")

    # 绘制训练历史
    plot_training_history(history)

    return model, history

def plot_training_history(history):
    """
    绘制改进的训练历史图表

    Args:
        history: 训练历史字典
    """
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))

    # 绘制准确率
    axes[0, 0].plot(history['train_acc'], label='训练准确率', linewidth=2)
    axes[0, 0].plot(history['val_acc'], label='验证准确率', linewidth=2)
    axes[0, 0].set_title('模型准确率', fontsize=14)
    axes[0, 0].set_xlabel('轮次')
    axes[0, 0].set_ylabel('准确率')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)

    # 绘制损失
    axes[0, 1].plot(history['train_loss'], label='训练损失', linewidth=2)
    axes[0, 1].plot(history['val_loss'], label='验证损失', linewidth=2)
    axes[0, 1].set_title('模型损失', fontsize=14)
    axes[0, 1].set_xlabel('轮次')
    axes[0, 1].set_ylabel('损失')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)

    # 绘制学习率变化
    if 'learning_rates' in history:
        axes[1, 0].plot(history['learning_rates'], label='学习率', linewidth=2, color='orange')
        axes[1, 0].set_title('学习率变化', fontsize=14)
        axes[1, 0].set_xlabel('轮次')
        axes[1, 0].set_ylabel('学习率')
        axes[1, 0].set_yscale('log')
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)

    # 绘制准确率差异（过拟合检测）
    if len(history['train_acc']) > 0 and len(history['val_acc']) > 0:
        acc_diff = [t - v for t, v in zip(history['train_acc'], history['val_acc'])]
        axes[1, 1].plot(acc_diff, label='训练-验证准确率差', linewidth=2, color='red')
        axes[1, 1].axhline(y=0, color='black', linestyle='--', alpha=0.5)
        axes[1, 1].set_title('过拟合检测', fontsize=14)
        axes[1, 1].set_xlabel('轮次')
        axes[1, 1].set_ylabel('准确率差异')
        axes[1, 1].legend()
        axes[1, 1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('training_history.png', dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    # 检查数据文件是否存在
    if not os.path.exists('your_dataset.csv'):
        print("数据文件 'your_dataset.csv' 不存在，请先创建数据集。")
        print("请先运行 generate_dataset.py 或 run_all.py")
    else:
        model, history = train_model()

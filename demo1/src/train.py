from src.data_preprocessing import load_and_preprocess_data
from src.model import create_model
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

def train_model(data_file='your_dataset.csv', epochs=50, batch_size=32, learning_rate=0.001):
    """
    训练软件缺陷预测模型

    Args:
        data_file: 数据文件名
        epochs: 训练轮次
        batch_size: 批次大小
        learning_rate: 学习率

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

    # 定义损失函数和优化器
    criterion = nn.BCELoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    # 训练历史记录
    history = {
        'train_loss': [],
        'train_acc': [],
        'val_loss': [],
        'val_acc': []
    }

    best_val_acc = 0.0
    patience_counter = 0
    patience = 10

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
            loss = criterion(outputs, batch_y)
            loss.backward()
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
                loss = criterion(outputs, batch_y)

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

        print(f'Epoch [{epoch+1}/{epochs}] - '
              f'Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}, '
              f'Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.4f}')

        # 早停机制
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            patience_counter = 0
            # 保存最佳模型
            torch.save(model.state_dict(), 'best_model.pth')
        else:
            patience_counter += 1
            if patience_counter >= patience:
                print(f"早停：验证准确率在{patience}个epoch内没有改善")
                break

    # 保存最终模型
    torch.save(model.state_dict(), 'defect_prediction_model.pth')
    print("训练完成，模型已保存。")

    # 绘制训练历史
    plot_training_history(history)

    return model, history

def plot_training_history(history):
    """
    绘制训练历史图表

    Args:
        history: 训练历史字典
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

    # 绘制准确率
    ax1.plot(history['train_acc'], label='训练准确率')
    ax1.plot(history['val_acc'], label='验证准确率')
    ax1.set_title('模型准确率')
    ax1.set_xlabel('轮次')
    ax1.set_ylabel('准确率')
    ax1.legend()

    # 绘制损失
    ax2.plot(history['train_loss'], label='训练损失')
    ax2.plot(history['val_loss'], label='验证损失')
    ax2.set_title('模型损失')
    ax2.set_xlabel('轮次')
    ax2.set_ylabel('损失')
    ax2.legend()

    plt.tight_layout()
    plt.savefig('training_history.png')
    plt.show()

if __name__ == "__main__":
    # 检查数据文件是否存在
    if not os.path.exists('your_dataset.csv'):
        print("数据文件 'your_dataset.csv' 不存在，请先创建数据集。")
        print("请先运行 generate_dataset.py 或 run_all.py")
    else:
        model, history = train_model()

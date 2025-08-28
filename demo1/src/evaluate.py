import torch
import torch.nn as nn
from src.data_preprocessing import load_and_preprocess_data
from src.model import create_model
from sklearn.metrics import classification_report, confusion_matrix
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams
# 设置中文字体和解决负号显示问题
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用黑体显示中文
plt.rcParams['axes.unicode_minus'] = False    # 正常显示负号
import seaborn as sns

def evaluate_model(model_path='defect_prediction_model.pth', data_file='your_dataset.csv'):
    """
    评估训练好的模型性能

    Args:
        model_path: 模型文件路径
        data_file: 数据文件路径
    """
    # 设置设备
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    # 加载数据
    X_train, X_test, y_train, y_test = load_and_preprocess_data(data_file)

    # 转换为PyTorch张量
    X_test_tensor = torch.FloatTensor(X_test).to(device)
    y_test_tensor = torch.FloatTensor(y_test.values).unsqueeze(1).to(device)

    # 创建模型并加载权重
    model = create_model(X_test.shape[1]).to(device)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.eval()

    print("模型结构:")
    print(model)
    print(f"模型参数数量: {sum(p.numel() for p in model.parameters())}")

    # 评估模型
    with torch.no_grad():
        outputs = model(X_test_tensor)
        criterion = nn.BCELoss()
        test_loss = criterion(outputs, y_test_tensor).item()

        # 计算准确率
        predicted = (outputs > 0.5).float()
        test_acc = (predicted == y_test_tensor).float().mean().item()

    print(f"\n测试准确率: {test_acc:.4f}")
    print(f"测试损失: {test_loss:.4f}")

    # 进行预测
    y_pred_prob = outputs.cpu().numpy().flatten()
    y_pred = (y_pred_prob > 0.5).astype(int)

    # 详细的分类报告
    print("\n分类报告:")
    print(classification_report(y_test, y_pred, target_names=['无缺陷', '有缺陷']))

    # 混淆矩阵
    cm = confusion_matrix(y_test, y_pred)
    plot_confusion_matrix(cm)

    # 预测概率分布
    plot_prediction_distribution(y_pred_prob, y_test.values)

    return test_acc, test_loss

def plot_confusion_matrix(cm):
    """
    绘制混淆矩阵

    Args:
        cm: 混淆矩阵
    """
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['无缺陷', '有缺陷'],
                yticklabels=['无缺陷', '有缺陷'])
    plt.title('混淆矩阵')
    plt.xlabel('预测标签')
    plt.ylabel('真实标签')
    plt.savefig('confusion_matrix.png')
    plt.show()

def plot_prediction_distribution(y_pred_prob, y_true):
    """
    绘制预测概率分布

    Args:
        y_pred_prob: 预测概率
        y_true: 真实标签
    """
    plt.figure(figsize=(10, 6))

    # 有缺陷样本的预测概率分布
    defect_probs = y_pred_prob[y_true == 1]
    no_defect_probs = y_pred_prob[y_true == 0]

    plt.hist(no_defect_probs, bins=30, alpha=0.7, label='无缺陷', color='green')
    plt.hist(defect_probs, bins=30, alpha=0.7, label='有缺陷', color='red')

    plt.axvline(x=0.5, color='black', linestyle='--', label='决策阈值')
    plt.xlabel('预测概率')
    plt.ylabel('样本数量')
    plt.title('预测概率分布')
    plt.legend()
    plt.savefig('prediction_distribution.png')
    plt.show()

if __name__ == "__main__":
    try:
        evaluate_model()
    except FileNotFoundError as e:
        print(f"文件未找到: {e}")
        print("请确保模型文件(.pth)和数据文件存在。")
        print("请先运行 train.py 训练模型。")

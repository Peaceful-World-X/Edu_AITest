import torch
import torch.nn as nn
from src2.data_preprocessing import load_and_preprocess_data
from src2.model import create_model
from sklearn.metrics import classification_report, confusion_matrix, roc_curve, auc, precision_recall_curve
from sklearn.metrics import f1_score, precision_score, recall_score, average_precision_score
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams
# 设置中文字体和解决负号显示问题
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用黑体显示中文
plt.rcParams['axes.unicode_minus'] = False    # 正常显示负号
import seaborn as sns

def find_optimal_threshold(y_true, y_pred_prob):
    """
    使用多种方法找到最优分类阈值

    Args:
        y_true: 真实标签
        y_pred_prob: 预测概率

    Returns:
        optimal_thresholds: 不同方法得到的最优阈值字典
        metrics: 各阈值对应的性能指标
    """
    thresholds = np.arange(0.1, 0.9, 0.01)

    # 计算各种指标
    f1_scores = []
    precision_scores = []
    recall_scores = []
    accuracies = []

    for threshold in thresholds:
        y_pred = (y_pred_prob >= threshold).astype(int)

        f1 = f1_score(y_true, y_pred)
        precision = precision_score(y_true, y_pred, zero_division=0)
        recall = recall_score(y_true, y_pred, zero_division=0)
        accuracy = (y_pred == y_true).mean()

        f1_scores.append(f1)
        precision_scores.append(precision)
        recall_scores.append(recall)
        accuracies.append(accuracy)

    # 找到各种最优阈值
    optimal_thresholds = {
        'f1_score': thresholds[np.argmax(f1_scores)],
        'accuracy': thresholds[np.argmax(accuracies)],
        'balanced': thresholds[np.argmin(np.abs(np.array(precision_scores) - np.array(recall_scores)))]
    }

    # ROC曲线最优阈值（Youden指数）
    fpr, tpr, roc_thresholds = roc_curve(y_true, y_pred_prob)
    youden_index = tpr - fpr
    optimal_thresholds['youden'] = roc_thresholds[np.argmax(youden_index)]

    metrics = {
        'thresholds': thresholds,
        'f1_scores': f1_scores,
        'precision_scores': precision_scores,
        'recall_scores': recall_scores,
        'accuracies': accuracies
    }

    return optimal_thresholds, metrics

def evaluate_model(model_path='defect_prediction_model.pth', data_file='your_dataset.csv',
                  optimize_threshold=True):
    """
    改进的模型评估函数，包含动态阈值优化

    Args:
        model_path: 模型文件路径
        data_file: 数据文件路径
        optimize_threshold: 是否进行阈值优化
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

    # 获取预测概率
    y_pred_prob = outputs.cpu().numpy().flatten()

    # 阈值优化
    if optimize_threshold:
        print("\n=== 阈值优化 ===")
        optimal_thresholds, metrics = find_optimal_threshold(y_test.values, y_pred_prob)

        print("最优阈值:")
        for method, threshold in optimal_thresholds.items():
            print(f"  {method}: {threshold:.3f}")

        # 使用F1-score最优阈值
        best_threshold = optimal_thresholds['f1_score']
        print(f"\n使用F1-score最优阈值: {best_threshold:.3f}")

        # 绘制阈值优化图
        plot_threshold_optimization(metrics, optimal_thresholds)
    else:
        best_threshold = 0.5

    # 使用最优阈值进行预测
    y_pred = (y_pred_prob >= best_threshold).astype(int)
    test_acc = (y_pred == y_test.values).mean()

    print(f"\n=== 性能指标 ===")
    print(f"测试准确率: {test_acc:.4f}")
    print(f"测试损失: {test_loss:.4f}")
    print(f"使用阈值: {best_threshold:.3f}")

    # 详细的分类报告
    print("\n分类报告:")
    print(classification_report(y_test, y_pred, target_names=['无缺陷', '有缺陷']))

    # 绘制各种评估图表
    plot_comprehensive_evaluation(y_test.values, y_pred_prob, y_pred, best_threshold)

    return test_acc, test_loss, best_threshold

def plot_threshold_optimization(metrics, optimal_thresholds):
    """
    绘制阈值优化图表

    Args:
        metrics: 各阈值对应的性能指标
        optimal_thresholds: 最优阈值字典
    """
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))

    thresholds = metrics['thresholds']

    # F1-score vs threshold
    axes[0, 0].plot(thresholds, metrics['f1_scores'], 'b-', linewidth=2)
    axes[0, 0].axvline(x=optimal_thresholds['f1_score'], color='red', linestyle='--',
                       label=f'最优阈值: {optimal_thresholds["f1_score"]:.3f}')
    axes[0, 0].set_title('F1-Score vs 阈值')
    axes[0, 0].set_xlabel('阈值')
    axes[0, 0].set_ylabel('F1-Score')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)

    # Precision vs Recall
    axes[0, 1].plot(metrics['precision_scores'], metrics['recall_scores'], 'g-', linewidth=2)
    axes[0, 1].set_title('Precision-Recall 曲线')
    axes[0, 1].set_xlabel('Precision')
    axes[0, 1].set_ylabel('Recall')
    axes[0, 1].grid(True, alpha=0.3)

    # Precision and Recall vs threshold
    axes[1, 0].plot(thresholds, metrics['precision_scores'], 'r-', linewidth=2, label='Precision')
    axes[1, 0].plot(thresholds, metrics['recall_scores'], 'b-', linewidth=2, label='Recall')
    axes[1, 0].axvline(x=optimal_thresholds['balanced'], color='green', linestyle='--',
                       label=f'平衡阈值: {optimal_thresholds["balanced"]:.3f}')
    axes[1, 0].set_title('Precision & Recall vs 阈值')
    axes[1, 0].set_xlabel('阈值')
    axes[1, 0].set_ylabel('分数')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)

    # Accuracy vs threshold
    axes[1, 1].plot(thresholds, metrics['accuracies'], 'm-', linewidth=2)
    axes[1, 1].axvline(x=optimal_thresholds['accuracy'], color='orange', linestyle='--',
                       label=f'最优阈值: {optimal_thresholds["accuracy"]:.3f}')
    axes[1, 1].set_title('Accuracy vs 阈值')
    axes[1, 1].set_xlabel('阈值')
    axes[1, 1].set_ylabel('Accuracy')
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('threshold_optimization.png', dpi=300, bbox_inches='tight')
    plt.show()

def plot_comprehensive_evaluation(y_true, y_pred_prob, y_pred, threshold):
    """
    绘制综合评估图表

    Args:
        y_true: 真实标签
        y_pred_prob: 预测概率
        y_pred: 预测标签
        threshold: 使用的阈值
    """
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))

    # 1. 混淆矩阵
    cm = confusion_matrix(y_true, y_pred)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[0, 0],
                xticklabels=['无缺陷', '有缺陷'],
                yticklabels=['无缺陷', '有缺陷'])
    axes[0, 0].set_title('混淆矩阵')
    axes[0, 0].set_xlabel('预测标签')
    axes[0, 0].set_ylabel('真实标签')

    # 2. ROC曲线
    fpr, tpr, _ = roc_curve(y_true, y_pred_prob)
    roc_auc = auc(fpr, tpr)
    axes[0, 1].plot(fpr, tpr, color='darkorange', lw=2,
                    label=f'ROC曲线 (AUC = {roc_auc:.3f})')
    axes[0, 1].plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
    axes[0, 1].set_xlim([0.0, 1.0])
    axes[0, 1].set_ylim([0.0, 1.05])
    axes[0, 1].set_xlabel('假阳性率')
    axes[0, 1].set_ylabel('真阳性率')
    axes[0, 1].set_title('ROC曲线')
    axes[0, 1].legend(loc="lower right")
    axes[0, 1].grid(True, alpha=0.3)

    # 3. 预测概率分布
    defect_probs = y_pred_prob[y_true == 1]
    no_defect_probs = y_pred_prob[y_true == 0]

    axes[1, 0].hist(no_defect_probs, bins=30, alpha=0.7, label='无缺陷', color='green', density=True)
    axes[1, 0].hist(defect_probs, bins=30, alpha=0.7, label='有缺陷', color='red', density=True)
    axes[1, 0].axvline(x=threshold, color='black', linestyle='--',
                       label=f'决策阈值: {threshold:.3f}')
    axes[1, 0].set_xlabel('预测概率')
    axes[1, 0].set_ylabel('密度')
    axes[1, 0].set_title('预测概率分布')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)

    # 4. Precision-Recall曲线
    precision, recall, _ = precision_recall_curve(y_true, y_pred_prob)
    avg_precision = average_precision_score(y_true, y_pred_prob)
    axes[1, 1].plot(recall, precision, color='blue', lw=2,
                    label=f'PR曲线 (AP = {avg_precision:.3f})')
    axes[1, 1].set_xlabel('Recall')
    axes[1, 1].set_ylabel('Precision')
    axes[1, 1].set_title('Precision-Recall曲线')
    axes[1, 1].legend(loc="lower left")
    axes[1, 1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('comprehensive_evaluation.png', dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    try:
        evaluate_model()
    except FileNotFoundError as e:
        print(f"文件未找到: {e}")
        print("请确保模型文件(.pth)和数据文件存在。")
        print("请先运行 train.py 训练模型。")

import torch
import numpy as np
import pandas as pd
from src2.data_preprocessing import get_scaler
from src2.model import create_model

def predict_defects(new_data, model_path='defect_prediction_model.pth',
                   data_file='your_dataset.csv'):
    """
    预测新数据的缺陷情况

    Args:
        new_data: 新的特征数据 (numpy array 或 list)
        model_path: 模型文件路径
        data_file: 原始数据文件路径(用于获取scaler)

    Returns:
        predictions: 预测结果
        probabilities: 预测概率
    """
    # 设置设备
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    # 获取用于标准化的scaler
    scaler = get_scaler(data_file)

    # 确保输入数据格式正确
    if isinstance(new_data, list):
        new_data = np.array(new_data)

    # 如果是单个样本，添加batch维度
    if new_data.ndim == 1:
        new_data = new_data.reshape(1, -1)

    # 标准化新数据
    new_data_scaled = scaler.transform(new_data)

    # 创建模型并加载权重
    model = create_model(new_data_scaled.shape[1]).to(device)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.eval()

    # 转换为PyTorch张量
    new_data_tensor = torch.FloatTensor(new_data_scaled).to(device)

    # 进行预测
    with torch.no_grad():
        probabilities = model(new_data_tensor).cpu().numpy()

    predictions = (probabilities > 0.5).astype(int).flatten()

    # 输出结果
    for i, (pred, prob) in enumerate(zip(predictions, probabilities.flatten())):
        status = "有缺陷" if pred == 1 else "无缺陷"
        print(f"样本 {i+1}: {status} (概率: {prob:.4f})")

    return predictions, probabilities

def predict_from_csv(csv_file, model_path='defect_prediction_model.pth',
                    data_file='your_dataset.csv'):
    """
    从CSV文件读取数据并进行预测

    Args:
        csv_file: 包含新数据的CSV文件
        model_path: 模型文件路径
        data_file: 原始数据文件路径

    Returns:
        predictions: 预测结果
        probabilities: 预测概率
    """
    # 读取新数据
    new_data = pd.read_csv(csv_file)

    # 如果CSV包含target列，移除它
    if 'target' in new_data.columns:
        new_data = new_data.drop(columns=['target'])

    # 进行预测
    predictions, probabilities = predict_defects(
        new_data.values, model_path, data_file
    )

    # 将结果添加到DataFrame
    result_df = new_data.copy()
    result_df['预测结果'] = predictions
    result_df['预测概率'] = probabilities.flatten()
    result_df['缺陷状态'] = result_df['预测结果'].map({0: '无缺陷', 1: '有缺陷'})

    # 保存结果
    result_df.to_csv('prediction_results.csv', index=False)
    print("预测结果已保存到 'prediction_results.csv'")

    return predictions, probabilities

def batch_predict_examples():
    """
    批量预测示例
    """
    # 示例数据 - 这里需要根据实际特征调整
    example_data = [
        [15, 2, 120, 8, 3, 1.2, 0.8, 250],  # 示例特征1
        [8, 1, 80, 4, 1, 0.9, 0.6, 150],    # 示例特征2
        [25, 5, 200, 12, 7, 2.1, 1.5, 400], # 示例特征3
    ]

    print("批量预测示例:")
    predictions, probabilities = predict_defects(example_data)

    return predictions, probabilities

if __name__ == "__main__":
    # 示例使用
    try:
        # 单个样本预测示例
        print("=== 单个样本预测示例 ===")
        sample_data = [12, 3, 100, 6, 2, 1.5, 1.0, 200]  # 需要根据实际特征调整
        predictions, probabilities = predict_defects([sample_data])

        print("\n=== 批量预测示例 ===")
        batch_predict_examples()

    except FileNotFoundError as e:
        print(f"文件未找到: {e}")
        print("请确保模型文件存在，或先运行训练脚本。")
    except Exception as e:
        print(f"预测过程中出现错误: {e}")

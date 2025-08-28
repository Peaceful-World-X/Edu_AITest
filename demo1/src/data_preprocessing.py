import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

def load_and_preprocess_data(file_path):
    """
    加载和预处理数据
    
    Args:
        file_path: 数据文件路径
        
    Returns:
        X_train, X_test, y_train, y_test: 处理后的训练和测试数据
    """
    # 加载数据
    data = pd.read_csv(file_path)
    
    # 数据清洗，处理缺失值
    data = data.dropna()  # 或者填充缺失值 data.fillna(0)
    
    # 假设目标列为 'target'
    X = data.drop(columns=['target'])
    y = data['target']
    
    # 数据标准化
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # 划分数据集，80%训练，20%测试
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42
    )
    
    return X_train, X_test, y_train, y_test

def get_scaler(file_path):
    """
    获取用于数据标准化的scaler对象
    
    Args:
        file_path: 数据文件路径
        
    Returns:
        scaler: 训练好的StandardScaler对象
    """
    data = pd.read_csv(file_path)
    data = data.dropna()
    X = data.drop(columns=['target'])
    
    scaler = StandardScaler()
    scaler.fit(X)
    
    return scaler

import pandas as pd
import numpy as np

def make_classification_numpy(n_samples=1000, n_features=8, n_informative=6,
                             n_redundant=2, class_sep=2.0, random_state=42):
    """
    使用纯NumPy实现分类数据生成，替代sklearn的make_classification
    改进版本：增加类别分离度，减少噪声，提高数据质量

    Args:
        n_samples: 样本数量
        n_features: 特征数量
        n_informative: 信息特征数量
        n_redundant: 冗余特征数量
        class_sep: 类别分离度（增加到2.0）
        random_state: 随机种子

    Returns:
        X: 特征矩阵
        y: 标签向量
    """
    np.random.seed(random_state)

    # 生成信息特征 - 使用更小的方差
    X_informative = np.random.randn(n_samples, n_informative) * 0.8

    # 创建两个类别的中心 - 增加分离度
    center_0 = np.random.randn(n_informative) * class_sep
    center_1 = -center_0 * 1.2  # 稍微不对称，增加真实性

    # 为每个样本分配类别 - 使用更平衡的分布
    y = np.random.choice([0, 1], size=n_samples, p=[0.52, 0.48])

    # 根据类别调整特征 - 减少噪声
    for i in range(n_samples):
        if y[i] == 0:
            # 无缺陷样本：添加较小的随机噪声
            X_informative[i] += center_0 + np.random.randn(n_informative) * 0.3
        else:
            # 有缺陷样本：添加较小的随机噪声
            X_informative[i] += center_1 + np.random.randn(n_informative) * 0.3

    # 生成冗余特征（信息特征的线性组合）- 减少噪声
    if n_redundant > 0:
        # 随机权重矩阵 - 使用更强的相关性
        weights = np.random.randn(n_informative, n_redundant) * 0.8
        X_redundant = X_informative @ weights
        X_redundant += np.random.randn(n_samples, n_redundant) * 0.05  # 减少噪声
    else:
        X_redundant = np.empty((n_samples, 0))

    # 生成剩余的噪声特征 - 大幅减少噪声
    n_noise = n_features - n_informative - n_redundant
    if n_noise > 0:
        X_noise = np.random.randn(n_samples, n_noise) * 0.3  # 减少噪声特征的方差
    else:
        X_noise = np.empty((n_samples, 0))

    # 合并所有特征
    X = np.hstack([X_informative, X_redundant, X_noise])

    # 打乱特征顺序
    feature_indices = np.random.permutation(n_features)
    X = X[:, feature_indices]

    return X, y

def generate_software_defect_dataset(n_samples=1000, n_features=8, random_state=42):
    """
    生成软件缺陷预测的示例数据集
    改进版本：提高数据质量，减少缺失值，增强特征区分度

    Args:
        n_samples: 样本数量
        n_features: 特征数量
        random_state: 随机种子

    Returns:
        DataFrame: 生成的数据集
    """
    # 使用改进的自定义函数生成基础分类数据
    X, y = make_classification_numpy(
        n_samples=n_samples,
        n_features=n_features,
        n_informative=6,
        n_redundant=2,
        class_sep=2.0,  # 增加类别分离度
        random_state=random_state
    )

    # 调整特征使其更像软件指标，并增强区分度
    # 特征说明:
    # 0: 代码行数 (LOC - Lines of Code)
    # 1: 圈复杂度 (Cyclomatic Complexity)
    # 2: 函数数量 (Number of Functions)
    # 3: 开发者数量 (Number of Developers)
    # 4: 修改次数 (Number of Changes)
    # 5: 缺陷密度 (Defect Density)
    # 6: 测试覆盖率 (Test Coverage)
    # 7: 开发时间 (Development Time)

    # 对特征进行转换使其更符合实际情况，并增强区分度
    X[:, 0] = np.abs(X[:, 0]) * 120 + 50    # LOC: 50-600 (扩大范围)
    X[:, 1] = np.abs(X[:, 1]) * 12 + 1      # 圈复杂度: 1-25 (扩大范围)
    X[:, 2] = np.abs(X[:, 2]) * 25 + 5      # 函数数量: 5-60 (扩大范围)
    X[:, 3] = np.abs(X[:, 3]) * 6 + 1       # 开发者数量: 1-12 (扩大范围)
    X[:, 4] = np.abs(X[:, 4]) * 20 + 1      # 修改次数: 1-40 (扩大范围)
    X[:, 5] = np.abs(X[:, 5]) * 2.5 + 0.1   # 缺陷密度: 0.1-5.0 (扩大范围)
    X[:, 6] = np.clip(np.abs(X[:, 6]) * 0.4 + 0.3, 0, 1)  # 测试覆盖率: 0.3-1.0 (更现实的范围)
    X[:, 7] = np.abs(X[:, 7]) * 60 + 10     # 开发时间: 10-250天 (扩大范围)

    # 为有缺陷的样本增加特征偏向，增强区分度
    defect_mask = y == 1
    X[defect_mask, 0] *= 1.3  # 有缺陷的代码通常更长
    X[defect_mask, 1] *= 1.4  # 有缺陷的代码复杂度更高
    X[defect_mask, 4] *= 1.2  # 有缺陷的代码修改更频繁
    X[defect_mask, 5] *= 1.5  # 有缺陷的代码缺陷密度更高
    X[defect_mask, 6] *= 0.8  # 有缺陷的代码测试覆盖率更低

    # 创建DataFrame
    feature_names = [
        'lines_of_code',
        'cyclomatic_complexity',
        'num_functions',
        'num_developers',
        'num_changes',
        'defect_density',
        'test_coverage',
        'development_time'
    ]

    df = pd.DataFrame(X, columns=feature_names)
    df['target'] = y

    # 减少缺失值，提高数据质量
    np.random.seed(random_state)
    missing_mask = np.random.random(df.shape) < 0.005  # 减少到0.5%的缺失值
    df = df.mask(missing_mask)

    return df

def save_dataset(df, filename='your_dataset.csv'):
    """
    保存数据集到CSV文件

    Args:
        df: 数据集DataFrame
        filename: 保存的文件名
    """
    df.to_csv(filename, index=False)
    print(f"数据集已保存到 {filename}")
    print(f"数据集形状: {df.shape}")
    print(f"缺陷样本比例: {df['target'].mean():.2%}")
    print(f"缺失值数量: {df.isnull().sum().sum()}")

def display_dataset_info(df):
    """
    显示数据集信息

    Args:
        df: 数据集DataFrame
    """
    print("=== 数据集信息 ===")
    print(f"样本数量: {len(df)}")
    print(f"特征数量: {len(df.columns) - 1}")
    print(f"缺陷样本数量: {df['target'].sum()}")
    print(f"正常样本数量: {len(df) - df['target'].sum()}")

    print("\n=== 特征统计 ===")
    print(df.describe())

    print("\n=== 前5行数据 ===")
    print(df.head())

if __name__ == "__main__":
    # 生成数据集
    print("正在生成软件缺陷预测数据集...")
    print("注意：使用纯NumPy实现，避免scikit-learn版本兼容问题")
    dataset = generate_software_defect_dataset(n_samples=1000, n_features=8)

    # 显示数据集信息
    display_dataset_info(dataset)

    # 保存数据集
    save_dataset(dataset, 'your_dataset.csv')

    # 生成一个小的测试数据集用于预测示例
    test_dataset = generate_software_defect_dataset(n_samples=50, n_features=8, random_state=123)
    test_dataset = test_dataset.drop(columns=['target'])  # 移除目标列
    save_dataset(test_dataset, 'test_data.csv')
    print("测试数据集已保存到 test_data.csv")

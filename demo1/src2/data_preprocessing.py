import pandas as pd
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.preprocessing import StandardScaler, RobustScaler, PolynomialFeatures
from sklearn.feature_selection import SelectKBest, f_classif, mutual_info_classif
import numpy as np
import warnings
warnings.filterwarnings('ignore')

def create_feature_interactions(X, feature_names):
    """
    创建特征交互项

    Args:
        X: 特征矩阵
        feature_names: 特征名称列表

    Returns:
        X_enhanced: 增强后的特征矩阵
        enhanced_feature_names: 增强后的特征名称
    """
    # 选择重要的特征进行交互
    important_features = ['lines_of_code', 'cyclomatic_complexity', 'defect_density', 'test_coverage']
    important_indices = [i for i, name in enumerate(feature_names) if name in important_features]

    X_enhanced = X.copy()
    enhanced_feature_names = feature_names.copy()

    # 创建比率特征
    if 'lines_of_code' in feature_names and 'num_functions' in feature_names:
        loc_idx = feature_names.index('lines_of_code')
        func_idx = feature_names.index('num_functions')
        lines_per_function = X[:, loc_idx] / (X[:, func_idx] + 1e-8)
        X_enhanced = np.column_stack([X_enhanced, lines_per_function])
        enhanced_feature_names.append('lines_per_function')

    # 创建复杂度密度特征
    if 'cyclomatic_complexity' in feature_names and 'lines_of_code' in feature_names:
        cc_idx = feature_names.index('cyclomatic_complexity')
        loc_idx = feature_names.index('lines_of_code')
        complexity_density = X[:, cc_idx] / (X[:, loc_idx] + 1e-8)
        X_enhanced = np.column_stack([X_enhanced, complexity_density])
        enhanced_feature_names.append('complexity_density')

    # 创建质量指标
    if 'test_coverage' in feature_names and 'defect_density' in feature_names:
        tc_idx = feature_names.index('test_coverage')
        dd_idx = feature_names.index('defect_density')
        quality_score = X[:, tc_idx] / (X[:, dd_idx] + 1e-8)
        X_enhanced = np.column_stack([X_enhanced, quality_score])
        enhanced_feature_names.append('quality_score')

    return X_enhanced, enhanced_feature_names

def load_and_preprocess_data(file_path, use_feature_engineering=True, feature_selection_k=12):
    """
    改进的数据加载和预处理函数

    Args:
        file_path: 数据文件路径
        use_feature_engineering: 是否使用特征工程
        feature_selection_k: 特征选择保留的特征数量

    Returns:
        X_train, X_test, y_train, y_test: 处理后的训练和测试数据
    """
    # 加载数据
    data = pd.read_csv(file_path)
    print(f"原始数据形状: {data.shape}")
    print(f"缺失值数量: {data.isnull().sum().sum()}")

    # 改进的缺失值处理
    if data.isnull().sum().sum() > 0:
        print("处理缺失值...")
        # 对数值特征使用中位数填充
        numeric_columns = data.select_dtypes(include=[np.number]).columns
        for col in numeric_columns:
            if data[col].isnull().sum() > 0:
                if col == 'target':
                    # 对目标变量，删除缺失值的行
                    print(f"删除目标变量缺失的{data[col].isnull().sum()}行")
                    data = data.dropna(subset=[col])
                else:
                    # 对特征变量，使用中位数填充
                    median_val = data[col].median()
                    data[col].fillna(median_val, inplace=True)
                    print(f"特征{col}使用中位数{median_val:.3f}填充{data[col].isnull().sum()}个缺失值")

    # 分离特征和目标
    X = data.drop(columns=['target'])
    y = data['target']
    feature_names = list(X.columns)

    # 确保没有NaN值
    print(f"特征矩阵NaN数量: {X.isnull().sum().sum()}")
    print(f"目标变量NaN数量: {y.isnull().sum()}")

    # 如果还有NaN，删除这些行
    if X.isnull().sum().sum() > 0 or y.isnull().sum() > 0:
        print("删除剩余的NaN行...")
        mask = ~(X.isnull().any(axis=1) | y.isnull())
        X = X[mask]
        y = y[mask]
        print(f"删除后数据形状: {X.shape}")

    print(f"类别分布: {y.value_counts().to_dict()}")

    # 特征工程
    if use_feature_engineering:
        print("应用特征工程...")
        X_values = X.values
        X_enhanced, enhanced_feature_names = create_feature_interactions(X_values, feature_names)
        print(f"特征工程后特征数量: {X_enhanced.shape[1]}")
    else:
        X_enhanced = X.values
        enhanced_feature_names = feature_names

    # 使用RobustScaler进行标准化（对异常值更鲁棒）
    scaler = RobustScaler()
    X_scaled = scaler.fit_transform(X_enhanced)

    # 检查并处理NaN值
    if np.isnan(X_scaled).any():
        print("检测到NaN值，进行处理...")
        # 使用均值填充NaN值
        from sklearn.impute import SimpleImputer
        imputer = SimpleImputer(strategy='mean')
        X_scaled = imputer.fit_transform(X_scaled)

    # 特征选择
    if feature_selection_k and feature_selection_k < X_scaled.shape[1]:
        print(f"进行特征选择，保留前{feature_selection_k}个特征...")
        # 使用f_classif替代mutual_info_classif，更稳定
        selector = SelectKBest(score_func=f_classif, k=feature_selection_k)
        X_selected = selector.fit_transform(X_scaled, y)
        selected_features = [enhanced_feature_names[i] for i in selector.get_support(indices=True)]
        print(f"选择的特征: {selected_features}")
    else:
        X_selected = X_scaled

    # 分层采样划分数据集
    X_train, X_test, y_train, y_test = train_test_split(
        X_selected, y, test_size=0.2, random_state=42, stratify=y
    )

    print(f"训练集形状: {X_train.shape}")
    print(f"测试集形状: {X_test.shape}")
    print(f"训练集类别分布: {y_train.value_counts().to_dict()}")
    print(f"测试集类别分布: {y_test.value_counts().to_dict()}")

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
